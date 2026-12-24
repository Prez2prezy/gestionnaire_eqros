# scripts/test_fusion.py — LE BANC DE LA FUSION DES DEUX LIGNES DE VIE
#  « v7.27.1_integre » (atelier) × v7.27.3 (maison). La base est la lignée
#  v7.27.3 ; les deux fonctionnalités de l'atelier qui lui manquaient sont
#  greffées dans views/view_espace_membre.py : la carte verte des sept jours
#  (v7.27.1-atelier) et le point des cotisations sur le pont du profil
#  (v7.27.0-atelier). Le Tutoriel textuel, retiré volontairement en v7.26.1
#  côté maison, NE REVIENDRA PAS.
#  Le banc lit le TEXTE des fichiers et vérifie la compilation — la base de
#  production n'est jamais touchée.
import os
import py_compile
import sys

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_vue = open(os.path.join(APP, "views", "view_espace_membre.py"),
            encoding="utf-8").read()
_serv = open(os.path.join(APP, "services.py"), encoding="utf-8").read()
_readme = open(os.path.join(APP, "README.md"), encoding="utf-8").read()

_passes, _echecs = 0, 0


def ok(condition, mot):
    global _passes, _echecs
    if condition:
        _passes += 1
        print(f"  ✓ {mot}")
    else:
        _echecs += 1
        print(f"  ✗ MANQUE : {mot}")


print("── LA FUSION — les greffes de l'atelier ──")
ok(_vue.count("montant_attendu, cree_le") == 2,
   "carte verte — les deux SELECT du reçu portent cree_le")
ok("LA FENÊTRE DES SEPT JOURS" in _vue,
   "carte verte — la fenêtre des sept jours est posée")
ok("elif _fraiche_carte:" in _vue,
   "carte verte — la grande carte verte campe sept jours (elif _fraiche_carte)")
ok("LA LIGNE COMPACTE DES SEPT JOURS PASSÉS" in _vue,
   "carte verte — la ligne compacte prend le relais")
ok("Cette carte campe sept jours après l'émission du" in _vue,
   "carte verte — la colombe explique la fenêtre")
ok("La grande carte des sept jours est passée" in _vue,
   "carte verte — la colombe dit le relais de la ligne compacte")
ok("LES COTISATIONS VOYAGENT AVEC LE PROFIL" in _vue,
   "pont cotisations — le bloc du profil est posé")
ok('_params["cotis"]' in _vue and '_params["cotisan"]' in _vue,
   "pont cotisations — les deux champs de lecture pure (cotis, cotisan)")
ok("cotis_div_total_du(membre[0], get_periode_pastorale()[0])" in _vue,
   "pont cotisations — le total dû voyage par cotis_div_total_du")

print("── LA FUSION — la lignée maison reste entière ──")
ok('_VERSION_APPLI = "v7.27.3"' in _vue, "la vue dit v7.27.3")
ok("unicodedata.normalize('NFC'" in _serv,
   "maison v7.27.2 — les accents passent d'abord par NFC")
ok('"thérèse" in nom_paroisse' in _serv,
   "maison v7.27.1 — l'exception « Ste Thérèse d'Avila » vit")
ok("reserve_numeros_equipe" in open(os.path.join(APP, "database.py"),
                                    encoding="utf-8").read(),
   "maison v7.27.3 — la réserve des N° méd. vit")
ok("🎓 Tutoriel" not in [l for l in _vue.splitlines()
                         if l.startswith("RUBRIQUES_MEMBRE")][0],
   "maison v7.26.1 — le Tutoriel textuel reste retiré des menus")
ok("### 100. La fusion des deux lignes de vie" in _readme,
   "README — la section 100 documente la fusion")

print("── LA FUSION — la maison se compile ──")
_bons = _tous = 0
for _racine, _dossiers, _fichiers in os.walk(APP):
    _dossiers[:] = [d for d in _dossiers if d not in ("__pycache__", ".streamlit")]
    for _f in _fichiers:
        if _f.endswith(".py"):
            _tous += 1
            try:
                py_compile.compile(os.path.join(_racine, _f), doraise=True)
                _bons += 1
            except Exception as _e:
                print(f"  ✗ COMPILATION : {_f} — {_e}")
ok(_bons == _tous, f"{_bons}/{_tous} fichiers Python compilent")

print(f"\nBANC DE LA FUSION : {_passes} épreuve(s) franchie(s), {_echecs} manquée(s)")
sys.exit(1 if _echecs else 0)
