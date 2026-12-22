# ====================================================================
# scripts/test_v7260.py — LE BANC D'ÉPREUVE v7.26.0
# LE GRAND CHANTIER DU TUTORIEL — LA FUSION : une seule porte.
#  Les réponses de la maison (11 décembre) : « une rubrique 🎓 Tutoriel
#  dans le menu de l'Espace, le contenu découverte absorbé, une seule
#  porte ». Le dépliant « 📿 Découvrez les Équipes du Rosaire ! » quitte
#  le fil de l'actualité et vit DANS la rubrique (Partie 1, mot pour
#  mot) ; les gestes des pages d'installation deviennent les étapes
#  dorées 1→6 de la Partie 2 (Android ⋮, iPhone Partager, capture du
#  diocèse, note du bouton « 📲 Installer l'application »). Le fil garde
#  la carte-porte dorée. Tout ce qui vivait à v7.25.4 vit encore :
#  le livret, sa cache, le pont de la vraie porte — intouchés.
# Banc : sources au peigne fin + vue importée avec le faux streamlit
# (la base loge une note et s'en va — jamais ouverte), indices ?r=
# éprouvés dans les deux menus, capture lue et décodée au magic bytes.
# Lance : python3 scripts/test_v7260.py (depuis le dossier app)
# ====================================================================
import importlib.util
import os
import re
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

DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7260_")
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
    with open(os.path.join(APP, chemin), encoding="utf-8") as f:
        return f.read()


print("\n=== 1. LA VERSION ET LA COMPILATION ===")
_vue = lire("views/view_espace_membre.py")
ok('_VERSION_APPLI = "v7.27.1"' in _vue, "la vue dit v7.27.1 (actualisée)")
ok('v7.25.4">' not in _vue, "aucune vieille version n'affiche à l'écran")
# Le livret et sa cache ne bougent PAS cette fois : rien à re-télécharger.
_livret = lire("static/livret_dizaine.html")
ok('const VERSION = "v7.25.4"' in _livret,
   "le livret reste v7.25.4 (aucune page à re-télécharger)")
_sw = lire("static/sw.js")
ok("CACHE_LIVRET = 'livret-v7254'" in _sw,
   "la cache du service worker reste livret-v7254 (le pont tient)")
import py_compile  # noqa: E402
for _mod in ("views/view_espace_membre.py", "database.py", "components.py",
             "app.py", "mysteres.py", "services.py", "stcompat.py",
             "scripts/gen_livret_hors_ligne.py"):
    try:
        py_compile.compile(os.path.join(APP, _mod), doraise=True)
        ok(True, f"compile sans faute : {_mod}")
    except Exception as _e:
        ok(False, f"compile sans faute : {_mod} — {repr(_e)}")

print("\n=== 2. LES DEUX MENUS — LA RUBRIQUE ENTRE DERNIÈRE ===")
MEMBRE_AVANT = ["🏠 Actualités", "🕯️ Thème", "📿 Rosaire", "📅 Mes évènements",
                "🖼️ Galerie +", "📖 Archives"]
PUBLIC_AVANT = ["🏠 Actualités", "📿 Rosaire", "🕯️ Thème", "🖼️ Galerie +",
                "📖 Archives"]
ok('RUBRIQUES_MEMBRE = ["🏠 Actualités", "🕯️ Thème", "📿 Rosaire", "📅 Mes évènements", "🖼️ Galerie +", "📖 Archives", "🎓 Tutoriel"]' in _vue,
   "le menu membre garde ses six rubriques puis « 🎓 Tutoriel »")
ok('RUBRIQUES_PUBLIC = ["🏠 Actualités", "📿 Rosaire", "🕯️ Thème", "🖼️ Galerie +", "📖 Archives", "🎓 Tutoriel"]' in _vue,
   "le menu public garde ses cinq rubriques puis « 🎓 Tutoriel »")
ok("_lire_nav(RUBRIQUES_MEMBRE)" in _vue and "_lire_nav(RUBRIQUES_PUBLIC)" in _vue,
   "les deux menus restent lus par l'URL (?r=..&s=..)")
# Les liens codés en dur ne bougent pas : l'index de Thème ne change pas.
ok('"?espace=1&nav=1&r=2"' in _vue and '&nav=1&r=1"' in _vue,
   "les liens codés en dur ?r=1 et ?r=2 (Thème) restent à leur place")
# ⚠️ les indices du pied de page : public 5, membre 6.
ok('"🎓 Tutoriel": 5' in _vue and '"🎓 Tutoriel": 6' in _vue,
   "le pied de page connaît les deux indices (public 5, membre 6)")
ok('("🎓 Tutoriel", "Tutoriel")' in _vue,
   "le pied de page porte la sixième porte")
ok("les six rubriques de l'Espace" in _vue,
   "le docstring du pied dit « les six rubriques »")

print("\n=== 3. LE BANC VIVANT (la vue importée, indices éprouvés) ===")
_spec = importlib.util.spec_from_file_location(
    "vue_membre_banc_v7260", os.path.join(APP, "views", "view_espace_membre.py"))
_vue_vivante = importlib.util.module_from_spec(_spec)
sys.modules["vue_membre_banc_v7260"] = _vue_vivante
try:
    _spec.loader.exec_module(_vue_vivante)
    _banc_vivant = True
except Exception as _e:
    _banc_vivant = False
    ok(False, f"la vue s'importe avec le faux streamlit — {repr(_e)}")
if _banc_vivant:
    ok(True, "la vue s'importe avec le faux streamlit (base jamais ouverte)")
    # Les outils de la rubrique existent.
    ok(callable(getattr(_vue_vivante, "_render_page_tutoriel", None)),
       "l'outil de la rubrique existe : _render_page_tutoriel")
    ok(callable(getattr(_vue_vivante, "_carte_porte_tutoriel", None)),
       "la carte-porte existe : _carte_porte_tutoriel")
    ok(callable(getattr(_vue_vivante, "_decouverte_briques", None)),
       "les briques de découverte existent : _decouverte_briques")
    ok(callable(getattr(_vue_vivante, "_capture_tutoriel_b64", None)),
       "le lecteur de captures existe : _capture_tutoriel_b64")
    # Les indices, éprouvés dans le vrai dictionnaire du banc.
    _RM = _vue_vivante.RUBRIQUES_MEMBRE
    _RP = _vue_vivante.RUBRIQUES_PUBLIC
    ok(_RM[:6] == MEMBRE_AVANT and _RM[6] == "🎓 Tutoriel",
       "menu membre : les six premières places ne bougent pas, le Tutoriel est 7e")
    ok(_RP[:5] == PUBLIC_AVANT and _RP[5] == "🎓 Tutoriel",
       "menu public : les cinq premières places ne bougent pas, le Tutoriel est 6e")
    ok(_vue_vivante.RUBRIQUES_PUBLIC.index("🎓 Tutoriel") == 5
       and _vue_vivante.RUBRIQUES_MEMBRE.index("🎓 Tutoriel") == 6,
       "les indices du Tutoriel (5 public, 6 membre) répondent bien")
    # La lecture de l'URL, éprouvée : ?r=5 public → Tutoriel ; ?r=6 membre → Tutoriel.
    _vue_vivante.st.query_params = {"r": "5"}
    ok(_vue_vivante._lire_nav(_RP)[0] == "🎓 Tutoriel",
       "?r=5 côté public ouvre le Tutoriel")
    _vue_vivante.st.query_params = {"r": "6"}
    ok(_vue_vivante._lire_nav(_RM)[0] == "🎓 Tutoriel",
       "?r=6 côté membre ouvre le Tutoriel")
    for _i, _attendu in enumerate(PUBLIC_AVANT):
        _vue_vivante.st.query_params = {"r": str(_i)}
        if _vue_vivante._lire_nav(_RP)[0] != _attendu:
            ok(False, f"?r={_i} côté public ouvre toujours {_attendu}")
            break
    else:
        ok(True, "?r=0…4 côté public : toutes les anciennes portes à leur place")
    for _i, _attendu in enumerate(MEMBRE_AVANT):
        _vue_vivante.st.query_params = {"r": str(_i)}
        if _vue_vivante._lire_nav(_RM)[0] != _attendu:
            ok(False, f"?r={_i} côté membre ouvre toujours {_attendu}")
            break
    else:
        ok(True, "?r=0…5 côté membre : toutes les anciennes portes à leur place")
    _vue_vivante.st.query_params = {}
    # La capture du diocèse : lue, décodée, PNG réel.
    _cap = _vue_vivante._capture_tutoriel_b64("dizaine_du_jour.png")
    ok(bool(_cap), "la capture du diocèse est trouvée (images/tutoriel/dizaine_du_jour.png)")
    try:
        _octets = __import__("base64").b64decode(_cap)
        ok(_octets[:8] == b"\x89PNG\r\n\x1a\n" and len(_octets) > 10000,
           "la capture décodée est un vrai PNG (" + f"{len(_octets):,}".replace(",", " ") + " octets)")
    except Exception as _e:
        ok(False, f"la capture décodée est un vrai PNG — {repr(_e)}")
    ok(_vue_vivante._capture_tutoriel_b64("absente.png") == "",
       "une capture absente rend une chaîne vide (la page ne casse jamais)")

print("\n=== 4. LA FUSION — LE DÉPLIANT VIT DANS LA RUBRIQUE ===")
ok("_depliant_mouvement" not in _vue and "DEPLIANT_OUVERT" not in _vue,
   "l'ancien dépliant du fil n'existe plus (ni fonction, ni interrupteur)")
ok("def _decouverte_briques(paroisse_id=None):" in _vue,
   "les briques de découverte sont posées (contenu mot pour mot)")
for _titre in ("📜\", \"Qui sommes-nous ?", "⛪\", \"Comment ça marche ?",
               "🙏\", \"Deux temps de prière", "❤️\", \"Notre mission",
               "📖\", \"Ressources", "Voulez-vous rejoindre une équipe ?",
               "Fondé en 1955", "Dominique YOVAN", "chaîne de prière universelle",
               "i.ibb.co/wZxs04Pn/Ekip0.jpg", "i.ibb.co/PZPF16qV/Ekip2.jpg"):
    ok(_titre in _vue, f"la brique de découverte garde : {_titre[:34]}")
ok("return _corps" in _vue,
   "les briques rendent leur corps entier (plus de <details> à ouvrir)")

print("\n=== 5. LA RUBRIQUE ROUTE DES DEUX CÔTÉS ===")
ok(_vue.count('elif rub == "🎓 Tutoriel":') == 2,
   "la rubrique route dans les DEUX espaces (public + membre)")
ok("_render_page_tutoriel(paroisse_id=pid_pub, est_membre=False)" in _vue,
   "côté public : la page s'ouvre sur le contexte du visiteur")
ok("_render_page_tutoriel(paroisse_id=membre[11], est_membre=True,\n                              matloc=membre[3])" in _vue,
   "côté membre : le retour emporte la paroisse ET le matloc du fidèle")
ok("_carte_porte_tutoriel(st.session_state.get(\"paroisse_origine\"))" in _vue,
   "le fil de l'actualité pose la carte-porte (le dépliant n'y vit plus)")
ok("_decouverte_briques(paroisse_id)" in _vue,
   "la Partie 1 absorbe les briques de découverte")

print("\n=== 6. LES ÉTAPES DORÉES (les gestes des pages d'installation) ===")
ok("📱 Pose le raccourci Rosaire" in _vue.replace("📲", "📱"),
   "la Partie 2 annonce la pose du raccourci")  # libellé tolérant
ok("tuto-etape" in _vue and "tuto-num" in _vue and "tuto-touche" in _vue,
   "le style des étapes dorées est posé (bleu nuit, liseré or)")
ok(_vue.count('"tuto-etape"') >= 1 or _vue.count("'tuto-etape'") >= 1,
   "les étapes portent leur carte")
for _geste, _label in (("\"Ouvre cette page dans le navigateur\"", "étape 1 — le navigateur d'abord"),
                       ("Sur Android", "étape 2 — Android"),
                       ("Sur iPhone", "étape 3 — iPhone"),
                       ("Ajouter à l&#8217;écran d&#8217;accueil", "étape 4 — le geste de la pose"),
                       ("le raccourci prend son vrai visage", "étape 5 — le vrai visage"),
                       ("C&#8217;est tout", "étape 6 — c'est tout"),
                       ("WhatsApp, Instagram ou Facebook", "l'avertissement des veilles navigateurs"),
                       ("Installer l&#8217;application", "la note du bouton qui s'offre tout seul")):
    ok(_geste in _vue, _label)
ok("dizaine_du_jour.png" in _vue,
   "la capture du diocèse (ta dizaine du jour) illustre la clôture")
# Le style de la maison, éprouvé dans la page.
for _couleur in ("#1A237E", "#283593", "#FFD700", "#C9A227", "Georgia"):
    ok(_couleur in _vue.split("def _render_page_tutoriel")[1]
       .split("def _carte_porte_tutoriel")[0],
       f"la page porte la couleur de la maison {_couleur}")
# Jamais de nouvelle porte _blank dans les outils du Tutoriel.
_outils = _vue.split("def _capture_tutoriel_b64")[1].split("def _render_actualites")[0]
ok('target="_blank"' not in _outils,
   "aucun target=\"_blank\" dans les outils du Tutoriel (tout navigue en place)")
ok(_outils.count('target="_self"') == 2,
   "les deux liens du Tutoriel (clôture + carte-porte) naviguent dans l'onglet courant")

print("\n=== 7. LES PAGES D'INSTALLATION RESTENT AU SERVICE DES QR ===")
_inst = lire("static/install_rosaire.html")
ok("Ajouter à l'écran d'accueil" in _inst and "beforeinstallprompt" in _inst,
   "install_rosaire.html reste entier (les QR et flyers gardent leur porte)")
ok("Ouvrir dans le navigateur" in _inst,
   "l'avertissement des veilles navigateurs reste sur la page d'installation")
_inst_a = lire("static/install_rosaire_admin.html")
ok("install" in _inst_a.lower() or "Ajouter" in _inst_a,
   "install_rosaire_admin.html reste entier")

print("\n=== 8. LE PONT DE LA VRAIE PORTE — INTACT (v7.25.4) ===")
ok("const d = window.parent.document;" in _livret
   and "d.body.appendChild(a);" in _livret and "a.click();" in _livret,
   "la vraie porte du pont tient toujours (ancre posée, cliquée)")
ok('target="_blank"' not in _livret and "window.open" not in _livret,
   "aucun nouvel onglet dans le livret entier")
ok(_livret.count("🔗 Remettre mes journées dans la chaîne") == 2,
   "les deux portes du pont (couverture du pocket + remerciement)")

print("\n=== 9. LA CARTE-PORTE — UNE SEULE PORTE SUR LE FIL ===")
_porte = _vue.split("def _carte_porte_tutoriel")[1].split("def _render_actualites")[0]
ok("🎓 Ouvrir le Tutoriel" in _porte, "la carte porte son bouton doré")
ok('RUBRIQUES_PUBLIC.index("🎓 Tutoriel")' in _porte,
   "l'index de la porte est lu dans le vrai menu (jamais codé en dur)")
ok("Le Tutoriel t&#8217;attend" in _porte,
   "la carte invite en la langue de la maison")
ok("eqr-self" in _porte,
   "le bouton navigue par le même gestuel que le menu (eqr-self)")

print("\n=== BILAN ===")
print(f"  {_OK} épreuves réussies, {_ERR} échec(s)")
if _ERR:
    for _e in _ERR:
        print(f"  ❌ {e}" if False else f"  ❌ {_e}")
    sys.exit(1)
print("OK — le Tutoriel est posé, la fusion est faite, une seule porte.")
