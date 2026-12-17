# -*- coding: utf-8 -*-
"""v7.23.0/v7.24.0/v7.24.2/v7.25.0/v7.25.1 — LE GÉNÉRATEUR DU LIVRET HORS-LIGNE
(l'observation 04 de la maison, puis sa suggestion 02) : la dizaine du jour
qui prie SANS internet ni base lointaine — et qui vit AUSSI embarquée dans
l'Espace de Prière, entre l'entête et le pied de page, dans le même onglet
du fil de l'actualité.

v7.27.5 — LES PAGES SEULES DU POCKET, L'OUVERTURE À L'ENTÊTE (le mot du
user) : (g.1) dans le pocket, la couverture « 📿 Ta dizaine du jour » qui
chevauchait CHAQUE page du livre prend sa retraite — quand la page-grain
tournait seule, l'écran retombait sur la bannière et la prière restait
en bas : les pages du livre sont désormais SEULES, identiques à celles
de l'Espace, la prière commence au som de la page tournée ; le compteur
« page X sur Y » ne compte plus de couverture ; la sortie « ✖ Quitter »
s'installe discrètement dans la barre du bas, loin de la prière ;
l'accueil du pocket garde sa bannière (c'est la porte du livre, pas une
page) ; (g.2 côté vue) dans l'Espace, le clic « 📿 Égrener la dizaine »
ouvre le livret À L'ENTÊTE — le _scroll_top (le nonce posé au clic)
remonte la page au som, elle ne s'ouvre plus au pied de page.

v7.25.0 — LES PAGES QUI SE TOURNENT D'UN SEUL CÔTÉ (les suggestions du 10
décembre) : (c.1) le mot « hors-ligne » quitte l'entête et le titre — la
page dit ce qu'elle fait (« il prie sans internet »), plus d'étiquette ;
(c.2 côté page) en embarqué, la couverture SE TAIT — le livret ouvre
directement ses pages, le badge et « 📿 Égrener la dizaine » ne vivent plus
sur la page du livret (le pocket garde sa couverture, seule porte du livre) ;
(c.3) le bouton « Page ▶ » reste (PC, et téléphone en secours) ; les pages
se tournent AUSSI du geste de la droite vers la gauche (swipe avant) ;
(c.4) le bouton « ◀ Page » est retiré, la flèche ← ne tourne plus, le geste
inverse ne fait rien — « on ne recule pas quand on médite le Rosaire » ;
(c.5) chaque grain des 10 « Je vous salue Marie » porte un décompte
invisible de 20 secondes au bout duquel un ✅ centré sous les grains
s'affiche : la page peut être tournée maintenant (au clic, à la flèche ou
au geste — jamais automatiquement, la méditation ne presse personne).

v7.25.1 — LES RETOURS DU MÊME MATIN (le livre apprend ses gestes) :
(d.1) le bouton « Page ▶ » quitte la barre des pages — le compteur
« page X sur Y » reste seul ; le PC tourne à la flèche → du clavier, le
téléphone au geste de la droite vers la gauche, et chaque page-grain se
tourne TOUTE SEULE 5 secondes après son ✅ (le défilement automatique de
la droite vers la gauche) ; tant que le ✅ n'est pas là, la page ne peut
PAS être tournée — le geste et la flèche restent sans effet ;
(d.2) la nouvelle page arrive avec un petit mouvement de la droite
(prefers-reduced-motion respecté) ; (d.3) « 🧹 Effacer ma mémoire »
quitte la couverture du pocket : les journées priées attendent la chaîne,
plus personne ne les efface à la main ; (d.4) sur la page du
remerciement, « ✅ Prié aujourd'hui — toucher pour retirer » est retiré :
une journée priée est priée — il reste le pointage du jour, la mémoire
du téléphone et le pont vers la chaîne.

v7.25.2 — LES DERNIERS AJUSTEMENTS (les retours du même jour encore) :
(e.1) « Page ▶ » revient dans la barre des pages, SUR LE PC SEULEMENT
(« Rétablis-la sur PC "UNIQUEMENT" et que la flèche → du clavier soit
son secours » — le téléphone ne le voit pas, son geste de la droite
vers la gauche suffit) ; le bouton suit le verrou des 20 secondes : il
dort pendant le décompte et s'allume quand le ✅ paraît — rien ne se
tourne avant le ✅ ; sur la dernière page il se tait (rien derrière) ;
(e.2) le bouton « ← Retour au fil de l'actualité » quitte la page du
livret dans l'Espace (la vue) — « l'idée est d'accentuer la
concentration du priant et de ne pas tenter le Diable » ; le fil attend
 derrière le geste de retour du navigateur ; (e.3) le pont
« 🔗 Remettre mes journées dans la chaîne » ouvre la page suivante DANS
LE MÊME ONGLET — plus aucun nouvel onglet, ni dans l'Espace ni dans le
pocket.

v7.25.4 — LE PONT TROUVE LA VRAIE PORTE (le retour de la maison : « une
fois touchée, c'est une page blanche qui s'affiche sans jamais chercher
à développer le lien de navigation reçu »). La page de passage dorée de
v7.25.3 portait DEUX déclencheurs de navigation partis ensemble (méta-
refresh ET le remplacement JS d'adresse) : parti au banc d'essai réel (navigateur
instrumenté, la coquille reproduite cadre pour cadre), le double déclen-
chement tuait la navigation — le document écrit restait COQUILLAGE VIDE
(<html><head></head><body></body></html>) et l'adresse de la chaîne
n'était JAMAIS demandée. Le même banc a congédié les autres portes :
window.top.location (SecurityError), window.parent.location (Security-
Error), l'ancre target=_parent (silence, même au clic réel instrumenté).
La porte qui passe TOUJOURS, trois essais sur trois : POSER une ancre
DANS le document de l'application (même origine) et la CLIQUER — la
navigation appartient alors à ce document lui-même (auto-navigation,
permise même quand son cadre est sandboxé) : une seule navigation, une
seule adresse demandée, aucune page effacée, l'onglet reste unique. C'est
LE MÊME GESTE que le menu de l'application (v7.21.0, _liens_meme_onglet,
validé chez l'hébergeur). Les secours restent : le haut de la fenêtre,
puis naviguer soi. Plus aucune page de passage écrite : d.open()/d.write()
ont quitté le livret.

v7.25.3 — LES TROIS OBSERVATIONS DU MÊME JOUR ENCORE : (f.1) la taille et
la police du livret s'harmonisent à CELLES DE LA SOURCE — les cartes de
l'application (.carte-priere / .cp-para / .cp-titre / .cp-accent) : même
Georgia, corps à 0.95rem, respiration 1.7, titres de blocs à 0.98rem et
de carte à 1.02rem, carte à 14px 16px — le livret et la source se lisent
d'un même œil ; (f.2) LA DERNIÈRE INTENTION DE CHAQUE MYSTÈRE (celle avant
« FRUITS DU MYSTÈRE », la ligne « Intention du prochain dans la chaine de
prière » de mysteres.py) devient LIÉE À LA CHAÎNE quand le livret vit dans
l'Espace : l'application dépose dans le pré-réglage les lignes vivantes de
la réserve (⛓️ Chaîne de la dernière séance → 📚 réserve → « intercède
pour {qui} : {intention} », principale + surplus) et le livret les porte,
les mêmes que la page du Rosaire — le pocket (hors ligne) garde sa ligne
statique, personne n'invente une intention sans la base ; (f.3) LE PONT
FRANCHIT LE MUR DU CADRE : l'iframe de l'Espace est sandboxée SANS
allow-top-navigation — window.top comme window.parent (qui est ici le
haut lui-même) restent muets, et naviguer soi-même incrustait la page
suivante DANS la page (le « double » observé). Désormais le pont écrit,
DANS le document parent (même origine, lui non sandboxé), une page-billet
dorée qui tourne l'onglet elle-même (location.replace) vers la chaîne —
un seul onglet, une seule page, jamais de double.

v7.24.2 — L'INTOUCABLE DES ACCENTS DANS LE CODE (leçon du 9 décembre) : le
versement d'une page à l'hébergeur peut traverser un outil qui lit les octets
UTF-8 comme du CP1252 et les resauve en UTF-8 (« double-encodage »). Toute la
texte française devient « DiocÃ¨se », « fidÃ¨le »… — et surtout : UN NOM DE
VARIABLE ACCENTUÉ (let carrés) devient « carrÃ©s », et © n'est pas une lettre
en JavaScript → SyntaxError → le script meurt d'un coup, la page reste un
coquillage vide (entête + pied, aucun contenu). DÉSORMAIS : (a) le code
JavaScript et CSS n'utilise QUE des noms ASCII (carres, carre) — les accents
restent dans les TEXTES, jamais dans le CODE ; (b) une garde à la génération
refuse toute nouvelle variable accentuée ; (c) la vue lit la page et la
répare elle-même si un versement à double-encodé (l'auto-réparation v7.24.2
de _livret_html_embarque).

Il lit LES MÊMES SOURCES que l'application — les 20 mystères de
mysteres.py et les prières (introductions, Salve Regina) de la vue
membre — puis fabrique UNE page autonome (static/livret_dizaine.html) :
HTML + CSS + JavaScript, aucun appel réseau, aucun serveur, aucune base.

La règle du jour (le portage fidèle du VBA) est réécrite en JavaScript,
mot pour mot depuis mysteres.py ; le banc d'essai test_v7230.py compare
les deux moteurs jour par jour pour chaque numéro — ils doivent dire la
même chose partout.

Les journées priées dorment dans le téléphone (localStorage) et
remontent dans la chaîne par le pont de la mémoire (?pont_jours=…) —
la même porte que l'application du téléphone.

Usage :  python3 scripts/gen_livret_hors_ligne.py
Lancement sans Streamlit : ast.parse lit les constantes, jamais d'import.
"""

import ast
import json
import re
from pathlib import Path

DOSSIER_APP = Path(__file__).resolve().parents[1]
VERSION = "v7.27.5"

# ── 1) LES MYSTÈRES ET LES COULEURS (mysteres.py, sans import) ────────
_arbre_m = ast.parse((DOSSIER_APP / "mysteres.py").read_text(encoding="utf-8"))
MYSTERES = None
COULEURS = None
for _noeud in ast.walk(_arbre_m):
    if isinstance(_noeud, ast.Assign) and len(_noeud.targets) == 1 \
            and isinstance(_noeud.targets[0], ast.Name):
        _nom = _noeud.targets[0].id
        if _nom == "MYSTERES":
            MYSTERES = ast.literal_eval(_noeud.value)
        elif _nom == "COULEURS_TYPES":
            COULEURS = ast.literal_eval(_noeud.value)
assert MYSTERES and len(MYSTERES) == 20, "les 20 mystères doivent être lus"
assert COULEURS, "les couleurs doivent être lues"

# ── 2) LES PRIÈRES DE LA VUE (view_espace_membre.py, sans import) ─────
_arbre_v = ast.parse(
    (DOSSIER_APP / "views" / "view_espace_membre.py").read_text(encoding="utf-8"))
PRIERES = {}
for _noeud in ast.walk(_arbre_v):
    if isinstance(_noeud, ast.Assign) and len(_noeud.targets) == 1 \
            and isinstance(_noeud.targets[0], ast.Name) \
            and _noeud.targets[0].id in ("DIZ_INTRO1", "DIZ_INTRO2",
                                         "DIZ_INTRO3", "DIZ_OUTRO"):
        PRIERES[_noeud.targets[0].id] = ast.literal_eval(_noeud.value)
for _cle in ("DIZ_INTRO1", "DIZ_INTRO2", "DIZ_INTRO3", "DIZ_OUTRO"):
    assert _cle in PRIERES, f"{_cle} doit être lu de la vue"

# ── 3) LA PAGE AUTONOME ───────────────────────────────────────────────
MODELE = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#1A237E">
<title>📿 Le livret de la dizaine · Diocèse de Grand-Bassam</title>
<style>
  :root { --indigo:#1A237E; --indigo2:#283593; --or:#FFD700; }
  * { box-sizing:border-box; margin:0; padding:0; }
  body { font-family:Georgia,'Times New Roman',serif; background:#12142e;
         color:#1a1a1a; min-height:100vh; padding-bottom:90px; }
  .entete { background:linear-gradient(135deg,var(--indigo) 0%,var(--indigo2) 100%);
            padding:18px 14px; text-align:center; border-bottom:3px solid var(--or); }
  .entete .t1 { color:var(--or); font-weight:bold; font-size:1.25rem; }
  .entete .t2 { color:#9fa6d8; font-size:0.8rem; margin-top:4px; }
  /* v7.25.3 — LA TAILLE DE LA SOURCE (l'observation 01) : les cartes du
     livret portent les mêmes chiffres que leurs sœurs de l'application
     (.carte-priere / .cp-para / .cp-titre / .cp-accent) — même Georgia,
     corps 0.95rem, respiration 1.7 : le livret et la source se lisent
     d'un même œil. */
  .carte { background:#FFF9C4; border-radius:12px; padding:14px 16px; margin:10px 8px; }
  .carte-hd { color:var(--indigo); font-weight:bold; font-size:1.02rem;
              border-bottom:1.5px solid var(--indigo); padding-bottom:3px; margin:12px 0 8px 0; }
  .tete-mys { border-radius:12px 12px 0 0; padding:12px 16px; margin:10px 8px 0 8px; color:#fff; }
  .tete-mys .m1 { font-weight:bold; font-size:1rem; }
  .tete-mys .m2 { font-size:0.85rem; opacity:.92; }
  .p-para { line-height:1.7; margin:6px 0; font-size:0.95rem; }
  .p-titre { font-weight:bold; font-size:0.98rem; margin:10px 0 2px 0; }
  .p-centre { text-align:center; color:var(--indigo); font-weight:bold; line-height:1.7; }
  .p-italique { font-style:italic; color:#455a64; }
  /* v7.24.2 — noms ASCII : les accents vivent dans les textes, jamais dans
     le code (un versement à double-encodage tuerait le sélecteur sinon). */
  .carres { display:flex; gap:5px; margin:8px 0 10px 0; flex-wrap:wrap; }
  .carre { width:22px; height:22px; border-radius:4px; display:flex; align-items:center;
           justify-content:center; font-size:0.7rem; font-weight:bold; }
  /* v7.25.0 — le ✅ du décompte invisible : réservation de hauteur pour
     que l'arrivée du signe ne pousse pas la page. */
  .pret { text-align:center; font-size:1.5rem; color:#2e7d32;
          min-height:1.9rem; line-height:1.9rem; margin:2px 0 4px 0; }
  .pastilles { display:flex; justify-content:center; gap:10px; margin:16px 0; flex-wrap:wrap; }
  .pastille { width:52px; height:52px; border-radius:50%; background:var(--or); color:var(--indigo);
              font-weight:bold; font-size:1.2rem; display:flex; align-items:center;
              justify-content:center; }
  .banniere { background:linear-gradient(135deg,var(--indigo) 0%,var(--indigo2) 100%);
              padding:22px; border-radius:15px; text-align:center; margin:12px 8px;
              border:2px solid var(--or); }
  .banniere .b-or { color:var(--or); font-size:1.3rem; font-weight:bold; }
  .banniere .b-blanc { color:#fff; font-size:1rem; margin-top:8px; }
  .banniere .b-doux { color:#9fa6d8; font-size:0.85rem; margin-top:10px; }
  .chaine-ban { display:inline-block; margin-top:12px; background:rgba(255,215,0,0.14);
                border:1px solid var(--or); border-radius:20px; padding:5px 16px;
                color:#FFD000; font-size:0.8rem; line-height:1.6; }
  .modes { display:flex; flex-direction:column; gap:10px; margin:14px 8px; }
  .champ { background:#fff; border:2px solid var(--indigo); border-radius:10px;
           padding:10px 14px; font-size:1.1rem; width:100%; max-width:220px;
           font-family:inherit; text-align:center; }
  .btn { display:inline-block; background:linear-gradient(135deg,var(--indigo) 0%,var(--indigo2) 100%);
         color:var(--or); font-weight:bold; padding:12px 22px; border-radius:12px;
         border:2px solid var(--or); font-size:0.98rem; cursor:pointer;
         font-family:inherit; text-align:center; text-decoration:none; }
  .btn:active { transform:scale(.98); }
  .btn-doux { background:#fff; color:var(--indigo); border:2px solid var(--indigo); }
  .nav { position:fixed; bottom:0; left:0; right:0; background:#1A237E;
         border-top:2px solid var(--or); padding:10px 12px; display:flex;
         align-items:center; z-index:9; }
  .nav .compteur { color:#9fa6d8; font-size:0.8rem; text-align:center; flex:1; }
  /* v7.25.2 — « Page ▶ » revient dans la barre, SUR LE PC SEULEMENT :
     (hover:hover) et (pointer:fine) reconnaissent la souris — le
     téléphone ne voit rien, son geste de la droite vers la gauche
     suffit. Tant que le décompte des 20 secondes court, le bouton
     dort (discret) ; il s'allume quand le ✅ paraît. */
  .btn-page { display:none; background:linear-gradient(135deg,var(--indigo) 0%,var(--indigo2) 100%);
              color:var(--or); font-weight:bold; font-size:0.82rem;
              padding:8px 16px; border-radius:10px; border:2px solid var(--or);
              font-family:inherit; cursor:pointer; white-space:nowrap; }
  .btn-page[disabled] { opacity:.4; cursor:default; }
  @media (hover:hover) and (pointer:fine) { .btn-page { display:inline-block; } }
  /* v7.27.5 — la sortie discrète du pocket : un petit « ✖ Quitter » dans
     la barre du bas, loin de la prière — les pages, elles, restent
     seules. Il ne vit que dans le pocket (l'Espace n'offre aucune
     porte depuis v7.25.2). */
  .btn-quit { background:#fff; color:var(--indigo); border:1.5px solid var(--indigo);
              border-radius:10px; padding:6px 10px; font-size:0.8rem;
              font-weight:bold; font-family:inherit; cursor:pointer;
              white-space:nowrap; }
  /* v7.25.1 — le défilement de la droite vers la gauche : la nouvelle
     page arrive de ce côté, comme le feuillet d'un livre. Le garde-fou
     des réglages « réduire les mouvements » est respecté. */
  @keyframes arrivee { from { opacity:.15; transform:translateX(30px); }
                       to { opacity:1; transform:none; } }
  .tourne { animation:arrivee .35s ease-out; }
  @media (prefers-reduced-motion:reduce) { .tourne { animation:none; } }
  .lien-pont { color:#1565c0; font-weight:bold; }
  .note-doux { font-size:0.82rem; color:#5d5570; line-height:1.6; margin-top:8px; }
  .pied { text-align:center; color:#9fa6d8; font-size:0.78rem; margin:20px 12px; line-height:1.7; }
  .liste-jours { font-size:0.8rem; color:#2e7d32; margin-top:8px; line-height:1.7; }
  details { margin:10px 8px; }
  summary { cursor:pointer; color:var(--indigo); font-weight:bold; padding:8px; }
  /* v7.24.0 — le livret embarqué dans l'Espace : la page vit dans une
     iframe de même origine. Son propre chrome se tait (l'entête et le
     pied du site le portent), et sa barre de pages coule avec le texte —
     plus de barre flottante qui se cachait sous le cadre. */
  body.embarque .entete, body.embarque .pied { display:none !important; }
  body.embarque .nav { position:static; margin:10px 8px 6px 8px;
                       border-radius:12px; }
  body.embarque { padding-bottom:6px; }
</style>
</head>
<body>
<div class="entete">
  <div class="t1">📿 Le livret de la dizaine</div>
  <div class="t2">il prie sans internet · Diocèse de Grand-Bassam · __VERSION__</div>
</div>
<div id="app"></div>
<div class="pied">
  🕊️ Les Équipes du Rosaire — Diocèse de Grand-Bassam · __VERSION__<br>
  Portage fidèle de l'application Android © MOTIAN TOFFÉ Ahua Innocent<br>
  Une fois ouverte, cette page se garde dans le téléphone : elle prie sans réseau.<br>
  <a href="?pont_jours=" style="display:none" id="pont_masque"></a>
</div>
<script>
"use strict";
/* ── LES DONNÉES (les mêmes que l'application) ─────────────────────── */
const MYSTERES = __MYSTERES_JSON__;
const COULEURS = __COULEURS_JSON__;
const PRIERES = __PRIERES_JSON__;
const VERSION = "__VERSION__";

/* ── L'ARRIVÉE DEPUIS L'APPLICATION (v7.24.1 — l'incrustation) ──
   ?embarque=1 : la page vit dans l'Espace de Prière (iframe de même
                 origine) — son chrome se tait, le pont navigue l'onglet.
   __PREGEL_LIVRET__ : v7.24.1 — incrusté dans l'Espace, la page ne
                 demande PLUS son adresse (le sas du nuage retenait
                 /app/static/… — boucles indéfinies) : l'application lit
                 la page sur son disque, dépose les mêmes paramètres dans
                 la fenêtre AVANT ce script, et l'incruste dans la sienne.
                 L'adresse garde la parole quand elle parle (?num=…).
   ?num=N      : le numéro de méditation (1-20) posé par l'application —
                 pas de saisie à refaire, le livre s'ouvre tout seul.
   ?matloc=…   : le membre qui prie — le pont verse SES journées.
   ?jrnais=…   : le jour de naissance du visiteur — le pont verse LES
                 siennes (la même porte, côté public). */
const _Q = new URLSearchParams(window.location.search);
/* v7.24.1 — le pré-réglage incorporé : la fenêtre parle d'abord. */
try {
  const _PRE = window.__PREGEL_LIVRET__;
  if (_PRE && typeof _PRE === "object") {
    for (const _k in _PRE) { _Q.set(_k, _PRE[_k]); }
  }
} catch (_) { }
const EMBARQUE = _Q.get("embarque") === "1";
const PARAM_NUM = parseInt(_Q.get("num") || "", 10);
const PARAM_MATLOC = (_Q.get("matloc") || "").trim();
const PARAM_JRNAIS = parseInt(_Q.get("jrnais") || "", 10);
/* v7.25.3 — LES LIGNES VIVANTES DE LA CHAÎNE (l'observation 02) : quand
   le livret vit dans l'Espace, l'application dépose dans le pré-réglage
   les lignes de la réserve (⛓️ Chaîne de la dernière séance → 📚 réserve
   → « 🕯️ Vierge Marie, mère de Dieu, intercède pour {qui} : {intention} »,
   principale + surplus) en JSON ASCII pur (la leçon du 9 décembre : les
   accents vivent dans les textes, jamais dans le code). La dernière
   intention de chaque mystère quitte son texte statique et porte CES
   lignes. Le pocket, hors ligne, ne reçoit rien : il garde sa ligne
   statique — personne n'invente une intention sans la base. */
const LIGNES_CHAINE = (function() {
  try {
    const r = _Q.get("chaine");
    if (!r) { return []; }
    const v = JSON.parse(r);
    if (!Array.isArray(v)) { return []; }
    return v.map(function(x) { return String(x == null ? "" : x).trim(); })
            .filter(function(x) { return x; });
  } catch (_) { return []; }
})();
if (EMBARQUE) { document.body.classList.add("embarque"); }
/* v7.25.0 — en embarqué, la couverture se tait : le livret ouvre SES pages
   directement — le badge et « 📿 Égrener la dizaine » vivent dans l'Espace,
   plus sur la page du livret.
   v7.27.5 — MOT DU USER (« les pages-grain … que je souhaite [voir]
   seules, identiques à celui en ligne ») : la couverture qui chevauchait
   chaque page du POCKET prend sa retraite à son tour — les pages du livre
   sont seules PARTOUT, en poche comme dans l'Espace. L'accueil du pocket
   garde sa bannière « Ta dizaine du jour » : c'est la porte du livre, pas
   une page. */

/* ── LA RÈGLE DU JOUR (portage fidèle de mysteres.py — le VBA) ─────── */
function normalise(v) { while (v > 20) { v -= 20; } while (v <= 0) { v += 20; } return v; }
function bissextile(a) { if (a % 4 !== 0) return false; if (a % 100 !== 0) return true; return a % 400 === 0; }
function pairStandard(j, n) {
  let r = j + n + (9 - 20);
  if (r < 21) { r = j + n + (9 - 20); if (r <= 0) { r = j + n + 9; } }
  else { r = j + n + (9 - 40); if (r <= 0) { r = j + n + (9 - 20); } }
  return r;
}
function pair31(n) {
  let r = 30 + n + (9 - 20);
  if (r < 21) { } else { r = 30 + n + (9 - 40); if (r <= 0) { r = 30 + n + (9 - 20); } }
  return r;
}
function impairStandard(j, n) {
  let r = j + n + (9 - 10);
  if (r < 21) {
    if (n < 11) { r = j + n + (9 - 10); if (r <= 0) { r = j + n + (9 - 20); } }
    else { r = j + n + (9 - 10); if (r <= 0) { r = j + n + (9 - 20); } }
  } else { r = j + n + (9 - 30); if (r <= 0) { r = j + n + (9 - 10); } }
  return r;
}
function impair31(n) {
  let r = 30 + n + (9 - 30);
  if (r < 21) {
    if (n < 11) { r = 30 + n + (9 - 30); if (r <= 0) { r = 30 + n + (9 - 20); } }
    else { r = 30 + n + (9 - 50); if (r <= 0) { r = 30 + n + (9 - 30); } }
  } else {
    if (n < 11) { r = 30 + n + (9 - 30); if (r <= 0) { r = 30 + n + (9 - 20); } }
    else { r = 30 + n + (9 - 50); if (r <= 0) { r = 30 + n + (9 - 30); } }
  }
  return r;
}
function fev28(n) {
  let r = 28 + n + (9 - 20);
  if (r < 21) { } else { r = 28 + n + (9 - 40); if (r <= 0) { r = 28 + n + (9 - 20); } }
  return r;
}
function fev29(n) {
  let r = 29 + n + (9 - 20);
  if (r < 21) { } else { r = 29 + n + (9 - 40); if (r <= 0) { r = 29 + n + (9 - 20); } }
  return r;
}
function idsDuJour(num, j, m, a) {
  if (num <= 0 || num > 20) return [];
  const derFev = (m === 2 && j === 28 && bissextile(a)) ? 29 : 28;
  const idx = [];
  if (m % 2 === 0) {
    if (m === 2) {
      if (j === 28) {
        if (derFev === 28) {
          const f = normalise(fev28(num)); idx.push(f);
          const g = f < 20 ? f + 1 : 1; idx.push(g);
          const h = g < 20 ? g + 1 : 1; idx.push(h);
        } else { idx.push(normalise(fev28(num))); }
      } else if (j === 29) {
        const f = normalise(fev29(num)); idx.push(f);
        const g = f < 20 ? f + 1 : 1; idx.push(g);
      } else { idx.push(normalise(pairStandard(j, num))); }
    } else {
      if (j === 31) { idx.push(normalise(pair31(num))); }
      else { idx.push(normalise(pairStandard(j, num))); }
    }
  } else {
    if (j === 31) { idx.push(normalise(impair31(num))); }
    else { idx.push(normalise(impairStandard(j, num))); }
  }
  return idx;
}
function parId(id) { return MYSTERES.find(m => m.id === id) || null; }

/* ── LES OUTILS ────────────────────────────────────────────────────── */
function esc(s) {
  return String(s == null ? "" : s)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
function nl(s) { return esc(s).replace(/\n/g, "<br>"); }
function para(t, couleur, gras, taille) {
  return '<p class="p-para" style="' + (couleur ? 'color:' + couleur + ';' : '')
    + (gras ? 'font-weight:bold;' : '') + (taille ? 'font-size:' + taille + ';' : '')
    + '">' + nl(t) + '</p>';
}
function titreBloc(t, couleur) {
  return '<div class="p-titre" style="color:' + couleur + ';">' + esc(t) + '</div>';
}
function couleurDe(m) { return COULEURS[(m.type || "autre").toLowerCase()] || COULEURS["autre"]; }

/* ── LE CADRE (v7.24.0, embarqué) : la page se taille à son contenu et
   remonte l'écran du fil à chaque page tournée — un seul défilement. ── */
function ajusterCadre() {
  if (window.parent === window) return;
  try {
    const f = window.frameElement;
    if (f) f.style.height = Math.max(720, document.documentElement.scrollHeight + 24) + "px";
  } catch (_) { }
  try { window.parent.scrollTo(0, 0); } catch (_) { }
  try {
    const sc = window.parent.document.querySelector(
      "[data-testid='stAppViewContainer'] > .main, section.stMain, .stApp");
    if (sc && sc.scrollTo) sc.scrollTo(0, 0);
  } catch (_) { }
}

/* ── LE PONT (v7.24.0, v7.25.2, v7.25.3, v7.25.4) : l'adresse porte QUI
   prie (?matloc= le membre, ?jrnais= le visiteur) pour que la chaîne
   reçoive les journées à la bonne porte.
   Partout — embarqué comme de poche — le pont ouvre la page suivante
   DANS LE MÊME ONGLET (la demande de la maison). ── */
function pontHref() {
  let u = "/?espace=1";
  if (PARAM_MATLOC) u += "&matloc=" + encodeURIComponent(PARAM_MATLOC);
  else if (PARAM_JRNAIS >= 1 && PARAM_JRNAIS <= 31) u += "&jrnais=" + PARAM_JRNAIS;
  return u + "&pont_jours=" + encodeURIComponent(joursPries().join(","));
}
/* v7.25.4 — LE PONT TROUVE LA VRAIE PORTE (le retour de la maison : la
   page blanche qui ne développe jamais le lien reçu). La page de passage
   dorée de v7.25.3 portait DEUX déclencheurs de navigation partis
   ensemble (méta-refresh ET le remplacement JS d'adresse) : l'un tuait l'autre — le
   document écrit restait coquillage vide (<html><head></head><body>
   </body></html>), la chaîne n'arrivait jamais. Constaté aussi au banc
   d'essai réel : depuis l'iframe sandboxée (sans allow-top-navigation),
   l'ordre au haut (window.top) comme la navigation JS du parent
   (window.parent.location) comme l'ancre target=_parent restent REFUSÉS
   (SecurityError / silence). La porte qui passe TOUJOURS (essayée trois
   fois de suite au banc, et validée par le menu de l'application depuis
   v7.21.0, le même geste) : poser une ancre DANS le document de
   l'application (même origine) et la cliquer — la navigation appartient
   ALORS à ce document lui-même (auto-navigation, permise même quand son
   cadre est sandboxé) : une seule navigation, aucune page effacée,
   l'onglet reste unique, plus jamais le coquillage vide. Les secours :
   le haut de la fenêtre (le livret vivant dehors), puis naviguer soi. */
function pontEmbarque(e) {
  if (!EMBARQUE) return true;
  if (e && e.preventDefault) e.preventDefault();
  const u = pontHref();
  /* la porte du parent : une ancre cliquée DANS le document de
     l'application — la navigation est alors la sienne (permise) */
  try {
    const d = window.parent.document;
    const a = d.createElement("a");
    a.href = u;
    d.body.appendChild(a);
    a.click();
    d.body.removeChild(a);
    return false;
  } catch (_) { }
  /* secours : le haut de la fenêtre (le livret vivant dehors) */
  try { window.top.location.href = u; return false; }
  catch (_) { }
  /* dernier recours : naviguer soi (l'application se recharge, le pont
     vit encore — la chaîne reçoit, jamais un onglet de plus) */
  window.location.href = u;
  return false;
}
/* v7.25.1/v7.25.2 — LE DÉCOMPTE INVISIBLE DES GRAINS ET SON VERROU :
   chaque page « Je vous salue Marie » porte 20 secondes de silence ;
   tant que le ✅ n'est pas là, la page ne peut PAS être tournée — ni au
   geste, ni à la flèche, ni au bouton « Page ▶ » du PC (il dort).
   Au bout des 20 secondes, le ✅ centré sous les grains s'affiche
   (« tu peux tourner maintenant ») et, 5 secondes plus tard, si la page
   n'a pas déjà été tournée, elle se tourne toute seule : le défilement
   automatique de la droite vers la gauche. Les pages sans décompte
   (passage, intentions, Notre Père, Gloria…) ne sont jamais verrouillées. */
var compteTimer = null;
var defileTimer = null;
var DUREE_GRAIN = 20000;  /* les 20 secondes de chaque « Je vous salue Marie » */
var DELAI_DEFILE = 5000;  /* le souffle après le ✅, puis la page tourne seule */
function pageEncoreCompte() {
  const pret = document.getElementById("pret");
  return !!(pret && pret.textContent === "");
}
/* v7.25.2 — le bouton du PC suit le verrou : il dort pendant les 20
   secondes (la souris voit qu'il faut attendre le ✅) et s'allume quand
   la porte s'ouvre. Les pages sans décompte l'allument tout de suite. */
function reglerBouton() {
  const b = document.getElementById("btn-page");
  if (b) { b.disabled = pageEncoreCompte(); }
}
function reglerCompte() {
  if (compteTimer) { clearTimeout(compteTimer); compteTimer = null; }
  if (defileTimer) { clearTimeout(defileTimer); defileTimer = null; }
  const pret = document.getElementById("pret");
  if (!pret) return;
  pret.textContent = "";
  compteTimer = setTimeout(function() {
    const p2 = document.getElementById("pret");
    if (p2) { p2.textContent = "\u2705"; }
    const b = document.getElementById("btn-page");
    if (b) { b.disabled = false; }
    lancerDefile();
  }, DUREE_GRAIN);
}
/* v7.25.1 — le défilement automatique : armé quand le ✅ paraît, annulé
   à chaque page dessinée (si le lecteur a déjà tourné, rien ne tourne
   deux fois). La dernière page n'a rien derrière elle : elle reste. */
function lancerDefile() {
  if (defileTimer) { clearTimeout(defileTimer); defileTimer = null; }
  const total = etat.pages ? etat.pages.length : 0;
  if (etat.idx >= total - 1) return;
  defileTimer = setTimeout(function() { tourner(true); }, DELAI_DEFILE);
}
const CLE_JOURS = "pdr_jours_hl";
const CLE_MODE = "pdr_mode_hl";
function joursPries() {
  try { return JSON.parse(localStorage.getItem(CLE_JOURS) || "[]"); }
  catch (_) { return []; }
}
function pointerJour(iso) {
  const js = joursPries();
  if (js.indexOf(iso) < 0) { js.push(iso); js.sort(); localStorage.setItem(CLE_JOURS, JSON.stringify(js)); }
  dessiner();
}
/* v7.25.1 — « Effacer ma mémoire » et « toucher pour retirer » sont
   retirés : une journée priée est priée — elle attend sagement la chaîne,
   le téléphone la garde, plus personne ne l'efface à la main. */
/* les [R]…[/R] (vers centrés) et [I]…[/I] (italiques) du Père Eyquem */
function blocsTexte(t) {
  const out = [];
  let centre = false, ital = false;
  for (let l0 of t.split("\n")) {
    let l = l0, fin = false;
    if (l.indexOf("[R]") >= 0) { centre = true; l = l.split("[R]").join(""); }
    if (l.indexOf("[/R]") >= 0) { l = l.split("[/R]").join(""); fin = true; }
    if (l.indexOf("[I]") >= 0) { ital = true; l = l.split("[I]").join(""); }
    if (l.indexOf("[/I]") >= 0) { l = l.split("[/I]").join(""); fin = true; }
    out.push({ l: l, centre: centre, ital: ital, fin: fin });
    if (fin) { if (centre) centre = false; if (ital) ital = false; }
  }
  return out;
}
function renduRiche(t) {
  let out = "";
  for (const b of blocsTexte(t)) {
    if (!b.l.trim()) { out += "<br>"; continue; }
    const style = (b.centre ? 'text-align:center; color:var(--indigo); font-weight:bold;' : '')
      + (b.ital ? 'font-style:italic; color:#455a64;' : '');
    out += '<p class="p-para" style="' + style + '">' + nl(b.l) + '</p>';
  }
  return out;
}

/* ── LES PAGES DU LIVRE ───────────────────────────────────────────── */
function pagesPour(ids) {
  const pages = [];
  for (const id of ids) {
    const m = parId(id);
    if (!m) continue;
    if (m.id === 1) {
      pages.push({ t: "intro", i: 0 });
      pages.push({ t: "intro", i: 1 });
      pages.push({ t: "intro", i: 2 });
    }
    pages.push({ t: "contenu", m: m });
    pages.push({ t: "intentions", m: m });
    pages.push({ t: "notrepere", m: m });
    for (let g = 1; g <= 10; g++) { pages.push({ t: "grain", m: m, g: g }); }
    pages.push({ t: "gloria", m: m });
    if (m.id === 20) { pages.push({ t: "outro" }); }
  }
  pages.push({ t: "merci" });
  return pages;
}

/* ── L'ÉTAT ───────────────────────────────────────────────────────── */
let etat = { vue: "accueil", num: null, pages: null, idx: 0 };
let modeChoix = "membre";
try {
  const mSauv = JSON.parse(localStorage.getItem(CLE_MODE) || "null");
  if (mSauv && mSauv.mode) modeChoix = mSauv.mode;
} catch (_) { }

function aujourdhuiIso() {
  const d = new Date();
  return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0")
    + "-" + String(d.getDate()).padStart(2, "0");
}

/* ── LES ÉCRANS ───────────────────────────────────────────────────── */
function ecranAccueil() {
  const auj = new Date();
  const js = joursPries();
  let h = '<div class="banniere">'
    + '<div class="b-or">📿 Ta dizaine du jour</div>'
    + '<div class="b-blanc">Un jour, une dizaine — la même règle que l\'application,'
    + ' sans internet ni base lointaine.</div>'
    + '<div class="b-doux">' + auj.toLocaleDateString("fr-FR",
      { weekday: "long", day: "numeric", month: "long", year: "numeric" })
    + ' · ' + VERSION + '</div>'
    + '<div class="chaine-ban">🕯️ Au cœur de votre dizaine : l\'intention du prochain,'
    + ' à porter pendant 20 jours — LA CHAÎNE DE PRIÈRE UNIVERSELLE</div>'
    + '</div>';
  h += '<div class="modes">'
    + '<button class="btn' + (modeChoix === "membre" ? "" : " btn-doux") + '" onclick="choisirMode(\'membre\')">📿 Je suis membre — mon N° de méditation (1 - 20)</button>'
    + '<button class="btn' + (modeChoix === "visiteur" ? "" : " btn-doux") + '" onclick="choisirMode(\'visiteur\')">🕯️ Je suis visiteur — mon jour de naissance (1 - 31)</button>'
    + '</div>';
  if (modeChoix === "membre") {
    h += '<div style="text-align:center; margin:14px 8px;">'
      + '<input id="champ-num" class="champ" type="number" min="1" max="20" placeholder="N° 1 - 20">'
      + '<div style="margin-top:12px;"><button class="btn" onclick="ouvrirMembre()">📿 Égrener la dizaine</button></div>'
      + '<div class="note-doux">Ton numéro de méditation est celui de ta fiche —'
      + ' demande-le à ta responsable d\'équipe s\'il t\'échappe.</div></div>';
  } else {
    h += '<div style="text-align:center; margin:14px 8px;">'
      + '<input id="champ-num" class="champ" type="number" min="1" max="31" placeholder="Jour 1 - 31">'
      + '<div style="margin-top:12px;"><button class="btn" onclick="ouvrirVisiteur()">🕯️ Égrener la dizaine</button></div>'
      + '<div class="note-doux">Comme dans l\'application : au-delà de 20, ton jour'
      + ' porte la dizaine du jour correspondant (21 → 1, 31 → 11).</div></div>';
  }
  if (js.length) {
    h += '<details open><summary>🧵 Mes journées priées hors ligne (' + js.length + ')</summary>'
      + '<div class="liste-jours">' + esc(js.join(" · ")) + '</div>'
      + '<div style="text-align:center; margin-top:10px;">'
      + '<a class="btn" href="' + pontHref()
      + '" onclick="return pontEmbarque(event)">🔗 Remettre mes journées dans la chaîne</a></div>'
      + '<div class="note-doux">Le lien ouvre l\'Espace de Prière (il faut le réseau) —'
      + ' la chaîne ne compte jamais deux fois la même journée. Hors ligne,'
      + ' tes journées attendent sagement dans ce téléphone.</div></details>';
  }
  h += '<div class="pied">Cette page vit sans serveur : ni base lointaine, ni attente.'
    + ' Le reçu et le pointage de la chaîne restent dans l\'application connectée.</div>';
  return h;
}
function choisirMode(m) { modeChoix = m; etat.num = null;
  try { localStorage.setItem(CLE_MODE, JSON.stringify({ mode: m })); } catch (_) { }
  dessiner(); }
function ouvrirMembre() {
  const v = parseInt((document.getElementById("champ-num") || {}).value, 10);
  if (!v || v < 1 || v > 20) { alert("Entre ton numéro de méditation (1 à 20)."); return; }
  etat.num = v;
  lancerLivre(v);
}
function ouvrirVisiteur() {
  const v = parseInt((document.getElementById("champ-num") || {}).value, 10);
  if (!v || v < 1 || v > 31) { alert("Entre ton jour de naissance (1 à 31)."); return; }
  /* le jour de naissance se ramène au numéro, comme dans l'application
     (au-delà de 20 : 21 → 1, 25 → 5, 31 → 11). */
  etat.num = v > 20 ? v - 20 : v;
  lancerLivre(etat.num);
}
function lancerLivre(num) {
  /* v7.27.5 — le livre ouvre sa première page, seule : plus de couverture
     au-dessus (le numéro qui prie vit dans l'accueil du pocket). */
  etat.num = num;
  const d = new Date();
  const ids = idsDuJour(num, d.getDate(), d.getMonth() + 1, d.getFullYear());
  if (!ids.length) { alert("Ce numéro n'ouvre aucune dizaine."); return; }
  etat.vue = "livre";
  etat.pages = pagesPour(ids);
  etat.idx = 0;
  dessiner();
  window.scrollTo(0, 0);
}

/* v7.27.5 — pageCouverture prend sa retraite : la couverture ne chevauche
   plus les pages du pocket (pages seules, identiques à celles de
   l'Espace). Les pastilles du jour vivent sur l'accueil du pocket et
   dans le badge de l'Espace — la prière, elle, commence au som de sa
   page. */

function cartePage(interieur, couleurTete, tete1, tete2) {
  let h = "";
  if (couleurTete) {
    h += '<div class="tete-mys" style="background:' + couleurTete + ';">'
      + '<div class="m1">' + tete1 + '</div>'
      + (tete2 ? '<div class="m2">' + tete2 + '</div>' : "") + '</div>'
      + '<div class="carte" style="border-radius:0 0 12px 12px; margin-top:0;">' + interieur + '</div>';
  } else {
    h += '<div class="carte">' + interieur + '</div>';
  }
  return h;
}

function pageHtml(p) {
  const INTROS = [PRIERES.DIZ_INTRO1, PRIERES.DIZ_INTRO2, PRIERES.DIZ_INTRO3];
  if (p.t === "intro") {
    return cartePage('<div class="carte-hd">INTRODUCTION</div>' + renduRiche(INTROS[p.i]));
  }
  if (p.t === "outro") {
    return cartePage('<div class="carte-hd">FIN DU ROSAIRE</div>' + renduRiche(PRIERES.DIZ_OUTRO));
  }
  if (p.t === "merci") {
    const auj = aujourdhuiIso();
    const pries = joursPries();
    const pointe = pries.indexOf(auj) >= 0;
    let h = '<div class="carte"><div class="carte-hd">📿 LA CHAÎNE COMPTE SUR TOI</div>'
      + '<p class="p-para" style="text-align:center; font-size:1.15rem; color:#1A237E; font-weight:bold; margin:14px 0;">'
      + '🙏 Merci Sainte Mère de Dieu pour ton aide de ce jour !</p>';
    /* v7.25.1 — le bouton « toucher pour retirer » est retiré : une
       journée priée est priée. Il reste le pointage du jour (quand le
       jour n'est pas encore noté), la mémoire du téléphone et le pont. */
    if (!pointe) {
      h += '<div style="text-align:center; margin:12px 0;">'
        + '<button class="btn" onclick="pointerJour(\'' + auj + '\')">✅ J\'ai prié ma dizaine aujourd\'hui</button>'
        + '</div>';
    }
    if (pries.length) {
      h += '<div class="liste-jours">🧵 Dans la mémoire de ce téléphone : '
        + esc(pries.join(" · ")) + '</div>'
        + '<div style="text-align:center; margin-top:10px;">'
        + '<a class="btn" href="' + pontHref()
        + '" onclick="return pontEmbarque(event)">🔗 Remettre mes journées dans la chaîne</a></div>'
        + '<div class="note-doux">Le lien ouvre l\'Espace de Prière (il faut le réseau).'
        + ' Hors ligne, tes journées attendent ici — la chaîne ne compte jamais deux'
        + ' fois la même journée.</div>';
    }
    /* v7.27.4 — MOT DU USER : la page du remerciement perd son bouton de
       retour à la couverture. La gratitude clôt le livre : la page se
       tait, paisible, et le lecteur referme le livre, la prière finie. */
    h += '</div>';
    return h;
  }
  const m = p.m;
  const coul = couleurDe(m);
  if (p.t === "contenu") {
    return cartePage(
      titreBloc("PASSAGE", coul) + para(m.passage)
      + titreBloc("MÉDITATION", coul) + para(m.meditation),
      coul, esc(m.id + " — " + m.titre), "📖 " + esc(m.reference));
  }
  if (p.t === "intentions") {
    let ih = "";
    for (let ligne of (m.intentions || "").split("\n")) {
      ligne = ligne.trim().replace(/^\*+/, "").trim();
      if (!ligne) continue;
      if (ligne.toLowerCase().indexOf("intention du prochain") >= 0) {
        /* v7.25.3 — la dernière intention est LIÉE À LA CHAÎNE : quand
           l'Espace a déposé les lignes vivantes de la réserve, chacune
           prend la place du texte statique (principale + surplus, au
           même modèle que la page du Rosaire de l'application). Sans
           elles (pocket hors ligne), la ligne statique reste. */
        if (LIGNES_CHAINE.length) {
          for (let cl of LIGNES_CHAINE) { ih += para(cl, "#1a1a1a", true); }
        } else {
          ih += para("🕯️ Vierge Marie, mère de Dieu, intercède : " + ligne, "#1a1a1a", true);
        }
      } else {
        ih += para("🕯️ Vierge Marie, mère de Dieu, intercède : " + ligne);
      }
    }
    let fh = "";
    for (let ligne of (m.fruits || "").split("\n")) {
      if (ligne.trim()) fh += para("✨ " + ligne.trim());
    }
    return cartePage(titreBloc("INTENTIONS", coul) + ih
      + titreBloc("FRUITS DU MYSTÈRE", coul) + fh,
      coul, esc(m.id + " — " + m.titre), "📖 " + esc(m.reference));
  }
  if (p.t === "notrepere") {
    return cartePage(titreBloc("NOTRE PÈRE", coul)
      + para("Notre Père, qui es aux cieux,\nque ton nom soit sanctifié,\nque ton règne vienne,\nque ta volonté soit faite\nsur la terre comme au ciel.\n\nDonne-nous aujourd’hui notre pain de ce jour. Pardonne-nous nos offenses, comme nous pardonnons aussi à ceux qui nous ont offensés. Et ne nous laisse pas entrer en tentation, mais délivre-nous du Mal. Amen!"),
      coul, esc(m.id + " — " + m.titre), "📖 " + esc(m.reference));
  }
  if (p.t === "grain") {
    const claus = (m.clausules || [])[p.g - 1] || "";
    let carres = "";  /* v7.24.2 : nom ASCII — l'ancien nom accentué mourait en double-encodage */
    for (let i = 1; i <= 10; i++) {
      carres += '<div class="carre" style="background:' + (i <= p.g ? "#1A237E" : "#cccccc")
        + ';color:' + (i === p.g ? "#ffffff" : "#888888") + ';">' + i + '</div>';
    }
    return cartePage('<div class="carres">' + carres + '</div>'
      + '<div class="pret" id="pret"></div>'
      + para("Je vous salue Marie, pleine de grâce,\nle Seigneur est avec vous.\nVous êtes bénie entre toutes les femmes,")
      + para("et Jésus, " + claus, coul, true)
      + para("le fruit de vos entrailles, est béni.")
      + para("Sainte Marie, Mère de Dieu,\npriez pour nous pauvres pécheurs,\nmaintenant et à l’heure de notre mort.\nAmen!"),
      coul, esc(m.id + " — " + m.titre), "📖 Grain " + p.g + " sur 10");
  }
  if (p.t === "gloria") {
    return cartePage(titreBloc("GLORIA PATRI", coul)
      + para("Gloria patri, et Filio, et Spiritui Sancto.\nSicut erat in principio, et nunc, et semper, et in saecula saeculorum. Amen!\n\nÔ mon Jésus, pardonne-nous nos péchés; préserve-nous du feu de l’Enfer, attire au Ciel toutes les âmes, principalement celles qui ont le plus besoin de ta miséricorde. Amen!\n\nNotre Dame du très Saint Rosaire!\nPriez pour nous!"),
      coul, esc(m.id + " — " + m.titre), "📖 " + esc(m.reference));
  }
  return "";
}

function retourAccueil() {
  etat.vue = "accueil";
  dessiner();
  window.scrollTo(0, 0);
}

function dessiner() {
  const app = document.getElementById("app");
  if (etat.vue === "accueil") {
    app.innerHTML = ecranAccueil();
    const ancien = (etat.num ? String(etat.num) : "");
    const champ = document.getElementById("champ-num");
    if (champ && ancien) champ.value = ancien;
    ajusterCadre();
    return;
  }
  /* v7.27.5 — MOT DU USER : les pages seules, identiques à celles de
     l'Espace — plus de couverture au-dessus de la prière. */
  let h = "";
  if (etat.pages && etat.pages.length) {
    const p = etat.pages[etat.idx];
    h += '<div class="tourne">' + pageHtml(p) + '</div>';
    const total = etat.pages.length;
    /* v7.25.2 — « Page ▶ » revient dans la barre, SUR LE PC SEULEMENT
       (le téléphone ne le voit pas : son geste de la droite vers la
       gauche suffit). La flèche → du clavier reste son secours. Il dort
       pendant les 20 secondes du décompte (reglerBouton), s'allume quand
       le ✅ paraît, et se tait sur la dernière page (rien derrière elle).
       La page-grain tourne toujours seule 5 secondes après son ✅.
       v7.27.5 — le compteur ne compte plus de couverture : les pages
       sont seules partout (page 1 = la première page du livre). Et la
       barre du pocket porte sa sortie discrète « ✖ Quitter » (l'Espace,
       sans aucune porte depuis v7.25.2, ne la reçoit pas). */
    const suite = etat.idx < total - 1
      ? '<button class="btn-page" id="btn-page" onclick="tourner()">Page ▶</button>'
      : "";
    h += '<div class="nav">'
      + (EMBARQUE ? ""
          : '<button class="btn-quit" onclick="retourAccueil()">✖ Quitter</button>')
      + '<div class="compteur">page ' + (etat.idx + 1) + ' sur ' + total
      + ' — ' + (p.t === "intro" ? "introduction"
        : p.t === "outro" ? "fin du rosaire"
        : p.t === "merci" ? "remerciement"
        : p.t === "grain" ? p.m.titre.toLowerCase() + " · je vous salue " + p.g
        : p.m ? p.m.titre.toLowerCase() : "") + '</div>'
      + suite + '</div>';
  }
  app.innerHTML = h;
  ajusterCadre();
  reglerCompte();
  reglerBouton();
}
/* v7.25.1/v7.25.2 — tourner ne connaît qu'un chemin : le suivant. Et
   tant que le décompte des 20 secondes court (le ✅ absent), le chemin
   est fermé au geste, au bouton « Page ▶ » du PC comme à la flèche —
   seul le défilement automatique passe (auto = vrai), et il n'entre
   qu'après le ✅. */
function tourner(auto) {
  if (!auto && pageEncoreCompte()) return;
  const total = etat.pages ? etat.pages.length : 0;
  const nouveau = etat.idx + 1;
  if (nouveau >= total) return;
  etat.idx = nouveau;
  dessiner();
  window.scrollTo(0, 0);
}
document.addEventListener("keydown", (e) => {
  if (etat.vue !== "livre") return;
  if (e.key === "ArrowRight") tourner();
});
/* v7.25.0/v7.25.1 — LE GESTE DU TÉLÉPHONE : la page se tourne de la
   droite vers la gauche. Le geste inverse (de la gauche vers la droite)
   ne fait rien, comme le bouton ◀ parti. Le défilement vertical reste
   entier. Tant que le ✅ n'est pas affiché, le geste reste sans effet. */
let gesteX = 0, gesteY = 0;
document.addEventListener("touchstart", (e) => {
  if (etat.vue !== "livre") return;
  gesteX = e.changedTouches[0].clientX;
  gesteY = e.changedTouches[0].clientY;
}, { passive: true });
document.addEventListener("touchend", (e) => {
  if (etat.vue !== "livre") return;
  const dx = e.changedTouches[0].clientX - gesteX;
  const dy = e.changedTouches[0].clientY - gesteY;
  if (dx < -40 && Math.abs(dx) > Math.abs(dy) * 1.5) { tourner(); }
}, { passive: true });
/* v7.24.0 — arrivé de l'application (?num=…) : le livre s'ouvre tout
   seul, à la première page de la dizaine du jour. Sinon, l'accueil. */
if (PARAM_NUM >= 1 && PARAM_NUM <= 20) { lancerLivre(PARAM_NUM); }
else { dessiner(); }
</script>
</body>
</html>
"""

PAGE = (MODELE
        .replace("__VERSION__", VERSION)
        .replace("__MYSTERES_JSON__", json.dumps(MYSTERES, ensure_ascii=False))
        .replace("__COULEURS_JSON__", json.dumps(COULEURS, ensure_ascii=False))
        .replace("__PRIERES_JSON__", json.dumps(PRIERES, ensure_ascii=False)))

# ── 4) LA GARDE DES NOMS (v7.24.2) ────────────────────────────────────
# Le code (JavaScript, CSS, identifiants) ne doit porter AUCUN accent :
# un versement à double-encodage transformerait « carrés » en « carrÃ©s »
# et © n'est pas une lettre JS → SyntaxError → page-coquillage vide.
# Les accents vivent dans les TEXTES affichés, jamais dans le CODE.
_garde = re.search(
    r"(?:let|const|var|function)\s+[A-Za-z_$\u00c0-\u024f]*[éèêëàâäùûüôöîïçÉÈÊËÀÂÄÙÛÜÔÖÎÏÇ]",
    PAGE)
assert not _garde, ("v7.24.2 — un identifiant accentué est revenu dans le code : "
                    + _garde.group(0))
for _mot in ("carré", "carrés"):
    assert _mot not in PAGE, "v7.24.2 — l'ancien nom accentué « " + _mot + " » traîne"

SORTIE = DOSSIER_APP / "static" / "livret_dizaine.html"
SORTIE.write_text(PAGE, encoding="utf-8")
_octets = SORTIE.stat().st_size
print(f"📖 Livret écrit : {SORTIE.relative_to(DOSSIER_APP)} ({_octets:,} octets)".replace(",", " "))
