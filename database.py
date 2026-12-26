import sqlite3
import os
import re
import json
import time
import hashlib
import secrets
import logging
import threading
from datetime import date, datetime, timedelta

# Configuration du logging pour éviter d'utiliser st.error dans la base de données
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)

# --- Connexion DB ---
def create_connection():
    try:
        try:
            from libsql import connect as turso_connect
        except ImportError:
            from libsql_experimental import connect as turso_connect
        import streamlit as st
        url = st.secrets.get("TURSO_URL")
        token = st.secrets.get("TURSO_AUTH_TOKEN")
        if url and token:
            # On fait 2 tentatives en cas de micro-coupure réseau
            for attempt in range(2):
                try:
                    return turso_connect(url, auth_token=token), True
                except Exception as e:
                    if attempt == 0:
                        import time
                        time.sleep(1) # On attend 1 seconde et on réessaie
                    else:
                        raise e # Si ça rate 2 fois, on laisse planter l'app pour forcer un redémarrage propre
    except Exception as e:
        # Vérification de sécurité : Les clés Turso sont-elles dans les paramètres ?
        url = None
        token = None
        try:
            import streamlit as st
            url = st.secrets.get("TURSO_URL")
            token = st.secrets.get("TURSO_AUTH_TOKEN")
        except Exception:
            pass
        
        # SI les clés Turso existent mais la connexion échoue, ON NE FAIT PAS DE FALLBACK.
        # On lève une erreur pour forcer Streamlit Cloud à redémarrer l'app proprement.
        if url and token:
            raise Exception(f"Connexion à Turso perdue. Redémarrage en cours... ({e})")
            
    # Si Turso n'est pas configuré du tout, on utilise bien le fichier local
    return sqlite3.connect('gestion_religieuse.db', check_same_thread=False), False

def init_db():
    import streamlit as st
    @st.cache_resource
    def get_conn():
        conn, is_turso = create_connection()
        return conn, is_turso
    return get_conn()

conn, USE_TURSO = init_db()

# === v7.9.11 — LA PAIX DES FILS (la base à l'heure des cinq téléphones) ====
# Chaque fidèle navigue dans son propre fil d'exécution ; jusque-là, TOUS
# se partageaient le MÊME curseur : quand plusieurs téléphones visitaient
# les pages en même temps (formation pastorale, cinq téléphones), les
# requêtes s'entremêlaient — lectures croisées d'un fil à l'autre,
# identifiants confondus, transactions rendues au repos (SQLITE_BUSY).
# Désormais, trois disciplines silencieuses :
#   ① un VERROU sérialise chaque requête et chaque commit — deux fils ne
#     parlent plus à la base en même temps ;
#   ② les lignes sont CAPTURÉES à l'instant de l'exécution : fetchone()
#     et fetchall() relisent LE résultat de CETTE requête, jamais celui
#     du voisin ;
#   ③ lastrowid / rowcount / description se lisent par fil (le dernier
#     résultat de CHACUN lui appartient) ;
#   ④ (v7.9.13) LA MAIN PRUDENTE : les lignes ne sont demandées qu'aux
#     lectures — une écriture n'a rien à rendre, et chez l'hébergeur le
#     conducteur distant peut répondre None sans mentir sur la réussite.
#     Chaque métadonnée est lue avec des gants : rien ne peut plus
#     briser une requête au moment où on relève son résultat.
# Le rattrapage des micro-coupures Hrana/Turso (v7.8.16, v7.9.10) demeure
# à l'identique, à l'intérieur du verrou.
_verrou_db = threading.RLock()      # réentrant : un même fil peut enchaîner
_tls = threading.local()            # le dernier résultat DE CE fil


class ResultatRequete:
    """Le résultat capturé d'une requête (v7.9.11) : les lignes sont
    relevées à l'exécution, sous le verrou — fetchone()/fetchall()
    relisent ces lignes-là, même si un autre fil a exécuté entre-temps."""
    __slots__ = ("_lignes", "lastrowid", "rowcount", "description")

    def __init__(self, lignes, lastrowid, rowcount, description):
        self._lignes = lignes
        self.lastrowid = lastrowid
        self.rowcount = rowcount
        self.description = description

    def fetchone(self):
        return self._lignes[0] if self._lignes else None

    def fetchall(self):
        return list(self._lignes)

    def fetchmany(self, n=None):
        return list(self._lignes) if n is None else self._lignes[:n]

    def __iter__(self):
        return iter(self._lignes)

    def __len__(self):
        return len(self._lignes)


class CursorWrapper:
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, query, params=None):
        with _verrou_db:
            last_err = None
            # v7.9.13 — LA MAIN PRUDENTE : chez l'hébergeur (le dialecte
            # distant de Turso), le curseur laissait `description` posée
            # après une écriture pendant que `fetchall()` répondait None —
            # et `list(None)` brisait alors chaque INSERT / UPDATE / DELETE /
            # CREATE en production (26 octobre 2026). Désormais on ne
            # demande des lignes qu'aux lectures ; les écritures n'y
            # touchent jamais, et chaque métadonnée est lue avec des gants :
            # si le conducteur se dérobe, la requête poursuit sa route.
            _est_lecture = (query or "").lstrip().upper().startswith(
                ("SELECT", "WITH", "PRAGMA", "VALUES", "EXPLAIN"))
            for attempt in range(3):
                try:
                    cur = self.cursor.execute(query,
                                              tuple(params) if params else ())
                    # v7.9.11 — capture IMMÉDIATE, sous le verrou : les
                    # lignes et les métadonnées deviennent la propriété de
                    # CETTE requête (aucun partage avec le fil voisin).
                    _desc = None
                    _brut = None
                    if _est_lecture:
                        try:
                            _desc = cur.description
                        except Exception:
                            _desc = None
                        _brut = cur.fetchall()
                    _lignes = list(_brut) if _brut is not None else []
                    try:
                        _lastrowid = cur.lastrowid
                    except Exception:
                        _lastrowid = 0
                    try:
                        _rowcount = cur.rowcount
                    except Exception:
                        _rowcount = 0
                    _res = ResultatRequete(_lignes, _lastrowid,
                                           _rowcount, _desc)
                    _tls.dernier = _res
                    return _res
                except Exception as e:
                    msg = str(e).lower()
                    # v7.8.16 — micro-coupures Hrana/Turso élargies : outre
                    # « stream not found » et « connection reset », on rattrape
                    # désormais « connection closed before message completed »,
                    # les erreurs http transitoires et les dépassements de délai
                    # (observés en production Streamlit Cloud, où ils faisaient
                    # planter la page entière). Après 3 tentatives + reconnexion,
                    # l'erreur remonte normalement.
                    # v7.9.10 — le rattrapage embrasse le dernier visage des
                    # micro-coupures : le flux rendu au repos trop longtemps
                    # (transaction annulée — SQLITE_BUSY) était le seul à passer
                    # encore au travers ; il est repris comme les autres.
                    if ("stream not found" in msg or "connection reset" in msg
                            or "connection closed" in msg
                            or "connection terminated" in msg
                            or "http error" in msg
                            or "timeout" in msg or "timed out" in msg
                            or "sqlite_busy" in msg or "busy" in msg
                            or "idle for too long" in msg
                            or "rolled back" in msg
                            or "stream error" in msg
                            or "hrana" in msg):
                        time.sleep(1)
                        global conn
                        try:
                            conn, _ = create_connection()
                            self.cursor = conn.cursor()
                            last_err = e
                            continue
                        except Exception as e2:
                            last_err = e2
                            continue
                    if "duplicate column" not in msg:
                        logger.error(f"Erreur SQL : {e}")
                    raise
            raise Exception(f"Connexion instable : 3 tentatives échouées ({last_err})")

    def __getattr__(self, name):
        # v7.9.11 — les lectures faites DIRECTEMENT sur `c` (c.fetchone(),
        # c.fetchall(), c.description, c.lastrowid…) relisent le dernier
        # résultat DU FIL COURANT ; le reste est délégué au curseur réel.
        if name in ("fetchone", "fetchall", "fetchmany"):
            def _relire(*args, **kwargs):
                _res = getattr(_tls, "dernier", None)
                if _res is None:
                    raise RuntimeError("Aucun résultat en mémoire : "
                                       "appelez c.execute() d'abord.")
                return getattr(_res, name)(*args, **kwargs)
            return _relire
        if name in ("lastrowid", "rowcount", "description"):
            _res = getattr(_tls, "dernier", None)
            if _res is not None:
                return getattr(_res, name)
        return getattr(self.cursor, name)


# v7.9.11 — le wrapper veille désormais aussi en local : la même discipline
# des fils pour les deux mondes (l'essai et le Cloud).
c = CursorWrapper(conn.cursor())

def commit_and_sync():
    """v7.9.10 — le commit rattrape lui aussi les micro-coupures : une
    première tentative avortée est rejouée une seconde plus tard ; l'échec
    final reste silencieux et journalisé (l'app ne casse jamais au fidèle).
    v7.9.11 — le commit passe par le MÊME verrou que les requêtes : la
    transaction d'un fil ne peut plus être scellée au beau milieu de
    celle d'un autre."""
    with _verrou_db:
        for _essai in range(2):
            try:
                conn.commit()
                return
            except Exception as e:
                if _essai == 0:
                    try:
                        time.sleep(1)
                    except Exception:
                        pass
                    continue
                logger.error(f"Erreur lors du commit : {e}")

# --- Fonction de migration sécurisée ---
def safe_migrate(query, error_ignore_phrases=["duplicate column", "duplicate column name"]):
    """Exécute une requête de migration en ignorant silencieusement les erreurs de doublon.
    v7.6.2 : s'exécute sur une CONNEXION JETABLE — une migration qui échoue
    ne peut plus contaminer le curseur partagé utilisé par l'application."""
    try:
        conn_tmp, _ = create_connection()
        cur_tmp = conn_tmp.cursor()
        cur_tmp.execute(query)
        conn_tmp.commit()
        try:
            conn_tmp.close()
        except Exception:
            pass
    except Exception as e:
        error_msg = str(e).lower()
        if not any(phrase in error_msg for phrase in error_ignore_phrases):
            logger.warning(f"Migration ignorée ou échouée: {e}")

# --- Création des tables et Migrations (Exécuté UNE SEULE FOIS) ---
def _definir_mdp(p):
    """PBKDF2 local (services.py ne peut pas être importé ici : dépendance circulaire)."""
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", p.encode(), bytes.fromhex(salt), 200_000)
    return f"pbkdf2${salt}${dk.hex()}"

def init_tables_and_migrations():
    # --- 1. CRÉATION DES TABLES ---
    c.execute("""CREATE TABLE IF NOT EXISTS diocese (id INTEGER PRIMARY KEY, nom TEXT, responsable TEXT, bureau TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS paroisses (id INTEGER PRIMARY KEY, nom TEXT, commune TEXT, ville TEXT, responsable TEXT, bureau TEXT, diocese_id INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS equipes (id INTEGER PRIMARY KEY, nom_equipe TEXT, responsable TEXT, bureau TEXT, paroisse_id INTEGER, max_membres INTEGER DEFAULT 10)""")
    c.execute("""CREATE TABLE IF NOT EXISTS membres (id INTEGER PRIMARY KEY, matloc TEXT UNIQUE, nom TEXT, prenom TEXT, date_naissance DATE, whatsapp TEXT, date_adhesion DATE, photo_path TEXT, paroisse_id INTEGER, equipe_id INTEGER, statut TEXT DEFAULT 'actif', numero_meditation TEXT, matricule TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS utilisateurs (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, role TEXT, diocese_id INTEGER, paroisse_id INTEGER, equipe_id INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS abonnements (id INTEGER PRIMARY KEY, membre_id INTEGER, annee_debut INTEGER, date_paiement DATE, montant REAL DEFAULT 0, type_abonnement TEXT DEFAULT 'abonnement', statut TEXT DEFAULT 'non_paye', cree_le TEXT)""")
    # v7.21.6 — LES VERSEMENTS PARTIELS OU TOTAUX : le tarif attendu se
    # gèle sur la ligne au premier versement (colonne douce), et le
    # registre doux des versements des membres naît avec les tables.
    safe_migrate("ALTER TABLE abonnements ADD COLUMN montant_attendu INTEGER")
    c.execute("""CREATE TABLE IF NOT EXISTS cotis_versements_membres (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        membre_id INTEGER,
        annee_debut INTEGER,
        montant INTEGER DEFAULT 0,
        mode_paiement TEXT,
        destination TEXT,
        enregistre_par TEXT,
        note TEXT,
        origine TEXT,
        numero_recu TEXT,
        cree_le TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS archives (id INTEGER PRIMARY KEY, membre_id INTEGER, situation TEXT, date_debut DATE, date_fin DATE, commentaire TEXT, auteur_id INTEGER, auteur_nom TEXT, auteur_role TEXT, paroisse_id INTEGER, equipe_id INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS evenements (id INTEGER PRIMARY KEY, equipe_id INTEGER, paroisse_id INTEGER, diocese_id INTEGER, type_evenement TEXT, date_evenement DATE, lieu TEXT, auteur_nom TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS evenement_equipes (id INTEGER PRIMARY KEY, evenement_id INTEGER, equipe_id INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS suivi_presences (id INTEGER PRIMARY KEY, membre_id INTEGER, evenement_id INTEGER, statut TEXT DEFAULT 'a_contacter')""")
    c.execute("""CREATE TABLE IF NOT EXISTS agenda (id INTEGER PRIMARY KEY, equipe_id INTEGER, paroisse_id INTEGER, diocese_id INTEGER, date_event DATE, type_event TEXT, lieu TEXT, description TEXT, auteur_nom TEXT, a_faire_suivre INTEGER DEFAULT 0, evenement_id INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS periodes_cloturees (id INTEGER PRIMARY KEY AUTOINCREMENT, entite_type TEXT, entite_id INTEGER, annee_debut INTEGER, date_cloture TEXT, auteur_nom TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS espace_spirituel (id INTEGER PRIMARY KEY, type_contenu TEXT, titre TEXT, contenu_texte TEXT, fichier_url TEXT, date_publication DATE, auteur_nom TEXT, image_url TEXT)""")
    # Soumissions Communication — schéma COMPLET dès la création
    c.execute("""CREATE TABLE IF NOT EXISTS soumissions_comm (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    auteur_id INTEGER, type_contenu TEXT, titre TEXT,
                    contenu_texte TEXT, image_url TEXT, fichier_url TEXT,
                    video_url TEXT, date_evenement TEXT, lieu TEXT,
                    statut TEXT DEFAULT 'attente', motif_refus TEXT,
                    date_soumission TEXT, paroisse_cible INTEGER)""")
    # Statistiques & traçabilité
    c.execute("""CREATE TABLE IF NOT EXISTS visites_paroisse (id INTEGER PRIMARY KEY AUTOINCREMENT, paroisse_id INTEGER, date_visite TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS stats_visites (id INTEGER PRIMARY KEY AUTOINCREMENT, page TEXT, date_visite DATE)""")
    # Sessions persistantes (rester connecté malgré le rafraîchissement)
    c.execute("""CREATE TABLE IF NOT EXISTS sessions_persistantes (
                    token TEXT PRIMARY KEY, user_id INTEGER, date_creation DATE,
                    menu_courant TEXT)""")
    # Thème pastoral (3 tables requises par mysteres.py + components.py)
    c.execute("""CREATE TABLE IF NOT EXISTS themes_pastoraux (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    annee_debut INTEGER UNIQUE, texte_theme TEXT,
                    mystere_principal INTEGER, actif INTEGER DEFAULT 0)""")
    c.execute("""CREATE TABLE IF NOT EXISTS sous_themes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    annee_debut INTEGER, mois INTEGER,
                    titre TEXT, contenu TEXT, feuillet_pdf TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS theme_mystere (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    annee_debut INTEGER, mystere_id INTEGER, texte_lien TEXT,
                    UNIQUE(annee_debut, mystere_id))""")
    # Sections du feuillet mensuel en équipe (v7.7.9) — créée DÈS L'INIT
    # (auparavant seulement à la volée dans components.py, ce qui rendait
    # les lectures de l'Espace membre dépendantes d'une visite préalable
    # de la gestion diocèse du thème).
    c.execute("""CREATE TABLE IF NOT EXISTS feuillet_sections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    annee_debut INTEGER, mois INTEGER,
                    ordre INTEGER, titre TEXT, contenu TEXT,
                    lecteur TEXT, image_url TEXT)""")
    # Publications du feuillet mensuel de prière (v7.8) — publier un feuillet
    # déclenche l'alerte dans le fil d'actualité et son archivage automatique.
    c.execute("""CREATE TABLE IF NOT EXISTS feuillets_publications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    annee_debut INTEGER, mois INTEGER, numero INTEGER,
                    date_publication TEXT,
                    UNIQUE(annee_debut, mois))""")
    # v7.8.10 — couverture personnalisée du livret (par mois pastoral) :
    # elle accompagne l'alerte « 📖 Nouveau feuillet » et le sommaire du
    # livret. Sans image saisie, une couverture est générée automatiquement.
    c.execute("""CREATE TABLE IF NOT EXISTS feuillets_couvertures (
                    annee_debut INTEGER, mois INTEGER, image_url TEXT,
                    UNIQUE(annee_debut, mois))""")
    # v7.8.16 — intentions confiées aux équipes : la table est créée ICI aussi
    # (elle ne l'était qu'à la volée dans les vues). Sur les bases distantes
    # créées par une version antérieure (Turso / Streamlit Cloud), la table
    # existe SANS les colonnes récentes — les ALTER idempotents ci-dessous
    # réparent la structure au démarrage, sans toucher aux données.
    c.execute("""CREATE TABLE IF NOT EXISTS intentions_equipes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    equipe_id INTEGER NOT NULL,
                    texte TEXT NOT NULL,
                    auteur_nom TEXT,
                    auteur_contact TEXT,
                    anonyme INTEGER DEFAULT 0,
                    jour_naissance INTEGER,
                    statut TEXT DEFAULT 'recue',
                    date_soumission TEXT,
                    date_statut TEXT)""")
    # v7.9.0 — réglages de l'application (choix de l'« intention du prochain »
    # dans la chaîne de prière universelle, etc.). Petite table clé/valeur
    # créée ici pour exister dès le 1er démarrage sur TOUTES les bases.
    c.execute("""CREATE TABLE IF NOT EXISTS parametres (
                    cle TEXT PRIMARY KEY,
                    valeur TEXT)""")
    # v7.9.1 — GALERIE + : souvenirs (photos des évènements, pèlerinages,
    # moments d'équipe) et témoignages (grâces reçues). Publiée par le
    # diocèse, lue par toute la communauté dans la rubrique « 🖼️ Galerie + »
    # des Espaces de Prière.
    c.execute("""CREATE TABLE IF NOT EXISTS galerie_plus (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    rubrique TEXT,
                    titre TEXT,
                    texte TEXT,
                    image_url TEXT,
                    date_event TEXT,
                    lieu TEXT,
                    auteur_nom TEXT,
                    date_publication TEXT)""")
    # v7.9.2 — JOURNAL DES DIZAINES : le pointage « ✅ J'ai égrené ma
    # dizaine aujourd'hui » (fin du livre « 🕯️ Un jour, une dizaine »).
    # Un membre est identifié par son matloc (1 pointage/jour, contrainte
    # UNIQUE) ; un visiteur n'a pas d'identité fiable : il est compté
    # comme un « passage » (type='visiteur', jrnais = jour de naissance
    # saisi au livret, sans contrainte d'unicité).
    c.execute("""CREATE TABLE IF NOT EXISTS dizaines_journal (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    matloc TEXT,
                    nom TEXT,
                    type TEXT DEFAULT 'membre',
                    jrnais INTEGER,
                    equipe_id INTEGER,
                    paroisse_id INTEGER,
                    jour TEXT,
                    heure TEXT,
                    UNIQUE(matloc, jour))""")
    # v7.9.3 — RÉSERVE D'INTENTIONS PAR N° MÉD. : pour CHACUN des 20 N° de
    # méditation, les responsables d'équipe et paroissiaux préparent À
    # L'AVANCE les intentions (celles de leurs membres). Le visiteur du jour
    # reçoit, selon SON N° méd., l'intention placée à cet emplacement de la
    # réserve et la médite sur 20 jours — la chaîne ne tombe jamais à sec.
    # v7.9.4 — UNE intention par N° méd. : la colonne `active` distingue
    # l'intention en place (1) de celles qu'elle a remplacées (0, historique) ;
    # `qui` porte le nom tel que le livret l'affiche, `jour_naissance`
    # conserve la règle d'or (personne ne prie sa propre intention).
    c.execute("""CREATE TABLE IF NOT EXISTS intentions_reserve (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    numero_med INTEGER NOT NULL,
                    texte TEXT NOT NULL,
                    auteur_nom TEXT,
                    equipe_id INTEGER,
                    paroisse_id INTEGER,
                    date_ajout TEXT,
                    active INTEGER DEFAULT 1,
                    qui TEXT,
                    jour_naissance INTEGER,
                    publiee INTEGER DEFAULT 1,
                    date_publication TEXT,
                    source TEXT)""")
    # v7.13.0 — LA SOURCE DE L'INTENTION EN RÉSERVE : 'chaine' (posée dans la
    # ⛓️ Chaîne de la dernière séance) ou 'visiteur' (🕯️ Zone du jour) —
    # c'est elle qui gouverne le surplus chez les membres présents
    # physiquement (le surplus d'un visiteur seul s'affiche pour eux) et la
    # portée d'équipe (une intention de la chaîne d'une équipe ne peut être
    # portée par un membre d'une autre équipe).
    # v7.9.18 — CHAÎNE DE LA DERNIÈRE SÉANCE : à la prière mensuelle, les
    # membres PRÉSENTS PHYSIQUEMENT forment une chaîne — le voisin de droite
    # devient le « prochain » de chacun, qui médite et prie son intention
    # jusqu'à la prochaine séance. L'ordre change à CHAQUE séance (les
    # présences ne garantissent pas les positions précédentes) : chaque
    # enregistrement est une ligne d'historique, la plus récente de l'équipe
    # est la chaîne en vigueur. `ordre` porte les N° méd. dans l'ordre de la
    # chaîne (10,17,09,…) ; `absents` note les « présents spirituellement »
    # (hors chaîne), pour mémoire.
    c.execute("""CREATE TABLE IF NOT EXISTS chaine_seances (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    equipe_id INTEGER NOT NULL,
                    date_seance TEXT,
                    ordre TEXT NOT NULL,
                    absents TEXT,
                    date_enregistrement TEXT)""")
    # v7.9.4 — LA ZONE DU JOUR : toutes les intentions confiées dans la
    # journée y sont recueillies d'abord ; le LENDEMAIN, chacune entre dans
    # la réserve (traitee=1, date_traitement posé).
    c.execute("""CREATE TABLE IF NOT EXISTS intentions_du_jour (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    texte TEXT NOT NULL,
                    auteur_nom TEXT,
                    auteur_contact TEXT,
                    anonyme INTEGER DEFAULT 0,
                    jour_naissance INTEGER,
                    equipe_id INTEGER,
                    paroisse_id INTEGER,
                    date_reception TEXT NOT NULL,
                    traitee INTEGER DEFAULT 0,
                    date_traitement TEXT)""")
    # v7.9.4 — L'ATTACHEMENT DE L'INTENTION DU PROCHAIN : l'intention reçue
    # reste LA SIENNE pendant sa période (membre : période désignée ;
    # visiteur : 20 jours), même si la réserve se renouvelle — cle = 'M:…'
    # (membre, par MatLoc) ou 'J:…' (visiteur, par N° méd.).
    c.execute("""CREATE TABLE IF NOT EXISTS attributions_prochain (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cle TEXT NOT NULL,
                    numero_med INTEGER,
                    texte TEXT NOT NULL,
                    qui TEXT,
                    date_debut TEXT NOT NULL,
                    date_fin TEXT)""")
    # v7.10.0 — QUESTIONNAIRE DU FEUILLET MENSUEL : les questions et
    # exercices du feuillet du mois, composées par la cellule Communication,
    # répondues par les membres ET les visiteurs dans l'Espace de Prière
    # (🕯️ Thème → Vue d'ensemble, juste sous le feuillet).
    c.execute("""CREATE TABLE IF NOT EXISTS feuillet_questions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    annee_debut INTEGER NOT NULL,
                    mois INTEGER NOT NULL,
                    ordre INTEGER,
                    question TEXT NOT NULL,
                    type_reponse TEXT DEFAULT 'texte',
                    choix TEXT,
                    obligatoire INTEGER DEFAULT 0,
                    active INTEGER DEFAULT 1)""")
    c.execute("""CREATE TABLE IF NOT EXISTS feuillet_reponses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question_id INTEGER NOT NULL,
                    annee_debut INTEGER NOT NULL,
                    mois INTEGER NOT NULL,
                    cle TEXT NOT NULL,
                    qui_nom TEXT,
                    qui_type TEXT DEFAULT 'visiteur',
                    reponse TEXT,
                    equipe_id INTEGER,
                    paroisse_id INTEGER,
                    date_reponse TEXT)""")
    # v7.10.0 — ENVOI EN MISSION : les missions préparées par les
    # responsables d'équipe (fiche d'envoi imprimable) et leur retour
    # (fiche de rapport de mission). `participants` porte la liste des
    # envoyés (JSON : nom, matloc, contact, externe) ; `rapport` porte le
    # retour (JSON : déroulement, grâces, difficultés, propositions,
    # participants effectifs).
    c.execute("""CREATE TABLE IF NOT EXISTS missions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    equipe_id INTEGER NOT NULL,
                    paroisse_id INTEGER,
                    titre TEXT NOT NULL,
                    objectif TEXT,
                    date_mission TEXT,
                    lieu TEXT,
                    participants TEXT,
                    statut TEXT DEFAULT 'envoi',
                    date_envoi TEXT,
                    auteur_nom TEXT,
                    rapport TEXT,
                    date_rapport TEXT)""")
    commit_and_sync()

    # --- 2. DONNÉES PAR DÉFAUT ---
    if c.execute("SELECT COUNT(*) FROM diocese").fetchone()[0] == 0:
        c.execute("INSERT INTO diocese (nom, responsable, bureau) VALUES (?, ?, ?)", ("GRAND-BASSAM", "À définir", "À définir"))
    if c.execute("SELECT COUNT(*) FROM utilisateurs WHERE role='diocese'").fetchone()[0] == 0:
        c.execute("INSERT INTO utilisateurs (username, password, role, diocese_id) VALUES (?, ?, ?, ?)",
                  ("diocese", _definir_mdp("admin123"), "diocese", 1))
    commit_and_sync()

    # --- 3. MIGRATIONS STRUCTURELLES (idempotentes) ---
    safe_migrate("ALTER TABLE membres RENAME COLUMN matricule TO matloc")
    # v7.13.0 — la source de l'intention en réserve ('chaine' / 'visiteur') :
    # elle gouverne le surplus chez les membres présents physiquement
    # (uniquement s'il provient d'un visiteur) et la portée d'équipe.
    safe_migrate("ALTER TABLE intentions_reserve ADD COLUMN source TEXT")
    # v7.6.2 — migration « mle_sup » RETIRÉE : la colonne n'existe pas dans
    # la base actuelle ; cette requête échouait à chaque démarrage et
    # contaminait les requêtes suivantes (erreurs « tuple index out of range »).
    # safe_migrate("ALTER TABLE membres RENAME COLUMN mle_sup TO matricule")
    safe_migrate("ALTER TABLE membres ADD COLUMN matricule TEXT")
    safe_migrate("ALTER TABLE agenda ADD COLUMN a_faire_suivre INTEGER DEFAULT 0")
    safe_migrate("ALTER TABLE evenements ADD COLUMN paroisse_id INTEGER")
    safe_migrate("ALTER TABLE evenements ADD COLUMN diocese_id INTEGER")
    safe_migrate("ALTER TABLE evenements ADD COLUMN auteur_nom TEXT")
    safe_migrate("ALTER TABLE agenda ADD COLUMN evenement_id INTEGER")
    safe_migrate("ALTER TABLE espace_spirituel ADD COLUMN image_url TEXT")
    # Visuels d'évènements + ciblage paroissial
    safe_migrate("ALTER TABLE evenements ADD COLUMN affiche_url TEXT")
    safe_migrate("ALTER TABLE evenements ADD COLUMN video_url TEXT")
    safe_migrate("ALTER TABLE evenements ADD COLUMN paroisse_cible INTEGER")
    safe_migrate("ALTER TABLE espace_spirituel ADD COLUMN paroisse_cible INTEGER")
    # WhatsApp responsables
    safe_migrate("ALTER TABLE paroisses ADD COLUMN whatsapp_responsable TEXT")
    safe_migrate("ALTER TABLE diocese ADD COLUMN whatsapp_responsable TEXT")
    # Base ancienne : colonne ajoutée rétroactivement
    safe_migrate("ALTER TABLE soumissions_comm ADD COLUMN paroisse_cible INTEGER")
    # Affiches du thème pastoral et des sous-thèmes mensuels
    safe_migrate("ALTER TABLE themes_pastoraux ADD COLUMN affiche_url TEXT")
    safe_migrate("ALTER TABLE sous_themes ADD COLUMN affiche_url TEXT")
    # Rubrique courante mémorisée dans le jeton de session
    safe_migrate("ALTER TABLE sessions_persistantes ADD COLUMN menu_courant TEXT")
    # Colonnes de l'actualité validée (date + lieu informatifs) — migrées ici
    # plutôt qu'à la volée dans view_communication_validation.py (robustesse)
    safe_migrate("ALTER TABLE espace_spirituel ADD COLUMN date_evenement TEXT")
    safe_migrate("ALTER TABLE espace_spirituel ADD COLUMN lieu TEXT")
    # v7.8.11 — position de la photo dans la page du livret (haut/droite/gauche)
    safe_migrate("ALTER TABLE feuillet_sections ADD COLUMN pos_image TEXT")
    # v7.8.16 — intentions_equipes : colonnes récentes ajoutées rétroactivement
    # (correctif de l'erreur « table intentions_equipes has no column named
    # anonyme » observée sur la base de production Streamlit Cloud/Turso).
    safe_migrate("ALTER TABLE intentions_equipes ADD COLUMN auteur_contact TEXT")
    safe_migrate("ALTER TABLE intentions_equipes ADD COLUMN anonyme INTEGER DEFAULT 0")
    # v7.9.0 — jour de naissance du fidèle (clé discrète de la chaîne de
    # prière : il garantit qu'un visiteur ne prie jamais SA propre intention).
    safe_migrate("ALTER TABLE intentions_equipes ADD COLUMN jour_naissance INTEGER")
    # v7.9.10 — LE SAS DES INTENTIONS : la réserve gagne les colonnes de la
    # publication différée. DEFAULT 1 : les intentions déjà en place restent
    # publiées exactement comme avant ; seules les NOUVELLES venues de la
    # zone du jour naissent publiee=0, en attendant 00h00 du jour suivant.
    safe_migrate("ALTER TABLE intentions_reserve ADD COLUMN publiee INTEGER DEFAULT 1")
    safe_migrate("ALTER TABLE intentions_reserve ADD COLUMN date_publication TEXT")
    # v7.9.1 — Galerie + (souvenirs / témoignages) : la table est aussi
    # (re)créée doucement ici, pour les bases distantes antérieures.
    try:
        c.execute("""CREATE TABLE IF NOT EXISTS galerie_plus (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        rubrique TEXT, titre TEXT, texte TEXT,
                        image_url TEXT, date_event TEXT, lieu TEXT,
                        auteur_nom TEXT, date_publication TEXT)""")
        commit_and_sync()
    except Exception:
        pass
    # v7.8.11 — publications de feuillets : dédoublonnage puis index UNIQUE.
    # Les bases créées avant la contrainte UNIQUE(annee_debut, mois)
    # pouvaient accumuler des lignes jumelles à chaque republication, ce qui
    # embrouillait l'alerte « 📖 Nouveau feuillet » ; l'index garantit aussi
    # le fonctionnement des upserts (ON CONFLICT) sur ces bases anciennes.
    try:
        c.execute("""DELETE FROM feuillets_publications WHERE id NOT IN
                     (SELECT MAX(id) FROM feuillets_publications
                      GROUP BY annee_debut, mois)""")
        c.execute("""CREATE UNIQUE INDEX IF NOT EXISTS idx_feuillets_pub_mois
                     ON feuillets_publications(annee_debut, mois)""")
        commit_and_sync()
    except Exception:
        pass
    # v7.11.1 — L'ALERTE D'UNE SEMAINE : la républication d'un feuillet
    # corrigé rafraîchit `date_publication` ; l'alerte 🔔 du fil, elle, se
    # compte à partir de la PREMIÈRE diffusion et ne reste qu'UNE SEMAINE.
    # La colonne est posée une fois ; les lignes déjà en place la reçoivent
    # à la hauteur de leur date de publication (la meilleure disponible),
    # puis elle ne bouge plus jamais — même après républication.
    safe_migrate("ALTER TABLE feuillets_publications ADD COLUMN premiere_diffusion TEXT")
    try:
        c.execute("""UPDATE feuillets_publications
                     SET premiere_diffusion = date_publication
                     WHERE (premiere_diffusion IS NULL OR premiere_diffusion = '')
                       AND date_publication IS NOT NULL""")
        commit_and_sync()
    except Exception:
        pass
    # v7.11.1 — LES MISSIONS EN PÉRIODE ET EN GROUPES : une mission court du
    # lendemain de la dernière séance de prière jusqu'à la prochaine séance
    # (date_debut / date_fin — date_fin vide = « jusqu'à la prochaine
    # séance ») et une équipe peut se scinder en plusieurs groupes (A…Z).
    # date_mission est gardé : il porte le début, pour les anciens affichages.
    safe_migrate("ALTER TABLE missions ADD COLUMN date_debut TEXT")
    safe_migrate("ALTER TABLE missions ADD COLUMN date_fin TEXT")
    safe_migrate("ALTER TABLE missions ADD COLUMN groupe TEXT")
    try:
        c.execute("""UPDATE missions SET date_debut = date_mission
                     WHERE (date_debut IS NULL OR date_debut = '')
                       AND date_mission IS NOT NULL""")
        c.execute("""UPDATE missions SET groupe = 'A'
                     WHERE groupe IS NULL OR groupe = ''""")
        commit_and_sync()
    except Exception:
        pass

    # v7.14.0 — LA CAISSE DE LA COTISATION (Phase 1 du paiement en ligne) :
    # la table `abonnements`, chez elle depuis longtemps, gagne ses colonnes
    # de caisse. Migration DOUCE et ré-exécutable : six colonnes posées à
    # NULL, ni les membres, ni les intentions, ni aucun écran existant ne
    # bougent. Aucune valeur par défaut n'est écrite dans la base : les
    # montants, l'échéance et le porteur vivent dans le code tant que le
    # diocèse n'a pas posé les siens (écran « 💼 Caisse du diocèse »).
    safe_migrate("ALTER TABLE abonnements ADD COLUMN mode_paiement TEXT")
    safe_migrate("ALTER TABLE abonnements ADD COLUMN numero_recu TEXT")
    safe_migrate("ALTER TABLE abonnements ADD COLUMN origine TEXT")
    safe_migrate("ALTER TABLE abonnements ADD COLUMN enregistre_par TEXT")
    safe_migrate("ALTER TABLE abonnements ADD COLUMN reference_ext TEXT")
    safe_migrate("ALTER TABLE abonnements ADD COLUMN note TEXT")

    # v7.14.1 — LE GESTE DU DIOCÈSE (« Remettre l'échéance au 15 décembre
    # 2026 ») : si la base ne porte que l'ANCIENNE valeur par défaut
    # (2027-01-15 — celle qui s'y posait d'un clic sur « Poser les
    # réglages » sans la changer), elle suit la nouvelle décision. Toute
    # autre valeur posée volontairement reste chez elle. Migration douce,
    # ré-exécutable, sans surprise.
    try:
        c.execute("""UPDATE parametres_app SET valeur='2026-12-15'
                     WHERE cle='cotis_echeance' AND valeur='2027-01-15'""")
        commit_and_sync()
    except Exception:
        pass

    # v7.14.2 — LA MENTION « NOUVEAU » (champ « Statut » des formulaires
    # de membres) : deux colonnes posées à NULL sur `membres` — migration
    # douce et ré-exécutable, comme les six colonnes de caisse ci-dessus.
    # mention_nouveau porte « Nouveau » quand le responsable déclare un
    # membre de première année ; mention_annee note l'année pastorale du
    # porte — la mention retombe d'elle-même quand l'année passe. AUCUNE
    # ligne de membre existante n'est modifiée : tout le monde commence
    # Ancien, et le responsable pose ses mentions en connaissance de cause.
    safe_migrate("ALTER TABLE membres ADD COLUMN mention_nouveau TEXT")
    safe_migrate("ALTER TABLE membres ADD COLUMN mention_annee INTEGER")

    # v7.15.3 — LE REGISTRE DES COTISATIONS (mensuelle, spéciale,
    # évènementielle, extraordinaire) : une table NOUVELLE, posée doucement
    # et ré-exécutable — rien d'existant ne bouge, aucune ligne des autres
    # tables n'est modifiée. Chaque ligne du registre porte le membre, son
    # année pastorale, le type de cotisation, le montant, la date du
    # versement, le mode de paiement et la signature de qui l'a noté
    # (la caisse d'équipe). Pas de reçu numéroté ici : le registre dit
    # l'état, le reçu reste réservé à l'abonnement annuel.
    c.execute("""CREATE TABLE IF NOT EXISTS cotisations_diverses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        membre_id INTEGER,
        annee_debut INTEGER,
        type_cotisation TEXT,
        montant REAL DEFAULT 0,
        date_versement DATE,
        mode_paiement TEXT,
        enregistre_par TEXT,
        origine TEXT DEFAULT 'caisse_equipe',
        precision TEXT,
        regle_le TEXT,
        destination TEXT,
        cree_le TEXT,
        type_expedition TEXT,
        echeance TEXT,
        declare_le TEXT,
        declare_mode TEXT,
        declare_dest TEXT,
        autorisation_etat TEXT,
        autorisation_le TEXT,
        autorisation_par TEXT
    )""")

    # v7.16.0 — LA PRÉCISION DE LA COTISATION : les quatre types du registre
    # sont en fait des CATÉGORIES ; la responsable peut nommer la cotisation
    # par saisie libre (« Cotisation des fêtes… »). Migration douce et
    # ré-exécutable sur les bases posées avant v7.16.0 : une colonne à NULL,
    # rien d'existant ne bouge.
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN precision TEXT")

    # v7.16.1 — LE REGISTRE SAIT QUI EST RÉGLÉ : la ligne expédiée par la
    # caisse est une RELANCE (« il y a une contribution de 3 000 FCFA pour
    # l'Épiphanie ») — elle reste « ⏳ à régler » tant que le versement n'est
    # pas noté ; `regle_le` porte l'instant où la responsable note le
    # versement (le mode de paiement voyage avec lui). Les lignes posées
    # avant cette version portaient déjà leur mode de paiement (le
    # formulaire l'exigeait) : elles sont réglées d'office, à leur
    # `cree_le` — la migration douce est ré-exécutable (une fois posée, la
    # clause ne prend plus rien). Le UPDATE de compat est borné à la table :
    # quelques dizaines de lignes, rien d'autre ne bouge.
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN regle_le TEXT")
    try:
        c.execute("""UPDATE cotisations_diverses
                     SET regle_le=cree_le
                     WHERE regle_le IS NULL AND mode_paiement IS NOT NULL""")
        commit_and_sync()
    except Exception as e:
        logger.warning(f"compat regle_le cotisations_diverses : {e!r}")

    # v7.16.4 — LE VERSEMENT DIT OÙ IL EST ALLÉ : la Note de la maison le
    # décrit — le membre verse à la trésorerie de SON équipe (espèces ou
    # Wave), à la trésorerie de la paroisse avec l'accord de son
    # responsable d'équipe (espèces ou Wave), ou à la trésorerie du
    # diocèse avec l'accord du responsable paroissial (Wave). La caisse
    # note ce « Reçu par » au geste du versement, et le membre le relit
    # dans son état. Migration douce et ré-exécutable sur les bases posées
    # avant v7.16.4 : une colonne à NULL, rien d'existant ne bouge — les
    # lignes d'antan ne portent pas de destination et se montent sans
    # elle. La base de production n'est JAMAIS touchée par l'atelier :
    # la migration vit dans le code, elle s'exécute chez l'hébergeur au
    # premier démarrage, comme les précédentes.
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN destination TEXT")
    safe_migrate("ALTER TABLE abonnements ADD COLUMN destination TEXT")

    # v7.16.5 — LA NOTE DANS L'ÉTAT DU MEMBRE (la suite de la maison) :
    # 1) `type_expedition` + `echeance` : les deux types d'expédition —
    #    « obligatoire » (s'affiche jusqu'au règlement total, le mode des
    #    lignes d'antan : NULL = obligatoire) et « à choix » (s'affiche
    #    jusqu'à minuit après son échéance, puis disparaît seule de l'état
    #    du membre et des attentes — elle reste au registre de la caisse) ;
    # 2) `declare_le` / `declare_mode` / `declare_dest` : LA DÉCLARATION
    #    DU MEMBRE — le bouton « Régler » de son état pose le jour, le mode
    #    et le « Reçu par » que le membre déclare ; la trésorerie confirme
    #    dans « 💰 Versement » (sa maison) au geste du règlement, qui
    #    efface la déclaration — le registre ne dit réglé que par la
    #    trésorerie, jamais par le membre seul.
    # 3) `cree_le` sur abonnements : l'instant du règlement noté par la
    #    caisse — la section « réglés des dernières 24 h » de l'état du
    #    membre s'appuie dessus (fenêtre de trois jours, v7.16.8 ; les
    #    lignes d'antan retombent sur leur date_paiement). Migration
    #    douce et ré-exécutable : des colonnes à NULL, rien d'existant
    #    ne bouge. La base de production n'est JAMAIS touchée par
    #    l'atelier : la migration vit dans le code, elle s'exécute chez
    #    l'hébergeur au premier démarrage, comme les précédentes.
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN type_expedition TEXT")
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN echeance TEXT")
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN declare_le TEXT")
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN declare_mode TEXT")
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN declare_dest TEXT")
    safe_migrate("ALTER TABLE abonnements ADD COLUMN cree_le TEXT")

    # v7.16.6 — LES DÉCLARATIONS DE LA MENSUELLE ET DE L'ABONNEMENT (la
    # suite de la maison) : la mensuelle et l'abonnement sont des dus comme
    # les autres — le membre peut les DÉCLARER (« Régler » : mode + « Reçu
    # par ») depuis « 💰 État de mes cotisations », et la trésorerie
    # confirme dans SA maison « 💰 Versement ». Ces deux dus n'ont pas de
    # ligne du registre où poser leurs colonnes declare_* : la mensuelle se
    # calcule mois par mois (grille) et l'abonnement dort dans la table
    # `abonnements` (son reçu numéroté). Une table douce les porte — une
    # déclaration EN ATTENTE par membre, par année et par cible ; la
    # confirmation ou le refus l'efface (le registre ne dit réglé que par
    # la trésorerie, jamais par le membre seul). Ré-exécutable : rien
    # d'existant ne bouge. La base de production n'est JAMAIS touchée par
    # l'atelier : la table vit dans le code, elle naît chez l'hébergeur au
    # premier démarrage, comme les précédentes.
    c.execute("""CREATE TABLE IF NOT EXISTS cotis_declarations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        membre_id INTEGER,
        annee_debut INTEGER,
        cible TEXT,
        montant INTEGER DEFAULT 0,
        mois TEXT,
        declare_le TEXT,
        declare_mode TEXT,
        declare_dest TEXT,
        cree_le TEXT,
        autorisation_etat TEXT,
        autorisation_le TEXT,
        autorisation_par TEXT
    )""")

    # v7.18.0 — L'AUTORISATION EN GESTE BLOQUANT (la Note de la maison,
    # point 2 : « un paiement au-delà de son entité supérieure nécessite
    # une autorisation de son responsable direct » — jusqu'ici seulement
    # affichée, elle devient un GESTE) : chaque déclaration du membre
    # adressée au-delà de sa maison porte trois colonnes d'autorisation —
    # `autorisation_etat` (« attente » dès la pose, « accordee » au geste
    # du responsable), `autorisation_le` (l'instant de l'accord) et
    # `autorisation_par` (la signature). Tant que l'état dit « attente »,
    # la déclaration ne parvient PAS à la caisse qui reçoit — le blocage
    # est réel, pas une affiche. Migration douce et ré-exécutable sur les
    # bases posées avant v7.18.0 : des colonnes à NULL, rien d'existant ne
    # bouge — les déclarations d'antan (état NULL) arrivent chez leur
    # maison comme avant. La base de production n'est JAMAIS touchée par
    # l'atelier : la migration vit dans le code, elle s'exécute chez
    # l'hébergeur au premier démarrage, comme les précédentes.
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN autorisation_etat TEXT")
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN autorisation_le TEXT")
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN autorisation_par TEXT")
    safe_migrate("ALTER TABLE cotis_declarations ADD COLUMN autorisation_etat TEXT")
    safe_migrate("ALTER TABLE cotis_declarations ADD COLUMN autorisation_le TEXT")
    safe_migrate("ALTER TABLE cotis_declarations ADD COLUMN autorisation_par TEXT")

    # v7.19.0 — LES ADDITIFS DES TRÉSORERIES : « Un paiement au-delà de son
    # supérieur hiérarchique nécessite l'autorisation de ce dernier. » La
    # règle se déplie en trois gestes :
    #   · un membre qui verse à SA PAROISSE attend le ✋ de son responsable
    #     d'équipe (la règle de la v7.18.0, inchangée) ;
    #   · un membre qui verse à SON DIOCÈSE attend le ✋ de son responsable
    #     d'équipe PUIS celui du responsable de sa paroisse — la CHAÎNE
    #     complète ; la caisse du diocèse ne voit la déclaration qu'après
    #     les deux accords ;
    #   · une équipe qui verse à SON DIOCÈSE attend le ✋ du responsable de
    #     sa paroisse (la déclaration se pose chez le trésorier d'équipe —
    #     table douce `cotis_versements_equipes`, posée plus bas).
    # Pour la chaîne du membre, trois colonnes de plus sur les deux tables
    # de déclarations : `autorisation2_etat` / `autorisation2_le` /
    # `autorisation2_par` — la porte du SECOND responsable (paroissial).
    # `autorisation_etat` reste la porte du PREMIER (l'équipe, ou la
    # paroisse seule pour un membre sans équipe — ses déclarations
    # d'antan ne bougent pas). Migration douce et ré-exécutable : des
    # colonnes à NULL, rien d'existant ne bouge ; une déclaration déjà
    # « attente » repart du début de la chaîne (l'accord de personne n'a
    # encore été posé). La base de production n'est JAMAIS touchée par
    # l'atelier : la migration vit dans le code, elle s'exécute chez
    # l'hébergeur au premier démarrage, comme les précédentes.
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN autorisation2_etat TEXT")
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN autorisation2_le TEXT")
    safe_migrate("ALTER TABLE cotisations_diverses ADD COLUMN autorisation2_par TEXT")
    safe_migrate("ALTER TABLE cotis_declarations ADD COLUMN autorisation2_etat TEXT")
    safe_migrate("ALTER TABLE cotis_declarations ADD COLUMN autorisation2_le TEXT")
    safe_migrate("ALTER TABLE cotis_declarations ADD COLUMN autorisation2_par TEXT")

    # v7.19.0 — LE VERSEMENT DÉCLARÉ PAR L'ÉQUIPE (l'additif règle 3) : la
    # table douce qui porte les déclarations de versement posées par le
    # TRÉSORIER D'ÉQUIPE depuis SA maison « 💰 Versement » — le mode, le
    # montant, la précision et le « Reçu par » (la trésorerie de la
    # paroisse, direct ; la trésorerie du diocèse, avec le ✋ du
    # responsable paroissial). La trésorerie qui reçoit confirme dans SA
    # maison « 💰 Versement » — le registre ne dit réglé que par elle.
    # Ré-exécutable : rien d'existant ne bouge.
    c.execute("""CREATE TABLE IF NOT EXISTS cotis_versements_equipes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        equipe_id INTEGER,
        paroisse_id INTEGER,
        annee_debut INTEGER,
        montant INTEGER DEFAULT 0,
        precision TEXT,
        mode_paiement TEXT,
        dest_code TEXT,
        declare_le TEXT,
        declare_par TEXT,
        autorisation_etat TEXT,
        autorisation_le TEXT,
        autorisation_par TEXT,
        regle_le TEXT,
        regle_par TEXT,
        regle_dest TEXT,
        cree_le TEXT
    )""")

    # v7.16.9 — LE REPORT D'ÉCHÉANCE DE L'ABONNEMENT — RÉABONNEMENT (la
    # maison : « cette cotisation est aussi à échéance puisqu'il y a une
    # date butoir… il est impérieux de faire un report d'échéance ») : la
    # caisse de l'équipe accorde, membre par membre, une nouvelle date au-
    # delà du délai de rigueur — l'échéance qui répond pour CE membre
    # devient la sienne, et les conséquences de la clôture (plus équipier,
    # feuillets suspendus, MatLoc gelé) attendent la date REPORTÉE, pas
    # avant. Une table douce porte la trace : chaque accord est une ligne,
    # le DERNIER accord répond, le lever efface les accords vivants (les
    # lignes d'antan restent comme mémoire du registre). Ré-exécutable :
    # rien d'existant ne bouge. La base de production n'est JAMAIS touchée
    # par l'atelier : la table vit dans le code, elle naît chez l'hébergeur
    # au premier démarrage, comme les précédentes.
    c.execute("""CREATE TABLE IF NOT EXISTS cotis_reports_abo (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        membre_id INTEGER,
        annee_debut INTEGER,
        echeance_origine TEXT,
        echeance_reportee TEXT,
        motif TEXT,
        accordee_par_nom TEXT,
        accordee_par_role TEXT,
        pose_le TEXT
    )""")

    # --- 4. MIGRATION DE DONNÉES (évènements anciens) ---
    try:
        anciens_evts = c.execute("SELECT id, equipe_id FROM evenements WHERE equipe_id IS NOT NULL AND paroisse_id IS NULL AND diocese_id IS NULL").fetchall()
        for evt_id, eq_id in anciens_evts:
            existe = c.execute("SELECT id FROM evenement_equipes WHERE evenement_id=? AND equipe_id=?", (evt_id, eq_id)).fetchone()
            if not existe:
                c.execute("INSERT INTO evenement_equipes (evenement_id, equipe_id) VALUES (?, ?)", (evt_id, eq_id))
        commit_and_sync()
    except Exception as e:
        logger.warning(f"Erreur migration événements: {e}")

    # ATTENTION : Les UPDATE de renommage de statut sont retirés d'ici.
    # Les exécuter à chaque chargement fige la DB. Ils doivent être lancés MANUELLEMENT 
    # UNE SEULE FOIS dans un outil de gestion SQLite (comme DB Browser) si la base est ancienne.

# --- INITIALISATION AUTOMATIQUE ---
# On utilise un flag dans session_state pour s'assurer que ça ne tourne qu'UNE SEULE FOIS par session utilisateur
def setup_database():
    import streamlit as st
    if "db_initialized" not in st.session_state:
        init_tables_and_migrations()
        st.session_state.db_initialized = True

# Lancement au chargement du module
try:
    setup_database()
except Exception as e:
    logger.error(f"Erreur critique lors de l'initialisation de la DB: {e}")


# ======================================================================
# v7.8.17 — RÉPARATION CENTRALISÉE de la table intentions_equipes
# ======================================================================
# Les bases distantes (Turso / Streamlit Cloud) créées par un brouillon
# antérieur à la v7.8.14 peuvent manquer de N'IMPORTE QUELLE colonne — et
# le `except` muet de l'onglet équipe masquait l'erreur réelle (aucune trace
# dans les journaux). Cette fonction, appelée par les 2 vues avant toute
# lecture/écriture des intentions :
#   1. SONDE la lecture complète (exactement celle des vues) ;
#   2. en cas d'échec : crée la table si absente + ALTER doux de CHAQUE
#      colonne attendue (idempotent, « duplicate column » ignoré) ;
#   3. re-sonde ; si ça échoue encore, RECRÉE la connexion partagée (cache
#      de statements préparés périmé après ALTER) et sonde une 3e fois ;
#   4. JOURNALISE chaque incident — fini les erreurs invisibles.
_COLONNES_INTENTIONS = (
    "equipe_id INTEGER",
    "texte TEXT",
    "auteur_nom TEXT",
    "auteur_contact TEXT",
    "anonyme INTEGER DEFAULT 0",
    "jour_naissance INTEGER",
    "statut TEXT DEFAULT 'recue'",
    "date_soumission TEXT",
    "date_statut TEXT",
)
_SELECT_INTENTIONS = ("SELECT id, equipe_id, texte, auteur_nom, auteur_contact, "
                      "anonyme, jour_naissance, statut, date_soumission, date_statut "
                      "FROM intentions_equipes LIMIT 1")


def verifier_reparer_intentions():
    """Sonde la table intentions_equipes et la répare si nécessaire (v7.8.17).
    Ne fait RIEN (1 seule petite lecture) quand tout est en ordre."""
    try:
        c.execute(_SELECT_INTENTIONS).fetchone()
        return  # lecture OK : rien à faire
    except Exception as e_probe:
        logger.warning(f"intentions_equipes : sonde en échec ({e_probe}) — réparation")
    # --- Réparation structurelle ---
    try:
        c.execute("""CREATE TABLE IF NOT EXISTS intentions_equipes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        equipe_id INTEGER NOT NULL,
                        texte TEXT NOT NULL,
                        auteur_nom TEXT,
                        auteur_contact TEXT,
                        anonyme INTEGER DEFAULT 0,
                        jour_naissance INTEGER,
                        statut TEXT DEFAULT 'recue',
                        date_soumission TEXT,
                        date_statut TEXT)""")
        for _col in _COLONNES_INTENTIONS:
            try:
                c.execute("ALTER TABLE intentions_equipes ADD COLUMN " + _col)
            except Exception as e_col:
                if "duplicate column" not in str(e_col).lower():
                    logger.warning(f"intentions_equipes : ALTER « {_col} » ignoré ({e_col})")
        commit_and_sync()
    except Exception as e_rep:
        logger.error(f"intentions_equipes : réparation impossible ({e_rep})")
        return
    # --- Re-sonde ; cache périmé → reconnexion partagée puis 3e sonde ---
    try:
        c.execute(_SELECT_INTENTIONS).fetchone()
    except Exception as e2:
        logger.warning(f"intentions_equipes : sonde encore en échec ({e2}) — reconnexion partagée")
        global conn
        try:
            conn, _ = create_connection()
            c.cursor = conn.cursor()
            c.execute(_SELECT_INTENTIONS).fetchone()
        except Exception as e3:
            logger.error(f"intentions_equipes : toujours en échec après reconnexion ({e3})")


# ======================================================================
# v7.9.0 — LA CHAÎNE DE PRIÈRE UNIVERSELLE
# ======================================================================
# Le fidèle qui confie une intention devient « le prochain » de celui qui
# prie : dans « 🕯️ Un jour, une dizaine », la dernière intention de chaque
# mystère (« Intention du prochain dans la chaine de prière ») devient
# DYNAMIQUE et porte une vraie intention.
#
# Le choix de la source est fait par la paroisse (onglet « 🙏 Coins des
# Intentions » de « 📌 Suivi et Agenda ») et mémorisé dans la table
# `parametres` :
#   chaine_mode       = 'recues' (1er choix) | 'en_priere' (2e) | 'universelle' (3e)
#   chaine_universelle= texte choisi parmi INTENTIONS_UNIVERSELLES, ou
#                       'rotation' (rotation quotidienne des trois)
#
# Règle d'or : « Un visiteur ne doit pas pouvoir prier son intention » —
# le jour de naissance saisi à la soumission (colonne jour_naissance) sert
# de clé discrète : quand le visiteur égrène sa dizaine (même jour saisi au
# livret), ses PROPRES intentions sont écartées du tirage.
INTENTIONS_UNIVERSELLES = (
    "La Paix dans le monde",
    "Le Sacrement de la réconciliation",
    "La gestion juste et durable de la ressource vitale : l’eau",
)

_REGLE_20_JOURS = ("NB : une intention prise en charge reste en prière au minimum "
                   "20 jours (20 mystères), sinon jusqu’à la prochaine prière mensuelle.")


def get_parametre(cle, defaut=None):
    """Lit un réglage dans la table parametres (v7.9.0). Tolérant : base
    ancienne sans table → valeur par défaut."""
    try:
        r = c.execute("SELECT valeur FROM parametres WHERE cle=?", (cle,)).fetchone()
        return r[0] if r and r[0] is not None else defaut
    except Exception:
        return defaut


def set_parametre(cle, valeur):
    """Écrit (upsert) un réglage dans la table parametres (v7.9.0)."""
    c.execute("""CREATE TABLE IF NOT EXISTS parametres (
                    cle TEXT PRIMARY KEY,
                    valeur TEXT)""")
    c.execute("INSERT INTO parametres (cle, valeur) VALUES (?, ?) "
              "ON CONFLICT(cle) DO UPDATE SET valeur=excluded.valeur", (cle, str(valeur)))
    commit_and_sync()


# ======================================================================
# v7.10.1 — LA RÈGLE D'OR POUR LES MEMBRES AUSSI
# ======================================================================
# « Personne ne prie sa propre intention. » Jusqu'ici la règle protégeait
# le VISITEUR (son jour de naissance écartait ses intentions à lui) ; côté
# MEMBRE la règle ne le protégeait pas : une intention notée en face de
# son N° dans la chaîne de séance revenait devant LUI dans sa propre
# dizaine. Désormais la fiche du membre (son MatLoc) donne son jour de
# naissance ET son nom : ses propres intentions lui sont masquées — au
# tirage principal comme dans le surplus — et une intention reçue qui se
# révélerait être la sienne n'est pas gardée attachée.


def _nom_cle(nom):
    """Clé de comparaison d'un nom (v7.10.1) : espaces réduits, minuscules,
    mots REMIS EN ORDRE — « Odette ONIBONKOU », « ONIBONKOU Odette » et
    « odette  onibonkou » sont le même nom (la fiche porte « Prénom Nom »,
    la chaîne de séance note « Nom Prénom » : l'ordre ne doit pas tromper
    la règle d'or)."""
    return " ".join(sorted(t.lower() for t in str(nom or "").split()))


_FICHES_MEMBRES = {}


def fiche_membre(matloc):
    """(jour_de_naissance, nom_complet) du membre porteur de ce MatLoc
    (v7.10.1) — la règle d'or côté membre. Le jour vient de la date de
    naissance de la fiche (« 1990-05-17 » ou « 17/05/1990 » → 17) ;
    le nom complet joint prénom et nom. Mémoire du processus : une seule
    lecture par MatLoc (une fiche ne change pas pendant la visite).
    Retourne (None, None) quand la fiche est inconnue ou muette."""
    _k = str(matloc or "").upper().strip()
    if not _k:
        return (None, None)
    if _k not in _FICHES_MEMBRES:
        _fiche = (None, None)
        try:
            _r = c.execute("""SELECT date_naissance, prenom, nom
                              FROM membres WHERE matloc=? LIMIT 1""",
                           (_k,)).fetchone()
            if _r:
                _jour = None
                _s = str(_r[0] or "").strip()
                for _tranche in (slice(8, 10), slice(0, 2)):
                    # « 1990-05-17… » → 17, ou « 17/05/1991 » → 17 —
                    # la tranche n'est gardée que si elle dit un vrai jour
                    if len(_s) >= 10 and _s[_tranche].isdigit():
                        _v = int(_s[_tranche])
                        if 1 <= _v <= 31:
                            _jour = _v
                            break
                if _jour is not None and not (1 <= _jour <= 31):
                    _jour = None
                _nomc = " ".join(x for x in (str(_r[1] or "").strip(),
                                             str(_r[2] or "").strip()) if x)
                _fiche = (_jour, _nomc or None)
                # Seule une fiche TROUVÉE est retenue : un MatLoc encore
                # inconnu (membre créé à l'instant) reste interrogable.
                _FICHES_MEMBRES[_k] = _fiche
        except Exception as e:
            logger.warning(f"fiche_membre : {e!r}")
    return _FICHES_MEMBRES.get(_k, (None, None))


def _est_propre_a(qui, auteur, jour_ligne, nom_exclu, jour_exclu):
    """1 si cette intention (qui / auteur / jour de naissance notés sur la
    ligne) appartient AU LECTEUR lui-même (v7.10.1) : le nom correspond à
    celui de sa fiche, ou son jour de naissance correspond à celui noté
    sur l'intention. La règle d'or : personne ne prie la sienne."""
    if nom_exclu:
        _cible = _nom_cle(nom_exclu)
        if _cible and (_nom_cle(qui) == _cible or _nom_cle(auteur) == _cible):
            return 1
    if (jour_exclu is not None and jour_ligne is not None
            and int(jour_ligne) == int(jour_exclu)):
        return 1
    return 0


def intention_du_prochain_detail(jour_visiteur=None, matloc=None):
    """Retourne (TEXTE, QUI) de l'« intention du prochain » à porter dans la
    dizaine du jour (v7.9.0), selon le choix enregistré par la paroisse :
      1er choix  → les intentions RECUES pas encore prises en charge ;
      2e choix   → les intentions PRISES EN CHARGE (en prière) ;
      3e choix   → une intention universelle de l'Église (fixe ou rotation
                   quotidienne).
    La chaîne est UNIVERSELLE : elle puise dans les intentions confiées à
    toutes les équipes, quel que soit le contexte paroissial du visiteur.
    jour_visiteur = jour de naissance du lecteur (1-31) : ses propres
    intentions lui sont masquées — personne ne prie sa propre intention.
    QUI (v7.9.1) donne la personne INTERCÉDÉE, telle que le livret l'affiche :
      None        → intention universelle (« intercède : … ») ;
      'cet anonyme' → intention anonyme (« intercède pour cet anonyme : … ») ;
      'Prénom Nom'  → intention signée (« intercède pour Prénom Nom : … »).
    v7.9.1 — tirage SELON LE N° MÉD. du lecteur : chaque lecteur reçoit
    l'intention placée à son rang, au sein d'une fenêtre de 20 jours.
    v7.9.4 — LA RÉSERVE SEULE NOURRIT LE TIRAGE (les responsables y placent
    UNE intention par N° méd. ; les intentions confiées dans la journée
    l'entretiennent chaque lendemain, au hasard) et L'INTENTION REÇUE
    S'ATTACHE à son lecteur (matloc du membre, ou N° méd. du visiteur) :
    il la retrouve à chaque dizaine de SA période — 20 jours, ou période
    désignée du membre — même si la réserve se renouvelle entre-temps.
    En cas d'intention indisponible, la chaîne ne se casse jamais : elle
    retombe sur « La Paix dans le monde » (QUI = None)."""
    _secours = (INTENTIONS_UNIVERSELLES[0], None)
    try:
        # v7.9.4 — les intentions de la veille entrent d'abord en réserve
        traiter_intentions_du_jour()
        # v7.9.10 — le réveil de la publication : les intentions dont
        # l'heure est venue (00h00 du jour suivant leur entrée en réserve)
        # deviennent visibles dans la chaîne
        publier_reserve_due()
        mode = get_parametre("chaine_mode", "recues")
        if mode == "universelle":
            choix = get_parametre("chaine_universelle", INTENTIONS_UNIVERSELLES[0])
            if choix == "rotation":
                # rotation quotidienne (jour de l'année) : les trois intentions
                # universelles se relaient chaque jour.
                return (INTENTIONS_UNIVERSELLES[date.today().timetuple().tm_yday % 3], None)
            return ((choix if choix in INTENTIONS_UNIVERSELLES else _secours[0]), None)
        # v7.10.1 — LA RÈGLE D'OR POUR TOUS : le lecteur (visiteur par son
        # jour, membre par sa fiche — jour ET nom) ne doit jamais recevoir
        # la sienne. Ces deux clés suivent tout le tirage ci-dessous.
        _jour_exclu = None
        _nom_exclu = None
        if matloc:
            _jour_exclu, _nom_exclu = fiche_membre(matloc)
        elif jour_visiteur is not None:
            _jour_exclu = int(jour_visiteur)
        # v7.9.4 — L'ATTACHEMENT D'ABORD : l'intention déjà reçue reste LA
        # SIENNE pendant toute sa période (membre : période désignée ;
        # visiteur : 20 jours), quel que soit le renouvellement de la réserve.
        # v7.10.1 — sauf si cette intention attachée se révèle être la
        # PROPRE intention du lecteur (reçue avant la règle d'or) : elle
        # n'est pas montrée, le tirage poursuit et la remplace tout seul.
        _cle = None
        if matloc:
            _cle = "M:" + str(matloc)
        elif jour_visiteur is not None:
            _n = _numero_med_normale(jour_visiteur)
            _cle = ("J:" + str(_n)) if _n else None
        # v7.13.0 — LE MEMBRE PASSE D'ABORD PAR SA CHAÎNE : l'intention EN
        # PLACE au N° méd. de son prochain (la ⛓️ chaîne de la dernière
        # séance est PRIORITAIRE dans l'intention du prochain, et le
        # remplacement se voit aussitôt), puis son HÉRITAGE (l'intention
        # portée à sa dernière présence physique, gardée jusqu'à son retour),
        # puis SON propre N° méd. La réserve de SON équipe seule le nourrit :
        # une intention de la chaîne d'une autre équipe ne peut pas lui
        # parvenir, quand bien même les N° méd. seraient identiques.
        _eq = None
        if matloc and jour_visiteur is None:
            _eq, _num, _slot, _pnom = contexte_chaine_membre(matloc)
            # 1) EN CHAÎNE — l'intention du prochain, relue à chaque ouverture.
            if _slot is not None:
                try:
                    _res = intention_reserve_pour_numero(
                        _slot, jour_exclu=_jour_exclu, nom_exclu=_nom_exclu,
                        equipe_id=_eq, en_place=True)
                except Exception as e:
                    logger.warning(f"intention_du_prochain : chaîne du membre ({e!r})")
                    _res = None
                if _res and str(_res[0] or "").strip():
                    return (str(_res[0]).strip(), _res[1])
            # 2) L'HÉRITAGE — posé à l'enregistrement de la séance, sans échéance.
            if _cle:
                _att = prochain_attache(_cle)
                if _att and str(_att[0] or "").strip():
                    if not _est_propre_a(_att[1], None, None, _nom_exclu, _jour_exclu):
                        return (_att[0], _att[1])
            # 3) SON PROPRE N° MÉD. — présent spirituellement sans héritage,
            #    ou prochain qui n'a pas (encore) d'intention en place.
            if _num is not None:
                try:
                    _res = intention_reserve_pour_numero(
                        _num, jour_exclu=_jour_exclu, nom_exclu=_nom_exclu,
                        equipe_id=_eq)
                except Exception as e:
                    logger.warning(f"intention_du_prochain : réserve du membre ({e!r})")
                    _res = None
                if _res and str(_res[0] or "").strip():
                    if _cle:
                        attribuer_prochain(_cle, _res[0], _res[1], numero_med=_num)
                    return (str(_res[0]).strip(), _res[1])
        elif _cle:
            _att = prochain_attache(_cle)
            if _att and str(_att[0] or "").strip():
                if not _est_propre_a(_att[1], None, None, _nom_exclu, _jour_exclu):
                    return (_att[0], _att[1])
        # LA RÉSERVE (v7.9.3, affinée v7.9.4) : l'intention placée au N° méd.
        # du lecteur — la règle d'or l'y protège aussi de la sienne.
        if jour_visiteur is not None:
            try:
                _res = intention_reserve_pour_numero(jour_visiteur,
                                                     jour_exclu=jour_visiteur)
                if _res and str(_res[0] or "").strip():
                    if _cle:
                        attribuer_prochain(_cle, _res[0], _res[1],
                                           numero_med=_numero_med_normale(jour_visiteur))
                    return (str(_res[0]).strip(), _res[1])
            except Exception as e:
                logger.warning(f"intention_du_prochain : réserve N° méd. ({e!r})")
        statut = "en_priere" if mode == "en_priere" else "recue"
        # v7.13.0 — le membre reçoit le secours de SON équipe (et des
        # intentions sans équipe) : la boîte d'une autre équipe ne lui parle pas.
        _ph_eq, _prm_eq = "", []
        if matloc and _eq:
            _ph_eq = " AND (equipe_id IS NULL OR equipe_id=?)"
            _prm_eq = [_eq]
        lignes = c.execute(f"""SELECT texte, jour_naissance, auteur_nom, anonyme
                              FROM intentions_equipes
                              WHERE statut=? AND TRIM(COALESCE(texte,'')) != ''{_ph_eq}
                              ORDER BY date_soumission ASC, id ASC""",
                          (statut, *_prm_eq)).fetchall()
        admissibles = []
        for _txt, _jn, _nom, _anon in lignes:
            # La règle d'or : le lecteur ne prie jamais sa propre intention
            # (v7.10.1 — pour le membre aussi : jour ET nom de sa fiche).
            if _est_propre_a(None, _nom, _jn, _nom_exclu, _jour_exclu):
                continue
            if _anon:
                qui = "cet anonyme"
            else:
                qui = str(_nom or "").strip() or "notre prochain"
            admissibles.append((str(_txt).strip(), qui))
        if admissibles:
            if jour_visiteur is not None and len(admissibles) > 1:
                # Fenêtre glissante de 20 jours : le rang du lecteur (N° méd.)
                # désigne SON intention, stable pendant toute la période.
                _cycle = (date.today() - date(2024, 1, 1)).days // 20
                _i = (int(jour_visiteur) - 1 + _cycle) % len(admissibles)
            else:
                _i = 0
            if _cle:
                attribuer_prochain(_cle, admissibles[_i][0], admissibles[_i][1],
                                   numero_med=_numero_med_normale(jour_visiteur))
            return admissibles[_i]
    except Exception as e:
        logger.warning(f"intention_du_prochain : tirage impossible ({e!r}) — secours")
    return _secours


def intention_du_prochain(jour_visiteur=None):
    """TEXTE seul de l'intention du prochain (v7.9.0, compat) — voir
    intention_du_prochain_detail() pour la version (texte, qui) v7.9.1."""
    return intention_du_prochain_detail(jour_visiteur)[0]


# ======================================================================
# v7.9.1 — RÈGLE DU LENDEMAIN + UNICITÉ PAR NUMÉRO
# ======================================================================
# « Les visiteurs du jour ont leurs intentions prises en charge au
# lendemain de la réception, pour 20 jours » — le balayage tourne au fil
# des pages (onglet équipe, onglet paroisse) et bascule chaque intention
# reçue J en « en prière » à J+1, date_statut étant datée AU LENDEMAIN
# (le décompte J+X/20 ne dépend pas du moment du balayage).
#
# « Un même numéro de téléphone ne peut avoir 2 intentions prises en
# charge » — vérifié à la soumission ET au balayage : un contact qui porte
# déjà une intention « en prière » n'en voit pas une seconde basculer
# (elle attend l'archivage de la première).


def _contact_cle(contact):
    """Clé de comparaison d'un contact (v7.9.1) : espaces/tirets/points retirés,
    indicatif +225 / 00 225 unifié, casse minuscule — « +225 07 00 11 11 22 »
    et « 0700111122 » sont le même numéro."""
    _k = "".join(str(contact or "").split()).replace("-", "").replace(".", "")
    _k = _k.replace("(", "").replace(")", "").lower()
    if _k.startswith("+"):
        _k = _k[1:]
    if _k.startswith("00"):
        _k = _k[2:]
    if _k.startswith("225"):
        _k = _k[3:]
    return _k


def contact_en_priere(contact):
    """RÈGLE D'UNICITÉ (v7.9.1) : retourne 1 si ce contact porte déjà une
    intention « en prière » (prise en charge), 0 sinon (libre)."""
    cle = _contact_cle(contact)
    if not cle:
        return 0
    try:
        if not c.execute("SELECT COUNT(*) FROM intentions_equipes "
                         "WHERE statut='en_priere'").fetchone()[0]:
            return 0
        for (ct,) in c.execute("SELECT auteur_contact FROM intentions_equipes "
                               "WHERE statut='en_priere' AND auteur_contact IS NOT NULL").fetchall():
            if _contact_cle(ct) == cle:
                return 1
    except Exception as e:
        logger.warning(f"contact_en_priere : {e!r}")
    return 0


def prise_en_charge_automatique():
    """RÈGLE DU LENDEMAIN (v7.9.1) : bascule en « en prière » toute intention
    reçue dont le lendemain de la réception est atteint ou dépassé, pour
    20 jours (20 mystères) ; date_statut = date_soumission + 1 jour. La
    règle d'unicité s'applique aussi ici : un contact qui porte déjà une
    intention en prière n'en voit pas une seconde basculer — elle attendra
    l'archivage de la première. Tolérante : toute erreur est journalisée
    sans jamais casser la page qui l'appelle."""
    try:
        _auj = date.today().isoformat()
        _deja = {_contact_cle(ct) for (ct,) in c.execute(
            "SELECT auteur_contact FROM intentions_equipes "
            "WHERE statut='en_priere' AND auteur_contact IS NOT NULL").fetchall()}
        _deja.discard("")
        _attente = c.execute("""SELECT id, auteur_contact FROM intentions_equipes
                                WHERE statut='recue'
                                  AND date_soumission IS NOT NULL
                                  AND TRIM(date_soumission) != ''
                                  AND date(date_soumission, '+1 day') <= ?
                                ORDER BY date_soumission ASC, id ASC""",
                             (_auj,)).fetchall()
        _vus = set()
        _n = 0
        for _iid, _ct in _attente:
            _cle = _contact_cle(_ct)
            if _cle and (_cle in _deja or _cle in _vus):
                continue  # unicité : ce contact porte déjà son intention
            c.execute("UPDATE intentions_equipes SET statut='en_priere', "
                      "date_statut=date(date_soumission, '+1 day') WHERE id=?", (_iid,))
            if _cle:
                _vus.add(_cle)
            _n += 1
        if _n:
            commit_and_sync()
            logger.info(f"prise_en_charge_automatique : {_n} intention(s) "
                        "passée(s) « en prière » (règle du lendemain)")
    except Exception as e:
        logger.warning(f"prise_en_charge_automatique : {e!r}")


def jours_depuis(d_iso):
    """Nombre de jours écoulés depuis une date ISO (tolérant : None/illisible → 0)."""
    try:
        d = safe_date(d_iso) if "safe_date" in globals() else None
        if d is None:
            from datetime import date as _d
            d = _d.fromisoformat(str(d_iso))
        return max(0, (date.today() - d).days) if d else 0
    except Exception:
        return 0


# ======================================================================
# v7.9.2 — LA CHAÎNE EN DIRECT : JOURNAL DES DIZAINES
# ======================================================================
# « Y a-t-il une possibilité de savoir si un membre / un visiteur fait sa
# dizaine ? » — OUI : le pointage « ✅ J'ai égrené ma dizaine aujourd'hui »
# en fin de livre (« 🕯️ Un jour, une dizaine ») enregistre la participation
# du jour. Principe d'honnêteté : le pointage part du LIVRE — il atteste
# d'une dizaine égrenée DANS l'application, pas d'une promesse.
#
#   - Membre   : identifié par son matloc → 1 pointage/jour (UNIQUE),
#                visible à son responsable (qui a fait / qui n'a pas fait).
#   - Visiteur : aucune identité fiable → 1 « passage » par session et par
#                jour (comptage global, sans nom).


# v7.10.1 — LES TABLES RECONNUES UNE FOIS POUR TOUTE LA JOURNÉE D'OUVERTURE :
# chaque contrôle doux (« cette table existe-t-elle ? ») repartait à CHAQUE
# page, chez l'hébergeur en allers-retours lointains — jusqu'à vingt
# tentatives perdues rien qu'à l'entrée dans la dizaine : c'était la
# lenteur ressentie à l'ouverture de l'Espace et au clic « Égrener la
# dizaine ». Désormais la vérification complète ne se pose qu'UNE FOIS par
# processus ; ensuite la maison connaît ses murs par cœur.
_TABLES_RECONNUES = set()


def _table_reconnue(nom_table):
    """1 si la table a déjà été vérifiée présente dans CE processus."""
    return nom_table in _TABLES_RECONNUES


def _table_averee(nom_table):
    """Note que la table a été vérifiée (présente ou posée) ce processus."""
    _TABLES_RECONNUES.add(nom_table)


def _assurer_dizaines_journal():
    """Création douce de dizaines_journal (bases distantes anciennes)."""
    if _table_reconnue("dizaines_journal"):
        return
    try:
        c.execute("SELECT id FROM dizaines_journal LIMIT 1")
    except Exception:
        c.execute("""CREATE TABLE IF NOT EXISTS dizaines_journal (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        matloc TEXT,
                        nom TEXT,
                        type TEXT DEFAULT 'membre',
                        jrnais INTEGER,
                        equipe_id INTEGER,
                        paroisse_id INTEGER,
                        jour TEXT,
                        heure TEXT,
                        UNIQUE(matloc, jour))""")
        commit_and_sync()
    _table_averee("dizaines_journal")


def dizaine_deja_pointee(matloc=None):
    """1 si ce membre a déjà pointé sa dizaine aujourd'hui, 0 sinon."""
    if not matloc:
        return 0
    try:
        _assurer_dizaines_journal()
        return 1 if c.execute(
            "SELECT 1 FROM dizaines_journal WHERE matloc=? AND jour=? LIMIT 1",
            (matloc, date.today().isoformat())).fetchone() else 0
    except Exception as e:
        logger.warning(f"dizaine_deja_pointee : {e!r}")
        return 0


def pointer_dizaine(matloc=None, nom=None, jrnais=None, equipe_id=None,
                    paroisse_id=None, est_membre=True):
    """Enregistre la dizaine du jour (v7.9.2). Retourne (statut, message)
    avec statut dans {'ok', 'deja', 'erreur'} — le même membre ne peut
    pointer qu'UNE fois par jour (UNIQUE(matloc, jour)). Les visiteurs
    (est_membre=False) sont comptés comme passages sans nom."""
    try:
        _assurer_dizaines_journal()
        _jour = date.today().isoformat()
        if est_membre:
            if not matloc:
                return ("erreur", "Membre non identifié.")
            if dizaine_deja_pointee(matloc):
                return ("deja", "📿 Merci Sainte Mère de Dieu pour ton aide de ce jour ! — À demain! 🕊️")
            c.execute("""INSERT INTO dizaines_journal
                         (matloc, nom, type, jrnais, equipe_id, paroisse_id, jour, heure)
                         VALUES (?, ?, 'membre', NULL, ?, ?, ?, ?)""",
                      (matloc, nom or None, equipe_id, paroisse_id, _jour,
                       datetime.now().strftime("%H:%M")))
        else:
            c.execute("""INSERT INTO dizaines_journal
                         (matloc, nom, type, jrnais, equipe_id, paroisse_id, jour, heure)
                         VALUES (NULL, NULL, 'visiteur', ?, ?, ?, ?, ?)""",
                      (jrnais, equipe_id, paroisse_id, _jour,
                       datetime.now().strftime("%H:%M")))
        commit_and_sync()
        return ("ok", "📿 Ta dizaine est capitale pour la chaîne — Merci pour ta fidélité! — À demain! 🕊️")
    except Exception as e:
        logger.warning(f"pointer_dizaine : {e!r}")
        return ("erreur", "Le pointage n'a pas pu être enregistré — réessayez.")


def stats_dizaines_jour(jour=None, equipe_id=None):
    """Comptages du jour (v7.9.2) : (membres, visiteurs, liste_membres).
    equipe_id filtre les membres sur une équipe (les visiteurs restent
    globaux — ils n'appartiennent à aucune équipe)."""
    _jour = jour or date.today().isoformat()
    try:
        _assurer_dizaines_journal()
        _ph, _prm = ("AND equipe_id=?", [equipe_id]) if equipe_id else ("", [])
        _mbrs = c.execute(f"""SELECT nom, matloc, heure FROM dizaines_journal
                              WHERE type='membre' AND jour=? {_ph}
                              ORDER BY heure ASC""", (_jour, *_prm)).fetchall()
        _vis = c.execute("SELECT COUNT(*) FROM dizaines_journal "
                         "WHERE type='visiteur' AND jour=?", (_jour,)).fetchone()[0]
        return (len(_mbrs), _vis, _mbrs)
    except Exception as e:
        logger.warning(f"stats_dizaines_jour : {e!r}")
        return (0, 0, [])


def serie_dizaines(nb_jours=7, equipe_id=None):
    """[(jour, membres, visiteurs)] des N derniers jours (v7.9.2), le plus
    ancien d'abord — pour la courbe des responsables."""
    try:
        _assurer_dizaines_journal()
        _ph, _prm = ("AND equipe_id=?", [equipe_id]) if equipe_id else ("", [])
        _deb = date.fromordinal(date.today().toordinal() - nb_jours + 1).isoformat()
        rows = c.execute(f"""SELECT jour,
                             SUM(CASE WHEN type='membre' THEN 1 ELSE 0 END),
                             SUM(CASE WHEN type='visiteur' THEN 1 ELSE 0 END)
                             FROM dizaines_journal WHERE jour>=? {_ph}
                             GROUP BY jour ORDER BY jour ASC""",
                          (_deb, *_prm)).fetchall()
        _map = {r[0]: (r[1] or 0, r[2] or 0) for r in rows}
        _serie = []
        for _i in range(nb_jours):
            _d = date.fromordinal(date.today().toordinal() - nb_jours + 1 + _i).isoformat()
            _mv, _vv = _map.get(_d, (0, 0))
            _serie.append((_d, _mv, _vv))
        return _serie
    except Exception as e:
        logger.warning(f"serie_dizaines : {e!r}")
        return [(date.fromordinal(date.today().toordinal() - nb_jours + 1 + i).isoformat(), 0, 0)
                for i in range(nb_jours)]


def tableau_pointages_equipe(nb_jours=14, equipe_id=None):
    """📋 LE TABLEAU DE LA CHAÎNE (v7.9.11) — la grille jour × membre des
    nb_jours derniers jours : « ✅ » dans la case du membre qui a égrené sa
    méditation ce jour-là, vide sinon. La ligne du jour vit en tête ; à
    00h00 elle s'archive d'elle-même et les lignes passées demeurent
    consultables à souhait (le journal complet est relu, rien n'est
    jamais effacé). Retourne (jours, membres, grille, totaux) :
      jours   → [iso, ...] du plus récent au plus ancien ;
      membres → [(matloc, libellé), ...] des actifs, ordre alphabétique
                (libellés rendus uniques si deux prénoms se ressemblent) ;
      grille  → {(jour, matloc), …} — l'ensemble des cases cochées ;
      totaux  → {matloc: n} — les ✅ de la période, membre par membre."""
    try:
        _assurer_dizaines_journal()
        _fin = date.today()
        _deb = date.fromordinal(_fin.toordinal() - nb_jours + 1)
        _ph, _prm = ("AND equipe_id=?", [equipe_id]) if equipe_id else ("", [])
        _cases = c.execute(f"""SELECT jour, matloc FROM dizaines_journal
                               WHERE type='membre' AND jour>=? {_ph}""",
                           (_deb.isoformat(), *_prm)).fetchall()
        _grille = {(str(r[0]), str(r[1]).upper().strip()) for r in _cases
                   if r[0] and r[1]}
        _membres = [(str(m[0]).upper().strip(),
                     (f"{m[2] or ''} {m[1] or ''}".strip() or "Membre"))
                    for m in c.execute(
                        """SELECT matloc, nom, prenom FROM membres
                           WHERE equipe_id=? AND statut='actif'
                           ORDER BY nom, prenom""", (equipe_id,)).fetchall()
                    if m[0]]
        # libellés uniques (deux prénoms identiques dans la même équipe)
        _vus, _membres_uniq = {}, []
        for _mat, _lib in _membres:
            _n = _vus.get(_lib, 0) + 1
            _vus[_lib] = _n
            _membres_uniq.append((_mat, _lib if _n == 1 else f"{_lib} ({_n})"))
        _jours = [date.fromordinal(_fin.toordinal() - _i).isoformat()
                  for _i in range(nb_jours)]
        _totaux = {m: 0 for m, _ in _membres_uniq}
        for (_j, _m) in _grille:
            if _m in _totaux:
                _totaux[_m] += 1
        return (_jours, _membres_uniq, _grille, _totaux)
    except Exception as e:
        logger.warning(f"tableau_pointages_equipe : {e!r}")
        return ([], [], {}, {})


def tableau_pointages_visiteurs(nb_jours=14):
    """🔥 LE TABLEAU DES VISITEURS (v7.9.11) — les passages anonymes,
    jour par jour, sur les nb_jours derniers jours. Les visiteurs
    n'appartiennent à aucune équipe : la comptée demeure globale (elle
    est la communauté toute entière). Retourne [(jour, n_visiteurs), …]
    du plus récent au plus ancien."""
    try:
        _serie = serie_dizaines(nb_jours)          # (jour, membres, visiteurs)
        return [(j, vv) for (j, _mv, vv) in reversed(_serie)]
    except Exception as e:
        logger.warning(f"tableau_pointages_visiteurs : {e!r}")
        return []


def compteur_dizaines_mois(matloc):
    """Nombre de dizaines pointées CE MOIS par un membre (v7.9.2) + série
    des derniers jours consécutifs (flamme 📿)."""
    try:
        _assurer_dizaines_journal()
        _deb = date.today().replace(day=1).isoformat()
        _n = c.execute("SELECT COUNT(*) FROM dizaines_journal "
                       "WHERE matloc=? AND jour>=?", (matloc, _deb)).fetchone()[0]
        _flamme = 0
        for _i in range(0, 60):
            _d = date.fromordinal(date.today().toordinal() - _i).isoformat()
            if c.execute("SELECT 1 FROM dizaines_journal WHERE matloc=? AND jour=? LIMIT 1",
                         (matloc, _d)).fetchone():
                _flamme += 1
            else:
                break
        return (_n, _flamme)
    except Exception as e:
        logger.warning(f"compteur_dizaines_mois : {e!r}")
        return (0, 0)


def serie_dizaines_membre(matloc, nb_jours=14):
    """v7.13.0 — LA MÉMOIRE DU TABLEAU DU MEMBRE : [(jour ISO, 1/0)] de ses
    dizaines pointées sur les nb_jours derniers jours, le plus ancien
    d'abord — sa propre ligne du 📋 tableau de la chaîne, pour la carte
    dorée du fil de l'actualité."""
    try:
        _assurer_dizaines_journal()
        _deb = date.fromordinal(date.today().toordinal() - int(nb_jours) + 1).isoformat()
        _rows = c.execute("""SELECT jour FROM dizaines_journal
                              WHERE matloc=? AND jour>=? AND type='membre'""",
                          (str(matloc), _deb)).fetchall()
        _faits = {r[0] for r in _rows}
        _serie = []
        for _i in range(int(nb_jours)):
            _d = date.fromordinal(date.today().toordinal() - int(nb_jours) + 1 + _i).isoformat()
            _serie.append((_d, 1 if _d in _faits else 0))
        return _serie
    except Exception as e:
        logger.warning(f"serie_dizaines_membre : {e!r}")
        return [(date.fromordinal(date.today().toordinal() - int(nb_jours) + 1 + i).isoformat(), 0)
                for i in range(int(nb_jours))]


# ======================================================================
# v7.9.3 — LA RÉSERVE D'INTENTIONS PAR N° MÉD. · v7.9.4 — UNE PAR N°
# ======================================================================
# « Les visiteurs du jour reçoivent les intentions de leurs prochains selon
# leurs N° méd. et méditent avec sur 20 jours. Que chacun ait sa dernière
# intention selon son N° méd. » — v7.9.4 précise le modèle :
#   • UNE SEULE intention par N° méd. (les 20 emplacements de la réserve) ;
#   • la réserve nourrit l'« intention du prochain » du livret ;
#   • les intentions confiées dans la journée sont d'abord recueillies dans
#     la ZONE DU JOUR (intentions_du_jour) — harmonisées à l'avance ;
#   • le LENDEMAIN, chacune entre dans la réserve en remplaçant, au HASARD,
#     l'une des intentions en place (l'ancienne passe active=0, gardée en
#     historique) — si les demandes abondent, le stock tournant de chaque
#     N° méd. s'élargit d'autant (quota augmenté) ;
#   • l'intention reçue S'ATTACHE à son lecteur (attributions_prochain) :
#     période désignée du membre / 20 jours du visiteur, même si la
#     réserve se renouvelle entre-temps.

OBJECTIF_RESERVE = 1    # v7.9.4 — UNE intention par N° méd.


def _assurer_table_reserve():
    """Création douce de intentions_reserve (bases distantes anciennes).
    v7.9.4 — les colonnes active/qui/jour_naissance sont ajoutées en ALTER
    doux (idempotent) : une base Cloud née avant v7.9.4 doit rester lisible.
    v7.10.1 — le contrôle complet ne se pose qu'UNE FOIS par processus
    (la lenteur des pages venait de ces allers-retours répétés)."""
    if _table_reconnue("intentions_reserve"):
        return
    try:
        c.execute("SELECT id FROM intentions_reserve LIMIT 1")
    except Exception:
        try:
            c.execute("""CREATE TABLE IF NOT EXISTS intentions_reserve (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            numero_med INTEGER NOT NULL,
                            texte TEXT NOT NULL,
                            auteur_nom TEXT,
                            equipe_id INTEGER,
                            paroisse_id INTEGER,
                            date_ajout TEXT,
                            active INTEGER DEFAULT 1,
                            qui TEXT,
                            jour_naissance INTEGER)""")
            commit_and_sync()
        except Exception as e:
            logger.warning(f"_assurer_table_reserve : {e!r}")
    # v7.12.0 — auteur_contact : le contact laissé par le fidèle (WhatsApp /
    # e-mail) voyage avec son intention en réserve — c'est lui qui permet
    # d'alerter le visiteur de la chaîne sur son téléphone (rappels 4×/jour).
    for _col in ("active INTEGER DEFAULT 1", "qui TEXT", "jour_naissance INTEGER",
                 "publiee INTEGER DEFAULT 1", "date_publication TEXT",
                 "auteur_contact TEXT", "source TEXT"):
        try:
            c.execute(f"ALTER TABLE intentions_reserve ADD COLUMN {_col}")
            commit_and_sync()
        except Exception:
            pass  # colonne déjà présente
    _retro_marquer_source_reserve()
    _retroremplir_contact_reserve()
    _table_averee("intentions_reserve")


# v7.13.4 — le rétro-marquage des sources ne tourne qu'UNE FOIS par
# processus (idempotent de toute façon : seules les lignes sans marque
# sont touchées). v7.13.0 retrouvé — il avait été égaré en route.
_SOURCE_MARQUEE_FAIT = False


def _retro_marquer_source_reserve():
    """RÉTRO-MARQUAGE DOUX (v7.13.0) : les intentions déjà en réserve ne
    portent pas la marque d'origine — l'heuristique éprouvée distingue les
    intentions des MEMBRES (posées par les chaînes passées, équipe notée,
    « qui » ni anonyme ni visiteur) des intentions de VISITEURS (entrées
    par le sas de la Zone du jour, « qui » = 'cet anonyme'/'notre prochain').
    Les premières deviennent source='chaine' : elles reprennent d'office
    leur place de prioritaires et d'héritage, sans attendre la prochaine
    saisie de chaîne. Silencieux, idempotent, une passe par processus."""
    global _SOURCE_MARQUEE_FAIT
    if _SOURCE_MARQUEE_FAIT:
        return
    try:
        c.execute("""UPDATE intentions_reserve SET source='chaine'
                     WHERE source IS NULL AND active=1
                       AND equipe_id IS NOT NULL
                       AND (qui IS NULL OR qui NOT IN
                            ('cet anonyme', 'notre prochain'))""")
        commit_and_sync()
    except Exception as e:
        logger.warning(f"_retro_marquer_source_reserve : {e!r}")
    _SOURCE_MARQUEE_FAIT = True


def _assurer_table_du_jour():
    """Création douce de intentions_du_jour — LA ZONE DU JOUR (v7.9.4) :
    elle reçoit toutes les intentions confiées dans la journée ; le
    lendemain, chacune entre dans la réserve (traiter_intentions_du_jour).
    v7.10.1 — le contrôle ne se pose qu'UNE FOIS par processus."""
    if _table_reconnue("intentions_du_jour"):
        return
    try:
        c.execute("SELECT id FROM intentions_du_jour LIMIT 1")
    except Exception:
        try:
            c.execute("""CREATE TABLE IF NOT EXISTS intentions_du_jour (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            texte TEXT NOT NULL,
                            auteur_nom TEXT,
                            auteur_contact TEXT,
                            anonyme INTEGER DEFAULT 0,
                            jour_naissance INTEGER,
                            equipe_id INTEGER,
                            paroisse_id INTEGER,
                            date_reception TEXT NOT NULL,
                            traitee INTEGER DEFAULT 0,
                            date_traitement TEXT)""")
            commit_and_sync()
        except Exception as e:
            logger.warning(f"_assurer_table_du_jour : {e!r}")
    _table_averee("intentions_du_jour")


def _assurer_table_attributions():
    """Création douce de attributions_prochain (v7.9.4) — l'intention du
    prochain reçue reste attachée à son lecteur pendant sa période.
    v7.10.1 — le contrôle ne se pose qu'UNE FOIS par processus."""
    if _table_reconnue("attributions_prochain"):
        return
    try:
        c.execute("SELECT id FROM attributions_prochain LIMIT 1")
    except Exception:
        try:
            c.execute("""CREATE TABLE IF NOT EXISTS attributions_prochain (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            cle TEXT NOT NULL,
                            numero_med INTEGER,
                            texte TEXT NOT NULL,
                            qui TEXT,
                            date_debut TEXT NOT NULL,
                            date_fin TEXT)""")
            commit_and_sync()
        except Exception as e:
            logger.warning(f"_assurer_table_attributions : {e!r}")
    _table_averee("attributions_prochain")


# v7.9.4 — garde-fou : le transfert « zone du jour → réserve » ne tourne
# qu'une fois par jour et par processus (idempotent de toute façon :
# seules les lignes traitee=0 reçues AVANT aujourd'hui sont prises).
_TRAITEMENT_DJ_FAIT_LE = None


def verser_intention_du_jour(texte, auteur_nom=None, auteur_contact=None,
                             anonyme=0, jour_naissance=None,
                             equipe_id=None, paroisse_id=None):
    """ZONE DU JOUR (v7.9.4) : recueille une intention confiée aujourd'hui.
    Appelée à chaque soumission du formulaire « 🙏 Vos intentions à une
    équipe » — en plus de l'INSERT classique (le travail des responsables
    reste inchangé). Tolérante : jamais de plantage au fidèle."""
    _txt = str(texte or "").strip()
    if not _txt:
        return False
    try:
        _assurer_table_du_jour()
        c.execute("""INSERT INTO intentions_du_jour
                     (texte, auteur_nom, auteur_contact, anonyme, jour_naissance,
                      equipe_id, paroisse_id, date_reception, traitee)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)""",
                  (_txt, (str(auteur_nom).strip() or None) if auteur_nom else None,
                   (str(auteur_contact).strip() or None) if auteur_contact else None,
                   1 if anonyme else 0,
                   int(jour_naissance) if jour_naissance else None,
                   equipe_id, paroisse_id, date.today().isoformat()))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"verser_intention_du_jour : {e!r}")
        return False


def traiter_intentions_du_jour(force=False):
    """LE LENDEMAIN (v7.9.4) : chaque intention recueillie la veille (ou
    avant, non traitée) entre dans la réserve — elle remplace AU HASARD
    l'intention en place d'un N° méd. (l'ancienne passe active=0 ; si les
    demandes abondent, les suivantes du même jour élargissent le stock
    tournant du N° — quota augmenté). Idempotent : ne prend QUE les lignes
    traitee=0 reçues avant aujourd'hui ; une seule exécution par jour et
    par processus (garde-fou _TRAITEMENT_DJ_FAIT_LE), silencieuse.
    v7.9.10 — LE SAS : l'entrée en réserve n'est PLUS une publication —
    chaque arrivée naît publiee=0 avec date_publication DEMAIN (00h00 du
    jour suivant) ; le réveil publier_reserve_due la rendra visible."""
    global _TRAITEMENT_DJ_FAIT_LE
    _auj = date.today().isoformat()
    _demain = date.fromordinal(date.today().toordinal() + 1).isoformat()
    if not force and _TRAITEMENT_DJ_FAIT_LE == _auj:
        return
    try:
        _assurer_table_du_jour()
        _attente = c.execute("""SELECT id, texte, auteur_nom, anonyme,
                                       jour_naissance, equipe_id, paroisse_id,
                                       auteur_contact
                                FROM intentions_du_jour
                                WHERE traitee=0 AND date_reception < ?
                                ORDER BY id ASC""", (_auj,)).fetchall()
        _TRAITEMENT_DJ_FAIT_LE = _auj
        if not _attente:
            return
        import random as _rd
        _slots = list(range(1, 21))
        _rd.shuffle(_slots)
        _remplace = set()
        for (_zid, _txt, _nom, _anon, _jn, _eqi, _pri, _ctc) in _attente:
            _slot = _slots[0]
            _slots = _slots[1:] + [_slot]     # pioche mélangée : ordre aléatoire
            if _slot not in _remplace:
                c.execute("""UPDATE intentions_reserve SET active=0
                             WHERE numero_med=? AND active=1""", (_slot,))
                _remplace.add(_slot)
            # v7.12.0 — le contact du fidèle voyage avec son intention : la
            # chaîne saura l'alerter sur son téléphone pendant ses 20 jours.
            c.execute("""INSERT INTO intentions_reserve
                         (numero_med, texte, auteur_nom, equipe_id, paroisse_id,
                          date_ajout, active, qui, jour_naissance, publiee,
                          date_publication, auteur_contact, source)
                         VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, 0, ?, ?, 'visiteur')""",
                      (_slot, _txt, None if _anon else ((str(_nom).strip() or None) if _nom else None),
                       _eqi, _pri, _auj, "cet anonyme" if _anon else "notre prochain",
                       int(_jn) if _jn else None, _demain,
                       (str(_ctc).strip() or None) if _ctc else None))
            c.execute("""UPDATE intentions_du_jour SET traitee=1, date_traitement=?
                         WHERE id=?""", (_auj, _zid))
        commit_and_sync()
        logger.info(f"traiter_intentions_du_jour : {len(_attente)} intention(s) "
                    "du jour précédent entrée(s) en réserve")
    except Exception as e:
        logger.warning(f"traiter_intentions_du_jour : {e!r}")


# ======================================================================
# v7.9.9 — LA ZONE DU JOUR VISIBLE : le traitement AVANT l'affichage
# ======================================================================
# « Afin d'harmoniser l'intention du prochain à l'affichage, il est
# nécessaire de la traiter auparavant. Créer donc une zone qui recevra
# toutes les intentions du jour. » — la table existait (v7.9.4) ; voici
# l'écran qui la rend visible : le responsable lit chaque intention le
# jour même, harmonise son texte (orthographe, dignité, clarté) AVANT
# l'entrée en réserve, ou l'écarte — et c'est ce texte soigné que la
# chaîne de prière porte au lecteur. Aucune migration : la table
# intentions_du_jour suffit (traitee : 0 = en attente, 1 = entrée en
# réserve, 2 = écartée — le transfert ne prend JAMAIS traitee=2).


def intentions_du_jour_attente(equipe_ids=None, paroisse_id=None):
    """ZONE DU JOUR (v7.9.9) : toutes les intentions pas encore placées en
    réserve (traitee=0), de la plus récente à la plus ancienne — la matière
    du travail des responsables. v7.9.10 — SCOPE PAROISSIAL : passer
    paroisse_id et/ou equipe_ids ne montre que les intentions de la maison
    (l'OR honore les lignes anciennes dont la paroisse n'était pas notée).
    Tolérante : [] si indisponible."""
    try:
        _assurer_table_du_jour()
        _scope, _prm = "", []
        _parts = []
        if paroisse_id is not None:
            _parts.append("z.paroisse_id=?")
            _prm.append(paroisse_id)
        if equipe_ids:
            _ph = ",".join("?" * len(equipe_ids))
            _parts.append(f"z.equipe_id IN ({_ph})")
            _prm.extend(equipe_ids)
        if _parts:
            _scope = " AND (" + " OR ".join(_parts) + ")"
        return c.execute(f"""SELECT z.id, z.texte, z.auteur_nom, z.anonyme,
                                   z.jour_naissance, z.equipe_id, z.paroisse_id,
                                   z.date_reception
                            FROM intentions_du_jour z
                            WHERE z.traitee=0{_scope}
                            ORDER BY z.date_reception DESC, z.id DESC""",
                         tuple(_prm)).fetchall()
    except Exception as e:
        logger.warning(f"intentions_du_jour_attente : {e!r}")
        return []


def intentions_du_jour_compte(equipe_ids=None, paroisse_id=None):
    """ZONE DU JOUR (v7.9.9) : (en attente, envoyées en réserve aujourd'hui,
    écartées) — trois chiffres qui résument la journée. v7.9.10 — scope
    paroissial : mêmes filtres que intentions_du_jour_attente."""
    try:
        _assurer_table_du_jour()
        _auj = date.today().isoformat()
        _parts = []
        _prm = []
        if paroisse_id is not None:
            _parts.append("paroisse_id=?")
            _prm.append(paroisse_id)
        if equipe_ids:
            _ph = ",".join("?" * len(equipe_ids))
            _parts.append(f"equipe_id IN ({_ph})")
            _prm.extend(equipe_ids)
        _scope = (" AND (" + " OR ".join(_parts) + ")") if _parts else ""
        _attente = c.execute(f"SELECT COUNT(*) FROM intentions_du_jour "
                             f"WHERE traitee=0{_scope}", tuple(_prm)).fetchone()[0]
        _reserve = c.execute(f"SELECT COUNT(*) FROM intentions_du_jour "
                             f"WHERE traitee=1 AND date_traitement=?{_scope}",
                             [_auj] + _prm).fetchone()[0]
        _ecartees = c.execute(f"SELECT COUNT(*) FROM intentions_du_jour "
                              f"WHERE traitee=2{_scope}", tuple(_prm)).fetchone()[0]
        return (_attente, _reserve, _ecartees)
    except Exception as e:
        logger.warning(f"intentions_du_jour_compte : {e!r}")
        return (0, 0, 0)


def harmoniser_intention_du_jour(zid, texte):
    """ZONE DU JOUR (v7.9.9) : harmonise le texte d'une intention EN ATTENTE
    (traitee=0) — l'entrée en réserve, le lendemain, emportera ce texte
    soigné, et l'affichage de la chaîne le recevra ainsi. Retourne True si
    une ligne a bien été mise à jour (id encore en attente)."""
    _txt = str(texte or "").strip()
    if not _txt:
        return False
    try:
        _assurer_table_du_jour()
        c.execute("UPDATE intentions_du_jour SET texte=? "
                  "WHERE id=? AND traitee=0", (_txt, int(zid)))
        commit_and_sync()
        return bool(c.execute("SELECT 1 FROM intentions_du_jour "
                              "WHERE id=? AND traitee=0 AND texte=?",
                              (int(zid), _txt)).fetchone())
    except Exception as e:
        logger.warning(f"harmoniser_intention_du_jour : {e!r}")
        return False


def ecarter_intention_du_jour(zid):
    """ZONE DU JOUR (v7.9.9) : écarte une intention de la chaîne — traitee=2
    la met HORS du transfert (traiter_intentions_du_jour ne prend que
    traitee=0) : elle ne nourrira jamais la réserve. Gardée en zone pour
    la mémoire du travail. Retourne True si l'écart a été posé."""
    try:
        _assurer_table_du_jour()
        c.execute("UPDATE intentions_du_jour SET traitee=2, date_traitement=? "
                  "WHERE id=? AND traitee=0",
                  (date.today().isoformat(), int(zid)))
        commit_and_sync()
        return bool(c.execute("SELECT 1 FROM intentions_du_jour "
                              "WHERE id=? AND traitee=2",
                              (int(zid),)).fetchone())
    except Exception as e:
        logger.warning(f"ecarter_intention_du_jour : {e!r}")
        return False


# ======================================================================
# v7.9.10 — LE SAS DES INTENTIONS · LA PUBLICATION À 00h00
# ======================================================================
# « Les intentions c'est une affaire des paroisses et de ses équipes.
# Ramener la Zone du jour dans 🙏 Coins des Intentions / 📌 Suivi et
# Agenda - Paroisse. C'est le sas des intentions. Aucune intention ne peut
# être publiée sans y passer. Toutes les intentions reçues y transitent,
# elles sont traitées puis envoyées vers la réserve immédiatement. La
# publication se fait à 00h00 du jour suivant. » —
#   • la zone du jour devient PAROISSIALE (scope paroisse_id / équipes) ;
#   • « 🕊️ Traiter & envoyer en réserve » part DU SAS, tout de suite ;
#   • l'arrivée en réserve n'est pas la publication : publiee=0,
#     date_publication = demain (00h00 du jour suivant) ;
#   • le réveil publier_reserve_due — appelé à chaque tirage — rend
#     l'intention visible à l'heure dite. Les intentions déjà en place
#     (colonnes absentes avant v7.9.10) restent publiées comme avant.

_PUBLICATION_RESERVE_FAIT_LE = None


def publier_reserve_due(force=False):
    """LE RÉVEIL DE LA PUBLICATION (v7.9.10) : rend visibles dans la chaîne
    les intentions dont l'heure est venue — publiee=0 et date_publication
    atteinte (00h00 du jour suivant leur entrée en réserve). Paresseux et
    idempotent : une seule exécution par jour et par processus (sauf
    force=True), silencieux. Retourne le nombre d'intentions réveillées."""
    global _PUBLICATION_RESERVE_FAIT_LE
    _auj = date.today().isoformat()
    if not force and _PUBLICATION_RESERVE_FAIT_LE == _auj:
        return 0
    try:
        _assurer_table_reserve()
        _cur = c.execute("""UPDATE intentions_reserve SET publiee=1
                            WHERE publiee=0 AND date_publication IS NOT NULL
                            AND date_publication <= ?""", (_auj,))
        commit_and_sync()
        _PUBLICATION_RESERVE_FAIT_LE = _auj
        return int(getattr(_cur, "rowcount", 0) or 0)
    except Exception as e:
        logger.warning(f"publier_reserve_due : {e!r}")
        return 0


# ======================================================================
# v7.9.20 — LA DURÉE DE VIE DES INTENTIONS EN RÉSERVE
# ======================================================================
# « Une intention est censée avoir une durée de 20 jours après sa prise
# en charge quand elle vient du visiteur, et jusqu'à la prochaine séance
# de la prière mensuelle pour le membre. Elle doit par conséquent être
# supprimée de la réserve après 00h00 de la date échéance, ou à la
# nouvelle saisie. » —
#   • VISITEUR (passée par la 🕯️ Zone du jour) : 20 jours après sa prise
#     en charge (date_ajout) — elle quitte la réserve à 00h00 du 21ᵉ jour ;
#   • MEMBRE (posée en face de son N° dans la ⛓️ Chaîne) : elle vit
#     jusqu'à la NOUVELLE saisie — enregistrer_chaine_seance la libère
#     (celles notées à CETTE séance suivent juste après, date_ajout du
#     jour : elles ne sont pas touchées) ;
#   • les vieilles lignes orphelines (d'avant les réserves d'équipe, sans
#     équipe notée) suivent la règle des 20 jours du visiteur.
# Le réveil est paresseux : une seule exécution par jour et par processus,
# appelée aux lectures de la réserve comme aux tirages. Les lignes
# libérées passent active=0 (elles quittent toutes les vues et les
# compteurs, comme l'ancienne rotation).

DUREE_RESERVE_VISITEUR = 20

_RESERVE_PURGE_FAIT_LE = None


def purger_reserve_expiree(force=False):
    """LE RÉVEIL DE LA RÉSERVE (v7.9.20) : libère les intentions dont la
    durée de vie est échue — celles des VISITEURS 20 jours après leur prise
    en charge (00h00 du 21ᵉ jour) et les vieilles lignes orphelines ; celles
    des MEMBRES sont libérées à la nouvelle saisie de la chaîne (voir
    enregistrer_chaine_seance). Paresseux et idempotent : une seule
    exécution par jour et par processus (sauf force=True), silencieux.
    Retourne le nombre d'intentions libérées."""
    global _RESERVE_PURGE_FAIT_LE
    _auj = date.today().isoformat()
    if not force and _RESERVE_PURGE_FAIT_LE == _auj:
        return 0
    try:
        _assurer_table_reserve()
        _limite = date.fromordinal(
            date.today().toordinal() - DUREE_RESERVE_VISITEUR).isoformat()
        # v7.13.4 — LES INTENTIONS DE LA ⛓️ CHAÎNE N'ONT PAS D'HORLOGE
        # (v7.13.0, retrouvé) : source='chaine' n'est JAMAIS emportée par les
        # 20 jours du visiteur — elle vit jusqu'à la prochaine séance
        # (libérées par la nouvelle saisie, présents seulement) et reste en
        # héritage pour les absents.
        _cur = c.execute("""UPDATE intentions_reserve SET active=0
                            WHERE active=1
                              AND date_ajout IS NOT NULL
                              AND date_ajout <= ?
                              AND COALESCE(source,'') <> 'chaine'
                              AND (publiee IS NOT NULL
                                   OR qui IN ('cet anonyme', 'notre prochain')
                                   OR equipe_id IS NULL)""", (_limite,))
        commit_and_sync()
        _RESERVE_PURGE_FAIT_LE = _auj
        return int(getattr(_cur, "rowcount", 0) or 0)
    except Exception as e:
        logger.warning(f"purger_reserve_expiree : {e!r}")
        return 0


def envoyer_intention_du_jour_en_reserve(zid, texte=None):
    """LE SAS (v7.9.10) : envoie IMMÉDIATEMENT une intention de la zone du
    jour (traitee=0) en réserve, avec le texte harmonisé passé (ou son
    texte actuel). La publication reste réglée à 00h00 du jour suivant :
    l'intention naît publiee=0, date_publication=demain — le réveil
    publier_reserve_due la montrera au fidèle à l'heure dite. L'emplacement
    (N° méd.) est tiré au hasard : l'intention de longue date cède sa
    place, celles nées aujourd'hui élargissent le stock tournant.
    Retourne (ok, message prêt à afficher)."""
    try:
        _assurer_table_du_jour()
        _assurer_table_reserve()
        _row = c.execute("""SELECT texte, auteur_nom, anonyme, jour_naissance,
                                   equipe_id, paroisse_id, auteur_contact
                            FROM intentions_du_jour WHERE id=? AND traitee=0""",
                         (int(zid),)).fetchone()
        if not _row:
            return (False, "Intention introuvable ou déjà traitée.")
        _txt = str(texte if texte is not None else (_row[0] or "")).strip()
        if not _txt:
            return (False, "Le texte de l'intention est vide — harmonisez-le "
                           "ou écartez l'intention.")
        _anon = int(_row[2] or 0)
        _auj = date.today()
        _demain = date.fromordinal(_auj.toordinal() + 1).isoformat()
        import random as _rd
        _slot = _rd.randint(1, 20)
        # v7.9.10 — l'arrivée du jour cède sa place à l'intention en place
        # (même règle que le lot automatique : 1 active par N° en régime
        # normal), SAUF aux compagnes nées aujourd'hui du sas (publiee=0,
        # date_ajout=aujourd'hui) : elles élargissent le stock tournant.
        c.execute("""UPDATE intentions_reserve SET active=0
                     WHERE numero_med=? AND active=1
                       AND NOT (COALESCE(publiee,1)=0 AND date_ajout=?)""",
                  (_slot, _auj.isoformat()))
        c.execute("""INSERT INTO intentions_reserve
                     (numero_med, texte, auteur_nom, equipe_id, paroisse_id,
                      date_ajout, active, qui, jour_naissance, publiee,
                      date_publication, auteur_contact, source)
                     VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, 0, ?, ?, 'visiteur')""",
                  (_slot, _txt,
                   None if _anon else ((str(_row[1]).strip() or None) if _row[1] else None),
                   _row[4], _row[5], _auj.isoformat(),
                   "cet anonyme" if _anon else "notre prochain",
                   int(_row[3]) if _row[3] else None,
                   _demain,
                   (str(_row[6]).strip() or None) if _row[6] else None))
        c.execute("UPDATE intentions_du_jour SET traitee=1, date_traitement=? "
                  "WHERE id=?", (_auj.isoformat(), int(zid)))
        commit_and_sync()
        return (True, "🕊️ Intention envoyée en réserve (N° méd. " + str(_slot)
                       + ") — elle sera publiée à 00h00 demain.")
    except Exception as e:
        logger.warning(f"envoyer_intention_du_jour_en_reserve : {e!r}")
        return (False, "L'envoi n'a pas pu aboutir — réessayez dans un instant.")


def _numero_med_normale(jour):
    """Jour de naissance (1-31) → N° méd. (1-20), même règle que le livret
    (« Un jour, une dizaine ») : au-delà de 20, on retranche 20. None sinon."""
    try:
        _n = int(jour)
    except (TypeError, ValueError):
        return None
    if _n > 20:
        _n -= 20
    return _n if 1 <= _n <= 20 else None


# ── LA RÉSERVE DES N° MÉD. (v7.27.3, demande du diocèse) ─────────────
# « Faire le point des N° méd. attribués aux membres de la paroisse,
# créer une réserve des non attribués — moins les attribués. » Le N°
# méd. porte la dizaine du jour (1–20) ; le numéro est stocké en TEXT
# et la base d'antan a plusieurs visages (« 5 », « 05 », « 5 ») : le
# point passe par une lecture propre avant de compter.

def num_med_propre(valeur):
    """N° méd. stocké en TEXT → int 1..20, ou None (vide, hors champ,
    illisible). La seule lecture autorisée pour compter la réserve."""
    if valeur is None:
        return None
    _s = str(valeur).strip()
    if not _s:
        return None
    try:
        _n = int(float(_s))
    except ValueError:
        return None
    return _n if 1 <= _n <= 20 else None


def reserve_numeros_equipe(equipe_id):
    """Le point des N° méd. D'UNE ÉQUIPE — le tiroir où le responsable
    puise (v7.27.3). Retourne (occupes, libres, hors_champ) :
      • occupes    : {numéro: [(nom complet), …]} — un même numéro peut
        porter deux noms si la base d'antan a doublé : le conflit se voit ;
      • libres     : les numéros 1..20 qu'aucun membre ACTIF ne porte ;
      • hors_champ : [(nom, prénom, valeur)] — du bruit hors 1..20, à
        rectifier dans la fiche du membre, jamais compté."""
    _rows = c.execute("""SELECT nom, prenom, numero_meditation FROM membres
                         WHERE equipe_id=? AND statut='actif'""",
                      (equipe_id,)).fetchall()
    occupes, hors_champ = {}, []
    for _nom, _prenom, _nm in _rows:
        _n = num_med_propre(_nm)
        if _n is None:
            if _nm is not None and str(_nm).strip():
                hors_champ.append(
                    ((str(_nom or "") + " " + str(_prenom or "")).strip(),
                     str(_nm).strip()))
            continue
        occupes.setdefault(_n, []).append(
            (str(_nom or "") + " " + str(_prenom or "")).strip())
    libres = [n for n in range(1, 21) if n not in occupes]
    return occupes, libres, hors_champ


def reserve_numeros_paroisse(paroisse_id):
    """Le point de TOUTE LA PAROISSE (v7.27.3) — une ligne par équipe,
    dans l'ordre des noms. Chaque équipe porte SES vingt numéros : le
    point de la paroisse additionne les réserves, il ne les mélange pas.
    Retourne [(id, nom_equipe, nb_attribues, libres, nb_conflits, hors_champ)]."""
    _lignes = []
    for _id, _nom in c.execute("""SELECT id, nom_equipe FROM equipes
                                  WHERE paroisse_id=? ORDER BY nom_equipe""",
                               (paroisse_id,)).fetchall():
        _occ, _lib, _hc = reserve_numeros_equipe(_id)
        _conf = sum(1 for _p in _occ.values() if len(_p) > 1)
        _lignes.append((_id, _nom, len(_occ), _lib, _conf, _hc))
    return _lignes


def reserve_paroisse_usage(paroisse_id):
    """L'usage PAROISSIAL des vingt numéros — toutes les équipes mêlées,
    membres actifs (v7.27.3, l'esprit des chaînes : « sur la paroisse
    qu'il y ait tel nombre de chaînes du Rosaire »). Les numéros qu'aucune
    équipe ne porte encore sont LE PREMIER CHOIX ; puis viennent les moins
    usités, toujours en repartant de 01 à 20 — ainsi la paroisse comble
    d'abord sa première chaîne des vingt mystères, puis tisse les suivantes.
    Retourne (usage, libres_par, chaines, prochain) :
      • usage      : {numéro: nombre de porteurs actifs sur la paroisse} ;
      • libres_par : les numéros sans porteur, de 01 à 20 ;
      • chaines    : les chaînes complètes (le compte du numéro le moins
        porté — zéro tant qu'un numéro attend son fidèle) ;
      • prochain   : le N° méd. suggéré pour le prochain nouveau membre —
        le premier libre, sinon le moins usité (à compte égal, le plus
        petit)."""
    _rows = c.execute("""SELECT m.numero_meditation FROM membres m
                         JOIN equipes e ON e.id = m.equipe_id
                         WHERE e.paroisse_id=? AND m.statut='actif'""",
                      (paroisse_id,)).fetchall()
    usage = {}
    for (_nm,) in _rows:
        _n = num_med_propre(_nm)
        if _n is not None:
            usage[_n] = usage.get(_n, 0) + 1
    libres_par = [_n for _n in range(1, 21) if _n not in usage]
    if libres_par:
        prochain, chaines = libres_par[0], 0
    elif usage:
        chaines = min(usage.values())
        prochain = min(_n for _n, _k in usage.items() if _k == chaines)
    else:
        chaines, prochain = 0, None
    return usage, libres_par, chaines, prochain


def reserve_ordre_paroisse(usage, libres_par):
    """Les vingt numéros DANS L'ORDRE DU PUISAGE (v7.27.3) : d'abord les
    libres de la paroisse (de 01 à 20), puis les portés du moins usité au
    plus usité — à compte égal, on repart de 01 à 20. C'est l'ordre du
    tiroir « N° méditation » : le premier choix d'abord, les moins usités
    ensuite."""
    _portes = sorted(usage.items(), key=lambda _kv: (_kv[1], _kv[0]))
    return list(libres_par) + [_n for _n, _k in _portes]


def reserve_etiquette(numero, usage):
    """L'étiquette du tiroir (v7.27.3) : « N° 16 — libre sur la paroisse »
    ou « N° 3 — porté 2 fois sur la paroisse » — le responsable voit le
    compte avant de puiser."""
    _k = usage.get(numero, 0)
    return (f"N° {numero} — libre sur la paroisse" if _k == 0
            else f"N° {numero} — porté {_k} fois sur la paroisse")


def reserve_choix_valeur(choix):
    """Le choix du tiroir → la valeur à poser en base (v7.27.3) :
    « — (pas encore attribué) » ne pose rien (None) ; « N° 16 — … » pose
    16 ; une valeur d'antan (« 05 », « 25 ») se garde telle quelle tant
    qu'elle n'est pas corrigée. La même porte pour l'ajout et la
    correction — la valeur posée est toujours propre."""
    _s = str(choix or "").strip()
    if _s.startswith("—"):
        return None
    if _s.startswith("N° "):
        return _s[3:].split(" ")[0]
    return _s


def ajouter_intention_reserve(numero_med, texte, auteur_nom=None,
                              equipe_id=None, paroisse_id=None,
                              jour_naissance=None, qui=None, source=None):
    """Ajoute une intention à la réserve d'un N° méd. (v7.9.3).
    v7.9.4 — UNE intention par N° méd. (règle d'origine).
    v7.9.19 — LE SURPLUS EST LE BIENVENU : un N° méd. peut porter plusieurs
    intentions. Le membre ou le visiteur qui médite CE N° reçoit alors
    TOUTES les intentions du N° : la principale + le surplus (voir
    intentions_reserve_surplus). Aucun ajout n'est plus refusé pour cause
    d'emplacement déjà pourvu.
    Retourne (ok, message) — le message est prêt à être affiché."""
    _assurer_table_reserve()
    _num = _numero_med_normale(numero_med)
    if _num is None:
        return (False, "Le N° méd. doit être un chiffre entre 1 et 20.")
    _txt = str(texte or "").strip()
    if not _txt:
        return (False, "Le texte de l'intention est obligatoire.")
    if len(_txt) > 500:
        return (False, "L'intention est trop longue (500 caractères maximum).")
    try:
        _deja = c.execute("""SELECT COUNT(*) FROM intentions_reserve
                             WHERE numero_med=? AND active=1""",
                          (_num,)).fetchone()[0]
        c.execute("""INSERT INTO intentions_reserve
                     (numero_med, texte, auteur_nom, equipe_id, paroisse_id,
                      date_ajout, active, qui, jour_naissance, source)
                     VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?)""",
                  (_num, _txt, (str(auteur_nom).strip() or None) if auteur_nom else None,
                   equipe_id, paroisse_id, date.today().isoformat(),
                   (str(qui).strip() or None) if qui else None,
                   int(jour_naissance) if jour_naissance else None,
                   (str(source).strip() or None) if source else None))
        commit_and_sync()
        if _deja:
            return (True, "📚 Intention ajoutée à la réserve du N° méd. " + str(_num)
                           + " — il porte maintenant " + str(_deja + 1)
                           + " intentions : le membre ou le visiteur qui médite ce "
                             "N° portera aussi ce surplus.")
        return (True, "📚 Intention ajoutée à la réserve du N° méd. " + str(_num) + ".")
    except Exception as e:
        logger.warning(f"ajouter_intention_reserve : {e!r}")
        return (False, "L'ajout n'a pas pu aboutir — réessayez dans un instant.")


def remplacer_intention_reserve(numero_med, texte, auteur_nom=None,
                                equipe_id=None, paroisse_id=None):
    """REMPLACE l'intention en place d'un N° méd. (v7.12.4) — « une intention
    de la chaîne de la dernière séance remplace l'ancienne et reste visible
    dès son enregistrement chez le N° méd. qui la porte ». Le remplacement se
    fait EN PLACE (la ligne la plus ancienne encore active est réécrite) :
    l'ordre de la réserve est préservé — l'intention remplacée reste à sa
    place de principale, le surplus du N° (les autres intentions) ne bouge
    pas ; s'il n'y a rien en place, l'intention est simplement ajoutée.
    Retourne (ok, message) prêt à être affiché."""
    _assurer_table_reserve()
    _num = _numero_med_normale(numero_med)
    if _num is None:
        return (False, "Le N° méd. doit être un chiffre entre 1 et 20.")
    _txt = str(texte or "").strip()
    if not _txt:
        return (False, "Le texte de l'intention est obligatoire.")
    if len(_txt) > 500:
        return (False, "L'intention est trop longue (500 caractères maximum).")
    try:
        # v7.13.0 — le remplacement ne touche que la rangée de CETTE équipe
        # (à défaut, une rangée sans équipe) : jamais l'intention d'une autre
        # équipe, quand bien même le N° méd. serait identique.
        _row = None
        if equipe_id is not None:
            _row = c.execute("""SELECT id FROM intentions_reserve
                                WHERE numero_med=? AND active=1 AND equipe_id=?
                                ORDER BY id ASC LIMIT 1""",
                              (_num, int(equipe_id))).fetchone()
            if not _row:
                _row = c.execute("""SELECT id FROM intentions_reserve
                                    WHERE numero_med=? AND active=1
                                      AND equipe_id IS NULL
                                    ORDER BY id ASC LIMIT 1""",
                                  (_num,)).fetchone()
        else:
            _row = c.execute("""SELECT id FROM intentions_reserve
                                WHERE numero_med=? AND active=1
                                ORDER BY id ASC LIMIT 1""", (_num,)).fetchone()
        if _row:
            c.execute("""UPDATE intentions_reserve
                         SET texte=?, auteur_nom=?, equipe_id=?, date_ajout=?
                         WHERE id=?""",
                      (_txt,
                       (str(auteur_nom).strip() or None) if auteur_nom else None,
                       equipe_id, date.today().isoformat(), _row[0]))
            commit_and_sync()
            return (True, "✏️ L'intention du N° méd. " + str(_num) + " a été "
                          "remplacée : la nouvelle est visible sous le maillon.")
        c.execute("""INSERT INTO intentions_reserve
                     (numero_med, texte, auteur_nom, equipe_id, paroisse_id,
                      date_ajout, active, qui, jour_naissance)
                     VALUES (?, ?, ?, ?, ?, ?, 1, NULL, NULL)""",
                  (_num, _txt,
                   (str(auteur_nom).strip() or None) if auteur_nom else None,
                   equipe_id, paroisse_id, date.today().isoformat()))
        commit_and_sync()
        return (True, "📚 L'intention du N° méd. " + str(_num) + " est en "
                      "place : visible sous le maillon.")
    except Exception as e:
        logger.warning(f"remplacer_intention_reserve : {e!r}")
        return (False, "Le remplacement n'a pas pu aboutir — réessayez dans "
                       "un instant.")


def retirer_intention_reserve(rid, equipe_id=None):
    """Retire une intention de la réserve (v7.9.3). Si equipe_id est fourni,
    le retrait est refusé pour une ligne d'une autre équipe (prudence).
    Retourne True uniquement si une ligne a VRAIMENT été supprimée."""
    _assurer_table_reserve()
    try:
        if equipe_id is not None:
            _eq = c.execute("SELECT equipe_id FROM intentions_reserve WHERE id=?",
                            (rid,)).fetchone()
            if not _eq or _eq[0] != equipe_id:
                return False
        # v7.13.1 — retrait confirmé PAR LECTURE (le rowcount du conducteur
        # distant n'est pas fiable) : la ligne est-elle encore là ?
        if not c.execute("SELECT 1 FROM intentions_reserve WHERE id=?",
                         (rid,)).fetchone():
            return False
        c.execute("DELETE FROM intentions_reserve WHERE id=?", (rid,))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"retirer_intention_reserve : {e!r}")
        return False


def reserve_compteur():
    """{N° méd. (1-20) : nombre d'intentions en réserve} (v7.9.3) — les
    20 emplacements existent TOUJOURS (compteur à 0 quand vide).
    v7.9.4 — seules les intentions ACTIVES comptent (une par N° en régime
    normal ; plus si les demandes abondent).
    v7.9.20 — le réveil de la durée de vie passe d'abord (les intentions
    échues ne comptent plus)."""
    _d = {n: 0 for n in range(1, 21)}
    try:
        _assurer_table_reserve()
        purger_reserve_expiree()
        for _num, _n in c.execute("""SELECT numero_med, COUNT(*) FROM intentions_reserve
                                     WHERE active=1 GROUP BY numero_med""").fetchall():
            if 1 <= int(_num) <= 20:
                _d[int(_num)] = _n
    except Exception as e:
        logger.warning(f"reserve_compteur : {e!r}")
    return _d


def reserve_lignes(equipe_id=None, paroisse_id=None, limite=300):
    """Intentions ACTIVES en réserve, les plus récentes d'abord (v7.9.3,
    filtre active=1 v7.9.4) :
    (id, numero_med, texte, auteur_nom, equipe_id, date_ajout).
    v7.9.20 — le réveil de la durée de vie passe d'abord."""
    _assurer_table_reserve()
    purger_reserve_expiree()
    _cond, _prm = ["active=1"], []
    if equipe_id is not None:
        _cond.append("equipe_id=?")
        _prm.append(equipe_id)
    if paroisse_id is not None:
        _cond.append("paroisse_id=?")
        _prm.append(paroisse_id)
    try:
        return c.execute(f"""SELECT id, numero_med, texte, auteur_nom, equipe_id,
                                    date_ajout FROM intentions_reserve
                              WHERE {' AND '.join(_cond)}
                              ORDER BY id DESC LIMIT {int(limite)}""",
                         tuple(_prm)).fetchall()
    except Exception as e:
        logger.warning(f"reserve_lignes : {e!r}")
        return []


# v7.10.3 — la fonction d'étiquetage par paroisse (reserve_lignes_paroisse_
# nommee, v7.10.2) est retirée : « les intentions, c'est une affaire de
# paroisse, de ses membres et visiteurs — le diocèse n'a rien à voir
# dedans. » La réserve se lit comme avant, sans noms de paroisses.


# ─────────────────────────────────────────────────────────────────────────────
# v7.9.18 — CHAÎNE DE LA DERNIÈRE SÉANCE
# « Au cours d'une prière mensuelle, les membres présents physiquement
# constituent une chaîne : le voisin de droite est le prochain de l'autre,
# et la prochaine séance ne garantit pas les positions précédentes. »
# Chaque séance enregistre l'ordre des présents (N° méd.) ; l'app en tire la
# traduction : « X aura pour prochain Y — N° méd. Z, méditera et priera son
# intention jusqu'à la prochaine séance. » La chaîne se referme sur le
# premier (le dernier maillon reprend le premier).
# ─────────────────────────────────────────────────────────────────────────────
def _assurer_table_chaine_seances():
    """Création douce de chaine_seances (bases distantes anciennes).
    v7.10.1 — le contrôle ne se pose qu'UNE FOIS par processus."""
    if _table_reconnue("chaine_seances"):
        return
    try:
        c.execute("SELECT id FROM chaine_seances LIMIT 1")
    except Exception:
        try:
            c.execute("""CREATE TABLE IF NOT EXISTS chaine_seances (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            equipe_id INTEGER NOT NULL,
                            date_seance TEXT,
                            ordre TEXT NOT NULL,
                            absents TEXT,
                            date_enregistrement TEXT)""")
            commit_and_sync()
        except Exception as e:
            logger.warning(f"_assurer_table_chaine_seances : {e!r}")
    _table_averee("chaine_seances")


def enregistrer_chaine_seance(equipe_id, date_seance, ordre_nums, absents_nums=None):
    """Enregistre la chaîne d'une séance (v7.9.18). ordre_nums : liste d'entiers
    (N° méd.) dans l'ordre de la chaîne — le dernier reprend le premier.
    absents_nums : liste optionnelle des « présents spirituellement » (hors
    chaîne). Retourne (ok, message) prêt à afficher."""
    _assurer_table_chaine_seances()
    # v7.13.0 — l'ANCIENNE chaîne est lue AVANT l'insertion de la nouvelle :
    # c'est d'elle que l'héritage des membres qui deviennent absents est
    # capturé (l'intention portée est encore en réserve à cet instant).
    _ancienne_chaine = None
    try:
        _ancienne_chaine = derniere_chaine_seance(int(equipe_id))
    except Exception:
        _ancienne_chaine = None
    try:
        _ordre = [int(n) for n in (ordre_nums or [])]
    except (TypeError, ValueError):
        return (False, "Les N° méd. de la chaîne sont illisibles.")
    if not _ordre:
        return (False, "La chaîne est vide : notez au moins deux membres présents.")
    if len(_ordre) == 1:
        return (False, "Une chaîne relie au moins deux membres présents.")
    _abs = []
    try:
        _abs = [int(n) for n in (absents_nums or [])]
    except (TypeError, ValueError):
        return (False, "Les N° méd. des présents spirituellement sont illisibles.")
    try:
        c.execute("""INSERT INTO chaine_seances
                     (equipe_id, date_seance, ordre, absents, date_enregistrement)
                     VALUES (?,?,?,?,?)""",
                  (int(equipe_id),
                   str(date_seance or date.today().isoformat()),
                   ",".join(str(n) for n in _ordre),
                   ",".join(str(n) for n in _abs) if _abs else None,
                   datetime.now().strftime("%Y-%m-%d %H:%M")))
        # v7.13.0 — L'HÉRITAGE DES ABSENTS est posé AVANT la libération :
        # le membre absent garde l'intention qu'il portait à sa dernière
        # présence physique jusqu'à son retour (pose sans échéance) ; celui
        # qui revient dans la chaîne repart à neuf.
        try:
            _pose_heritages_equipe(
                int(equipe_id),
                str(_ancienne_chaine[2]) if (_ancienne_chaine and _ancienne_chaine[2]) else "",
                ",".join(str(n) for n in _ordre))
        except Exception as e:
            logger.warning(f"enregistrer_chaine_seance (héritages) : {e!r}")
        # v7.9.20 — LA NOUVELLE SAISIE LIBÈRE LES INTENTIONS DES MEMBRES :
        # celles posées dans la chaîne précédente ont vécu « jusqu'à la
        # prochaine séance » — la séance venue, elles quittent la réserve
        # (celles notées à CETTE séance suivent juste après, avec date_ajout
        # du jour : elles ne sont pas touchées ; celles du jour même, d'une
        # correction de saisie non plus). Les intentions des VISITEURS ne
        # bougent pas : elles suivent leur règle à elles (20 jours).
        # v7.13.4 — LA PORTÉE ET LE FILTRE RETROUVÉS (v7.13.0) : seules les
        # vieilles intentions des N° méd. PRÉSENTS dans la nouvelle chaîne
        # quittent la réserve — les absents gardent la leur en héritage ; et
        # le filtre des publiées est celui des rangées PUBLIÉES (elles
        # naissent publiee=1 : « publiee IS NULL » ne matchait rien et la
        # libération ne libérait jamais rien depuis la v7.13.1).
        _n_lib = 0
        try:
            # v7.13.1 — le compte des libérées se prend PAR LECTURE avant la
            # mise à jour (le rowcount du conducteur distant n'est pas fiable).
            _lib_where = """equipe_id=? AND active=1
                            AND (date_ajout IS NULL OR date_ajout < ?)
                            AND (source='chaine' OR (source IS NULL AND
                                 (qui IS NULL OR qui NOT IN
                                  ('cet anonyme', 'notre prochain'))))"""
            _lib_prm = [int(equipe_id), date.today().isoformat()]
            if _ordre:
                _lib_where += (" AND numero_med IN ("
                               + ",".join("?" * len(_ordre)) + ")")
                _lib_prm += [int(n) for n in _ordre]
            _n_lib = int(c.execute("SELECT COUNT(*) FROM intentions_reserve "
                                   "WHERE " + _lib_where,
                                   _lib_prm).fetchone()[0])
            c.execute("UPDATE intentions_reserve SET active=0 WHERE "
                      + _lib_where, _lib_prm)
        except Exception as e:
            logger.warning(f"enregistrer_chaine_seance (libération) : {e!r}")
            _n_lib = 0
        commit_and_sync()
        # v7.9.19 — la phrase demandée : « X prie pour Y — N° méd. Z. »
        _msg = ("Chaîne de la séance enregistrée : chaque membre prie pour "
                "son prochain jusqu'à la prochaine séance. ⛓️")
        if _n_lib:
            _msg += (" Les intentions de la précédente séance ("
                     + str(_n_lib) + ") ont quitté la réserve.")
        # v7.13.4 — le message nomme l'héritage (v7.13.0 retrouvé) : les
        # absents continuent de porter l'intention de leur dernière séance
        # jusqu'à leur retour.
        try:
            _n_her = int(c.execute("""SELECT COUNT(*) FROM intentions_reserve
                                      WHERE equipe_id=? AND active=1
                                        AND source='chaine'
                                        AND date_ajout IS NOT NULL
                                        AND date_ajout < ?""",
                                    (int(equipe_id),
                                     date.today().isoformat())).fetchone()[0])
        except Exception:
            _n_her = 0
        if _n_her:
            _msg += (" Les absents gardent la leur en héritage ("
                     + str(_n_her) + ") — elle les attend jusqu'à leur "
                       "retour. 🪶")
        return (True, _msg)
    except Exception as e:
        logger.warning(f"enregistrer_chaine_seance : {e!r}")
        return (False, "L'enregistrement a échoué (erreur technique journalisée).")


def derniere_chaine_seance(equipe_id):
    """La chaîne la plus récente de l'équipe (v7.9.18) — c'est elle qui est
    « en vigueur » jusqu'à la prochaine séance. Retourne
    (id, date_seance, ordre, absents, date_enregistrement) ou None."""
    _assurer_table_chaine_seances()
    try:
        return c.execute("""SELECT id, date_seance, ordre, absents, date_enregistrement
                            FROM chaine_seances WHERE equipe_id=?
                            ORDER BY date_seance DESC, id DESC LIMIT 1""",
                         (int(equipe_id),)).fetchone()
    except Exception as e:
        logger.warning(f"derniere_chaine_seance : {e!r}")
        return None


def historique_chaines_seance(equipe_id, limite=12):
    """Historique des chaînes d'une équipe, la plus récente d'abord
    (v7.9.18) — les anciennes séances restent consultables."""
    _assurer_table_chaine_seances()
    try:
        return c.execute("""SELECT id, date_seance, ordre, absents, date_enregistrement
                            FROM chaine_seances WHERE equipe_id=?
                            ORDER BY date_seance DESC, id DESC LIMIT ?""",
                         (int(equipe_id), int(limite))).fetchall()
    except Exception as e:
        logger.warning(f"historique_chaines_seance : {e!r}")
        return []


def fiche_membre_chaine(matloc):
    """(equipe_id, numero_meditation, jour_de_naissance, nom_complet) du
    membre porteur de ce MatLoc (v7.13.0) — la clé de la ⛓️ chaîne : son
    équipe (la portée d'équipe du tirage) et son N° méd. (l'emplacement qu'il
    lit et celui de son prochain). Mémoire du processus, comme fiche_membre.
    Retourne (None, None, None, None) quand la fiche est inconnue ou muette."""
    _k = str(matloc or "").upper().strip()
    if not _k:
        return (None, None, None, None)
    if _k not in _FICHES_MEMBRES_CHAINE:
        _eq, _num = None, None
        try:
            _r = c.execute("""SELECT equipe_id, numero_meditation FROM membres
                                WHERE matloc=? LIMIT 1""",
                           (_k,)).fetchone()
            if _r:
                _eq = _r[0]
                try:
                    _num = int(str(_r[1]).strip())
                except (TypeError, ValueError):
                    _num = None
                if _num is not None and not (1 <= _num <= 20):
                    _num = None
        except Exception as e:
            logger.warning(f"fiche_membre_chaine : {e!r}")
        _jour, _nomc = fiche_membre(_k)
        # Seule une fiche TROUVÉE (équipe ou jour connus) est retenue.
        if _eq is not None or _jour is not None:
            _FICHES_MEMBRES_CHAINE[_k] = (_eq, _num, _jour, _nomc)
    return _FICHES_MEMBRES_CHAINE.get(_k, (None, None, None, None))


_FICHES_MEMBRES_CHAINE = {}


def contexte_chaine_membre(matloc):
    """Le contexte ⛓️ d'un membre (v7.13.0) :
    (equipe_id, son N° méd., slot_porte, prochain_nom).
    slot_porte = le N° méd. de son PROCHAIN dans la chaîne en vigueur —
    l'emplacement dont il porte l'intention. None quand il est hors chaîne
    (présent spirituellement), sans équipe, ou sans chaîne enregistrée."""
    _eq, _num, _jour, _nom = fiche_membre_chaine(matloc)
    if not _eq or not _num:
        return (_eq, _num, None, None)
    try:
        _ch = derniere_chaine_seance(_eq)
    except Exception:
        _ch = None
    if not _ch:
        return (_eq, _num, None, None)
    try:
        _nums = [int(x) for x in str(_ch[2] or "").split(",") if x.strip()]
    except ValueError:
        _nums = []
    if _num not in _nums:
        return (_eq, _num, None, None)  # absent de la chaîne : héritage
    _i = _nums.index(_num)
    _slot = _nums[(_i + 1) % len(_nums)]
    _pnom = None
    try:
        _r = c.execute("""SELECT prenom, nom FROM membres
                            WHERE equipe_id=? AND numero_meditation=?
                              AND statut='actif' LIMIT 1""",
                       (_eq, _slot)).fetchone()
        if _r:
            _pnom = " ".join(x for x in (str(_r[0] or "").strip(),
                                         str(_r[1] or "").strip()) if x) or None
    except Exception as e:
        logger.warning(f"contexte_chaine_membre : {e!r}")
    return (_eq, _num, _slot, _pnom)


def aubergiste_du_membre(matloc):
    """L'AUBERGISTE D'UN MEMBRE (v7.15.1, lecture seule) — celui / celle qui
    LE PORTE dans la ⛓️ chaîne de prière : le maillon « X prie pour Y » dont
    Y est LUI. Au mot près de la définition du diocèse : la carte « 🛖
    Mémoire de l'aubergiste » est la « 📿 Mémoire de mes dizaines » de CETTE
    personne. Deux voies, la première d'abord :
      1. LA SÉANCE EN VIGUEUR — dans l'ordre des N° méd. enregistrés à la
         dernière séance, mon aubergiste est le maillon QUI PRÉCÈDE le mien
         (la chaîne se referme toute seule : le dernier maillon porte le
         premier) ;
      2. SINON LES N° MÉD. ENTRENT EN ACTION (aucune séance enregistrée, ou
         membre hors de la chaîne du jour) — l'ordre CROISSANT des N° méd.
         des membres actifs de son équipe : le N° méd. juste sous le mien me
         porte, et le plus petit N° est porté par le plus grand (la chaîne
         se referme pareillement).
    Retourne un dict (toujours, même hors chaîne — jamais d'exception) :
      {equipe_id, mon_num, aub_matloc, aub_nom, aub_num, via, seance_date}
    via : 'seance' (chaîne de la séance en vigueur), 'med' (ordre croissant
    des N° méd.), ou None (personne identifiable — l'aubergiste attend).
    Aucun geste n'écrit ici."""
    _vide = {"equipe_id": None, "mon_num": None, "aub_matloc": None,
             "aub_nom": None, "aub_num": None, "via": None,
             "seance_date": None}
    _k = str(matloc or "").upper().strip()
    if not _k:
        return _vide
    try:
        _eq, _num, _jour, _nom = fiche_membre_chaine(_k)
    except Exception as e:
        logger.warning(f"aubergiste_du_membre (fiche) : {e!r}")
        return _vide
    _res = dict(_vide)
    _res["equipe_id"] = _eq
    _res["mon_num"] = _num
    if not _eq or _num is None:
        return _res
    # Les N° méd. des membres ACTIFS de l'équipe — {N° : (matloc, nom prénom)}
    _tous = {}
    try:
        for (_ml, _nu, _nm, _pr) in c.execute(
                """SELECT matloc, numero_meditation, nom, prenom FROM membres
                   WHERE equipe_id=? AND statut='actif'""",
                (int(_eq),)).fetchall():
            try:
                _n2 = int(str(_nu).strip())
            except (TypeError, ValueError):
                continue
            if not (1 <= _n2 <= 20) or _n2 in _tous:
                continue
            _tous[_n2] = (str(_ml or "").upper().strip(),
                          (str(_nm or "") + " " + str(_pr or "")).strip())
    except Exception as e:
        logger.warning(f"aubergiste_du_membre (membres) : {e!r}")
    if _num not in _tous:
        return _res
    # Voie 1 : la séance en vigueur (le maillon qui me précède)
    _aub_num, _via, _date_seq = None, None, None
    try:
        _ch = derniere_chaine_seance(int(_eq))
        if _ch:
            _date_seq = str(_ch[1])[:10]
            _ordre = [int(x) for x in str(_ch[2] or "").split(",")
                      if str(x).strip()]
            if _ordre and _num in _ordre:
                _aub_num = _ordre[(_ordre.index(_num) - 1) % len(_ordre)]
                if _aub_num == _num:
                    _aub_num = None  # chaîne d'un seul : personne ne me porte
                else:
                    _via = "seance"
    except Exception as e:
        logger.warning(f"aubergiste_du_membre (séance) : {e!r}")
    # Voie 2 : les N° méd. entrent en action (ordre croissant, refermée)
    if _aub_num is None:
        _nums_trie = sorted(_tous.keys())
        if len(_nums_trie) < 2:
            return _res  # seul de son équipe : personne ne le porte (encore)
        _aub_num = _nums_trie[(_nums_trie.index(_num) - 1) % len(_nums_trie)]
        _via = "med"
    _mat, _nomc = _tous.get(_aub_num, (None, None))
    if not _mat:
        return _res
    _res.update(aub_matloc=_mat, aub_nom=_nomc, aub_num=_aub_num, via=_via)
    if _via == "seance":
        _res["seance_date"] = _date_seq
    return _res


def _pose_heritages_equipe(eid, ancienne, nouvelle):
    """v7.13.0 — L'HÉRITAGE DES ABSENTS, posé à l'enregistrement d'une
    séance (AVANT la libération des intentions de la chaîne précédente) :
    • le membre qui REVIENT dans la chaîne repart à neuf (héritage achevé) ;
    • le membre qui n'y figure PLUS hérite de l'intention qu'il portait à sa
      dernière présence physique — celle posée au N° méd. de son prochain de
      l'ancienne chaîne — attachée à lui SANS ÉCHANCE, jusqu'à son retour ;
    • l'héritage déjà posé (absences antérieures) est précieusement gardé.
    ancienne / nouvelle : l'ordre des N° méd. (texte « 10,17,09 ») des
    chaînes précédente et nouvelle."""
    _assurer_table_attributions()
    _num2mat = {}
    for (_ml, _nm) in c.execute("""SELECT matloc, numero_meditation FROM membres
                                    WHERE equipe_id=? AND statut='actif'""",
                                (int(eid),)).fetchall():
        try:
            _k = int(str(_nm).strip())
        except (TypeError, ValueError):
            continue
        if 1 <= _k <= 20:
            _num2mat[_k] = str(_ml or "").upper().strip()
    _nouvelle = [int(x) for x in str(nouvelle or "").split(",") if x.strip()]
    # 1) celui qui revient repart à neuf
    for _n in _nouvelle:
        _ml = _num2mat.get(_n)
        if _ml:
            try:
                c.execute("DELETE FROM attributions_prochain WHERE cle=?",
                          ("M:" + _ml,))
            except Exception as e:
                logger.warning(f"_pose_heritages_equipe (retour) : {e!r}")
    # 2) les nouveaux absents : capture de l'intention portée
    _ancienne = [int(x) for x in str(ancienne or "").split(",") if x.strip()]
    for _i, _n in enumerate(_ancienne):
        _ml = _num2mat.get(_n)
        if not _ml or _n in _nouvelle:
            continue
        _deja = c.execute("""SELECT id FROM attributions_prochain
                              WHERE cle=? AND date_fin IS NULL LIMIT 1""",
                          ("M:" + _ml,)).fetchone()
        if _deja:
            continue  # héritage déjà posé à une séance antérieure : gardé
        _slot = _ancienne[(_i + 1) % len(_ancienne)]
        _row = c.execute("""SELECT texte, qui, auteur_nom FROM intentions_reserve
                              WHERE numero_med=? AND active=1 AND equipe_id=?
                              ORDER BY id ASC LIMIT 1""",
                          (_slot, int(eid))).fetchone()
        if not _row or not str(_row[0] or "").strip():
            continue
        _qui = (str(_row[1] or "").strip() or str(_row[2] or "").strip() or None)
        c.execute("DELETE FROM attributions_prochain WHERE cle=?", ("M:" + _ml,))
        c.execute("""INSERT INTO attributions_prochain
                     (cle, numero_med, texte, qui, date_debut, date_fin)
                     VALUES (?, ?, ?, ?, ?, NULL)""",
                  ("M:" + _ml, _slot, str(_row[0]).strip(), _qui,
                   date.today().isoformat()))


def intention_reserve_pour_numero(numero_med, cycle=None, jour_exclu=None,
                                  nom_exclu=None, equipe_id=None,
                                  en_place=False):
    """TIRAGE DANS LA RÉSERVE (v7.9.3) : retourne (texte, QUI) de l'intention
    placée au N° méd. du lecteur, ou None si cet emplacement est vide.
    v7.9.4 — seules les intentions ACTIVES sont tirées (une par N° en régime
    normal ; stock tournant élargi quand les demandes abondent) et la règle
    d'or s'applique aussi ici : jour_exclu (jour de naissance du lecteur)
    écarte l'intention qu'il a lui-même confiée. La rotation suit la fenêtre
    glissante de 20 jours quand plusieurs intentions coexistent au même N°.
    v7.13.0 — LA PORTÉE D'ÉQUIPE : equipe_id (le membre qui tire) limite le
    tirage aux intentions de SON équipe et à celles sans équipe — une
    intention de la ⛓️ chaîne d'une équipe ne peut pas être portée par un
    membre d'une autre équipe, quand bien même les N° méd. seraient
    identiques. nom_exclu complète la règle d'or côté membre (son nom de
    fiche). en_place=True rend l'intention EN PLACE (la plus ancienne encore
    active — celle que la chaîne a posée et que le remplacement réécrit sur
    place) au lieu du stock tournant. v7.13.4 — LA PRIORITÉ DE LA CHAÎNE
    rétablie (v7.13.0) : une intention de la ⛓️ Chaîne posée à ce N° méd. EST
    la principale — la rotation ne joue que parmi les visiteuses."""
    _num = _numero_med_normale(numero_med)
    if _num is None:
        return None
    try:
        _assurer_table_reserve()
        # v7.9.10 — le réveil puis le filtre : seules les intentions
        # PUBLIÉES (ou d'avant v7.9.10) nourrissent le tirage — rien ne
        # s'affiche avant 00h00 du jour suivant son entrée en réserve.
        # v7.9.20 — la durée de vie passe d'abord : une intention échue ne
        # nourrit plus le tirage.
        publier_reserve_due()
        purger_reserve_expiree()
        _sql = """SELECT texte, qui, auteur_nom, jour_naissance, source
                  FROM intentions_reserve
                  WHERE numero_med=? AND active=1
                    AND (publiee IS NULL OR publiee<>0)"""
        _prm = [_num]
        if equipe_id is not None:
            _sql += " AND (equipe_id IS NULL OR equipe_id=?)"
            _prm.append(int(equipe_id))
        _sql += " ORDER BY id ASC"
        rows = c.execute(_sql, _prm).fetchall()
        if jour_exclu is not None or nom_exclu:
            rows = [r for r in rows
                    if not _est_propre_a(r[1], r[2], r[3], nom_exclu, jour_exclu)]
        if not rows:
            return None
        # v7.13.4 — LA PRIORITÉ DE LA CHAÎNE (v7.13.0, retrouvée) : une
        # intention de la ⛓️ Chaîne (source='chaine') posée à ce N° méd. EST
        # la principale — toujours, pour le membre comme pour le visiteur ;
        # la rotation par cycle de 20 jours ne joue que parmi les intentions
        # de visiteurs. en_place=True rend la même rangée : celle que la
        # chaîne a posée et que le remplacement réécrit sur place.
        _ch_rows = [r for r in rows if r[4] == "chaine"]
        if _ch_rows:
            _sel = _ch_rows[0]
        elif en_place:
            _sel = rows[0]
        else:
            if cycle is None:
                cycle = (date.today() - date(2024, 1, 1)).days // 20
            _sel = rows[int(cycle) % len(rows)]
        _qui = (str(_sel[1] or "").strip()
                or str(_sel[2] or "").strip()
                or "notre prochain")
        return (str(_sel[0]).strip(), _qui)
    except Exception as e:
        logger.warning(f"intention_reserve_pour_numero : {e!r}")
        return None


def intentions_reserve_du_numero(numero_med, texte_exclu=None, jour_exclu=None,
                                 nom_exclu=None, equipe_id=None, source=None):
    """TOUTES les intentions d'un N° méd. (v7.9.19) — la réserve accepte
    désormais plusieurs intentions au même N° (le surplus). Cette fonction
    les rend TOUTES : liste de (texte, qui), les plus anciennes d'abord.
    texte_exclu : retire de la liste l'intention déjà montrée à part (la
    ligne principale du tirage) — le lecteur ne la lit pas deux fois.
    jour_exclu : règle d'or (le lecteur ne voit jamais la sienne).
    nom_exclu : règle d'or côté MEMBRE (v7.10.1) — le nom de sa fiche
    écarte les intentions notées à son nom dans la réserve.
    Seules les intentions ACTIVES et PUBLIÉES sont rendues.
    v7.13.0 — LA PORTÉE D'ÉQUIPE (equipe_id) : le membre ne lit que les
    intentions de SON équipe et celles sans équipe — jamais celles d'une
    autre équipe (même N° méd. compris). SOURCE (source='visiteur') : ne
    rend que les intentions venues des VISITEURS (Zone du jour, ou anciennes
    lignes sans équipe) — c'est le surplus que les membres PRÉSENTS
    physiquement peuvent lire ; les intentions de la chaîne, elles, ne
    doublent pas la voix d'un autre membre."""
    _num = _numero_med_normale(numero_med)
    if _num is None:
        return []
    try:
        _assurer_table_reserve()
        publier_reserve_due()
        purger_reserve_expiree()
        _sql = """SELECT texte, qui, auteur_nom, jour_naissance
                  FROM intentions_reserve
                  WHERE numero_med=? AND active=1
                    AND (publiee IS NULL OR publiee<>0)"""
        _prm = [_num]
        if equipe_id is not None:
            _sql += " AND (equipe_id IS NULL OR equipe_id=?)"
            _prm.append(int(equipe_id))
        if source == "visiteur":
            _sql += " AND (source='visiteur' OR (source IS NULL AND equipe_id IS NULL))"
        _sql += " ORDER BY id ASC"
        rows = c.execute(_sql, _prm).fetchall()
    except Exception as e:
        logger.warning(f"intentions_reserve_du_numero : {e!r}")
        return []
    _exclu = str(texte_exclu or "").strip()
    _sortie = []
    for (_txt, _qui, _auteur, _jn) in rows:
        if jour_exclu is not None and _jn is not None and int(_jn) == int(jour_exclu):
            continue
        if nom_exclu and (_nom_cle(_qui) == _nom_cle(nom_exclu)
                          or _nom_cle(_auteur) == _nom_cle(nom_exclu)):
            continue
        if _exclu and str(_txt or "").strip() == _exclu:
            continue
        _q = (str(_qui or "").strip() or str(_auteur or "").strip() or "notre prochain")
        _sortie.append((str(_txt or "").strip(), _q))
    return _sortie


def intentions_reserve_surplus(jour_visiteur=None, matloc=None, texte_exclu=None):
    """LE SURPLUS POUR LE LECTEUR (v7.9.19) : « Si un N° méd. contient plus
    d'une intention, le membre comme le visiteur qui médite ce N° méd. verra
    ses intentions augmentées selon le surplus. » Retrouve le N° méd. du
    lecteur (son jour de naissance pour un visiteur, sa fiche membre pour un
    membre) et rend TOUTES les intentions de ce N°, SAUF la ligne principale
    déjà affichée (texte_exclu) et SES PROPRES intentions (règle d'or) :
    pour le visiteur, son jour de naissance ; pour le membre, son jour ET
    son nom de fiche (v7.10.1 — une intention notée à son nom dans la
    réserve ne lui revient plus). Retourne une liste de (texte, qui)."""
    _num = None
    _jour_exclu = jour_visiteur
    _nom_exclu = None
    _eq = None
    _visiteur_seul = False
    if matloc:
        _jour_exclu, _nom_exclu = fiche_membre(matloc)
        _eq, _num, _slot, _pnom = contexte_chaine_membre(matloc)
        if _slot is not None:
            # Présent physiquement : il porte le N° de son prochain — le
            # surplus du N° ne s'affiche pour lui que s'il vient d'un visiteur.
            _num = _slot
            _visiteur_seul = True
    elif jour_visiteur is not None:
        _num = _numero_med_normale(jour_visiteur)
    if _num is None:
        return []
    return intentions_reserve_du_numero(_num, texte_exclu=texte_exclu,
                                        jour_exclu=_jour_exclu,
                                        nom_exclu=_nom_exclu,
                                        equipe_id=_eq,
                                        source="visiteur" if _visiteur_seul else None)


# ======================================================================
# v7.15.0 — LE MÉMOIRE DE L'AUBERGISTE (Luc 10,35)
# ======================================================================
# « Le lendemain, il tire deux deniers, les donne à l'hôte et dit :
#   Prends soin de cet homme. Et ce que tu dépenseras en plus, je te le
#   rendrai quand je reviendrai. » — Luc 10,35
# Dans la ⛓️ chaîne, chaque équipier est cet aubergiste : à la séance,
# l'intention confiée est déposée au N° méd. de la personne PRIÉE
# (v7.11.0), et le maillon qui porte ce N° la garde jusqu'à la prochaine
# séance — ses deux deniers. Le surplus des visiteurs est le « ce que tu
# dépenseras en plus » (v7.9.19), et la nouvelle séance est le « quand je
# reviendrai ». Sans séance ouverte, ou emplacement vide, « La Paix dans
# le monde » veille d'office — la règle de la maison (secours de la
# chaîne, INTENTIONS_UNIVERSELLES[0]). La carte du même nom dans l'Espace
# personnel relit ce mémoire — AUCUNE écriture : on ne fait que relire ce
# que la base sait déjà, et elle ne note jamais une prière absente.


def memoire_aubergiste(matloc, limite=5):
    """Le mémoire du portage d'un membre (v7.15.0), lecture seule — la
    matière de la carte « 🛖 Mémoire de l'aubergiste : Luc 10,35 », sœur de
    « 📿 Mémoire de mes dizaines ».
    matloc : le membre aubergiste. limite : nombre de portages passés
    relus (les plus récents d'abord).
    Retourne un dict (toujours, même hors chaîne — jamais d'exception) :
      {equipe_id, equipe_nom, numero_med, slot, prochain_nom,
       seance_date,            # ISO de la séance en vigueur (None si aucune)
       depot, depot_qui,       # l'intention EN PLACE à son slot (la même
                               # voix que sa dizaine) ; None → « La Paix
                               # dans le monde » veille à sa place
       surplus,                # [(texte, qui)] — les intentions confiées
                               # par les visiteurs (« ce que tu dépenseras
                               # en plus »)
       heritage,               # (texte, qui) hors chaîne — l'intention
                               # portée à sa dernière présence, gardée
                               # jusqu'à son retour
       dizaines,               # dizaines notées depuis la séance (le
                               # cahier ne retient que ce qui se pointe)
       portages}               # [{date, date_fin, slot, depots, dizaines}]
                               # les portages refermés — les deux deniers
                               # déposés à chaque période, tels que la
                               # base les retient encore.
    Règle d'or (v7.10.1) appliquée comme dans la dizaine : le membre ne
    voit jamais la sienne. Aucun geste n'écrit ici."""
    _vide = {"equipe_id": None, "equipe_nom": None, "numero_med": None,
             "slot": None, "prochain_nom": None, "seance_date": None,
             "depot": None, "depot_qui": None, "surplus": [], "heritage": None,
             "dizaines": 0, "portages": []}
    _k = str(matloc or "").upper().strip()
    if not _k:
        return _vide
    try:
        _eq, _num, _slot, _pnom = contexte_chaine_membre(_k)
    except Exception as e:
        logger.warning(f"memoire_aubergiste (contexte) : {e!r}")
        return _vide
    _mem = dict(_vide)
    _mem["equipe_id"] = _eq
    _mem["numero_med"] = _num
    _mem["slot"] = _slot
    _mem["prochain_nom"] = _pnom
    if not _eq:
        return _mem
    try:
        _r_eq = c.execute("SELECT nom_equipe FROM equipes WHERE id=?",
                          (int(_eq),)).fetchone()
        _mem["equipe_nom"] = (_r_eq[0] if _r_eq else None)
    except Exception as e:
        logger.warning(f"memoire_aubergiste (équipe) : {e!r}")
    # La séance en vigueur et l'historique (le plus récent d'abord)
    _hist = []
    try:
        _hist = historique_chaines_seance(int(_eq),
                                          limite=max(int(limite) + 1, 2))
    except Exception as e:
        logger.warning(f"memoire_aubergiste (historique) : {e!r}")
    if _hist and _hist[0][1]:
        _mem["seance_date"] = str(_hist[0][1])[:10]
    # La règle d'or du lecteur : jour ET nom de sa fiche, comme à la dizaine
    _jour_exclu, _nom_exclu = fiche_membre(_k)

    def _d_iso(_s):
        try:
            return date.fromisoformat(str(_s)[:10])
        except Exception:
            return None

    def _dizaines_de(_deb, _fin=None):
        """Les dizaines notées du membre sur une période (le cahier du jour
        — lecture douce : la table peut dormir, le compte rend zéro)."""
        try:
            _assurer_dizaines_journal()
            _prm = [str(_k), str(_deb)]
            _sql = ("SELECT COUNT(*) FROM dizaines_journal "
                    "WHERE matloc=? AND jour>=? AND type='membre'")
            if _fin:
                _sql += " AND jour<?"
                _prm.append(str(_fin))
            return int(c.execute(_sql, _prm).fetchone()[0] or 0)
        except Exception as e:
            logger.warning(f"memoire_aubergiste (dizaines) : {e!r}")
            return 0

    # LE DÉPÔT D'AUJOURD'HUI — l'intention EN PLACE à son slot, la même
    # voix que la ligne de sa dizaine ; vide → « La Paix dans le monde »
    # veille d'office jusqu'à la prochaine séance.
    if _slot is not None:
        try:
            _res = intention_reserve_pour_numero(
                _slot, jour_exclu=_jour_exclu, nom_exclu=_nom_exclu,
                equipe_id=int(_eq), en_place=True)
        except Exception as e:
            logger.warning(f"memoire_aubergiste (dépôt) : {e!r}")
            _res = None
        if _res and str(_res[0] or "").strip():
            _mem["depot"] = str(_res[0]).strip()
            _mem["depot_qui"] = (str(_res[1] or "").strip() or None)
        try:
            _mem["surplus"] = intentions_reserve_surplus(matloc=_k)
        except Exception as e:
            logger.warning(f"memoire_aubergiste (surplus) : {e!r}")
        if _mem["seance_date"]:
            _mem["dizaines"] = _dizaines_de(_mem["seance_date"])
    # L'HÉRITAGE — hors de la chaîne (présent spirituellement), l'intention
    # portée à sa dernière présence physique reste attachée sans échéance
    # jusqu'à son retour (v7.13.0) : l'aubergiste garde son dépôt même loin.
    elif _num:
        try:
            _att = prochain_attache("M:" + _k)
        except Exception as e:
            logger.warning(f"memoire_aubergiste (héritage) : {e!r}")
            _att = None
        if _att and str(_att[0] or "").strip():
            _mem["heritage"] = (str(_att[0]).strip(),
                                str(_att[1] or "").strip() or None)
    # LES PORTAGES REFERMÉS — séance après séance : les deux deniers
    # déposés à SON slot sur la période (tels que la base les retient
    # encore — une intention remplacée en place n'a plus l'ancien texte),
    # et les dizaines notées sur la même période.
    try:
        _chrono = list(reversed(_hist[:max(int(limite) + 1, 2)]))  # ancien d'abord
        for _i in range(len(_chrono) - 1):  # la dernière = séance en vigueur
            (_hid_i, _hd_i, _ho_i, _ha_i, _henr_i) = _chrono[_i]
            (_hid_f, _hd_f, _ho_f, _ha_f, _henr_f) = _chrono[_i + 1]
            if _num is None:
                continue
            try:
                _nums = [int(x) for x in str(_ho_i or "").split(",") if str(x).strip()]
            except ValueError:
                _nums = []
            if _num not in _nums:
                continue  # pas aubergiste sur cette période
            _slot_i = _nums[(_nums.index(_num) + 1) % len(_nums)]
            _d_deb, _d_fin = _d_iso(_hd_i), _d_iso(_hd_f)
            if _d_deb is None:
                continue
            _depots = []
            try:
                _rows = c.execute("""SELECT texte, qui, auteur_nom, jour_naissance
                                       FROM intentions_reserve
                                      WHERE equipe_id=? AND numero_med=?
                                        AND (source IS NULL OR source='chaine')
                                        AND TRIM(COALESCE(texte,'')) != ''
                                        AND date_ajout >= ? AND date_ajout < ?
                                      ORDER BY id ASC""",
                                  (int(_eq), int(_slot_i),
                                   _d_deb.isoformat(),
                                   (_d_fin.isoformat() if _d_fin
                                    else date.today().isoformat()))).fetchall()
                for (_t, _q, _a, _jn) in _rows:
                    if _est_propre_a(_q, _a, _jn, _nom_exclu, _jour_exclu):
                        continue  # la règle d'or vaut aussi au mémoire
                    _depots.append((str(_t).strip(),
                                    str(_q or "").strip()
                                    or str(_a or "").strip() or None))
            except Exception as e:
                logger.warning(f"memoire_aubergiste (dépôts passés) : {e!r}")
            _mem["portages"].append({
                "date": _d_deb.isoformat(),
                "date_fin": (_d_fin.isoformat() if _d_fin else None),
                "slot": _slot_i, "depots": _depots,
                "dizaines": _dizaines_de(_d_deb.isoformat(),
                                         _d_fin.isoformat() if _d_fin else None)})
    except Exception as e:
        logger.warning(f"memoire_aubergiste (portages) : {e!r}")
    return _mem


# ======================================================================
# v7.9.4 — L'ATTACHEMENT DE L'INTENTION DU PROCHAIN
# ======================================================================
# « L'intention du prochain attribuée à un membre / visiteur s'attache à
# lui sur la période désignée (membre) ou sur 20 jours (visiteur). » —
# même si la réserve se renouvelle entre-temps, chacun garde SON intention
# jusqu'au bout de sa période ; la suivante sera tirée dans la réserve
# renouvelée. cle = 'M:{matloc}' (membre) ou 'J:{n° méd.}' (visiteur).

DUREE_ATTACHEMENT = 20


def prochain_attache(cle):
    """L'intention actuellement attachée à cette clé (v7.9.4) :
    (texte, qui) ou None si aucune / période échue."""
    if not cle:
        return None
    try:
        _assurer_table_attributions()
        _auj = date.today().isoformat()
        row = c.execute("""SELECT texte, qui FROM attributions_prochain
                           WHERE cle=? AND (date_fin IS NULL OR date_fin>=?)
                           ORDER BY id DESC LIMIT 1""", (cle, _auj)).fetchone()
        if row and str(row[0] or "").strip():
            return (str(row[0]).strip(),
                    (str(row[1] or "").strip() or "notre prochain"))
    except Exception as e:
        logger.warning(f"prochain_attache : {e!r}")
    return None


def attribuer_prochain(cle, texte, qui=None, numero_med=None, duree=None):
    """Attache l'intention reçue à son lecteur (v7.9.4) pour sa période
    (visiteur : 20 jours ; membre : période désignée — la même fenêtre,
    la désignation du responsable encadrant). Un nouveau tirage remplace
    proprement l'ancienne attribution (les vieilles lignes restent en
    historique). Tolérante : jamais bloquante pour la page."""
    if not cle:
        return
    try:
        _assurer_table_attributions()
        _deb = date.today()
        _fin = _deb.fromordinal(_deb.toordinal()
                                + (int(duree) if duree else DUREE_ATTACHEMENT) - 1)
        c.execute("DELETE FROM attributions_prochain WHERE cle=?", (cle,))
        c.execute("""INSERT INTO attributions_prochain
                     (cle, numero_med, texte, qui, date_debut, date_fin)
                     VALUES (?, ?, ?, ?, ?, ?)""",
                  (cle, numero_med, str(texte or "").strip(),
                   (str(qui).strip() or None) if qui else None,
                   _deb.isoformat(), _fin.isoformat()))
        commit_and_sync()
    except Exception as e:
        logger.warning(f"attribuer_prochain : {e!r}")


def date_intention_en_priere(contact):
    """Date d'émission de l'intention « en prière » portée par ce contact
    (v7.9.4 — pour le message au fidèle qui revient). None si libre."""
    cle = _contact_cle(contact)
    if not cle:
        return None
    def _parse(s):
        try:
            return date.fromisoformat(str(s)[:10])
        except Exception:
            return None
    try:
        for (ct, d_sub, d_st) in c.execute(
                """SELECT auteur_contact, date_soumission, date_statut
                   FROM intentions_equipes
                   WHERE statut='en_priere' AND auteur_contact IS NOT NULL""").fetchall():
            if _contact_cle(ct) == cle:
                return _parse(d_st) or _parse(d_sub)
    except Exception as e:
        logger.warning(f"date_intention_en_priere : {e!r}")
    return None


# ======================================================================
# v7.9.20 — LA MÉMOIRE D'UN JOUR DES CARTES (« 🔔 feuillet mensuel »,
# « 📿 Ta dizaine du jour »)
# ======================================================================
# Les cartes de l'Espace de Prière se referment pour la journée quand le
# fidèle les marque (« 📌 Marquer l'alerte comme lue », « J'ai honoré mon
# engagement de ce jour »). Jusqu'ici la mémoire vivait dans la session et
# dans un cookie du navigateur : au rechargement, la session est vidée et,
# quand l'Espace est vu depuis une page extérieure (le site), le navigateur
# refuse les cookies dits « tierce partie » — la carte revenait donc, sans
# cesse. Désormais la mémoire vit EN BASE : elle tient au rechargement
# comme à la navigation ; la carte revient le lendemain (ou quand un
# NOUVEAU feuillet paraît — la clé porte alors un autre nom). Le lecteur
# est reconnu par une clé sans cookie ni session (MatLoc du membre,
# empreinte hachée de la consultation pour un visiteur — voir
# _cle_lecteur_pdr dans views/view_espace_membre.py) : aucune donnée
# personnelle n'est gardée, et le ménage des jours passés part à chaque
# écriture.


def _assurer_table_cartes_vues():
    """Création douce de cartes_vues (bases distantes anciennes).
    v7.10.1 — le contrôle ne se pose qu'UNE FOIS par processus."""
    if _table_reconnue("cartes_vues"):
        return
    try:
        c.execute("SELECT 1 FROM cartes_vues LIMIT 1")
    except Exception:
        try:
            c.execute("""CREATE TABLE IF NOT EXISTS cartes_vues (
                            cle TEXT NOT NULL,
                            carte TEXT NOT NULL,
                            jour TEXT NOT NULL,
                            UNIQUE(cle, carte, jour))""")
            commit_and_sync()
        except Exception as e:
            logger.warning(f"_assurer_table_cartes_vues : {e!r}")
    _table_averee("cartes_vues")


def marquer_carte_vue(cle, carte):
    """Note que CE lecteur (clé) a marqué CETTE carte aujourd'hui (v7.9.20)
    — la mémoire d'un jour, tenue en base, qui survit au rechargement.
    Le ménage des jours passés part en même temps. Silencieuse : jamais de
    plantage pour le fidèle. Retourne True si la mémoire est notée."""
    _cle = str(cle or "").strip()
    _carte = str(carte or "").strip()
    if not _cle or not _carte:
        return False
    try:
        _assurer_table_cartes_vues()
        _auj = date.today().isoformat()
        c.execute("DELETE FROM cartes_vues WHERE jour < ?", (_auj,))
        c.execute("INSERT OR IGNORE INTO cartes_vues (cle, carte, jour) "
                  "VALUES (?, ?, ?)", (_cle, _carte, _auj))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"marquer_carte_vue : {e!r}")
        return False


def carte_deja_vue(cle, carte):
    """1 si CE lecteur a déjà marqué CETTE carte aujourd'hui, 0 sinon
    (v7.9.20) — la mémoire d'un jour, tenue en base."""
    _cle = str(cle or "").strip()
    _carte = str(carte or "").strip()
    if not _cle or not _carte:
        return 0
    try:
        _assurer_table_cartes_vues()
        return 1 if c.execute(
            "SELECT 1 FROM cartes_vues WHERE cle=? AND carte=? AND jour=? LIMIT 1",
            (_cle, _carte, date.today().isoformat())).fetchone() else 0
    except Exception as e:
        logger.warning(f"carte_deja_vue : {e!r}")
        return 0


def dizaine_visiteur_pointee(jrnais):
    """1 si un VISITEUR de ce jour de naissance a déjà compté sa dizaine
    aujourd'hui (v7.9.20) — pour retrouver « ✅ Merci Sainte Mère … » après
    un rechargement, sans jamais compter deux fois le même passage."""
    try:
        _j = int(jrnais)
    except (TypeError, ValueError):
        return 0
    try:
        _assurer_dizaines_journal()
        return 1 if c.execute(
            """SELECT 1 FROM dizaines_journal
               WHERE type='visiteur' AND jrnais=? AND jour=? LIMIT 1""",
            (_j, date.today().isoformat())).fetchone() else 0
    except Exception as e:
        logger.warning(f"dizaine_visiteur_pointee : {e!r}")
        return 0


# ====================================================================
# v7.10.0 — LA RÉCUPÉRATION DES DIZAINES PRIÉES HORS LIGNE
# L'application de méditation du quotidien (hors internet) confie au
# Gestionnaire la mémoire des jours priés : chaque jour retrouvé dans le
# fichier rejoint le journal des dizaines, comme si le fidèle avait
# cliqué « ✕ Terminer » ce jour-là. La récupération est IDEMPOTENTE —
# repasser le même fichier n'ajoute jamais deux fois la même journée
# (membre : UNIQUE(matloc, jour) ; visiteur : contrôle (jrnais, jour)).
# Les journées à venir ne sont jamais acceptées (on ne prie pas
# demain), et une récupération ne dépasse jamais MAX_IMPORT jours.
# ====================================================================

MAX_IMPORT_DIZAINES = 400


def importer_dizaines_hors_ligne(matloc=None, nom=None, jrnais=None,
                                 equipe_id=None, paroisse_id=None,
                                 est_membre=True, jours=None):
    """Reçoit la liste des jours priés hors ligne (ISO AAAA-MM-JJ) et les
    note dans le journal des dizaines. Retourne (ajoutés, déjà comptés,
    ignorés). Silencieuse sur les lignes incompréhensibles : seuls les
    jours véritables entrent."""
    _ajoutes, _deja, _ignores = 0, 0, 0
    try:
        _assurer_dizaines_journal()
    except Exception as e:
        logger.warning(f"importer_dizaines_hors_ligne : {e!r}")
        return (0, 0, 0)
    _auj = date.today().isoformat()
    _propres, _vus = [], set()
    for j in (jours or []):
        _j = str(j or "").strip()
        if not _j or _j in _vus:
            continue
        _vus.add(_j)
        # ni le futur, ni ce qui n'est pas une date honnête
        try:
            _d = date.fromisoformat(_j)
        except ValueError:
            _ignores += 1
            continue
        if _j > _auj:
            _ignores += 1
            continue
        _propres.append(_j)
    if len(_propres) > MAX_IMPORT_DIZAINES:
        _ignores += len(_propres) - MAX_IMPORT_DIZAINES
        _propres = _propres[:MAX_IMPORT_DIZAINES]
    try:
        if est_membre:
            _mat = str(matloc or "").strip().upper()
            if not _mat:
                return (0, 0, len(_propres) + _ignores)
            _la = c.execute(
                "SELECT jour FROM dizaines_journal WHERE matloc=?",
                (_mat,)).fetchall()
            _la = {str(r[0]) for r in _la}
            for _j in _propres:
                if _j in _la:
                    _deja += 1
                    continue
                c.execute("""INSERT INTO dizaines_journal
                             (matloc, nom, type, jrnais, equipe_id,
                              paroisse_id, jour, heure)
                             VALUES (?, ?, 'membre', NULL, ?, ?, ?, ?)""",
                          (_mat, nom or None, equipe_id, paroisse_id, _j,
                           datetime.now().strftime("%H:%M")))
                _la.add(_j)
                _ajoutes += 1
        else:
            try:
                _jrn = int(jrnais)
            except (TypeError, ValueError):
                return (0, 0, len(_propres) + _ignores)
            for _j in _propres:
                _pris = c.execute(
                    """SELECT 1 FROM dizaines_journal
                       WHERE type='visiteur' AND jrnais=? AND jour=?
                       LIMIT 1""", (_jrn, _j)).fetchone()
                if _pris:
                    _deja += 1
                    continue
                c.execute("""INSERT INTO dizaines_journal
                             (matloc, nom, type, jrnais, equipe_id,
                              paroisse_id, jour, heure)
                             VALUES (NULL, NULL, 'visiteur', ?, ?, ?, ?, ?)""",
                          (_jrn, equipe_id, paroisse_id, _j,
                           datetime.now().strftime("%H:%M")))
                _ajoutes += 1
        if _ajoutes:
            commit_and_sync()
        return (_ajoutes, _deja, _ignores)
    except Exception as e:
        logger.warning(f"importer_dizaines_hors_ligne : {e!r}")
        return (0, _deja, _ignores)


# ====================================================================
# v7.10.0 — LE QUESTIONNAIRE DU FEUILLET MENSUEL
# Chaque mois, la cellule Communication reprend les questions et les
# exercices du feuillet reçu, et les propose en questionnaire aux
# MEMBRES comme aux VISITEURS (page 🕯️ Thème → Vue d'ensemble, sous le
# feuillet). Un membre répond sous son MatLoc (il retrouve et peut
# corriger ses réponses) ; un visiteur signe du nom qu'il choisit.
# Répondre à nouveau remplace les réponses précédentes du même lecteur
# — jamais celles des autres.
# ====================================================================

TYPES_REPONSE = {"texte": "✍️ Texte libre", "oui_non": "🔘 Oui ou Non",
                 "choix": "🔠 Choix proposés"}


def _assurer_tables_questionnaire():
    """Création douce des deux tables du questionnaire (bases distantes
    anciennes créées avant la v7.10.0).
    v7.10.1 — le contrôle ne se pose qu'UNE FOIS par processus."""
    if _table_reconnue("feuillet_questions"):
        return True
    _ok = True
    for _t in ("feuillet_questions", "feuillet_reponses"):
        try:
            c.execute(f"SELECT 1 FROM {_t} LIMIT 1")
        except Exception:
            try:
                c.execute("""CREATE TABLE IF NOT EXISTS feuillet_questions (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                annee_debut INTEGER NOT NULL,
                                mois INTEGER NOT NULL,
                                ordre INTEGER,
                                question TEXT NOT NULL,
                                type_reponse TEXT DEFAULT 'texte',
                                choix TEXT,
                                obligatoire INTEGER DEFAULT 0,
                                active INTEGER DEFAULT 1)""")
                c.execute("""CREATE TABLE IF NOT EXISTS feuillet_reponses (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                question_id INTEGER NOT NULL,
                                annee_debut INTEGER NOT NULL,
                                mois INTEGER NOT NULL,
                                cle TEXT NOT NULL,
                                qui_nom TEXT,
                                qui_type TEXT DEFAULT 'visiteur',
                                reponse TEXT,
                                equipe_id INTEGER,
                                paroisse_id INTEGER,
                                date_reponse TEXT)""")
                commit_and_sync()
            except Exception as e:
                logger.warning(f"_assurer_tables_questionnaire : {e!r}")
                _ok = False
    if _ok:
        _table_averee("feuillet_questions")
    return _ok


def feuillet_questions_lister(annee_debut, mois, actives_seules=True):
    """[(id, ordre, question, type_reponse, choix, obligatoire, active)]
    du mois pastoral demandé, dans l'ordre composé."""
    try:
        _assurer_tables_questionnaire()
        _ph = " AND active=1" if actives_seules else ""
        return c.execute(
            f"""SELECT id, ordre, question, type_reponse, choix,
                       obligatoire, active
                FROM feuillet_questions
                WHERE annee_debut=? AND mois=?{_ph}
                ORDER BY COALESCE(ordre, 9999), id""",
            (int(annee_debut), int(mois))).fetchall()
    except Exception as e:
        logger.warning(f"feuillet_questions_lister : {e!r}")
        return []


def feuillet_questionnaire_existe(annee_debut, mois):
    """1 si le mois pastoral porte au moins UNE question active."""
    return 1 if feuillet_questions_lister(annee_debut, mois, True) else 0


# ─────────────────────────────────────────────────────────────────────────────
# v7.10.2 — LE QUESTIONNAIRE SOUMIS AU DIOCÈSE
# « Le questionnaire du feuillet, n'est-il pas soumis au diocèse ? » —
# Si, désormais. Comme le feuillet lui-même (v7.8.6) : le Service
# Communication prépare les questions, puis « 📨 Soumettre le questionnaire
# au diocèse » ; le diocèse SEUL valide (« ✅ Publier » au SAS), et rien ne
# parvient aux fidèles avant. La validation du mois = une soumission
# type_contenu='questionnaire' passée à statut='publie' (convention :
# date_evenement = année pastorale, lieu = mois pastoral, comme le feuillet).
# ─────────────────────────────────────────────────────────────────────────────

def feuillet_questionnaire_soumission(annee_debut, mois):
    """La DERNIÈRE soumission du questionnaire pour ce mois pastoral :
    (id, statut, motif_refus, date_soumission, date_decision, date_publication_prevue)
    ou None si le questionnaire n'a jamais été soumis."""
    try:
        return c.execute("""SELECT id, statut, motif_refus, date_soumission,
                                   date_decision, date_publication_prevue
                            FROM soumissions_comm
                            WHERE type_contenu='questionnaire'
                              AND date_evenement=? AND lieu=?
                            ORDER BY id DESC LIMIT 1""",
                         (str(int(annee_debut)), str(int(mois)))).fetchone()
    except Exception as e:
        logger.warning(f"feuillet_questionnaire_soumission : {e!r}")
        return None


def feuillet_questionnaire_publie(annee_debut, mois):
    """1 si le diocèse a VALIDÉ le questionnaire de ce mois pastoral (au
    moins une soumission 'questionnaire' du mois passée à 'publie'). C'est
    le voile côté fidèles : tant qu'il n'est pas levé, le questionnaire ne
    paraît pas dans l'Espace de Prière."""
    try:
        return bool(c.execute("""SELECT 1 FROM soumissions_comm
                                 WHERE type_contenu='questionnaire'
                                   AND date_evenement=? AND lieu=?
                                   AND statut='publie'
                                 ORDER BY id DESC LIMIT 1""",
                              (str(int(annee_debut)),
                               str(int(mois)))).fetchone())
    except Exception as e:
        logger.warning(f"feuillet_questionnaire_publie : {e!r}")
        return False


def feuillet_questionnaire_soumettre(annee_debut, mois, resume, auteur_id=None,
                                     version_corrigee=False):
    """Soumet le questionnaire du mois au diocèse (v7.10.2) : une ligne
    type_contenu='questionnaire', statut='attente', avec un résumé lisible
    des questions en contenu_texte. Retourne (ok, message prêt à afficher)."""
    _mois_noms = ["Septembre", "Octobre", "Novembre", "Décembre", "Janvier",
                  "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août"]
    _m = int(mois) if 1 <= int(mois) <= 12 else 1
    _titre = (f"Questionnaire du feuillet N°{_m} — {_mois_noms[_m - 1]} "
              f"{int(annee_debut)}")
    if version_corrigee:
        _titre += " (version corrigée)"
    try:
        _assurer_tables_questionnaire()
        c.execute("""INSERT INTO soumissions_comm
                     (auteur_id, type_contenu, titre, contenu_texte,
                      image_url, fichier_url, video_url, date_evenement,
                      lieu, statut, date_soumission, paroisse_cible)
                     VALUES (?, 'questionnaire', ?, ?, NULL, NULL, NULL,
                             ?, ?, 'attente', ?, NULL)""",
                  (auteur_id, _titre, str(resume or ""),
                   str(int(annee_debut)), str(int(mois)),
                   date.today().isoformat()))
        commit_and_sync()
        return (True, "Questionnaire soumis au diocèse. ✅ Rien ne sera montré "
                      "aux fidèles sans sa validation — la soumission apparaît "
                      "dans « 🟡 En attente de validation » côté diocèse.")
    except Exception as e:
        logger.warning(f"feuillet_questionnaire_soumettre : {e!r}")
        return (False, "La soumission n'a pas pu être notée — réessaie.")


def feuillet_question_ajouter(annee_debut, mois, question,
                              type_reponse="texte", choix=None,
                              obligatoire=0):
    """Ajoute une question en fin de liste. Retourne son id (ou None)."""
    _q = str(question or "").strip()
    if not _q:
        return None
    try:
        _assurer_tables_questionnaire()
        _n = c.execute("""SELECT COUNT(*) FROM feuillet_questions
                          WHERE annee_debut=? AND mois=?""",
                       (int(annee_debut), int(mois))).fetchone()[0]
        _t = type_reponse if type_reponse in TYPES_REPONSE else "texte"
        _ch = str(choix or "").strip() if _t == "choix" else None
        if _t == "choix" and not _ch:
            _t, _ch = "texte", None
        c.execute("""INSERT INTO feuillet_questions
                     (annee_debut, mois, ordre, question, type_reponse,
                      choix, obligatoire, active)
                     VALUES (?, ?, ?, ?, ?, ?, ?, 1)""",
                  (int(annee_debut), int(mois), _n + 1, _q, _t, _ch,
                   1 if obligatoire else 0))
        commit_and_sync()
        return c.execute("""SELECT id FROM feuillet_questions
                            WHERE annee_debut=? AND mois=? AND question=?
                            ORDER BY id DESC LIMIT 1""",
                         (int(annee_debut), int(mois), _q)).fetchone()[0]
    except Exception as e:
        logger.warning(f"feuillet_question_ajouter : {e!r}")
        return None


def feuillet_question_modifier(id_question, question=None, type_reponse=None,
                               choix=None, obligatoire=None, active=None):
    """Modifie ce qui est fourni ; le reste demeure. Retourne True si écrit."""
    try:
        _assurer_tables_questionnaire()
        _row = c.execute("""SELECT annee_debut, mois, question, type_reponse,
                            choix, obligatoire, active FROM feuillet_questions
                            WHERE id=?""", (int(id_question),)).fetchone()
        if not _row:
            return False
        _q = str(question).strip() if question is not None else _row[2]
        if not _q:
            return False
        _t = type_reponse if type_reponse in TYPES_REPONSE else _row[3]
        _ch = str(choix).strip() if choix is not None else _row[4]
        if _t == "choix" and not _ch:
            _t = "texte"
        if _t != "choix":
            _ch = None
        _ob = _row[5] if obligatoire is None else (1 if obligatoire else 0)
        _ac = _row[6] if active is None else (1 if active else 0)
        c.execute("""UPDATE feuillet_questions
                     SET question=?, type_reponse=?, choix=?, obligatoire=?,
                         active=? WHERE id=?""",
                  (_q, _t, _ch, _ob, _ac, int(id_question)))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"feuillet_question_modifier : {e!r}")
        return False


def feuillet_question_supprimer(id_question):
    """Retire la question ET les réponses qu'elle avait recueillies."""
    try:
        _assurer_tables_questionnaire()
        c.execute("DELETE FROM feuillet_reponses WHERE question_id=?",
                  (int(id_question),))
        c.execute("DELETE FROM feuillet_questions WHERE id=?",
                  (int(id_question),))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"feuillet_question_supprimer : {e!r}")
        return False


def feuillet_question_deplacer(id_question, direction="haut"):
    """Échange la place de la question avec sa voisine (ordre composé)."""
    try:
        _assurer_tables_questionnaire()
        _row = c.execute("""SELECT id, annee_debut, mois, ordre
                            FROM feuillet_questions WHERE id=?""",
                         (int(id_question),)).fetchone()
        if not _row:
            return False
        _qid, _an, _mo, _or = _row
        _toutes = c.execute("""SELECT id, ordre FROM feuillet_questions
                               WHERE annee_debut=? AND mois=?
                               ORDER BY COALESCE(ordre, 9999), id""",
                            (_an, _mo)).fetchall()
        _idx = next((i for i, r in enumerate(_toutes) if r[0] == _qid), None)
        if _idx is None:
            return False
        _autre = _idx - 1 if direction == "haut" else _idx + 1
        if _autre < 0 or _autre >= len(_toutes):
            return False
        _id2 = _toutes[_autre][0]
        c.execute("UPDATE feuillet_questions SET ordre=? WHERE id=?",
                  (_idx + 1, _id2))
        c.execute("UPDATE feuillet_questions SET ordre=? WHERE id=?",
                  (_autre + 1, _qid))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"feuillet_question_deplacer : {e!r}")
        return False


def feuillet_questions_detecter(annee_debut, mois):
    """🔎 Les lignes en forme de question ou d'exercice repérées DANS le
    feuillet du mois (sections déjà saisies) : [(question, titre_section)].
    Le texte reste la référence — la cellule garde la main sur ce qu'elle
    reprend vraiment."""
    try:
        rows = c.execute("""SELECT titre, contenu FROM feuillet_sections
                            WHERE annee_debut=? AND mois=?
                            ORDER BY ordre""",
                         (int(annee_debut), int(mois))).fetchall()
    except Exception as e:
        logger.warning(f"feuillet_questions_detecter : {e!r}")
        return []
    _trouvees, _vus = [], set()
    for _titre, _contenu in rows:
        for _l in (_contenu or "").split("\n"):
            _l = _l.strip().lstrip("*").lstrip("•").lstrip("-").strip()
            if len(_l) < 8 or len(_l) > 320 or "?" not in _l:
                continue
            # retire un éventuel numéro de liste en tête (« 1. », « 2) »…)
            _l = re.sub(r"^\s*\d{1,2}\s*[.)]\s*", "", _l).strip()
            if not _l or _l.lower() in _vus:
                continue
            _vus.add(_l.lower())
            _trouvees.append((_l, (_titre or "").strip()))
    return _trouvees


def feuillet_reponses_enregistrer(annee_debut, mois, reponses, cle,
                                  qui_nom=None, qui_type="visiteur",
                                  equipe_id=None, paroisse_id=None):
    """Reçoit {question_id: réponse} du lecteur (clé) — remplace SES
    réponses du mois (les siennes seulement) et note la date du jour.
    Retourne le nombre de réponses notées (0 si rien à écrire)."""
    _cle = str(cle or "").strip()
    _propres = {int(k): str(v or "").strip()
                for k, v in (reponses or {}).items()
                if str(v or "").strip()}
    if not _cle or not _propres:
        return 0
    try:
        _assurer_tables_questionnaire()
        _ids_valides = {r[0] for r in c.execute(
            """SELECT id FROM feuillet_questions
               WHERE annee_debut=? AND mois=?""",
            (int(annee_debut), int(mois))).fetchall()}
        _propres = {k: v for k, v in _propres.items() if k in _ids_valides}
        if not _propres:
            return 0
        c.execute("""DELETE FROM feuillet_reponses
                     WHERE cle=? AND annee_debut=? AND mois=?""",
                  (_cle, int(annee_debut), int(mois)))
        _auj = date.today().isoformat()
        for _qid, _rep in _propres.items():
            c.execute("""INSERT INTO feuillet_reponses
                         (question_id, annee_debut, mois, cle, qui_nom,
                          qui_type, reponse, equipe_id, paroisse_id,
                          date_reponse)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                      (_qid, int(annee_debut), int(mois), _cle,
                       (qui_nom or None), (qui_type or "visiteur"), _rep,
                       equipe_id, paroisse_id, _auj))
        commit_and_sync()
        return len(_propres)
    except Exception as e:
        logger.warning(f"feuillet_reponses_enregistrer : {e!r}")
        return 0


def feuillet_reponses_de_cle(annee_debut, mois, cle):
    """{question_id: réponse} du lecteur (clé) pour CE mois — pour
    retrouver ses réponses et lui laisser la main de les corriger."""
    _cle = str(cle or "").strip()
    if not _cle:
        return {}
    try:
        _assurer_tables_questionnaire()
        return {r[0]: r[1] for r in c.execute(
            """SELECT question_id, reponse FROM feuillet_reponses
               WHERE cle=? AND annee_debut=? AND mois=?""",
            (_cle, int(annee_debut), int(mois))).fetchall()}
    except Exception as e:
        logger.warning(f"feuillet_reponses_de_cle : {e!r}")
        return {}


def feuillet_reponses_resume(annee_debut, mois):
    """Pour la lecture des réponses reçues : [(id, ordre, question,
    type_reponse, choix, [(qui_nom, qui_type, reponse, date)])], question
    par question, dans l'ordre composé (questions actives ET retirées qui
    avaient reçu des réponses)."""
    try:
        _assurer_tables_questionnaire()
        _qs = c.execute("""SELECT id, ordre, question, type_reponse, choix
                           FROM feuillet_questions
                           WHERE annee_debut=? AND mois=?""",
                        (int(annee_debut), int(mois))).fetchall()
        _noms = {r[0]: (r[1] or "") for r in c.execute(
            """SELECT id, titre FROM feuillet_sections
               WHERE annee_debut=? AND mois=?""",
            (int(annee_debut), int(mois))).fetchall()}
        _out = []
        for _q in _qs:
            _reps = [(r[0], r[1], r[2], r[3]) for r in c.execute(
                """SELECT qui_nom, qui_type, reponse, date_reponse
                   FROM feuillet_reponses WHERE question_id=?
                   ORDER BY date_reponse ASC, id ASC""",
                (_q[0],)).fetchall()]
            _out.append((_q[0], _q[1], _q[2], _q[3], _q[4], _reps))
        # questions retirées mais qui avaient reçu des réponses : la
        # mémoire des fidèles ne disparaît pas de la lecture
        _ids_vus = {q[0] for q in _out}
        _orph = [(r[0],) for r in c.execute(
            """SELECT DISTINCT question_id FROM feuillet_reponses
               WHERE annee_debut=? AND mois=?""",
            (int(annee_debut), int(mois))).fetchall() if r[0] not in _ids_vus]
        for (_qid,) in _orph:
            _reps = [(r[0], r[1], r[2], r[3]) for r in c.execute(
                """SELECT qui_nom, qui_type, reponse, date_reponse
                   FROM feuillet_reponses WHERE question_id=?
                   ORDER BY date_reponse ASC, id ASC""",
                (_qid,)).fetchall()]
            if _reps:
                _out.append((_qid, 9999, "(question retirée du mois)",
                             "texte", None, _reps))
        return sorted(_out, key=lambda q: (q[1] if q[1] is not None else 9999,
                                           q[0]))
    except Exception as e:
        logger.warning(f"feuillet_reponses_resume : {e!r}")
        return []


# ====================================================================
# v7.10.0 — L'ENVOI EN MISSION
# Le responsable d'équipe prépare une mission : titre, objectif, date,
# lieu et la liste des personnes envoyées (de l'équipe ou venues
# d'ailleurs). Le Gestionnaire en tire la FICHE D'ENVOI EN MISSION
# imprimable ; après la mission, la FICHE DE RAPPORT DE MISSION recueille
# le retour (déroulement, grâces, difficultés, propositions).
# ====================================================================

def mission_creer(equipe_id, paroisse_id, titre, objectif,
                  date_mission=None, lieu=None, participants=None,
                  auteur_nom=None, date_debut=None, date_fin=None,
                  groupe=None):
    """Ouvre une mission. `participants` = liste de dicts
    {nom, matloc, contact, externe}. v7.11.1 — la mission se déroule sur
    UNE PÉRIODE : `date_debut` (le lendemain de la dernière séance de
    prière mensuelle) jusqu'à `date_fin` (vide = « jusqu'à la prochaine
    séance »), et `groupe` (A…Z) porte le groupe envoyé quand l'équipe se
    scinde. `date_mission` reste alimenté avec le début pour les anciens
    affichages. Retourne l'id (ou None)."""
    _t = str(titre or "").strip()
    if not _t or not equipe_id:
        return None
    _deb = str(date_debut or date_mission or "").strip() or None
    _fin = str(date_fin or "").strip() or None
    _grp = str(groupe or "").strip().upper()[:1] or "A"
    if not ("A" <= _grp <= "Z"):
        _grp = "A"
    try:
        c.execute("""INSERT INTO missions
                     (equipe_id, paroisse_id, titre, objectif, date_mission,
                      lieu, participants, statut, date_envoi, auteur_nom,
                      date_debut, date_fin, groupe)
                     VALUES (?, ?, ?, ?, ?, ?, ?, 'envoi', ?, ?, ?, ?, ?)""",
                  (int(equipe_id),
                   int(paroisse_id) if paroisse_id else None,
                   _t, (str(objectif).strip() or None),
                   _deb,
                   (str(lieu).strip() or None),
                   json.dumps(participants or [], ensure_ascii=False),
                   date.today().isoformat(),
                   (str(auteur_nom).strip() or None),
                   _deb, _fin, _grp))
        commit_and_sync()
        return c.execute("""SELECT id FROM missions WHERE equipe_id=?
                            ORDER BY id DESC LIMIT 1""",
                         (int(equipe_id),)).fetchone()[0]
    except Exception as e:
        logger.warning(f"mission_creer : {e!r}")
        return None


def missions_equipe(equipe_id, tous=False):
    """[(id, titre, objectif, date_mission, lieu, participants_json,
    statut, date_envoi, auteur_nom, rapport_json, date_rapport,
    date_debut, date_fin, groupe)] de l'équipe, la plus récente d'abord.
    v7.11.1 — la période (date_debut → date_fin, vide = « jusqu'à la
    prochaine séance ») et le groupe (A…Z) voyagent avec la mission.
    tous=False : missions non retirées."""
    try:
        _ph = "" if tous else " AND statut != 'retiree'"
        return c.execute(
            f"""SELECT id, titre, objectif, date_mission, lieu, participants,
                       statut, date_envoi, auteur_nom, rapport, date_rapport,
                       date_debut, date_fin, groupe
                FROM missions WHERE equipe_id=?{_ph}
                ORDER BY id DESC""", (int(equipe_id),)).fetchall()
    except Exception as e:
        logger.warning(f"missions_equipe : {e!r}")
        return []


def mission_prochaine_seance(equipe_id, apres):
    """v7.11.1 — la première séance de prière enregistrée APRÈS le jour
    `apres` (chaîne de séance = la séance mensuelle de l'équipe). C'est
    elle qui referme la période d'une mission laissée « jusqu'à la
    prochaine séance » : dès que la séance suivante est enregistrée, la
    mission connaît sa fin. Retourne la date (str ISO) ou None."""
    if not apres:
        return None
    try:
        _assurer_table_chaine_seances()
        _r = c.execute("""SELECT MIN(date_seance) FROM chaine_seances
                          WHERE equipe_id=? AND date_seance > ?""",
                       (int(equipe_id), str(apres))).fetchone()
        return _r[0] if _r and _r[0] else None
    except Exception as e:
        logger.warning(f"mission_prochaine_seance : {e!r}")
        return None


def mission_rapport_enregistrer(id_mission, rapport):
    """Range le retour de mission (dict → JSON) et passe la mission à
    « rapportee ». Retourne True si écrit."""
    try:
        c.execute("""UPDATE missions SET rapport=?, statut='rapportee',
                     date_rapport=? WHERE id=?""",
                  (json.dumps(rapport or {}, ensure_ascii=False),
                   date.today().isoformat(), int(id_mission)))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"mission_rapport_enregistrer : {e!r}")
        return False


def mission_supprimer(id_mission):
    """Retire définitivement une mission (essai erroné)."""
    try:
        c.execute("DELETE FROM missions WHERE id=?", (int(id_mission),))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"mission_supprimer : {e!r}")
        return False


# ======================================================================
# v7.12.0 — LA CHAÎNE ALERTE SUR LES TÉLÉPHONES
# ======================================================================
# « La mise à jour de la liste de ceux qui n'ont pas encore fait leur
# dizaine et le rappel se feront 4 fois dans la journée : 06h00 - 12h00 -
# 18h00 - 21h00. » Et : « tout visiteur ayant déposé une intention sera
# identifié individuellement comme les membres (les anonymes → Anonyme 1,
# Anonyme 2, Anonyme 3, … selon l'index du dénombrement). »
# Trois pièces s'ajoutent au cœur :
#   ① LE DÉNOMBREMENT des visiteurs de la chaîne — chaque fidèle porteur
#      d'une intention vivante (zone du jour non traitée + réserve active
#      et publiée) reçoit son rang d'entrée dans la chaîne : les anonymes
#      s'appellent Anonyme 1, Anonyme 2, Anonyme 3… ; les signés gardent
#      leur nom. Le contact laissé à l'envoi (WhatsApp / e-mail) voyage
#      avec l'intention (colonne auteur_contact, rétro-remplie) ;
#   ② LES RONDES — 4 fois par jour, la liste des dizaines en attente est
#      mise à jour et le rappel part (table dizaines_rondes, une ronde
#      servie une seule fois quel que soit le nombre de sessions) ;
#   ③ LES ABONNEMENTS PUSH — le téléphone qui a accepté les notifications
#      est connu (push_abonnements) ; les clés VAPID naissent et vivent
#      en base (parametres_app), aucune configuration à faire.
# ----------------------------------------------------------------------

_CONTACT_RESERVE_FAIT_LE = None


def _retroremplir_contact_reserve():
    """v7.12.0 — les intentions déjà en réserve (nées avant la colonne
    auteur_contact) retrouvent le contact laissé par leur fidèle dans la
    zone du jour (le plus récent du même jour de naissance). Une seule
    passe par processus, silencieuse."""
    global _CONTACT_RESERVE_FAIT_LE
    _auj = date.today().isoformat()
    if _CONTACT_RESERVE_FAIT_LE == _auj:
        return
    try:
        c.execute("""UPDATE intentions_reserve SET auteur_contact = (
                        SELECT z.auteur_contact FROM intentions_du_jour z
                        WHERE z.jour_naissance = intentions_reserve.jour_naissance
                          AND z.auteur_contact IS NOT NULL
                        ORDER BY z.id DESC LIMIT 1)
                     WHERE auteur_contact IS NULL AND jour_naissance IS NOT NULL""")
        commit_and_sync()
        _CONTACT_RESERVE_FAIT_LE = _auj
    except Exception as e:
        logger.warning(f"_retroremplir_contact_reserve : {e!r}")


def denombrement_visiteurs_chaine(equipe_id=None, paroisse_id=None):
    """📿 LE DÉNOMBREMENT DE LA CHAÎNE (v7.12.0) — tous les visiteurs qui
    portent actuellement une intention vivante (zone du jour non traitée +
    réserve active et publiée), dans l'ordre où leur intention est entrée
    dans la chaîne : le rang N est LEUR numéro (« Anonyme 1, Anonyme 2… »,
    stable d'un jour à l'autre ; les visiteurs signés gardent leur nom).
    Retourne [(n, jrnais, libellé, contact, source, id_ligne)] — un rang
    par JOUR DE NAISSANCE (la clé discrète de la chaîne ; si un même jour
    a confié plusieurs intentions, une seule ligne compte son rang).
    Scope : équipe OU paroisse (None = toute la chaîne)."""
    _assurer_table_reserve()
    _assurer_table_du_jour()
    _eq_scope, _par_scope = "", ""
    if equipe_id is not None:
        _eq_scope = " AND equipe_id=?"
        _par_scope = " AND equipe_id=?"
    elif paroisse_id is not None:
        _eq_scope = " AND paroisse_id=?"
        _par_scope = " AND paroisse_id=?"
    # DEUX branches (réserve + zone du jour) : la valeur du scope part DEUX fois
    _prm = []
    if equipe_id is not None:
        _prm = [int(equipe_id), int(equipe_id)]
    elif paroisse_id is not None:
        _prm = [int(paroisse_id), int(paroisse_id)]
    try:
        _brutes = c.execute(f"""
            SELECT 'R' AS src, id, auteur_nom, qui, jour_naissance,
                   auteur_contact, date_ajout AS d
            FROM intentions_reserve
            WHERE active=1
              AND (COALESCE(publiee,1)=1
                   OR (publiee=0 AND date_publication IS NOT NULL))
              AND jour_naissance IS NOT NULL{_eq_scope}
            UNION ALL
            SELECT 'Z' AS src, id, auteur_nom, NULL AS qui, jour_naissance,
                   auteur_contact, date_reception AS d
            FROM intentions_du_jour
            WHERE traitee=0 AND jour_naissance IS NOT NULL{_par_scope}
            ORDER BY d ASC, src ASC, id ASC""", tuple(_prm)).fetchall()
    except Exception as e:
        logger.warning(f"denombrement_visiteurs_chaine : {e!r}")
        return []
    _vus, _sortie = {}, []
    for (_src, _id, _nom, _qui, _jn, _ctc, _d) in _brutes:
        _jn = int(_jn) if _jn else 0
        if not _jn or _jn in _vus:
            continue          # un rang par jour de naissance (le plus ancien gagne)
        _vus[_jn] = True
        _n = len(_sortie) + 1
        _lib = (f"Anonyme {_n}" if (_nom is None or str(_qui or "") == "cet anonyme")
                else (str(_nom).strip() or f"Visiteur {_n}"))
        _sortie.append((_n, _jn, _lib,
                        (str(_ctc).strip() if _ctc else "") or "",
                        _src, _id))
    return _sortie


def dizaines_du_jour_attente(equipe_id=None, paroisse_id=None):
    """📿 LA LISTE DES DIZAINES EN ATTENTE (v7.12.0) — (membres, visiteurs)
    qui n'ont PAS encore fait leur dizaine aujourd'hui. Les membres sont
    les actifs de l'équipe (ou de la paroisse) ; les visiteurs sont les
    porteurs d'une intention vivante, identifiés par le dénombrement
    (Anonyme 1, Anonyme 2… — voir denombrement_visiteurs_chaine).
    membres   → [(nom, prénom, whatsapp, équipe, paroisse, matloc)]
    visiteurs → [(n, libellé, contact, jrnais)]"""
    _assurer_dizaines_journal()
    _jour = date.today().isoformat()
    _membres = []
    try:
        if equipe_id:
            _ph, _prm = "AND m.equipe_id=?", [int(equipe_id)]
        elif paroisse_id:
            _ph, _prm = "AND m.paroisse_id=?", [int(paroisse_id)]
        else:
            _ph, _prm = "", []
        _membres = c.execute(
            f"""SELECT m.nom, m.prenom, m.whatsapp,
                       COALESCE(e.nom_equipe, '—'), COALESCE(p.nom, '—'), m.matloc
                FROM membres m
                LEFT JOIN equipes e ON m.equipe_id=e.id
                LEFT JOIN paroisses p ON m.paroisse_id=p.id
                WHERE m.statut='actif' {_ph}
                  AND NOT EXISTS (
                      SELECT 1 FROM dizaines_journal d
                      WHERE d.type='membre' AND d.jour=?
                        AND UPPER(TRIM(d.matloc)) = UPPER(TRIM(m.matloc)))
                ORDER BY e.nom_equipe, m.nom, m.prenom""",
            (*_prm, _jour)).fetchall()
    except Exception as e:
        logger.warning(f"dizaines_du_jour_attente (membres) : {e!r}")
        _membres = []
    _visiteurs = []
    try:
        for (_n, _jn, _lib, _ctc, _src, _id) in denombrement_visiteurs_chaine(
                equipe_id, paroisse_id):
            _pointe = c.execute(
                """SELECT 1 FROM dizaines_journal
                   WHERE type='visiteur' AND jour=? AND jrnais=? LIMIT 1""",
                (_jour, _jn)).fetchone()
            if _pointe:
                continue
            _visiteurs.append((_n, _lib, _ctc, _jn))
    except Exception as e:
        logger.warning(f"dizaines_du_jour_attente (visiteurs) : {e!r}")
    return (_membres, _visiteurs)


# ── LES RONDES DE LA JOURNÉE (4 fois par jour) ──────────────────────────
HEURES_RONDES = ("06:00", "12:00", "18:00", "21:00")


def _assurer_dizaines_rondes():
    """Création douce de dizaines_rondes (bases distantes anciennes)."""
    if _table_reconnue("dizaines_rondes"):
        return
    try:
        c.execute("SELECT id FROM dizaines_rondes LIMIT 1")
    except Exception:
        c.execute("""CREATE TABLE IF NOT EXISTS dizaines_rondes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        jour TEXT NOT NULL,
                        heure_rappel TEXT NOT NULL,
                        servie_le TEXT,
                        nb_membres INTEGER DEFAULT 0,
                        nb_visiteurs INTEGER DEFAULT 0,
                        push_ok INTEGER DEFAULT 0,
                        push_ko INTEGER DEFAULT 0,
                        UNIQUE(jour, heure_rappel))""")
        commit_and_sync()
    _table_averee("dizaines_rondes")


def dizaines_ronde_reserver(jour, heure_rappel):
    """Réserve la ronde (jour, heure) pour CE processus : la décision se
    prend PAR LECTURE (v7.13.1 — le rowcount du conducteur distant récent
    n'est pas fiable) : si la ligne existe déjà, ce n'est pas nous.
    True = c'est nous qui servons la ronde."""
    _assurer_dizaines_rondes()
    try:
        _deja = c.execute("""SELECT 1 FROM dizaines_rondes
                             WHERE jour=? AND heure_rappel=?""",
                          (str(jour), str(heure_rappel))).fetchone()
        if _deja:
            return False
        c.execute("""INSERT INTO dizaines_rondes
                     (jour, heure_rappel) VALUES (?, ?)""",
                  (str(jour), str(heure_rappel)))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"dizaines_ronde_reserver : {e!r}")
        return False


def dizaines_ronde_completer(jour, heure_rappel, servie_le,
                             nb_membres=0, nb_visiteurs=0,
                             push_ok=0, push_ko=0):
    """Note le résultat de la ronde (comptages + pushes partis)."""
    _assurer_dizaines_rondes()
    try:
        c.execute("""UPDATE dizaines_rondes SET servie_le=?, nb_membres=?,
                     nb_visiteurs=?, push_ok=?, push_ko=?
                     WHERE jour=? AND heure_rappel=?""",
                  (str(servie_le), int(nb_membres), int(nb_visiteurs),
                   int(push_ok), int(push_ko), str(jour), str(heure_rappel)))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"dizaines_ronde_completer : {e!r}")
        return False


def dizaines_ronde_derniere():
    """La dernière ronde servie [(jour, heure, servie_le, membres,
    visiteurs, push_ok, push_ko)], la plus récente d'abord (5 max)."""
    _assurer_dizaines_rondes()
    try:
        return c.execute("""SELECT jour, heure_rappel, servie_le, nb_membres,
                                   nb_visiteurs, push_ok, push_ko
                            FROM dizaines_rondes WHERE servie_le IS NOT NULL
                            ORDER BY jour DESC, heure_rappel DESC LIMIT 5"""
                         ).fetchall()
    except Exception as e:
        logger.warning(f"dizaines_ronde_derniere : {e!r}")
        return []


def _assurer_dizaines_rondes_equipes():
    """v7.13.2 — la table miroir des rondes VÉCUES PAR ÉQUIPE : la bannière
    d'une équipe doit parler de SON équipe (sa liste d'attente, ses rappels
    🔔), jamais du diocèse. Création douce, idempotente, aucune donnée
    existante n'est touchée."""
    if _table_reconnue("dizaines_rondes_equipes"):
        return
    try:
        c.execute("SELECT id FROM dizaines_rondes_equipes LIMIT 1")
    except Exception:
        c.execute("""CREATE TABLE IF NOT EXISTS dizaines_rondes_equipes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        jour TEXT NOT NULL,
                        heure_rappel TEXT NOT NULL,
                        equipe_id INTEGER NOT NULL,
                        servie_le TEXT,
                        nb_membres INTEGER DEFAULT 0,
                        nb_visiteurs INTEGER DEFAULT 0,
                        push_ok INTEGER DEFAULT 0,
                        push_ko INTEGER DEFAULT 0,
                        UNIQUE(jour, heure_rappel, equipe_id))""")
        commit_and_sync()
    _table_averee("dizaines_rondes_equipes")


def dizaines_ronde_equipe_completer(jour, heure_rappel, equipe_id, servie_le,
                                    nb_membres=0, nb_visiteurs=0,
                                    push_ok=0, push_ko=0):
    """Note (ou re-note) le résultat de la ronde (jour, heure) POUR UNE
    ÉQUIPE (v7.13.2) : les comptages de SA liste d'attente et les rappels
    🔔 partis vers ses membres. Donnée dérivée, réécrite à chaque ronde."""
    _assurer_dizaines_rondes_equipes()
    try:
        c.execute("""INSERT OR REPLACE INTO dizaines_rondes_equipes
                     (jour, heure_rappel, equipe_id, servie_le, nb_membres,
                      nb_visiteurs, push_ok, push_ko)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                  (str(jour), str(heure_rappel), int(equipe_id), str(servie_le),
                   int(nb_membres), int(nb_visiteurs), int(push_ok),
                   int(push_ko)))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"dizaines_ronde_equipe_completer : {e!r}")
        return False


def dizaines_ronde_equipe_derniere(equipe_id=None, paroisse_id=None):
    """Les dernières rondes servies POUR UNE ÉQUIPE (ou agrégées pour une
    paroisse, v7.13.2) — même forme que dizaines_ronde_derniere :
    [(jour, heure, servie_le, membres, visiteurs, push_ok, push_ko)].
    Vide tant que la première ronde post-v7.13.2 n'est pas passée : la
    bannière retombe alors sur la mention horaire simple."""
    _assurer_dizaines_rondes_equipes()
    try:
        if equipe_id:
            return c.execute("""SELECT jour, heure_rappel, servie_le,
                                       nb_membres, nb_visiteurs, push_ok,
                                       push_ko
                                FROM dizaines_rondes_equipes
                                WHERE equipe_id=? AND servie_le IS NOT NULL
                                ORDER BY jour DESC, heure_rappel DESC
                                LIMIT 5""",
                             (int(equipe_id),)).fetchall()
        if paroisse_id:
            return c.execute("""SELECT jour, heure_rappel, MAX(servie_le),
                                       SUM(nb_membres), SUM(nb_visiteurs),
                                       SUM(push_ok), SUM(push_ko)
                                FROM dizaines_rondes_equipes r
                                JOIN equipes e ON r.equipe_id=e.id
                                WHERE e.paroisse_id=?
                                  AND r.servie_le IS NOT NULL
                                GROUP BY jour, heure_rappel
                                ORDER BY jour DESC, heure_rappel DESC
                                LIMIT 5""",
                             (int(paroisse_id),)).fetchall()
    except Exception as e:
        logger.warning(f"dizaines_ronde_equipe_derniere : {e!r}")
    return []


# ── LES ABONNEMENTS PUSH (le téléphone qui a dit oui) ───────────────────
def _assurer_push_abonnements():
    """Création douce de push_abonnements (bases distantes anciennes)."""
    if _table_reconnue("push_abonnements"):
        return
    try:
        c.execute("SELECT id FROM push_abonnements LIMIT 1")
    except Exception:
        c.execute("""CREATE TABLE IF NOT EXISTS push_abonnements (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        cle_lecteur TEXT,
                        matloc TEXT,
                        jrnais INTEGER,
                        endpoint TEXT UNIQUE,
                        p256dh TEXT,
                        auth TEXT,
                        cree_le TEXT)""")
        commit_and_sync()
    _table_averee("push_abonnements")


def push_abonnement_enregistrer(cle_lecteur, endpoint, p256dh, auth,
                                matloc=None, jrnais=None):
    """Note (ou rafraîchit) l'abonnement d'un téléphone. Un même lecteur ne
    garde qu'une seule ligne : l'ancienne s'efface quand le téléphone
    redit oui. Retourne True si écrit."""
    _assurer_push_abonnements()
    try:
        c.execute("DELETE FROM push_abonnements WHERE cle_lecteur=?",
                  (str(cle_lecteur or ""),))
        c.execute("""INSERT OR REPLACE INTO push_abonnements
                     (cle_lecteur, matloc, jrnais, endpoint, p256dh, auth, cree_le)
                     VALUES (?, ?, ?, ?, ?, ?, ?)""",
                  (str(cle_lecteur or ""),
                   (str(matloc).upper().strip() if matloc else None),
                   int(jrnais) if jrnais else None,
                   str(endpoint or ""), str(p256dh or ""), str(auth or ""),
                   datetime.now().isoformat(timespec="seconds")))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"push_abonnement_enregistrer : {e!r}")
        return False


def push_abonnement_note_jrnais(cle_lecteur, jrnais):
    """Le visiteur a dévoilé son jour de naissance (dizaine ou intention) :
    l'abonnement de CE téléphone connaît désormais sa clé de chaîne — les
    rondes sauront s'il a déjà prié."""
    _assurer_push_abonnements()
    try:
        c.execute("""UPDATE push_abonnements SET jrnais=?
                     WHERE cle_lecteur=?""",
                  (int(jrnais), str(cle_lecteur or "")))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"push_abonnement_note_jrnais : {e!r}")
        return False


def push_abonnements_actifs():
    """Tous les abonnements vivants [(id, cle_lecteur, matloc, jrnais,
    endpoint, p256dh, auth)]."""
    _assurer_push_abonnements()
    try:
        return c.execute("""SELECT id, cle_lecteur, matloc, jrnais, endpoint,
                                   p256dh, auth FROM push_abonnements
                            ORDER BY id""").fetchall()
    except Exception as e:
        logger.warning(f"push_abonnements_actifs : {e!r}")
        return []


def push_abonnement_supprimer(endpoint):
    """Retire un abonnement mort (le service d'envoi ne veut plus de lui)."""
    _assurer_push_abonnements()
    try:
        c.execute("DELETE FROM push_abonnements WHERE endpoint=?",
                  (str(endpoint or ""),))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"push_abonnement_supprimer : {e!r}")
        return False


def push_abonnement_de_cle(cle_lecteur):
    """1 si CE téléphone (clé du lecteur) a déjà dit oui aux rappels."""
    _assurer_push_abonnements()
    try:
        return 1 if c.execute(
            "SELECT 1 FROM push_abonnements WHERE cle_lecteur=? LIMIT 1",
            (str(cle_lecteur or ""),)).fetchone() else 0
    except Exception as e:
        logger.warning(f"push_abonnement_de_cle : {e!r}")
        return 0


def push_abonnement_row_de_cle(cle_lecteur):
    """v7.26.4 — la LIGNE COMPLÈTE de l'abonnement d'UN lecteur
    (id, cle_lecteur, matloc, jrnais, endpoint, p256dh, auth), ou None.
    C'est elle qui porte la preuve immédiate : le téléphone qui vient de
    dire « oui » reçoit tout de suite sa notification de bienvenue, sans
    attendre la prochaine ronde."""
    _assurer_push_abonnements()
    try:
        return c.execute("""SELECT id, cle_lecteur, matloc, jrnais, endpoint,
                                   p256dh, auth FROM push_abonnements
                            WHERE cle_lecteur=? LIMIT 1""",
                         (str(cle_lecteur or ""),)).fetchone()
    except Exception as e:
        logger.warning(f"push_abonnement_row_de_cle : {e!r}")
        return None


# ── LES LIAISONS TELEGRAM (le compte qui a dit oui au rappel) ────────────
def _assurer_telegram_liaisons():
    """Création douce de telegram_liaisons (bases distantes anciennes)."""
    if _table_reconnue("telegram_liaisons"):
        return
    try:
        c.execute("SELECT id FROM telegram_liaisons LIMIT 1")
    except Exception:
        c.execute("""CREATE TABLE IF NOT EXISTS telegram_liaisons (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        chat_id TEXT UNIQUE,
                        matloc TEXT,
                        nom TEXT,
                        lie_le TEXT)""")
        commit_and_sync()
    _table_averee("telegram_liaisons")


def telegram_liaison_enregistrer(chat_id, matloc, nom=None):
    """Le compte qui a envoyé « /start <MatLoc> » au bot est apparié à CE
    membre — une seule ligne par compte : la nouvelle liaison remplace
    l'ancienne (un même Telegram suit un seul membre). Le compte n'aura
    JAMAIS autre chose que le rappel de sa dizaine : la porte ne
    s'ouvre que de l'intérieur (il a écrit le premier)."""
    _assurer_telegram_liaisons()
    try:
        c.execute("DELETE FROM telegram_liaisons WHERE chat_id=?",
                  (str(chat_id),))
        c.execute("""INSERT INTO telegram_liaisons
                     (chat_id, matloc, nom, lie_le) VALUES (?, ?, ?, ?)""",
                  (str(chat_id), str(matloc).upper().strip(),
                   (str(nom).strip() or None) if nom else None,
                   datetime.now().isoformat(timespec="seconds")))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"telegram_liaison_enregistrer : {e!r}")
        return False


def telegram_liaison_de_matloc(matloc):
    """Le chat_id apparié à CE membre (None s'il n'a pas encore dit oui)."""
    _assurer_telegram_liaisons()
    try:
        _r = c.execute("""SELECT chat_id FROM telegram_liaisons
                          WHERE matloc=? LIMIT 1""",
                       (str(matloc).upper().strip(),)).fetchone()
        return _r[0] if _r else None
    except Exception as e:
        logger.warning(f"telegram_liaison_de_matloc : {e!r}")
        return None


def telegram_liaisons_actifs():
    """Toutes les liaisons vivantes [(chat_id, matloc, nom)]."""
    _assurer_telegram_liaisons()
    try:
        return c.execute("""SELECT chat_id, matloc, nom FROM telegram_liaisons
                            ORDER BY id""").fetchall()
    except Exception as e:
        logger.warning(f"telegram_liaisons_actifs : {e!r}")
        return []


def telegram_liaison_retirer(chat_id):
    """Le compte a dit /stop (ou a fermé la porte au bot) : plus aucun
    rappel ne repartira vers lui."""
    _assurer_telegram_liaisons()
    try:
        c.execute("DELETE FROM telegram_liaisons WHERE chat_id=?",
                  (str(chat_id),))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"telegram_liaison_retirer : {e!r}")
        return False


def membre_nom_de_matloc(matloc):
    """« Nom Prénom » du membre portant CE MatLoc (None si inconnu) — sert
    à saluer poliment le rappel Telegram comme le font les messages
    WhatsApp de la maison."""
    try:
        _r = c.execute("""SELECT nom, prenom FROM membres
                          WHERE UPPER(TRIM(matloc))=? LIMIT 1""",
                       (str(matloc).upper().strip(),)).fetchone()
        if not _r:
            return None
        return (" ".join([str(_r[0] or "").strip(),
                          str(_r[1] or "").strip()]).strip() or None)
    except Exception as e:
        logger.warning(f"membre_nom_de_matloc : {e!r}")
        return None


# ── LES PARAMÈTRES DE LA MAISON (les clés VAPID y naissent) ─────────────
def _assurer_parametres():
    """Création douce de parametres_app (bases distantes anciennes)."""
    if _table_reconnue("parametres_app"):
        return
    try:
        c.execute("SELECT cle FROM parametres_app LIMIT 1")
    except Exception:
        c.execute("""CREATE TABLE IF NOT EXISTS parametres_app (
                        cle TEXT PRIMARY KEY,
                        valeur TEXT)""")
        commit_and_sync()
    _table_averee("parametres_app")


def parametre_lire(cle):
    """Lit un paramètre de la maison (None s'il n'existe pas)."""
    _assurer_parametres()
    try:
        _r = c.execute("SELECT valeur FROM parametres_app WHERE cle=?",
                       (str(cle),)).fetchone()
        return _r[0] if _r else None
    except Exception as e:
        logger.warning(f"parametre_lire : {e!r}")
        return None


def parametre_ecrire(cle, valeur):
    """Écrit un paramètre de la maison (idempotent)."""
    _assurer_parametres()
    try:
        c.execute("""INSERT INTO parametres_app (cle, valeur) VALUES (?, ?)
                     ON CONFLICT(cle) DO UPDATE SET valeur=excluded.valeur""",
                  (str(cle), str(valeur)))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"parametre_ecrire : {e!r}")
        return False


# ────────────────────────────────────────────────────────────────────────
# v7.13.4 — L'ESPACE VISITEUR TEMPORAIRE (21 JOURS)
# Le fidèle qui vient de confier une intention reçoit un espace à lui :
# son intention relue, sa « 📿 Mémoire de mes dizaines », le livret du
# jour déjà positionné — comme un membre, juste pour prier sa dizaine.
# 21 jours, puis l'espace s'achève doucement. Migration DOUCE : la table
# naît si elle n'existe pas ; rien d'autre n'est touché.
# ────────────────────────────────────────────────────────────────────────
def _assurer_espaces_visiteurs():
    """Création douce de espaces_visiteurs (bases distantes anciennes)."""
    if _table_reconnue("espaces_visiteurs"):
        return
    try:
        c.execute("SELECT id FROM espaces_visiteurs LIMIT 1")
    except Exception:
        c.execute("""CREATE TABLE IF NOT EXISTS espaces_visiteurs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        cle TEXT UNIQUE,
                        nom TEXT,
                        contact TEXT,
                        jrnais INTEGER,
                        intention_id INTEGER,
                        equipe_id INTEGER,
                        paroisse_id INTEGER,
                        date_creation TEXT,
                        date_expiration TEXT)""")
        commit_and_sync()
    _table_averee("espaces_visiteurs")


def espace_visiteur_creer(nom=None, contact=None, jrnais=None,
                          intention_id=None, equipe_id=None,
                          paroisse_id=None, jours=21):
    """Ouvre un espace visiteur de 21 jours et renvoie sa clé (None si
    l'ouverture n'a pas pu être notée — l'intention, elle, est déjà en
    sécurité). La clé est aléatoire : elle vit dans le lien du fidèle."""
    _assurer_espaces_visiteurs()
    try:
        import secrets as _sec
        _cle = "V" + _sec.token_hex(5).upper()
        _deb = date.today()
        _fin = date.fromordinal(_deb.toordinal() + int(jours))
        c.execute("""INSERT INTO espaces_visiteurs
                     (cle, nom, contact, jrnais, intention_id, equipe_id,
                      paroisse_id, date_creation, date_expiration)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                  (_cle, (str(nom).strip() or None) if nom else None,
                   (str(contact).strip() or None) if contact else None,
                   int(jrnais) if jrnais else None,
                   int(intention_id) if intention_id else None,
                   int(equipe_id) if equipe_id else None,
                   int(paroisse_id) if paroisse_id else None,
                   _deb.isoformat(), _fin.isoformat()))
        commit_and_sync()
        return _cle
    except Exception as e:
        logger.warning(f"espace_visiteur_creer : {e!r}")
        return None


def espace_visiteur_de_cle(cle):
    """La ligne de l'espace visiteur porté par CETTE clé (None si inconnue)
    — (id, cle, nom, contact, jrnais, intention_id, equipe_id, paroisse_id,
    date_creation, date_expiration)."""
    _assurer_espaces_visiteurs()
    _k = str(cle or "").strip()
    if not _k:
        return None
    try:
        return c.execute("""SELECT id, cle, nom, contact, jrnais,
                                   intention_id, equipe_id, paroisse_id,
                                   date_creation, date_expiration
                            FROM espaces_visiteurs WHERE cle=? LIMIT 1""",
                         (_k,)).fetchone()
    except Exception as e:
        logger.warning(f"espace_visiteur_de_cle : {e!r}")
        return None


def espace_visiteur_jours_restants(date_expiration):
    """(jours restants, date d'expiration ISO) — 0 jour restant le dernier
    jour, et au-delà : l'espace s'achève."""
    try:
        _fin = date.fromisoformat(str(date_expiration)[:10])
        _n = (_fin - date.today()).days
        return (max(0, _n), _fin.isoformat())
    except Exception:
        return (0, None)


def _assurer_visiteur_appareils():
    """v7.27.4 — LA TABLE DES APPAREILS DU VISITEUR (création douce, comme
    espaces_visiteurs) : un appareil reconnu (clé du lecteur, v7.9.20)
    ↔ la clé de SON espace (la dernière ouverte depuis cet appareil).
    C'est la mémoire qui rend le lendemain possible : le fidèle retrouve
    son espace sans son lien sous la main."""
    if _table_reconnue("visiteur_appareils"):
        return
    try:
        c.execute("SELECT cle_lecteur FROM visiteur_appareils LIMIT 1")
    except Exception:
        c.execute("""CREATE TABLE IF NOT EXISTS visiteur_appareils (
                        cle_lecteur TEXT PRIMARY KEY,
                        cle_visiteur TEXT NOT NULL,
                        note_le TEXT NOT NULL)""")
        commit_and_sync()
    _table_averee("visiteur_appareils")


def visiteur_appareil_noter(cle_lecteur, cle_visiteur):
    """v7.27.4 — L'APPAREIL RETIENT SON ESPACE : l'appareil (clé du lecteur)
    qui vient d'ouvrir l'espace d'une intention retient sa clé. Un appareil
    ne porte qu'UNE ligne — la dernière gagne (INSERT OR REPLACE). Rien ne
    casse la page : False si l'écriture a manqué."""
    _assurer_visiteur_appareils()
    _cl = str(cle_lecteur or "").strip()
    _cv = str(cle_visiteur or "").strip()
    if not _cl or not _cv:
        return False
    try:
        c.execute("""INSERT OR REPLACE INTO visiteur_appareils
                     (cle_lecteur, cle_visiteur, note_le)
                     VALUES (?, ?, ?)""",
                  (_cl, _cv, date.today().isoformat()))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"visiteur_appareil_noter : {e!r}")
        return False


def visiteur_appareil_cle_active(cle_lecteur):
    """v7.27.4 — LA PORTE DU LENDEMAIN : la clé d'espace que CET appareil
    retient, si l'espace vit encore (date_expiration dépassée = None).
    None aussi si l'appareil est inconnu ou si la lecture trébuche."""
    _assurer_visiteur_appareils()
    _cl = str(cle_lecteur or "").strip()
    if not _cl:
        return None
    try:
        _r = c.execute("""SELECT ev.cle
                          FROM visiteur_appareils va
                          JOIN espaces_visiteurs ev ON ev.cle = va.cle_visiteur
                          WHERE va.cle_lecteur=?
                            AND ev.date_expiration > ?
                          ORDER BY ev.id DESC LIMIT 1""",
                       (_cl, date.today().isoformat())).fetchone()
        return str(_r[0]).strip() if _r else None
    except Exception as e:
        logger.warning(f"visiteur_appareil_cle_active : {e!r}")
        return None


def serie_dizaines_visiteur(jrnais, nb_jours=14):
    """v7.13.4 — LA MÉMOIRE DU VISITEUR : [(jour ISO, 1/0)] de ses dizaines
    pointées (type='visiteur', jour de naissance) sur les nb_jours derniers
    jours, le plus ancien d'abord — l'écho du membre, pour sa carte dorée."""
    try:
        _assurer_dizaines_journal()
        _j = int(jrnais)
        _deb = date.fromordinal(date.today().toordinal() - int(nb_jours) + 1).isoformat()
        _rows = c.execute("""SELECT jour FROM dizaines_journal
                              WHERE type='visiteur' AND jrnais=? AND jour>=?""",
                          (_j, _deb)).fetchall()
        _faits = {r[0] for r in _rows}
        _serie = []
        for _i in range(int(nb_jours)):
            _d = date.fromordinal(date.today().toordinal() - int(nb_jours) + 1 + _i).isoformat()
            _serie.append((_d, 1 if _d in _faits else 0))
        return _serie
    except Exception as e:
        logger.warning(f"serie_dizaines_visiteur : {e!r}")
        return [(date.fromordinal(date.today().toordinal() - int(nb_jours) + 1 + i).isoformat(), 0)
                for i in range(int(nb_jours))]


def compteur_dizaines_mois_visiteur(jrnais):
    """Nombre de dizaines du visiteur CE MOIS + flamme des jours consécutifs
    (miroir visiteur de compteur_dizaines_mois, v7.13.4)."""
    try:
        _assurer_dizaines_journal()
        _j = int(jrnais)
        _deb = date.today().replace(day=1).isoformat()
        _n = c.execute("""SELECT COUNT(*) FROM dizaines_journal
                          WHERE type='visiteur' AND jrnais=? AND jour>=?""",
                       (_j, _deb)).fetchone()[0]
        _flamme = 0
        for _i in range(0, 60):
            _d = date.fromordinal(date.today().toordinal() - _i).isoformat()
            if c.execute("""SELECT 1 FROM dizaines_journal
                            WHERE type='visiteur' AND jrnais=? AND jour=?
                            LIMIT 1""", (_j, _d)).fetchone():
                _flamme += 1
            else:
                break
        return (_n, _flamme)
    except Exception as e:
        logger.warning(f"compteur_dizaines_mois_visiteur : {e!r}")
        return (0, 0)


# ────────────────────────────────────────────────────────────────────────
# v7.14.0 — LA CAISSE DE LA COTISATION (Phase 1 du paiement en ligne)
# Les montants, l'échéance et le porteur des reçus sont les RÉGLAGES du
# diocèse (posés sur l'écran « 💼 Caisse du diocèse », stockés dans
# parametres_app). Tant que rien n'y a été posé, les valeurs ci-dessous —
# celles communiquées par le diocèse le 14 novembre 2026 — répondent à sa
# place : la base n'est jamais écrite sans un geste du diocèse.
# ────────────────────────────────────────────────────────────────────────

COTIS_DEFAUTS = {
    "cotis_montant_adulte_abo": 5000,     # Abonnement adulte — mention NOUVEAU (FCFA)
    "cotis_montant_adulte_reab": 5000,    # Réabonnement adulte — le cas courant (FCFA)
    "cotis_montant_jeune_abo": 3500,      # Abonnement jeune — nouveau Jeune (FCFA)
    "cotis_montant_jeune_reab": 2000,     # Réabonnement jeune — le cas courant (FCFA)
    "cotis_echeance": "2026-12-15",       # Échéance du RÉABONNEMENT — délai de rigueur (v7.14.1)
    "cotis_echeance_abo": "2026-12-31",   # Échéance de l'ABONNEMENT des nouveaux (v7.14.2)
    "cotis_porteur": "Diocèse de Grand-Bassam",   # En-tête des reçus
}

_COTIS_MONTANT_CLES = ("cotis_montant_adulte_abo", "cotis_montant_adulte_reab",
                       "cotis_montant_jeune_abo", "cotis_montant_jeune_reab")


def cotis_parametres_lire():
    """Les réglages de la cotisation : montants (adulte/jeune ×
    abonnement/réabonnement), échéance de l'année pastorale, porteur des
    reçus. Les réglages enregistrés répondent d'abord ; le code
    tient le reste."""
    params = dict(COTIS_DEFAUTS)
    try:
        _assurer_parametres()
        for _cle in COTIS_DEFAUTS:
            _r = c.execute("SELECT valeur FROM parametres_app WHERE cle=?",
                           (_cle,)).fetchone()
            if _r and _r[0] is not None and str(_r[0]).strip() != "":
                params[_cle] = _r[0]
    except Exception as e:
        logger.warning(f"cotis_parametres_lire : {e!r}")
    for _cle in _COTIS_MONTANT_CLES:
        try:
            params[_cle] = int(float(params[_cle]))
        except Exception:
            params[_cle] = int(COTIS_DEFAUTS[_cle])
    return params


def cotis_parametres_ecrire(montants=None, echeance=None, echeance_abo=None,
                            porteur=None):
    """Le diocèse pose (ou repositionne) ses réglages de caisse.
    `montants` : dict partiel {clé: valeur} sur _COTIS_MONTANT_CLES ;
    `echeance` : échéance du RÉABONNEMENT (délai de rigueur) ;
    `echeance_abo` : échéance de l'ABONNEMENT des nouveaux (v7.14.2) ;
    `porteur` : en-tête des reçus."""
    _assurer_parametres()
    try:
        for _cle, _val in (montants or {}).items():
            if _cle in _COTIS_MONTANT_CLES and _val is not None:
                c.execute("""INSERT INTO parametres_app (cle, valeur) VALUES (?, ?)
                             ON CONFLICT(cle) DO UPDATE SET valeur=excluded.valeur""",
                          (_cle, str(int(_val))))
        if echeance:
            c.execute("""INSERT INTO parametres_app (cle, valeur) VALUES (?, ?)
                         ON CONFLICT(cle) DO UPDATE SET valeur=excluded.valeur""",
                      ("cotis_echeance", str(echeance)))
        if echeance_abo:
            c.execute("""INSERT INTO parametres_app (cle, valeur) VALUES (?, ?)
                         ON CONFLICT(cle) DO UPDATE SET valeur=excluded.valeur""",
                      ("cotis_echeance_abo", str(echeance_abo)))
        if porteur is not None and str(porteur).strip() != "":
            c.execute("""INSERT INTO parametres_app (cle, valeur) VALUES (?, ?)
                         ON CONFLICT(cle) DO UPDATE SET valeur=excluded.valeur""",
                      ("cotis_porteur", str(porteur).strip()))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"cotis_parametres_ecrire : {e!r}")
        return False


def cotis_categorie_membre(membre_id):
    """« jeune » si l'équipe du membre porte « jeune » dans son nom — la
    convention déjà en place dans la maison (vues paroisse) — sinon
    « adulte ». Équipe inconnue : adulte."""
    try:
        _r = c.execute("""SELECT e.nom_equipe FROM membres m
                          LEFT JOIN equipes e ON m.equipe_id=e.id
                          WHERE m.id=?""", (membre_id,)).fetchone()
        if _r and _r[0] and "jeune" in str(_r[0]).lower():
            return "jeune"
    except Exception:
        pass
    return "adulte"


def cotis_montant_suggere(membre_id, type_abonnement="reabonnement"):
    """Le montant que le diocèse a posé pour CE membre (selon sa catégorie
    et la nature de son abonnement). Retourne (montant, catégorie)."""
    params = cotis_parametres_lire()
    _cat = cotis_categorie_membre(membre_id)
    _sfx = "abo" if type_abonnement == "abonnement" else "reab"
    _cle = f"cotis_montant_{_cat}_{_sfx}"
    return int(params.get(_cle, 5000)), _cat


def cotis_membre_nouveau(membre_id, annee_debut=None):
    """Le membre porte-t-il ENCORE la mention « NOUVEAU » pour l'année
    pastorale en cours (v7.14.2) ? La mention vit une seule année : le
    responsable la pose dans le champ « Statut » des formulaires de
    membres (« ➕ Nouveau membre » / « 👤 Mes membres ») et elle retombe
    d'elle-même quand l'année pastorale change — aucun travail de nuit,
    aucune écriture cachée. Ancienne base sans colonnes : Ancien."""
    if annee_debut is None:
        _t = date.today()
        annee_debut = _t.year if _t.month >= 9 else _t.year - 1
    try:
        _r = c.execute("SELECT mention_nouveau, mention_annee FROM membres WHERE id=?",
                       (membre_id,)).fetchone()
        return bool(_r and str(_r[0] or "").strip().lower() == "nouveau"
                    and _r[1] is not None and int(_r[1]) == int(annee_debut))
    except Exception:
        return False


def cotis_nature_membre(membre_id, annee_debut=None):
    """La NATURE de l'abonnement de CE membre pour l'année en cours :
    « abonnement » s'il porte encore la mention « NOUVEAU »,
    « reabonnement » sinon — la règle du diocèse (tout équipier déjà dans
    la base se réabonne ; la mention « NOUVEAU » seule ouvre
    l'abonnement). Sert à ouvrir la carte du membre et la caisse d'équipe
    sur la bonne ligne."""
    return ("abonnement" if cotis_membre_nouveau(membre_id, annee_debut)
            else "reabonnement")


def cotis_mettre_mention(membre_id, nouveau, annee_debut=None):
    """Le champ « Statut » posé au geste : pose ou retire la mention
    « NOUVEAU » (première année pastorale dans la base). `nouveau` vrai →
    mention « Nouveau » + année pastorale courante ; faux → les colonnes
    retournent à NULL (le membre redevient Ancien, il se réabonne)."""
    if annee_debut is None:
        _t = date.today()
        annee_debut = _t.year if _t.month >= 9 else _t.year - 1
    try:
        if nouveau:
            c.execute("UPDATE membres SET mention_nouveau='Nouveau', mention_annee=? WHERE id=?",
                      (int(annee_debut), membre_id))
        else:
            c.execute("UPDATE membres SET mention_nouveau=NULL, mention_annee=NULL WHERE id=?",
                      (membre_id,))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"cotis_mettre_mention : {e!r}")
        return False


def cotis_echeance_nature(nature=None):
    """L'échéance qui correspond à la NATURE de l'abonnement (v7.14.2) :
    les nouveaux (abonnement) ont jusqu'à la fin de décembre — 31/12/2026 ;
    les anciens (réabonnement) au délai de rigueur du 15/12/2026. Les deux
    dates sont les réglages du diocèse ; le code tient les défauts."""
    params = cotis_parametres_lire()
    return str(params.get("cotis_echeance_abo" if nature == "abonnement"
                          else "cotis_echeance"))


# ────────────────────────────────────────────────────────────────────────
# v7.16.9 — LE REPORT D'ÉCHÉANCE DE L'ABONNEMENT — RÉABONNEMENT
# L'abonnement est ⛓️ obligatoire ET à échéance (la date butoir du
# diocèse). Quand la date ne peut pas être tenue, la caisse de l'équipe
# accorde un REPORT : une nouvelle date, membre par membre, signée —
# l'échéance EFFECTIVE du membre devient la reportée jusqu'à son
# règlement. Le report recule la date, jamais la dette.
# ────────────────────────────────────────────────────────────────────────

def cotis_report_abo_poser(membre_id, annee_debut, nouvelle_echeance,
                           motif=None, accordee_par_nom=None,
                           accordee_par_role="Responsable d'équipe",
                           nature="reabonnement"):
    """v7.16.9 — POSER LE REPORT : la caisse de l'équipe accorde à un
    membre non encore réabonné une nouvelle échéance au-delà du délai de
    rigueur (ou du report précédent). `nature` : la nature du membre
    (« abonnement » pour les nouveaux, « reabonnement » sinon) — elle dit
    quelle échéance du diocèse sert de date d'origine quand aucun report
    ne dort déjà. INSERT pur — les accords d'antan restent dans la table
    comme trace du registre ; c'est le DERNIER accord qui répond.
    `nouvelle_echeance` : date ISO (le jour tronqué à 10) ; `motif` : le
    mot du report, nettoyé, 200 caractères au plus, vide → NULL. Retourne
    l'id du report, None si la date est illisible ou égale à l'échéance
    vivante d'origine (un report qui ne recule rien ne se pose pas)."""
    _d = cotis_div_echeance_propre(nouvelle_echeance)
    if not _d:
        logger.warning("cotis_report_abo_poser : échéance reportée illisible")
        return None
    try:
        _ancien = cotis_report_abo_lire(membre_id, annee_debut)
        _origine = (str(_ancien["echeance_reportee"]) if _ancien
                    else cotis_echeance_nature(nature))
        if str(_origine)[:10] == _d:
            logger.warning("cotis_report_abo_poser : le report ne recule rien")
            return None
        c.execute("""INSERT INTO cotis_reports_abo
                     (membre_id, annee_debut, echeance_origine,
                      echeance_reportee, motif, accordee_par_nom,
                      accordee_par_role, pose_le)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                  (int(membre_id), int(annee_debut), str(_origine)[:10], _d,
                   (str(motif).strip()[:200] or None) if motif else None,
                   (str(accordee_par_nom).strip() or None)
                   if accordee_par_nom else None,
                   str(accordee_par_role).strip()
                   or "Responsable d'équipe",
                   datetime.now().isoformat(timespec="seconds")))
        commit_and_sync()
        _r = c.execute("SELECT id FROM cotis_reports_abo WHERE membre_id=? "
                       "AND annee_debut=? ORDER BY id DESC LIMIT 1",
                       (int(membre_id), int(annee_debut))).fetchone()
        return _r[0] if _r else None
    except Exception as e:
        logger.warning(f"cotis_report_abo_poser : {e!r}")
        return None


def cotis_report_abo_lire(membre_id, annee_debut):
    """v7.16.9 — LE REPORT VIVANT d'un membre pour l'année (lecture pure) :
    le dernier accord posé, None s'il n'y en a pas. Retourne un dict
    {id, membre_id, annee_debut, echeance_origine, echeance_reportee,
    motif, accordee_par_nom, accordee_par_role, pose_le}."""
    try:
        _r = c.execute("""SELECT id, membre_id, annee_debut,
                                 echeance_origine, echeance_reportee,
                                 motif, accordee_par_nom,
                                 accordee_par_role, pose_le
                          FROM cotis_reports_abo
                          WHERE membre_id=? AND annee_debut=?
                          ORDER BY id DESC LIMIT 1""",
                       (int(membre_id), int(annee_debut))).fetchone()
        if not _r:
            return None
        return {"id": _r[0], "membre_id": _r[1], "annee_debut": _r[2],
                "echeance_origine": _r[3], "echeance_reportee": _r[4],
                "motif": _r[5], "accordee_par_nom": _r[6],
                "accordee_par_role": _r[7], "pose_le": _r[8]}
    except Exception as e:
        logger.warning(f"cotis_report_abo_lire : {e!r}")
        return None


def cotis_report_abo_lever(membre_id, annee_debut):
    """v7.16.9 — LEVER LE REPORT : l'échéance du diocèse reprend sa place.
    Seuls les accords VIVANTS de ce membre, cette année, s'effacent — les
    lignes d'antan de la table demeurent la mémoire du registre (une
    erreur de pose se corrige en repositionnant un nouveau report)."""
    try:
        c.execute("DELETE FROM cotis_reports_abo WHERE membre_id=? "
                  "AND annee_debut=? AND pose_le >= ?",
                  (int(membre_id), int(annee_debut),
                   (date.today() - timedelta(days=365)).isoformat()))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"cotis_report_abo_lever : {e!r}")
        return False


def cotis_reports_abo_annee(annee_debut):
    """v7.16.9 — LE DERNIER REPORT VIVANT DE CHAQUE MEMBRE pour l'année
    (lecture pure), en dictionnaire {membre_id: report} — les maisons
    lisent leurs échéances effectives sans questionner membre par membre."""
    _out = {}
    try:
        for _r in c.execute("""SELECT id, membre_id, echeance_origine,
                                      echeance_reportee, motif,
                                      accordee_par_nom, accordee_par_role,
                                      pose_le
                               FROM cotis_reports_abo
                               WHERE annee_debut=? ORDER BY id ASC""",
                            (int(annee_debut),)).fetchall():
            _out[_r[1]] = {"id": _r[0], "membre_id": _r[1],
                           "annee_debut": int(annee_debut),
                           "echeance_origine": _r[2],
                           "echeance_reportee": _r[3], "motif": _r[4],
                           "accordee_par_nom": _r[5],
                           "accordee_par_role": _r[6], "pose_le": _r[7]}
    except Exception as e:
        logger.warning(f"cotis_reports_abo_annee : {e!r}")
    return _out


def cotis_echeance_effective(membre_id, annee_debut, nature="reabonnement"):
    """v7.16.9 — L'ÉCHÉANCE QUI RÉPOND pour ce membre, cette année : le
    report accordé par sa caisse s'il en porte un (le dernier accord),
    sinon l'échéance du diocèse pour sa nature (délai de rigueur / 31
    décembre). Retourne (iso, report ou None) — le report accompagne la
    date pour que les maisons puissent le dire à côté."""
    _rep = cotis_report_abo_lire(membre_id, annee_debut)
    if _rep and _rep.get("echeance_reportee"):
        return str(_rep["echeance_reportee"]), _rep
    return cotis_echeance_nature(nature), None


def cotis_reports_abo_livre(annee_debut, equipe_id=None, paroisse_id=None):
    """v7.17.0 — LE LIVRE DES REPORTS (lecture pure — LES CONTRÔLES DU
    RESPONSABLE) : chaque accord posé pour l'année, membre par membre,
    avec sa maison (l'équipe, la paroisse), sa chaîne (l'échéance
    d'origine → la reportée), sa signature (qui l'a accordée, quel rôle,
    quand) et l'état du membre AUJOURD'HUI — ✅ Réglé (l'abonnement est
    posé), ⏳ En course (le dernier accord court, la date n'est pas
    passée), ⛔ Hors course (la date reportée est passée sans règlement).
    Les accords d'antan du même membre restent la mémoire du registre ;
    c'est le DERNIER accord qui répond. Borné à l'équipe si `equipe_id`
    est donné, à la paroisse si `paroisse_id` est donné (le regard du
    responsable paroissial sur les caisses de ses équipes)."""
    _sql = """SELECT r.id, r.membre_id, r.echeance_origine,
                     r.echeance_reportee, r.motif, r.accordee_par_nom,
                     r.accordee_par_role, r.pose_le,
                     m.nom, m.prenom, m.matloc, e.nom_equipe, p.nom
              FROM cotis_reports_abo r
              JOIN membres m ON r.membre_id=m.id
              LEFT JOIN equipes e ON m.equipe_id=e.id
              LEFT JOIN paroisses p ON m.paroisse_id=p.id
              WHERE r.annee_debut=? AND m.statut='actif'"""
    _args = [int(annee_debut)]
    if equipe_id is not None:
        _sql += " AND m.equipe_id=?"
        _args.append(int(equipe_id))
    if paroisse_id is not None:
        _sql += " AND m.paroisse_id=?"
        _args.append(int(paroisse_id))
    _sql += " ORDER BY r.pose_le DESC, m.nom, m.prenom"
    _out = []
    try:
        # v7.21.6 — « Réglé » dit le versement COMPLET : un versement
        # partiel laisse l'accord en course (le restant reste à régler).
        _payes = {r[0] for r in c.execute(
            "SELECT DISTINCT membre_id FROM abonnements "
            "WHERE annee_debut=? AND statut='paye' "
            "AND (montant_attendu IS NULL OR montant >= montant_attendu)",
            (int(annee_debut),)).fetchall()}
        _auj = date.today()
        for _r in c.execute(_sql, _args).fetchall():
            (_rid, _mid, _org, _rep, _motif, _nom_acc, _role_acc, _pose,
             _nom, _pre, _mat, _eq, _par) = _r
            try:
                _d_rep = date.fromisoformat(str(_rep)[:10])
            except Exception:
                _d_rep = None
            if _mid in _payes:
                _etat = "✅ Réglé"
            elif _d_rep and _d_rep < _auj:
                _etat = "⛔ Hors course"
            else:
                _etat = "⏳ En course"
            _out.append({"id": _rid, "membre_id": _mid,
                         "echeance_origine": str(_org or "")[:10],
                         "echeance_reportee": str(_rep or "")[:10],
                         "motif": _motif or "",
                         "accordee_par_nom": _nom_acc or "",
                         "accordee_par_role": _role_acc or "",
                         "pose_le": str(_pose) if _pose else "",
                         "nom": _nom or "", "prenom": _pre or "",
                         "matloc": _mat or "", "equipe": _eq or "—",
                         "paroisse": _par or "—", "etat": _etat,
                         "vivant": bool(_mid not in _payes and _d_rep
                                        and _d_rep >= _auj)})
    except Exception as e:
        logger.warning(f"cotis_reports_abo_livre : {e!r}")
    return _out


def cotis_arrieres_annee(annee_debut, equipe_id=None, paroisse_id=None):
    """v7.17.0 — LES ARRIÉRÉS D'UNE ANNÉE (lecture pure — LE TÉMOIN DU
    RESPONSABLE) : les équipiers actifs qui n'ont pas d'abonnement réglé
    pour l'année donnée. Chaque année pastorale vit sa propre vie : la
    dette dort dans l'année où elle est née — la liste sert de témoin
    (« ⏪ l'année passée »), le règlement reste au sélecteur d'année de
    la caisse, là où la dette est née. Bornée à l'équipe si `equipe_id`
    est donné, à la paroisse si `paroisse_id` est donné. Chaque entrée :
    (membre_id, nom, prenom, matloc, equipe, paroisse)."""
    _sql = """SELECT m.id, m.nom, m.prenom, m.matloc, e.nom_equipe, p.nom
              FROM membres m
              LEFT JOIN equipes e ON m.equipe_id=e.id
              LEFT JOIN paroisses p ON m.paroisse_id=p.id
              WHERE m.statut='actif'
                   AND m.id NOT IN (SELECT membre_id FROM abonnements
                                        WHERE annee_debut=? AND statut='paye'
                                            AND (montant_attendu IS NULL
                                                 OR montant >= montant_attendu))"""
    _args = [int(annee_debut)]
    if equipe_id is not None:
        _sql += " AND m.equipe_id=?"
        _args.append(int(equipe_id))
    if paroisse_id is not None:
        _sql += " AND m.paroisse_id=?"
        _args.append(int(paroisse_id))
    _sql += " ORDER BY m.nom, m.prenom"
    _out = []
    try:
        for _r in c.execute(_sql, _args).fetchall():
            _out.append((_r[0], _r[1] or "", _r[2] or "", _r[3] or "",
                         _r[4] or "—", _r[5] or "—"))
    except Exception as e:
        logger.warning(f"cotis_arrieres_annee : {e!r}")
    return _out


def cotis_relances_lignes(equipe_id=None, paroisse_id=None, annee_debut=None):
    """v7.14.4 — LE LIVRE DES RELANCES (lecture seule) : les membres actifs
    dont le paiement de l'année pastorale n'est pas posé, chacun avec la
    nature que « 👤 Mon profil » porte pour lui (mention « Nouveau » →
    abonnement, sinon réabonnement — la même règle que cotis_nature_membre,
    lue ici en bloc pour ne pas questionner la base membre par membre), le
    montant attendu (réglages du diocèse, catégorie adulte/jeune selon le
    nom de l'équipe) et l'échéance EFFECTIVE qui le concerne (v7.16.9 : le
    report accordé par la caisse répond avant le délai de rigueur, et la
    date qui s'affiche est la sienne ; sans report, réabonnement au délai
    de rigueur, abonnement des nouveaux au 31/12). AUCUNE écriture : on ne
    fait que relire ce que la base sait déjà — la relance n'est pas une
    caisse.
    Retourne une liste de dicts :
    {membre_id, nom, prenom, matloc, whatsapp, equipe_id, equipe, paroisse,
     nature, categorie, montant, echeance, echeance_aff, jours, report,
     report_par}
    — jours : nombre de jours avant l'échéance effective (négatif =
    dépassée) ; report : True si un report d'échéance répond pour ce
    membre ; report_par : qui l'a accordé."""
    if annee_debut is None:
        _t = date.today()
        annee_debut = _t.year if _t.month >= 9 else _t.year - 1
    params = cotis_parametres_lire()
    # v7.21.6 — LE VERSEMENT PARTIEL GARDE LE MEMBRE EN RELANCE : seuls
    # les paiements COMPLETS (montant >= montant_attendu ; les rangées
    # d'antan, sans montant_attendu, sont complètes) sortent du livre ; le
    # join doux porte ce qui est déjà versé, pour que la relance le dise.
    _sql = """SELECT m.id, m.nom, m.prenom, m.matloc, m.whatsapp,
                     e.id, e.nom_equipe, p.nom,
                     m.mention_nouveau, m.mention_annee,
                     a.montant, a.montant_attendu
              FROM membres m
              LEFT JOIN equipes e ON m.equipe_id=e.id
              LEFT JOIN paroisses p ON m.paroisse_id=p.id
              LEFT JOIN abonnements a ON a.membre_id=m.id AND a.annee_debut=?
                                        AND a.statut='paye'
              WHERE m.statut='actif'
                   AND m.id NOT IN (SELECT membre_id FROM abonnements
                                        WHERE annee_debut=? AND statut='paye'
                                            AND (montant_attendu IS NULL
                                                 OR montant >= montant_attendu))"""
    _args = [int(annee_debut), int(annee_debut)]
    if equipe_id is not None:
        _sql += " AND m.equipe_id=?"
        _args.append(int(equipe_id))
    if paroisse_id is not None:
        _sql += " AND m.paroisse_id=?"
        _args.append(int(paroisse_id))
    _sql += " ORDER BY e.nom_equipe, m.nom, m.prenom"
    _ech_reab = str(params.get("cotis_echeance"))
    _ech_abo = str(params.get("cotis_echeance_abo"))
    _auj = date.today()
    try:
        _d_reab = date.fromisoformat(_ech_reab)
    except Exception:
        _d_reab = None
    try:
        _d_abo = date.fromisoformat(_ech_abo)
    except Exception:
        _d_abo = None
    _lignes = []
    _reports = cotis_reports_abo_annee(annee_debut)
    try:
        for r in c.execute(_sql, _args).fetchall():
            (_mid, _nom, _prenom, _matloc, _wa, _eid, _eq, _par,
             _mention, _m_annee, _abo_verse, _abo_attendu) = r
            _nouveau = (str(_mention or "").strip().lower() == "nouveau"
                        and _m_annee is not None
                        and int(_m_annee) == int(annee_debut))
            _nature = "abonnement" if _nouveau else "reabonnement"
            _cat = "jeune" if (_eq and "jeune" in str(_eq).lower()) else "adulte"
            _cle_m = f"cotis_montant_{_cat}_{'abo' if _nouveau else 'reab'}"
            _montant = int(params.get(_cle_m, 5000))
            # v7.21.6 — LE RESTANT : l'attendu gelé par le premier versement
            # répond avant les réglages (le tarif ne bouge pas en cours
            # d'année) ; ce qui est déjà versé s'honore, le reste se demande.
            _verse_rel = int(_abo_verse or 0)
            if _abo_attendu is not None:
                _montant = int(_abo_attendu)
            _restant_rel = max(0, _montant - _verse_rel)
            # v7.16.9 — L'ÉCHÉANCE EFFECTIVE : le report accordé par la
            # caisse répond avant le délai de rigueur du diocèse.
            _rep = _reports.get(_mid)
            _ech_iso = (str(_rep["echeance_reportee"]) if _rep
                        else (_ech_abo if _nouveau else _ech_reab))
            try:
                _d_ech = date.fromisoformat(str(_ech_iso)[:10])
            except Exception:
                _d_ech = None
            _jours = (_d_ech - _auj).days if _d_ech else None
            try:
                _ech_aff = date.fromisoformat(str(_ech_iso)[:10]).strftime(
                    "%d/%m/%Y")
            except Exception:
                _ech_aff = _ech_iso
            _lignes.append({"membre_id": _mid, "nom": _nom or "",
                            "prenom": _prenom or "",
                            "matloc": _matloc or _matloc_matricule(_mid),
                            "whatsapp": _wa or "", "equipe_id": _eid,
                            "equipe": _eq or "—", "paroisse": _par or "—",
                            "nature": _nature, "categorie": _cat,
                            "montant": _montant, "echeance": _ech_iso,
                            "echeance_aff": _ech_aff, "jours": _jours,
                            "verse": _verse_rel, "restant": _restant_rel,
                            "report": bool(_rep),
                            "report_par": (_rep or {}).get(
                                "accordee_par_nom") or ""})
    except Exception as e:
        logger.warning(f"cotis_relances_lignes : {e!r}")
    return _lignes


def _matloc_matricule(membre_id):
    """Le MatLoc de secours : si la colonne matloc dort, le matricule
    historique répond (l'identifiant de la maison reste porté)."""
    try:
        _r = c.execute("SELECT matricule FROM membres WHERE id=?",
                       (membre_id,)).fetchone()
        return _r[0] or ""
    except Exception:
        return ""


# ──────────────────────────────────────────────────────────────
# v7.21.6 — LES VERSEMENTS PARTIELS OU TOTAUX (la demande de la maison) :
# l'abonnement se paie en un ou plusieurs gestes. La ligne `abonnements`
# garde UNE rangée par membre et par année (la convention de la maison ne
# bouge pas) : son `montant` porte le TOTAL VERSÉ, sa colonne douce
# `montant_attendu` gèle le tarif du diocèse au premier versement, et le
# « réglé complètement » se calcule (montant >= montant_attendu ; les
# rangées d'antan, sans montant_attendu, restent complètes). Chaque geste
# se note aussi dans le registre doux `cotis_versements_membres` — la
# caisse relit l'histoire des versements, la relance dit le restant.
# ──────────────────────────────────────────────────────────────

def _cotis_versements_membres_table():
    """La table douce et sa colonne existent dès le premier geste —
    ré-exécutable, sans bruit (les ateliers qui relisent une base ancienne
    les voient naître ici plutôt qu'au démarrage)."""
    try:
        c.execute("""CREATE TABLE IF NOT EXISTS cotis_versements_membres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            membre_id INTEGER,
            annee_debut INTEGER,
            montant INTEGER DEFAULT 0,
            mode_paiement TEXT,
            destination TEXT,
            enregistre_par TEXT,
            note TEXT,
            origine TEXT,
            numero_recu TEXT,
            cree_le TEXT
        )""")
        safe_migrate("ALTER TABLE abonnements ADD COLUMN montant_attendu INTEGER")
    except Exception as e:
        logger.warning(f"_cotis_versements_membres_table : {e!r}")


def cotis_solde_membre(membre_id, annee_debut, nature=None):
    """v7.21.6 — LE SOLDE DE L'ABONNEMENT d'un membre pour l'année :
    {attendu, verse, restant, complet, a_ligne} — l'attendu gelé par la
    ligne posée (montant_attendu) répond avant les réglages du diocèse
    pour la nature donnée ; verse est le total versé ; complet dit si le
    restant est nul. Aucune écriture : on ne fait que relire."""
    _cotis_versements_membres_table()
    if annee_debut is None:
        _t = date.today()
        annee_debut = _t.year if _t.month >= 9 else _t.year - 1
    try:
        _r = c.execute("""SELECT montant, montant_attendu FROM abonnements
                          WHERE membre_id=? AND annee_debut=? AND statut='paye'""",
                       (int(membre_id), int(annee_debut))).fetchone()
    except Exception as e:
        logger.warning(f"cotis_solde_membre : {e!r}")
        _r = None
    _verse = int(_r[0] or 0) if _r else 0
    if _r and _r[1] is not None:
        _attendu = int(_r[1])
    else:
        _nature = nature or cotis_nature_membre(membre_id, annee_debut)
        _attendu = int(cotis_montant_suggere(membre_id, _nature)[0])
    _restant = max(0, _attendu - _verse)
    return {"attendu": _attendu, "verse": _verse, "restant": _restant,
            "complet": bool(_r) and _restant == 0,
            "a_ligne": bool(_r)}


def cotis_versements_membre(membre_id, annee_debut):
    """v7.21.6 — L'HISTOIRE DES VERSEMENTS d'un membre pour l'année (le
    registre doux) : (montant, mode_paiement, destination, enregistre_par,
    note, numero_recu, cree_le) du plus récent au plus ancien."""
    _cotis_versements_membres_table()
    try:
        return c.execute("""SELECT montant, mode_paiement, destination,
                                   enregistre_par, note, numero_recu, cree_le
                            FROM cotis_versements_membres
                            WHERE membre_id=? AND annee_debut=?
                            ORDER BY cree_le DESC, id DESC""",
                         (int(membre_id), int(annee_debut))).fetchall()
    except Exception as e:
        logger.warning(f"cotis_versements_membre : {e!r}")
        return []


def cotis_numero_recu_suivant(annee_debut):
    """Le prochain numéro de reçu de l'année pastorale — COT-2026-00001
    pour la première. Le plus grand numéro DÉJÀ posé pour cette année
    détermine le suivant : numérotation séquentielle, posée au moment où
    le paiement est confirmé, jamais avant."""
    _prefixe = f"COT-{int(annee_debut)}-"
    _max = 0
    try:
        for _r in c.execute("SELECT numero_recu FROM abonnements WHERE numero_recu LIKE ?",
                            (_prefixe + "%",)).fetchall():
            try:
                _max = max(_max, int(str(_r[0]).rsplit("-", 1)[1]))
            except Exception:
                pass
    except Exception:
        pass
    return f"{_prefixe}{_max + 1:05d}"


def cotis_enregistrer_paiement(membre_id, annee_debut, montant,
                               type_abonnement="reabonnement",
                               mode_paiement="especes",
                               enregistre_par=None, origine="caisse",
                               reference_ext=None, note=None,
                               destination=None):
    """LE GESTE DE LA CAISSE (Phase 1) : un versement confirmé en main
    propre — le reçu reçoit son numéro AU PREMIER VERSEMENT et le garde.
    v7.21.6 — LE VERSEMENT PARTIEL OU TOTAL (la demande de la maison) :
    le montant versé S'AJOUTE au total déjà posé pour le membre et
    l'année (la convention « UN abonnement par membre et par année » ne
    bouge pas : la ligne se met à jour, elle ne se dédouble pas, et un
    reçu qui a déjà son numéro n'est jamais renuméroté) ; le tarif du
    diocèse se gèle dans `montant_attendu` au premier geste ; chaque
    versement se note aussi dans le registre doux
    `cotis_versements_membres`. v7.16.4 — `destination` : le « Reçu par »
    de la Note de la maison (equipe / paroisse / diocese) — là où le
    versement a été reçu ; None = les lignes d'antan. Retourne
    (id, numero_recu)."""
    _dest = (str(destination or "").strip().lower()
             if str(destination or "").strip().lower() in _COTIS_DEST_CODES
             else None)
    with _verrou_db:
        _ex = c.execute("""SELECT id, numero_recu, montant, montant_attendu
                           FROM abonnements
                           WHERE membre_id=? AND annee_debut=?""",
                        (membre_id, annee_debut)).fetchone()
        _numero = (_ex[1] if _ex and _ex[1] else cotis_numero_recu_suivant(annee_debut))
        _maintenant = datetime.now().isoformat(timespec="seconds")
        try:
            _geste = max(0, int(montant or 0))
        except Exception:
            _geste = 0
        if _ex:
            # v7.21.6 — LE TOTAL VERSÉ S'ACCUMULE : l'attendu gelé répond
            # avant les réglages (le tarif ne bouge pas en cours d'année).
            _attendu = (int(_ex[3]) if _ex[3] is not None
                        else int(cotis_montant_suggere(
                            membre_id, type_abonnement)[0]))
            _total = int(_ex[2] or 0) + _geste
            c.execute("""UPDATE abonnements
                         SET date_paiement=?, montant=?, type_abonnement=?, statut='paye',
                             mode_paiement=?, numero_recu=?, origine=?,
                             enregistre_par=?, reference_ext=?, note=?, destination=?,
                             montant_attendu=?, cree_le=?
                         WHERE id=?""",
                      (date.today().isoformat(), _total, type_abonnement,
                       mode_paiement, _numero, origine, enregistre_par,
                       reference_ext, note, _dest, _attendu, _maintenant,
                       _ex[0]))
            _id = _ex[0]
        else:
            _attendu = int(cotis_montant_suggere(membre_id, type_abonnement)[0])
            c.execute("""INSERT INTO abonnements
                         (membre_id, annee_debut, date_paiement, montant,
                          type_abonnement, statut, mode_paiement, numero_recu,
                          origine, enregistre_par, reference_ext, note, destination,
                          montant_attendu, cree_le)
                         VALUES (?,?,?,?,?,'paye',?,?,?,?,?,?,?,?,?)""",
                      (membre_id, annee_debut, date.today().isoformat(),
                       _geste, type_abonnement, mode_paiement, _numero,
                       origine, enregistre_par, reference_ext, note, _dest,
                       _attendu, _maintenant))
            _id = c.lastrowid
        # v7.21.6 — LE REGISTRE DES VERSEMENTS : chaque geste se note à sa
        # place, avec le reçu porté à cet instant (l'histoire de la caisse).
        _cotis_versements_membres_table()
        c.execute("""INSERT INTO cotis_versements_membres
                     (membre_id, annee_debut, montant, mode_paiement,
                      destination, enregistre_par, note, origine,
                      numero_recu, cree_le)
                     VALUES (?,?,?,?,?,?,?,?,?,?)""",
                  (membre_id, int(annee_debut), _geste, mode_paiement,
                   _dest, enregistre_par, note, origine, _numero,
                   _maintenant))
        commit_and_sync()
    return _id, _numero


def cotis_recu_numero_attribuer(membre_id, annee_debut):
    """v7.14.3 — LE NUMÉRO MANQUANT SE REMPLIT TOUT SEUL : un paiement posé
    « payé » sans numéro de reçu (lignes d'avant la caisse, chemin
    « ✏️ Modifier ») reçoit son numéro séquentiel la première fois où la
    caisse d'équipe ou la carte du membre le relit — une seule fois, en
    douceur, sans jamais renuméroter un reçu qui en porte déjà un. Rien
    n'est écrit si le numéro existe : le geste est sans bruit."""
    with _verrou_db:
        try:
            _r = c.execute("""SELECT id, numero_recu FROM abonnements
                              WHERE membre_id=? AND annee_debut=? AND statut='paye'""",
                           (membre_id, annee_debut)).fetchone()
            if not _r:
                return None
            if _r[1] and str(_r[1]).strip():
                return _r[1]
            _num = cotis_numero_recu_suivant(annee_debut)
            c.execute("UPDATE abonnements SET numero_recu=? WHERE id=?",
                      (_num, _r[0]))
            commit_and_sync()
            return _num
        except Exception as e:
            logger.warning(f"cotis_recu_numero_attribuer : {e!r}")
            return None


def cotis_recus_membre(membre_id, annee_debut=None):
    """Les reçus d'un membre (toutes années, ou une seule)."""
    if annee_debut is None:
        return c.execute("""SELECT annee_debut, numero_recu, montant, type_abonnement,
                                   date_paiement, mode_paiement, origine, enregistre_par
                            FROM abonnements WHERE membre_id=? AND statut='paye'
                            ORDER BY annee_debut DESC""", (membre_id,)).fetchall()
    return c.execute("""SELECT annee_debut, numero_recu, montant, type_abonnement,
                               date_paiement, mode_paiement, origine, enregistre_par
                        FROM abonnements WHERE membre_id=? AND annee_debut=? AND statut='paye'""",
                      (membre_id, annee_debut)).fetchall()


def cotis_recu_info(numero_recu):
    """CE QUE LA VÉRIFICATION PUBLIQUE MONTRE d'un reçu (écran ouvert par le
    QR) : l'authenticité, le fidèle, son équipe, la nature, le montant, la
    date. AUCUNE donnée sensible ne sort ici : ni WhatsApp, ni naissance,
    ni lien matloc."""
    try:
        return c.execute("""SELECT a.numero_recu, a.montant, a.type_abonnement,
                                   a.date_paiement, a.annee_debut, a.mode_paiement,
                                   m.nom, m.prenom, COALESCE(m.matloc, m.matricule),
                                   e.nom_equipe, p.nom,
                                   a.enregistre_par, a.origine, a.montant_attendu
                            FROM abonnements a
                            JOIN membres m ON a.membre_id=m.id
                            LEFT JOIN equipes e ON m.equipe_id=e.id
                            LEFT JOIN paroisses p ON m.paroisse_id=p.id
                            WHERE a.numero_recu=? AND a.statut='paye'""",
                          (numero_recu,)).fetchone()
    except Exception as e:
        logger.warning(f"cotis_recu_info : {e!r}")
        return None


# ────────────────────────────────────────────────────────────────────────
# v7.15.3 — LE REGISTRE DES COTISATIONS (mensuelle, spéciale,
# évènementielle, extraordinaire)
# La caisse annuelle (au-dessus) porte l'abonnement ; le registre porte
# TOUTES LES AUTRES cotisations du membre, notées par la responsable
# d'équipe dans « 💼 Caisse de mon équipe ». Chaque ligne porte type,
# montant, date du versement et mode de paiement — rien d'autre, le
# diocèse l'a dit ainsi. Pas de reçu numéroté ici : le registre dit
# l'état (« 💰 État de mes cotisations », en face de « 👤 Mon profil »).
# Les montants PAR DÉFAUT du registre sont les réglages du diocèse
# (posés dans « 💼 Caisse du diocèse », stockés dans parametres_app) ;
# tant que rien n'y a été posé, 0 répond à sa place : 0 = saisie libre,
# la base n'est jamais écrite sans un geste du diocèse ou du responsable.
# ────────────────────────────────────────────────────────────────────────

COTIS_DIV_TYPES = (
    ("mensuelle", "Mensuelle"),
    ("speciale", "Spéciale"),
    ("evenementielle", "Évènementielle"),
    ("extraordinaire", "Extraordinaire"),
)

# v7.16.4 — LES TROIS TRÉSORERIES DE LA NOTE DE LA MAISON : là où le
# versement peut être reçu — l'équipe (espèces ou Wave), la paroisse
# (avec l'accord du responsable d'équipe), le diocèse (avec l'accord du
# responsable paroissial). Le code court voyage en base ; le libellé
# s'affiche à la caisse comme dans l'état du membre.
COTIS_DESTINATIONS = (
    ("equipe", "🏠 Trésorerie de l'équipe"),
    ("paroisse", "⛪ Trésorerie de la paroisse"),
    ("diocese", "🏘️ Trésorerie du diocèse"),
)

_COTIS_DEST_CODES = tuple(code for code, _lbl in COTIS_DESTINATIONS)

# v7.16.5 — LES DEUX TYPES D'EXPÉDITION (la Note de la maison) :
# « obligatoire » s'affiche dans « 💰 État de mes cotisations » jusqu'au
# règlement total (c'est le mode des lignes d'antan : NULL = obligatoire,
# et c'est le mode de la mensuelle comme de l'abonnement) ; « à choix »
# s'affiche jusqu'à minuit APRÈS son échéance — le jour de l'échéance et
# le lendemain entier — puis disparaît seule de l'état du membre et des
# attentes de la caisse (elle reste au registre de la caisse, où la
# trésorerie la relit si besoin).
COTIS_DIV_TYPES_EXP = (
    ("obligatoire", "⛓️ Obligatoire"),
    ("choix", "🕊️ À choix"),
)

# La règle SQL jumelle : une « à choix » est VIVANTE tant qu'aujourd'hui
# est dans son échéance ou son lendemain (date(echeance) >= date('now')
# - 1 jour). Au-delà — « minuit après l'échéance » — elle n'est plus
# attendue : ni dans l'état du membre, ni dans les attentes, ni dans le
# « reste à régler » ; les lignes d'antan (NULL = obligatoire) vivent
# toujours. La base n'est jamais écrite de ce chef.
COTIS_DIV_CHOIX_VIVANT_SQL = (
    "NOT (COALESCE(type_expedition,'obligatoire')='choix' "
    "AND echeance IS NOT NULL AND date(echeance) < date('now', '-1 day'))"
)


def cotis_div_exp_label(code):
    """v7.16.5 — Le libellé d'un type d'expédition (« ⛓️ Obligatoire »,
    « 🕊️ À choix ») ; None si inconnu — NULL vaut obligatoire."""
    _c = str(code or "obligatoire").strip().lower()
    for _code, _lbl in COTIS_DIV_TYPES_EXP:
        if _code == _c:
            return _lbl
    return None


def cotis_div_echeance_vivante(echeance):
    """v7.16.5 — Le jumeau Python de la règle SQL : True tant que
    l'échéance d'une « à choix » n'est pas passée d'un jour et plus
    (visible le jour de l'échéance et le lendemain, disparue après
    « minuit après l'échéance »). None ou date illisible → vivante (les
    lignes d'antan ne meurent pas d'un accident de date)."""
    if echeance in (None, ""):
        return True
    try:
        _e = echeance if hasattr(echeance, "year") else date.fromisoformat(
            str(echeance)[:10])
    except Exception:
        return True
    try:
        return date.today() <= _e + timedelta(days=1)
    except Exception:
        return True

COTIS_DIV_DEFAUTS = {
    "cotis_div_montant_mensuelle": 0,        # Mensuelle (FCFA) — 0 = libre
    "cotis_div_montant_speciale": 0,         # Spéciale (FCFA) — 0 = libre
    "cotis_div_montant_evenementielle": 0,   # Évènementielle (FCFA) — 0 = libre
    "cotis_div_montant_extraordinaire": 0,   # Extraordinaire (FCFA) — 0 = libre
}

_COTIS_DIV_MONTANT_CLES = tuple(COTIS_DIV_DEFAUTS)


def cotis_div_type_label(code):
    """Le libellé français d'un type de cotisation (« Mensuelle »…) ;
    None si le code est inconnu — la porte reste fermée aux autres."""
    for _code, _lbl in COTIS_DIV_TYPES:
        if _code == str(code or "").strip().lower():
            return _lbl
    return None


def cotis_destination_label(code):
    """v7.16.4 — Le libellé français d'une destination de versement
    (« 🏠 Trésorerie de l'équipe »…) ; None si le code est inconnu ou
    absent — les lignes d'antan ne portent pas de destination."""
    for _code, _lbl in COTIS_DESTINATIONS:
        if _code == str(code or "").strip().lower():
            return _lbl
    return None


def cotis_div_parametres_lire():
    """Les quatre montants par défaut du registre, réglés par le diocèse
    (0 = saisie libre). Les réglages posés répondent d'abord ; le code
    tient le reste."""
    params = dict(COTIS_DIV_DEFAUTS)
    try:
        _assurer_parametres()
        for _cle in COTIS_DIV_DEFAUTS:
            _r = c.execute("SELECT valeur FROM parametres_app WHERE cle=?",
                           (_cle,)).fetchone()
            if _r and _r[0] is not None and str(_r[0]).strip() != "":
                params[_cle] = _r[0]
    except Exception as e:
        logger.warning(f"cotis_div_parametres_lire : {e!r}")
    for _cle in COTIS_DIV_DEFAUTS:
        try:
            params[_cle] = max(0, int(float(params[_cle])))
        except Exception:
            params[_cle] = 0
    return params


def cotis_div_parametres_ecrire(montants=None):
    """Le diocèse pose (ou repositionne) les montants par défaut du
    registre. `montants` : dict partiel {clé: valeur} sur
    _COTIS_DIV_MONTANT_CLES ; 0 = saisie libre."""
    _assurer_parametres()
    try:
        for _cle, _val in (montants or {}).items():
            if _cle in _COTIS_DIV_MONTANT_CLES and _val is not None:
                c.execute("""INSERT INTO parametres_app (cle, valeur) VALUES (?, ?)
                             ON CONFLICT(cle) DO UPDATE SET valeur=excluded.valeur""",
                          (_cle, str(max(0, int(_val)))))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"cotis_div_parametres_ecrire : {e!r}")
        return False


def cotis_div_montant_suggere(type_cotisation):
    """Le montant que le diocèse a posé pour CE type du registre
    (0 = saisie libre). Type inconnu : 0."""
    return int(cotis_div_parametres_lire().get(
        "cotis_div_montant_" + str(type_cotisation or "").strip().lower(), 0))


def cotis_div_echeance_propre(echeance):
    """v7.16.5 — L'ÉCHÉANCE PROPRE : une date ISO (le jour, tronqué à 10),
    sinon None — une échéance illisible ne doit jamais dormir dans la base
    (les « à choix » éteintes se reconnaissent à une date vraie)."""
    _ech = echeance
    if hasattr(_ech, "isoformat"):
        _ech = _ech.isoformat()
    _ech = (str(_ech)[:10] or None) if _ech else None
    if _ech:
        try:
            date.fromisoformat(_ech)
        except Exception:
            return None
    return _ech


def cotis_div_enregistrer(membre_id, annee_debut, type_cotisation, montant,
                          date_versement=None, mode_paiement=None,
                          enregistre_par=None, origine="caisse_equipe",
                          precision=None, type_expedition="obligatoire",
                          echeance=None):
    """UNE LIGNE DU REGISTRE : la responsable d'équipe note une cotisation
    (mensuelle, spéciale, évènementielle ou extraordinaire). INSERT pur —
    rien d'existant n'est modifié, ni ici ni ailleurs. La date est celle
    d'aujourd'hui si aucune n'est passée. v7.16.0 — `precision` : le NOM de
    la cotisation donné par la responsable (les quatre types sont des
    catégories) — texte libre, nettoyé, 80 caractères au plus, vide → NULL.
    v7.16.1 — LE RÈGLEMENT : une ligne posée AVEC un mode de paiement est
    un versement constaté — elle naît réglée (`regle_le` posé à l'instant
    du geste) ; sans mode, elle naît « ⏳ à régler » (une relance).
    v7.16.5 — LE TYPE D'EXPÉDITION (la Note de la maison) : « obligatoire »
    (le mode des lignes d'antan) ou « à choix » avec son `echeance` — la
    ligne s'affiche dans l'état du membre jusqu'à minuit après son
    échéance, puis disparaît seule. Retourne l'id de la ligne, None si le
    geste n'a pas pu être posé."""
    _lbl = cotis_div_type_label(type_cotisation)
    if _lbl is None:
        logger.warning("cotis_div_enregistrer : type de cotisation inconnu")
        return None
    try:
        _montant = max(0, int(montant or 0))
    except Exception:
        _montant = 0
    _d = date_versement
    if hasattr(_d, "isoformat"):
        _d = _d.isoformat()
    _d = str(_d or date.today().isoformat())
    _precision = str(precision or "").strip()[:80] or None
    _regle = (datetime.now().isoformat(timespec="seconds")
              if mode_paiement else None)   # v7.16.1 — avec un mode = réglée
    # v7.16.5 — le type d'expédition et son échéance (la Note) : un code
    # inconnu retombe sur « obligatoire », une échéance illisible sur NULL.
    _texp = str(type_expedition or "obligatoire").strip().lower()
    if cotis_div_exp_label(_texp) is None:
        _texp = "obligatoire"
    _texp = None if _texp == "obligatoire" else _texp   # NULL = obligatoire
    _ech = cotis_div_echeance_propre(echeance)
    with _verrou_db:
        try:
            c.execute("""INSERT INTO cotisations_diverses
                         (membre_id, annee_debut, type_cotisation, montant,
                          date_versement, mode_paiement, enregistre_par,
                          origine, precision, regle_le, cree_le,
                          type_expedition, echeance)
                         VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                      (membre_id, int(annee_debut),
                       str(type_cotisation).strip().lower(), _montant, _d,
                       mode_paiement, enregistre_par, origine, _precision,
                       _regle,
                       datetime.now().isoformat(timespec="seconds"),
                       _texp, _ech))
            _id = c.lastrowid
            commit_and_sync()
            return _id
        except Exception as e:
            logger.warning(f"cotis_div_enregistrer : {e!r}")
            return None


def cotis_div_envoyer_groupe(membres_ids, annee_debut, type_cotisation, montant,
                             date_versement=None,
                             enregistre_par=None, origine="caisse_equipe",
                             precision=None, type_expedition="obligatoire",
                             echeance=None):
    """L'EXPÉDITION DU REGISTRE (v7.15.4) : la responsable d'équipe choisit
    la catégorie, le montant (celui qui est proposé) et la date, puis
    expédie à TOUTE l'équipe ou à CERTAINS membres seulement — et chaque
    membre le voit aussitôt dans « 💰 État de mes cotisations ».
    v7.16.1 — CE SONT DES RELANCES : la ligne part « ⏳ à régler » SANS mode
    de paiement (demande du diocèse — « il y a une contribution de 3 000
    FCFA pour l'Épiphanie ») ; le mode se note au geste « ✅ Régler » quand
    le versement arrive (cotis_div_regler), et la dette baisse aussitôt.
    Une ligne par membre choisi, chacune signée et datée ; les doublons
    d'identifiants sont fondus (pas deux lignes pour le même membre d'un
    même geste). v7.16.0 — `precision` : le NOM de la cotisation donné par
    la responsable (texte libre, nettoyé, 80 caractères au plus), porté par
    CHAQUE ligne expédiée.
    v7.16.5 — LE TYPE D'EXPÉDITION ET LE PAS DE DOUBLON (la Note de la
    maison) : `type_expedition` porte « obligatoire » ou « à choix » (avec
    son `echeance` — la ligne quitte seule l'état du membre à minuit après)
    ; et AVANT la pose, la caisse regarde si une LIGNE IDENTIQUE (même
    catégorie, même montant, même date, même précision) existe déjà pour
    l'un des membres choisis et n'est pas encore éteinte (pas réglée, pas
    une « à choix » éteinte) : si oui, RIEN n'est posé — l'expédition ne
    crée jamais de doublon — et la fonction répond -1 pour que l'écran le
    dise. Un seul verrou, un seul commit : le geste est un bloc — si une
    ligne ne passe pas, rien n'est posé. Retourne le nombre de lignes
    posées, -1 si un doublon bloque la pose, 0 si le geste n'a pas pu être
    posé."""
    _lbl = cotis_div_type_label(type_cotisation)
    if _lbl is None:
        logger.warning("cotis_div_envoyer_groupe : type de cotisation inconnu")
        return 0
    try:
        _montant = max(0, int(montant or 0))
    except Exception:
        _montant = 0
    _d = date_versement
    if hasattr(_d, "isoformat"):
        _d = _d.isoformat()
    _d = str(_d or date.today().isoformat())
    _precision = str(precision or "").strip()[:80] or None
    # v7.16.5 — le type d'expédition et son échéance (la Note).
    _texp = str(type_expedition or "obligatoire").strip().lower()
    if cotis_div_exp_label(_texp) is None:
        _texp = "obligatoire"
    _texp = None if _texp == "obligatoire" else _texp   # NULL = obligatoire
    _ech = cotis_div_echeance_propre(echeance)
    try:
        _ids = list(dict.fromkeys(int(_m) for _m in (membres_ids or [])
                                  if _m is not None and int(_m) > 0))
    except Exception:
        logger.warning("cotis_div_envoyer_groupe : identifiants illisibles")
        return 0
    if not _ids:
        return 0
    with _verrou_db:
        try:
            # v7.16.5 — LE PAS DE DOUBLON (la Note : « il ne peut pas avoir
            # de doublon dans une expédition ») : une ligne identique déjà
            # posée pour l'un des membres choisis — même catégorie, même
            # montant, même date, même précision — et encore vivante (pas
            # réglée, pas une « à choix » éteinte) bloque la pose ENTIÈRE :
            # rien ne part, l'écran le dit. Une expédition éteinte (réglée
            # ou « à choix » passée minuit après son échéance) ne bloque
            # pas — la caisse peut la reposer neuve.
            # v7.16.6 — LES GRANDES MAISONS : la vérification se fait par
            # tranches de 400 identifiants (la limite de variables de
            # SQLite ne doit jamais bloquer l'expédition du diocèse à
            # toutes ses paroisses) — le pas de doublon garde sa force.
            _q_doublon = f"""SELECT COUNT(*) FROM cotisations_diverses
                             WHERE membre_id IN ({{PH}})
                                   AND annee_debut=? AND type_cotisation=?
                                   AND montant=? AND date_versement IS ?
                                   AND precision IS ?
                                   AND regle_le IS NULL
                                   AND {COTIS_DIV_CHOIX_VIVANT_SQL}"""
            _args_doublon = [int(annee_debut),
                             str(type_cotisation).strip().lower(), _montant,
                             _d, _precision]
            _doublon_n = 0
            for _i in range(0, len(_ids), 400):
                _tranche = _ids[_i:_i + 400]
                _ph_d = ','.join('?' * len(_tranche))
                _n_d = c.execute(
                    _q_doublon.replace("{PH}", _ph_d),
                    _tranche + _args_doublon).fetchone()
                _doublon_n += int(_n_d[0] or 0) if _n_d else 0
            if _doublon_n > 0:
                logger.info("cotis_div_envoyer_groupe : doublon bloqué")
                return -1
            c.executemany(
                """INSERT INTO cotisations_diverses
                   (membre_id, annee_debut, type_cotisation, montant,
                    date_versement, mode_paiement, enregistre_par,
                    origine, precision, regle_le, cree_le,
                    type_expedition, echeance)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                [(_mid, int(annee_debut),
                  str(type_cotisation).strip().lower(), _montant, _d,
                  None, enregistre_par, origine, _precision,
                  None,
                  datetime.now().isoformat(timespec="seconds"),
                  _texp, _ech)
                 for _mid in _ids])
            commit_and_sync()
            return len(_ids)
        except Exception as e:
            logger.warning(f"cotis_div_envoyer_groupe : {e!r}")
            return 0


def cotis_div_supprimer(ligne_id):
    """Retire UNE ligne du registre (la correction du responsable, posée
    en connaissance de cause derrière une confirmation). Rien d'autre ne
    bouge. Retourne True si une ligne a été retirée."""
    with _verrou_db:
        try:
            c.execute("DELETE FROM cotisations_diverses WHERE id=?",
                      (ligne_id,))
            commit_and_sync()
            return True
        except Exception as e:
            logger.warning(f"cotis_div_supprimer : {e!r}")
            return False


def cotis_div_supprimer_groupe(equipe_id, annee_debut, type_cotisation,
                               montant, date_versement, precision=None,
                               enregistre_par=None, cree_le=None,
                               type_expedition=None, echeance=None):
    """v7.16.4 — RETIRER UNE EXPÉDITION ENTIÈRE (le mécanisme adéquat
    demandé) : la ligne qui a été posée pour TOUTE l'équipe en un seul
    geste quitte le registre de TOUS les membres concernés en un seul
    geste aussi — plus besoin de la retirer membre par membre. L'expédition
    est retrouvée au mot près : même catégorie, même montant, même date,
    même précision, même signature, même instant de pose (`cree_le`) —
    v7.16.5 : même type d'expédition et même échéance (la Note) —
    les NULL se comparent avec IS (une précision absente en vaut une
    autre absente). Comptées AVANT le geste (le rowcount n'est pas lu —
    la leçon de la maison), puis retirées d'un seul DELETE borné aux
    membres ACTIFS de l'équipe ; les autres équipes et les autres
    expéditions ne bougent pas. Retourne le nombre de lignes retirées
    (0 si rien ne correspond)."""
    try:
        _montant = int(montant or 0)
    except Exception:
        _montant = 0
    _d = date_versement
    if hasattr(_d, "isoformat"):
        _d = _d.isoformat()
    _d = str(_d) if _d else None
    _texp = str(type_expedition or "").strip().lower() or None
    if _texp == "obligatoire":
        _texp = None   # NULL = obligatoire en base
    _ech = cotis_div_echeance_propre(echeance)
    _where = """WHERE membre_id IN (SELECT id FROM membres
                                       WHERE equipe_id=? AND statut='actif')
                     AND annee_debut=? AND type_cotisation=? AND montant=?
                     AND date_versement IS ? AND precision IS ?
                     AND enregistre_par IS ? AND cree_le IS ?
                     AND type_expedition IS ? AND echeance IS ?"""
    _args = (int(equipe_id), int(annee_debut),
             str(type_cotisation).strip().lower(), _montant, _d,
             (str(precision) if precision else None),
             (str(enregistre_par) if enregistre_par else None),
             (str(cree_le) if cree_le else None),
             _texp, _ech)
    with _verrou_db:
        try:
            _avant = c.execute(f"SELECT COUNT(*) FROM cotisations_diverses {_where}",
                               _args).fetchone()
            _n = int(_avant[0] or 0) if _avant else 0
            if _n <= 0:
                return 0
            c.execute(f"DELETE FROM cotisations_diverses {_where}", _args)
            commit_and_sync()
            return _n
        except Exception as e:
            logger.warning(f"cotis_div_supprimer_groupe : {e!r}")
            return 0


# v7.18.0 → v7.19.0 — LA RÈGLE DE L'AUTORISATION (les additifs des
# trésoreries, posés en geste bloquant) : « un paiement au-delà de son
# supérieur hiérarchique nécessite l'autorisation de ce dernier. » La
# règle se déplie en une CHAÎNE de ✋, dans l'ordre de la hiérarchie :
#   · un membre qui déclare à la trésorerie de SA PAROISSE → le
#     responsable de SON équipe accorde (le geste vit chez l'équipe) ;
#   · un membre qui déclare à la trésorerie de SON DIOCÈSE → le
#     responsable de SON équipe accorde D'ABORD, puis le responsable de
#     SA paroisse (le geste vit chez la paroisse, « 💼 Ressources ») —
#     la caisse du diocèse ne voit la déclaration qu'après les deux ;
#   · une ÉQUIPE qui déclare à la trésorerie de SON DIOCÈSE → le
#     responsable de SA paroisse accorde (la déclaration se pose chez le
#     trésorier d'équipe, table `cotis_versements_equipes`).
# Chez soi (l'équipe pour le membre), ou sans maison intermédiaire, rien
# n'est à demander : la déclaration arrive chez sa maison comme avant.
def cotis_autorisation_requise(dest, equipe_id=None, paroisse_id=None):
    """v7.19.0 — LA CHAÎNE DES AUTORISATIONS d'une déclaration à `dest` :
    le tuple des maisons qui doivent poser leur ✋, dans l'ordre de la
    hiérarchie. « equipe » = le responsable d'équipe, « paroisse » = le
    responsable paroissial. Lecture pure, sans la base : l'appelant porte
    les maisons du membre.
      · dest « paroisse »  → (« equipe »,) si le membre a une équipe —
        sinon () (chez sa maison, rien à demander) ;
      · dest « diocese »   → (« equipe », « paroisse ») si le membre a une
        équipe ET une paroisse — la chaîne complète de l'additif ; pour un
        membre SANS équipe, (« paroisse »,) seul (la règle de la v7.18.0,
        inchangée) ; sans paroisse, rien n'est à demander ;
      · ailleurs → () (chez soi, rien n'attend)."""
    _d = str(dest or "").strip().lower()
    try:
        _eq = (equipe_id is not None and int(equipe_id) > 0)
    except (TypeError, ValueError):
        _eq = False
    try:
        _pa = (paroisse_id is not None and int(paroisse_id) > 0)
    except (TypeError, ValueError):
        _pa = False
    if _d == "paroisse":
        return ("equipe",) if _eq else ()
    if _d == "diocese":
        if _eq and _pa:
            return ("equipe", "paroisse")
        if _pa:
            return ("paroisse",)
        return ()
    return ()


def _membre_maisons(membre_id):
    """Les deux maisons d'un membre (equipe_id, paroisse_id) — entiers ou
    None. Lecture pure, silencieuse."""
    try:
        _r = c.execute("SELECT equipe_id, paroisse_id FROM membres "
                       "WHERE id=?", (int(membre_id),)).fetchone()
        if not _r:
            return (None, None)
        return (int(_r[0]) if _r[0] else None,
                int(_r[1]) if _r[1] else None)
    except Exception as e:
        logger.warning(f"_membre_maisons : {e!r}")
        return (None, None)


def _membre_autorisations_initiales(membre_id, dest):
    """v7.19.0 — LES DEUX ÉTATS D'AUTORISATION à poser pour une
    déclaration de CE membre à CETTE destination : (etat1, etat2) —
    « attente » sur chaque porte que la chaîne (`cotis_autorisation_requise`)
    demande, None ailleurs. Le membre sans équipe devant son diocèse ne
    porte qu'une porte (« paroisse » sur etat1, la règle d'antan) ; la
    déclaration qui arrive chez sa maison ne porte rien."""
    _eq, _pa = _membre_maisons(membre_id)
    _chaine = cotis_autorisation_requise(dest, _eq, _pa)
    if not _chaine:
        return (None, None)
    _etat2 = "attente" if len(_chaine) > 1 else None
    return ("attente", _etat2)


# ──────────────────────────────────────────────────────────────
# v7.22.0 — LES VERSEMENTS PARTIELS DES LIGNES (la précision de la
# maison) : le versement partiel ou total ne concerne QUE le membre
# qui paie à la TRÉSORERIE DE SON ÉQUIPE depuis son espace personnel.
# Vers la paroisse ou le diocèse — de membre, d'équipe ou de paroisse —
# le versement reste TOTAL. Et il concerne TOUTES les cotisations
# adressées au membre dans « 💰 État de mes cotisations » : les lignes
# du registre (mensuelle, spéciale, évènementielle, extraordinaire)
# comme l'abonnement — pas seulement « Abonnements - Réabonnement ».
# Une ligne garde SON montant (celui de l'expédition) : sa colonne
# douce `montant_verse` porte le total confirmé, et la ligne ne dit
# réglée que lorsque le versement complet est arrivé. Chaque geste se
# note au registre doux `cotis_versements_lignes` — l'histoire de la
# caisse, versement par versement.
# ──────────────────────────────────────────────────────────────

def _cotis_div_partiel_table():
    """v7.22.0 — La table douce du registre des versements de lignes et
    les deux colonnes douces existent dès le premier geste — ré-exécutable,
    sans bruit (les ateliers qui relisent une base ancienne les voient
    naître ici plutôt qu'au démarrage)."""
    try:
        c.execute("""CREATE TABLE IF NOT EXISTS cotis_versements_lignes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ligne_id INTEGER,
            membre_id INTEGER,
            annee_debut INTEGER,
            type_cotisation TEXT,
            precision TEXT,
            montant INTEGER DEFAULT 0,
            mode_paiement TEXT,
            destination TEXT,
            enregistre_par TEXT,
            origine TEXT,
            cree_le TEXT
        )""")
        safe_migrate("ALTER TABLE cotisations_diverses "
                     "ADD COLUMN montant_verse INTEGER DEFAULT 0")
        safe_migrate("ALTER TABLE cotisations_diverses "
                     "ADD COLUMN declare_montant INTEGER")
    except Exception as e:
        logger.warning(f"_cotis_div_partiel_table : {e!r}")


def cotis_div_restant(ligne):
    """v7.22.0 — LE RESTANT D'UNE LIGNE du registre : le montant de
    l'expédition moins ce qui est déjà versé (les lignes d'antan, sans
    colonne douce, portent tout) — et une ligne RÉGLÉE ne doit plus
    rien : la trésorerie a confirmé, son restant est nul. `ligne` est un
    tuple de cotis_div_lignes — le versement cumulé voyage en 18ᵉ champ
    (index 17) quand la ligne le porte."""
    try:
        if len(ligne) > 8 and ligne[8]:
            return 0   # réglée — la trésorerie a dit son mot
    except Exception:
        pass
    try:
        _montant = int(ligne[2] or 0)
    except Exception:
        _montant = 0
    _verse = 0
    try:
        if len(ligne) > 17 and ligne[17] is not None:
            _verse = int(ligne[17] or 0)
    except Exception:
        _verse = 0
    return max(0, _montant - _verse)


def cotis_div_versements_ligne(ligne_id):
    """v7.22.0 — L'HISTOIRE DES VERSEMENTS d'une ligne du registre (le
    registre doux) : (montant, mode_paiement, destination, enregistre_par,
    origine, cree_le) du plus récent au plus ancien. Lecture pure."""
    _cotis_div_partiel_table()
    try:
        return c.execute("""SELECT montant, mode_paiement, destination,
                                   enregistre_par, origine, cree_le
                            FROM cotis_versements_lignes
                            WHERE ligne_id=?
                            ORDER BY cree_le DESC, id DESC""",
                         (int(ligne_id),)).fetchall()
    except Exception as e:
        logger.warning(f"cotis_div_versements_ligne : {e!r}")
        return []


def cotis_div_regler(ligne_id, mode_paiement, regle_par=None, destination=None,
                     montant=None):
    """v7.16.1 — LE VERSEMENT EST NOTÉ : la responsable pose le mode de
    paiement sur UNE ligne « ⏳ à régler » du registre (Espèces, Wave,
    Orange Money, MTN MoMo, Autre) — la ligne passe réglée (`regle_le` à
    l'instant du geste) et la dette du membre baisse aussitôt. C'est le
    geste que le diocèse a décrit : « dès que tu notes le versement ».
    v7.16.4 — `destination` : le « Reçu par » de la Note de la maison
    (equipe / paroisse / diocese) — là où le versement a été reçu ; le
    membre le relit dans son état. Aucune autre ligne ne bouge.
    v7.22.0 — LE VERSEMENT PARTIEL OU TOTAL (la précision de la maison) :
    `montant` porte le versement reçu — vers la TRÉSORERIE DE L'ÉQUIPE,
    il peut être partiel (le versement se note au registre doux
    `cotis_versements_lignes`, la ligne garde son « ⏳ à régler » avec son
    restant, et la ligne ne dit réglée qu'à son versement complet) ;
    vers la paroisse ou le diocèse, le versement reste TOTAL — un montant
    au-dessous du restant est refusé (la précision de la maison : pas de
    versement partiel de membre à paroisse, de membre à diocèse, ni au-delà).
    None ou 0 = le restant entier (le geste d'antan). La déclaration du
    membre, si elle était posée, s'efface à la confirmation — le registre
    ne porte que la vérité de la trésorerie. Retourne True si le
    versement a été noté (réglé ou partiel), False si le geste n'a pas
    pu être posé."""
    _mode = str(mode_paiement or "").strip().lower()
    if _mode not in ("especes", "wave", "orange_money", "mtn_momo", "autre"):
        logger.warning(f"cotis_div_regler : mode de paiement inconnu {_mode!r}")
        return False
    _dest = str(destination or "").strip().lower()
    if _dest and _dest not in _COTIS_DEST_CODES:
        logger.warning(f"cotis_div_regler : destination inconnue {_dest!r}")
        return False
    _dest = (_dest or None)
    try:
        _geste = max(0, int(montant or 0))
    except Exception:
        _geste = 0
    _cotis_div_partiel_table()
    with _verrou_db:
        try:
            _ex = c.execute("""SELECT regle_le, montant, montant_verse,
                                      membre_id, annee_debut, type_cotisation,
                                      precision, origine
                               FROM cotisations_diverses
                               WHERE id=?""", (int(ligne_id),)).fetchone()
            if not _ex or _ex[0]:
                return False   # ligne inconnue, ou déjà réglée : rien à noter
            _restant = max(0, int(_ex[1] or 0) - int(_ex[2] or 0))
            # v7.22.0 — LA PRÉCISION DE LA MAISON : le versement partiel ne
            # concerne que la trésorerie de l'équipe. Vers la paroisse ou
            # le diocèse (ou sans « Reçu par »), le versement est TOTAL —
            # un montant au-dessous du restant se refuse.
            if _dest != "equipe":
                if _geste and _geste < _restant:
                    logger.warning(
                        "cotis_div_regler : versement partiel refusé hors "
                        f"équipe (dest={_dest!r}, {_geste} < {_restant})")
                    return False
                _geste = _restant
            else:
                if _geste <= 0 or _geste >= _restant:
                    _geste = _restant   # None, 0, ou le tout : le restant entier
            _maintenant = datetime.now().isoformat(timespec="seconds")
            # v7.22.0 — LE REGISTRE DES VERSEMENTS : chaque geste se note à
            # sa place (l'histoire de la caisse, versement par versement).
            c.execute("""INSERT INTO cotis_versements_lignes
                         (ligne_id, membre_id, annee_debut, type_cotisation,
                          precision, montant, mode_paiement, destination,
                          enregistre_par, origine, cree_le)
                         VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                      (int(ligne_id), _ex[3], int(_ex[4] or 0), _ex[5],
                       _ex[6], _geste, _mode, _dest, regle_par, _ex[7],
                       _maintenant))
            _total_verse = int(_ex[2] or 0) + _geste
            if _total_verse >= int(_ex[1] or 0):
                # v7.22.0 — LE VERSEMENT COMPLET : la ligne passe réglée.
                # v7.16.5 — LE RÈGLEMENT EFFACE LA DÉCLARATION : la
                # trésorerie a confirmé de son propre geste (mode et
                # « Reçu par » à elle) — ce que le membre avait déclaré a
                # servi, il s'efface : le registre ne porte que la vérité
                # de la trésorerie.
                c.execute("""UPDATE cotisations_diverses
                             SET mode_paiement=?, regle_le=?, destination=?,
                                 montant_verse=?, declare_le=NULL,
                                 declare_mode=NULL, declare_dest=NULL,
                                 declare_montant=NULL
                             WHERE id=? AND regle_le IS NULL""",
                          (_mode, _maintenant, _dest, _total_verse,
                           int(ligne_id)))
            else:
                # v7.22.0 — LE VERSEMENT PARTIEL : la ligne garde son
                # « ⏳ à régler » avec son restant ; sa déclaration, si elle
                # était posée, a servi — elle s'efface, le membre peut
                # déclarer le nouveau restant quand il revient.
                c.execute("""UPDATE cotisations_diverses
                             SET montant_verse=?, declare_le=NULL,
                                 declare_mode=NULL, declare_dest=NULL,
                                 declare_montant=NULL
                             WHERE id=? AND regle_le IS NULL""",
                          (_total_verse, int(ligne_id)))
            commit_and_sync()
            return True
        except Exception as e:
            logger.warning(f"cotis_div_regler : {e!r}")
            return False


def cotis_div_declare(ligne_id, mode_paiement, destination=None, montant=None):
    """v7.16.5 — LE « RÉGLER » DU MEMBRE (la Note de la maison) : en bout
    de chaque ligne due de « 💰 État de mes cotisations », le membre
    déclare son versement — le mode (espèces, Wave…) et là où il l'a
    reçu (l'équipe, la paroisse avec l'accord de son responsable, le
    diocèse avec l'accord du responsable paroissial). La déclaration
    n'écrit PAS le registre réglé : elle pose `declare_le` (l'instant du
    geste), `declare_mode` et `declare_dest`, et la trésorerie la voit
    aussitôt dans « 💰 Versement » pour la CONFIRMER à son propre geste
    (cotis_div_regler) ou la refuser (cotis_div_declaration_annuler).
    Une ligne déjà réglée ne se déclare pas ; une déclaration en place se
    re-déclare (le membre corrige son mode). Retourne True si la
    déclaration a été posée.
    v7.18.0 — L'AUTORISATION EN GESTE BLOQUANT : une déclaration adressée
    au-delà de la maison du membre naît avec `autorisation_etat`="attente"
    — elle ne parvient à la caisse qui reçoit QU'APRÈS l'accord du
    responsable direct (cotis_div_autorisation_accorder). Chez soi, rien
    n'attend.
    v7.19.0 — LA CHAÎNE COMPLÈTE : vers le DIOCÈSE, un membre avec équipe
    porte DEUX portes — `autorisation_etat` (« equipe », d'abord) puis
    `autorisation2_etat` (« paroisse », armée à l'accord de l'équipe) ;
    la caisse du diocèse ne la voit qu'après les deux ✋. La chaîne vit
    dans cotis_autorisation_requise — le membre sans équipe garde la
    seule porte paroissiale d'antan.
    v7.22.0 — LE VERSEMENT PARTIEL OU TOTAL (la précision de la maison) :
    `montant` porte ce que le membre a versé — vers la TRÉSORERIE DE SON
    ÉQUIPE (ou sans « Reçu par », qui est sa maison), le versement peut
    être partiel : le montant déclaré (colonne douce `declare_montant`)
    voyage avec la déclaration et la trésorerie confirme le versement reçu.
    Vers la PAROISSE ou le DIOCÈSE, le versement reste TOTAL : un montant
    au-dessous du restant se refuse (pas de versement partiel de membre à
    paroisse ni de membre à diocèse). None ou 0 = le restant entier (le
    geste d'antan)."""
    _mode = str(mode_paiement or "").strip().lower()
    if _mode not in ("especes", "wave", "orange_money", "mtn_momo", "autre"):
        logger.warning(f"cotis_div_declare : mode de paiement inconnu {_mode!r}")
        return False
    _dest = str(destination or "").strip().lower()
    if _dest and _dest not in _COTIS_DEST_CODES:
        logger.warning(f"cotis_div_declare : destination inconnue {_dest!r}")
        return False
    _dest = (_dest or None)
    try:
        _geste = max(0, int(montant or 0))
    except Exception:
        _geste = 0
    _cotis_div_partiel_table()
    with _verrou_db:
        try:
            _ex = c.execute("""SELECT membre_id, regle_le, montant,
                                      montant_verse
                               FROM cotisations_diverses
                               WHERE id=?""", (int(ligne_id),)).fetchone()
            if not _ex or _ex[1]:
                return False   # ligne inconnue ou déjà réglée : rien à déclarer
            _restant = max(0, int(_ex[2] or 0) - int(_ex[3] or 0))
            # v7.22.0 — LA PRÉCISION DE LA MAISON : le versement partiel ne
            # concerne que la trésorerie de l'équipe (ou la maison d'antan,
            # sans « Reçu par »). Vers la paroisse ou le diocèse : TOTAL.
            if _dest not in ("equipe", None):
                if _geste and _geste < _restant:
                    logger.warning(
                        "cotis_div_declare : versement partiel refusé hors "
                        f"équipe (dest={_dest!r}, {_geste} < {_restant})")
                    return False
                _geste = _restant
            else:
                if _geste <= 0 or _geste >= _restant:
                    _geste = _restant   # None, 0, ou le tout : le restant entier
            _aut_etat, _aut2_etat = _membre_autorisations_initiales(_ex[0], _dest)
            c.execute("""UPDATE cotisations_diverses
                         SET declare_le=?, declare_mode=?, declare_dest=?,
                             declare_montant=?,
                             autorisation_etat=?, autorisation_le=NULL,
                             autorisation_par=NULL, autorisation2_etat=?,
                             autorisation2_le=NULL, autorisation2_par=NULL
                         WHERE id=? AND regle_le IS NULL""",
                      (datetime.now().isoformat(timespec="seconds"), _mode,
                       _dest, _geste, _aut_etat, _aut2_etat, int(ligne_id)))
            _apres = c.execute("SELECT declare_le FROM cotisations_diverses "
                               "WHERE id=?", (int(ligne_id),)).fetchone()
            commit_and_sync()
            return bool(_apres and _apres[0])
        except Exception as e:
            logger.warning(f"cotis_div_declare : {e!r}")
            return False


def cotis_div_declaration_annuler(ligne_id):
    """v7.16.5 — LA DÉCLARATION S'EFFACE : le membre retire sa déclaration
    (✖ Retirer) ou la trésorerie la refuse (✖ Refuser dans « 💰 Versement »)
    — les trois colonnes retournent à NULL et la ligne reprend son « ⏳ à
    régler » paisible. Une ligne déjà RÉGLÉE ne bouge pas (sa déclaration
    a déjà été effacée par le règlement). v7.18.0 — l'autorisation voyage
    avec sa déclaration : les trois colonnes d'autorisation retournent à
    NULL avec elle. v7.19.0 — la chaîne entière s'efface avec elle (les
    six colonnes des deux portes). v7.22.0 — le montant déclaré part avec
    elle (declare_montant → NULL). Retourne True si une déclaration a
    été effacée."""
    with _verrou_db:
        try:
            _ex = c.execute("SELECT regle_le, declare_le FROM cotisations_diverses "
                            "WHERE id=?", (int(ligne_id),)).fetchone()
            if not _ex or _ex[0] or not _ex[1]:
                return False   # ligne inconnue, réglée, ou rien déclaré
            c.execute("""UPDATE cotisations_diverses
                         SET declare_le=NULL, declare_mode=NULL,
                             declare_dest=NULL, declare_montant=NULL,
                             autorisation_etat=NULL,
                             autorisation_le=NULL, autorisation_par=NULL,
                             autorisation2_etat=NULL, autorisation2_le=NULL,
                             autorisation2_par=NULL
                         WHERE id=? AND regle_le IS NULL
                               AND declare_le IS NOT NULL""",
                      (int(ligne_id),))
            _apres = c.execute("""SELECT declare_le FROM cotisations_diverses
                                  WHERE id=?""",
                               (int(ligne_id),)).fetchone()
            commit_and_sync()
            return bool(_apres and not _apres[0])
        except Exception as e:
            logger.warning(f"cotis_div_declaration_annuler : {e!r}")
            return False


# v7.18.0 → v7.19.0 — LES GESTES DE LA CHAÎNE (les additifs des
# trésoreries) : l'accord du responsable d'équipe ouvre la route — vers
# la caisse de la paroisse (règle 1), ou vers l'ÉTAPE SUIVANTE de la
# chaîne (règle 2 : la porte du responsable paroissial s'arme, la
# déclaration continue sa course vers le diocèse). Le refus efface la
# déclaration ENTÈRE — la ligne reprend son « ⏳ à régler » et le membre
# peut déclarer à nouveau. Chaque geste suit la maison en deux temps,
# comme chaque retrait : rien ne s'efface sans un deuxième geste (les
# confirmations d'écran vivent dans les vues).
def cotis_div_autorisation_accorder(ligne_id, accorde_par=None):
    """v7.19.0 — L'ACCORD DU RESPONSABLE D'ÉQUIPE (la PREMIÈRE porte de la
    chaîne) : `autorisation_etat` passe à « accordee » (l'instant et la
    signature voyagent). Pour une déclaration adressée au DIOCÈSE par un
    membre qui a une paroisse, la SECONDE porte s'arme aussitôt
    (`autorisation2_etat` passe à « attente ») : la déclaration remonte
    au responsable paroissial — la caisse du diocèse ne la verra qu'après
    son ✋. Une ligne réglée, sans déclaration ou pas en attente ne bouge
    pas. Retourne True si l'accord a été posé."""
    with _verrou_db:
        try:
            c.execute("""UPDATE cotisations_diverses
                         SET autorisation_etat='accordee', autorisation_le=?,
                             autorisation_par=?
                         WHERE id=? AND regle_le IS NULL
                               AND declare_le IS NOT NULL
                               AND autorisation_etat='attente'""",
                      (datetime.now().isoformat(timespec="seconds"),
                       (str(accorde_par) if accorde_par else None),
                       int(ligne_id)))
            _apres = c.execute(
                "SELECT autorisation_etat FROM cotisations_diverses "
                "WHERE id=?", (int(ligne_id),)).fetchone()
            if not _apres or _apres[0] != "accordee":
                return False
            # v7.19.0 — LA CHAÎNE : vers le diocèse, la porte du
            # responsable paroissial s'arme aussitôt (elle n'existait pas
            # encore : NULL → « attente »).
            c.execute("""UPDATE cotisations_diverses
                         SET autorisation2_etat='attente'
                         WHERE id=? AND regle_le IS NULL
                               AND declare_le IS NOT NULL
                               AND declare_dest='diocese'
                               AND autorisation_etat='accordee'
                               AND autorisation2_etat IS NULL""",
                      (int(ligne_id),))
            commit_and_sync()
            return True
        except Exception as e:
            logger.warning(f"cotis_div_autorisation_accorder : {e!r}")
            return False


def cotis_div_autorisation_paroisse_accorder(ligne_id, accorde_par=None):
    """v7.19.0 — L'ACCORD DU RESPONSABLE PAROISSIAL (le geste de la
    paroisse, « 💼 Ressources ») : la DERNIÈRE porte de la chaîne. Pour un
    membre AVEC équipe, la porte vit sur `autorisation2_etat` (« attente »
    armé par l'accord de l'équipe) → passe à « accordee » : la déclaration
    parvient enfin à la caisse du diocèse. Pour un membre SANS équipe, la
    porte paroissiale reste sur `autorisation_etat` (la règle d'antan)
    → passe à « accordee » directement. Une ligne réglée, sans
    déclaration ou hors attente ne bouge pas. Retourne True si l'accord a
    été posé."""
    with _verrou_db:
        try:
            _r = c.execute("""SELECT m.equipe_id
                              FROM cotisations_diverses d
                              JOIN membres m ON d.membre_id=m.id
                              WHERE d.id=? AND d.regle_le IS NULL
                                    AND d.declare_le IS NOT NULL""",
                           (int(ligne_id),)).fetchone()
            if not _r:
                return False
            _col = ("autorisation2_etat" if (_r[0] is not None and int(_r[0]) > 0)
                    else "autorisation_etat")
            c.execute(f"""UPDATE cotisations_diverses
                          SET {_col}='accordee',
                              {('autorisation2_le' if _col == 'autorisation2_etat'
                                else 'autorisation_le')}=?,
                              {('autorisation2_par' if _col == 'autorisation2_etat'
                                else 'autorisation_par')}=?
                          WHERE id=? AND regle_le IS NULL
                                AND declare_le IS NOT NULL
                                AND {_col}='attente'""",
                      (datetime.now().isoformat(timespec="seconds"),
                       (str(accorde_par) if accorde_par else None),
                       int(ligne_id)))
            _apres = c.execute(
                f"SELECT {_col} FROM cotisations_diverses "
                "WHERE id=?", (int(ligne_id),)).fetchone()
            commit_and_sync()
            return bool(_apres and _apres[0] == "accordee")
        except Exception as e:
            logger.warning(f"cotis_div_autorisation_paroisse_accorder : {e!r}")
            return False


def cotis_div_autorisation_refuser(ligne_id):
    """Le refus d'un responsable de la chaîne (l'équipe ou la paroisse) :
    la déclaration s'efface ENTIÈREMENT (les neuf colonnes — déclaration
    et les deux portes — retournent à NULL) et la ligne reprend son « ⏳ à
    régler » paisible — le membre peut déclarer à nouveau. Une ligne
    réglée ne bouge pas. Retourne True si le refus a été posé."""
    with _verrou_db:
        try:
            _ex = c.execute(
                "SELECT regle_le, declare_le FROM cotisations_diverses "
                "WHERE id=?", (int(ligne_id),)).fetchone()
            if not _ex or _ex[0] or not _ex[1]:
                return False   # ligne inconnue, réglée, ou rien déclaré
            c.execute("""UPDATE cotisations_diverses
                         SET declare_le=NULL, declare_mode=NULL,
                             declare_dest=NULL, autorisation_etat=NULL,
                             autorisation_le=NULL, autorisation_par=NULL,
                             autorisation2_etat=NULL, autorisation2_le=NULL,
                             autorisation2_par=NULL
                         WHERE id=? AND regle_le IS NULL""",
                      (int(ligne_id),))
            commit_and_sync()
            return True
        except Exception as e:
            logger.warning(f"cotis_div_autorisation_refuser : {e!r}")
            return False


def cotis_div_autorisations_attente(niveau, equipe_id=None, paroisse_id=None,
                                    annee_debut=None):
    """v7.18.0 → v7.19.0 — LES DÉCLARATIONS QUI ATTENDENT UN ✋ DE LA
    CHAÎNE (lecture pure) — le bloc « ✋ Autorisations demandées » :
      · niveau « equipe »  → les lignes déclarées par SES membres à la
        trésorerie de la PAROISSE (règle 1) OU du DIOCÈSE (règle 2,
        première porte), autorisation d'équipe en attente ;
      · niveau « paroisse » → les lignes déclarées par les membres de sa
        paroisse à la trésorerie du DIOCÈSE qui attendent SON ✋ :
        soit la seconde porte armée (l'équipe a déjà accordé —
        `autorisation2_etat`='attente'), soit la seule porte pour un
        membre sans équipe (`autorisation_etat`='attente').
    Chaque entrée : (id, montant, type_cotisation, date_versement,
    precision, enregistre_par, nom, prenom, matloc, declare_le,
    declare_mode, declare_dest, autorisation_etat, equipe, paroisse,
    autorisation2_etat) — le 16ᵉ champ dit si la porte paroissiale est
    armée (règle 2 : l'équipe a déjà posé son ✋)."""
    _n = str(niveau or "").strip().lower()
    if _n not in ("equipe", "paroisse"):
        return []
    if _n == "equipe":
        _clause_dest = "d.declare_dest IN ('paroisse','diocese')"
        _clause_att = "d.autorisation_etat='attente'"
    else:
        _clause_dest = "d.declare_dest='diocese'"
        # v7.19.0 — LA PORTE PAROISSIALE : armée après l'accord de
        # l'équipe (membre avec équipe), ou seule (membre sans équipe).
        _clause_att = ("((m.equipe_id IS NOT NULL AND d.autorisation_etat="
                       "'accordee' AND d.autorisation2_etat='attente') "
                       "OR (m.equipe_id IS NULL AND d.autorisation_etat="
                       "'attente'))")
    _sql = f"""SELECT d.id, d.montant, d.type_cotisation, d.date_versement,
                     d.precision, d.enregistre_par, m.nom, m.prenom, m.matloc,
                     d.declare_le, d.declare_mode, d.declare_dest,
                     d.autorisation_etat, e.nom_equipe, p.nom,
                     d.autorisation2_etat
              FROM cotisations_diverses d
              JOIN membres m ON d.membre_id=m.id
              LEFT JOIN equipes e ON m.equipe_id=e.id
              LEFT JOIN paroisses p ON m.paroisse_id=p.id
              WHERE m.statut='actif' AND d.regle_le IS NULL
                    AND d.declare_le IS NOT NULL AND {_clause_dest}
                    AND {_clause_att}"""
    _args = []
    if _n == "equipe" and equipe_id:
        _sql += " AND m.equipe_id=?"
        _args.append(int(equipe_id))
    if _n == "paroisse" and paroisse_id:
        _sql += " AND m.paroisse_id=?"
        _args.append(int(paroisse_id))
    if annee_debut:
        _sql += " AND d.annee_debut=?"
        _args.append(int(annee_debut))
    _sql += " ORDER BY d.declare_le DESC, m.nom, m.prenom"
    try:
        return c.execute(_sql, _args).fetchall()
    except Exception as e:
        logger.warning(f"cotis_div_autorisations_attente : {e!r}")
        return []


# ======================================================================
# v7.19.0 — LE VERSEMENT DÉCLARÉ PAR L'ÉQUIPE (l'additif règle 3) :
# « une équipe qui veut effectuer un versement à son diocèse doit avoir
# l'autorisation de son responsable de paroisse. » Le TRÉSORIER D'ÉQUIPE
# pose la déclaration depuis SA maison « 💰 Versement » (mode, montant,
# précision, « Reçu par ») : vers la trésorerie de la PAROISSE, le
# versement est direct (la note de la maison) — vers la trésorerie du
# DIOCÈSE, il naît « attente » et ne parvient à la caisse du diocèse
# qu'après le ✋ du responsable paroissial (le bloc « ✋ Autorisations à
# accorder » de la paroisse). La trésorerie qui reçoit CONFIRME dans SA
# maison « 💰 Versement » — le registre ne dit réglé que par elle.
# ======================================================================

_COTIS_VE_DESTS = ("paroisse", "diocese")


def _cotis_versements_equipes_table():
    """La table douce existe dès le premier geste — ré-exécutable, sans
    bruit (les ateliers qui relisent une base ancienne la voient naître
    ici plutôt qu'au démarrage)."""
    try:
        c.execute("""CREATE TABLE IF NOT EXISTS cotis_versements_equipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipe_id INTEGER,
            paroisse_id INTEGER,
            annee_debut INTEGER,
            montant INTEGER DEFAULT 0,
            precision TEXT,
            mode_paiement TEXT,
            dest_code TEXT,
            declare_le TEXT,
            declare_par TEXT,
            autorisation_etat TEXT,
            autorisation_le TEXT,
            autorisation_par TEXT,
            regle_le TEXT,
            regle_par TEXT,
            regle_dest TEXT,
            cree_le TEXT
        )""")
    except Exception as e:
        logger.warning(f"_cotis_versements_equipes_table : {e!r}")


def cotis_ve_poser(equipe_id, annee_debut, montant, mode_paiement, dest_code,
                   precision=None, declare_par=None):
    """v7.19.0 — LA DÉCLARATION DU TRÉSORIER D'ÉQUIPE (le geste de la règle
    3) : l'équipe déclare son versement — le mode, le montant, la précision
    et le « Reçu par » (la trésorerie de la paroisse ou celle du diocèse).
    La déclaration n'écrit PAS le registre réglé : elle pose UNE ligne en
    attente, et la trésorerie qui reçoit la confirme dans SA maison « 💰
    Versement » — le registre ne dit réglé que par elle.
    LA RÈGLE D'AUTORISATION : vers la PAROISSE, le versement est direct
    (la note de la maison) — rien n'attend ; vers le DIOCÈSE par une
    équipe qui a une paroisse, la déclaration naît « attente » et ne
    parvient à la caisse du diocèse qu'après le ✋ du responsable
    paroissial (cotis_ve_autorisation_accorder). Retourne (True, etat)
    où etat vaut « attente » quand l'autorisation est demandée, None
    sinon ; (False, None) si la pose n'a pas pu se faire."""
    _mode = str(mode_paiement or "").strip().lower()
    if _mode not in ("especes", "wave", "orange_money", "mtn_momo", "autre"):
        logger.warning(f"cotis_ve_poser : mode de paiement inconnu {_mode!r}")
        return (False, None)
    _dest = str(dest_code or "").strip().lower()
    if _dest not in _COTIS_VE_DESTS:
        logger.warning(f"cotis_ve_poser : destination inconnue {_dest!r}")
        return (False, None)
    try:
        _montant = max(0, int(montant or 0))
    except Exception:
        _montant = 0
    _maintenant = datetime.now().isoformat(timespec="seconds")
    _cotis_versements_equipes_table()
    with _verrou_db:
        try:
            _eq = c.execute("SELECT paroisse_id FROM equipes WHERE id=?",
                            (int(equipe_id),)).fetchone()
            if not _eq:
                logger.warning("cotis_ve_poser : équipe introuvable")
                return (False, None)
            _pid = int(_eq[0]) if _eq[0] else None
            # LA RÈGLE 3 : au-delà de la paroisse (le diocèse), l'accord
            # du responsable paroissial bloque la route jusqu'à son geste.
            _aut_etat = ("attente" if (_dest == "diocese" and _pid) else None)
            c.execute("""INSERT INTO cotis_versements_equipes
                         (equipe_id, paroisse_id, annee_debut, montant,
                          precision, mode_paiement, dest_code, declare_le,
                          declare_par, autorisation_etat, cree_le)
                         VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                      (int(equipe_id), _pid, int(annee_debut), _montant,
                       (str(precision or "").strip() or None), _mode, _dest,
                       _maintenant,
                       (str(declare_par) if declare_par else None),
                       _aut_etat, _maintenant))
            commit_and_sync()
            return (True, _aut_etat)
        except Exception as e:
            logger.warning(f"cotis_ve_poser : {e!r}")
            return (False, None)


def cotis_ve_equipe_attente(equipe_id, annee_debut=None):
    """v7.19.0 — LES DÉCLARATIONS DE VERSEMENT DE CETTE ÉQUIPE pas encore
    réglées (lecture pure) : la maison de l'équipe les relit pour son
    suivi (« ⏳ », « ✋ », confirmation attendue chez la caisse qui
    reçoit). Chaque entrée : (id, montant, precision, mode_paiement,
    dest_code, declare_le, declare_par, autorisation_etat, autorisation_le,
    autorisation_par, regle_le)."""
    _sql = """SELECT id, montant, precision, mode_paiement, dest_code,
                     declare_le, declare_par, autorisation_etat,
                     autorisation_le, autorisation_par, regle_le
              FROM cotis_versements_equipes
              WHERE equipe_id=? AND regle_le IS NULL"""
    _args = [int(equipe_id)]
    if annee_debut:
        _sql += " AND annee_debut=?"
        _args.append(int(annee_debut))
    _sql += " ORDER BY declare_le DESC, id DESC"
    try:
        _cotis_versements_equipes_table()
        return c.execute(_sql, _args).fetchall()
    except Exception as e:
        logger.warning(f"cotis_ve_equipe_attente : {e!r}")
        return []


def cotis_ve_autorisations_attente(paroisse_id, annee_debut=None):
    """v7.19.0 — LES VERSEMENTS D'ÉQUIPES QUI ATTENDENT LE ✋ PAROISSIAL
    (lecture pure, la règle 3) : les déclarations posées par les
    trésoriers des équipes de SA paroisse vers la trésorerie du DIOCÈSE,
    autorisation en attente — le bloc « ✋ Autorisations à accorder » de
    la paroisse les porte. Chaque entrée : (id, equipe_id, montant,
    precision, mode_paiement, declare_le, declare_par, annee_debut,
    nom_equipe, paroisse)."""
    _sql = """SELECT v.id, v.equipe_id, v.montant, v.precision,
                     v.mode_paiement, v.declare_le, v.declare_par,
                     v.annee_debut, e.nom_equipe, e.paroisse_id
              FROM cotis_versements_equipes v
              JOIN equipes e ON v.equipe_id=e.id
              WHERE e.paroisse_id=? AND v.dest_code='diocese'
                    AND v.regle_le IS NULL
                    AND v.autorisation_etat='attente'"""
    _args = [int(paroisse_id)]
    if annee_debut:
        _sql += " AND v.annee_debut=?"
        _args.append(int(annee_debut))
    _sql += " ORDER BY v.declare_le DESC"
    try:
        _cotis_versements_equipes_table()
        return c.execute(_sql, _args).fetchall()
    except Exception as e:
        logger.warning(f"cotis_ve_autorisations_attente : {e!r}")
        return []


def cotis_ve_autorisation_accorder(versement_id, accorde_par=None):
    """v7.19.0 — L'ACCORD DU RESPONSABLE PAROISSIAL sur le versement
    déclaré par une équipe vers le diocèse : `autorisation_etat` passe à
    « accordee » (l'instant et la signature voyagent) — la déclaration
    parvient alors à la caisse du diocèse, dans « 💰 Versement », pour sa
    confirmation ordinaire. Un versement réglé, inconnu ou pas en attente
    ne bouge pas. Retourne True si l'accord a été posé."""
    _cotis_versements_equipes_table()
    with _verrou_db:
        try:
            c.execute("""UPDATE cotis_versements_equipes
                         SET autorisation_etat='accordee', autorisation_le=?,
                             autorisation_par=?
                         WHERE id=? AND regle_le IS NULL
                               AND declare_le IS NOT NULL
                               AND autorisation_etat='attente'""",
                      (datetime.now().isoformat(timespec="seconds"),
                       (str(accorde_par) if accorde_par else None),
                       int(versement_id)))
            _apres = c.execute(
                "SELECT autorisation_etat FROM cotis_versements_equipes "
                "WHERE id=?", (int(versement_id),)).fetchone()
            commit_and_sync()
            return bool(_apres and _apres[0] == "accordee")
        except Exception as e:
            logger.warning(f"cotis_ve_autorisation_accorder : {e!r}")
            return False


def cotis_ve_autorisation_refuser(versement_id):
    """v7.19.0 — Le refus du responsable paroissial : la déclaration de
    l'équipe s'efface ENTIÈREMENT — l'équipe peut déclarer à nouveau.
    Un versement réglé ne bouge pas. Retourne True si le refus a été
    posé."""
    _cotis_versements_equipes_table()
    with _verrou_db:
        try:
            _ex = c.execute(
                "SELECT regle_le, declare_le FROM cotis_versements_equipes "
                "WHERE id=?", (int(versement_id),)).fetchone()
            if not _ex or _ex[0] or not _ex[1]:
                return False   # inconnu, réglé, ou rien déclaré
            c.execute("DELETE FROM cotis_versements_equipes WHERE id=?",
                      (int(versement_id),))
            commit_and_sync()
            return True
        except Exception as e:
            logger.warning(f"cotis_ve_autorisation_refuser : {e!r}")
            return False


def cotis_ve_declarations_attente(dest="diocese", paroisse_id=None,
                                  annee_debut=None):
    """v7.19.0 — LES VERSEMENTS D'ÉQUIPES QUI ATTENDENT UNE MAISON
    (lecture pure) : les déclarations des trésoriers d'équipes adressées
    à la trésorerie `dest` (« diocese » par défaut — après le ✋ du
    responsable paroissial pour la règle 3 ; « paroisse » pour le direct),
    bornées à la paroisse si `paroisse_id` est donné et à l'année si
    `annee_debut` est donné. Celles qui attendent encore l'autorisation
    (`autorisation_etat`='attente') ne parviennent PAS ici — la maison
    qui reçoit ne les voit qu'après le geste (ou d'antan, NULL).
    Chaque entrée : (id, equipe_id, annee_debut, montant, precision,
    mode_paiement, dest_code, declare_le, declare_par, nom_equipe,
    paroisse)."""
    _d = str(dest or "diocese").strip().lower()
    if _d not in _COTIS_VE_DESTS:
        return []
    _sql = """SELECT v.id, v.equipe_id, v.annee_debut, v.montant, v.precision,
                     v.mode_paiement, v.dest_code, v.declare_le, v.declare_par,
                     e.nom_equipe, e.paroisse_id
              FROM cotis_versements_equipes v
              JOIN equipes e ON v.equipe_id=e.id
              WHERE v.regle_le IS NULL AND v.declare_le IS NOT NULL
                    AND v.dest_code=?
                    AND COALESCE(v.autorisation_etat,'')!='attente'"""
    _args = [_d]
    if paroisse_id:
        _sql += " AND e.paroisse_id=?"
        _args.append(int(paroisse_id))
    if annee_debut:
        _sql += " AND v.annee_debut=?"
        _args.append(int(annee_debut))
    _sql += " ORDER BY v.declare_le DESC"
    try:
        _cotis_versements_equipes_table()
        return c.execute(_sql, _args).fetchall()
    except Exception as e:
        logger.warning(f"cotis_ve_declarations_attente : {e!r}")
        return []


def cotis_ve_confirmer(versement_id, mode_paiement, regle_par=None,
                       destination=None):
    """v7.19.0 — LA CONFIRMATION DU VERSEMENT D'ÉQUIPE (le geste de la
    trésorerie qui reçoit, dans SA maison « 💰 Versement ») : la
    trésorerie pose SON mode de paiement et SON « Reçu par » (la
    vérité de la trésorerie, à la manière de cotis_div_regler) — la
    déclaration passe réglée (`regle_le` à l'instant du geste). Une ligne
    déjà réglée ou sans déclaration ne bouge pas. Retourne True si la
    confirmation a été posée."""
    _mode = str(mode_paiement or "").strip().lower()
    if _mode not in ("especes", "wave", "orange_money", "mtn_momo", "autre"):
        logger.warning(f"cotis_ve_confirmer : mode de paiement inconnu {_mode!r}")
        return False
    _dest = str(destination or "").strip().lower()
    if _dest and _dest not in _COTIS_DEST_CODES:
        logger.warning(f"cotis_ve_confirmer : destination inconnue {_dest!r}")
        return False
    _dest = (_dest or None)
    _cotis_versements_equipes_table()
    with _verrou_db:
        try:
            _ex = c.execute(
                "SELECT regle_le, declare_le FROM cotis_versements_equipes "
                "WHERE id=?", (int(versement_id),)).fetchone()
            if not _ex or _ex[0] or not _ex[1]:
                return False   # inconnu, déjà réglé, ou rien déclaré
            c.execute("""UPDATE cotis_versements_equipes
                         SET mode_paiement=?, regle_le=?, regle_par=?,
                             regle_dest=?
                         WHERE id=? AND regle_le IS NULL""",
                      (_mode, datetime.now().isoformat(timespec="seconds"),
                       (str(regle_par) if regle_par else None), _dest,
                       int(versement_id)))
            _apres = c.execute(
                "SELECT regle_le FROM cotis_versements_equipes "
                "WHERE id=?", (int(versement_id),)).fetchone()
            commit_and_sync()
            return bool(_apres and _apres[0])
        except Exception as e:
            logger.warning(f"cotis_ve_confirmer : {e!r}")
            return False


def cotis_ve_annuler(versement_id):
    """v7.19.0 — LA DÉCLARATION DE L'ÉQUIPE S'EFFACE : le trésorier retire
    sa déclaration (✖ Retirer, tant qu'elle n'est pas réglée) ou la
    trésorerie qui reçoit la refuse (✖ dans sa maison « 💰 Versement »).
    Un versement réglé ne bouge jamais. Retourne True si une déclaration
    a été effacée."""
    _cotis_versements_equipes_table()
    with _verrou_db:
        try:
            _ex = c.execute(
                "SELECT regle_le, declare_le FROM cotis_versements_equipes "
                "WHERE id=?", (int(versement_id),)).fetchone()
            if not _ex or _ex[0] or not _ex[1]:
                return False   # inconnu, réglé, ou rien déclaré
            c.execute("DELETE FROM cotis_versements_equipes WHERE id=?",
                      (int(versement_id),))
            commit_and_sync()
            return True
        except Exception as e:
            logger.warning(f"cotis_ve_annuler : {e!r}")
            return False


def cotis_ve_reglees_recentes(dest, heures=72):
    """v7.19.0 — LES VERSEMENTS D'ÉQUIPES RÉGLÉS RÉCEMMENT (lecture pure) :
    la fenêtre des dernières `heures` heures (72 par défaut, comme les
    maisons le font pour leurs lignes) — la preuve de ce qui est passé
    chez la trésorerie qui reçoit. Chaque entrée : (id, montant,
    precision, mode_paiement, dest_code, regle_le, regle_par, regle_dest,
    declare_le, nom_equipe)."""
    _d = str(dest or "").strip().lower()
    if _d not in _COTIS_VE_DESTS:
        return []
    _sql = """SELECT v.id, v.montant, v.precision, v.mode_paiement,
                     v.dest_code, v.regle_le, v.regle_par, v.regle_dest,
                     v.declare_le, e.nom_equipe
              FROM cotis_versements_equipes v
              JOIN equipes e ON v.equipe_id=e.id
              WHERE v.regle_le IS NOT NULL AND v.dest_code=?
                    AND v.regle_le >= datetime('now',
                        '-' || ? || ' hours')
              ORDER BY v.regle_le DESC"""
    try:
        _cotis_versements_equipes_table()
        return c.execute(_sql, (_d, int(max(1, int(heures))))).fetchall()
    except Exception as e:
        logger.warning(f"cotis_ve_reglees_recentes : {e!r}")
        return []


# ======================================================================
# v7.16.6 — LES DÉCLARATIONS DE LA MENSUELLE ET DE L'ABONNEMENT
# (la suite de la maison : « toutes les expéditions sorties d'une
# trésorerie sont dues — à ce titre, elles subissent le même mode
# opératoire que les autres cotisations ». La mensuelle et l'abonnement
# deviennent DÉCLARABLES : le membre pose son « Régler » — mode + « Reçu
# par » — et la trésorerie confirme dans SA maison « 💰 Versement ».)
# ======================================================================

_COTIS_DECL_CIBLES = ("mensuelle", "abonnement")


def _cotis_declarations_table():
    """La table douce existe dès le premier geste — ré-exécutable, sans
    bruit (les ateliers qui relisent une base ancienne la voient naître
    ici plutôt qu'au démarrage). v7.18.0 — les trois colonnes de
    l'autorisation naissent avec elle (les bases antérieures les reçoivent
    par la migration douce du démarrage). v7.19.0 — les trois colonnes de
    la SECONDE porte (la chaîne vers le diocèse) naissent avec elle, et
    les bases antérieures les reçoivent par la même migration douce."""
    try:
        c.execute("""CREATE TABLE IF NOT EXISTS cotis_declarations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            membre_id INTEGER,
            annee_debut INTEGER,
            cible TEXT,
            montant INTEGER DEFAULT 0,
            mois TEXT,
            declare_le TEXT,
            declare_mode TEXT,
            declare_dest TEXT,
            cree_le TEXT,
            autorisation_etat TEXT,
            autorisation_le TEXT,
            autorisation_par TEXT,
            autorisation2_etat TEXT,
            autorisation2_le TEXT,
            autorisation2_par TEXT
        )""")
        safe_migrate("ALTER TABLE cotis_declarations ADD COLUMN "
                     "autorisation2_etat TEXT")
        safe_migrate("ALTER TABLE cotis_declarations ADD COLUMN "
                     "autorisation2_le TEXT")
        safe_migrate("ALTER TABLE cotis_declarations ADD COLUMN "
                     "autorisation2_par TEXT")
    except Exception as e:
        logger.warning(f"_cotis_declarations_table : {e!r}")


def _cotis_declaration_mois_propre(mois):
    """Les mois d'une déclaration mensuelle, propres : des entiers de
    calendrier (1-12) sans doublon, en ordre de l'année pastorale
    (septembre → août) — None si rien de lisible."""
    _trouves = set()
    try:
        for _m in (mois if isinstance(mois, (list, tuple)) else []):
            _mi = int(_m)
            if 1 <= _mi <= 12:
                _trouves.add(_mi)
    except Exception:
        return None
    if not _trouves:
        return None
    _ordre = [9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8]
    return [_m for _m in _ordre if _m in _trouves]


def cotis_declaration_poser(membre_id, annee_debut, cible, montant,
                            mois=None, mode_paiement=None, destination=None):
    """v7.16.6 — LE « RÉGLER » DE LA MENSUELLE OU DE L'ABONNEMENT (la Note
    de la maison : les dues suivent le même mode opératoire) : le membre
    déclare son versement — le mode et le « Reçu par » — depuis « 💰 État
    de mes cotisations ». La déclaration n'écrit PAS le registre réglé :
    elle pose UNE ligne en attente (une seule par membre, année et cible —
    re-déclarer remplace, le membre corrige son geste) et la trésorerie la
    voit dans SA maison « 💰 Versement » pour la CONFIRMER ou la refuser.
    `mois` : les mois de calendrier couverts (mensuelle seulement). Le
    « Reçu par » voyage avec la déclaration : la maison qui le porte est
    celle qui confirme — le registre ne dit réglé que par elle. Retourne
    True si la déclaration a été posée.
    v7.19.0 — LA CHAÎNE COMPLÈTE, la même que pour les lignes : vers le
    diocèse, un membre avec équipe porte les deux portes (autorisation_etat
    « équipe » d'abord, autorisation2_etat « paroisse » armée à l'accord
    de l'équipe) — cotis_autorisation_requise dit la chaîne."""
    _cib = str(cible or "").strip().lower()
    if _cib not in _COTIS_DECL_CIBLES:
        logger.warning(f"cotis_declaration_poser : cible inconnue {_cib!r}")
        return False
    _mode = str(mode_paiement or "").strip().lower()
    if _mode not in ("especes", "wave", "orange_money", "mtn_momo", "autre"):
        logger.warning(f"cotis_declaration_poser : mode inconnu {_mode!r}")
        return False
    _dest = str(destination or "").strip().lower()
    if _dest and _dest not in _COTIS_DEST_CODES:
        logger.warning(f"cotis_declaration_poser : destination inconnue {_dest!r}")
        return False
    _dest = (_dest or None)
    try:
        _montant = max(0, int(montant or 0))
    except Exception:
        _montant = 0
    _mois_txt = None
    if _cib == "mensuelle":
        _mois = _cotis_declaration_mois_propre(mois)
        if not _mois:
            logger.warning("cotis_declaration_poser : aucun mois lisible")
            return False
        _mois_txt = json.dumps(_mois)
    # v7.22.0 — LA PRÉCISION DE LA MAISON (le versant abonnement) : la
    # déclaration d'un montant PARTIEL ne concerne que la trésorerie de
    # l'équipe (ou la maison d'antan, sans « Reçu par »). Vers la
    # paroisse ou le diocèse, l'abonnement se déclare TOTAL — un montant
    # au-dessous du restant se refuse.
    if _cib == "abonnement" and _dest not in (None, "equipe"):
        _solde_g = cotis_solde_membre(int(membre_id), int(annee_debut))
        _restant_g = int(_solde_g.get("restant") or 0)
        if _montant < _restant_g:
            logger.warning(
                "cotis_declaration_poser : déclaration d'abonnement partielle "
                f"refusée hors équipe (dest={_dest!r}, {_montant} < "
                f"{_restant_g})")
            return False
    _maintenant = datetime.now().isoformat(timespec="seconds")
    _cotis_declarations_table()
    with _verrou_db:
        try:
            # v7.19.0 — LA CHAÎNE D'AUTORISATION, la même que pour les
            # lignes : au-delà de la maison du membre, chaque porte que
            # la chaîne demande naît « attente » et bloque la route
            # jusqu'à son geste.
            _aut_etat, _aut2_etat = _membre_autorisations_initiales(
                int(membre_id), _dest)
            _ex = c.execute("""SELECT id FROM cotis_declarations
                               WHERE membre_id=? AND annee_debut=? AND cible=?""",
                            (int(membre_id), int(annee_debut), _cib)).fetchone()
            if _ex:
                c.execute("""UPDATE cotis_declarations
                             SET montant=?, mois=?, declare_le=?, declare_mode=?,
                                 declare_dest=?, autorisation_etat=?,
                                 autorisation_le=NULL, autorisation_par=NULL,
                                 autorisation2_etat=?, autorisation2_le=NULL,
                                 autorisation2_par=NULL
                             WHERE id=?""",
                          (_montant, _mois_txt, _maintenant, _mode, _dest,
                           _aut_etat, _aut2_etat, _ex[0]))
            else:
                c.execute("""INSERT INTO cotis_declarations
                             (membre_id, annee_debut, cible, montant, mois,
                              declare_le, declare_mode, declare_dest, cree_le,
                              autorisation_etat, autorisation2_etat)
                             VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                          (int(membre_id), int(annee_debut), _cib, _montant,
                           _mois_txt, _maintenant, _mode, _dest, _maintenant,
                           _aut_etat, _aut2_etat))
            commit_and_sync()
            return True
        except Exception as e:
            logger.warning(f"cotis_declaration_poser : {e!r}")
            return False


def cotis_declaration_membre(membre_id, annee_debut, cible):
    """v7.16.6 — La déclaration EN ATTENTE du membre pour une cible
    (lecture pure) : dict {id, montant, mois (liste), declare_le,
    declare_mode, declare_dest} ou None si rien n'attend.
    v7.18.0 — l'état de l'autorisation voyage avec elle
    (autorisation_etat, autorisation_le, autorisation_par).
    v7.19.0 — l'état de la SECONDE porte voyage avec elle aussi
    (autorisation2_etat, autorisation2_le, autorisation2_par)."""
    _cib = str(cible or "").strip().lower()
    if _cib not in _COTIS_DECL_CIBLES:
        return None
    try:
        _r = c.execute("""SELECT id, montant, mois, declare_le, declare_mode,
                                 declare_dest, autorisation_etat,
                                 autorisation_le, autorisation_par,
                                 autorisation2_etat, autorisation2_le,
                                 autorisation2_par
                          FROM cotis_declarations
                          WHERE membre_id=? AND annee_debut=? AND cible=?""",
                       (int(membre_id), int(annee_debut), _cib)).fetchone()
    except Exception as e:
        logger.warning(f"cotis_declaration_membre : {e!r}")
        return None
    if not _r:
        return None
    try:
        _mois = json.loads(_r[2]) if _r[2] else []
    except Exception:
        _mois = []
    return {"id": _r[0], "montant": int(_r[1] or 0), "mois": _mois or [],
            "declare_le": _r[3], "declare_mode": _r[4],
            "declare_dest": _r[5], "autorisation_etat": _r[6],
            "autorisation_le": _r[7], "autorisation_par": _r[8],
            "autorisation2_etat": _r[9], "autorisation2_le": _r[10],
            "autorisation2_par": _r[11]}


def cotis_declaration_retirer(declaration_id):
    """v7.16.6 — La déclaration s'efface : le membre retire (« ✖ Retirer »)
    ou la trésorerie refuse (✖ dans sa maison) — la ligne en attente
    quitte la table et le dû reprend son « ⏳ à régler » paisible. Une
    déclaration déjà confirmée n'existe plus (le règlement l'a effacée).
    Retourne True si une déclaration a été effacée."""
    _cotis_declarations_table()
    with _verrou_db:
        try:
            c.execute("DELETE FROM cotis_declarations WHERE id=?",
                      (int(declaration_id),))
            commit_and_sync()
            return True
        except Exception as e:
            logger.warning(f"cotis_declaration_retirer : {e!r}")
            return False


# v7.18.0 → v7.19.0 — LES GESTES DE LA CHAÎNE pour la mensuelle et
# l'abonnement (les additifs des trésoreries) — jumeaux de ceux des
# lignes : l'accord du responsable d'équipe ouvre la route (et arme la
# porte paroissiale vers le diocèse), l'accord du responsable paroissial
# la termine ; le refus efface la déclaration (le dû reprend son « ⏳ à
# régler »).
def cotis_declaration_autorisation_accorder(declaration_id, accorde_par=None):
    """v7.19.0 — L'ACCORD DU RESPONSABLE D'ÉQUIPE (la PREMIÈRE porte) sur
    la déclaration d'une mensuelle ou d'un abonnement : `autorisation_etat`
    passe à « accordee » (instant et signature). Vers le DIOCÈSE par un
    membre qui a une paroisse, la SECONDE porte s'arme aussitôt
    (`autorisation2_etat` → « attente ») — la déclaration remonte au
    responsable paroissial. Retourne True si l'accord a été posé."""
    _cotis_declarations_table()
    with _verrou_db:
        try:
            c.execute("""UPDATE cotis_declarations
                         SET autorisation_etat='accordee', autorisation_le=?,
                             autorisation_par=?
                         WHERE id=? AND declare_le IS NOT NULL
                               AND autorisation_etat='attente'""",
                      (datetime.now().isoformat(timespec="seconds"),
                       (str(accorde_par) if accorde_par else None),
                       int(declaration_id)))
            _apres = c.execute(
                "SELECT autorisation_etat FROM cotis_declarations "
                "WHERE id=?", (int(declaration_id),)).fetchone()
            if not _apres or _apres[0] != "accordee":
                return False
            # v7.19.0 — LA CHAÎNE : vers le diocèse, la porte du
            # responsable paroissial s'arme aussitôt.
            c.execute("""UPDATE cotis_declarations
                         SET autorisation2_etat='attente'
                         WHERE id=? AND declare_le IS NOT NULL
                               AND declare_dest='diocese'
                               AND autorisation_etat='accordee'
                               AND autorisation2_etat IS NULL""",
                      (int(declaration_id),))
            commit_and_sync()
            return True
        except Exception as e:
            logger.warning(f"cotis_declaration_autorisation_accorder : {e!r}")
            return False


def cotis_declaration_autorisation_paroisse_accorder(declaration_id,
                                                     accorde_par=None):
    """v7.19.0 — L'ACCORD DU RESPONSABLE PAROISSIAL (la DERNIÈRE porte) sur
    la déclaration d'une mensuelle ou d'un abonnement adressée au diocèse :
    pour un membre AVEC équipe, `autorisation2_etat` (« attente » armé par
    l'accord de l'équipe) passe à « accordee » ; pour un membre SANS équipe,
    `autorisation_etat` passe à « accordee » directement (la règle d'antan).
    La déclaration parvient alors à la caisse du diocèse. Retourne True si
    l'accord a été posé."""
    _cotis_declarations_table()
    with _verrou_db:
        try:
            _r = c.execute("""SELECT m.equipe_id
                              FROM cotis_declarations d
                              JOIN membres m ON d.membre_id=m.id
                              WHERE d.id=? AND d.declare_le IS NOT NULL""",
                           (int(declaration_id),)).fetchone()
            if not _r:
                return False
            _col = ("autorisation2_etat"
                    if (_r[0] is not None and int(_r[0]) > 0)
                    else "autorisation_etat")
            _col_le = ("autorisation2_le" if _col == "autorisation2_etat"
                       else "autorisation_le")
            _col_par = ("autorisation2_par" if _col == "autorisation2_etat"
                        else "autorisation_par")
            c.execute(f"""UPDATE cotis_declarations
                          SET {_col}='accordee', {_col_le}=?,
                              {_col_par}=?
                          WHERE id=? AND declare_le IS NOT NULL
                                AND {_col}='attente'""",
                      (datetime.now().isoformat(timespec="seconds"),
                       (str(accorde_par) if accorde_par else None),
                       int(declaration_id)))
            _apres = c.execute(
                f"SELECT {_col} FROM cotis_declarations "
                "WHERE id=?", (int(declaration_id),)).fetchone()
            commit_and_sync()
            return bool(_apres and _apres[0] == "accordee")
        except Exception as e:
            logger.warning(
                f"cotis_declaration_autorisation_paroisse_accorder : {e!r}")
            return False


def cotis_declaration_autorisation_refuser(declaration_id):
    """Le refus du responsable paroissial : la déclaration s'efface
    (jumelle de cotis_declaration_retirer) — le dû reprend son « ⏳ à
    régler » et le membre peut déclarer à nouveau. Retourne True si le
    refus a été posé."""
    return cotis_declaration_retirer(declaration_id)


def cotis_declaration_autorisations_attente(niveau, equipe_id=None,
                                            paroisse_id=None, annee_debut=None):
    """v7.18.0 → v7.19.0 — LES DÉCLARATIONS DE LA MENSUELLE ET DE
    L'ABONNEMENT QUI ATTENDENT UN ✋ DE LA CHAÎNE (lecture pure) — la part
    du bloc « ✋ Autorisations demandées » qui porte ces deux dus :
      · niveau « equipe »  → déclarées à la trésorerie de la PAROISSE
        (règle 1) OU du DIOCÈSE (règle 2, première porte) par les membres
        de l'équipe, autorisation d'équipe en attente ;
      · niveau « paroisse » → déclarées à la trésorerie du DIOCÈSE par les
        membres de la paroisse qui attendent SON ✋ : la seconde porte
        armée (l'équipe a déjà accordé) ou la seule porte d'un membre
        sans équipe.
    Chaque entrée : (id, membre_id, annee_debut, cible, montant,
    mois [liste], declare_le, declare_mode, declare_dest, nom, prenom,
    matloc, equipe, paroisse_id, paroisse, autorisation2_etat) — le 16ᵉ
    champ dit si la porte paroissiale est armée."""
    _n = str(niveau or "").strip().lower()
    if _n not in ("equipe", "paroisse"):
        return []
    if _n == "equipe":
        _clause_dest = "d.declare_dest IN ('paroisse','diocese')"
        _clause_att = "d.autorisation_etat='attente'"
    else:
        _clause_dest = "d.declare_dest='diocese'"
        _clause_att = ("((m.equipe_id IS NOT NULL AND d.autorisation_etat="
                       "'accordee' AND d.autorisation2_etat='attente') "
                       "OR (m.equipe_id IS NULL AND d.autorisation_etat="
                       "'attente'))")
    _sql = f"""SELECT d.id, d.membre_id, d.annee_debut, d.cible, d.montant,
                     d.mois, d.declare_le, d.declare_mode, d.declare_dest,
                     m.nom, m.prenom, m.matloc, e.nom_equipe, p.id, p.nom,
                     d.autorisation2_etat
              FROM cotis_declarations d
              JOIN membres m ON d.membre_id=m.id
              LEFT JOIN equipes e ON m.equipe_id=e.id
              LEFT JOIN paroisses p ON m.paroisse_id=p.id
              WHERE m.statut='actif' AND d.declare_le IS NOT NULL
                    AND {_clause_dest} AND {_clause_att}"""
    _args = []
    if _n == "equipe" and equipe_id:
        _sql += " AND m.equipe_id=?"
        _args.append(int(equipe_id))
    if _n == "paroisse" and paroisse_id:
        _sql += " AND m.paroisse_id=?"
        _args.append(int(paroisse_id))
    if annee_debut:
        _sql += " AND d.annee_debut=?"
        _args.append(int(annee_debut))
    _sql += " ORDER BY d.declare_le DESC"
    _res = []
    try:
        _cotis_declarations_table()
        for _r in c.execute(_sql, _args).fetchall():
            try:
                _mois = json.loads(_r[5]) if _r[5] else []
            except Exception:
                _mois = []
            _res.append((_r[0], _r[1], _r[2], _r[3], int(_r[4] or 0),
                         _mois or [], _r[6], _r[7], _r[8], _r[9], _r[10],
                         _r[11], _r[12], _r[13], _r[14], _r[15]))
        return _res
    except Exception as e:
        logger.warning(f"cotis_declaration_autorisations_attente : {e!r}")
        return []


def cotis_declarations_attente(dest="equipe", paroisse_id=None,
                               annee_debut=None, equipe_id=None):
    """v7.16.6 — LES DÉCLARATIONS QUI ATTENDENT UNE MAISON (lecture pure) :
    les déclarations de la mensuelle et de l'abonnement adressées à la
    trésorerie `dest` (« équipe » par défaut — les d'antan n'avaient pas
    de « Reçu par » et viennent chez elle), bornées à la paroisse si
    `paroisse_id` est donné (la maison de la paroisse), à l'équipe si
    `equipe_id` est donné (v7.17.0 — le regard du responsable d'équipe)
    et à l'année pastorale si `annee_debut` est donné (None = toutes).
    Chaque entrée :
    (id, membre_id, annee_debut, cible, montant, mois [liste], declare_le,
    declare_mode, declare_dest, nom, prenom, matloc, equipe, paroisse_id,
    paroisse).
    v7.18.0 — LE BLOCAGE RÉEL : celles qui attendent encore l'accord du
    responsable direct (`autorisation_etat`='attente') ne parviennent PAS
    ici — la maison qui reçoit ne les voit qu'après son geste (ou d'antan,
    état NULL, arrivées comme avant).
    v7.19.0 — LA CHAÎNE ENTIERE : celles qui attendent encore un ✋ sur
    n'importe quelle porte (`autorisation_etat` ou `autorisation2_etat`
    = 'attente') ne parviennent pas ici — la maison qui reçoit ne les voit
    qu'après la chaîne complète."""
    _d = str(dest or "equipe").strip().lower()
    _clause_dest = ("(d.declare_dest IS NULL OR d.declare_dest='equipe')"
                    if _d == "equipe" else "d.declare_dest=?")
    _args = [] if _d == "equipe" else [_d]
    _sql = f"""SELECT d.id, d.membre_id, d.annee_debut, d.cible, d.montant,
                      d.mois, d.declare_le, d.declare_mode, d.declare_dest,
                      m.nom, m.prenom, m.matloc, e.nom_equipe, p.id, p.nom
               FROM cotis_declarations d
               JOIN membres m ON d.membre_id=m.id
               LEFT JOIN equipes e ON m.equipe_id=e.id
               LEFT JOIN paroisses p ON m.paroisse_id=p.id
               WHERE m.statut='actif' AND {_clause_dest}
                     AND COALESCE(d.autorisation_etat,'')!='attente'
                     AND COALESCE(d.autorisation2_etat,'')!='attente'"""
    if paroisse_id:
        _sql += " AND m.paroisse_id=?"
        _args.append(int(paroisse_id))
    if equipe_id:
        # v7.17.0 — le regard du responsable d'équipe : ses membres seuls
        _sql += " AND m.equipe_id=?"
        _args.append(int(equipe_id))
    if annee_debut:
        _sql += " AND d.annee_debut=?"
        _args.append(int(annee_debut))
    _sql += " ORDER BY d.declare_le DESC"
    _res = []
    try:
        _cotis_declarations_table()
        for _r in c.execute(_sql, _args).fetchall():
            try:
                _mois = json.loads(_r[5]) if _r[5] else []
            except Exception:
                _mois = []
            _res.append((_r[0], _r[1], _r[2], _r[3], int(_r[4] or 0),
                         _mois or [], _r[6], _r[7], _r[8], _r[9], _r[10],
                         _r[11], _r[12], _r[13], _r[14]))
        return _res
    except Exception as e:
        logger.warning(f"cotis_declarations_attente : {e!r}")
        return []


def cotis_declaration_confirmer_mensuelle(declaration_id, mois,
                                          mode_paiement, destination=None,
                                          regle_par=None):
    """v7.16.6 — LA CONFIRMATION D'UNE DÉCLARATION MENSUELLE (le geste de
    la trésorerie dans sa maison) : la déclaration devient des lignes
    réglées du registre — UNE PAR MOIS choisi, datée dans son mois (le 1ᵉʳ
    du mois ; le mois courant porte la date du jour) pour que la grille
    des 12 mois vende chaque mois déclaré — avec le mode, le « Reçu par »
    et la signature de la trésorerie. Les mois DÉJÀ couverts par un
    versement mensuel réglé (la trésorière l'a noté entre-temps) ne se
    posent pas une seconde fois. La déclaration s'efface : le registre ne
    dit réglé que par la trésorerie. Retourne le nombre de lignes posées
    (0 si la déclaration n'a pas pu être confirmée)."""
    _mode = str(mode_paiement or "").strip().lower()
    if _mode not in ("especes", "wave", "orange_money", "mtn_momo", "autre"):
        logger.warning(f"cotis_declaration_confirmer_mensuelle : mode inconnu {_mode!r}")
        return 0
    _dest = str(destination or "").strip().lower()
    if _dest and _dest not in _COTIS_DEST_CODES:
        logger.warning(f"cotis_declaration_confirmer_mensuelle : destination inconnue {_dest!r}")
        return 0
    _dest = (_dest or None)
    _mois = _cotis_declaration_mois_propre(mois)
    if not _mois:
        logger.warning("cotis_declaration_confirmer_mensuelle : aucun mois")
        return 0
    _cotis_declarations_table()
    with _verrou_db:
        try:
            _d = c.execute("""SELECT membre_id, annee_debut, montant
                              FROM cotis_declarations WHERE id=?""",
                           (int(declaration_id),)).fetchone()
            if not _d:
                logger.warning("cotis_declaration_confirmer_mensuelle : "
                               "déclaration introuvable")
                return 0
            _mid, _annee, _montant_decl = int(_d[0]), int(_d[1]), int(_d[2] or 0)
            _tarif = cotis_div_montant_suggere("mensuelle")
            _par_ligne = (_tarif if _tarif > 0
                          else max(1, _montant_decl // len(_mois)))
            # Les mois déjà vendus (réglés) ne se posent pas deux fois.
            _grille = cotis_div_etat(_mid, _annee)["mois"]
            _maintenant = datetime.now().isoformat(timespec="seconds")
            _poses = 0
            for _m in _mois:
                if int(_grille.get(_m, 0)) > 0:
                    continue   # déjà réglé par la trésorière entre-temps
                _an_mois = _annee if _m >= 9 else _annee + 1
                if (_an_mois == date.today().year
                        and _m == date.today().month):
                    _dv = date.today().isoformat()
                else:
                    _dv = date(_an_mois, _m, 1).isoformat()
                c.execute("""INSERT INTO cotisations_diverses
                             (membre_id, annee_debut, type_cotisation, montant,
                              date_versement, mode_paiement, enregistre_par,
                              origine, precision, regle_le, destination,
                              cree_le, type_expedition, echeance,
                              declare_le, declare_mode, declare_dest)
                             VALUES (?,?,?,?,?,?,?,?,
                                     'confirmation de la déclaration du membre',
                                     ?,?,?,NULL,NULL,NULL,NULL,NULL)""",
                          (_mid, _annee, "mensuelle", _par_ligne, _dv, _mode,
                           regle_par, "declaration_membre", _maintenant,
                           _dest, _maintenant))
                _poses += 1
            c.execute("DELETE FROM cotis_declarations WHERE id=?",
                      (int(declaration_id),))
            commit_and_sync()
            return _poses
        except Exception as e:
            logger.warning(f"cotis_declaration_confirmer_mensuelle : {e!r}")
            return 0


def cotis_declaration_confirmer_abonnement(declaration_id, montant,
                                           mode_paiement, destination=None,
                                           regle_par=None):
    """v7.16.6 — LA CONFIRMATION D'UNE DÉCLARATION D'ABONNEMENT (le geste
    de la trésorerie dans sa maison) : le paiement d'abonnement se note
    par le même chemin que la caisse (cotis_enregistrer_paiement) — le
    reçu reçoit son numéro À CE MOMENT-LÀ, avec le mode, le « Reçu par »
    et la signature de la trésorerie — et la déclaration s'efface. Le
    montant reste ajustable au geste (la trésorerie vérifie). Retourne
    (id, numero_recu) ou None si le geste n'a pas pu être posé."""
    _mode = str(mode_paiement or "").strip().lower()
    if _mode not in ("especes", "wave", "orange_money", "mtn_momo", "autre"):
        logger.warning(f"cotis_declaration_confirmer_abonnement : mode inconnu {_mode!r}")
        return None
    _dest = str(destination or "").strip().lower()
    if _dest and _dest not in _COTIS_DEST_CODES:
        logger.warning(f"cotis_declaration_confirmer_abonnement : destination inconnue {_dest!r}")
        return None
    _dest = (_dest or None)
    try:
        _montant = max(0, int(montant or 0))
    except Exception:
        _montant = 0
    if _montant <= 0:
        logger.warning("cotis_declaration_confirmer_abonnement : montant vide")
        return None
    _cotis_declarations_table()
    try:
        _d = c.execute("""SELECT membre_id, annee_debut
                          FROM cotis_declarations WHERE id=?""",
                       (int(declaration_id),)).fetchone()
        if not _d:
            logger.warning("cotis_declaration_confirmer_abonnement : "
                           "déclaration introuvable")
            return None
        _mid, _annee = int(_d[0]), int(_d[1])
        _nature = cotis_nature_membre(_mid, _annee)
        _res = cotis_enregistrer_paiement(
            _mid, _annee, _montant, type_abonnement=_nature,
            mode_paiement=_mode, enregistre_par=regle_par,
            origine="declaration_membre", destination=_dest)
        with _verrou_db:
            c.execute("DELETE FROM cotis_declarations WHERE id=?",
                      (int(declaration_id),))
            commit_and_sync()
        return _res
    except Exception as e:
        logger.warning(f"cotis_declaration_confirmer_abonnement : {e!r}")
        return None


def cotis_div_declarations_maison(dest, paroisse_id=None, annee_debut=None):
    """v7.16.6 — LES DÉCLARATIONS DE LIGNES QUI ATTENDENT UNE MAISON
    (lecture pure) : les lignes du registre que des membres ont DÉCLARÉES
    à la trésorerie `dest` (le « Reçu par » de leur déclaration) et pas
    encore confirmées — la maison qui porte ce « Reçu par » est celle qui
    confirme, le registre ne dit réglé que par elle. Bornée à la paroisse
    si `paroisse_id` est donné (la maison de la paroisse) et à l'année si
    `annee_debut` est donné. Chaque entrée : (id, montant, type_cotisation,
    date_versement, precision, declare_le, declare_mode, declare_dest,
    nom, prenom, matloc, equipe, paroisse). Les « à choix » éteintes ne
    s'affichent plus (minuit après leur échéance passé).
    v7.18.0 — LE BLOCAGE RÉEL : celles qui attendent encore l'accord du
    responsable direct (`autorisation_etat`='attente') ne parviennent PAS
    ici — la maison qui reçoit ne les voit qu'après son geste (ou
    d'antan, état NULL, arrivées comme avant).
    v7.19.0 — LA CHAÎNE ENTIERE : celles qui attendent encore un ✋ sur
    n'importe quelle porte (`autorisation_etat` ou `autorisation2_etat`
    = 'attente') ne parviennent pas ici.
    v7.22.0 — LE MONTANT DÉCLARÉ voyage avec la ligne (declare_montant,
    14ᵉ champ — None d'antan ; les déclarations vers la paroisse ou le
    diocèse sont totales, le champ répète le restant)."""
    _d = str(dest or "").strip().lower()
    if _d not in _COTIS_DEST_CODES:
        return []
    _args = [_d]
    _sql = f"""SELECT d.id, d.montant, d.type_cotisation, d.date_versement,
                      d.precision, d.declare_le, d.declare_mode,
                      d.declare_dest, m.nom, m.prenom, m.matloc,
                      e.nom_equipe, p.nom, d.declare_montant
               FROM cotisations_diverses d
               JOIN membres m ON d.membre_id=m.id
               LEFT JOIN equipes e ON m.equipe_id=e.id
               LEFT JOIN paroisses p ON m.paroisse_id=p.id
               WHERE m.statut='actif' AND d.regle_le IS NULL
                     AND d.declare_le IS NOT NULL AND d.declare_dest=?
                     AND COALESCE(d.autorisation_etat,'')!='attente'
                     AND COALESCE(d.autorisation2_etat,'')!='attente'
                     AND {COTIS_DIV_CHOIX_VIVANT_SQL}"""
    if paroisse_id:
        _sql += " AND m.paroisse_id=?"
        _args.append(int(paroisse_id))
    if annee_debut:
        _sql += " AND d.annee_debut=?"
        _args.append(int(annee_debut))
    _sql += " ORDER BY d.declare_le DESC, d.date_versement DESC"
    try:
        _cotis_div_partiel_table()
        return c.execute(_sql, _args).fetchall()
    except Exception as e:
        logger.warning(f"cotis_div_declarations_maison : {e!r}")
        return []


def cotis_div_supprimer_groupe_membres(membres_ids, annee_debut,
                                       type_cotisation, montant,
                                       date_versement, precision=None,
                                       enregistre_par=None, cree_le=None,
                                       type_expedition=None, echeance=None):
    """v7.16.6 — RETIRER UNE EXPÉDITION AU-DELÀ DE L'ÉQUIPE (jumeau de
    cotis_div_supprimer_groupe, pour les caisses de la paroisse et du
    diocèse) : l'expédition est retrouvée au mot près — même catégorie,
    même montant, même date, même précision, même signature, même instant
    de pose, même type et même échéance — mais bornée à la LISTE DE
    MEMBRES donnée (les actifs de la paroisse, ceux des paroisses du
    diocèse). Les NULL se comparent avec IS ; comptées avant le geste,
    puis retirées d'un seul DELETE. Retourne le nombre de lignes
    retirées (0 si rien ne correspond)."""
    try:
        _montant = int(montant or 0)
    except Exception:
        _montant = 0
    _d = date_versement
    if hasattr(_d, "isoformat"):
        _d = _d.isoformat()
    _d = str(_d) if _d else None
    _texp = str(type_expedition or "").strip().lower() or None
    if _texp == "obligatoire":
        _texp = None
    _ech = cotis_div_echeance_propre(echeance)
    try:
        _ids = sorted({int(_m) for _m in (membres_ids or [])
                       if _m is not None and int(_m) > 0})
    except Exception:
        logger.warning("cotis_div_supprimer_groupe_membres : ids illisibles")
        return 0
    if not _ids:
        return 0
    # v7.16.6 — LES GRANDES MAISONS : le retrait se fait par tranches de
    # 400 identifiants (la limite de variables de SQLite ne doit jamais
    # bloquer le retrait d'une expédition diocésaine) — chaque tranche
    # est comptée puis retirée, le total reste vrai.
    _where_t = """WHERE membre_id IN ({PH})
                     AND annee_debut=? AND type_cotisation=? AND montant=?
                     AND date_versement IS ? AND precision IS ?
                     AND enregistre_par IS ? AND cree_le IS ?
                     AND type_expedition IS ? AND echeance IS ?"""
    _queue_args = [int(annee_debut),
                   str(type_cotisation).strip().lower(), _montant, _d,
                   (str(precision) if precision else None),
                   (str(enregistre_par) if enregistre_par else None),
                   (str(cree_le) if cree_le else None),
                   _texp, _ech]
    _total_n = 0
    with _verrou_db:
        try:
            for _i in range(0, len(_ids), 400):
                _tranche = _ids[_i:_i + 400]
                _ph_m = ','.join('?' * len(_tranche))
                _args_m = _tranche + _queue_args
                _avant = c.execute(
                    "SELECT COUNT(*) FROM cotisations_diverses "
                    + _where_t.replace("{PH}", _ph_m), _args_m).fetchone()
                _n = int(_avant[0] or 0) if _avant else 0
                if _n > 0:
                    c.execute("DELETE FROM cotisations_diverses "
                              + _where_t.replace("{PH}", _ph_m), _args_m)
                    _total_n += _n
            if _total_n > 0:
                commit_and_sync()
            return _total_n
        except Exception as e:
            logger.warning(f"cotis_div_supprimer_groupe_membres : {e!r}")
            return _total_n


def cotis_div_lignes(membre_id, annee_debut, type_cotisation=None):
    """LECTURE PURE — les lignes du registre d'un membre pour l'année
    pastorale (toutes, ou d'un seul type), du plus récent au plus ancien.
    (id, type_cotisation, montant, date_versement, mode_paiement,
    enregistre_par, origine, precision, regle_le, destination,
    type_expedition, echeance, declare_le, declare_mode, declare_dest,
    autorisation_etat, autorisation2_etat, montant_verse, declare_montant)
    — v7.16.0 : la précision (le nom libre de la cotisation) voyage avec
    chaque ligne, None si absente. v7.16.1 : `regle_le` (None = ⏳ à
    régler) en 9ᵉ champ. v7.16.4 : `destination` (None = les lignes
    d'antan) en 10ᵉ champ. v7.16.5 : le type d'expédition (NULL =
    obligatoire), l'échéance des « à choix », puis la déclaration du
    membre (instant, mode, « Reçu par ») en 11ᵉ à 15ᵉ champs.
    v7.18.0 : l'état de l'autorisation (« attente », « accordee » ou
    None) en 16ᵉ champ — le membre le relit dans son état.
    v7.19.0 : l'état de la SECONDE porte (la chaîne vers le diocèse) en
    17ᵉ champ — None tant que l'équipe n'a pas accordé.
    v7.22.0 : le total VERSÉ de la ligne (colonne douce montant_verse,
    18ᵉ champ — 0 d'antan) et le montant DÉCLARÉ du membre
    (declare_montant, 19ᵉ champ, None si rien ne attend) — le versement
    partiel de la maison."""
    _cotis_div_partiel_table()
    _sql = """SELECT id, type_cotisation, montant, date_versement,
                     mode_paiement, enregistre_par, origine, precision,
                     regle_le, destination, type_expedition, echeance,
                     declare_le, declare_mode, declare_dest,
                     autorisation_etat, autorisation2_etat,
                     COALESCE(montant_verse, 0), declare_montant
              FROM cotisations_diverses
              WHERE membre_id=? AND annee_debut=?"""
    _args = [membre_id, annee_debut]
    if type_cotisation:
        _sql += " AND type_cotisation=?"
        _args.append(str(type_cotisation).strip().lower())
    _sql += " ORDER BY date_versement DESC, id DESC"
    try:
        return c.execute(_sql, _args).fetchall()
    except Exception as e:
        logger.warning(f"cotis_div_lignes : {e!r}")
        return []


def cotis_div_etat(membre_id, annee_debut):
    """LECTURE PURE — L'ÉTAT DU REGISTRE d'un membre pour l'année
    pastorale, tel que « 💰 État de mes cotisations » le relit :
    `lignes`  — toutes les lignes (cotis_div_lignes) ;
    `totaux`  — {type: total FCFA} pour les quatre types (toutes lignes) ;
    `total`   — le total de l'année, tous types confondus (tout le
                registre) ;
    `total_regle`   — la somme des lignes RÉGLÉES (v7.16.1) : le vrai
                « déjà versé » — v7.22.0 : les versements confirmés des
                lignes partiellement payées comptent aussi ;
    `total_a_regler` — la somme des RESTANTS des lignes « ⏳ à régler »
                (relances en attente, v7.16.1 ; v7.22.0 : une ligne
                partiellement versée ne pèse que de son restant) ;
    `mois`    — la grille de la MENSUELLE : {mois calendaire 1-12 : total
                VERSÉ (réglé) ce mois}. Les mois se lisent dans la date de
                la ligne (le diocèse l'a dit ainsi : pas de mois porté par
                la ligne) ; seuls les versements tombés DANS la fenêtre de
                l'année pastorale (1er sept. N → 31 août N+1) comptent.
                v7.16.1 : seules les lignes RÉGLÉES soldent un mois — la
                relance mensuelle expédiée mais pas encore versée ne
                coche pas. v7.22.0 : une ligne mensuelle avec un
                versement partiel confirmé (montant_verse > 0) soldes
                son mois aussi — un versement noté est un mois noté."""
    _etat = {"lignes": [], "totaux": {}, "total": 0, "mois": {},
             "total_regle": 0, "total_a_regler": 0}
    try:
        _lignes = cotis_div_lignes(membre_id, annee_debut)
        _etat["lignes"] = _lignes
        for _code, _lbl in COTIS_DIV_TYPES:
            _etat["totaux"][_code] = 0
        _d_debut = date(int(annee_debut), 9, 1)
        _d_fin = date(int(annee_debut) + 1, 8, 31)
        for _l in _lignes:
            _code = _l[1]
            _montant = int(_l[2] or 0)
            _verse = int(_l[17] or 0) if len(_l) > 17 else 0
            _est_regle = bool(_l[8]) if len(_l) > 8 else False
            # v7.22.0 — LE RESTANT parle : une ligne partiellement versée
            # pèse de son restant dans l'« à régler », et ce qui est déjà
            # confirmé rejoint le « réglé ».
            if _est_regle:
                _etat["total_regle"] += _montant
            else:
                _etat["total_regle"] += min(_verse, _montant)
                _etat["total_a_regler"] += max(0, _montant - _verse)
            if _code in _etat["totaux"]:
                _etat["totaux"][_code] += _montant
            _etat["total"] += _montant
            if _code == "mensuelle" and _l[3] and (_est_regle or _verse > 0):
                try:
                    _dv = date.fromisoformat(str(_l[3])[:10])
                    if _d_debut <= _dv <= _d_fin:
                        _mois = _dv.month
                        _etat["mois"][_mois] = (_etat["mois"].get(_mois, 0)
                                                + (_montant if _est_regle
                                                   else max(1, _verse)))
                except Exception:
                    pass
        return _etat
    except Exception as e:
        logger.warning(f"cotis_div_etat : {e!r}")
        return _etat


def cotis_div_total_du(membre_id, annee_debut):
    """v7.16.0 — CE QUI RESTE DÛ À CE JOUR (lecture pure) : la dette du
    membre pour l'année pastorale, telle que « 💰 État de mes cotisations »
    la porte — le « Total dû à ce jour » remplace le total de l'année, et
    l'abonnement en fait partie (demande du diocèse).
    — L'ABONNEMENT (ou le réabonnement) : s'il n'est pas réglé (aucune
      ligne payée dans `abonnements` pour l'année), il est dû au montant
      réglé pour CE membre (mention « NOUVEAU » → abonnement, sinon
      réabonnement ; adulte/jeune selon le nom de l'équipe). Réglé : 0.
    — LA MENSUELLE : chaque mois ÉCOULÉ de la fenêtre pastorale (sept. N
      → août N+1) sans aucun versement mensuel noté compte le tarif
      mensuel réglé dans « 💼 Caisse du diocèse » (0 = saisie libre →
      rien n'est dû de ce chef). Un mois où un versement mensuel est
      noté est un mois soldé — la grille et le total dû disent la même
      chose ; dès que la responsable note le versement (expédition du
      registre ou paiement d'abonnement), la dette baisse d'autant.
    Retourne un dict :
    {mensuelle, abonnement, autres, total, tarif_mensuel, mois_dus (labels
    des mois écoulés non versés), mois_ecoules, abonnement_paye,
    abonnement_nature, abonnement_attendu, abonnement_recu (dict ou
    None), abonnement_echeance, abonnement_verse, abonnement_restant}
    v7.16.1 — LES AUTRES CATÉGORIES (spéciale, évènementielle,
    extraordinaire) entrent dans la dette : chaque ligne « ⏳ à régler »
    posée dans la fenêtre pastorale est une relance qui attend son
    versement (« il y a une contribution de 3 000 FCFA pour l'Épiphanie »)
    — réglée, elle quitte la dette. Les lignes mensuelles à régler ne sont
    PAS comptées ici (elles vivent déjà dans le calcul par mois écoulés —
    jamais deux fois la même dette).
    v7.21.6 — L'ABONNEMENT PARTIEL RESTE DÛ DE SON RESTANT : la ligne
    `abonnements` qui porte un versement partiel (montant <
    montant_attendu) garde son membre en dette du restant — le solde se
    lit par cotis_solde_membre (l'attendu gelé répond d'abord),
    abonnement_paye ne dit VRAI qu'au versement complet, et
    abonnement_verse / abonnement_restant portent la vérité du registre.
    v7.22.0 — LES LIGNES PARTIELLEMENT VERSÉES ne pèsent plus que de leur
    restant (le versement partiel de la maison) : une ligne avec un
    montant_verse confirmé doit le restant seul."""
    _mois_lbls = {1: "Janv.", 2: "Févr.", 3: "Mars", 4: "Avr.", 5: "Mai",
                  6: "Juin", 7: "Juil.", 8: "Août", 9: "Sept.", 10: "Oct.",
                  11: "Nov.", 12: "Déc."}
    _res = {"mensuelle": 0, "abonnement": 0, "autres": 0, "total": 0,
            "tarif_mensuel": 0,
            "mois_dus": [], "mois_ecoules": 0, "abonnement_paye": False,
            "abonnement_nature": "reabonnement", "abonnement_attendu": 0,
            "abonnement_recu": None, "abonnement_echeance": "",
            "abonnement_verse": 0, "abonnement_restant": 0}
    try:
        _annee = int(annee_debut)
        # Les mois ÉCOULÉS de la fenêtre pastorale, jusqu'à aujourd'hui
        # inclus — avant septembre, la fenêtre n'a pas encore ouvert.
        _auj = date.today()
        if _auj >= date(_annee, 9, 1):
            _res["mois_ecoules"] = max(0, min(
                12, (_auj.year - _annee) * 12 + _auj.month - 9 + 1))

        # La mensuelle : le tarif réglé dans « 💼 Caisse du diocèse »
        # (0 = saisie libre, rien n'est dû de ce chef), multiplié par les
        # mois écoulés qu'aucun versement mensuel ne couvre.
        _tarif = cotis_div_montant_suggere("mensuelle")
        _res["tarif_mensuel"] = _tarif
        if _tarif > 0 and _res["mois_ecoules"] > 0:
            _grille = cotis_div_etat(membre_id, _annee)["mois"]
            for _mois in (9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8)[:_res["mois_ecoules"]]:
                if int(_grille.get(_mois, 0)) <= 0:
                    _res["mensuelle"] += _tarif
                    _res["mois_dus"].append(_mois_lbls.get(_mois, str(_mois)))

        # L'abonnement : réglé pour cette année → 0 ; sinon dû au montant
        # réglé pour CE membre (nature « NOUVEAU » → abonnement, sinon
        # réabonnement ; adulte/jeune selon l'équipe).
        # v7.21.6 → v7.22.0 — LE SOLDE PARLE : la ligne `abonnements` qui
        # existe porte son versement partiel — l'attendu gelé, ce qui est
        # déjà versé, le restant — et abonnement_paye ne dit VRAI qu'au
        # versement complet (cotis_solde_membre lit le tout).
        _nat = cotis_nature_membre(membre_id, _annee)
        try:
            _r = c.execute("""SELECT numero_recu, montant, type_abonnement,
                                     date_paiement, mode_paiement, origine,
                                     enregistre_par, destination, cree_le
                              FROM abonnements
                              WHERE membre_id=? AND annee_debut=?
                                    AND statut='paye'""",
                           (membre_id, _annee)).fetchone()
            if _r:
                _res["abonnement_recu"] = {
                    "numero": _r[0], "montant": int(_r[1] or 0),
                    "type": _r[2] or _nat, "date": _r[3], "mode": _r[4],
                    "origine": _r[5], "par": _r[6], "destination": _r[7],
                    "cree_le": _r[8]}
        except Exception as e:
            logger.warning(f"cotis_div_total_du (reçu) : {e!r}")
        _solde_abo = cotis_solde_membre(membre_id, _annee, _nat)
        if _solde_abo["a_ligne"]:
            _res["abonnement_verse"] = _solde_abo["verse"]
            _res["abonnement_restant"] = _solde_abo["restant"]
            _res["abonnement_attendu"] = _solde_abo["attendu"]
            _res["abonnement"] = _solde_abo["restant"]
            _res["abonnement_paye"] = bool(_solde_abo["complet"])
            if _res["abonnement_recu"]:
                _nat = _res["abonnement_recu"]["type"] or _nat
        else:
            _res["abonnement_attendu"] = int(
                cotis_montant_suggere(membre_id, _nat)[0])
            _res["abonnement"] = _res["abonnement_attendu"]
            _res["abonnement_restant"] = _res["abonnement"]
        _res["abonnement_nature"] = _nat
        _res["abonnement_echeance"] = str(cotis_echeance_nature(_nat))

        # v7.16.1 — LES AUTRES CATÉGORIES À RÉGLER : les lignes (spéciale,
        # évènementielle, extraordinaire) posées dans la fenêtre pastorale
        # et pas encore réglées (`regle_le` NULL). Lecture d'un seul SELECT.
        # v7.16.5 — les « à choix » éteintes (minuit après leur échéance
        # passé) ne doivent plus rien : elles quittent la dette comme elles
        # quittent l'état du membre — seul, sans un geste.
        # v7.22.0 — LE VERSEMENT PARTIEL DE LA MAISON : une ligne
        # partiellement versée (montant_verse confirmé par la trésorerie)
        # ne pèse plus que de son RESTANT — la dette dit la vérité du
        # registre, geste par geste.
        try:
            _autres = c.execute(f"""SELECT COALESCE(SUM(
                                        MAX(montant - COALESCE(montant_verse, 0), 0)), 0)
                                   FROM cotisations_diverses
                                   WHERE membre_id=? AND annee_debut=?
                                         AND type_cotisation != 'mensuelle'
                                         AND regle_le IS NULL
                                         AND {COTIS_DIV_CHOIX_VIVANT_SQL}""",
                                (membre_id, _annee)).fetchone()
            _res["autres"] = int(_autres[0] or 0) if _autres else 0
        except Exception as e:
            logger.warning(f"cotis_div_total_du (autres) : {e!r}")

        _res["total"] = (_res["mensuelle"] + _res["abonnement"]
                         + _res["autres"])
        return _res
    except Exception as e:
        logger.warning(f"cotis_div_total_du : {e!r}")
        return _res


# ─────────────────────────────────────────────────────────────────────
# v7.18.2 — LE PANNEAU BLEU DE MAINTENANCE (l'annonce de la maison)
# La maison annonce une maintenance du site SANS redéploiement : l'annonce
# vit dans parametres_app (une seule clé, maintenance_site_message) — elle
# se pose depuis l'application (panneau de bord de la paroisse ou du
# diocèse) et s'affiche aussitôt à tous, visiteurs comme membres. Le
# panneau est un st.info bleu NON bloquant : on prévient AVANT la fenêtre,
# la nuit restée libre fait le reste — et le fidèle qui prie hors ligne ne
# s'arrête jamais pour la maintenance.
# ─────────────────────────────────────────────────────────────────────

def maintenance_site_lire():
    """L'annonce de maintenance posée par la maison (None si aucune)."""
    try:
        _r = c.execute("SELECT valeur FROM parametres_app WHERE cle=?",
                       ("maintenance_site_message",)).fetchone()
        if _r and str(_r[0] or "").strip():
            return str(_r[0]).strip()
    except Exception as e:
        logger.warning(f"maintenance_site_lire : {e!r}")
    return None


def maintenance_site_definir(message):
    """Pose l'annonce du panneau bleu (texte non vide) ou l'efface d'un
    geste (message vide / None). Retourne True si la base a bien suivi."""
    _assurer_parametres()
    _msg = str(message or "").strip()
    try:
        if _msg:
            c.execute("""INSERT INTO parametres_app (cle, valeur) VALUES (?, ?)
                         ON CONFLICT(cle) DO UPDATE SET valeur=excluded.valeur""",
                      ("maintenance_site_message", _msg))
        else:
            c.execute("DELETE FROM parametres_app WHERE cle=?",
                      ("maintenance_site_message",))
        commit_and_sync()
        return True
    except Exception as e:
        logger.warning(f"maintenance_site_definir : {e!r}")
        return False
