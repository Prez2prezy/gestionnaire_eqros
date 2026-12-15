# ====================================================================
# scripts/test_v7264.py — LE BANC D'ÉPREUVE v7.26.4 (fonctionnel)
# LA CARTE « 🔔 ME RAPPELER MA DIZAINE SUR MON TÉLÉPHONE » VIT AU GRAND
#  JOUR — le mot de la maison : « il faut revoir son fonctionnement —
#  il m'est avis qu'il n'est pas opérationnel. Il vaut mieux traiter
#  avant de filmer! ».
#  Le diagnostic : le oui était lancé DANS LE NOIR (aucune preuve avant
#  la prochaine ronde), les rondes ne frappaient que si quelqu'un
#  visitait l'application (lazy cron), et le mot « reviens un peu plus
#  tard » mentait quand le token Telegram n'était pas branché.
#  Le geste v7.26.4 : ① LA PREUVE IMMÉDIATE (push de bienvenue au moment
#  du oui — app.py → services.push_bienvenue) ; ② LA CHAÎNE EN DIRECT
#  (services.rondes_etat_texte lu par la carte : ronde servie, rappels
#  partis, prochaine à venir) ; ③ LA VÉRITÉ SUR TELEGRAM (« pas encore
#  branché sur cette maison ») ; ④ LE GRELON scripts/rondes_cron.py qui
#  fait frapper les rondes à l'heure sans aucune visite (crontab).
# Banc : sources au peigne fin + fonctions vraies sur une base sqlite de
# laboratoire (faux streamlit enregistreur) + régressions v7.26.3/26.1.
# Lance : python3 scripts/test_v7264.py (depuis le dossier app)
# ====================================================================
import importlib.util
import os
import sys
import types

# ── LE FAUX STREAMLIT ENREGISTREUR ─────────────────────────────────
_RENDER = []


class _SessionState(dict):
    def get(self, cle, defaut=None):
        return dict.get(self, cle, defaut)

    def pop(self, cle, defaut=None):
        return dict.pop(self, cle, defaut) if cle in dict.keys(self) else defaut


_session = _SessionState()


def _cache_pass(fn=None, *args, **kwargs):
    if fn is None:
        def _deco(f):
            return f
        return _deco
    return fn


class _FauxSt(types.ModuleType):
    secrets = {}
    query_params = {}
    session_state = _session

    def markdown(self, texte, *a, **k):
        _RENDER.append(str(texte))

    def caption(self, *a, **k):
        pass

    def info(self, *a, **k):
        pass

    def success(self, *a, **k):
        pass

    def warning(self, *a, **k):
        pass

    def error(self, *a, **k):
        pass

    def expander(self, *a, **k):
        class _E:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False
        return _E()

    def columns(self, n, *a, **k):
        return [_Col() for _ in range(int(n))]

    def radio(self, *a, **k):
        return 0

    def download_button(self, *a, **k):
        return False

    def button(self, *a, **k):
        return False

    def rerun(self):
        raise RuntimeError("rerun (interdit au banc)")


class _Col:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


_faux_st = _FauxSt("streamlit")
_faux_st.cache_resource = _cache_pass
_faux_st.cache_data = _cache_pass
sys.modules["streamlit"] = _faux_st

# ── LA BASE DE LABORATOIRE (aucune base de la maison n'est touchée) ─
DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7264_")
os.chdir(DOSSIER)
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, APP)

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


def lire(chemin):
    import io
    with io.open(os.path.join(APP, chemin), "r", encoding="utf-8") as f:
        return f.read()


def importer_vue():
    _spec = importlib.util.spec_from_file_location(
        "vue_v7264", os.path.join(APP, "views/view_espace_membre.py"))
    _vue = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_vue)
    return _vue


# ── IMPORT (la base de laboratoire naît ici, par database) ──────────
import database  # noqa: E402
from database import c, commit_and_sync  # noqa: E402
import services  # noqa: E402

_vue = lire("views/view_espace_membre.py")
_vue_app = lire("app.py")
_vue_services = lire("services.py")

print("\n=== 1. LES SOURCES AU PEIGNE FIN : PLUS DE OUI DANS LE NOIR ===")
ok('_VERSION_APPLI = "v7.27.3"' in _vue,
   "la constante de version est v7.27.3 (au moins v7.27.0 — les bancs "
   "vieillissent en vert)")
ok("v7.26.4 : LA CARTE « 🔔 ME RAPPELER MA DIZAINE » VIT AU GRAND JOUR" in _vue,
   "l'entête du fichier porte le journal de la version")
ok("from services import rondes_etat_texte" in _vue,
   "la carte lit l'état vivant des rondes (la chaîne en direct)")
ok("n'est pas encore branché" in _vue and "sur cette maison" in _vue,
   "le mot Telegram honnête est posé (plus de « reviens un peu plus tard »)")
ok("🔔 Me rappeler ma dizaine sur mon téléphone" in _vue,
   "la carte des rappels garde son nom (régression)")
ok("def push_bienvenue" in _vue_services and "LA PREUVE IMMÉDIATE" in _vue_services,
   "services.push_bienvenue est posée (la preuve immédiate)")
ok("def rondes_etat_texte" in _vue_services,
   "services.rondes_etat_texte est posée (la chaîne en direct)")
ok("push_bienvenue" in _vue_app and "LA PREUVE IMMÉDIATE" in _vue_app,
   "app.py envoie la preuve au moment du oui (?push_abo=…)")
ok("def push_abonnement_row_de_cle" in lire("database.py"),
   "database.push_abonnement_row_de_cle est posée (la ligne complète)")
ok("os.path.dirname(os.path.dirname(os.path.abspath(__file__)))" in lire("scripts/rondes_cron.py"),
   "le grelon rondes_cron.py est posé et pointe la maison (crontab)")

print("\n=== 2. LA VUE VIVANTE S'IMPORTE ===")
VUE = importer_vue()
ok(str(VUE._VERSION_APPLI).startswith("v7.27"),
   "la vue vivante lit la ligne v7.27 (au moins v7.27.0)")
ok(callable(VUE._carte_rappels_dizaine), "_carte_rappels_dizaine vit")

print("\n=== 3. ÉPREUVE A — LA LIGNE COMPLÈTE DE L'ABONNEMENT ===")
ok(database.push_abonnement_enregistrer("M:TEST01", "https://fcm.googleapis.com/fcm/send/essai",
                                        "cle-p256dh", "cle-auth", matloc="matloc01"),
   "l'abonnement s'enregistre sur la base de laboratoire")
_row = database.push_abonnement_row_de_cle("M:TEST01")
ok(_row is not None and len(_row) == 7,
   "push_abonnement_row_de_cle rend la ligne complète (7 champs)")
ok(_row is not None and _row[1] == "M:TEST01" and str(_row[2]).upper() == "MATLOC01",
   "la ligne porte la clé du lecteur et le MatLoc en majuscules")
ok(database.push_abonnement_row_de_cle("N:inconnu") is None,
   "une clé inconnue rend None (jamais d'exception)")
ok(database.push_abonnement_de_cle("M:TEST01") == 1,
   "l'ancienne lecture oui/non vit toujours (régression v7.12.0)")

print("\n=== 4. ÉPREUVE B — LA PREUVE IMMÉDIATE (push de bienvenue) ===")
_envoyes = []
services.push_envoyer_un = lambda abo, titre, corps, lien="/?espace=1": (
    _envoyes.append((titre, corps, lien)) or True)
ok(services.push_bienvenue("M:TEST01", "matloc01") is True,
   "push_bienvenue part quand le téléphone vient de dire oui")
ok(len(_envoyes) == 1 and "C'est noté" in _envoyes[0][0],
   "le titre de la preuve dit « C'est noté »")
ok(len(_envoyes) == 1 and "06h00" in _envoyes[0][1] and "21h00" in _envoyes[0][1],
   "le corps annonce les 4 rondes (06h00 · 12h00 · 18h00 · 21h00)")
ok(len(_envoyes) == 1 and "MATLOC01" in _envoyes[0][2],
   "le lien de la preuve porte le MatLoc du membre")
_envoyes.clear()
ok(services.push_bienvenue("N:personne") is False,
   "sans abonnement, la preuve se tait (False) sans casser la page")
services.push_envoyer_un = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("canal blessé"))
ok(services.push_bienvenue("M:TEST01") is False,
   "un canal blessé rend False — jamais d'exception vers la page")
services.push_envoyer_un = lambda abo, titre, corps, lien="/?espace=1": True

print("\n=== 5. ÉPREUVE C — LA CHAÎNE EN DIRECT (état des rondes) ===")
_txt_vide = services.rondes_etat_texte()
ok("premier passage" in _txt_vide,
   "base sans ronde : « la chaîne attend son premier passage »")
from datetime import datetime as _dt
_jour = _dt.utcnow().strftime("%Y-%m-%d")
_hier = _dt.utcfromtimestamp(_dt.utcnow().timestamp() - 86400).strftime("%Y-%m-%d")
ok(database.dizaines_ronde_reserver(_jour, "12:00"),
   "la ronde de 12:00 se réserve (mécanique v7.12.0 intacte)")
ok(database.dizaines_ronde_reserver(_jour, "12:00") is False,
   "la même ronde ne se réserve pas deux fois (jamais de double envoi)")
ok(database.dizaines_ronde_completer(_jour, "12:00", _jour + " 12:00:03",
                                     2, 1, 3, 1),
   "la ronde se complète (comptages notés)")
_txt_jour = services.rondes_etat_texte()
ok("La chaîne vit" in _txt_jour and "12:00" in _txt_jour,
   "aujourd'hui : « La chaîne vit — ronde de 12:00 servie »")
ok("4 rappels partis" in _txt_jour,
   "les rappels partis sont comptés (3 push ok + 1 ko = 4)")
ok("prochaine ronde à" in _txt_jour,
   "la prochaine ronde est annoncée à l'œil du fidèle")
ok(database.dizaines_ronde_reserver(_hier, "21:00")
   and database.dizaines_ronde_completer(_hier, "21:00", _hier + " 21:00:02", 1, 0, 1, 0),
   "une ronde d'hier est semée pour l'épreuve du passé")
_txt_passe = services.rondes_etat_texte()
ok("La chaîne vit" in _txt_passe,
   "une ronde servie aujourd'hui passe AVANT le souvenir d'hier")
_c = c.execute("DELETE FROM dizaines_rondes WHERE jour=?", (_jour,))
commit_and_sync()
_txt_passe = services.rondes_etat_texte()
ok("Dernière ronde servie" in _txt_passe and "21:00" in _txt_passe,
   "sans ronde aujourd'hui : la dernière servie porte son jour (jj/mm)")

print("\n=== 6. ÉPREUVE D — TELEGRAM SANS TOKEN : LA VÉRITÉ, PAS LE SILENCE ===")
ok(services.telegram_token() is None,
   "sans secret posé, telegram_token rend None (faux streamlit)")
ok(services.telegram_bot_nom() is None,
   "telegram_bot_nom ne part pas au réseau sans token (None)")

print("\n=== 7. ÉPREUVE E — LE GRELON (rondes_cron.py) ===")
_spec_cron = importlib.util.spec_from_file_location(
    "rondes_cron_banc", os.path.join(APP, "scripts/rondes_cron.py"))
_cron = importlib.util.module_from_spec(_spec_cron)
_spec_cron.loader.exec_module(_cron)
_capt = {"publi": 0, "rondes": 0, "tg": 0}
services.executer_publications_programmees = lambda: (
    _capt.__setitem__("publi", _capt["publi"] + 1) or 2)
services.executer_rondes_dizaines = lambda force=False: (
    _capt.__setitem__("rondes", _capt["rondes"] + 1))
services.telegram_recolter_liaisons = lambda force=False: (
    _capt.__setitem__("tg", _capt["tg"] + 1))
_faits = _cron.servir()
ok(_capt["publi"] == 1 and _capt["rondes"] == 1 and _capt["tg"] == 1,
   "une passe du grelon visite les trois maisons (publications, rondes, Telegram)")
ok(len(_faits) == 3 and "2 publiée(s)" in _faits[0],
   "le grelon note ses mots pour le journal")
def _publi_blessee():
    raise RuntimeError("base dort")


def _ronde_blessee(force=False):
    raise RuntimeError("base dort")


services.executer_publications_programmees = _publi_blessee
services.executer_rondes_dizaines = _ronde_blessee
_faits = _cron.servir()
ok(_capt["tg"] == 2,
   "des maisons blessées n'empêchent pas les autres de tourner (aucune exception au crontab)")

print("\n=== 8. LES RÉGRESSIONS TIENNENT ENCORE ===")
ok("Aucune équipe n’est" in _vue and "la chaîne de prière vous attend" in _vue,
   "la carte des intentions garde son mot d'attente (v7.26.3)")
ok("cotis_decl_tous" in _vue,
   "le « 💰 Tout régler » vit toujours (v7.26.1)")
ok("DEPLIANT_OUVERT" in _vue,
   "le dépliant de la rentrée vit toujours (v7.26.2)")
import py_compile  # noqa: E402
for _f in ("views/view_espace_membre.py", "services.py", "database.py",
           "app.py", "scripts/rondes_cron.py", "scripts/test_v7264.py"):
    try:
        py_compile.compile(os.path.join(APP, _f), doraise=True)
        ok(True, f"compile sans un pli : {_f}")
    except Exception as _e:
        ok(False, f"compile sans un pli : {_f} — {_e!r}")

print(f"\n{'='*66}\nBANC v7.26.4 — {_OK} ✅ / {len(_ERR)} ❌")
if _ERR:
    print("LES ÉPREUVES BLESSÉES :")
    for _e in _ERR:
        print(f"  ❌ {_e}")
    sys.exit(1)
print("La carte « 🔔 Me rappeler ma dizaine » vit au grand jour — traité avant de filmer!")
