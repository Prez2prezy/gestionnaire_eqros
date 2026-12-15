# ====================================================================
# scripts/test_v7240.py — LE BANC D'ÉPREUVE v7.24.0
# LES DEUX SUGGESTIONS DE LA MAISON :
#   01. LA PAGE RESSERRÉE — après l'entrée du jour de naissance et sa
#       validation (✅), la page ne contient QUE : l'entête, le pack
#       « 📿 Ta dizaine du jour » et le pied de page. « ← Retour au fil
#       de l'actualité » referme le focus ; une navigation vers une autre
#       rubrique le referme aussi ; la carte vidéo se tait pendant le
#       focus (comme livre ouvert).
#   02. LE LIVRET EMBARQUÉ — le clic « 📿 Égrener la dizaine » ouvre le
#       livret hors-ligne LUI-MÊME (static/livret_dizaine.html), entre
#       l'entête et le pied de page, DANS LE MÊME ONGLET — visiteurs
#       comme équipiers. Pré-réglé (?num=…&embarque=1), cadre taillé au
#       contenu, barre de pages dans le fil du texte, pont qui navigue
#       l'onglet (?matloc=… le membre, ?jrnais=… le visiteur).
#   + LE PONT DU VISITEUR — la chaîne reçoit les journées du visiteur par
#     la même porte que les membres (importer_dizaines_hors_ligne,
#     est_membre=False), jamais deux fois la même journée.
#   + LES RÉGRESSIONS — l'ancien livre reste en secours ; le livret de
#     poche (bouton or, nouvel onglet) reste en place ; le service
#     worker re-télécharge sa feuille (livret-v7240 / ?v=72400).
# Base NEUVE en dossier temporaire — la production n'est jamais touchée.
# Lance : python3 scripts/test_v7240.py (depuis le dossier app)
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

DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7240_")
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
   "la version de la vue est posée (lecture souple — v7.24.1 l'incruste)")
_gen = lire("scripts/gen_livret_hors_ligne.py")
ok(re.search(r'VERSION = "v7\.\d+\.\d+"', _gen) is not None,
   "le générateur porte sa version (lecture souple — v7.24.1 l'incruste)")
import py_compile  # noqa: E402
for _mod in ("views/view_espace_membre.py", "database.py", "components.py",
             "app.py", "mysteres.py", "services.py",
             "scripts/gen_livret_hors_ligne.py"):
    try:
        py_compile.compile(os.path.join(APP, _mod), doraise=True)
        ok(True, f"compile sans faute : {_mod}")
    except Exception as e:
        ok(False, f"compile sans faute : {_mod} — {e!r}")

print("\n=== 2. LA PAGE RESSERRÉE (suggestion 01) ===")
ok('st.session_state["diz_focus"] = True' in _vue,
   "la validation (✅) pose le focus de la dizaine")
_pos_focus = _vue.index('st.session_state["diz_focus"] = True')
ok("st.rerun()" in _vue[_pos_focus:_pos_focus + 200],
   "la validation relance la page (le focus naît propre, en tête)")
ok('or bool(st.session_state.get("diz_focus")))' in _vue,
   "le focus vit comme un livre ouvert (entête resserrée, fil écarté)")
ok('if _rub_focus != "🏠 Actualités":' in _vue,
   "une navigation hors accueil referme le focus")
ok("← Retour au fil de l'actualité" in _vue,
   "« ← Retour au fil de l'actualité » existe")
ok(_vue.count('st.session_state.pop("diz_focus", None)') >= 3,
   "le focus se referme proprement (garde, engagement, retour au fil)")
ok("or st.session_state.get(\"diz_focus\")):" in _vue,
   "la carte vidéo se tait pendant le focus (comme livre ouvert)")

print("\n=== 3. LE LIVRET EMBARQUÉ (suggestion 02) ===")
ok('st.session_state["diz_livret"] = True' in _vue,
   "le clic « Égrener » ouvre le livret embarqué")
ok('"/app/static/livret_dizaine.html?num="' not in _vue,
   "v7.24.1 — l'iframe d'adresse /app/static/… est retirée (l'incrustation)")
ok('window.__PREGEL_LIVRET__' in _vue,
   "v7.24.1 — le livret voyage pré-réglé par la fenêtre (?num=… recopié)")
ok('"embarque": 1' in _vue,
   "v7.24.1 — le livret voyage en mode embarqué")
ok('"matloc"] = str(matloc)' in _vue,
   "v7.24.1 — le membre voyage avec son MatLoc (le pont verse SES journées)")
ok('"jrnais"] = int(jrnais)' in _vue,
   "v7.24.1 — le visiteur voyage avec son jour de naissance")
# v7.25.2 — le bouton retour quitte la page du livret avec son ménage
# (lecture souple du 11 décembre) : plus de for _k à vérifier, le priant
# se concentre, le fil attend derrière le retour du navigateur.
ok('key="diz_retour_livre"' not in _vue,
   "v7.25.2 — la page du livret vit sans porte (le ménage du bouton est parti avec lui)")
ok(_vue.index("LE LIVRET HORS-LIGNE EMBARQUÉ")
   < _vue.index("LE LIVRE (l'ancien, gardé en secours"),
   "le livret embarqué campe AVANT l'ancien livre")
ok("    pages = []" in _vue.split("LE LIVRE (l'ancien, gardé en secours")[-1],
   "l'ancien livre reste en secours (session ouverte avant la mise à jour)")
ok('alt="Le livret de la dizaine"' in _vue,
   "v7.25.0 — l'incrustation porte son titre sans « hors-ligne » (accessibilité)")

print("\n=== 4. LE PONT DU VISITEUR ===")
ok("def _pont_visiteur_hors_ligne():" in _vue,
   "la fonction du pont du visiteur existe")
_pos_def_pont = _vue.index("def _pont_visiteur_hors_ligne():")
ok("_pont_visiteur_hors_ligne()" in _vue[_pos_def_pont:],
   "le pont du visiteur est appelé dans l'espace public")
ok("jrnais=_jrn, est_membre=False, jours=_jours" in _vue,
   "les journées entrent par la porte du visiteur (type='visiteur')")
ok('del st.query_params["jrnais"]' in _vue,
   "l'adresse s'allège (le paramètre a vécu)")
ok("la chaîne de prière universelle — Merci pour ta fidélité ! 📿" in _vue,
   "le mot doux du visiteur dit la chaîne entière")
ok(_vue.count('st.session_state["pont_flash"] = ("ok", _mot_pont)') >= 2,
   "le mot doux survit au nettoyage de l'adresse (membre ET visiteur)")

print("\n=== 5. LE LIVRET EMBARQUABLE (la page régénérée) ===")
_chemin_livret = os.path.join(APP, "static", "livret_dizaine.html")
ok(os.path.exists(_chemin_livret), "le livret existe : static/livret_dizaine.html")
_livret = lire("static/livret_dizaine.html")
ok(len(_livret) > 40000, f"le livret est entier ({len(_livret):,} caractères)")
for _marqueur in ("EMBARQUE", "PARAM_NUM", "PARAM_MATLOC", "PARAM_JRNAIS",
                  "function ajusterCadre", "frameElement", "function pontHref",
                  "function pontEmbarque", "window.top.location.href",
                  "body.embarque .nav", "body.embarque .entete",
                  'lancerLivre(PARAM_NUM)'):
    ok(_marqueur in _livret, f"la page porte : {_marqueur}")
ok("v7.24.0" in _livret, "le livret porte la version v7.24.0")
ok("(EMBARQUE ? \"\"" in _livret,
   "« ✖ Quitter le livre » se tait en embarqué (l'Espace referme le livre)")
ok('onclick="return pontEmbarque(event)"' in _livret,
   "le pont embarqué navigue le même onglet")
_moteurs = _livret.count("function normalise")
ok(_moteurs == 1, "le moteur de la règle est embarqué une seule fois")

print("\n=== 6. LES DEUX MOTEURS DE LA RÈGLE DISENT LA MÊME CHOSE ===")
try:
    import json as _json  # noqa: E402
    import tempfile  # noqa: E402
    _extrait = re.search(r"<script>(.*?)</script>", _livret, re.S).group(1)
    _dossier_tmp = tempfile.mkdtemp(prefix="banc_v7240_js_")
    _chemin_js = os.path.join(_dossier_tmp, "livret_engine.js")
    with open(_chemin_js, "w", encoding="utf-8") as f:
        f.write(_extrait)
    _chemin_script = os.path.join(_dossier_tmp, "grille.js")
    with open(_chemin_script, "w", encoding="utf-8") as f:
        f.write(
            'const fs = require("fs");\n'
            'const code = fs.readFileSync(' + _json.dumps(_chemin_js) + ', "utf8");\n'
            'const debut = code.indexOf("function normalise");\n'
            'const fin = code.indexOf("function parId");\n'
            'const finReel = code.indexOf("}", code.indexOf("return MYSTERES.find", fin)) + 1;\n'
            'eval(code.slice(debut, finReel));\n'
            'const lignes = [];\n'
            'for (let annee = 2024; annee <= 2028; annee++) {\n'
            '  const estBis = bissextile(annee);\n'
            '  for (let mois = 1; mois <= 12; mois++) {\n'
            '    const nbJours = [31, (estBis ? 29 : 28), 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][mois - 1];\n'
            '    for (let jour = 1; jour <= nbJours; jour++) {\n'
            '      for (let num = 1; num <= 20; num++) {\n'
            '        lignes.push(annee + "-" + String(mois).padStart(2, "0") + "-"\n'
            '          + String(jour).padStart(2, "0") + "|" + num + "|"\n'
            '          + idsDuJour(num, jour, mois, annee).join(","));\n'
            '      }\n'
            '    }\n'
            '  }\n'
            '}\n'
            'fs.writeFileSync(' + _json.dumps(os.path.join(_dossier_tmp, "grille_js.txt"))
            + ', lignes.join("\\n"), "utf8");\n'
            'console.log("grille JS :", lignes.length, "cas");\n')
    import subprocess  # noqa: E402
    _r = subprocess.run(["node", _chemin_script], capture_output=True, text=True)
    if _r.returncode == 0:
        ok(True, "le moteur JavaScript calcule sa grille (node)")
        _grille = {}
        with open(os.path.join(_dossier_tmp, "grille_js.txt"), encoding="utf-8") as f:
            for _ligne in f:
                _j, _n, _ids = _ligne.strip().split("|")
                _grille[(_j, int(_n))] = _ids
        ok(len(_grille) == 36540, f"la grille est complète ({len(_grille):,} cas)")
        sys.path.insert(0, APP)
        import mysteres  # noqa: E402
        from datetime import date as _date, timedelta as _td  # noqa: E402
        _ecarts = 0
        _d = _date(2024, 1, 1)
        while _d <= _date(2028, 12, 31):
            _iso = _d.isoformat()
            for _n in range(1, 21):
                _py = ",".join(str(x) for x in
                               mysteres.calculer_mysteres_du_jour(_n, _d))
                if _py != _grille[(_iso, _n)]:
                    _ecarts += 1
                    if _ecarts <= 3:
                        print(f"     écart {_iso} n°{_n} : py={_py} js={_grille[(_iso, _n)]}")
            _d += _td(1)
        ok(_ecarts == 0, f"les deux moteurs disent la même chose "
                         f"(0 écart sur {len(_grille):,} cas)")
        del sys.modules["database"]
        del sys.modules["mysteres"]
    else:
        ok(False, "le moteur JavaScript calcule sa grille (node) — " + _r.stderr[:120])
except Exception as _e:  # noqa: BLE001
    ok(False, "l'épreuve des deux moteurs a trébuché : " + repr(_e))

print("\n=== 7. LA PORTE DE LA BASE (le pont du visiteur, éprouvé pour de vrai) ===")
try:
    from datetime import date as _d2, timedelta as _t2  # noqa: E402
    import database as _db  # noqa: E402
    _auj = _d2.today().isoformat()
    _hier = (_d2.today() - _t2(days=1)).isoformat()
    _demain = (_d2.today() + _t2(days=1)).isoformat()
    _aj, _dj, _ig = _db.importer_dizaines_hors_ligne(
        jrnais=12, est_membre=False, jours=[_auj, _hier])
    ok((_aj, _dj) == (2, 0), f"le pont du visiteur verse 2 journées neuves ({_aj}/{_dj})")
    _aj, _dj, _ig = _db.importer_dizaines_hors_ligne(
        jrnais=12, est_membre=False, jours=[_auj, _hier])
    ok((_aj, _dj) == (0, 2), f"repasser ne compte jamais deux fois ({_aj}/{_dj})")
    _aj, _dj, _ig = _db.importer_dizaines_hors_ligne(
        jrnais=12, est_membre=False, jours=[_demain])
    ok(_aj == 0 and _ig == 1, "demain n'entre jamais (on ne prie pas demain)")
    ok(_db.dizaine_visiteur_pointee(12) == 1,
       "l'engagement du jour est retrouvé (dizaine_visiteur_pointee)")
    del sys.modules["database"]
except Exception as _e:  # noqa: BLE001
    ok(False, "l'épreuve de la base a trébuché : " + repr(_e))

print("\n=== 8. LE SERVICE WORKER ET LE LIVRET DE POCHE ===")
_sw = lire("static/sw.js")
ok(re.search(r"CACHE_LIVRET = 'livret-v\d+'", _sw) is not None,
   "le cache du service worker avance (lecture souple — v7.24.2 le lave : livret-v7242)")
ok("livret_dizaine.html" in _sw, "le service worker garde toujours le livret")
ok("caches.match" in _sw, "hors ligne, le livret s'ouvre du cache")
ok("v7.24.0" in _sw, "le service worker dit la version")
_composants = lire("components.py")
ok('_ver_pwa = "72400"' in _composants, "la version PWA dit 72400")
ok("sw.js?v=72400" in _composants, "l'enregistrement du service worker porte 72400")
ok('href="/app/static/livret_dizaine.html" target="_blank"' not in _vue,
   "v7.25.0 — le bouton or du livret de poche a quitté la page (le récit reste)")

print("\n" + "=" * 60)
if _ERR:
    print(f"BILAN FINAL : {_OK} test(s) réussi(s), {len(_ERR)} échec(s)")
    for _e in _ERR:
        print("   ❌", _e)
    sys.exit(1)
print(f"BILAN FINAL : {_OK} test(s) réussi(s), 0 échec(s)")
print("La page resserrée dit le registre du fidèle,")
print("et le livret prie dans l'Espace, dans le même onglet. 🕊️")
print("=" * 60)
