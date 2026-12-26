# ====================================================================
# scripts/test_v7262.py — LE BANC D'ÉPREUVE v7.26.2 (la vue au peigne fin)
# LA RUBRIQUE « 🙏 VOS INTENTIONS À UNE ÉQUIPE » REPREND SA PLACE À L'ŒIL —
#  le retour de la maison : « elle a disparu sinon a été aplatie ».
#  Le dépliant, revenu dans le fil en v7.26.1 DÉPLIÉ (rentrée pastorale),
#  noyait la rubrique des intentions sous ses ~3 500 px (mesure réelle :
#  la carte dorée des intentions dormait à ~3 645 px du haut de l'Accueil).
#  Le geste v7.26.2 : DEPLIANT_OUVERT repasse à False — le dépliant se
#  présente PLIÉ À L'ARRIVÉE (une carte, qui s'ouvre d'un clic), l'Accueil
#  redevient court : bienvenue → dépliant plié → 🙏 intentions → 🕯️ dizaine
#  → fil. Aucun autre pixel ne bouge.
# Banc : sources au peigne fin + vue importée avec le faux streamlit +
# ordre exact des appels dans la branche publique + les régressions v7.26.1
# (le Tout régler, le retrait du Tutoriel) toujours vivantes.
# Lance : python3 scripts/test_v7262.py (depuis le dossier app)
# ====================================================================
import importlib.util
import os
import sys
import types

# Le faux streamlit : database.py importe st.cache_resource au branchement
# du banc (la base reste en dossier temporaire et ne s'ouvre jamais).
_faux_st = types.ModuleType("streamlit")
_faux_st.secrets = {}
_faux_st.query_params = {}


def _cache_resource(fn=None, *args, **kwargs):
    if fn is None:
        def _deco(f):
            return f
        return _deco
    return fn


_faux_st.cache_resource = _cache_resource
_faux_st.cache_data = _cache_resource
sys.modules["streamlit"] = _faux_st

DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7262_")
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


_vue = lire("views/view_espace_membre.py")

print("\n=== 1. L'INTERRUPTEUR DE LA RENTRÉE EST PASSÉ À FALSE ===")
ok("DEPLIANT_OUVERT = False" in _vue,
   "DEPLIANT_OUVERT est posé à False (le dépliant se présente plié)")
ok("DEPLIANT_OUVERT = True" not in _vue,
   "aucune seconde pose de l'interrupteur à True")
ok("la période de présentation (la rentrée pastorale) est finie" in _vue,
   "le commentaire du dépliant raconte le geste (la campagne est passée)")
ok("Repassez à True pour une nouvelle campagne" in _vue,
   "le mode d'emploi de la campagne suivante est écrit dans le code")

print("\n=== 2. LA VERSION DIT v7.27.0 ET SE RACONTE ===")
ok('_VERSION_APPLI = "v7.27.5"' in _vue,
   "la constante de version est v7.27.4 (au moins v7.27.0 — les bancs "
   "vieillissent en vert)")
ok("v7.26.2 : LA RUBRIQUE « 🙏 VOS INTENTIONS À UNE ÉQUIPE » REPREND SA PLACE" in _vue,
   "l'entête du fichier porte encore le journal de la v7.26.2")
ok("v7.26.3 : LA RUBRIQUE « 🙏 VOS INTENTIONS À UNE ÉQUIPE » NE S'EFFACE PLUS" in _vue,
   "l'entête du fichier porte le journal de la v7.26.3")
ok("elle a disparu sinon a été aplatie" in _vue,
   "le mot de la maison est cité dans l'entête")
ok("~3 500 px" in _vue and "~3 600 px" in _vue,
   "les mesures du naufrage sont consignées (le dépliant noyait la rubrique)")

print("\n=== 3. L'ORDRE DE L'ACCUEIL PUBLIC : DÉPLIANT → INTENTIONS → DIZAINE ===")
_branche = _vue.split("_depliant_mouvement(st.session_state.get(\"paroisse_origine\"))")[1]
_branche = _branche.split("        return")[0]
ok("_render_intentions_equipes(pid=pid_pub)" in _branche,
   "les intentions sont rendues dans la même branche que le dépliant")
ok(_branche.index("_render_intentions_equipes(pid=pid_pub)")
   < _branche.index("_render_dizaine_du_jour(est_membre=False)"),
   "les intentions précèdent « 🕯️ Un jour, une dizaine » (place d'antan)")
ok("diz_ouvert" in _branche and _branche.index("diz_ouvert")
   < _branche.index("_render_intentions_equipes(pid=pid_pub)"),
   "le livre ouvert garde sa règle : masquer les intentions pour prier")

print("\n=== 4. LA VUE VIVANTE : LES CONSTANTES PARLENT ===")
_spec = importlib.util.spec_from_file_location(
    "vue_v7262", os.path.join(APP, "views/view_espace_membre.py"))
_vue_vivante = importlib.util.module_from_spec(_spec)
try:
    _spec.loader.exec_module(_vue_vivante)
    ok(_vue_vivante.DEPLIANT_OUVERT is False,
       "la vue vivante lit DEPLIANT_OUVERT = False")
    ok(str(_vue_vivante._VERSION_APPLI).startswith("v7.27"),
       "la vue vivante lit la ligne v7.27 (au moins v7.27.0)")
    ok(callable(_vue_vivante._render_intentions_equipes),
       "_render_intentions_equipes vit toujours")
    ok(callable(_vue_vivante._depliant_mouvement),
       "_depliant_mouvement vit toujours (pliée, pas retirée)")
except Exception as _e:  # pragma: no cover
    ok(False, f"la vue s'importe sans faute — {repr(_e)}")

print("\n=== 5. LES RÉGRESSIONS v7.26.1 VIVENT ENCORE ===")
ok("RUBRIQUES_MEMBRE = [\"🏠 Actualités\", \"🕯️ Thème\", \"📿 Rosaire\", \"📅 Mes évènements\", \"🖼️ Galerie +\", \"📖 Archives\"]" in _vue,
   "le menu membre reste à 6 rubriques (Tutoriel retiré)")
ok("RUBRIQUES_PUBLIC = [\"🏠 Actualités\", \"📿 Rosaire\", \"🕯️ Thème\", \"🖼️ Galerie +\", \"📖 Archives\"]" in _vue,
   "le menu public reste à 5 rubriques (Tutoriel retiré)")
ok("_carte_porte_tutoriel" not in _vue and "_render_page_tutoriel" not in _vue,
   "aucun vestige du tutoriel textuel")
_panneau = _vue.split("def _panneau_declaration_membre")[1].split(
    "def _cases_memoire")[0]
ok("Tout régler" in _panneau,
   "le panneau du « 💰 Tout régler » vit toujours")
ok("cotis_declaration_poser" in _vue,
   "la déclaration unifiée (mensuelle + abonnement) vit toujours")
ok("intentions=False,  # v7.8.15 : retiré côté Membre" in _vue,
   "la règle v7.8.15 tient : les intentions restent réservées au public")
ok("CACHE_LIVRET" not in _vue,
   "le livret (hors de cette vue) n'est pas tiré par la vue")

print("\n=== 6. LA COMPILE DES SOURCES TOUCHÉES ===")
import py_compile  # noqa: E402
for _mod in ("views/view_espace_membre.py",
             "scripts/test_v7260.py",
             "scripts/test_v7261.py",
             "scripts/test_v7262.py"):
    try:
        py_compile.compile(os.path.join(APP, _mod), doraise=True)
        ok(True, f"compile sans faute : {_mod}")
    except Exception as _e:
        ok(False, f"compile sans faute : {_mod} — {repr(_e)}")

print(f"\n{'='*66}\nBANC v7.26.2 (actualisé v7.26.3) — {_OK} ✅ / {len(_ERR)} ❌")
if _ERR:
    print("ÉPREUVES MANQUÉES :")
    for _l in _ERR:
        print("  ❌", _l)
    sys.exit(1)
print("LA RUBRIQUE DES INTENTIONS A REPRIS SA PLACE À L'ŒIL. 🙏")
