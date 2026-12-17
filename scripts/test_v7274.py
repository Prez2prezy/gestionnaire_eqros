# ====================================================================
# scripts/test_v7274.py — LE BANC D'ÉPREUVE v7.27.4 (fonctionnel)
# LA PAGE DU REMERCIEMENT PAISIBLE — le bouton « Retour à la couverture »
#  est retiré de la page du merci (mot du user, deux captures : la page
#  45 sur 45 du livret en ligne, la page de remerciement du pocket hors
#  ligne).
# Banc : zéro occurrence du bouton dans les DEUX livres, la gravure
#  v7.27.4 posée dans les deux branches du merci, la carte toujours
#  fermée, le pointage du jour et le pont intacts, la mémoire du
#  téléphone intacte, retourAccueil encore en place pour la couverture,
#  « Page ▶ » qui se tait sur la dernière page, la version tamponnée
#  v7.27.4 et la section 100 au journal.
# Lance : python3 scripts/test_v7274.py (depuis le dossier app)
# ====================================================================
import io
import os
import re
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
    with io.open(os.path.join(APP, chemin), "r", encoding="utf-8") as f:
        return f.read()


livre = lire("static/livret_dizaine.html")
gen = lire("scripts/gen_livret_hors_ligne.py")
vue = lire("views/view_espace_membre.py")
journal = lire("README.md")

print("── Le bouton retiré des deux livres ──")
ok("Retour à la couverture" not in livre,
   "livret en ligne : zéro occurrence de « Retour à la couverture »")
ok("Retour à la couverture" not in gen,
   "livret hors ligne : zéro occurrence de « Retour à la couverture »")

print("── La gravure v7.27.4 dans les deux branches du merci ──")
GRAVURE = "v7.27.4 — MOT DU USER"
ok(GRAVURE in livre and GRAVURE in gen,
   "la gravure v7.27.4 posée dans les deux fichiers")

print("── La carte du remerciement reste entière ──")
ok("LA CHAÎNE COMPTE SUR TOI" in livre and "LA CHAÎNE COMPTE SUR TOI" in gen,
   "la tête « LA CHAÎNE COMPTE SUR TOI » partout")
ok("h += '</div>';" in livre and "h += '</div>';" in gen,
   "la carte du merci se referme sans le bouton")
POINTE = "J\\'ai prié ma dizaine aujourd\\'hui"
ok(POINTE in livre and POINTE in gen,
   "le pointage du jour intact (« J'ai prié ma dizaine aujourd'hui »)")
ok("Remettre mes journées dans la chaîne" in livre
   and "Remettre mes journées dans la chaîne" in gen,
   "le pont « Remettre mes journées dans la chaîne » intact")
ok("Dans la mémoire de ce téléphone" in livre
   and "Dans la mémoire de ce téléphone" in gen,
   "la mémoire du téléphone intacte")

print("── La couverture garde sa sortie ──")
ok("function retourAccueil()" in livre and "function retourAccueil()" in gen,
   "retourAccueil() encore en place")
ok("retourAccueil()\">✖ Quitter</button>" in livre
   and "retourAccueil()\">✖ Quitter</button>" in gen,
   "« ✖ Quitter » vit toujours dans le pocket (dans la barre du bas depuis v7.27.5)")

print("── La pagination garde sa règle ──")
ok("const suite = etat.idx < total - 1" in livre
   and "const suite = etat.idx < total - 1" in gen,
   "« Page ▶ » se tait toujours sur la dernière page")

print("── La version et le journal ──")
ok(re.search(r'_VERSION_APPLI = "v7\.27\.[4-9]"', vue) is not None,
   "la version tamponnée v7.27.4 ou plus récente dans la vue espace membre")
ok("### 100. v7.27.4" in journal, "la section 100 au journal")
ok("### 99. v7.27.3" in journal, "la section 99 (la réserve) toujours là")

print()
if _ERR:
    print(f"ÉCHEC — {len(_ERR)} épreuve(s) en défaut :")
    for e in _ERR:
        print(f"  ❌ {e}")
    sys.exit(1)
print(f"BANC v7.27.4 — {_OK} ✅ — la page du remerciement est paisible.")
