# ====================================================================
# scripts/test_v7251.py — LE BANC D'ÉPREUVE v7.25.1
# LES RETOURS DU 10 DÉCEMBRE AU MATIN (le livre apprend ses gestes) :
#  d.1. Le bouton « Page ▶ » quitte la barre des pages — le compteur
#       « page X sur Y » reste seul. Le PC tourne à la flèche → du
#       clavier, le téléphone au geste de la droite vers la gauche, et
#       chaque page-grain se tourne TOUTE SEULE 5 secondes après son ✅
#       (le défilement automatique). TANT QUE LE ✅ N'EST PAS LÀ, LA PAGE
#       NE PEUT PAS ÊTRE TOURNÉE — le geste et la flèche restent sans
#       effet (le verrou des 20 secondes).
#  d.2. La nouvelle page arrive avec un petit mouvement de la droite
#       (l'animation « arrivee » — prefers-reduced-motion respecté).
#  d.3. « 🧹 Effacer ma mémoire » quitte la couverture du pocket : les
#       journées priées attendent la chaîne, plus personne ne les efface
#       à la main (la fonction effacerJours() est retirée avec lui).
#  d.4. Sur la page du remerciement, « ✅ Prié aujourd'hui — toucher pour
#       retirer » est retiré : une journée priée est priée — il reste le
#       pointage du jour, la mémoire du téléphone et le pont (la fonction
#       retirerJour() est retirée avec lui).
# Base NEUVE en dossier temporaire — la production n'est jamais touchée.
# Lance : python3 scripts/test_v7251.py (depuis le dossier app)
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

DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7251_")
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
ok(bool(re.search(r'_VERSION_APPLI = "v7\.\d+\.\d+"', _vue)),
   "la vue porte sa version (lecture souple v7.25.2)")
_livret = lire("static/livret_dizaine.html")
ok(bool(re.search(r'const VERSION = "v7\.\d+\.\d+"', _livret)),
   "le livret porte sa version (lecture souple v7.25.2)")
_gen = lire("scripts/gen_livret_hors_ligne.py")
ok(bool(re.search(r'VERSION = "v7\.\d+\.\d+"', _gen)),
   "le générateur porte sa version (lecture souple v7.25.2)")
_sw = lire("static/sw.js")
ok(bool(re.search(r"CACHE_LIVRET = 'livret-v\d+'", _sw)),
   "la cache du service worker avance (lecture souple v7.25.2)")
ok("CACHE_LIVRET = 'livret-v7251'" not in _sw and bool(re.search(r"livret-v\d+", _sw)),
   "l'ancienne cache du 10 décembre au matin n'est plus la feuille (v7.25.2)")
ok(bool(re.search(r"v7\.25\.\d+", _sw)),
   "le service worker raconte les retours du jour (lecture souple v7.25.2)")
import py_compile  # noqa: E402
for _mod in ("views/view_espace_membre.py", "database.py", "components.py",
             "app.py", "mysteres.py", "services.py",
             "scripts/gen_livret_hors_ligne.py"):
    try:
        py_compile.compile(os.path.join(APP, _mod), doraise=True)
        ok(True, f"compile sans faute : {_mod}")
    except Exception as _e:
        ok(False, f"compile sans faute : {_mod} — {repr(_e)}")

print("\n=== d.1 — « PAGE ▶ » (lecture souple v7.25.2 : il revient, PC seulement) ===")
ok(">Page ▶</button>" in _livret and 'id="btn-page"' in _livret,
   "« Page ▶ » est revenu dans la barre (v7.25.2 — PC seulement)")
ok("@media (hover:hover) and (pointer:fine)" in _livret
   and ".btn-page { display:none" in _livret,
   "le téléphone ne le voit pas (la souris du PC le montre seul)")
ok(".nav .btn {" not in _livret, "l'ancien style des boutons de barre reste retiré")
ok('<div class="compteur">page ' in _livret, "le compteur « page X sur Y » reste seul dans la barre")
ok("(AVEC_COUV ? 2 : 1)" in _livret and "(AVEC_COUV ? 1 : 0)" in _livret,
   "le compteur ne compte la couverture que quand elle existe (le pocket)")
ok("if (e.key === \"ArrowRight\") tourner();" in _livret,
   "le PC tourne à la flèche → du clavier (la porte discrète reste)")
ok("ArrowLeft" not in _livret and "tourner(-1)" not in _livret,
   "on ne recule toujours pas (aucun chemin inverse)")

print("\n=== d.1 — LE VERROU DES 20 SECONDES (le ✅ ouvre la porte) ===")
ok("function pageEncoreCompte" in _livret, "le verrou a sa fonction (pageEncoreCompte)")
ok("function tourner(auto) {" in _livret
   and "if (!auto && pageEncoreCompte()) return;" in _livret,
   "tourner ferme la porte tant que le décompte court (sauf au défilement auto)")
ok("if (dx < -40 && Math.abs(dx) > Math.abs(dy) * 1.5) { tourner(); }" in _livret,
   "le geste du téléphone passe par la porte verrouillée (tourner)")
ok("function reglerCompte" in _livret and "DUREE_GRAIN = 20000;" in _livret,
   "les 20 secondes de chaque « Je vous salue Marie » restent posées")
ok("const pret = document.getElementById(\"pret\");" in _livret
   and "return !!(pret && pret.textContent === \"\");" in _livret,
   "le verrou regarde le ✅ sous les grains (vide = fermé, ✅ = ouvert)")
ok("if (defileTimer) { clearTimeout(defileTimer); defileTimer = null; }"
   in _livret
   and _livret.count("if (defileTimer) { clearTimeout(defileTimer); defileTimer = null; }") == 2,
   "le défilement automatique est annulé à chaque page dessinée (rien ne tourne deux fois)")

print("\n=== d.1 — LE DÉFILEMENT AUTOMATIQUE (la page se tourne toute seule) ===")
ok("function lancerDefile" in _livret, "le défilement automatique a sa fonction (lancerDefile)")
ok("if (p2) { p2.textContent = \"\\u2705\"; }" in _livret
   and "lancerDefile();" in _livret,
   "il est armé AU MOMENT où le ✅ paraît (après les 20 secondes, jamais avant)")
ok("defileTimer = setTimeout(function() { tourner(true); }, DELAI_DEFILE);" in _livret,
   "il tourne par la porte large (auto = vrai, le verrou ne le retient pas)")
ok("DELAI_DEFILE = 5000;" in _livret, "le ✅ a son souffle de 5 secondes avant le tour")
ok("if (etat.idx >= total - 1) return;" in _livret,
   "la dernière page n'a rien derrière elle : elle reste")

print("\n=== d.2 — LE PETIT MOUVEMENT DE LA DROITE ===")
ok("@keyframes arrivee" in _livret and ".tourne { animation:arrivee" in _livret,
   "l'animation « la page arrive de la droite » est posée")
ok("prefers-reduced-motion:reduce" in _livret,
   "les réglages « réduire les mouvements » sont respectés")
ok("'<div class=\"tourne\">' + pageHtml(p) + '</div>'" in _livret,
   "chaque page tournée porte le mouvement (la barre des pages reste en place)")

print("\n=== d.3 — « EFFACER MA MÉMOIRE » À LA RETRAITE ===")
ok("effacerJours" not in _livret, "la fonction effacerJours est retirée (bouton et tout)")
ok("function joursPries" in _livret and "function pointerJour" in _livret,
   "la mémoire du téléphone reste lue et pointée (rien n'est perdu)")
ok("🔗 Remettre mes journées dans la chaîne" in _livret,
   "le pont vers la chaîne reste en place (les journées attendent sagement)")
ok("Mes journées priées hors ligne" in _livret,
   "la liste des journées priées reste visible sur la couverture du pocket")

print("\n=== d.4 — « TOUCHER POUR RETIRER » À LA RETRAITE ===")
ok("retirerJour" not in _livret, "la fonction retirerJour est retirée (bouton et tout)")
ok("Prié aujourd" not in _livret, "« ✅ Prié aujourd'hui — toucher pour retirer » a quitté la page")
ok("if (!pointe) {" in _livret, "le bouton du jour ne paraît que si le jour n'est pas encore noté")
ok("J\\'ai prié ma dizaine aujourd\\'hui" in _livret,
   "« ✅ J'ai prié ma dizaine aujourd'hui » reste le pointage du jour")
ok("LA CHAÎNE COMPTE SUR TOI" in _livret
   and "Merci Sainte Mère de Dieu" in _livret,
   "le remerciement garde son cœur (la gratitude ne part pas)")

print("\n=== 2. LES INTOUCABLES (la leçon du 9 décembre reste entière) ===")
_garde = re.search(
    r"(?:let|const|var|function)\s+[A-Za-z_$-￿]*[éèêëàâäùûüôöîïçÉÈÊËÀÂÄÙÛÜÔÖÎÏÇ]",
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
ok("hors-ligne" not in _livret, "le mot « hors-ligne » reste dehors (v7.25.0)")
ok("AVEC_COUV ? pageCouverture()" in _livret,
   "en embarqué, la couverture se tait toujours (v7.25.0)")

print("\n=== 3. LES RÉGRESSIONS (tout ce qui vivait vit encore) ===")
ok('elif "diz_jrnais" in st.session_state:' in _vue,
   "le jour connu court-circuite toujours la saisie (v7.25.0, suggestion 01)")
ok('key="diz_retour_fil"' in _vue,
   "le pack garde son « ← Retour au fil de l'actualité » (v7.25.0)")
ok('key="diz_fermer_livret"' not in _vue,
   "« ✖ Fermer le livre » reste retiré (v7.25.0, suggestion 02)")
ok("📿 Ta dizaine du jour" in _vue and "📿 Égrener la dizaine" in _vue,
   "le pack et son bouton « Égrener » restent sur la page du pack")
ok('href="/app/static/livret_dizaine.html" target="_blank"' not in _vue,
   "le raccourci du livret de poche reste retiré (v7.25.0, b)")
ok("_reparer_double_encodage(_src)" in _vue and "_page_livret_valide(_src)" in _vue,
   "la vue répare et contrôle toujours la page à la lecture (v7.24.2)")
ok("_livret_iframe(_html)" in _vue and "_comp_html(_html, height=1200)" in _vue,
   "l'incrustation et son repli vétuste restent en place (v7.24.1)")
ok('window.__PREGEL_LIVRET__' in _vue and '"embarque": 1' in _vue,
   "le pré-réglage voyage toujours par la fenêtre (v7.24.1)")
ok("_render_pied_de_page(matloc_membre)" in _vue,
   "le pied de page se rend sur toutes les pages (y compris le livret)")
ok("c.startsWith('livret-') && c !== CACHE_LIVRET" in _sw.replace('"', "'"),
   "à l'activation, les vieilles caches sont toujours jetées (v7.24.2)")
ok(_sw.index("fetch(e.request)") < _sw.index("caches.match(LIVRET)"),
   "le réseau passe d'abord, la cache ne sert qu'au repli (hors ligne)")

print("\n" + "=" * 60)
if _ERR:
    print(f"BILAN FINAL : {_OK} test(s) réussi(s), {len(_ERR)} échec(s)")
    for _e in _ERR:
        print("   ❌", _e)
    sys.exit(1)
print(f"BILAN FINAL : {_OK} test(s) réussi(s), 0 échec(s)")
print("La barre ne porte plus aucun bouton, le verrou des 20 secondes")
print("garde la page, puis le ✅ ouvre la porte — et 5 secondes plus")
print("tard la page se tourne toute seule, de la droite vers la gauche. 🕊️")
print("=" * 60)
