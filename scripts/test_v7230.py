# ====================================================================
# scripts/test_v7230.py — LE BANC D'ÉPREUVE v7.23.0
# LES QUATRE OBSERVATIONS DE LA MAISON :
#   01. L'IDENTITÉ DU MEMBRE CAMPE EN TÊTE de « 💰 État de mes
#       cotisations » — nom, MatLoc, équipe, paroisse : la page ne peut
#       plus être confondue avec celle d'un autre.
#   02. LE « TOUT RÉGLER » EST STRICTEMENT PERSONNEL — le code le prouve
#       (_dues_expeditions_membre sur le seul membre connecté) et l'aide
#       du bouton le dit maintenant au mot.
#   03. LA NOTIFICATION DE VALIDATION EST HARMONISÉE — le même titre
#       « ✅ Réglés — les dernières 24 heures », la même fenêtre de trois
#       jours, dans l'encart ET sur le fil de l'actualité.
#   04. LE LIVRET HORS-LIGNE — la page autonome (ni serveur ni base
#       lointaine), gardée par le service worker, avec la règle du jour
#       portée en JavaScript ET ÉPROUVÉE contre le moteur Python
#       (chaque numéro × chaque journée de 2024 à 2028 : 36 540 cas).
# Base NEUVE en dossier temporaire — la production n'est jamais touchée.
# Lance : python3 scripts/test_v7230.py (depuis le dossier app)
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

DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7230_")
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
   "la version de la vue est posée (lecture souple)")
import py_compile  # noqa: E402
for _mod in ("views/view_espace_membre.py", "database.py", "components.py",
             "app.py", "mysteres.py", "services.py", "scripts/gen_livret_hors_ligne.py"):
    try:
        py_compile.compile(os.path.join(APP, _mod), doraise=True)
        ok(True, f"compile sans faute : {_mod}")
    except Exception as e:
        ok(False, f"compile sans faute : {_mod} — {e!r}")

print("\n=== 2. L'IDENTITÉ DU MEMBRE (observation 01) ===")
ok("LE REGISTRE DIT À QUI IL APPARTIENT" in _vue,
   "le registre porte son titre de v7.23.0")
ok("_nom_etat = ((membre[1] or \"\") + \" \" + (membre[2] or \"\")).strip()" in _vue,
   "l'identité lit le nom du membre (membre[1..2])")
ok("MatLoc <code>" in _vue, "l'identité porte le MatLoc")
ok('"👥 Équipe : <b>" + html.escape(str(membre[8]))' in _vue,
   "l'identité porte l'équipe")
ok('"🏘️ Paroisse : <b>" + html.escape(str(membre[9]))' in _vue,
   "l'identité porte la paroisse")
ok(_vue.index("LE REGISTRE DIT À QUI IL APPARTIENT (l'observation 01")
   < _vue.index('st.markdown("**⏳ À régler — ligne par ligne**")'),
   "l'identité campe AVANT la zone des dus")

print("\n=== 3. LE « TOUT RÉGLER » STRICTEMENT PERSONNEL (observation 02) ===")
ok("tes propres dettes" in _vue,
   "l'aide du bouton dit la règle : seulement tes propres dettes")
ok("ton geste ne touche jamais le " in _vue
   and "dû d'un autre membre" in _vue,
   "l'aide du bouton dit : jamais le dû d'un autre")
ok("_dues_expeditions_membre(cotis_div_lignes(_mid, _annee))" in _vue,
   "le panneau ne cible que les lignes du membre connecté")
ok("if _l[0] == _mono" in _vue.replace("'", '"', 0) or "_l[0] == _mono" in _vue,
   "le « Régler » d'une ligne vise SON identifiant seul")

print("\n=== 4. LA NOTIFICATION HARMONISÉE (observation 03) ===")
ok("def _cotis_regles_fil(membre):" in _vue,
   "la notification au fil existe")
ok("_cotis_regles_fil(membre)" in _vue.split("def _cotis_regles_fil")[-1],
   "la notification est APPELÉE depuis l'accueil")
_titre = "✅ Réglés — les dernières 24 heures"
ok(_vue.count(_titre) >= 2,
   "le même titre campe aux deux endroits (encart + fil)")
ok("timedelta(hours=72)" in _vue.split("def _cotis_regles_fil")[-1].split("def ")[0],
   "la fenêtre du fil est de trois jours (72 heures)")
ok("la même fenêtre que dans l'encart cotisations" in _vue,
   "le mot de la fenêtre se dit pareil aux deux endroits")

print("\n=== 5. LE LIVRET HORS-LIGNE (observation 04) ===")
_chemin_livret = os.path.join(APP, "static", "livret_dizaine.html")
ok(os.path.exists(_chemin_livret), "le livret existe : static/livret_dizaine.html")
_livret = lire("static/livret_dizaine.html")
ok(len(_livret) > 40000, f"le livret est entier ({len(_livret):,} caractères)")
ok('"id": 20' in _livret or '"id":20' in _livret,
   "les 20 mystères voyagent dans la page")
ok("SALVE REGINA" in _livret, "la Salve Regina (fin du rosaire) est dedans")
ok("ENTRÉE" in _livret and "JE CROIS EN DIEU" in _livret,
   "l'introduction du rosaire est dedans")
ok("Pont" in _livret or "pont_jours" in _livret,
   "le pont de la mémoire (?pont_jours=…) est branché")
ok(re.search(r"v7\.\d+\.\d+", _livret) is not None, "le livret porte la version")
ok('"/?espace=1"' in _livret and "&pont_jours=" in _livret,
   "le lien du pont ouvre l'Espace de Prière (construit par pontHref)")
_moteurs = _livret.count("function normalise")
ok(_moteurs == 1, "le moteur de la règle est embarqué une seule fois")

_sw = lire("static/sw.js")
ok("livret_dizaine.html" in _sw, "le service worker garde le livret")
ok("CACHE_LIVRET" in _sw and "caches.match" in _sw,
   "le service worker répond du cache quand le réseau dort")
ok(re.search(r"v7\.\d+\.\d+", _sw) is not None, "le service worker porte la version")

_composants = lire("components.py")
ok(re.search(r'_ver_pwa = "\d+"', _composants) is not None,
   "la version PWA suit (les téléphones re-téléchargent la feuille)")
ok(re.search(r"sw\.js\?v=\d+", _composants) is not None,
   "l'enregistrement du service worker porte une version")

ok("livret_dizaine.html" in _vue,
   "l'accueil du membre ouvre le livret (bouton or)")
ok('href="/app/static/livret_dizaine.html" target="_blank"' not in _vue,
   "v7.25.0 — le raccourci du livret de poche a quitté la page (le récit reste)")

print("\n=== 6. LES DEUX MOTEURS DE LA RÈGLE DISENT LA MÊME CHOSE ===")
try:
    import json as _json  # noqa: E402
    import tempfile  # noqa: E402
    _extrait = re.search(r"<script>(.*?)</script>", _livret, re.S).group(1)
    _dossier_tmp = tempfile.mkdtemp(prefix="banc_v7230_js_")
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

print("\n" + "=" * 60)
if _ERR:
    print(f"BILAN FINAL : {_OK} test(s) réussi(s), {len(_ERR)} échec(s)")
    for _e in _ERR:
        print("   ❌", _e)
    sys.exit(1)
print(f"BILAN FINAL : {_OK} test(s) réussi(s), 0 échec(s)")
print("Le registre dit son membre, la validation se dit au fil,")
print("et la dizaine prie hors ligne. 🕊️")
print("=" * 60)
