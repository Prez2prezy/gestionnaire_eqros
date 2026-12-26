import os
import hashlib
import secrets
import string
import io
import unicodedata
import urllib.parse
import logging
import requests
import pandas as pd
from datetime import date, datetime, time, timedelta
from PIL import Image
import streamlit as st

logger = logging.getLogger(__name__)

import database                       # module (référence conn toujours à jour)
from database import c, commit_and_sync

# ============================================================
# CONSTANTES GLOBALES (source unique)
# ============================================================
TYPES_EVENEMENTS = ["Prière mensuelle", "Prière commune", "Prière spéciale", "Pèlerinage", "Réunion", "Autre"]
# v7.21.4 — L'ADRESSE N'EST PLUS UNE GRAVURE : la leçon des QR mal adressés
# (« 4s9f… » imprimé sur les QR d'accueil ET personnels alors que la maison
# vit sur une autre adresse — un déploiement neuf tamponnait l'adresse
# historique, copiée à l'identique avec le code). Chaque déploiement peut
# désormais poser SA vérité dans SES secrets — une clé « URL_PUBLIQUE »
# (le « / » final éventuel est retiré) — et les 22 références réparties
# dans les cinq fichiers (liens WhatsApp, QR personnels et communautaires,
# liens signés ?p=, reçus ?recu=, liens magiques ?e=) tamponnent TOUS la
# même adresse : celle du déploiement qui parle.
# Sans cette clé, la valeur historique sert de repli : comportement
# inchangé pour qui ne touche à rien.
try:
    URL_ESPACE_SPIRITUEL = str(st.secrets.get(
        "URL_PUBLIQUE",
        "https://gestionnaireeqros-fwapsfvphtmqjgumienb6a.streamlit.app/")).rstrip("/")
except Exception:
    URL_ESPACE_SPIRITUEL = "https://gestionnaireeqros-fwapsfvphtmqjgumienb6a.streamlit.app/"  # SANS "/" final

USE_CLOUDINARY = False
try:
    import cloudinary
    import cloudinary.uploader
    cloudinary.config(cloud_name=st.secrets.get("CLOUDINARY_CLOUD_NAME"),
                      api_key=st.secrets.get("CLOUDINARY_API_KEY"),
                      api_secret=st.secrets.get("CLOUDINARY_API_SECRET"), secure=True)
    if st.secrets.get("CLOUDINARY_CLOUD_NAME"):
        USE_CLOUDINARY = True
except Exception:
    pass


# ============================================================
# MESSAGES FLASH
# ============================================================
def afficher_messages_flash():
    msg_ok = st.session_state.pop("flash_success", None)
    if msg_ok:
        st.success(msg_ok)
    msg_warn = st.session_state.pop("flash_warning", None)
    if msg_warn:
        st.warning(msg_warn)


# ============================================================
# SÉCURITÉ & IDENTIFIANTS
# ============================================================
# TODO futur : pbkdf2_hmac + salt avec re-hash progressif au login.
def hash_password(p):
    """SHA-256 — compatibilité historique uniquement. Pour un NOUVEAU mot de passe,
    utilisez definir_mot_de_passe()."""
    return hashlib.sha256(p.encode()).hexdigest()

def definir_mot_de_passe(p):
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", p.encode(), bytes.fromhex(salt), 200_000)
    return f"pbkdf2${salt}${dk.hex()}"

def verifier_mot_de_passe(p, stocke):
    """Vérifie indifféremment un hachage PBKDF2 (v2) ou SHA-256 (ancien)."""
    if not stocke:
        return False
    if stocke.startswith("pbkdf2$"):
        try:
            _, salt, h = stocke.split("$", 2)
            dk = hashlib.pbkdf2_hmac("sha256", p.encode(), bytes.fromhex(salt), 200_000)
            return secrets.compare_digest(dk.hex(), h)
        except Exception:
            return False
    return secrets.compare_digest(hash_password(p), stocke)

def migrer_hash_si_legacy(user_id, stocke, mot_de_passe_en_clair):
    """Au login réussi d'un compte ancien (SHA-256) : re-hachage PBKDF2 transparent."""
    if stocke and not stocke.startswith("pbkdf2$"):
        try:
            c.execute("UPDATE utilisateurs SET password=? WHERE id=?",
                      (definir_mot_de_passe(mot_de_passe_en_clair), user_id))
            commit_and_sync()
        except Exception:
            pass

def generer_mot_de_passe(l=8):
    return ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(l))

def generer_matricule_unique():
    while True:
        suffixe = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(5))
        mat = f"GBA-{suffixe}"
        if c.execute("SELECT COUNT(*) FROM membres WHERE matloc=?", (mat,)).fetchone()[0] == 0:
            return mat

def get_max_membres(equipe_id):
    """SOURCE UNIQUE (remplace les copies divergentes des vues).
    NB : la colonne equipes.max_membres (DEFAULT 10) ne correspond pas à la
    règle métier (12) — ne pas la lire sans interface de réglage.
    v7.27.1 — LES EXCEPTIONS PAROISSE S'ÉCRIVENT « elif » ET EN MINUSCULES :
    nom et commune sont rabotés en minuscules juste au-dessus, donc « Ste » à
    majuscules n'y existerait jamais ; et « Sainte-Thérèse » ne contient pas
    la syllabe « ste » — on matche le mot « thérèse » (ou « therese » sans
    accent), tolérant à toutes les orthographes de « Ste Thérèse d'Avila ».
    v7.27.2 — NFC AVANT DE CHERCHER : nom et commune passent d'abord par
    unicodedata.normalize('NFC', …) — les accents ont deux visages (é collé,
    ou e + accent décomposé) et une aiguille NFC ne rencontre jamais un foin
    décomposé. La garde « avila »/« port-bouet » proposée à la main est
    restée hors du code : dans la base réelle, le nom est « Sainte-Thérèse »
    (commune « Petit Paris ») — ces aiguilles n'y existent pas, la règle
    serait retombée à 12. Et si la garde se resserre un jour (seconde
    paroisse « Thérèse »), parenthèses obligatoires : (A or B) and C — sans
    elles, « and » mange le « or » (priorité Python)."""
    res = c.execute("""SELECT p.nom, p.commune FROM equipes e
                       JOIN paroisses p ON e.paroisse_id = p.id WHERE e.id=?""",
                    (equipe_id,)).fetchone()
    if res:
        # v7.27.2 — NFC d'abord : les accents ont deux visages (é collé ou
        # e + accent en filigrane) ; sans cela, une aiguille peut ne jamais
        # rencontrer le foin.
        nom_paroisse = unicodedata.normalize('NFC', str(res[0] or '')).lower()
        commune = unicodedata.normalize('NFC', str(res[1] or '')).lower()
        if "notre dame" in nom_paroisse and "assomption" in nom_paroisse and "koumassi" in commune:
            return 20
        elif "thérèse" in nom_paroisse or "therese" in nom_paroisse:
            # v7.27.2 — Sainte-Thérèse (dite « Ste Thérèse d'Avila »,
            # Petit Paris), jumelle de NDA Koumassi : 20 places. Garde
            # tolérante conservée — la base ne porte pas « avila ».
            return 20
    return 12


# ============================================================
# UTILITAIRES
# ============================================================
def safe_date(valeur):
    if not valeur:
        return None
    if isinstance(valeur, date):
        return valeur
    s = str(valeur).strip().split(' ')[0].split('T')[0]
    s = s.replace('-', '/').replace('\\', '/')
    try:
        parties = s.split('/')
        if len(parties) == 3:
            return date(int(parties[0]), int(parties[1]), int(parties[2]))
    except (ValueError, TypeError):
        pass
    return None

def periode_affichage(a): return f"Sept {a} – Août {a+1}"

def afficher_situation(s): return {"Déplacé": "a déménagé", "Radié": "indisponible", "Défunt": "est décédé(e)", "Transféré": "a été transféré(e)"}.get(s, s)

def sans_accents(t):
    return unicodedata.normalize('NFD', str(t).lower()).encode('ascii', 'ignore').decode('utf-8')

def lien_whatsapp(num, msg):
    if not num: return None
    num = ''.join(ch for ch in num if ch.isdigit() or ch == '+')
    if not num.startswith('+') and len(num) == 10: num = '225' + num
    msg = msg.replace('\\n', '\n')
    return f"https://wa.me/{num.lstrip('+')}?text={urllib.parse.quote(msg)}"

def envoyer_notification_telegram(message):
    """v7.6.6 — n'engloutit plus les échecs : journalise le motif (visible dans
    les logs Streamlit Cloud) et retourne True/False pour le bouton de test."""
    try:
        token, chat_id = st.secrets.get("TELEGRAM_BOT_TOKEN"), st.secrets.get("TELEGRAM_CHAT_ID")
        if not token or not chat_id:
            print("Telegram : secret TELEGRAM_BOT_TOKEN ou TELEGRAM_CHAT_ID absent.")
            return False
        reponse = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                                json={"chat_id": chat_id, "text": message, "parse_mode": "HTML"}, timeout=10)
        if reponse.status_code != 200:
            print(f"Telegram : échec HTTP {reponse.status_code} — {reponse.text[:200]}")
            return False
        return True
    except Exception as e:
        print(f"Telegram : exception — {e}")
        return False


def telegram_token():
    """Le token du bot de la maison (st.secrets) — None s'il n'est pas posé :
    tout le reste des rappels Telegram reste alors sagement silencieux."""
    try:
        return st.secrets.get("TELEGRAM_BOT_TOKEN") or None
    except Exception:
        return None


def telegram_bot_nom():
    """Le nom du bot (sans @), demandé une fois par session au bot lui-même
    (getMe) : il sert à bâtir le lien d'appairage t.me/…?start=<MatLoc>
    que le membre n'a qu'à toucher — le message y est déjà écrit."""
    _en_session = st.session_state.get("_tg_bot_nom")
    if _en_session:
        return _en_session
    _tok = telegram_token()
    if not _tok:
        return None
    try:
        _r = requests.get(f"https://api.telegram.org/bot{_tok}/getMe", timeout=8)
        if _r.status_code == 200:
            _nom = str((_r.json().get("result") or {}).get("username") or "")
            if _nom:
                st.session_state["_tg_bot_nom"] = _nom
            return _nom or None
    except Exception as e:
        print(f"Telegram getMe : exception — {e}")
    return None


def telegram_envoyer_chat(chat_id, texte):
    """Envoie UN message Telegram à UN compte apparié. True si parti ;
    si le compte a fermé la porte au bot (403), sa liaison est retirée —
    aucun rappel ne repartira vers lui, sans bruit."""
    _tok = telegram_token()
    if not _tok or not chat_id:
        return False
    try:
        _r = requests.post(f"https://api.telegram.org/bot{_tok}/sendMessage",
                           json={"chat_id": str(chat_id), "text": texte},
                           timeout=10)
        if _r.status_code == 403:
            try:
                database.telegram_liaison_retirer(chat_id)
            except Exception:
                pass
            return False
        if _r.status_code != 200:
            print(f"Telegram : échec HTTP {_r.status_code} — {_r.text[:200]}")
            return False
        return True
    except Exception as e:
        print(f"Telegram : exception — {e}")
        return False


_TG_RECOLTE_TS = [0]


def telegram_recolter_liaisons(force=False):
    """L'OREILLE TELEGRAM (v7.13.3) : les « /start <MatLoc> » envoyés au bot
    sont récoltés au fil des chargements de page (au plus une fois par
    minute — même charpente que les rondes), et chaque compte est apparié
    au membre portant ce MatLoc. Le lien de l'Espace écrit déjà le message :
    le membre n'a qu'à toucher « Démarrer ». Un /start nu reçoit l'accueil,
    /stop retire la liaison ; un code inconnu n'appaire personne. Rien ne
    part vers personne sans son /start — la porte ne s'ouvre que de
    l'intérieur."""
    import time as _t
    if not force and _t.time() - float(_TG_RECOLTE_TS[0]) < 60:
        return
    _TG_RECOLTE_TS[0] = _t.time()
    _tok = telegram_token()
    if not _tok:
        return
    try:
        _r = requests.get(f"https://api.telegram.org/bot{_tok}/getUpdates",
                          params={"timeout": 0}, timeout=10)
        if _r.status_code != 200:
            return
        _ups = (_r.json().get("result") or [])
        _max_id = 0
        _nouveautes = 0
        for _u in _ups:
            try:
                _max_id = max(_max_id, int(_u.get("update_id") or 0))
            except Exception:
                continue
            _msg = _u.get("message") or {}
            _chat = _msg.get("chat") or {}
            _cid = str(_chat.get("id") or "")
            _txt = str(_msg.get("text") or "").strip()
            if not _cid or not _txt:
                continue
            _mots = _txt.split()
            _cmd = _mots[0].lower().lstrip("/") if _mots else ""
            if _cmd == "start":
                if len(_mots) > 1:
                    _code = _mots[1].upper().strip()
                    _nom_resolu = database.membre_nom_de_matloc(_code)
                    if _nom_resolu:
                        database.telegram_liaison_enregistrer(
                            _cid, _code, nom=_nom_resolu)
                        _nouveautes += 1
                        telegram_envoyer_chat(
                            _cid,
                            "📿 C'est noté ! Ton rappel de dizaine est en "
                            "marche : il partira tout seul aux 4 rondes du "
                            "jour (06h00 · 12h00 · 18h00 · 21h00) tant que "
                            "ta dizaine attend.\n\n"
                            "Ton Espace s'ouvre tout prêt, ici :\n"
                            + URL_ESPACE_SPIRITUEL + "/?espace=1&matloc="
                            + urllib.parse.quote(str(_code)) + "\n\n"
                            "Ta boîte ne recevra que "
                            "ce rappel — jamais les publications. Que la "
                            "Vierge Marie veille sur toi! 🙏")
                    else:
                        telegram_envoyer_chat(
                            _cid,
                            "Ce code n'a pas été reconnu. 🙏\n\n"
                            "Ouvre ton "
                            "Espace de Prière et touche « ✈️ Recevoir le "
                            "rappel par Telegram » : le message est déjà "
                            "écrit, tu n'as qu'à l'envoyer.\n\n"
                            + URL_ESPACE_SPIRITUEL + "/?espace=1")
                else:
                    telegram_envoyer_chat(
                        _cid,
                        "Bienvenue! 🙏\n\n"
                        "Pour recevoir le rappel de ta "
                        "dizaine du jour, ouvre ton Espace de Prière et "
                        "touche « ✈️ Recevoir le rappel par Telegram » "
                        "dans la carte « 🔔 Me rappeler ma dizaine sur "
                        "mon téléphone ».\n\n"
                        + URL_ESPACE_SPIRITUEL + "/?espace=1")
            elif _cmd in ("stop", "stoprappel"):
                database.telegram_liaison_retirer(_cid)
                telegram_envoyer_chat(
                    _cid,
                    "C'est retiré — tu ne recevras plus de rappel ici. "
                    "À quand tu veux : le même lien de ton Espace remet "
                    "la marche en route. 🙏")
        if _max_id:
            requests.get(f"https://api.telegram.org/bot{_tok}/getUpdates",
                         params={"timeout": 0, "offset": _max_id + 1},
                         timeout=10)
        if _nouveautes:
            logger.info(f"telegram : {_nouveautes} nouvelle(s) "
                        "liaison(s) appariée(s)")
    except Exception as e:
        print(f"Telegram récolte : exception — {e}")


# ============================================================
# MEDIAS (Cloudinary / local)
# ============================================================
def _public_id_unique(dossier, nom_fichier):
    """public_id lisible + suffixe unique : deux uploads du même nom de fichier
    ne s'écrasent plus jamais."""
    base = os.path.splitext(os.path.basename(nom_fichier))[0]
    base = ''.join(ch if ch.isalnum() or ch in '-_' else '_' for ch in base)[:60]
    return f"{dossier}/{base}_{secrets.token_hex(4)}"

def sauvegarder_photo(fichier, matricule):
    if not fichier:
        return None
    try:
        img = Image.open(fichier)
        img.load()
        if USE_CLOUDINARY:
            fichier.seek(0)  # rembobiner après PIL, sinon upload tronqué
            res = cloudinary.uploader.upload(fichier, public_id=f"rosaire_membres/{matricule}",
                                             overwrite=True,
                                             transformation=[{"width": 300, "height": 300, "crop": "fill"}])
            return res['secure_url']
        os.makedirs("photos", exist_ok=True)
        chemin = f"photos/{matricule}.jpg"
        if img.mode in ('RGBA', 'P', 'LA'):
            img = img.convert('RGB')
        img.thumbnail((300, 300))
        img.save(chemin, "JPEG", quality=60)
        return chemin
    except Exception as e:
        print(f"Erreur sauvegarde photo {matricule}: {e}")
        return None

def sauvegarder_pdf(fichier):
    if fichier and USE_CLOUDINARY:
        try:
            res = cloudinary.uploader.upload(fichier, resource_type="raw",
                                             public_id=_public_id_unique("rosaire_pdfs", fichier.name),
                                             overwrite=False)
            return res['secure_url']
        except Exception as e:
            print(f"Erreur upload PDF: {e}")
    return None

def sauvegarder_audio(fichier):
    if fichier and USE_CLOUDINARY:
        try:
            res = cloudinary.uploader.upload(fichier, resource_type="video",
                                             public_id=_public_id_unique("rosaire_audio", fichier.name),
                                             overwrite=False)
            return res['secure_url']
        except Exception as e:
            print(f"Erreur upload audio: {e}")
    return None

def sauvegarder_illustration(fichier):
    if fichier and USE_CLOUDINARY:
        try:
            res = cloudinary.uploader.upload(fichier,
                                             public_id=_public_id_unique("rosaire_illustrations", fichier.name),
                                             overwrite=False,
                                             transformation=[{"width": 800, "crop": "limit"}])
            return res['secure_url']
        except Exception as e:
            print(f"Erreur upload illustration: {e}")
    return None

def sauvegarder_photo_locale(fichier, dossier="galerie"):
    """v7.9.19 — RECEVOIR LES PHOTOS MÊME SANS HÉBERGEUR : quand l'hébergement
    d'images (Cloudinary) n'est pas configuré ou indisponible, la photo est
    quand même acceptée : elle est réduite (max 800 px, JPG) et rangée dans
    le dossier « static » de l'application (static/galerie/…), déjà servi
    par l'app sur /app/static/… (enableStaticServing). L'adresse retournée
    s'affiche comme n'importe quelle photo de la Galerie +. Retourne
    l'adresse publique, ou None si même le rangement local a échoué."""
    if not fichier:
        return None
    try:
        from PIL import ImageOps
        img = Image.open(fichier)
        img.load()
        try:
            img = ImageOps.exif_transpose(img)  # photos de téléphone bien droites
        except Exception:
            pass
        if img.mode in ("RGBA", "P", "LA"):
            img = img.convert("RGB")
        img.thumbnail((800, 800))
        _dossier = os.path.join("static", dossier)
        os.makedirs(_dossier, exist_ok=True)
        _nom = (datetime.now().strftime("%Y%m%d_%H%M%S") + "_"
                + secrets.token_hex(4) + ".jpg")
        img.save(os.path.join(_dossier, _nom), "JPEG", quality=70)
        return "/app/static/" + dossier + "/" + _nom
    except Exception as e:
        print(f"Erreur sauvegarde photo locale ({dossier}): {e}")
        return None

def sauvegarder_video(fichier):
    """Vidéo (MP4/MOV) pour les bandes-annonces d'évènements."""
    if fichier and USE_CLOUDINARY:
        try:
            res = cloudinary.uploader.upload(fichier, resource_type="video",
                                             public_id=_public_id_unique("rosaire_videos", fichier.name),
                                             overwrite=False)
            return res['secure_url']
        except Exception as e:
            print(f"Erreur upload vidéo: {e}")
    return None

def supprimer_photo(path):
    if not path: return
    # COHABITATION : seules les URLs Cloudinary sont détruites chez Cloudinary ;
    # les liens externes (imgbb…) sont laissés intacts.
    if USE_CLOUDINARY and path.startswith("http") and "cloudinary" in path:
        try:
            import cloudinary.uploader
            parts = path.split('/upload/')[-1]
            if parts.startswith('v'): parts = '/'.join(parts.split('/')[1:])
            # Décoder l'URL ("pentecote%202026" -> "pentecote 2026"), sinon le
            # destroy échouait silencieusement sur les noms avec espaces
            public_id = os.path.splitext(urllib.parse.unquote(parts))[0]
            cloudinary.uploader.destroy(public_id)
        except Exception:
            pass
    elif not path.startswith("http"):
        # v7.9.19 — les PHOTOS LOCALES de la Galerie + (adresses /app/static/
        # posées par sauvegarder_photo_locale) sont effacées du dossier static
        # avec l'entrée ; les anciens chemins relatifs (photos/…) comme avant.
        _local = None
        if path.startswith("/app/static/"):
            _local = os.path.join("static", path[len("/app/static/"):])
        elif path.startswith("app/static/"):
            _local = os.path.join("static", path[len("app/static/"):])
        elif path.startswith("static/"):
            _local = path
        elif os.path.exists(path):
            _local = path
        if _local and os.path.exists(_local):
            try:
                os.remove(_local)
            except Exception:
                pass

def urls_galerie(img):
    """v7.9.18 — les entrées de la Galerie + (Souvenirs / Témoignages)
    peuvent porter PLUSIEURS photos : les URLs sont stockées dans la même
    colonne image_url, séparées par « | ». Cette fonction découpe proprement
    : une liste d'URLs nettoyées (une seule pour les entrées d'avant la
    v7.9.18 — rétrocompatible)."""
    if not img:
        return []
    return [u.strip() for u in str(img).split("|") if u.strip()]

def supprimer_photos_galerie(img):
    """v7.9.18 — supprime TOUTES les photos d'une entrée de la Galerie +
    (une seule comme plusieurs, via urls_galerie)."""
    for _u in urls_galerie(img):
        supprimer_photo(_u)


# ============================================================
# MÉTIER
# ============================================================
def archiver_membre(membre_id, situation, annee_debut, annee_fin, commentaire, auteur_id, auteur_nom, auteur_role, paroisse_id=None, equipe_id=None):
    if not equipe_id:
        res = c.execute("SELECT equipe_id FROM membres WHERE id=?", (membre_id,)).fetchone()
        equipe_id = res[0] if res and res[0] else None
    if not paroisse_id and equipe_id:
        res = c.execute("SELECT paroisse_id FROM equipes WHERE id=?", (equipe_id,)).fetchone()
        paroisse_id = res[0] if res and res[0] else None

    c.execute("UPDATE membres SET statut='archive' WHERE id=?", (membre_id,))
    # Convention unique : 1er septembre (cohérent année pastorale)
    c.execute('''INSERT INTO archives (membre_id, situation, date_debut, date_fin, commentaire, auteur_id, auteur_nom, auteur_role, paroisse_id, equipe_id)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
(membre_id, situation, date(annee_debut, 9, 1).isoformat(), date(annee_fin, 9, 1).isoformat(), commentaire, auteur_id, auteur_nom, auteur_role, paroisse_id, equipe_id))
    commit_and_sync()

def enregistrer_abonnement(membre_id, annee_debut, montant=0, type_abonnement='abonnement'):
    # v7.14.3 — le reçu reçoit son numéro SUR TOUTES LES ROUTES : si la
    # ligne n'en porte pas encore (première notation, correction « ✏️ »),
    # le prochain numéro séquentiel de l'année est posé au même geste —
    # et un reçu qui a déjà son numéro n'est jamais renuméroté.
    existant = c.execute("SELECT id, numero_recu FROM abonnements WHERE membre_id=? AND annee_debut=?", (membre_id, annee_debut)).fetchone()
    _numero = (existant[1] if existant and existant[1]
               else database.cotis_numero_recu_suivant(annee_debut))
    if existant:
        c.execute("UPDATE abonnements SET date_paiement=?, montant=?, type_abonnement=?, statut='paye', numero_recu=? WHERE id=?",
                  (date.today().isoformat(), montant, type_abonnement, _numero, existant[0]))
    else:
        c.execute('''INSERT INTO abonnements (membre_id, annee_debut, date_paiement, montant, type_abonnement, statut, numero_recu) VALUES (?, ?, ?, ?, ?, ?, ?)''',
                  (membre_id, annee_debut, date.today().isoformat(), montant, type_abonnement, 'paye', _numero))
    commit_and_sync()

def verifier_abonnement(m, a):
    return c.execute("SELECT id FROM abonnements WHERE membre_id=? AND annee_debut=? AND statut='paye'", (m, a)).fetchone() is not None

def get_periode_pastorale():
    today = date.today()
    annee = today.year if today.month >= 9 else today.year - 1
    return annee, date(annee, 9, 1), date(annee + 1, 8, 31)

def est_cloture(entite_type, entite_id, annee_debut):
    return c.execute("SELECT id FROM periodes_cloturees WHERE entite_type=? AND entite_id=? AND annee_debut=?",
                     (entite_type, entite_id, annee_debut)).fetchone() is not None

def cloturer_periode(entite_type, entite_id, annee_debut, auteur_nom):
    if not est_cloture(entite_type, entite_id, annee_debut):
        c.execute("INSERT INTO periodes_cloturees (entite_type, entite_id, annee_debut, date_cloture, auteur_nom) VALUES (?, ?, ?, ?, ?)",
                  (entite_type, entite_id, annee_debut, date.today().isoformat(), auteur_nom))
        commit_and_sync()
        return True
    return False

# ============================================================
# SESSIONS PERSISTANTES (rester connecté malgré le refresh)
# ============================================================
DUREE_JOURS_TOKEN = 30

def creer_token_session(user_id, menu_initial=None):
    """Fabrique un jeton de session lié au compte (valide 30 jours),
    purge les jetons trop anciens, mémorise la rubrique de départ."""
    from datetime import timedelta
    token = secrets.token_hex(32)
    c.execute("INSERT INTO sessions_persistantes (token, user_id, date_creation, menu_courant) VALUES (?, ?, ?, ?)",
              (token, user_id, date.today().isoformat(), menu_initial))
    try:
        limite = (date.today() - timedelta(days=DUREE_JOURS_TOKEN)).isoformat()
        c.execute("DELETE FROM sessions_persistantes WHERE date_creation < ?", (limite,))
    except Exception:
        pass
    commit_and_sync()
    return token

def verifier_token_session(token):
    """Retourne (id, username, password, role, diocese_id, paroisse_id,
    equipe_id, menu_courant) si le jeton est valide, sinon None."""
    if not token:
        return None
    try:
        ligne = c.execute("""SELECT u.id, u.username, u.password, u.role, u.diocese_id,
                                    u.paroisse_id, u.equipe_id, s.date_creation, s.menu_courant
                             FROM sessions_persistantes s
                             JOIN utilisateurs u ON s.user_id = u.id
                             WHERE s.token=?""", (token,)).fetchone()
    except Exception:
        return None
    if not ligne:
        return None
    from datetime import timedelta
    d_creation = safe_date(ligne[7])
    if not d_creation or (date.today() - d_creation).days > DUREE_JOURS_TOKEN:
        try:
            c.execute("DELETE FROM sessions_persistantes WHERE token=?", (token,))
            commit_and_sync()
        except Exception:
            pass
        return None
    return (ligne[0], ligne[1], ligne[2], ligne[3], ligne[4], ligne[5], ligne[6], ligne[8])

def supprimer_token_session(token):
    """Révoque un jeton (appelé à la déconnexion)."""
    try:
        c.execute("DELETE FROM sessions_persistantes WHERE token=?", (token,))
        commit_and_sync()
    except Exception:
        pass

def synchroniser_menu_session(menu):
    """Mémorise la rubrique courante dans le jeton (s'il existe) — écrit en base
    UNIQUEMENT au changement de rubrique, pas à chaque affichage."""
    if not menu:
        return
    tok = st.query_params.get("t")
    if isinstance(tok, list):
        tok = tok[0] if tok else None
    if not tok:
        return
    if st.session_state.get("_menu_sync") == menu:
        return
    st.session_state["_menu_sync"] = menu
    try:
        c.execute("UPDATE sessions_persistantes SET menu_courant=? WHERE token=?", (menu, tok))
        commit_and_sync()
    except Exception:
        pass

def lire_menu_session():
    """Lit la rubrique mémorisée pour le jeton courant (None sinon)."""
    tok = st.query_params.get("t")
    if isinstance(tok, list):
        tok = tok[0] if tok else None
    if not tok:
        return None
    try:
        r = c.execute("SELECT menu_courant FROM sessions_persistantes WHERE token=?", (tok,)).fetchone()
        return r[0] if r and r[0] else None
    except Exception:
        return None

# v7.6.3 — trio de fonctions dupliqué supprimé (identique au premier bloc plus haut).
# ============================================================
# EXPORT EXCEL DIOCÈSE
# ============================================================
def exporter_excel_diocese():
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        queries = [
            ("Paroisses", "SELECT id, nom, commune, ville, responsable, bureau FROM paroisses"),
            ("Equipes", "SELECT e.id, e.nom_equipe, e.responsable, e.bureau, p.nom as paroisse FROM equipes e JOIN paroisses p ON e.paroisse_id = p.id"),
            ("Membres actifs", "SELECT m.matloc as MatLoc, m.matricule as Matricule, m.nom, m.prenom, m.date_naissance, m.whatsapp, m.date_adhesion, p.nom as paroisse, e.nom_equipe as equipe FROM membres m JOIN paroisses p ON m.paroisse_id = p.id JOIN equipes e ON m.equipe_id = e.id WHERE m.statut = 'actif' ORDER BY p.nom, e.nom_equipe"),
            ("Abonnements", "SELECT a.id, m.matloc as MatLoc, m.nom, m.prenom, a.annee_debut, a.date_paiement, a.montant, a.type_abonnement FROM abonnements a JOIN membres m ON a.membre_id = m.id ORDER BY a.annee_debut DESC"),
            ("Archives", "SELECT m.matloc as MatLoc, m.nom, m.prenom, a.situation, a.date_debut, a.date_fin, a.commentaire, p.nom as paroisse, e.nom_equipe as equipe FROM archives a JOIN membres m ON a.membre_id = m.id LEFT JOIN equipes e ON a.equipe_id = e.id LEFT JOIN paroisses p ON e.paroisse_id = p.id ORDER BY a.date_fin DESC")
        ]
        for sheet_name, query in queries:
            try:
                # FIX ROBUSTE : exécution via le curseur (c) au lieu de
                # pd.read_sql_query(database.conn). Le curseur gère déjà
                # reconnexion/retries, et fonctionne avec sqlite3 ET libsql —
                # pandas s'attendait à une connexion sqlite3/SQLAlchemy
                # standard et échouait de façon obscure sur Turso.
                rows = c.execute(query).fetchall()
                cols = [d[0] for d in c.description] if c.description else []
                df = pd.DataFrame(rows, columns=cols)
                if not df.empty:
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
            except Exception as e:
                print(f"Export '{sheet_name}' échoué: {e}")
    output.seek(0)
    return output

# ============================================================
# STATISTIQUES DE FRÉQUENTATION
# ============================================================
def compter_visite(page):
    """Enregistre une visite (une ligne par session ouverte).
    La table est créée au besoin ; aucun échec ne doit casser la page."""
    try:
        c.execute("""CREATE TABLE IF NOT EXISTS stats_visites (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        page TEXT, date_visite DATE)""")
        c.execute("INSERT INTO stats_visites (page, date_visite) VALUES (?, ?)",
                  (page, date.today().isoformat()))
        commit_and_sync()
    except Exception as e:
        print(f"Compteur de visites ({page}) : {e}")


def stats_visites_pivot(nb_jours=30):
    """Pivot date × page des visites des nb_jours derniers jours."""
    from datetime import timedelta
    debut = (date.today() - timedelta(days=nb_jours - 1)).isoformat()
    try:
        rows = c.execute("""SELECT date_visite, page, COUNT(*) FROM stats_visites
                            WHERE date_visite >= ?
                            GROUP BY date_visite, page
                            ORDER BY date_visite""", (debut,)).fetchall()
    except Exception:
        return pd.DataFrame()
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows, columns=["date", "page", "visites"])
    return df.pivot_table(index="date", columns="page", values="visites", aggfunc="sum").fillna(0)


# ============================================================
# PUBLICATIONS PROGRAMMÉES (v7.8.8, durci v7.9.2)
# Le diocèse valide en choisissant « publier maintenant » OU une date.
# Streamlit n'a pas de tâche de fond : chaque chargement de page sert
# de réveil (lazy cron) et publie ce qui est arrivé à échéance.
#
# v7.9.2 — après le signalement « des publications programmées publiées
# avant l'échéance », le réveil est BLINDÉ et DEVENU TRANSPARENT :
#   1. double protection temporelle — le filtre SQL string-safe ET un
#      re-parsing Python de date_publication_prevue (une ligne au format
#      inattendu est JAMAILS publiée, elle est journalisée et sautée) ;
#   2. réclamation anti-course — deux sessions ouvertes en même temps ne
#      peuvent plus publier chacune leur copie (l'UPDATE de réclamation
#      doit toucher EXACTEMENT 1 ligne) ;
#   3. auto-réparation — une réclamation bloquée par un crash est rendue
#      à la file après 10 minutes ;
#   4. traçabilité — date_decision + auteur_decision enregistrent QUI a
#      publié QUAND (clic diocèse ou automatisme), affichés dans
#      « 📔 Historique des décisions ».
# ============================================================
AUTEUR_DECISION_AUTO = "⏰ publication automatique — programmation respectée"
AUTEUR_DECISION_ECHEC = "⏰ publication automatique — ÉCHOUÉE (contenu incomplet ?) — à relire"


def _migrer_colonnes_programmation():
    """Colonnes de programmation + traçabilité (v7.9.2) sur soumissions_comm :
    date_publication_prevue (YYYY-MM-DD HH:MM), date_decision, auteur_decision.
    Chaque colonne est REVÉRIFIÉE après migration : si elle manque encore
    (verrou d'une transaction en cours, micro-coupure), c'est journalisé —
    le prochain réveil refera la tentative (idempotent)."""
    try:
        c.execute("SELECT date_publication_prevue FROM soumissions_comm LIMIT 1")
    except Exception:
        database.safe_migrate(
            "ALTER TABLE soumissions_comm ADD COLUMN date_publication_prevue TEXT")
    for _col in ("date_decision", "auteur_decision"):
        try:
            c.execute(f"SELECT {_col} FROM soumissions_comm LIMIT 1")
        except Exception:
            database.safe_migrate(f"ALTER TABLE soumissions_comm ADD COLUMN {_col} TEXT")
            try:
                c.execute(f"SELECT {_col} FROM soumissions_comm LIMIT 1")
            except Exception as e_verif:
                logger.warning(f"publications programmées : colonne {_col} toujours "
                               f"absente, nouvelle tentative au prochain réveil ({e_verif!r})")


def _lire_prevue(txt):
    """Re-parse robuste de date_publication_prevue (v7.9.2). Retourne un
    datetime, ou None si le format est inattendu — dans ce cas la ligne
    n'est JAMAIS publiée automatiquement (principe : ne rien diffuser
    qu'on ne sait pas dater)."""
    _t = str(txt or "").strip()
    for _fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.strptime(_t, _fmt)
        except (ValueError, TypeError):
            continue
    return None


def publier_soumission(s):
    """Publie une soumission du Service Communication dans les tables
    publiques — FACTORISÉ (v7.8.8) pour servir AUSSI bien le clic du diocèse
    au SAS que le réveil des publications programmées.
    s = (id, type_contenu, titre, contenu_texte, image_url, fichier_url,
         video_url, date_evenement, lieu, date_soumission, paroisse_cible).
    Retourne True si publié, False si la publication est impossible
    (contenu incomplet : feuillet sans sections, année illisible…)."""
    _cible = s[10] if len(s) > 10 else None
    _auj = date.today().isoformat()
    try:
        if s[1] in ("priere", "meditation"):
            c.execute("""INSERT INTO espace_spirituel
                         (type_contenu, titre, contenu_texte, image_url,
                          fichier_url, date_publication, auteur_nom, paroisse_cible)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                      (s[1], s[2], s[3], s[4], s[5], _auj,
                       "Service Communication", _cible))
        elif s[1] == "audio":
            c.execute("""INSERT INTO espace_spirituel
                         (type_contenu, titre, fichier_url, date_publication,
                          auteur_nom, paroisse_cible) VALUES (?, ?, ?, ?, ?, ?)""",
                      ("audio", s[2], s[5], _auj, "Service Communication", _cible))
        elif s[1] == "annonce_defilante":
            cible_b = s[5] if s[5] in ("membre", "defaut") else None
            c.execute("""INSERT INTO espace_spirituel
                         (type_contenu, titre, contenu_texte, fichier_url,
                          date_publication, auteur_nom, paroisse_cible)
                         VALUES (?, ?, ?, ?, ?, ?, ?)""",
                      ("annonce_defilante", s[2] or "Bande défilante", s[3], cible_b,
                       _auj, "Service Communication", _cible))
        elif s[1] == "actualite":
            c.execute("""INSERT INTO espace_spirituel
                         (type_contenu, titre, contenu_texte, image_url, fichier_url,
                          date_publication, auteur_nom, paroisse_cible, date_evenement, lieu)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                      ("actualite", s[2], s[3], s[4], s[6], _auj,
                       "Service Communication", _cible, s[7], s[8]))
        elif s[1] == "theme_pastoral":
            try:
                _an = int(s[7]) if s[7] else None
            except (ValueError, TypeError):
                _an = None
            try:
                _mys = int(s[8]) if s[8] else 5
            except (ValueError, TypeError):
                _mys = 5
            if not _an:
                return False
            c.execute("UPDATE themes_pastoraux SET actif=0")
            _ex = c.execute("SELECT id FROM themes_pastoraux WHERE annee_debut=?", (_an,)).fetchone()
            if _ex:
                c.execute("""UPDATE themes_pastoraux
                             SET texte_theme=?, mystere_principal=?, actif=1,
                                 affiche_url=COALESCE(?, affiche_url) WHERE id=?""",
                          (s[3], _mys, s[4], _ex[0]))
            else:
                c.execute("""INSERT INTO themes_pastoraux
                             (annee_debut, texte_theme, mystere_principal, actif, affiche_url)
                             VALUES (?, ?, ?, 1, ?)""", (_an, s[3], _mys, s[4]))
        elif s[1] == "feuillet":
            # Convention v7.8.6 : date_evenement = année pastorale, lieu = mois
            try:
                _an_fp = int(s[7]) if s[7] else None
            except (ValueError, TypeError):
                _an_fp = None
            try:
                _mois_fp = int(s[8]) if s[8] else None
            except (ValueError, TypeError):
                _mois_fp = None
            if not _an_fp or not _mois_fp or not (1 <= _mois_fp <= 12):
                return False
            _n_secs = c.execute("""SELECT COUNT(*) FROM feuillet_sections
                                   WHERE annee_debut=? AND mois=?""",
                                (_an_fp, _mois_fp)).fetchone()[0]
            if _n_secs == 0:
                return False
            # v7.8.11 — UPDATE puis INSERT (au lieu d'ON CONFLICT) : robuste
            # même sur une base ancienne sans contrainte UNIQUE, et la date de
            # publication est TOUJOURS rafraîchie à chaque republication.
            # v7.11.1 — `premiere_diffusion`, elle, se pose UNE SEULE FOIS (à
            # l'INSERT) : l'alerte 🔔 du fil compte sa semaine à partir de la
            # PREMIÈRE diffusion, pas des républications.
            _cur = c.execute("""UPDATE feuillets_publications
                                SET numero=?, date_publication=?
                                WHERE annee_debut=? AND mois=?""",
                          (_mois_fp, _auj, _an_fp, _mois_fp))
            if (_cur.rowcount or 0) == 0:
                c.execute("""INSERT INTO feuillets_publications
                             (annee_debut, mois, numero, date_publication,
                              premiere_diffusion)
                             VALUES (?, ?, ?, ?, ?)""",
                          (_an_fp, _mois_fp, _mois_fp, _auj, _auj))
        elif s[1] in ("souvenirs", "temoignages"):
            # v7.27.0 — la Galerie + passe par le SAS : la carte rejoint
            # galerie_plus (rubrique = souvenirs/temoignages, la valeur
            # EXACTE lue par l'Espace de Prière). Conventions de soumission :
            # image_url porte les photos jointes par « | » ; fichier_url
            # porte la signature (« Signé par ») → auteur_nom sur la carte.
            c.execute("""INSERT INTO galerie_plus
                         (rubrique, titre, texte, image_url, date_event, lieu,
                          auteur_nom, date_publication)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                      (s[1], s[2], s[3], s[4], s[7], s[8],
                       (s[5] or "").strip() or "Service Communication", _auj))
        elif s[1] == "evenement":  # ancien type, gardé pour l'historique
            c.execute("""INSERT INTO evenements
                         (type_evenement, date_evenement, lieu, affiche_url,
                          video_url, auteur_nom, paroisse_cible)
                         VALUES (?, ?, ?, ?, ?, ?, ?)""",
                      (s[2], s[7], s[8], s[4], s[6], "Service Communication", _cible))
        else:
            return False
        return True
    except Exception:
        return False


def executer_publications_programmees():
    """v7.8.8 — RÉVEIL : publie les soumissions « programme » dont l'heure
    prévue est atteinte (lazy cron — appelé au chargement de l'application).
    Durci v7.9.2 : réclamation anti-course (une seule session publie),
    re-vérification Python de l'échéance (aujourd'hui < date_publication_prevue
    → la ligne est laissée en place, JAMAIS publiée avant l'heure),
    auto-réparation des réclamations bloquées, traçabilité de la décision,
    et AUCUNE exception ne remonte vers la page qui l'appelle.
    v7.13.1 — la réclamation se fait PAR JETON relu (jamais par rowcount,
    devenu non fiable chez le conducteur distant) et la fonction REND son
    compte : le nombre de publications effectuées."""
    try:
        _migrer_colonnes_programmation()
        _maint_s = datetime.now().strftime("%Y-%m-%d %H:%M")
        # Auto-réparation : une réclamation datée de plus de 10 minutes
        # (crash entre la réclamation et la publication) retourne à la file.
        _limite = (datetime.now() - timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M")
        c.execute("""UPDATE soumissions_comm SET statut='programme'
                     WHERE statut='prog_auto_en_cours'
                       AND date_decision IS NOT NULL AND date_decision <= ?""",
                  (_limite,))
        rows = c.execute("""SELECT id, type_contenu, titre, contenu_texte, image_url,
                                   fichier_url, video_url, date_evenement, lieu,
                                   date_soumission, paroisse_cible, date_publication_prevue
                            FROM soumissions_comm
                            WHERE statut='programme'
                              AND date_publication_prevue IS NOT NULL
                              AND date_publication_prevue <= ?
                            ORDER BY date_publication_prevue ASC""",
                         (_maint_s,)).fetchall()
        # 2e verrou — re-parse Python : aucun format inattendu ne part.
        rows = [r for r in rows if _lire_prevue(r[11]) is not None]
        if not rows:
            return 0
    except Exception as e:
        logger.warning(f"publications programmées : balayage impossible ({e!r})")
        return 0
    _maint_s2 = datetime.now().strftime("%Y-%m-%d %H:%M")
    _n = 0
    for s in rows:
        try:
            # v7.13.1 — RÉCLAMATION PAR JETON, insensible au conducteur :
            # libsql récent rapporte un rowcount cumulatif non fiable et la
            # porte « != 1 » rendait le réveil muet (panne du 02/11). La
            # réclamation pose un JETON UNIQUE puis se RELIT : seule la
            # session qui retrouve SON jeton publie — jamais le rowcount.
            _jeton = "auto:" + os.urandom(8).hex()
            c.execute("""UPDATE soumissions_comm
                         SET statut='prog_auto_en_cours', date_decision=?,
                             auteur_decision=?
                         WHERE id=? AND statut='programme'
                           AND date_publication_prevue IS NOT NULL
                           AND date_publication_prevue <= ?""",
                     (_maint_s2, _jeton, s[0], _maint_s2))
            _pose = c.execute("""SELECT auteur_decision FROM soumissions_comm
                                  WHERE id=?""", (s[0],)).fetchone()
            if not _pose or str(_pose[0] or "") != _jeton:
                continue  # réclamée par une autre session
            if publier_soumission(s):
                c.execute("""UPDATE soumissions_comm SET statut='publie',
                             auteur_decision=? WHERE id=?""",
                          (AUTEUR_DECISION_AUTO, s[0]))
                _n += 1
                try:
                    envoyer_notification_telegram(
                        "🗓️ <b>Diocèse</b> — publication programmée EFFECTUÉE à l'heure dite : "
                        + (s[2] or "(sans titre)"))
                except Exception:
                    pass
            else:
                # Échec technique (feuillet sans section, année illisible…) :
                # retour au SAS plutôt qu'un blocage invisible.
                c.execute("""UPDATE soumissions_comm SET statut='attente',
                             motif_refus='Publication programmée échouée (contenu incomplet ?) — à relire.',
                             date_publication_prevue=NULL, auteur_decision=? WHERE id=?""",
                          (AUTEUR_DECISION_ECHEC, s[0]))
        except Exception as e:
            # Une ligne en échec ne doit JAMAIS casser le balayage (ni la page).
            logger.warning(f"publications programmées : #{s[0]} — {e!r}")
    if _n:
        try:
            commit_and_sync()
        except Exception as e:
            logger.warning(f"publications programmées : commit ({e!r})")
    # v7.13.1 — le réveil se fait connaître : le journal (Manage app) dit
    # combien d'échéances étaient dues et combien sont parties. Et il rend
    # son compte au bouton « ⏰ Réveiller la programmation maintenant ».
    try:
        logger.info(f"publications programmées : {len(rows)} due(s), {_n} publiée(s)")
    except Exception:
        pass
    return _n













# ============================================================
# v7.12.0 — LA RONDE DES DIZAINES (4 fois par jour) & LE PUSH
# ============================================================
# « La mise à jour de la liste de ceux qui n'ont pas encore fait leur
# dizaine et le rappel se feront 4 fois dans la journée : 06h00 - 12h00 -
# 18h00 - 21h00. » Le rappel automatique part par NOTIFICATION PUSH sur
# les téléphones qui ont dit oui (🔔), et la liste est tenue à jour pour
# le canal WhatsApp du responsable (bouton 📱, un tap par personne).
# Les heures sont celles de Côte d'Ivoire (UTC+0 — l'hébergeur tourne
# déjà à l'heure ivoirienne).

VAPID_CLE = "push_vapid_prive"
VAPID_PUBLIQUE = "push_vapid_publique"
VAPID_SUJET = "mailto:equipesrosaire@diocese-grandbassam.org"


def vapid_cles():
    """Les clés VAPID de la maison : elles naissent UNE fois (courbe P-256,
    générée localement) et vivent en base (parametres_app) — rien à
    configurer, aucune clé à copier. Retourne (privée, publique) en
    base64url, ou (None, None) si le paquet de chiffrement manque."""
    _prive = database.parametre_lire(VAPID_CLE)
    _publique = database.parametre_lire(VAPID_PUBLIQUE)
    if _prive and _publique:
        return (_prive, _publique)
    try:
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
        import base64 as _b64

        def _b64u(bruts):
            return _b64.urlsafe_b64encode(bruts).decode("ascii").rstrip("=")

        _cle = ec.generate_private_key(ec.SECP256R1())
        _prive = _b64u(_cle.private_numbers().private_value.to_bytes(32, "big"))
        _publique = _b64u(_cle.public_key().public_bytes(
            Encoding.X962, PublicFormat.UncompressedPoint))
        database.parametre_ecrire(VAPID_CLE, _prive)
        database.parametre_ecrire(VAPID_PUBLIQUE, _publique)
        logger.info("push : clés VAPID générées et posées en base")
        return (_prive, _publique)
    except Exception as e:
        logger.warning(f"push : clés VAPID impossibles ({e!r})")
        return (None, None)


def push_envoyer_un(abonnement, titre, corps, lien="/?espace=1"):
    """Envoie UNE notification push à un téléphone abonné. abonnement :
    (id, cle_lecteur, matloc, jrnais, endpoint, p256dh, auth). Un téléphone
    qui a désinstallé ou retiré la permission (404/410) est retiré de la
    liste. Retourne True si le rappel est parti."""
    try:
        from pywebpush import webpush, WebPushException
    except ImportError:
        logger.warning("push : le paquet pywebpush n'est pas installé")
        return False
    _prive, _publique = vapid_cles()
    if not _prive:
        return False
    _endpoint, _p256dh, _auth = abonnement[4], abonnement[5], abonnement[6]
    if not _endpoint or not _p256dh or not _auth:
        return False
    try:
        webpush(
            subscription_info={"endpoint": _endpoint,
                               "keys": {"p256dh": _p256dh, "auth": _auth}},
            data=__import__("json").dumps(
                {"titre": titre, "corps": corps, "lien": lien},
                ensure_ascii=False),
            vapid_private_key=_prive,
            vapid_claims={"sub": VAPID_SUJET})
        return True
    except WebPushException as e:
        _code = getattr(getattr(e, "response", None), "status_code", None)
        if _code in (404, 410):
            database.push_abonnement_supprimer(_endpoint)
            logger.info(f"push : abonnement retiré (HTTP {_code})")
        else:
            logger.warning(f"push : envoi impossible ({e!r})")
        return False
    except Exception as e:
        logger.warning(f"push : envoi impossible ({e!r})")
        return False


def push_bienvenue(cle_lecteur, matloc=None):
    """v7.26.4 — LA PREUVE IMMÉDIATE : le téléphone qui vient de dire « oui »
    reçoit TOUT DE SUITE sa notification de bienvenue — plus jamais un oui
    lancé dans le noir qui ne prouve rien avant la prochaine ronde. Si le
    canal est blessé (paquet absent, service muet), le silence est gardé :
    la preuve ne casse jamais la page qui l'appelle. True si le rappel est
    parti."""
    try:
        _ab = database.push_abonnement_row_de_cle(cle_lecteur)
        if not _ab:
            return False
        _lien = URL_ESPACE_SPIRITUEL + "/?espace=1"
        _mat = str(matloc or _ab[2] or "").strip()
        if _mat:
            _lien += "&matloc=" + urllib.parse.quote(_mat.upper())
        return push_envoyer_un(
            _ab, "🔔 C'est noté — la chaîne te réveillera!",
            "Ton téléphone a dit oui : à chaque ronde (06h00 · 12h00 · "
            "18h00 · 21h00), tant que ta dizaine attend, ce rappel "
            "frappera ici. 📿 Que la Vierge Marie veille sur toi!",
            _lien)
    except Exception as e:
        logger.warning(f"push_bienvenue : {e!r}")
        return False


def rondes_etat_texte():
    """v7.26.4 — LA CHAÎNE EN DIRECT, en une phrase lisible : la carte
    « 🔔 Me rappeler ma dizaine » n'est plus un envoi dans le noir, le
    fidèle voit si la ronde vit (la dernière servie aujourd'hui, ou la
    dernière tout court, ou le premier passage qui attend). Chaîne vide si
    le moindre grain s'énarre — jamais d'exception vers la carte."""
    try:
        _dernieres = database.dizaines_ronde_derniere()
        _jour = datetime.utcnow().strftime("%Y-%m-%d")
        _heure = datetime.utcnow().strftime("%H:%M")
        _du_jour = [_r for _r in _dernieres if _r[0] == _jour]
        _suivante = next((_h for _h in database.HEURES_RONDES
                          if _h > _heure), None)
        if _du_jour:
            _r = _du_jour[0]        # (jour, heure, servie_le, nb_m, nb_v,
            _partis = int(_r[5] or 0) + int(_r[6] or 0)   #  push_ok, push_ko)
            _txt = (f"📡 La chaîne vit — ronde de {_r[1]} servie "
                    f"({_partis} rappel{'s' if _partis > 1 else ''} parti"
                    f"{'s' if _partis > 1 else ''})")
            if _suivante:
                _txt += f" · prochaine ronde à {_suivante}"
            return _txt
        if _dernieres:
            _r = _dernieres[0]
            _txt = (f"📡 Dernière ronde servie : {_r[1]} le "
                    f"{_r[0][8:10]}/{_r[0][5:7]}")
            if _suivante:
                _txt += f" · la prochaine ({_suivante}) frappera à son heure"
            return _txt
        return ("📡 La chaîne attend son premier passage — les rappels "
                "partent aux 4 rondes (06h00 · 12h00 · 18h00 · 21h00)")
    except Exception as e:
        logger.warning(f"rondes_etat_texte : {e!r}")
        return ""


def executer_rondes_dizaines(force=False):
    """v7.12.0 — LA RONDE DES DIZAINES (lazy cron, comme les publications
    programmées) : au chargement d'une page, si un des 4 rendez-vous du
    jour est atteint (06h00, 12h00, 18h00, 21h00 — heures de Côte
    d'Ivoire) et pas encore servi, la ronde part : la liste de ceux qui
    n'ont pas encore fait leur dizaine est mise à jour et le rappel est
    envoyé en notification push aux téléphones qui ont dit oui. Une ronde
    n'est servie qu'UNE fois (réclamation en base). Aucune exception ne
    remonte vers la page qui l'appelle."""
    try:
        _maint = datetime.utcnow()      # la Côte d'Ivoire vit à l'heure UTC
        _jour = _maint.strftime("%Y-%m-%d")
        _heure = _maint.strftime("%H:%M")
        _rdv = None
        for _h in database.HEURES_RONDES:
            if _heure >= _h:
                _rdv = _h
        if not _rdv:
            return
        if not database.dizaines_ronde_reserver(_jour, _rdv):
            return                      # déjà servie (ou en cours ailleurs)
        _membres, _visiteurs = database.dizaines_du_jour_attente()
        _nb_m, _nb_v = len(_membres), len(_visiteurs)
        _ok = _ko = 0
        # v7.13.2 — les rappels 🔔 de la ronde sont comptés AUSSI équipe par
        # équipe (l équipe du membre, connue par son MatLoc) : chaque équipe
        # verra SES rappels partis, pas ceux du diocèse.
        _eq_ok, _eq_ko = {}, {}
        for _ab in database.push_abonnements_actifs():
            try:
                (_aid, _cle, _mat, _jn, _endpoint, _p256dh, _auth) = _ab
                # v7.13.2 — l équipe du membre abonné (pour compter SES rappels)
                _eq_abo = None
                if _mat:
                    try:
                        _eq_abo = database.fiche_membre_chaine(_mat)[0]
                    except Exception:
                        _eq_abo = None
                _en_attente = True
                if _mat:
                    _en_attente = not database.dizaine_deja_pointee(_mat)
                elif _jn:
                    _en_attente = not bool(c.execute(
                        """SELECT 1 FROM dizaines_journal
                           WHERE type='visiteur' AND jour=? AND jrnais=? LIMIT 1""",
                        (_jour, int(_jn))).fetchone())
                if not _en_attente:
                    continue            # il/elle a prié : pas de rappel
                _lien = URL_ESPACE_SPIRITUEL + "/?espace=1"
                if _mat:
                    _lien += "&matloc=" + urllib.parse.quote(str(_mat))
                # v7.27.4 — LE RAPPEL RAMÈNE CHEZ SOI : l'appareil du visiteur
                # retient la clé de son espace (v7.27.4, table
                # visiteur_appareils) — la notification porte ?vis=… et le
                # téléphone s'ouvre SUR son espace personnel, pas sur le fil.
                elif _jn:
                    try:
                        _vis_ronde = database.visiteur_appareil_cle_active(_cle)
                        if _vis_ronde:
                            _lien += "&vis=" + urllib.parse.quote(str(_vis_ronde))
                    except Exception:
                        pass
                if push_envoyer_un(
                        _ab, "📿 Ta dizaine du jour t'attend",
                        "Un petit rappel fraternel : l'intention du prochain "
                        f"compte sur toi — ronde de {_rdv}. "
                        "Que la Vierge Marie veille sur toi! 🙏",
                        _lien):
                    _ok += 1
                    if _eq_abo:
                        _eq_ok[_eq_abo] = _eq_ok.get(_eq_abo, 0) + 1
                else:
                    _ko += 1
                    if _eq_abo:
                        _eq_ko[_eq_abo] = _eq_ko.get(_eq_abo, 0) + 1
            except Exception as e:
                _ko += 1
                logger.warning(f"rondes : abonnement #{_ab[0]} — {e!r}")
        # v7.13.3 — LA RONDE PARLE AUSSI SUR TELEGRAM : chaque compte
        # apparié (« /start <MatLoc> » une fois pour toutes) reçoit le même
        # rappel fraternel, sans aucun tap — et rien d'autre que lui : les
        # publications restent au chat des responsables, les boîtes des
        # membres ne reçoivent jamais rien d'autre. Les envois sont comptés
        # avec les push, équipe par équipe (même miroir que la v7.13.2).
        try:
            for (_cid_tg, _mat_tg, _nom_tg) in database.telegram_liaisons_actifs():
                try:
                    if not _mat_tg or database.dizaine_deja_pointee(_mat_tg):
                        continue
                    _eq_tg = None
                    try:
                        _eq_tg = database.fiche_membre_chaine(_mat_tg)[0]
                    except Exception:
                        _eq_tg = None
                    _lien_t = (URL_ESPACE_SPIRITUEL
                               + "/?espace=1&matloc="
                               + urllib.parse.quote(str(_mat_tg)))
                    _salut = ("Bonjour " + str(_nom_tg or "") + " 🙏"
                              if _nom_tg else "Bonjour 🙏")
                    if telegram_envoyer_chat(
                            _cid_tg,
                            _salut + "\n"
                            "Un petit rappel fraternel : ta dizaine du jour "
                            "t'attend 🌹\n"
                            "Ouvre ton Espace tout prêt :\n\n" + _lien_t
                            + "\n\n"
                            "Que la Vierge Marie veille sur toi! 🙏"):
                        _ok += 1
                        if _eq_tg:
                            _eq_ok[_eq_tg] = _eq_ok.get(_eq_tg, 0) + 1
                    else:
                        _ko += 1
                        if _eq_tg:
                            _eq_ko[_eq_tg] = _eq_ko.get(_eq_tg, 0) + 1
                except Exception as e:
                    _ko += 1
                    logger.warning(f"rondes : telegram {_cid_tg} — {e!r}")
        except Exception as e:
            logger.warning(f"rondes : boucle telegram — {e!r}")
        database.dizaines_ronde_completer(
            _jour, _rdv, datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
            _nb_m, _nb_v, _ok, _ko)
        # v7.13.2 — la ronde vécue ÉQUIPE PAR ÉQUIPE : la liste d attente de
        # chaque équipe (membres + visiteurs accueillis par ses intentions)
        # et ses rappels 🔔 partis sont notés à part — la bannière d une
        # équipe parle de l équipe, jamais du diocèse.
        try:
            _servie_le = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
            for (_tid,) in c.execute("SELECT id FROM equipes").fetchall():
                _mt_eq, _vt_eq = database.dizaines_du_jour_attente(
                    equipe_id=_tid)
                database.dizaines_ronde_equipe_completer(
                    _jour, _rdv, _tid, _servie_le, len(_mt_eq), len(_vt_eq),
                    _eq_ok.get(_tid, 0), _eq_ko.get(_tid, 0))
        except Exception as e:
            logger.warning(f"rondes par équipe : {e!r}")
        logger.info(f"rondes : {_rdv} servie — {_nb_m} membre(s) et "
                    f"{_nb_v} visiteur(s) en attente, {_ok} push parti(s)")
    except Exception as e:
        logger.warning(f"rondes des dizaines : {e!r}")
