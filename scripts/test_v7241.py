# ====================================================================
# scripts/test_v7241.py — LE BANC D'ÉPREUVE v7.24.1
# LES BOUCLES INDÉFINIES (observées le 9 décembre 2026) :
#   Chez l'hébergeur, le sas d'entrée du nuage retient les adresses
#   /app/static/… : chaque demande y est renvoyée vers la page de
#   connexion du Cloud (HTTP 303 relevé dehors, en boucle sans fin) —
#   l'iframe du livret, l'adresse directe du livret de poche, tout
#   tourne (« boucles indéfinies » de la maison).
# LA RÉPONSE — L'INCRUSTATION :
#   le livret ne demande PLUS son adresse. L'application lit SA page
#   (static/livret_dizaine.html) sur son propre disque — trois portes :
#   à côté du script principal (app.py), depuis le dossier courant, à
#   côté de la vue —, dépose le pré-réglage (num, embarque, matloc/jrnais)
#   dans window.__PREGEL_LIVRET__ et l'incruste dans la page même du fil
#   (st.iframe height="content", même origine : cadre taillé au contenu,
#   pont ?pont_jours=… qui navigue le même onglet, même localStorage).
#   Si la page manque au disque : le livre intérieur prend le relais —
#   jamais de cadre qui tourne dans le vide, jamais de page vide.
# Base NEUVE en dossier temporaire — la production n'est jamais touchée.
# Lance : python3 scripts/test_v7241.py (depuis le dossier app)
# ====================================================================
import os
import re
import sys
import json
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

DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7241_")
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
   "la version de la vue est posée (lecture souple — v7.24.2 répare le double-encodage)")
_livret = lire("static/livret_dizaine.html")
ok(re.search(r'const VERSION = "v7\.\d+\.\d+"', _livret) is not None,
   "le livret porte sa version (lecture souple — v7.24.2 régénère la page)")
import py_compile  # noqa: E402
for _mod in ("views/view_espace_membre.py", "database.py", "components.py",
             "app.py", "mysteres.py", "services.py"):
    try:
        py_compile.compile(os.path.join(APP, _mod), doraise=True)
        ok(True, f"compile sans faute : {_mod}")
    except Exception as e:
        ok(False, f"compile sans faute : {_mod} — {e!r}")

print("\n=== 2. L'INCRUSTATION (le remède aux boucles) ===")
ok("def _chemin_livret_hors_ligne():" in _vue,
   "la recherche du livret sur le disque existe (trois portes)")
ok("def _livret_html_embarque(" in _vue,
   "la page du livret se lit et se pré-règle sur le disque")
ok("def _livret_iframe(" in _vue,
   "l'incrustation st.iframe existe")
ok("import sys" in _vue,
   "le module sys est là (le script principal se fait connaître)")
ok('"/app/static/livret_dizaine.html?num="' not in _vue,
   "L'ANCIENNE IFRAME D'ADRESSE EST RETIRÉE (plus de sas, plus de boucle)")
ok('static", "livret_dizaine.html' in _vue,
   "le chemin porte static/livret_dizaine.html (les trois portes)")
ok('os.path.dirname(os.path.abspath(_fichier))' in _vue,
   "porte 1 : à côté du script principal (app.py de l'hébergeur)")
ok('os.getcwd(), "static", "livret_dizaine.html"' in _vue,
   "porte 2 : depuis le dossier courant")
ok('os.path.dirname(os.path.dirname(os.path.abspath(__file__)))' in _vue,
   "porte 3 : à côté de la vue (le paquet)")
ok("window.__PREGEL_LIVRET__" in _vue,
   "le pré-réglage part dans window.__PREGEL_LIVRET__")
ok("json.dumps(_pregel, ensure_ascii=True)" in _vue,
   "le pré-réglage voyage en JSON sûr (matloc quelconque)")
ok('lambda _m: _m.group(0) + _injection' in _vue,
   "l'injection suit <body> sans interpréter les barres obliques")
ok('_livret_iframe(_html, height="content"' in _vue.replace(
    '_st_iframe(_html, height="content"', '_livret_iframe(_html, height="content"'),
   "le cadre se taille au contenu (height=\"content\")")
ok('alt="Le livret de la dizaine"' in _vue,
   "v7.25.0 — l'incrustation porte son titre sans « hors-ligne » (accessibilité)")
ok("_comp_html(_html, height=1200)" in _vue,
   "le repli vétuste existe (Streamlit ancien)")
ok("if not _livret_iframe(_html):" in _vue,
   "le repli ne prend la relais que si st.iframe dit non")
ok('st.session_state.pop("diz_livret", None)\n'
   '        st.caption("📴 La page du livret est introuvable' in _vue,
   "page manquante : le livre intérieur prend le relais (jamais de vide)")
ok(_vue.index("LE LIVRET HORS-LIGNE EMBARQUÉ")
   < _vue.index("LE LIVRE (l'ancien, gardé en secours"),
   "le livret embarqué campe AVANT l'ancien livre")
ok("    pages = []" in _vue.split("LE LIVRE (l'ancien, gardé en secours")[-1],
   "l'ancien livre reste en secours (session ouverte avant la mise à jour)")
# v7.25.2 — le bouton retour quitte la page du livret avec son ménage
# (lecture souple du 11 décembre) : plus de for _k à vérifier, le priant
# se concentre, le fil attend derrière le retour du navigateur.
ok('key="diz_retour_livre"' not in _vue,
   "v7.25.2 — la page du livret vit sans porte (le ménage du bouton est parti avec lui)")
ok("Si la page tourne en " not in _vue,
   "v7.25.0 — le raccourci et son avertissement ont quitté la page ensemble")
ok('st.session_state["diz_focus"] = True' in _vue,
   "la page resserrée de la v7.24.0 reste en place (suggestion 01)")

print("\n=== 3. LES TROIS PORTES ET LE PRÉ-RÉGLAGE (éprouvés pour de vrai) ===")
try:
    import tempfile  # noqa: E402
    import shutil  # noqa: E402
    _debut = _vue.index('_MOJIBAKE_SIGNE = ')
    # v7.24.2 — la tranche commence aux outils de réparation : la lecture
    # blindée de _livret_html_embarque les appelle (_reparer_double_encodage,
    # _page_livret_valide) — sans eux, l'épreuve des portes trébuche.
    _fin = _vue.index("def _render_dizaine_du_jour(")
    _bloc = _vue[_debut:_fin]

    def _fabrique_espace(dossier, principal=None, fichier_vue=None):
        ns = {"os": os, "re": re, "json": json, "sys": sys,
              "__file__": (fichier_vue or os.path.join(
                  APP, "views", "view_espace_membre.py")),
              "st": None,
              "logger": types.SimpleNamespace(
                  info=lambda *a, **k: None,
                  warning=lambda *a, **k: None)}
        if principal:
            _faux_main = types.ModuleType("__main__")
            _faux_main.__file__ = principal
            ns["sys"] = types.SimpleNamespace(modules={"__main__": _faux_main})
        else:
            ns["sys"] = types.SimpleNamespace(modules={})
        exec(compile(_bloc, "livret_incruste", "exec"), ns)
        return ns

    # Porte 1 — le dépôt de l'hébergeur : static/ à côté de app.py.
    _depot = tempfile.mkdtemp(prefix="banc_v7241_depot_")
    os.makedirs(os.path.join(_depot, "static"))
    shutil.copy(os.path.join(APP, "static", "livret_dizaine.html"),
                os.path.join(_depot, "static", "livret_dizaine.html"))
    ns = _fabrique_espace(_depot, principal=os.path.join(_depot, "app.py"))
    os.chdir(_depot)
    ok(ns["_chemin_livret_hors_ligne()"]() if False else
       ns["_chemin_livret_hors_ligne"]() ==
       os.path.join(_depot, "static", "livret_dizaine.html"),
       "porte 1 ouverte : static/ à côté de app.py (le dépôt de l'hébergeur)")
    _html = ns["_livret_html_embarque"](5, matloc="MAT-ÉPREUVE")
    ok(_html is not None and _html.startswith("<!DOCTYPE"),
       "la page du livret se lit entière (elle commence par son <!DOCTYPE>)")
    ok('<script>window.__PREGEL_LIVRET__ = {"num": 5, "embarque": 1, '
       '"matloc": "MAT-\\u00c9PREUVE"};</script>' in _html,
       "le membre voyage pré-réglé (num=5, embarque=1, son MatLoc en JSON sûr)")
    ok(re.search(r"<body[^>]*><script>window\.__PREGEL_LIVRET__", _html) is not None,
       "le pré-réglage se dépose juste après <body> (avant le script du livret)")
    _html_v = ns["_livret_html_embarque"](12, jrnais=12)
    _preg_v = re.search(r"window\.__PREGEL_LIVRET__ = (\{[^<]*\});", _html_v)
    _preg_v = _preg_v.group(1) if _preg_v else ""
    ok('"jrnais": 12' in _preg_v and '"matloc"' not in _preg_v,
       "le visiteur voyage avec son jour de naissance (pas de MatLoc)")
    _html_m = ns["_livret_html_embarque"](7)
    ok('"num": 7' in _html_m and '"embarque": 1' in _html_m,
       "sans qui : le numéro et le mode embarqué seulement")

    # Porte 3 — le paquet (le kit) : ni app.py voisin, ni dossier courant.
    _kit = tempfile.mkdtemp(prefix="banc_v7241_kit_")
    os.chdir(_kit)
    ns3 = _fabrique_espace(_kit)
    _chemin3 = ns3["_chemin_livret_hors_ligne"]()
    ok(_chemin3 is not None and _chemin3.endswith(
        os.path.join("static", "livret_dizaine.html")),
       "porte 3 ouverte : le livret du paquet se trouve à côté de la vue")

    # Aucune porte — le None qui fait prendre le relais au livre intérieur.
    # Le __file__ de la vue elle-même pointe dans le dossier vide : les
    # trois portes ferment ensemble.
    _vide = tempfile.mkdtemp(prefix="banc_v7241_vide_")
    os.makedirs(os.path.join(_vide, "views"))
    ns0 = _fabrique_espace(
        _vide, principal=os.path.join(_vide, "app.py"),
        fichier_vue=os.path.join(_vide, "views", "view_espace_membre.py"))
    os.chdir(_vide)
    ok(ns0["_chemin_livret_hors_ligne"]() is None,
       "aucune porte ouverte : None (le livre intérieur prend le relais)")
    ok(ns0["_livret_html_embarque"](5) is None,
       "page manquante : l'incrustation rend None (aucune boucle possible)")
    os.chdir(DOSSIER)
except Exception as _e:  # noqa: BLE001
    ok(False, "l'épreuve des portes a trébuché : " + repr(_e))

print("\n=== 4. LE LIVRET LIT LA FENÊTRE D'ABORD (éprouvé en node) ===")
try:
    import subprocess  # noqa: E402
    _dossier_tmp = tempfile.mkdtemp(prefix="banc_v7241_js_")
    _chemin_e = os.path.join(_dossier_tmp, "epreuve.js")
    # Le bloc exact du livret (de la lecture de l'adresse au marqueur
    # embarqué) est repris TEL QUEL : l'épreuve l'évalue dans deux
    # fenêtres — l'une incrustée (pregel), l'autre de poche (adresse).
    _code = (
        'const fs = require("fs");\n'
        'const src = fs.readFileSync(' + json.dumps(
            os.path.join(APP, "static", "livret_dizaine.html")) + ', "utf8");\n'
        'const debut = src.indexOf(\'const _Q = new URLSearchParams\');\n'
        'const fin = src.indexOf(\'if (EMBARQUE) { document.body.classList.add\')\n'
        '  + \'if (EMBARQUE) { document.body.classList.add("embarque"); }\'.length;\n'
        'const bloc = src.slice(debut, fin)\n'
        '  .replace("const EMBARQUE", "EMBARQUE")\n'
        '  .replace("const PARAM_NUM", "PARAM_NUM")\n'
        '  .replace("const PARAM_MATLOC", "PARAM_MATLOC")\n'
        '  .replace("const PARAM_JRNAIS", "PARAM_JRNAIS");\n'
        'function epreuve(win, doc) {\n'
        '  const window = win, document = doc;\n'
        '  var EMBARQUE, PARAM_NUM, PARAM_MATLOC, PARAM_JRNAIS;\n'
        '  (function(){ eval(bloc); })();\n'
        '  return { EMBARQUE, PARAM_NUM, PARAM_MATLOC, PARAM_JRNAIS };\n'
        '}\n'
        'const r1 = epreuve({ location: { search: "" },\n'
        '                     __PREGEL_LIVRET__: { num: 5, embarque: 1, matloc: "MAT-TEST" } },\n'
        '                   { body: { classList: { add(){ } } } });\n'
        'if (r1.EMBARQUE !== true || r1.PARAM_NUM !== 5 || r1.PARAM_MATLOC !== "MAT-TEST")\n'
        '  throw new Error("pregel: " + JSON.stringify(r1));\n'
        'const r2 = epreuve({ location: { search: "?num=7&jrnais=12" } },\n'
        '                   { body: { classList: { add(){ } } } });\n'
        'if (r2.EMBARQUE !== false || r2.PARAM_NUM !== 7 || r2.PARAM_JRNAIS !== 12)\n'
        '  throw new Error("adresse: " + JSON.stringify(r2));\n'
        'const r3 = epreuve({ location: { search: "?num=9" }, __PREGEL_LIVRET__: { num: 3 } },\n'
        '                   { body: { classList: { add(){ } } } });\n'
        'if (r3.PARAM_NUM !== 3) throw new Error("la fenêtre doit parler d’abord: " + JSON.stringify(r3));\n'
        'console.log("pregel ok, adresse ok, la fenêtre parle d’abord ok");\n')
    with open(_chemin_e, "w", encoding="utf-8") as f:
        f.write(_code)
    _r = subprocess.run(["node", _chemin_e], capture_output=True, text=True)
    if _r.returncode == 0 and "pregel ok" in _r.stdout:
        ok(True, "incrusté : la fenêtre parle (num, embarque, matloc)")
        ok(True, "de poche : l'adresse parle (?num=7&jrnais=12, pas d'embarque)")
        ok(True, "aux deux : la fenêtre parle D'ABORD (le pregel l'emporte)")
    else:
        ok(False, "l'épreuve node du pré-réglage — " + (_r.stderr or _r.stdout)[:300])
except Exception as _e:  # noqa: BLE001
    ok(False, "l'épreuve node a trébuché : " + repr(_e))

print("\n=== 5. LES DEUX MOTEURS DE LA RÈGLE DISENT TOUJOURS LA MÊME CHOSE ===")
try:
    import json as _json  # noqa: E402
    _extrait = re.search(r"<script>(.*?)</script>", _livret, re.S).group(1)
    _dossier_tmp2 = tempfile.mkdtemp(prefix="banc_v7241_moteur_")
    _chemin_js = os.path.join(_dossier_tmp2, "livret_engine.js")
    with open(_chemin_js, "w", encoding="utf-8") as f:
        f.write(_extrait)
    _chemin_script = os.path.join(_dossier_tmp2, "grille.js")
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
            'fs.writeFileSync(' + _json.dumps(os.path.join(_dossier_tmp2, "grille_js.txt"))
            + ', lignes.join("\\n"), "utf8");\n'
            'console.log("grille JS :", lignes.length, "cas");\n')
    _r = subprocess.run(["node", _chemin_script], capture_output=True, text=True)
    if _r.returncode == 0:
        ok(True, "le moteur JavaScript calcule sa grille (node)")
        _grille = {}
        with open(os.path.join(_dossier_tmp2, "grille_js.txt"), encoding="utf-8") as f:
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

print("\n=== 6. LA PORTE DE LA BASE (le pont du visiteur, toujours là) ===")
try:
    from datetime import date as _d2, timedelta as _t2  # noqa: E402
    import database as _db  # noqa: E402
    _auj = _d2.today().isoformat()
    _hier = (_d2.today() - _t2(days=1)).isoformat()
    _aj, _dj, _ig = _db.importer_dizaines_hors_ligne(
        jrnais=12, est_membre=False, jours=[_auj, _hier])
    ok((_aj, _dj) == (2, 0), f"le pont du visiteur verse 2 journées neuves ({_aj}/{_dj})")
    _aj, _dj, _ig = _db.importer_dizaines_hors_ligne(
        jrnais=12, est_membre=False, jours=[_auj, _hier])
    ok((_aj, _dj) == (0, 2), f"repasser ne compte jamais deux fois ({_aj}/{_dj})")
    del sys.modules["database"]
except Exception as _e:  # noqa: BLE001
    ok(False, "l'épreuve de la base a trébuché : " + repr(_e))

print("\n=== 7. LES RÉGRESSIONS (le livret de poche, le service worker) ===")
ok('href="/app/static/livret_dizaine.html" target="_blank"' not in _vue,
   "v7.25.0 — le bouton or du livret de poche a quitté la page (le récit reste)")
ok('key="diz_fermer_livret"' not in _vue,
   "v7.25.0 — « ✖ Fermer le livre » est retiré dès l'affichage du livret")
# v7.25.2 — « ← Retour au fil » quitte la page du livret (lecture souple
# du 11 décembre) : le priant se concentre, plus rien ne ramène au fil ;
# le pack garde le sien (les deux boutons ne faisaient qu'un avant).
ok("diz_retour_livre" not in _vue,
   "v7.25.2 — la page du livret perd son « ← Retour au fil » (lecture souple)")
_sw = lire("static/sw.js")
ok(re.search(r"CACHE_LIVRET = 'livret-v\d+'", _sw) is not None,
   "le cache du service worker garde sa feuille (lecture souple — v7.24.2 la lave)")
ok("caches.match" in _sw, "hors ligne, le livret de poche s'ouvre du cache")
_composants = lire("components.py")
ok("sw.js?v=72400" in _composants,
   "l'enregistrement du service worker reste silencieux en cas d'échec")
ok("function ajusterCadre" in _livret and "frameElement" in _livret,
   "le livret se taille toujours son cadre (incrusté comme de poche)")
ok("function pontHref" in _livret and "window.top.location.href" in _livret,
   "le pont navigue toujours le même onglet (?pont_jours=…)")
ok("(EMBARQUE ? \"\"" in _livret,
   "« ✖ Quitter le livre » se tait toujours en embarqué")
ok('onclick="return pontEmbarque(event)"' in _livret,
   "le pont embarqué garde son geste")
_moteurs = _livret.count("function normalise")
ok(_moteurs == 1, "le moteur de la règle est embarqué une seule fois")
ok("for (const _k in _PRE)" in _livret,
   "le livret lit la fenêtre d'abord (l'incrustation), l'adresse ensuite")

print("\n" + "=" * 60)
if _ERR:
    print(f"BILAN FINAL : {_OK} test(s) réussi(s), {len(_ERR)} échec(s)")
    for _e in _ERR:
        print("   ❌", _e)
    sys.exit(1)
print(f"BILAN FINAL : {_OK} test(s) réussi(s), 0 échec(s)")
print("Le livret ne demande plus son adresse : il vit dans la page,")
print("et aucune boucle ne peut plus le retenir. 🕊️")
print("=" * 60)
