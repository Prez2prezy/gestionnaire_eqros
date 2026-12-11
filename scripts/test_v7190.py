# ====================================================================
# scripts/test_v7190.py — LE BANC D'ÉPREUVE v7.19.0
# LES ADDITIFS DES TRÉSORERIES : la chaîne des autorisations (règle 1
# inchangée, règle 2 en deux portes équipe → paroisse) et le versement
# déclaré par l'équipe (règle 3, le ✋ du responsable paroissial).
# Base NEUVE en dossier temporaire — la base de production n'est jamais
# touchée. Lance : python3 scripts/test_v7190.py (depuis le dossier app)
# ====================================================================
import os
import sys
import tempfile
import types
import py_compile

# Le faux streamlit : database.py importe st.cache_resource au branchement
# du banc (la base reste SQLite locale, secrets vides).
_faux_st = types.ModuleType("streamlit")
_faux_st.secrets = {}


def _cache_resource(fn=None, *args, **kwargs):
    # @st.cache_resource (sans parenthèses) : le banc retourne la fonction
    # telle quelle — la base reste SQLite locale, l'appel est immédiat.
    if fn is None:
        def _deco(f):
            return f
        return _deco
    return fn


_faux_st.cache_resource = _cache_resource
sys.modules["streamlit"] = _faux_st

DOSSIER = tempfile.mkdtemp(prefix="banc_v7190_")
os.chdir(DOSSIER)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import database as db  # noqa: E402

db.init_tables_and_migrations()

_OK = 0
_ERR = []


def ok(cond, label):
    global _OK
    if cond:
        _OK += 1
        print(f"  ✅ {label}")
    else:
        _ERR.append(label)
        print(f"  ❌ {label}")


ANNEE = 2026

# ------------------------------------------------------------------
print("\n=== 1. LE JEU D'ESSAI (diocèse, paroisse, équipes, membres) ===")
db.c.execute("INSERT OR IGNORE INTO diocese (id, nom) VALUES (1, 'Diocèse de Grand-Bassam')")
db.c.execute("INSERT OR IGNORE INTO paroisses (id, nom, diocese_id) VALUES (1, 'Sacré-Cœur', 1)")
db.c.execute("INSERT INTO equipes (id, nom_equipe, paroisse_id) "
             "VALUES (1, 'Espérance', 1), (2, 'Foi', 1)")
db.c.execute("""INSERT INTO membres (id, matloc, nom, prenom, paroisse_id,
                                     equipe_id, statut)
                VALUES (1, 'MAT-001', 'Kouassi', 'Awa', 1, 1, 'actif'),
                       (2, 'MAT-002', 'Adjoua', 'Nan', 1, NULL, 'actif')""")
db.commit_and_sync()
ok(True, "le jeu d'essai est posé")

# ------------------------------------------------------------------
print("\n=== 2. LA RÈGLE EN CHAÎNE (cotis_autorisation_requise) ===")
ok(db.cotis_autorisation_requise("paroisse", 1, 1) == ("equipe",),
   "membre avec équipe → paroisse : (\"equipe\",)")
ok(db.cotis_autorisation_requise("paroisse", None, 1) == (),
   "membre sans équipe → paroisse : rien à demander")
ok(db.cotis_autorisation_requise("diocese", 1, 1) == ("equipe", "paroisse"),
   "membre avec équipe → diocèse : (\"equipe\", \"paroisse\")")
ok(db.cotis_autorisation_requise("diocese", None, 1) == ("paroisse",),
   "membre sans équipe → diocèse : (\"paroisse\",)")
ok(db.cotis_autorisation_requise("diocese", None, None) == (),
   "sans paroisse : rien à demander")
ok(db.cotis_autorisation_requise("equipe", 1, 1) == (),
   "chez soi (l'équipe) : rien n'attend")

# ------------------------------------------------------------------
print("\n=== 3. LA RÈGLE 1 (membre → paroisse, l'équipe accorde) ===")
_l1 = db.cotis_div_enregistrer(1, ANNEE, "speciale", 2000,
                               enregistre_par="resp-eq")
ok(_l1 is not None, "la ligne est posée au registre")
ok(db.cotis_div_declare(_l1, "wave", destination="paroisse"),
   "la déclaration vers la paroisse est posée")
_r = db.c.execute("SELECT autorisation_etat, autorisation2_etat "
                  "FROM cotisations_diverses WHERE id=?", (_l1,)).fetchone()
ok(_r[0] == "attente" and _r[1] is None,
   "une seule porte (équipe), rien derrière")
ok(any(_x[0] == _l1 for _x in
       db.cotis_div_autorisations_attente("equipe", equipe_id=1,
                                          annee_debut=ANNEE)),
   "le bloc ✋ de l'équipe voit la demande")
ok(not any(_x[0] == _l1 for _x in
           db.cotis_div_autorisations_attente("paroisse", paroisse_id=1,
                                              annee_debut=ANNEE)),
   "le bloc ✋ de la paroisse ne voit rien (règle 1)")
ok(not any(_d[0] == _l1 for _d in
           db.cotis_div_declarations_maison("paroisse", paroisse_id=1,
                                            annee_debut=ANNEE)),
   "la caisse de la paroisse ne voit RIEN avant l'accord")
ok(db.cotis_div_autorisation_accorder(_l1, accorde_par="resp-eq"),
   "l'accord de l'équipe est posé")
ok(any(_d[0] == _l1 for _d in
       db.cotis_div_declarations_maison("paroisse", paroisse_id=1,
                                        annee_debut=ANNEE)),
   "la caisse de la paroisse voit la déclaration après le ✋")
ok(db.cotis_div_regler(_l1, "wave", regle_par="tres-par",
                       destination="paroisse"),
   "la confirmation de la maison règle la ligne")

# ------------------------------------------------------------------
print("\n=== 4. LA RÈGLE 2 (membre avec équipe → diocèse : la chaîne) ===")
_l2 = db.cotis_div_enregistrer(1, ANNEE, "extraordinaire", 5000,
                               enregistre_par="resp-eq")
ok(db.cotis_div_declare(_l2, "wave", destination="diocese"),
   "la déclaration vers le diocèse est posée")
_r = db.c.execute("SELECT autorisation_etat, autorisation2_etat "
                  "FROM cotisations_diverses WHERE id=?", (_l2,)).fetchone()
ok(_r[0] == "attente" and _r[1] == "attente",
   "LES DEUX portes naissent « attente »")
ok(any(_x[0] == _l2 for _x in
       db.cotis_div_autorisations_attente("equipe", equipe_id=1,
                                          annee_debut=ANNEE)),
   "le bloc ✋ de l'équipe voit la demande (première porte)")
ok(not any(_x[0] == _l2 for _x in
           db.cotis_div_autorisations_attente("paroisse", paroisse_id=1,
                                              annee_debut=ANNEE)),
   "le bloc ✋ de la paroisse NE voit PAS encore (l'équipe d'abord)")
ok(not any(_d[0] == _l2 for _d in
           db.cotis_div_declarations_maison("diocese", annee_debut=ANNEE)),
   "la caisse du diocèse ne voit RIEN avant les deux accords")
ok(db.cotis_div_autorisation_accorder(_l2, accorde_par="resp-eq"),
   "le ✋ de l'équipe est posé")
_r = db.c.execute("SELECT autorisation_etat, autorisation2_etat "
                  "FROM cotisations_diverses WHERE id=?", (_l2,)).fetchone()
ok(_r[0] == "accordee" and _r[1] == "attente",
   "l'accord de l'équipe ARME la porte paroissiale")
ok(any(_x[0] == _l2 for _x in
       db.cotis_div_autorisations_attente("paroisse", paroisse_id=1,
                                          annee_debut=ANNEE)),
   "le bloc ✋ de la paroisse voit maintenant la demande")
ok(not any(_d[0] == _l2 for _d in
           db.cotis_div_declarations_maison("diocese", annee_debut=ANNEE)),
   "la caisse du diocèse ne voit toujours RIEN (une porte reste)")
ok(db.cotis_div_autorisation_paroisse_accorder(_l2, accorde_par="resp-par"),
   "le ✋ du responsable paroissial est posé")
_r = db.c.execute("SELECT autorisation_etat, autorisation2_etat, "
                  "autorisation2_par FROM cotisations_diverses "
                  "WHERE id=?", (_l2,)).fetchone()
ok(_r[0] == "accordee" and _r[1] == "accordee" and _r[2] == "resp-par",
   "la chaîne est complète, la signature voyage")
ok(any(_d[0] == _l2 for _d in
       db.cotis_div_declarations_maison("diocese", annee_debut=ANNEE)),
   "la caisse du diocèse voit la déclaration après les deux ✋")
_lignes = db.cotis_div_lignes(1, ANNEE)
_l2_vue = next((_x for _x in _lignes if _x[0] == _l2), None)
ok(_l2_vue is not None and len(_l2_vue) > 16
   and _l2_vue[15] == "accordee" and _l2_vue[16] == "accordee",
   "l'état du membre porte les deux portes (16ᵉ et 17ᵉ champs)")

# ------------------------------------------------------------------
print("\n=== 5. LE REFUS DANS LA CHAÎNE (l'équipe refuse) ===")
_l3 = db.cotis_div_enregistrer(1, ANNEE, "evenementielle", 1500,
                               enregistre_par="resp-eq")
db.cotis_div_declare(_l3, "orange_money", destination="diocese")
ok(db.cotis_div_autorisation_refuser(_l3),
   "le refus de l'équipe s'efface entier")
_r = db.c.execute("SELECT declare_le, autorisation_etat, autorisation2_etat "
                  "FROM cotisations_diverses WHERE id=?", (_l3,)).fetchone()
ok(_r[0] is None and _r[1] is None and _r[2] is None,
   "déclaration et les deux portes sont retournées à NULL")
# le refus de la PAROISSE sur une porte armée efface aussi tout
_l3b = db.cotis_div_enregistrer(1, ANNEE, "evenementielle", 1500,
                                enregistre_par="resp-eq")
db.cotis_div_declare(_l3b, "wave", destination="diocese")
db.cotis_div_autorisation_accorder(_l3b, accorde_par="resp-eq")
ok(db.cotis_div_autorisation_refuser(_l3b),
   "le refus de la paroisse (porte armée) s'efface aussi entier")
_r = db.c.execute("SELECT declare_le, autorisation_etat, autorisation2_etat "
                  "FROM cotisations_diverses WHERE id=?", (_l3b,)).fetchone()
ok(_r[0] is None and _r[1] is None and _r[2] is None,
   "rien ne reste de la déclaration refusée par la paroisse")

# ------------------------------------------------------------------
print("\n=== 6. LA RÈGLE 2 (membre SANS équipe → diocèse : la règle d'antan) ===")
_l4 = db.cotis_div_enregistrer(2, ANNEE, "speciale", 3000,
                               enregistre_par="resp-par")
ok(db.cotis_div_declare(_l4, "especes", destination="diocese"),
   "la déclaration du membre sans équipe est posée")
_r = db.c.execute("SELECT autorisation_etat, autorisation2_etat "
                  "FROM cotisations_diverses WHERE id=?", (_l4,)).fetchone()
ok(_r[0] == "attente" and _r[1] is None,
   "UNE seule porte (paroissiale, sur la colonne d'antan)")
ok(any(_x[0] == _l4 for _x in
       db.cotis_div_autorisations_attente("paroisse", paroisse_id=1,
                                          annee_debut=ANNEE)),
   "le bloc ✋ de la paroisse voit la demande (sans équipe)")
ok(db.cotis_div_autorisation_paroisse_accorder(_l4, accorde_par="resp-par"),
   "le ✋ paroissial pose la porte d'antan")
ok(any(_d[0] == _l4 for _d in
       db.cotis_div_declarations_maison("diocese", annee_debut=ANNEE)),
   "la caisse du diocèse voit la déclaration")

# ------------------------------------------------------------------
print("\n=== 7. LA MENSUELLE ET L'ABONNEMENT (la même chaîne) ===")
ok(db.cotis_declaration_poser(1, ANNEE, "mensuelle", 3000, mois=[9, 10],
                              mode_paiement="wave", destination="diocese"),
   "la mensuelle est déclarée au diocèse")
_d = db.cotis_declaration_membre(1, ANNEE, "mensuelle")
ok(_d and _d["autorisation_etat"] == "attente"
   and _d["autorisation2_etat"] == "attente",
   "les deux portes voyagent dans le dict du membre")
_ok_any_eq = any(_x[0] == _d["id"] for _x in
                 db.cotis_declaration_autorisations_attente(
                     "equipe", equipe_id=1, annee_debut=ANNEE))
_ok_any_pa = any(_x[0] == _d["id"] for _x in
                 db.cotis_declaration_autorisations_attente(
                     "paroisse", paroisse_id=1, annee_debut=ANNEE))
ok(_ok_any_eq and not _ok_any_pa,
   "l'équipe voit la demande, la paroisse pas encore")
_ok_att = not any(_x[0] == _d["id"] for _x in
                  db.cotis_declarations_attente(dest="diocese",
                                                annee_debut=ANNEE))
ok(_ok_att, "la caisse du diocèse ne voit rien avant les deux ✋")
ok(db.cotis_declaration_autorisation_accorder(_d["id"],
                                              accorde_par := "resp-eq"),
   "le ✋ de l'équipe arme la porte paroissiale (mensuelle)")
ok(any(_x[0] == _d["id"] for _x in
       db.cotis_declaration_autorisations_attente(
           "paroisse", paroisse_id=1, annee_debut=ANNEE)),
   "le bloc ✋ de la paroisse voit la mensuelle")
ok(db.cotis_declaration_autorisation_paroisse_accorder(_d["id"],
                                                       accorde_par := "resp-par"),
   "le ✋ paroissial termine la chaîne (mensuelle)")
ok(any(_x[0] == _d["id"] for _x in
       db.cotis_declarations_attente(dest="diocese", annee_debut=ANNEE)),
   "la caisse du diocèse voit la mensuelle déclarée")
# L'abonnement déclarée par le membre SANS équipe : la porte d'antan
ok(db.cotis_declaration_poser(2, ANNEE, "abonnement", 12000,
                              mode_paiement="wave", destination="diocese"),
   "l'abonnement du membre sans équipe est déclaré")
_d2 = db.cotis_declaration_membre(2, ANNEE, "abonnement")
ok(_d2 and _d2["autorisation_etat"] == "attente"
   and _d2["autorisation2_etat"] is None,
   "une seule porte pour un membre sans équipe")
ok(db.cotis_declaration_autorisation_paroisse_accorder(_d2["id"],
                                                       accorde_par := "resp-par"),
   "le ✋ paroissial pose la porte d'antan (abonnement)")
ok(any(_x[0] == _d2["id"] for _x in
       db.cotis_declarations_attente(dest="diocese", annee_debut=ANNEE)),
   "la caisse du diocèse voit l'abonnement déclarée")

# ------------------------------------------------------------------
print("\n=== 8. LA RÈGLE 3 (le versement déclaré par l'équipe) ===")
_etat_table = db.c.execute(
    "SELECT COUNT(*) FROM sqlite_master WHERE type='table' "
    "AND name='cotis_versements_equipes'").fetchone()[0]
ok(_etat_table == 1, "la table cotis_versements_equipes existe")
ok(db.cotis_ve_poser(1, ANNEE, 25000, "wave", "paroisse",
                     precision="Contribution paroissiale",
                     declare_par="tres-eq") == (True, None),
   "vers la PAROISSE : direct, rien n'attend")
ok(db.cotis_ve_poser(1, ANNEE, 50000, "wave", "diocese",
                     precision="Contribution diocésaine",
                     declare_par="tres-eq") == (True, "attente"),
   "vers le DIOCÈSE : la déclaration naît « attente » (la règle 3)")
ok(db.cotis_ve_poser(1, ANNEE, 100, "mode_inconnu", "diocese") == (False, None),
   "un mode inconnu ne se pose pas")
ok(db.cotis_ve_poser(1, ANNEE, 100, "wave", "equipe") == (False, None),
   "une destination étrangère ne se pose pas")
_ve_att = db.cotis_ve_autorisations_attente(1, annee_debut=ANNEE)
ok(len(_ve_att) == 1 and _ve_att[0][8] == "Espérance",
   "le bloc ✋ de la paroisse voit le versement de l'équipe (diocèse)")
ok(not db.cotis_ve_declarations_attente(dest="diocese", annee_debut=ANNEE),
   "la caisse du diocèse ne voit RIEN avant le ✋")
_ok_par = any(_v[0] == 1 for _v in
              db.cotis_ve_declarations_attente(dest="paroisse",
                                               paroisse_id=1,
                                               annee_debut=ANNEE))
ok(_ok_par, "la caisse de la paroisse voit le versement direct")
_ok_eq = len(db.cotis_ve_equipe_attente(1, annee_debut=ANNEE)) == 2
ok(_ok_eq, "la maison de l'équipe relit ses deux déclarations")
ok(db.cotis_ve_autorisation_accorder(_ve_att[0][0], accorde_par := "resp-par"),
   "le ✋ du responsable paroissial ouvre la route (règle 3)")
_ve_dio = db.cotis_ve_declarations_attente(dest="diocese", annee_debut=ANNEE)
ok(len(_ve_dio) == 1 and _ve_dio[0][9] == "Espérance",
   "la caisse du diocèse voit le versement après le ✋")
ok(db.cotis_ve_confirmer(_ve_dio[0][0], "orange_money",
                         regle_par="tres-dio", destination="diocese"),
   "la caisse du diocèse confirme le versement de l'équipe")
ok(len(db.cotis_ve_reglees_recentes("diocese")) == 1,
   "les réglés des dernières 72 h montent le versement")
ok(db.cotis_ve_annuler(_ve_dio[0][0]) is False,
   "un versement réglé ne s'efface jamais")

# ------------------------------------------------------------------
print("\n=== 9. LA RÉTROACTIVITÉ (une déclaration posée avant la mise à jour) ===")
db.c.execute("""INSERT INTO cotisations_diverses
                (membre_id, annee_debut, type_cotisation, montant,
                 date_versement, enregistre_par, cree_le, declare_le,
                 declare_mode, declare_dest, autorisation_etat)
                VALUES (1, ?, 'speciale', 4000, '2026-10-02', 'resp-eq',
                        '2026-10-02T10:00:00', '2026-10-02T10:05:00',
                        'wave', 'diocese', 'attente')""", (ANNEE,))
db.commit_and_sync()
_l_anto = db.c.execute("SELECT MAX(id) FROM cotisations_diverses").fetchone()[0]
ok(any(_x[0] == _l_anto for _x in
       db.cotis_div_autorisations_attente("equipe", equipe_id=1,
                                          annee_debut=ANNEE)),
   "la déclaration d'antan « attente » repart du responsable d'équipe")
ok(db.cotis_div_autorisation_accorder(_l_anto, accorde_par := "resp-eq"),
   "l'accord d'équipe arme la porte paroissiale")
ok(any(_x[0] == _l_anto for _x in
       db.cotis_div_autorisations_attente("paroisse", paroisse_id=1,
                                          annee_debut=ANNEE)),
   "la paroisse la voit ensuite (la chaîne complète s'applique)")
ok(db.cotis_div_autorisation_paroisse_accorder(_l_anto,
                                               accorde_par := "resp-par"),
   "le ✋ paroissial termine la chaîne d'antan")

# ------------------------------------------------------------------
print("\n=== 10. LE RETRAIT DU TRÉSORIER D'ÉQUIPE ===")
_ve_eq = db.cotis_ve_equipe_attente(1, annee_debut=ANNEE)
_id_retrait = _ve_eq[0][0]
ok(db.cotis_ve_annuler(_id_retrait),
   "le trésorier retire sa déclaration (pas encore réglée)")
ok(all(_v[0] != _id_retrait for _v in
       db.cotis_ve_equipe_attente(1, annee_debut=ANNEE)),
   "la déclaration retirée quitte la maison de l'équipe")

# ------------------------------------------------------------------
print("\n=== 11. LES COLONNES DE MIGRATION (douce et ré-exécutable) ===")
for _table in ("cotisations_diverses", "cotis_declarations"):
    _cols = [r[1] for r in db.c.execute(f"PRAGMA table_info({_table})").fetchall()]
    ok("autorisation2_etat" in _cols and "autorisation2_le" in _cols
       and "autorisation2_par" in _cols,
       f"{_table} porte les trois colonnes de la seconde porte")
_cols_ve = [r[1] for r in db.c.execute(
    "PRAGMA table_info(cotis_versements_equipes)").fetchall()]
ok("autorisation_etat" in _cols_ve and "regle_le" in _cols_ve
   and "dest_code" in _cols_ve,
   "cotis_versements_equipes porte ses colonnes de la règle 3")

# ------------------------------------------------------------------
print("\n=== 12. LA COMPILE (×13, rien ne casse) ===")
_APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_FICHIERS = ["app.py", "database.py", "services.py", "components.py",
             "mysteres.py", "aelf.py", "stcompat.py",
             "views/view_diocese.py", "views/view_paroisse.py",
             "views/view_equipe.py", "views/view_caisse.py",
             "views/view_espace_membre.py", "views/view_communication.py"]
for _f in _FICHIERS:
    try:
        py_compile.compile(os.path.join(_APP, _f), doraise=True)
        ok(True, f"{_f} compile")
    except Exception as e:
        ok(False, f"{_f} compile ({e})")

# ------------------------------------------------------------------
print(f"\n{'=' * 60}")
print(f"BANC v7.19.0 — {_OK} ✅ / {len(_ERR)} ❌")
if _ERR:
    print("ÉCHECS :")
    for _e in _ERR:
        print(f"  - {_e}")
    sys.exit(1)
print("Les additifs des trésoreries tiennent la route. 🕊️")
