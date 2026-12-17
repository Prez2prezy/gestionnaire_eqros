# ====================================================================
# scripts/test_v7275.py — LE BANC D'ÉPREUVE v7.27.5 (fonctionnel)
# LES PAGES SEULES DU POCKET, L'OUVERTURE À L'ENTÊTE — le mot du user :
#  « les pages-grain … que je souhaite tourner seule identique à celui en
#  ligne » et « lorsque l'on clique sur "Égrener la dizaine". Elle
#  s'ouvre au pied de page. Je souhaite que cette page s'ouvre à
#  l'entête ».
# Banc : la couverture ne chevauche plus les pages du pocket (pageCouverture
#  et AVEC_COUV à la retraite, le livre ouvre nu), le compteur ne compte
#  plus de couverture, la sortie « ✖ Quitter » vit dans la barre du pocket
#  et l'Espace n'en reçoit pas, l'accueil du pocket garde sa bannière, le
#  tourne-seul et son verrou intacts, la page paisible v7.27.4 intacte,
#  le livret en ligne s'ouvre à l'entête (le nonce posé au clic, le
#  _scroll_top dans la branche du livret), la version tamponnée v7.27.5,
#  la cache du service worker avance (livret-v7275) et la section 101 au
#  journal.
# Lance : python3 scripts/test_v7275.py (depuis le dossier app)
# ====================================================================
import io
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
    with io.open(os.path.join(APP, chemin), "r", encoding="utf-8") as f:
        return f.read()


livre = lire("static/livret_dizaine.html")
gen = lire("scripts/gen_livret_hors_ligne.py")
vue = lire("views/view_espace_membre.py")
sw = lire("static/sw.js")
journal = lire("README.md")

print("── La couverture ne chevauche plus les pages du pocket ──")
ok("function pageCouverture" not in livre and "function pageCouverture" not in gen,
   "pageCouverture à la retraite dans les deux fichiers")
ok("AVEC_COUV" not in livre and "AVEC_COUV" not in gen,
   "AVEC_COUV à la retraite dans les deux fichiers")
ok('  let h = "";' in livre and '  let h = "";' in gen,
   "le livre ouvre nu (aucune bannière au-dessus des pages)")
ok("v7.27.5" in livre and "v7.27.5" in gen,
   "la gravure v7.27.5 posée dans les deux fichiers")

print("── Le compteur ne compte plus de couverture ──")
ok("+ '<div class=\"compteur\">page ' + (etat.idx + 1) + ' sur ' + total" in livre
   and "+ '<div class=\"compteur\">page ' + (etat.idx + 1) + ' sur ' + total" in gen,
   "« page X sur Y » compte les pages seules, partout")

print("── La sortie discrète du pocket ──")
ok("btn-quit" in livre and "btn-quit" in gen,
   "le petit « ✖ Quitter » est stylé dans les deux fichiers")
ok('(EMBARQUE ? ""' in livre and '(EMBARQUE ? ""' in gen
   and "retourAccueil()\">✖ Quitter</button>" in livre
   and "retourAccueil()\">✖ Quitter</button>" in gen,
   "« ✖ Quitter » vit dans la barre du pocket seulement")
ok("retourAccueil()" in livre and "retourAccueil()" in gen,
   "retourAccueil() porte toujours la sortie")

print("── L'accueil du pocket garde sa porte ──")
ok("Un jour, une dizaine" in livre and "Un jour, une dizaine" in gen,
   "la bannière « Ta dizaine du jour » reste sur l'accueil")
ok("ouvrirMembre()" in livre and "ouvrirMembre()" in gen
   and "ouvrirVisiteur()" in livre and "ouvrirVisiteur()" in gen,
   "l'accueil ouvre le livre comme avant")

print("── Le tourne-seul et son verrou intacts ──")
ok("DUREE_GRAIN = 20000" in livre and "DUREE_GRAIN = 20000" in gen,
   "les 20 secondes de chaque « Je vous salue Marie »")
ok("DELAI_DEFILE = 5000" in livre and "DELAI_DEFILE = 5000" in gen,
   "le souffle de 5 secondes après le ✅")
ok("function lancerDefile()" in livre and "function lancerDefile()" in gen,
   "le défilement automatique toujours armé")
ok("function pageEncoreCompte()" in livre and "function pageEncoreCompte()" in gen,
   "le verrou du décompte toujours là")

print("── La page paisible v7.27.4 intacte ──")
ok("Retour à la couverture" not in livre and "Retour à la couverture" not in gen,
   "zéro occurrence de « Retour à la couverture »")
ok("v7.27.4 — MOT DU USER" in livre and "v7.27.4 — MOT DU USER" in gen,
   "la gravure v7.27.4 toujours posée")
ok("LA CHAÎNE COMPTE SUR TOI" in livre and "LA CHAÎNE COMPTE SUR TOI" in gen,
   "la tête du remerciement toujours là")

print("── Le livret en ligne s'ouvre à l'entête ──")
ok('"diz_livret_nonce"] = int(' in vue,
   "le nonce de l'ouverture est posé au clic « Égrener »")
ok('_scroll_top("livret" + str(st.session_state.get("diz_livret_nonce", 0)))' in vue,
   "le _scroll_top remonte la page dans la branche du livret")
ok('_scroll_top("cov")' in vue,
   "le _scroll_top de la couverture reste en place")

print("── La version, la cache et le journal ──")
ok('_VERSION_APPLI = "v7.27.5"' in vue,
   "la version tamponnée v7.27.5 dans la vue espace membre")
ok("const VERSION = \"v7.27.5\"" in livre and 'VERSION = "v7.27.5"' in gen,
   "le livret dit v7.27.5")
ok("CACHE_LIVRET = 'livret-v7275'" in sw,
   "la cache du service worker avance (livret-v7275)")
ok("### 101. v7.27.5" in journal, "la section 101 au journal")
ok("### 100. v7.27.4" in journal, "la section 100 (le merci paisible) toujours là")
ok("### 99. v7.27.3" in journal, "la section 99 (la réserve) toujours là")

print()
if _ERR:
    print(f"ÉCHEC — {len(_ERR)} épreuve(s) en défaut :")
    for e in _ERR:
        print(f"  ❌ {e}")
    sys.exit(1)
print(f"BANC v7.27.5 — {_OK} ✅ — les pages sont seules, l'ouverture à l'entête.")
