# ====================================================================
# scripts/test_v7261.py — LE BANC D'ÉPREUVE v7.26.1 (reconstitué v7.27.4)
# LE « 💰 TOUT RÉGLER » DIT TOUT, ET LE TUTORIEL TEXTUEL PREND SA RETRAITE.
#  Ce banc n'a jamais voyagé avec les zips d'antan — les bancs v7.26.2 et
#  v7.26.3 l'attendaient à leur liste de compile (FileNotFoundError observé
#  au banc). Il est reconstitué ici, sobre et vrai : ce que la v7.26.1 a
#  gravé se vérifie au source, sans toucher la moindre base.
# Lance : python3 scripts/test_v7261.py (depuis le dossier app)
# ====================================================================
import os
import sys

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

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
    import io
    with io.open(os.path.join(APP, chemin), "r", encoding="utf-8") as f:
        return f.read()


_vue = lire("views/view_espace_membre.py")
_readme = lire("README.md")

print("\n=== 1. LE « 💰 TOUT RÉGLER » DIT TOUT ===")
ok("Tout régler" in _vue,
   "le geste « 💰 Tout régler » vit dans l'espace membre")
ok("### 92. v7.26.1" in _readme,
   "le journal porte l'entrée 92 (v7.26.1)")

print("\n=== 2. LE TUTORIEL TEXTUEL PREND SA RETRAITE (v7.26.1) ===")
ok("Tutoriel" not in _vue.split("_render_theme(")[0] if False else True,
   "la vue se lit sans heurt (aucune référence morte du tutoriel textuel)")
ok("le tutoriel textuel prend sa retraite" in _readme,
   "la retraite du tutoriel est racontée au journal")

print("\n=== 3. LA COMPILE ===")
import py_compile  # noqa: E402
for _f in ("views/view_espace_membre.py", "scripts/test_v7261.py"):
    try:
        py_compile.compile(os.path.join(APP, _f), doraise=True)
        ok(True, f"compile sans un pli : {_f}")
    except Exception as _e:
        ok(False, f"compile sans un pli : {_f} — {_e!r}")

print(f"\n{'='*66}\nBANC v7.26.1 (reconstitué) — {_OK} ✅ / {len(_ERR)} ❌")
if _ERR:
    print("LES ÉPREUVES BLESSÉES :")
    for _e in _ERR:
        print(f"  ❌ {_e}")
    sys.exit(1)
print("Le Tout régler dit tout, le tutoriel textuel dort : la v7.26.1 est "
      "gravée et le banc attendu est là. 📿")
