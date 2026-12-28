# ====================================================================
# scripts/test_v7281.py — LE BANC D'ÉPREUVE v7.28.1 (fonctionnel)
# ➕ « AJOUT MEMBRE » — la note du user du 28 décembre : la fiche
#  d'ajout s'appelait « ➕ Nouveau membre », alors que la v7.28.0 vient
#  de séparer l'AJOUT (tout membre, Ancien comme Nouveau) de la mention
#  « Nouveau » (première année pastorale). Le nom d'hier contredisait
#  la règle du jour.
#  1. la fiche s'appelle « ➕ Ajout membre » ;
#  2. l'ancien nom a quitté la vue, le docstring et le README courant ;
#  3. la structure v7.28.0 est intacte : bouton d'ajout, Statut au
#     1er rang, les deux branches du champ « N° méditation ».
# Lance : python3 scripts/test_v7281.py (depuis le dossier app)
# ====================================================================
import os
import sys
import types

# ── LE FAUX STREAMLIT ENREGISTREUR (comme le banc v7.28.0) ─────────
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

    def success(self, texte, *a, **k):
        _RENDU.append(str(texte))

    def error(self, *a, **k):
        pass

    def button(self, *a, **k):
        return False

    def columns(self, n, *a, **k):
        return [_Col() for _ in range(n)]

    def expander(self, *a, **k):
        return _Col()


class _Col:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __getattr__(self, nom):
        def _rien(*a, **k):
            pass
        return _rien


_faux_st = _FauxSt("streamlit")
_faux_st.cache_resource = _cache_pass
_faux_st.cache_data = _cache_pass
sys.modules["streamlit"] = _faux_st

# ── LA BASE DE LABORATOIRE (aucune base de la maison n'est touchée) ─
DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7281_")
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
import database  # noqa: E402,F401
import views.view_equipe as ve  # noqa: E402,F401

_vue = lire("views/view_equipe.py")
_esv = lire("views/view_espace_membre.py")
_readme = lire("README.md")
_database = lire("database.py")

# La fiche d'ajout entière (du titre à la pose en base)
_i_deb = _vue.find('st.markdown("---\\n#### ➕ Ajout membre")')
_i_fin = _vue.find('st.success(f"Ajouté ! MatLoc', _i_deb)
_ajout = _vue[_i_deb:_i_fin]
_i_form = _ajout.find('st.form("form_ajout_eq")')
_form_bas = _ajout[_i_form:]
_i_boutons = _form_bas.find("col1, col2 = st.columns(2)")

print("\n=== 1. LA VERSION MONTÉE, LE JOURNAL GRAVÉ ===")
ok('_VERSION_APPLI = "v7.28.1"' in _esv,
   "la constante de version est v7.28.1")
ok("### 104. v7.28.1" in _readme,
   "le journal porte l'entrée 104 (v7.28.1)")
ok("### 103. v7.28.0" in _readme,
   "l'entrée 103 (v7.28.0) reste gravée — le journal ne réécrit pas")

print("\n=== 2. LA FICHE S'APPELLE « ➕ AJOUT MEMBRE » ===")
ok(_i_deb >= 0 and _i_form > 0, "la fiche « ➕ Ajout membre » est localisée")
ok("Nouveau membre" not in _vue,
   "l'ancien nom « Nouveau membre » a quitté view_equipe.py tout entier")
ok("posé dans « ➕ Ajout membre » (espace équipe)" in _readme,
   "la fiche du champ « Statut » (README) porte le nouveau nom")
ok("« ➕ Ajout membre » / « 👤 Mes membres »" in _database,
   "le docstring de database.py porte le nouveau nom")

print("\n=== 3. LA STRUCTURE v7.28.0 EST INTACTE ===")
ok('if st.button("➕ Ajouter un membre", key="btn_ajout_eq")' in _vue,
   "le bouton « ➕ Ajouter un membre » garde son rang")
_i_statut = _ajout.find("statut_mention = st.selectbox(")
ok(_i_statut >= 0 and _i_statut < _i_form,
   "le « Statut » vit toujours AU-DESSUS de st.form (1er rang)")
ok('["Ancien", "Nouveau"]' in _ajout[:_i_form],
   "le « Statut » porte ses deux voies, « Ancien » d'abord")
ok("statut_mention = st.selectbox" not in _form_bas[:_i_boutons],
   "aucun « Statut » dans le bas du formulaire (l'ancien est resté parti)")
ok('if statut_mention == "Ancien":' in _form_bas[:_i_boutons],
   "la branche « Ancien » (champ libre) est intacte")
_branche = _form_bas[_form_bas.find('if statut_mention == "Ancien":'):]
_seg_nouveau = _branche.split("else:", 1)[1]
ok("st.selectbox(" in _seg_nouveau
   and '"N° méditation (dans la réserve)"' in _seg_nouveau,
   "la branche « Nouveau » (le tiroir de la réserve) est intacte")
ok("l'habitude est respectée" in _ajout[:_i_form],
   "l'aide du « Statut » raconte toujours la règle des deux voies")

print("\n================ BILAN v7.28.1 ================")
print(f"  {_OK} ✅  /  {len(_ERR)} ❌")
if _ERR:
    print("  ÉCHECS :")
    for e in _ERR:
        print("   -", e)
    sys.exit(1)
print("  Le banc v7.28.1 est au vert.")
