# ====================================================================
# scripts/test_v7250.py — LE BANC D'ÉPREUVE v7.25.0
# LES OBSERVATIONS ET SUGGESTIONS DU 10 DÉCEMBRE (la maison, apprenti
#   devenu compagnon) — la page qui se resserre encore :
#  01. Après la validation du jour de naissance : PLUS de badge
#      « 🕯️ Un jour, une dizaine » ni de saisie — l'entête, le pack
#      « 📿 Ta dizaine du jour », le bouton « ← Retour au fil de
#      l'actualité », le pied de page. Rien d'autre.
#  02. Après le clic « Égrener » : la page du livret = l'entête, le
#      livret, le pied de page — le badge et « 📿 Égrener la dizaine » ne
#      vivent plus sur cette page (la couverture du livret SE TAIT en
#      embarqué), le bouton « ✖ Fermer le livre » est retiré dès
#      l'affichage ; le retour au fil reprend la voix de la suggestion 01.
#  b. Le raccourci « 📖 Le livret hors-ligne — prier sans internet » et
#      son explication quittent la page (le livret de poche reste dans les
#      téléphones qui l'ont sauvé ; le récit reste dans les commentaires).
#  c. Le livret : plus le mot « hors-ligne » ; plus de bouton « ◀ Page »
#      ni de flèche ← ni de geste inverse (« on ne recule pas quand on
#      médite le Rosaire ») ; « Page ▶ » reste (PC), le geste de la droite
#      vers la gauche tourne la page (téléphone) ; chaque grain des 10
#      « Je vous salue Marie » porte un décompte invisible de 20 secondes
#      au bout duquel un ✅ centré sous les grains dit : tu peux tourner.
# Base NEUVE en dossier temporaire — la production n'est jamais touchée.
# Lance : python3 scripts/test_v7250.py (depuis le dossier app)
# ====================================================================
import os
import re
import sys
import types

# Le faux streamlit : database.py importe st.cache_resource au branchement
# du banc (la base reste SQLite locale, secrets vides).
_faux_st = types.ModuleType("streamlit")
_faux_st.secrets = {}


def _cache_resource(fn=None, *args, **kwargs):
    if fn is None:
        def _deco(f):
            return f
        return _deco
    return fn


_faux_st.cache_resource = _cache_resource
_faux_st.cache_data = _cache_resource
sys.modules["streamlit"] = _faux_st

DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7250_")
os.chdir(DOSSIER)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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


APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lire(chemin):
    with open(os.path.join(APP, chemin), encoding="utf-8") as f:
        return f.read()


print("\n=== 1. LA VERSION ET LA COMPILATION ===")
_vue = lire("views/view_espace_membre.py")
ok(bool(re.search(r'_VERSION_APPLI = "v7\.\d+\.\d+"', _vue)), "la vue porte sa version (lecture souple v7.25.1)")
_livret = lire("static/livret_dizaine.html")
ok(bool(re.search(r'const VERSION = "v7\.\d+\.\d+"', _livret)), "le livret porte sa version (lecture souple v7.25.1)")
_gen = lire("scripts/gen_livret_hors_ligne.py")
ok(bool(re.search(r'VERSION = "v7\.\d+\.\d+"', _gen)), "le générateur porte sa version (lecture souple v7.25.1)")
_sw = lire("static/sw.js")
ok(bool(re.search(r"CACHE_LIVRET = 'livret-v\d+'", _sw)), "la cache du service worker avance (lecture souple v7.25.1)")
ok(bool(re.search(r"livret-v\d+", _sw)), "le service worker raconte le 10 décembre (lecture souple v7.25.1)")
import py_compile  # noqa: E402
for _mod in ("views/view_espace_membre.py", "database.py", "components.py",
             "app.py", "mysteres.py", "services.py",
             "scripts/gen_livret_hors_ligne.py"):
    try:
        py_compile.compile(os.path.join(APP, _mod), doraise=True)
        ok(True, f"compile sans faute : {_mod}")
    except Exception as _e:
        ok(False, f"compile sans faute : {_mod} — {repr(_e)}")

print("\n=== 2. LA SUGGESTION 01 (la page qui suit la validation) ===")
ok('elif "diz_jrnais" in st.session_state:' in _vue,
   "le jour connu court-circuite la saisie (plus de badge ni de saisie)")
ok("🕯️ Un jour, une dizaine" in _vue,
   "le badge reste au premier passage (la nouvelle chaîne a besoin de la porte)")
_debut_f = _vue.index("def _render_dizaine_du_jour(")
_pos_si = _vue.index('if st.session_state.get("diz_ouvert"):', _debut_f)
_pos_elif = _vue.index('elif "diz_jrnais" in st.session_state:', _debut_f)
_pos_badge = _vue.index("🕯️ Un jour, une dizaine", _debut_f)
ok(_pos_si < _pos_elif < _pos_badge,
   "la saisie vit dans la dernière branche (le else, après le elif)")
ok('st.session_state["diz_focus"] = True' in _vue,
   "la validation pose toujours le focus (la page resserrée)")
ok('key="diz_retour_fil"' in _vue,
   "le pack garde son « ← Retour au fil de l'actualité »")

print("\n=== 3. LA SUGGESTION 02 (la page du livret) ===")
ok('key="diz_fermer_livret"' not in _vue,
   "« ✖ Fermer le livre » est retiré dès l'affichage du livret")
# v7.25.2 — « ← Retour au fil » quitte la page du livret (lecture souple
# du 11 décembre) : accentuer la concentration du priant, ne pas tenter
# « le Diable » — le fil attend derrière le retour du navigateur.
ok('key="diz_retour_livre"' not in _vue,
   "v7.25.2 — la page du livret ne porte plus de bouton retour (lecture souple)")
ok("Le livret prie ici sans la base lointaine" not in _vue,
   "la légende technique a quitté la page du livret")
ok('st.caption("📴 La page du livret est introuvable' in _vue,
   "le repli du livre intérieur garde sa note douce (page manquante)")
ok('st.session_state["diz_livret"] = True' in _vue,
   "le clic « Égrener » ouvre toujours le livret embarqué (v7.24.0)")
ok('alt="Le livret de la dizaine"' in _vue,
   "l'incrustation porte son titre sans « hors-ligne » (accessibilité)")

print("\n=== 4. L'OBSERVATION b (le raccourci à la retraite) ===")
ok('href="/app/static/livret_dizaine.html" target="_blank"' not in _vue,
   "le lien du livret de poche a quitté la page")
ok("Si la page tourne en " not in _vue,
   "son avertissement est parti avec lui")
ok("📖 Le livret hors-ligne — prier sans internet" in _vue,
   "le récit reste dans les commentaires (l'archive de la maison)")

print("\n=== 5. LE LIVRET (c — la page régénérée) ===")
ok("hors-ligne" not in _livret, "le mot « hors-ligne » a quitté le livret entier")
ok(bool(re.search(r"il prie sans internet · Diocèse de Grand-Bassam · v7\.\d+\.\d+", _livret)),
   "l'entête dit ce que la page fait (sans l'étiquette)")
ok("<title>📿 Le livret de la dizaine · Diocèse de Grand-Bassam</title>" in _livret,
   "le titre de la page porte son nom propre")
ok(">◀ Page</button>" not in _livret, "le bouton « ◀ Page » est retiré")
# v7.25.2 — « Page ▶ » est revenu, SUR LE PC SEULEMENT (lecture souple du
# 11 décembre) : v7.25.0 le gardait pour le PC, v7.25.1 l'a retiré
# partout, v7.25.2 le remet sur le PC — le téléphone au seul geste.
ok(">Page ▶</button>" in _livret and "@media (hover:hover) and (pointer:fine)" in _livret,
   "« Page ▶ » est revenu sur le PC seulement (v7.25.2 — lecture souple)")
ok('<div class="compteur">page ' in _livret, "le compteur « page X sur Y » reste seul dans la barre")
ok("ArrowLeft" not in _livret and 'e.key === "ArrowRight") tourner();' in _livret,
   "la flèche → tourne, la flèche ← ne répond plus")
ok("touchstart" in _livret and "touchend" in _livret and "dx < -40" in _livret,
   "le geste de la droite vers la gauche tourne la page (téléphone)")
ok(_livret.count("function tourner") == 1
   and "function tourner(" in _livret
   and "etat.idx + 1;" in _livret and "tourner(-1)" not in _livret,
   "tourner ne connaît qu'un chemin : le suivant (signature souple v7.25.1)")
ok("function reglerCompte" in _livret
   and ("}, 20000);" in _livret or "}, DUREE_GRAIN);" in _livret),
   "le décompte invisible des grains porte ses 20 secondes")
ok('"\\u2705"' in _livret, "le ✅ voyage en escape ASCII (la leçon du 9 décembre)")
ok('<div class="pret" id="pret"></div>' in _livret,
   "le ✅ a sa place sous l'alignement des grains (centré)")
ok("AVEC_COUV ? pageCouverture()" in _livret,
   "en embarqué, la couverture se tait — les pages ouvrent direct")
ok("(AVEC_COUV ? 2 : 1)" in _livret and "(AVEC_COUV ? 1 : 0)" in _livret,
   "le compteur ne compte la couverture que quand elle existe (le pocket)")
ok('const AVEC_COUV = !EMBARQUE;' in _livret,
   "le pocket garde sa couverture, seule porte de son livre")

print("\n=== 6. LES INTOUCABLES (la leçon du 9 décembre reste entière) ===")
_garde = re.search(
    r"(?:let|const|var|function)\s+[A-Za-z_$-￿]*[éèêëàâäùûüôöîïçÉÈÊËÀÂÄÙÛÜÔÖÎÏÇ]",
    _livret)
ok(_garde is None, "aucun identifiant JS accentué dans le livret"
   + (f" (trouvé : {_garde.group(0)})" if _garde else ""))
ok("let carres" in _livret and "carrés" not in _livret,
   "les grains restent ASCII (carres)")
ok(_livret.lstrip().startswith("<!DOCTYPE html>")
   and "charset=\"utf-8\"" in _livret[:200],
   "le charset utf-8 est déclaré dans les premiers octets")
ok("assert not _garde" in _gen, "la garde du générateur veille toujours")
try:
    _livret.encode("utf-8")
    ok(True, "la page du livret est de l'UTF-8 propre")
except Exception as _e:
    ok(False, "la page du livret est de l'UTF-8 propre — " + repr(_e))
ok("function pontHref" in _livret and "function ajusterCadre" in _livret
   and "const MYSTERES" in _livret and "__PREGEL_LIVRET__" in _livret,
   "le pont, le cadre, les données et le pré-réglage vivent toujours")
ok(_livret.count("function normalise") == 1,
   "le moteur de la règle est embarqué une seule fois")

print("\n=== 7. LES RÉGRESSIONS (tout ce qui vivait vit encore) ===")
ok("_reparer_double_encodage(_src)" in _vue and "_page_livret_valide(_src)" in _vue,
   "la vue répare et contrôle toujours la page à la lecture (v7.24.2)")
ok("_livret_iframe(_html)" in _vue and "_comp_html(_html, height=1200)" in _vue,
   "l'incrustation et son repli vétuste restent en place (v7.24.1)")
ok('window.__PREGEL_LIVRET__' in _vue and '"embarque": 1' in _vue,
   "le pré-réglage voyage toujours par la fenêtre (v7.24.1)")
ok("📿 Ta dizaine du jour" in _vue and "📿 Égrener la dizaine" in _vue,
   "le pack et son bouton « Égrener » restent sur la page du pack ( suggestion 01)")
ok("_render_pied_de_page(matloc_membre)" in _vue,
   "le pied de page se rend sur toutes les pages (y compris le livret)")
ok("c.startsWith('livret-') && c !== CACHE_LIVRET" in _sw.replace('"', "'"),
   "à l'activation, les vieilles caches sont toujours jetées")
ok(_sw.index("fetch(e.request)") < _sw.index("caches.match(LIVRET)"),
   "le réseau passe d'abord, la cache ne sert qu'au repli (hors ligne)")
ok("livret-v7240" not in _sw.replace("v7.24.0", ""),
   "l'ancienne cache n'est plus la feuille du jour")

print("\n" + "=" * 60)
if _ERR:
    print(f"BILAN FINAL : {_OK} test(s) réussi(s), {len(_ERR)} échec(s)")
    for _e in _ERR:
        print("   ❌", _e)
    sys.exit(1)
print(f"BILAN FINAL : {_OK} test(s) réussi(s), 0 échec(s)")
print("La page se resserre encore : plus de badge après la validation,")
print("le livret ouvre ses pages, on ne recule plus, les grains ")
print("reçoivent leur ✅ au bout de 20 secondes de silence. 🕊️")
print("=" * 60)
