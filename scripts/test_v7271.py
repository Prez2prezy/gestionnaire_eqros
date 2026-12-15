# ====================================================================
# scripts/test_v7271.py — LE BANC D'ÉPREUVE v7.27.1 (fonctionnel)
# L'EXCEPTION « STE THÉRÈSE D'AVILA » — ÉCRITE À LA RÈGLE DE LA MAISON.
#  Le mot du user : « Je voulais m'essayer au codage et je me suis
#  entremêlé les pinceaux. Je voulais faire une exception sur le maximum
#  des membres des équipes de la paroisse "Ste Thérèse d'Avila" comme
#  pour Notre Dame de l'Assomption. J'ai agi dans le main directement. »
#  Le déploiement du cloud a buté sur deux écueils du codage à la main :
#  ① « else » portant une condition — Python ne l'entend pas, c'est
#  « elif » qui porte ; ② « Ste » à majuscules cherché dans un nom déjà
#  raboté en minuscules — une condamnation à ne jamais trouver.
#  Le geste v7.27.1 : get_max_membres gagne l'exception jumelle de NDA
#  Koumassi — « thérèse » (ou « therese » sans accent) dans le nom de la
#  paroisse → 20 places, comme NDA. Tolérant aux orthographes
#  (« Sainte-Thérèse », « Ste Thérèse d'Avila », « Sainte Therese »),
#  à la façon décidée par la maison ; le README raconte la leçon (§97).
# Banc : sources au peigne fin + épreuve VRAIE de get_max_membres sur une
# base sqlite de laboratoire (faux streamlit enregistreur) + régressions.
# Lance : python3 scripts/test_v7271.py (depuis le dossier app)
# ====================================================================
import os
import sys
import types

# ── LE FAUX STREAMLIT ENREGISTREUR ─────────────────────────────────
_RENDU = []


class _SessionState(dict):
    def get(self, cle, defaut=None):
        return dict.get(self, cle, defaut)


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
        _RENDU.append(str(texte))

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

    def write(self, *a, **k):
        pass


_faux_st = _FauxSt("streamlit")
_faux_st.cache_resource = _cache_pass
_faux_st.cache_data = _cache_pass
sys.modules["streamlit"] = _faux_st

# ── LA BASE DE LABORATOIRE (aucune base de la maison n'est touchée) ─
DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7271_")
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


# ── IMPORT (la base de laboratoire naît ici, par database) ──────────
import database  # noqa: E402
from database import c, commit_and_sync  # noqa: E402
import services  # noqa: E402

_services = lire("services.py")
_vue = lire("views/view_espace_membre.py")
_readme = lire("README.md")

print("\n=== 1. LA RÈGLE ÉCRITE À LA RÈGLE DE LA MAISON ===")
ok('elif "thérèse" in nom_paroisse or "therese" in nom_paroisse:' in _services,
   "l'exception porte par « elif » (jamais « else » avec une condition)")
ok("return 20" in _services.split('elif "thérèse"')[1][:300],
   "Ste Thérèse d'Avila reçoit les mêmes 20 places que NDA Koumassi")
ok('"Ste" in nom_paroisse' not in _services,
   "aucune majuscule cherchée dans un nom raboté en minuscules (le piège №2)")
ok('ou « therese » sans' in _services,
   "la règle dit sa tolérance : accentrée et non accentrée")
ok('_VERSION_APPLI = "v7.27.3"' in _vue,
   "la constante de version est v7.27.3 (les bancs vieillissent en vert)")
ok("### 97. v7.27.1" in _readme, "le README raconte la leçon (section 97)")
ok('_VERSION_APPLI = "v7.27.3"' in lire("scripts/test_v7270.py"),
   "le banc v7.27.0 accepte la maison v7.27.3 (les bancs vieillissent en vert)")

print("\n=== 2. ÉPREUVE VRAIE — get_max_membres SUR LA BASE DE LABORATOIRE ===")
# les paroisses du banc : toutes les orthographes du monde, comme chez le user
_paroisses = [
    (1, "Saint-Joseph", "Bassam Centre"),                # la règle commune
    (2, "Notre-Dame de la Paix", "Moossou"),             # la règle commune
    (3, "Sainte-Thérèse", "Petit Paris"),                # le nom de la base
    (4, "Ste Thérèse d'Avila", "Grand-Bassam"),          # le libellé du user
    (5, "Sainte Therese d'Avila", "Petit Paris"),        # sans accent, sans trait d'union
    (6, "Notre Dame de l'Assomption", "Koumassi"),       # l'exception d'origine (orthographe qui matche : sans trait d'union)
]
for pid, nom, commune in _paroisses:
    c.execute("INSERT INTO paroisses (id, nom, commune) VALUES (?,?,?)",
              (pid, nom, commune))
_equipes = []
for pid in (1, 2, 3, 4, 5, 6):
    c.execute("""INSERT INTO equipes (id, nom_equipe, responsable, bureau,
                                     paroisse_id)
                 VALUES (?,?,?,?,?)""",
              (pid, f"Équipe du banc {pid}", "Resp. banc", None, pid))
commit_and_sync()

ok(services.get_max_membres(1) == 12, "Saint-Joseph (Bassam Centre) reste à 12")
ok(services.get_max_membres(2) == 12, "Notre-Dame de la Paix (Moossou) reste à 12")
ok(services.get_max_membres(3) == 20,
   "« Sainte-Thérèse » (le nom de la base) monte à 20")
ok(services.get_max_membres(4) == 20,
   "« Ste Thérèse d'Avila » (le libellé du user) monte à 20")
ok(services.get_max_membres(5) == 20,
   "« Sainte Therese d'Avila » (sans accent) monte à 20 aussi")
ok(services.get_max_membres(6) == 20,
   "« Notre Dame de l'Assomption » (Koumassi) garde ses 20 (régression v7.x — "
   "NB : la règle NDA cherche « notre dame » avec espace, sans trait d'union)")
ok(services.get_max_membres(999999) == 12,
   "une équipe sans paroisse connue retombe à la règle commune (12)")
# le piège №2 éprouvé pour de vrai : « Sainte-Thérèse » ne contient pas « ste »
ok("ste" not in "sainte-thérèse",
   "démonstration : la syllabe « ste » n'existe pas dans « sainte-thérèse »")

print("\n=== 3. LES RÉGRESSIONS TIENNENT ENCORE ===")
ok('"notre dame" in nom_paroisse and "assomption" in nom_paroisse and "koumassi" in commune' in _services,
   "la règle NDA Koumassi garde sa triple garde (nom, dédicace, commune)")
ok("SOURCE UNIQUE" in _services,
   "get_max_membres reste la source unique (remplace les copies divergentes)")
ok("publier_soumission" in _services and "INSERT INTO galerie_plus" in _services,
   "la chaîne v7.27.0 (Galerie + au SAS) vit toujours dans services.py")
import py_compile  # noqa: E402
for _f in ("services.py", "views/view_espace_membre.py", "app.py",
           "database.py", "scripts/test_v7271.py", "scripts/test_v7270.py"):
    try:
        py_compile.compile(os.path.join(APP, _f), doraise=True)
        ok(True, f"compile sans un pli : {_f}")
    except Exception as _e:
        ok(False, f"compile sans un pli : {_f} — {_e!r}")

print(f"\n{'='*66}\nBANC v7.27.1 — {_OK} ✅ / {len(_ERR)} ❌")
if _ERR:
    print("LES ÉPREUVES BLESSÉES :")
    for _e in _ERR:
        print(f"  ❌ {_e}")
    sys.exit(1)
print("Ste Thérèse d'Avila a ses 20 places — écrites en elif, en minuscules, "
      "éprouvées. Le pinceau du user est démêlé. 📿")
