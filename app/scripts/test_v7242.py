# ====================================================================
# scripts/test_v7242.py — LE BANC D'ÉPREUVE v7.24.2
# LE DOUBLE-ENCODAGE (relevé le 9 décembre 2026, captures de la maison) :
#   la page livret_dizaine.html versée chez l'hébergeur avait traversé
#   un outil qui lit les octets UTF-8 comme du CP1252 puis les resauve
#   en UTF-8 : « é » devient « Ã© », « — » devient « â€" » — et surtout
#   le JavaScript portait un NOM DE VARIABLE ACCENTUÉ (let carrés)
#   devenu « carrÃ©s », où © n'est pas une lettre JS → SyntaxError →
#   le script entier meurt → page-coquillage vide (entête + pied,
#   aucun contenu), et en pocket la cache du service worker gardait la
#   copie blessée.
# LA RÉPONSE EN TROIS GESTES :
#   (a) LE CODE NE PORTE PLUS AUCUN ACCENT — noms ASCII (carres, carre),
#       les accents restent dans les TEXTES ; une garde à la génération
#       refuse tout nouvel identifiant accentué ;
#   (b) LA VUE RÉPARE À LA LECTURE — _reparer_double_encodage rebouche
#       la page blessée (CP1252 → octets → UTF-8) avant l'incrustation ;
#   (c) LES ORGANES VITAUX CONTRÔLÉS — const MYSTERES, </html>,
#       __PREGEL_LIVRET__ : une page impropre rend None, le livre
#       intérieur prend le relais — jamais de coquillage vide ;
#   (d) LA CACHE DU SERVICE WORKER EST LAVÉE — livret-v7242 : à
#       l'activation, la copie blessée du téléphone est jetée.
# Base NEUVE en dossier temporaire — la production n'est jamais touchée.
# Lance : python3 scripts/test_v7242.py (depuis le dossier app)
# ====================================================================
import os
import re
import sys
import ast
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

DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7242_")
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
ok(re.search(r'_VERSION_APPLI = "v7\.\d+\.\d+"', _vue) is not None,
   "la version de la vue est posée (lecture souple — v7.25.0 resserre les pages)")
_livret = lire("static/livret_dizaine.html")
ok(re.search(r'const VERSION = "v7\.\d+\.\d+"', _livret) is not None,
   "le livret porte sa version (lecture souple — v7.25.0 tourne ses pages)")
ok("il prie sans internet · Diocèse de Grand-Bassam · v7." in _livret
   and "hors-ligne" not in _livret,
   "l'entête du livret dit ce qu'il fait, sans l'étiquette « hors-ligne »")
_gen = lire("scripts/gen_livret_hors_ligne.py")
ok(re.search(r'VERSION = "v7\.\d+\.\d+"', _gen) is not None,
   "le générateur porte sa version (lecture souple)")
import py_compile  # noqa: E402
for _mod in ("views/view_espace_membre.py", "database.py", "components.py",
             "app.py", "mysteres.py", "services.py",
             "scripts/gen_livret_hors_ligne.py"):
    try:
        py_compile.compile(os.path.join(APP, _mod), doraise=True)
        ok(True, f"compile sans faute : {_mod}")
    except Exception as _e:
        ok(False, f"compile sans faute : {_mod} — {repr(_e)}")

print("\n=== 2. LE COUTEAU DES ACCENTS (le code ne porte rien) ===")
_garde = re.search(
    r"(?:let|const|var|function)\s+[A-Za-z_$-￿]*[éèêëàâäùûüôöîïçÉÈÊËÀÂÄÙÛÜÔÖÎÏÇ]",
    _livret)
ok(_garde is None, "aucun identifiant JS accentué dans le livret"
   + (f" (trouvé : {_garde.group(0)})" if _garde else ""))
for _mot in ("carré", "carrés"):
    ok(_mot not in _livret, f"l'ancien nom accentué « {_mot} » est parti")
ok(".carres {" in _livret and ".carre {" in _livret,
   "les classes CSS des grains sont ASCII (carres, carre)")
ok("let carres" in _livret and "let carrés" not in _livret,
   "le compteur de grains JS est ASCII (let carres)")
ok(_livret.lstrip().startswith("<!DOCTYPE html>")
   and "charset=\"utf-8\"" in _livret[:200],
   "le charset utf-8 est déclaré dans les premiers octets")
ok("assert not _garde" in _gen and '"carré"' in _gen and '"carrés"' in _gen,
   "le générateur porte sa garde contre les identifiants accentués")
try:
    _livret.encode("utf-8")
    ok(True, "la page du livret est de l'UTF-8 propre (relisible octet pour octet)")
except Exception as _e:
    ok(False, "la page du livret est de l'UTF-8 propre — " + repr(_e))

print("\n=== 3. LA RÉPARATION À LA LECTURE (comportement réel) ===")
_arbre = ast.parse(_vue)
_ns = {"logger": types.SimpleNamespace(info=lambda *a, **k: None,
                                       warning=lambda *a, **k: None)}
for _noeud in _arbre.body:
    if isinstance(_noeud, (ast.FunctionDef, ast.Assign)) and (
            (getattr(_noeud, "name", "") in
             ("_reparer_double_encodage", "_page_livret_valide"))
            or (isinstance(_noeud, ast.Assign)
                and any(getattr(_t, "id", "") in
                        ("_MOJIBAKE_SIGNE", "_MOJIBAKE_PAIRES")
                        for _t in _noeud.targets))):
        exec(compile(ast.Module(body=[_noeud], type_ignores=[]),
                     "<banc>", "exec"), _ns)

_reparer = _ns["_reparer_double_encodage"]
_valide = _ns["_page_livret_valide"]

_sain = ("<!DOCTYPE html><html><head><meta charset=\"utf-8\">"
         "<title>Livret</title></head><body><script>const MYSTERES=[];"
         "window.__PREGEL_LIVRET__;</script></html>")
_rendu, _reparee = _reparer(_sain)
ok(_rendu == _sain and _reparee is False,
   "une page saine n'est jamais touchée (rendue à l'identique)")

# Le mal reel : les octets UTF-8 relus comme du CP1252 puis resauves en UTF-8.
# (les signes se fabriquent PAR LE CODE - un literal du mal porterait le
#  guillemet du CP1252 et casserait la chaine : la lecon, appliquee au banc)
_signe_e = "é".encode("utf-8").decode("cp1252", errors="replace")
_signe_t = "—".encode("utf-8").decode("cp1252", errors="replace")
_sainte_phrase = ("Diocèse de Grand-Bassam — la chaîne fidèle dit sa prière ; "
                  "chaîne, grâce et âmes — jusqu'à l'éternité 📿")
_blessee = _sainte_phrase.encode("utf-8").decode("cp1252", errors="replace")
ok(_signe_e in _blessee and _signe_t in _blessee,
   "le mal est fabriqué fidèlement (octets UTF-8 relus comme du CP1252)")
_reparee_page, _reparee_vrai = _reparer(
    _sain.replace("Livret", _blessee))
ok(_reparee_vrai is True, "la réparation reconnaît une page blessée")
ok("Diocèse de Grand-Bassam — la chaîne fidèle dit sa prière" in _reparee_page,
   "le texte français est rebouché mot pour mot (Diocèse, grâce, âmes)")
ok("📿" in _reparee_page, "même l'emoji du livret revient à sa place")
ok(not any(_p in _reparee_page for _p in _ns["_MOJIBAKE_PAIRES"]),
   "aucun signe du mal ne subsiste après réparation")

_js_blesse = "let carrÃ©s = \"\"; for (let i = 1; i <= 10; i++) { carrÃ©s += i; }"
_js_r = _reparer("<script>" + _js_blesse * 3 + "</script>"
                 + "<script>const MYSTERES=[];__PREGEL_LIVRET__;</html>")[0]
ok("let carrés = \"\"" in _js_r and "carrÃ©s" not in _js_r,
   "le nom de variable blessé « carrÃ©s » redevient du JavaScript vivant")

_petite = "DiocÃ¨se" + "x" * 10
_r2, _b2 = _reparer(_petite)
ok(_r2 == _petite and _b2 is False,
   "une page presque saine (moins de 5 signes) reste intacte — prudence")

_ok_page = ("const MYSTERES=[] </html> window.__PREGEL_LIVRET__")
ok(_valide(_ok_page) is True, "une page entière et réglée passe le contrôle")
ok(_valide("const MYSTERES=[] window.__PREGEL_LIVRET__") is False,
   "une page tronquée (fin manquante) est refusée")
ok(_valide("</html> __PREGEL_LIVRET__") is False,
   "une page trop vieille (sans données) est refusée")
ok(_valide("const MYSTERES=[] </html>") is False,
   "une page d'avant l'incrustation (sans pré-réglage) est refusée")
ok("_reparer_double_encodage(_src)" in _vue and "_page_livret_valide(_src)" in _vue,
   "la vue appelle réparation puis contrôle avant l'incrustation")
ok("return None" in _vue.split("def _livret_html_embarque")[1].split("def ")[0],
   "une page impropre rend None — le livre intérieur prend le relais")

print("\n=== 4. LA CACHE DU SERVICE WORKER EST LAVÉE ===")
_sw = lire("static/sw.js")
ok(re.search(r"CACHE_LIVRET = 'livret-v\d+'", _sw) is not None,
   "la cache du service worker avance (lecture souple — v7.25.0 : livret-v7250)")
ok("livret-v7240" not in _sw.replace("v7.24.0", ""),
   "l'ancienne cache n'est plus la feuille du jour")
ok("v7.24.2" in _sw, "le service worker raconte le 9 décembre (v7.24.2)")
ok("c.startsWith('livret-') && c !== CACHE_LIVRET" in _sw.replace('"', "'"),
   "à l'activation, les vieilles caches blessées sont jetées")
ok(_sw.index("fetch(e.request)") < _sw.index("caches.match(LIVRET)"),
   "le réseau passe d'abord, la cache ne sert qu'au repli (hors ligne)")

print("\n=== 5. LES RÉGRESSIONS (tout ce qui vivait vit encore) ===")
ok("window.__PREGEL_LIVRET__" in _vue and '"embarque": 1' in _vue,
   "la vue pré-règle toujours le livret par la fenêtre (v7.24.1)")
ok("_livret_iframe(_html)" in _vue and "_comp_html(_html, height=1200)" in _vue,
   "l'incrustation et son repli vétuste restent en place (v7.24.1)")
ok("📖 Le livret hors-ligne — prier sans internet" in _vue,
   "le bouton or du livret de poche reste à sa place")
ok("const MYSTERES" in _livret and "function pontHref" in _livret
   and "function ajusterCadre" in _livret,
   "le livret garde ses données, son pont et son cadre taillé")
ok("__PREGEL_LIVRET__" in _livret and "for (const _k in _PRE)" in _livret,
   "le livret lit toujours la fenêtre d'abord (v7.24.1)")
_moteurs = _livret.count("function normalise")
ok(_moteurs == 1, "le moteur de la règle est embarqué une seule fois")
_composants = lire("components.py")
ok('_ver_pwa = "72400"' in _composants and "sw.js?v=72400" in _composants,
   "l'enregistrement PWA ne bouge pas (le sw.js se retélécharge à l'octet près)")
ok("livret_dizaine.html" in _sw, "le service worker garde le livret dans sa poche")

print("\n" + "=" * 60)
if _ERR:
    print(f"BILAN FINAL : {_OK} test(s) réussi(s), {len(_ERR)} échec(s)")
    for _e in _ERR:
        print("   ❌", _e)
    sys.exit(1)
print(f"BILAN FINAL : {_OK} test(s) réussi(s), 0 échec(s)")
print("Le code ne porte plus d'accent, la vue répare à la lecture,")
print("les organes vitaux sont contrôlés, la cache est lavée. 🕊️")
print("=" * 60)
