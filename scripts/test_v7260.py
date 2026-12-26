# ====================================================================
# scripts/test_v7260.py — LE BANC D'ÉPREUVE v7.26.0, ACTUALISÉ v7.26.2
# LE TUTORIEL TEXTUEL PREND SA RETRAITE + LE « 💰 TOUT RÉGLER » DIT TOUT
# + LE DÉPLIANT REDEVIENT PLIÉ À L'ARRIVÉE (la rubrique « 🙏 Vos intentions
#  à une équipe » reprend sa place à l'œil — le retour de la maison :
#  « elle a disparu sinon a été aplatie »).
#  La demande de la maison : « retirer le tutoriel anciennement mis sur
#  l'espace » — la rubrique 🎓 (v7.26.0) quitte les menus, le routage, le
#  pied de page et le fil ; le dépliant « 📿 Découvrez les Équipes du
#  Rosaire ! » reprend sa place d'antan dans le fil (plié à volonté).
#  ET le panneau du « Tout régler » rassemble TOUTES les dettes (lignes
#  d'expéditions + mensuelle non déclarée + restant d'abonnement) — avant,
#  une seule ligne s'affichait. Tout ce qui vivait à v7.25.4 vit encore :
#  le livret, sa cache, le pont de la vraie porte — intouchés.
# Banc : sources au peigne fin + vue importée avec le faux streamlit
# (la base loge une note et s'en va — jamais ouverte), indices ?r=
# éprouvés dans les deux menus, le panneau du Tout régler au peigne fin.
# Lance : python3 scripts/test_v7260.py (depuis le dossier app)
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

DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7261_")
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
ok('_VERSION_APPLI = "v7.27.5"' in _vue,
   "la vue dit v7.27.4 (au moins v7.27.0 — les bancs vieillissent en vert)")
ok('v7.26.0">' not in _vue, "aucune vieille version n'affiche à l'écran")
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

print("\n=== 2. LES DEUX MENUS — LE TUTORIEL EST RETIRÉ ===")
MEMBRE = ["🏠 Actualités", "🕯️ Thème", "📿 Rosaire", "📅 Mes évènements",
          "🖼️ Galerie +", "📖 Archives"]
PUBLIC = ["🏠 Actualités", "📿 Rosaire", "🕯️ Thème", "🖼️ Galerie +",
          "📖 Archives"]
ok('RUBRIQUES_MEMBRE = ["🏠 Actualités", "🕯️ Thème", "📿 Rosaire", "📅 Mes évènements", "🖼️ Galerie +", "📖 Archives"]' in _vue,
   "le menu membre reprend ses six rubriques, sans le Tutoriel")
ok('RUBRIQUES_PUBLIC = ["🏠 Actualités", "📿 Rosaire", "🕯️ Thème", "🖼️ Galerie +", "📖 Archives"]' in _vue,
   "le menu public reprend ses cinq rubriques, sans le Tutoriel")
ok("🎓 Tutoriel" not in _vue.split("RUBRIQUES_MEMBRE =")[1].split("SOUS_RUBRIQUES")[0],
   "aucune rubrique Tutoriel dans les menus")
ok("_lire_nav(RUBRIQUES_MEMBRE)" in _vue and "_lire_nav(RUBRIQUES_PUBLIC)" in _vue,
   "les deux menus restent lus par l'URL (?r=..&s=..)")
ok('"?espace=1&nav=1&r=2"' in _vue and '&nav=1&r=1"' in _vue,
   "les liens codés en dur ?r=1 et ?r=2 (Thème) restent à leur place")
ok('("🎓 Tutoriel", "Tutoriel")' not in _vue
   and '"🎓 Tutoriel": 5' not in _vue and '"🎓 Tutoriel": 6' not in _vue,
   "le pied de page a perdu sa sixième porte (et ses deux indices)")
ok("les cinq rubriques de l'Espace" in _vue,
   "le docstring du pied dit « les cinq rubriques »")

print("\n=== 3. LE BANC VIVANT (la vue importée, indices éprouvés) ===")
_spec = importlib.util.spec_from_file_location(
    "vue_membre_banc_v7261", os.path.join(APP, "views", "view_espace_membre.py"))
_vue_vivante = importlib.util.module_from_spec(_spec)
sys.modules["vue_membre_banc_v7261"] = _vue_vivante
try:
    _spec.loader.exec_module(_vue_vivante)
    _banc_vivant = True
except Exception as _e:
    _banc_vivant = False
    ok(False, f"la vue s'importe avec le faux streamlit — {repr(_e)}")
if _banc_vivant:
    ok(True, "la vue s'importe avec le faux streamlit (base jamais ouverte)")
    # Les outils du Tutoriel sont RETIRÉS — plus aucune porte n'y mène.
    for _nom in ("_render_page_tutoriel", "_carte_porte_tutoriel",
                 "_capture_tutoriel_b64", "_decouverte_briques"):
        ok(getattr(_vue_vivante, _nom, None) is None,
           f"l'outil du Tutoriel est retiré : {_nom}")
    # Les menus vivants : les indices d'antan répondent, l'ancien ?r=5/6
    # (la porte retirée) retombe paisiblement sur l'accueil.
    _RM = _vue_vivante.RUBRIQUES_MEMBRE
    _RP = _vue_vivante.RUBRIQUES_PUBLIC
    ok(_RM == MEMBRE and _RP == PUBLIC,
       "menus vivants : exactement les rubriques d'avant la fusion")
    for _i, _attendu in enumerate(PUBLIC):
        _vue_vivante.st.query_params = {"r": str(_i)}
        if _vue_vivante._lire_nav(_RP)[0] != _attendu:
            ok(False, f"?r={_i} côté public ouvre toujours {_attendu}")
            break
    else:
        ok(True, "?r=0…4 côté public : toutes les portes à leur place")
    for _i, _attendu in enumerate(MEMBRE):
        _vue_vivante.st.query_params = {"r": str(_i)}
        if _vue_vivante._lire_nav(_RM)[0] != _attendu:
            ok(False, f"?r={_i} côté membre ouvre toujours {_attendu}")
            break
    else:
        ok(True, "?r=0…5 côté membre : toutes les portes à leur place")
    _vue_vivante.st.query_params = {"r": "5"}
    ok(_vue_vivante._lire_nav(_RP)[0] == PUBLIC[0],
       "un vieux ?r=5 (porte retirée) retombe sur l'accueil, sans faute")
    _vue_vivante.st.query_params = {"r": "6"}
    ok(_vue_vivante._lire_nav(_RM)[0] == MEMBRE[0],
       "un vieux ?r=6 (porte retirée) retombe sur l'accueil, sans faute")
    _vue_vivante.st.query_params = {}
    ok(callable(getattr(_vue_vivante, "_depliant_mouvement", None)),
       "le dépliant du Mouvement vit à nouveau : _depliant_mouvement")
    ok(_vue_vivante.DEPLIANT_OUVERT is False,
       "l'interrupteur DEPLIANT_OUVERT est rendu (plié à l'arrivée — v7.26.2)")

print("\n=== 4. LE DÉPLIANT REPREND SA PLACE DANS LE FIL ===")
ok("def _depliant_mouvement(paroisse_id=None):" in _vue,
   "la fonction du dépliant est posée")
ok("DEPLIANT_OUVERT = False" in _vue,
   "l'interrupteur est passé à False (la rentrée pastorale est finie)")
ok('<details class="depliant-eq76"' in _vue and 'id="dpl-dec-consigne"' in _vue,
   "le dépliant se rend plié/déplié comme à l'ancienne (details + consigne)")
ok("var dt=d.querySelector('details.depliant-eq76')" in _vue
   and "addEventListener('toggle', maj)" in _vue,
   "la consigne vivante suit l'ouverture (script du toggle)")
ok("_depliant_mouvement(st.session_state.get(\"paroisse_origine\"))" in _vue,
   "le fil de l'actualité re-rend le dépliant à sa place d'origine")
for _titre in ("📜", "Qui sommes-nous ?", "⛪", "Comment ça marche ?",
               "🙏", "Deux temps de prière", "❤️", "Notre mission",
               "📖", "Ressources", "Voulez-vous rejoindre une équipe ?",
               "Fondé en 1955", "Dominique YOVAN",
               "chaîne de prière universelle",
               "i.ibb.co/wZxs04Pn/Ekip0.jpg", "i.ibb.co/PZPF16qV/Ekip2.jpg"):
    ok(_titre in _vue, f"le dépliant garde mot pour mot : {_titre[:34]}")

print("\n=== 5. AUCUNE TRACE DE LA RUBRIQUE RETIRÉE ===")
ok('elif rub == "🎓 Tutoriel":' not in _vue,
   "aucun routage Tutoriel dans les deux espaces")
ok("tuto-etape" not in _vue and "tuto-num" not in _vue,
   "le style des étapes dorées est retiré avec la page")
ok("_carte_porte_tutoriel" not in _vue and "Le Tutoriel t&#8217;attend" not in _vue,
   "la carte-porte est retirée du fil")
ok("dizaine_du_jour.png" not in _vue,
   "la lecture des captures de la rubrique est retirée")
# Les pages d'installation RESTENT au service des QR et des flyers.
_inst = lire("static/install_rosaire.html")
ok("Ajouter à l'écran d'accueil" in _inst and "beforeinstallprompt" in _inst,
   "install_rosaire.html reste entier (les QR et flyers gardent leur porte)")

print("\n=== 6. LE « 💰 TOUT RÉGLER » DIT TOUT (v7.26.1) ===")
# Le bouton campe dès qu'UNE dette existe (lignes, mensuelle, abonnement).
ok("if _dues or int(_du[\"mensuelle\"]) > 0 or _abonnement_du:" in _vue,
   "le bouton « Tout régler » campe dès qu'une dette existe (les trois natures)")
_panneau = _vue.split("def _panneau_declaration_membre")[1].split(
    "def _cases_memoire")[0]
ok("_mens_geste = None" in _panneau and "_abo_geste = None" in _panneau,
   "le panneau prépare les deux dettes du registre (mensuelle, abonnement)")
ok("cotis_div_total_du(_mid, _annee)" in _panneau
   and "cotis_div_etat(_mid, _annee)" in _panneau,
   "le panneau lit la dette et la grille des mois (lecture pure)")
ok("set(_deja_t) | set(_nouv_t)" in _panneau,
   "les mois de la mensuelle se posent en UNION (une déclaration ne se perd jamais)")
ok('cotis_declaration_membre(_mid, _annee, "mensuelle")' in _panneau,
   "la déclaration de mensuelle en place est relue avant le geste")
ok("not _du_t[\"abonnement_paye\"]" in _panneau
   and "int(_du_t[\"abonnement\"] or 0) > 0" in _panneau,
   "le restant de l'abonnement entre au geste quand il reste dû")
ok("if not _cibles and _mens_geste is None and _abo_geste is None:" in _panneau,
   "« rien à régler » ne se dit que si TOUTES les natures sont à zéro")
# Le total du geste : restants + mensuelle + abonnement.
ok("_tot_cibles = (sum(_restants.values())" in _panneau
   + "" and '_mens_geste["montant"] if _mens_geste else 0' in _panneau
   and "(_abo_geste or 0))" in _panneau,
   "le total du geste porte les trois natures (jamais une dette oubliée)")
ok('_n_dettes = (len(_cibles) + (1 if _mens_geste else 0)' in _panneau,
   "le compte des dettes suit les trois natures")
# Les dettes se DISENT dans le panneau (les chips).
ok("🧮 Mensuelle — " in _panneau and "⏳ à régler · 📅 " in _panneau,
   "la mensuelle et l'abonnement portent leur chip dans le panneau")
ok("déjà versé {_fr(_verse_d)}" in _panneau
   and "échéance le {_ech_d}" in _panneau,
   "le chip d'abonnement dit le versé et l'échéance")
# Le geste POSE TOUT : les lignes, puis la mensuelle, puis l'abonnement.
ok('cotis_declaration_poser(\n                        _mid, _annee, "mensuelle"' in _panneau,
   "le geste pose la déclaration de MENSUELLE (mois compris)")
ok('cotis_declaration_poser(\n                        _mid, _annee, "abonnement"' in _panneau,
   "le geste pose la déclaration d'ABONNEMENT (restant)")
ok('_lib_n = "dette" if (_mens_geste or _abo_geste) else "ligne"' in _panneau,
   "le mot du reçu suit le geste (des dettes, pas seulement des lignes)")
# Le « Régler » d'une SEULE ligne garde son mode d'antan (partiel compris).
ok("_montant_decl_l = st.number_input(" in _panneau
   and "and len(_cibles) == 1" in _panneau,
   "le « Régler » d'une seule ligne garde son versement partiel d'antan")

print("\n=== 7. LE PONT DE LA VRAIE PORTE — INTACT (v7.25.4) ===")
ok("const d = window.parent.document;" in _livret
   and "d.body.appendChild(a);" in _livret and "a.click();" in _livret,
   "la vraie porte du pont tient toujours (ancre posée, cliquée)")
ok('target="_blank"' not in _livret and "window.open" not in _livret,
   "aucun nouvel onglet dans le livret entier")
ok(_livret.count("🔗 Remettre mes journées dans la chaîne") == 2,
   "les deux portes du pont (couverture du pocket + remerciement)")

print("\n=== BILAN ===")
print(f"  {_OK} épreuves réussies, {len(_ERR)} échec(s)")
if _ERR:
    for _e in _ERR:
        print(f"  ❌ {_e}")
    sys.exit(1)
print("OK — le tutoriel textuel a pris sa retraite, le dépliant est revenu,")
print("et le « Tout régler » dit tout : lignes, mensuelle, abonnement. 🕊️")
