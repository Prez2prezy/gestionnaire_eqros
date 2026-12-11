# ====================================================================
# scripts/test_v7252.py — LE BANC D'ÉPREUVE v7.25.2
# LES DERNIERS AJUSTEMENTS (les retours du même jour encore) :
#  e.1. « Page ▶ » revient dans la barre des pages, SUR LE PC SEULEMENT
#       (« Rétablis-la sur PC "UNIQUEMENT" et que la flèche « → » du
#       clavier soit son secours ») — le téléphone ne le voit pas, son
#       geste de la droite vers la gauche suffit. Le bouton suit le
#       verrou des 20 secondes : il dort pendant le décompte et
#       s'allume quand le ✅ paraît ; sur la dernière page il se tait.
#  e.2. « ← Retour au fil de l'actualité » quitte la page du livret
#       dans l'Espace — accentuer la concentration du priant, ne pas
#       tenter « le Diable » (le pack garde le sien, page du badge).
#  e.3. Le pont « 🔗 Remettre mes journées dans la chaîne » ouvre la
#       page suivante DANS LE MÊME ONGLET — plus aucun target="_blank",
#       plus aucun window.open, partout (Espace comme pocket).
# Verrou, défilement automatique, animation, retraits d.3/d.4 : tout
# ce qui vivait à v7.25.1 vit encore.
# Base NEUVE en dossier temporaire — la production n'est jamais touchée.
# Lance : python3 scripts/test_v7252.py (depuis le dossier app)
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

DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7252_")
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
# v7.25.3 — lecture souple : la version avance à chaque livraison.
ok(bool(re.search(r'_VERSION_APPLI = "v7\.\d+\.\d+"', _vue)),
   "la vue porte sa version (lecture souple v7.25.3)")
_livret = lire("static/livret_dizaine.html")
ok(bool(re.search(r'const VERSION = "v7\.\d+\.\d+"', _livret)),
   "le livret porte sa version (lecture souple v7.25.3)")
ok('v7.25.1">' not in _livret, "aucune vieille version n'affiche à l'écran")
_gen = lire("scripts/gen_livret_hors_ligne.py")
ok(bool(re.search(r'VERSION = "v7\.\d+\.\d+"', _gen)),
   "le générateur porte sa version (lecture souple v7.25.3)")
_sw = lire("static/sw.js")
ok(bool(re.search(r"CACHE_LIVRET = 'livret-v\d+'", _sw)),
   "la cache du service worker avance (lecture souple v7.25.3)")
ok("CACHE_LIVRET = 'livret-v7251'" not in _sw, "l'ancienne cache du matin n'est plus la feuille")
ok(bool(re.search(r"v7\.\d+\.\d+", _sw)), "le service worker raconte les retours du jour (lecture souple)")
import py_compile  # noqa: E402
for _mod in ("views/view_espace_membre.py", "database.py", "components.py",
             "app.py", "mysteres.py", "services.py",
             "scripts/gen_livret_hors_ligne.py"):
    try:
        py_compile.compile(os.path.join(APP, _mod), doraise=True)
        ok(True, f"compile sans faute : {_mod}")
    except Exception as _e:
        ok(False, f"compile sans faute : {_mod} — {repr(_e)}")

print("\n=== e.1 — « PAGE ▶ » REVIENT, SUR LE PC SEULEMENT ===")
ok(">Page ▶</button>" in _livret and 'class="btn-page"' in _livret
   and 'id="btn-page"' in _livret,
   "« Page ▶ » est de retour dans la barre des pages")
ok('onclick="tourner()"' in _livret,
   "le bouton tourne par la porte verrouillée (tourner)")
ok("@media (hover:hover) and (pointer:fine)" in _livret
   and ".btn-page { display:none" in _livret,
   "il ne se montre QUE sur le PC (la souris) — le téléphone ne le voit pas")
ok(".btn-page[disabled]" in _livret,
   "le bouton endormi porte son habit discret (l'état disabled est stylé)")
ok("function reglerBouton" in _livret
   and "if (b) { b.disabled = pageEncoreCompte(); }" in _livret,
   "le bouton suit le verrou (reglerBouton lit le décompte)")
ok("reglerCompte();\n  reglerBouton();" in _livret,
   "le bouton est réglé à chaque page dessinée")
ok("if (b) { b.disabled = false; }" in _livret,
   "il s'allume AU MOMENT où le ✅ paraît (jamais avant)")
ok("etat.idx < total - 1" in _livret,
   "la dernière page le tait (rien derrière elle)")
ok("if (e.key === \"ArrowRight\") tourner();" in _livret,
   "la flèche → du clavier reste son secours")
ok("ArrowLeft" not in _livret and "tourner(-1)" not in _livret,
   "on ne recule toujours pas (aucun chemin inverse)")

print("\n=== e.1 — LE VERROU DES 20 SECONDES (le ✅ ouvre la porte) ===")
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

print("\n=== e.1 — LE DÉFILEMENT AUTOMATIQUE (la page se tourne toute seule) ===")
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

print("\n=== e.2 — LA PAGE DU LIVRET SANS AUCUNE PORTE (concentration) ===")
ok('key="diz_retour_livre"' not in _vue,
   "« ← Retour au fil de l'actualité » a quitté la page du livret")
ok('key="diz_retour_fil"' in _vue,
   "le pack garde SON « ← Retour au fil de l'actualité » (page du badge)")
ok('key="diz_fermer_livret"' not in _vue,
   "« ✖ Fermer le livre » reste retiré (v7.25.0)")
ok('st.session_state["diz_livret"] = True' in _vue,
   "le clic « Égrener » ouvre toujours le livret embarqué (v7.24.0)")
ok('alt="Le livret de la dizaine"' in _vue,
   "l'incrustation porte son titre sans « hors-ligne » (accessibilité)")
ok('st.caption("📴 La page du livret est introuvable' in _vue,
   "le repli du livre intérieur garde sa note douce (page manquante)")

print("\n=== e.3 — LE PONT DANS LE MÊME ONGLET (plus aucun nouvel onglet) ===")
ok('target="_blank"' not in _livret,
   "plus aucun target=\"_blank\" dans le livret entier")
ok('rel="noopener"' not in _livret,
   "l'attribut du nouvel onglet est parti avec lui")
ok("window.open" not in _livret,
   "aucun window.open nulle part (le repli du pont ne fabrique plus d'onglet)")
# v7.25.3 — le pont franchit le mur du cadre (lecture souple) : le haut
# d'abord, puis la page de passage écrite DANS le document parent, puis
# soi — jamais la page incrustée dans la page.
ok("try { window.top.location.href = u; }" in _livret
   and "const d = window.parent.document;" in _livret
   and "d.open();" in _livret and "d.close();" in _livret
   and "location.replace(" in _livret
   and "window.location.href = u;" in _livret,
   "le pont franchit le mur (le haut, la page de passage dans le parent, puis soi)")
ok(_livret.count('onclick="return pontEmbarque(event)"') == 2
   and _livret.count("🔗 Remettre mes journées dans la chaîne") == 2,
   "le pont garde ses deux portes (couverture du pocket + remerciement)")
ok("Partout — embarqué comme de poche — le pont ouvre" in _livret,
   "le récit du pont dit la même chose (même onglet)")

print("\n=== d.3 — « EFFACER MA MÉMOIRE » À LA RETRAITE (v7.25.1, intact) ===")
ok("effacerJours" not in _livret, "la fonction effacerJours est retirée (bouton et tout)")
ok("function joursPries" in _livret and "function pointerJour" in _livret,
   "la mémoire du téléphone reste lue et pointée (rien n'est perdu)")
ok("Mes journées priées hors ligne" in _livret,
   "la liste des journées priées reste visible sur la couverture du pocket")

print("\n=== d.4 — « TOUCHER POUR RETIRER » À LA RETRAITE (v7.25.1, intact) ===")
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
print("« Page ▶ » veille sur le PC seul, dort avec le verrou des 20")
print("secondes et s'allume avec le ✅ ; le livret ne tente plus le")
print("Diable — plus de bouton retour — et le pont reste dans l'onglet. 🕊️")
print("=" * 60)
