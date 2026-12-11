# ====================================================================
# scripts/test_v7253.py — LE BANC D'ÉPREUVE v7.25.3
# LES TROIS OBSERVATIONS DU MÊME JOUR ENCORE :
#  f.1. La taille et la police du livret s'harmonisent à CELLES DE LA
#       SOURCE (les cartes de l'application) : même Georgia, corps
#       0.95rem, respiration 1.7, titres de blocs 0.98rem, titres de
#       carte 1.02rem, carte à 14px 16px — le livret et la source se
#       lisent d'un même œil.
#  f.2. La dernière intention de chaque mystère (celle avant « FRUITS
#       DU MYSTÈRE ») est LIÉE À LA CHAÎNE quand le livret vit dans
#       l'Espace : les lignes vivantes de la réserve (⛓️ Chaîne de la
#       dernière séance → 🙏 Vos intentions à une équipe → 📌 Suivi et
#       Agenda) remplacent la ligne statique « Intention du prochain ».
#       Le pocket, hors ligne, garde sa ligne statique.
#  f.3. Le pont « 🔗 Remettre mes journées dans la chaîne » FRANCHIT LE
#       MUR DU CADRE : l'iframe de l'Espace est sandboxée sans
#       allow-top-navigation — le vrai passage écrit une page de passage
#       DANS le document parent, qui tourne l'onglet elle-même. Un seul
#       onglet, une seule page — plus jamais le double incrusté.
# Tout ce qui vivait à v7.25.2 vit encore (verrou, Page ▶ du PC seul,
# défilement automatique, page sans porte, retraits d.3/d.4).
# Banc VIVANT : la vue est importée (faux streamlit, base en dossier
# temporaire qui ne s'ouvre jamais) et le pré-réglage est examiné au
# sortir de _livret_html_embarque. La production n'est jamais touchée.
# Lance : python3 scripts/test_v7253.py (depuis le dossier app)
# ====================================================================
import importlib.util
import json
import os
import re
import sys
import types

# Le faux streamlit : database.py importe st.cache_resource au branchement
# du banc (la base reste en dossier temporaire et ne s'ouvre jamais —
# l'initialisation de la base loge une note et s'en va, le banc n'a
# besoin d'aucune table).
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

DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7253_")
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
# v7.25.4 — lecture souple : la version avance à chaque livraison.
ok(bool(re.search(r'_VERSION_APPLI = "v7\.\d+\.\d+"', _vue)),
   "la vue porte sa version (lecture souple v7.25.4)")
_livret = lire("static/livret_dizaine.html")
ok(bool(re.search(r'const VERSION = "v7\.\d+\.\d+"', _livret)),
   "le livret porte sa version (lecture souple v7.25.4)")
ok('v7.25.2">' not in _livret, "aucune vieille version n'affiche à l'écran")
_gen = lire("scripts/gen_livret_hors_ligne.py")
ok(bool(re.search(r'VERSION = "v7\.\d+\.\d+"', _gen)),
   "le générateur porte sa version (lecture souple v7.25.4)")
_sw = lire("static/sw.js")
ok(bool(re.search(r"CACHE_LIVRET = 'livret-v\d+'", _sw)),
   "la cache du service worker avance (lecture souple v7.25.4)")
ok("CACHE_LIVRET = 'livret-v7252'" not in _sw,
   "l'ancienne cache du matin n'est plus la feuille")
ok(bool(re.search(r"v7\.\d+\.\d+", _sw)),
   "le service worker raconte les observations du jour (lecture souple)")
import py_compile  # noqa: E402
for _mod in ("views/view_espace_membre.py", "database.py", "components.py",
             "app.py", "mysteres.py", "services.py",
             "scripts/gen_livret_hors_ligne.py"):
    try:
        py_compile.compile(os.path.join(APP, _mod), doraise=True)
        ok(True, f"compile sans faute : {_mod}")
    except Exception as _e:
        ok(False, f"compile sans faute : {_mod} — {repr(_e)}")

print("\n=== 2. LE BANC VIVANT DU PRÉ-RÉGLAGE (la vue importée) ===")
_spec = importlib.util.spec_from_file_location(
    "vue_membre_banc_v7253", os.path.join(APP, "views", "view_espace_membre.py"))
_vue_vivante = importlib.util.module_from_spec(_spec)
sys.modules["vue_membre_banc_v7253"] = _vue_vivante
try:
    _spec.loader.exec_module(_vue_vivante)
    _banc_vivant = True
except Exception as _e:
    _banc_vivant = False
    ok(False, f"la vue s'importe avec le faux streamlit — {repr(_e)}")
if _banc_vivant:
    ok(True, "la vue s'importe avec le faux streamlit (base jamais ouverte)")

    def _pregel_de(html_page):
        _m = re.search(r"window\.__PREGEL_LIVRET__ = (.*?);</script>", html_page)
        return json.loads(_m.group(1)), (_m.group(1) if _m else "")

    _lignes = ("🕯️ Vierge Marie, mère de Dieu, intercède pour Marie A. :"
               " pour son examen\n"
               "🕯️ Et elle intercède aussi : pour la paix")
    _page_m = _vue_vivante._livret_html_embarque(
        7, matloc="KAK-01-017", chaine=_lignes)
    ok(bool(_page_m), "le membre reçoit sa page du livret")
    _pg, _brut = _pregel_de(_page_m)
    ok(_pg.get("num") == 7 and _pg.get("embarque") == 1
       and _pg.get("matloc") == "KAK-01-017",
       "le pré-réglage du membre porte num, embarque et matloc")
    ok("chaine" in _pg, "le pré-réglage porte les lignes vivantes de la chaîne")
    try:
        _portees = json.loads(_pg["chaine"])
        ok(isinstance(_portees, list) and len(_portees) == 2
           and _portees[0].startswith("🕯️ Vierge Marie")
           and _portees[1].startswith("🕯️ Et elle intercède aussi"),
           "les lignes vivantes arrivent entières (principale + surplus)")
    except Exception as _e:
        ok(False, f"les lignes vivantes arrivent entières — {repr(_e)}")
    ok(_brut.isascii(),
       "le pré-réglage injecté est ASCII PUR (la leçon du 9 décembre tient)")
    ok(_vue_vivante._page_livret_valide(_page_m),
       "la page pré-réglée reste valide (les organes vitaux)")
    _page_v = _vue_vivante._livret_html_embarque(
        5, jrnais=25, chaine=_lignes)
    _pgv, _ = _pregel_de(_page_v)
    ok(_pgv.get("jrnais") == 25 and "chaine" in _pgv,
       "le visiteur voyage avec son jour et ses lignes vivantes")
    _page_p = _vue_vivante._livret_html_embarque(3)
    _pgp, _ = _pregel_de(_page_p)
    ok(_pgp.get("num") == 3 and "chaine" not in _pgp,
       "sans chaîne déposée (pocket), le pré-réglage n'en porte pas")
    ok("const LIGNES_CHAINE" in _page_m,
       "la page pré-réglée sait lire les lignes vivantes")

print("\n=== f.1 — LA TAILLE DE LA SOURCE (l'observation 01) ===")
ok(".p-para { line-height:1.7; margin:6px 0; font-size:0.95rem; }" in _livret,
   "le corps du livret porte les chiffres de la source (.cp-para : 0.95rem, 1.7, 6px)")
ok(".p-titre { font-weight:bold; font-size:0.98rem; margin:10px 0 2px 0; }" in _livret,
   "les titres de blocs portent les chiffres de la source (.cp-accent : 0.98rem)")
ok("font-size:1.02rem" in _livret
   and "border-bottom:1.5px solid var(--indigo); padding-bottom:3px; margin:12px 0 8px 0;" in _livret,
   "les titres de carte portent les chiffres de la source (.cp-titre : 1.02rem, 1.5px)")
ok(".carte { background:#FFF9C4; border-radius:12px; padding:14px 16px; margin:10px 8px; }" in _livret,
   "la carte respire comme la source (.carte-priere : 14px 16px)")
ok(".tete-mys .m1 { font-weight:bold; font-size:1rem; }" in _livret,
   "la bande du mystère porte la taille de la source (résumé 1rem)")
ok("font-family:Georgia,'Times New Roman',serif" in _livret,
   "la police reste Georgia, celle de la source (les cartes de l'application)")
ok("+ para(\"et Jésus, \" + claus, coul, true)" in _livret
   and '"1.1rem")' not in _livret,
   "la clausule du grain hérite la taille du corps (comme .cp-accent-inline)")
ok(".p-para { line-height:1.75" not in _livret
   and ".carte { background:#FFF9C4; border-radius:12px; padding:18px;" not in _livret
   and ".tete-mys .m1 { font-weight:bold; font-size:1.05rem; }" not in _livret,
   "les anciens chiffres du livret sont partis (1.75, 18px, 1.05rem)")

print("\n=== f.2 — LA DERNIÈRE INTENTION LIÉE À LA CHAÎNE (l'observation 02) ===")
ok("const LIGNES_CHAINE = (function() {" in _livret
   and '_Q.get("chaine")' in _livret
   and "JSON.parse(r)" in _livret
   and "Array.isArray(v)" in _livret,
   "le livret sait lire les lignes vivantes déposées dans le pré-réglage")
ok("if (LIGNES_CHAINE.length) {" in _livret
   and 'for (let cl of LIGNES_CHAINE) { ih += para(cl, "#1a1a1a", true); }' in _livret,
   "quand les lignes vivantes sont là, chacune prend la place (en gras)")
ok('ih += para("🕯️ Vierge Marie, mère de Dieu, intercède : " + ligne, "#1a1a1a", true);' in _livret,
   "sans lignes vivantes (pocket hors ligne), la ligne statique reste")
ok('ligne.toLowerCase().indexOf("intention du prochain") >= 0' in _livret,
   "la porte de la dernière intention (avant FRUITS DU MYSTÈRE) reste la même")
ok('def _livret_html_embarque(num, matloc=None, jrnais=None, chaine=None):' in _vue,
   "la vue sait recevoir les lignes vivantes (paramètre chaine)")
ok('_pregel["chaine"] = json.dumps(' in _vue and "ensure_ascii=True)" in _vue,
   "les lignes vivantes partent en JSON ASCII pur (la leçon du 9 décembre)")
ok("chaine=_chaine)" in _vue,
   "la dizaine du jour dépose les lignes vivantes (_ligne_chaine) dans le livret")
ok("def _ligne_chaine(jour_visiteur=None, matloc=None):" in _vue,
   "la source des lignes vivantes reste _ligne_chaine (la même que le Rosaire)")

print("\n=== f.3 — LE PONT FRANCHIT LE MUR DU CADRE (l'observation 03) ===")
# v7.25.4 — lecture souple : la page de passage a quitté le livret (la
# page blanche de la maison) ; le pont pose désormais son ancre DANS le
# document de l'application et la clique — la navigation appartient alors
# à ce document lui-même (auto-navigation, permise même sandboxée).
ok('target="_blank"' not in _livret,
   "plus aucun target=\"_blank\" dans le livret entier")
ok("window.open" not in _livret,
   "aucun window.open nulle part (jamais de nouvel onglet)")
ok("window.parent.document" in _livret
   and 'd.createElement("a")' in _livret
   and "a.click();" in _livret,
   "le pont passe par le document de l'application (ancre posée et cliquée)")
ok("d.open();" not in _livret and "d.write(" not in _livret,
   "plus aucune page écrite dans le parent (la page blanche n'existe plus)")
ok("try { window.top.location.href = u; return false; }" in _livret
   and "window.location.href = u;" in _livret,
   "les secours du pont restent (le haut de la fenêtre, puis soi)")
ok(_livret.count('onclick="return pontEmbarque(event)"') == 2
   and _livret.count("🔗 Remettre mes journées dans la chaîne") == 2,
   "le pont garde ses deux portes (couverture du pocket + remerciement)")
ok("VRAIE PORTE" in _livret,
   "le récit du pont dit la vraie porte (la même chose que le code)")

print("\n=== e.1 — « PAGE ▶ » SUR LE PC SEULEMENT (v7.25.2, intact) ===")
ok(">Page ▶</button>" in _livret and 'class="btn-page"' in _livret
   and 'id="btn-page"' in _livret,
   "« Page ▶ » est dans la barre des pages")
ok("@media (hover:hover) and (pointer:fine)" in _livret
   and ".btn-page { display:none" in _livret,
   "il ne se montre QUE sur le PC (la souris) — le téléphone ne le voit pas")
ok("function reglerBouton" in _livret
   and "if (b) { b.disabled = pageEncoreCompte(); }" in _livret,
   "le bouton suit le verrou des 20 secondes (il dort, puis s'allume au ✅)")
ok("etat.idx < total - 1" in _livret,
   "la dernière page le tait (rien derrière elle)")
ok("if (e.key === \"ArrowRight\") tourner();" in _livret,
   "la flèche → du clavier reste son secours")
ok("ArrowLeft" not in _livret and "tourner(-1)" not in _livret,
   "on ne recule toujours pas (aucun chemin inverse)")

print("\n=== e.1 — LE VERROU ET LE DÉFILEMENT AUTOMATIQUE (v7.25.1, intact) ===")
ok("function pageEncoreCompte" in _livret
   and "DUREE_GRAIN = 20000;" in _livret and "DELAI_DEFILE = 5000;" in _livret,
   "les 20 secondes et le souffle de 5 secondes restent posés")
ok("function tourner(auto) {" in _livret
   and "if (!auto && pageEncoreCompte()) return;" in _livret,
   "tourner ferme la porte tant que le décompte court (sauf au défilement auto)")
ok("if (dx < -40 && Math.abs(dx) > Math.abs(dy) * 1.5) { tourner(); }" in _livret,
   "le geste du téléphone passe par la porte verrouillée (tourner)")
ok("defileTimer = setTimeout(function() { tourner(true); }, DELAI_DEFILE);" in _livret,
   "la page-grain se tourne toute seule 5 secondes après son ✅")
ok("if (etat.idx >= total - 1) return;" in _livret,
   "la dernière page n'a rien derrière elle : elle reste")
ok("@keyframes arrivee" in _livret and "prefers-reduced-motion:reduce" in _livret,
   "l'animation de la droite et son garde-fou restent posés")

print("\n=== e.2 — LA PAGE DU LIVRET SANS AUCUNE PORTE (v7.25.2, intact) ===")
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

print("\n=== d.3/d.4 — LA MÉMOIRE QUI NE S'EFFACE PLUS (v7.25.1, intact) ===")
ok("effacerJours" not in _livret and "retirerJour" not in _livret
   and "Prié aujourd" not in _livret,
   "les boutons de mémoire restent à la retraite (une journée priée est priée)")
ok("function joursPries" in _livret and "function pointerJour" in _livret,
   "la mémoire du téléphone reste lue et pointée")
ok("if (!pointe) {" in _livret and "J\\'ai prié ma dizaine aujourd\\'hui" in _livret,
   "le pointage du jour ne paraît que si le jour n'est pas encore noté")

print("\n=== 3. LES INTOUCABLES (la leçon du 9 décembre reste entière) ===")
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

print("\n=== 4. LES RÉGRESSIONS DE LA VUE (tout ce qui vivait vit encore) ===")
ok('elif "diz_jrnais" in st.session_state:' in _vue,
   "le jour connu court-circuite toujours la saisie (v7.25.0, suggestion 01)")
ok("📿 Ta dizaine du jour" in _vue and "📿 Égrener la dizaine" in _vue,
   "le pack et son bouton « Égrener » restent sur la page du pack")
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
print("Le livret lit comme la source, la dernière intention porte les")
print("lignes vivantes de la chaîne, et le pont trouve la vraie porte :")
print("l'ancre du document de l'application — plus jamais la page blanche. 🕊️")
print("=" * 60)
