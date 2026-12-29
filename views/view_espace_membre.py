# ====================================================================
# view_espace_membre.py — VERSION 7.8.11 (mise en page du feuillet)
# v7.27.0 : LA GALERIE + DIT LA CHAÎNE VRAIE — les Souvenirs 🏞️ et
#   Témoignages 💬 sont posés par le Service Communication (onglet
#   « 🖼️ Galerie + » du canal 📡, avant « 🎵 Musique »), validés au
#   SAS par le diocèse, puis montrés ici à toute la communauté.
#   Et l'✨ Évangile (AELF) se prépare en avance : curseur de date
#   « ⬅️ Hier / Demain ➡️ » + auto-avance après chaque soumission.
# v7.26.4 : LA CARTE « 🔔 ME RAPPELER MA DIZAINE » VIT AU GRAND JOUR
#   (le mot de la maison : « il faut revoir son fonctionnement — il m'est
#   avis qu'il n'est pas opérationnel. Il vaut mieux traiter avant de
#   filmer! »). Trois grains : ① LA PREUVE IMMÉDIATE — le téléphone qui
#   dit oui reçoit TOUT DE SUITE sa notification de bienvenue (« C'est
#   noté », posée dans app.py via services.push_bienvenue), plus jamais
#   un oui lancé dans le noir qui ne prouve rien avant la prochaine ronde ;
#   ② LA CHAÎNE EN DIRECT — la carte affiche l'état vivant des rondes
#   (services.rondes_etat_texte : ronde servie, rappels partis, prochaine
#   à venir) au lieu de laisser le fidèle deviner ; ③ LA VÉRITÉ SUR
#   TELEGRAM — tant que le token n'est pas branché sur la maison, la carte
#   le dit honnêtement (« pas encore branché sur cette maison ») au lieu
#   d'envoyer attendre un rappel qui ne peut pas partir. Et le grelon
#   scripts/rondes_cron.py (crontab) fait frapper les 4 rondes à l'heure
#   même quand personne ne visite l'application.
# v7.26.3 : LA RUBRIQUE « 🙏 VOS INTENTIONS À UNE ÉQUIPE » NE S'EFFACE PLUS
#   (le mot de la maison, capture à l'appui : « n'est toujours pas
#   disponible »). La cause vraie était SILENCIEUSE : un visiteur arrivé au
#   niveau DIOCÈSE (sans QR de paroisse — ni ?p=, ni paroisse_origine)
#   laissait pid=None et la carte se taisait (`if not pid: return`) — de
#   même pour une paroisse sans équipe. Désormais : paroisse du contexte
#   d'abord ; sinon TOUTES les équipes du diocèse, CHACUNE ÉTIQUETÉE DE SA
#   PAROISSE (« Équipe Jean-Paul II — Saint-Joseph ») au sélecteur, dans le
#   titre du choix et dans le message de succès ; et si la base ne compte
#   aucune équipe du tout, la carte reste à l'œil avec sa bannière et un mot
#   d'attente. L'intention part toujours chez l'équipe choisie : son
#   responsable la reçoit dans « 📌 Suivi et Agenda → 🙏 », la Zone du jour
#   de SA paroisse la recueille. Aucun autre pixel ne bouge.
# v7.26.2 : LA RUBRIQUE « 🙏 VOS INTENTIONS À UNE ÉQUIPE » REPREND SA PLACE
#   À L'ŒIL (le retour de la maison : « elle a disparu sinon a été aplatie »)
#   : le dépliant « 📿 Découvrez les Équipes du Rosaire ! » — revenu dans le
#   fil en v7.26.1 DÉPLIÉ (rentrée pastorale) — noyait sous ses ~3 500 px
#   la rubrique des intentions (à ~3 600 px du haut de l'Accueil : plus
#   rien à l'écran, la carte dorée écrasée entre le dépliant et « 🕯️ Un
#   jour, une dizaine »). Le code du dépliant annonçait déjà le geste :
#   « Repassez à False quand la période de présentation sera finie » — la
#   période est finie : DEPLIANT_OUVERT repasse à False, le dépliant se
#   présente PLIÉ À L'ARRIVÉE (une carte, qui s'ouvre d'un clic, comme en
#   v7.25.3), et l'Accueil redevient court : bienvenue → dépliant plié →
#   🙏 intentions → 🕯️ dizaine → fil. Aucun autre pixel ne bouge.
# v7.26.1 : LE TUTORIEL TEXTUEL PREND SA RETRAITE (la demande : « retirer
#   le tutoriel anciennement mis sur l'espace ») : la rubrique « 🎓
#   Tutoriel » (v7.26.0) quitte les deux menus, le routage des deux espaces,
#   le pied de page et le fil — l'enseignement vit désormais dans les VIDÉOS
#   du tutoriel de la maison. Le dépliant « 📿 Découvrez les Équipes du
#   Rosaire ! » reprend sa place d'antan dans le fil de l'actualité (plié à
#   volonté, comme avant la fusion). ET LE « 💰 TOUT RÉGLER » DIT TOUT : le
#   panneau de déclaration rassemble TOUTES les dettes du registre — les
#   lignes d'expéditions dues, la mensuelle pas encore déclarée et le
#   restant de l'abonnement — un seul geste, jamais une ligne oubliée
#   derrière le total (avant : une seule ligne s'affichait).
# v7.26.0 : LE GRAND CHANTIER DU TUTORIEL — LA FUSION (les réponses du 11
#   décembre : « une rubrique, le contenu découverte absorbé, une seule
#   porte ») : la rubrique « 🎓 Tutoriel » entre DERNIÈRE dans les menus
#   de l'Espace (les indices ?r= existants ne bougent pas d'un cran) et
#   dit tout en deux parties : Partie 1 « 📿 Découvre les Équipes du
#   Rosaire » (le dépliant du fil de l'actualité est ABSORBÉ — contenu
#   identique, mot pour mot, photos comprises), Partie 2 « 📲 Pose le
#   raccourci Rosaire » (les gestes des pages d'installation
#   install_rosaire*.html — qui restent au service des QR et des flyers —
#   rendus en étapes dorées 1→6, Android ⋮ et iPhone Partager, avec la
#   capture du diocèse). Le fil de l'actualité garde la carte-porte dorée
#   qui ouvre la rubrique : une seule porte, posée à sa place.
# v7.25.1 : LES RETOURS DU MÊME MATIN (le livret de l'Espace les vit de
#   l'intérieur, la page du membre ne change pas) : le livret embarqué
#   perd le bouton « Page ▶ » (le compteur « page X sur Y » reste seul —
#   le PC tourne à la flèche → du clavier, la page-grain tourne seule
#   après son ✅) ; dans le livret, tant que le ✅ des 20 secondes n'est
#   pas affiché, la page ne peut PAS être tournée ; « 🧹 Effacer ma
#   mémoire » et « ✅ Prié aujourd'hui — toucher pour retirer » sont
#   retirés du livret de poche : une journée priée est priée, elle attend
#   sagement la chaîne.
# v7.25.0 : LA PAGE QUI SE RESERRRE ENCORE (les observations et suggestions
#   du 10 décembre) : (01) après la validation du jour de naissance, la page
#   ne porte plus le badge « 🕯️ Un jour, une dizaine » ni sa saisie —
#   l'entête, le pack « 📿 Ta dizaine du jour », le bouton « ← Retour au
#   fil de l'actualité », le pied de page ; (02) le clic « Égrener » ouvre
#   le livret SANS sa couverture (le badge et « 📿 Égrener la dizaine » ne
#   vivent plus sur la page du livret) et sans le bouton « ✖ Fermer le
#   livre » — le retour au fil reprend la voix de la suggestion 01 ;
#   (b) le raccourci « 📖 Le livret hors-ligne — prier sans internet » et
#   son explication quittent la page (le livret de poche reste dans les
#   téléphones qui l'ont sauvé) ; (c) le livret perd le mot « hors-ligne »,
#   le bouton « ◀ Page » (« on ne recule pas quand on médite le Rosaire »)
#   et le geste inverse — les pages se tournent d'un clic, de la flèche →
#   ou du geste de la droite vers la gauche — et chaque grain des 10
#   « Je vous salue Marie » porte son décompte invisible de 20 secondes au
#   bout duquel un ✅ centré sous les grains dit : tu peux tourner.
# v7.24.2 : L'AUTO-RÉPARATION DU LIVRET — le 9 décembre, le livret incrusté
#   s'affichait en « DiocÃ¨se », « fidÃ¨le »… coquillage vide (entête + pied,
#   aucun contenu) : le fichier static/livret_dizaine.html versé chez
#   l'hébergeur avait traversé un outil qui lit les octets UTF-8 comme du
#   CP1252 puis les resauve en UTF-8 (« double-encodage »). Le couteau : le
#   JS du livret portait un nom de variable accentué (let carrés) devenu
#   « carrÃ©s » — © n'est pas une lettre en JavaScript → SyntaxError → le
#   script entier meurt. Trois gestes : (a) le code du livret ne porte plus
#   AUCUN accent (noms ASCII, génération regénérée v7.24.2) ; (b) la vue
#   DÉTECTE et RÉPARE le double-encodage à la lecture (_reparer_…)
#   — même si le fichier versé reste blessé, le livre s'affiche propre ;
#   (c) si la page reste structurellement blessée (fin manquante, données
#   amputées), la vue renvoie None : le livre intérieur prend le relais —
#   jamais de coquillage vide à l'écran.
# v7.24.1 : LE LIVRET INCRUSTÉ — chez l'hébergeur, les adresses
#   /app/static/… sont retenues par le sas d'entrée du nuage : le Cloud
#   renvoie chaque demande vers sa page de connexion (HTTP 303 observé le
#   9 décembre 2026) — l'iframe du livret, l'adresse directe du livret de
#   poche, tout tourne sans fin (« boucles indéfinies » de la maison).
#   Désormais le livret ne demande PLUS son adresse : l'application lit
#   SA page static/livret_dizaine.html sur son propre disque, dépose le
#   pré-réglage (num, embarque, matloc/jrnais) dans
#   window.__PREGEL_LIVRET__ et l'incruste dans la page même du fil
#   (st.iframe, même origine, cadre taillé au contenu). La mémoire du
#   téléphone (localStorage) et le pont (?pont_jours=…) restent au même
#   endroit ; le livre intérieur prend le relais si la page manque.
# v7.21.5 : LA VITRINE NE RESTE JAMAIS VIDE (dossier « Feuillet N°3 invisible »)
#   Le feuillet validé en FIN de mois (ex. N°3 de novembre, validé par le
#   diocèse le 5 décembre) était relégué aux seules archives dès que le
#   calendrier passait au mois suivant : la vitrine de Vue d'ensemble visait
#   le mois COURANT (décembre = N°4, pas encore paru) → info « pas encore
#   été publié », questionnaire muet, N°3 introuvable côté communauté comme
#   côté membres (l'alerte 🔔 du fil, elle, se démissione d'un clic).
#   Désormais : si le feuillet du mois courant n'a encore aucune section,
#   c'est le DERNIER feuillet PUBLIÉ qui prend la vitrine, avec une mention
#   discrète (« en attendant la parution du feuillet de … ») ; le
#   questionnaire suit le feuillet AFFICHÉ ; les archives excluent le
#   feuillet AFFICHÉ (zéro doublon). Quand le feuillet du mois paraît, il
#   reprend sa place tout seul. Même principe que l'alerte du fil (v7.8.11 :
#   elle annonce le dernier mois pastoral paru).
# v7.16.3 : ON TOURNE LES PAGES D'UN GLISSEMENT (dossier b) — _feuillette_geste
#   pose le geste du téléphone sur le livret du feuillet ET sur le livre de
#   la dizaine : le doigt glisse de la DROITE vers la GAUCHE, la page tourne
#   (elle entre par la droite, comme un feuillet qu'on soulève) ; vers la
#   droite elle revient (livret seulement — dans la dizaine on ne recule
#   jamais). Le geste commande les MÊMES boutons (« Suivant ▶ », « ◀
#   Précédent ») : ils restent là pour la souris et par sécurité. Le geste
#   ne naît jamais sur les champs/formulaires/boutons/expanders ni d'un
#   mouvement vertical ; un seul couple d'écouteurs vit sur la page (le
#   précédent est retiré avant que le nouveau ne s'installe). La base n'est
#   jamais touchée.
# v7.13.16 : LE LIVRE DE LA DIZAINE SE FEUILLETTE (demande n°7) — « 📿 Égrener
#   la dizaine » du Fil de l'actualité ouvre un livre dont les pages tournent
#   comme celles du livret du feuillet (v7.13.15) et comme le téléphone :
#   chaque page entre par la DROITE et se pose vers la GAUCHE, à chaque
#   « Suivant ▶ », à l'ouverture du livre comme aux pages INTENTIONS, grains,
#   GLORIA et au parchemin du pointage. Ici on ne recule jamais — chaque tour
#   est un tour en avant. Même mécanique « nonce » (_feuillement_livret,
#   même aide) : l'animation rejoue à chaque tour, et seulement à chaque
#   tour. La page du remerciement (interactive) garde son écran paisible.
#   La base n'est jamais touchée.
# v7.13.15 : LE LIVRET SE FEUILLETTE (le modèle du téléphone, transposé au
#   web, demande n°6) — dans le livret du feuillet mensuel, les pages ne se
#   « cliquent » plus sèchement : chaque page entre par la DROITE et se pose
#   vers la GAUCHE (perspective douce, le même geste que le livret de
#   l'application « MA DIZAINE AU QUOTIDIEN ») ; en revenant (« ◀ Précédent »,
#   « 📑 Sommaire »), elle revient par la gauche. Même mécanique « nonce »
#   que _scroll_top (_feuillement_livret) : l'animation rejoue à chaque tour
#   de page, et SEULEMENT à chaque tour (le zoom A−/A+ et les interactions
#   dans la page ne feuillettent pas). La base n'est jamais touchée.
# v7.8.11 : ① MISE EN PAGE TYPOGRAPHIQUE des pages du livret (demande n°4) :
#   marqueurs R./T./1./2./3+T. en gras, réponses « T. »/« 3+T. » en gras,
#   section « À l'écoute de la Parole de Dieu » en gras (sauf le titre du
#   passage, en italique), Salve Regina en gras, interligne entre marqueurs,
#   légende des rôles et puce « Accueil » de « Célébrons en équipe », titres
#   de rubrique en police manuscrite (Caveat, Google Fonts ; repli local
#   Segoe Print / Comic Sans MS) ;
# ② CADRE PHOTO sous chaque titre de section (image encadrée façon photo
#   papier, ou emplacement pointillé si pas d'image) + POSITION de la photo
#   au choix : haut / droite / gauche avec habillage du texte (demande n°3,
#   nouvelle colonne feuillet_sections.pos_image) ;
# ③ ALERTE feuillet : elle annonce le DERNIER MOIS PASTORAL publié (et non la
#   dernière publication en date) — republier septembre après octobre ne
#   renvoie plus l'alerte sur septembre (demande n°2) ; une publication à
#   date illisible est annoncée sans mention de date (auto-réparation) ;
# ④ Photos de Prière/Méditation du fil : préfixe [droite]/[gauche] du lien
#   (choisi à la soumission) → image flottante dans la carte du jour.
# (lecteur compagnon — musique en continu, v7.8.9)
# v7.8.9 : ① le bouton 🎧 ouvre l'onglet d'écoute en FENÊTRE COMPAGNON nommée
# sur PC (réutilisée à chaque clic) et dans le MÊME onglet sur téléphone ;
# ② la page d'écoute porte une barre « ◀️ Revenir à l'appli » (sur téléphone,
# un tap ramène à l'espace et la musique suit) ; ③ MINI-BARRE COMPAGNON
# flottante sur toutes les pages de l'espace : reprise automatique de la
# musique là où elle s'était arrêtée (sessionStorage) — on prie dans
# « 📿 Rosaire » ou le livret pendant que la musique continue ; ④ contrôles
# Media Session (écran verrouillé / notifications) + vignette flottante 📺
# (Picture-in-Picture, si supporté).
# v7.8.5 : ① la carte « 📝 Éditorial » est RETIRÉE de la vitrine — retour au
# duo Sommaire + « Ouvrir le livret » ; les archives suivent donc
# IMMÉDIATEMENT le bouton ; ② sommaire du livret en présentation UNIQUE
# (les entrées cliquables « 📖 N — Titre » remplacent la liste statique
# doublonnée et les boutons « ▶ » pris pour des expanders) ; ③ « ✕ Fermer
# le livret » ramène à 🕯️ Thème → 🔭 Vue d'ensemble ; ④ l'emplacement des
# archives est ANNONCÉ même sans feuillet précédent.
# v7.8.4 : ③ le clic sur l'alerte « Nouveau feuillet » OUVRE DIRECTEMENT le
# livret du feuillet annoncé via le lien profond ?flt=1&fa=ANNÉE&fm=MOIS
# (même mécanisme que les liens d'archive), au lieu de mener à la vitrine.
# v7.8.3 : ① vitrine du feuillet — la PREMIÈRE section (Éditorial) est lue
# directement dans la vitrine de Vue d'ensemble, sous le Sommaire (demande h :
# le clic de l'alerte mène à « Sommaire / Éditorial du feuillet ») ;
# ② blindage alerte — aucune alerte si le feuillet annoncé n'a aucune
# section saisie (sinon le clic mènerait à « pas encore publié »).
# v7.8.2 : ① e — RETOUR EN HAUT DE PAGE à chaque tour de page du livret
# (script scrollé avec nonce → ré-exécuté à chaque page, fini le scroll
# manuel vers le titre) ; ② h — l'alerte « 📖 Nouveau feuillet » du fil
# mène à 🕯️ Thème → 🔭 Vue d'ensemble (Sommaire du feuillet) ;
# ③ i — archivage des feuillets précédents EN EXPANDERS avec liens dans
# Vue d'ensemble (la sous-rubrique Archives → 📖 Feuillets est retirée).
# Hérite de v7.8.1 : correctif navigation (sandbox sans allow-top-navigation).
# Hérite de v7.8 : feuillets mensuels (vitrine, livret autonome, alerte fil).
# Hérite de v7.6 : menu liens HTML purs + ruban hover + ☰ mobile,
# navigation ?r=&s=, mesure autocorrigée, QR paroissial, lecteur complet.
# Marqueurs : Ctrl+F → "VERSION 7.6", "_liens_meme_onglet", "_VERSION_APPLI".
# ====================================================================
import os
import re
import html
import unicodedata
import base64
import sys
import urllib.parse
import json
import streamlit as st
from datetime import date, datetime, timedelta
# v7.6.8 — Migration st.iframe : l'API st.components.v1.html est dépréciée
# (suppression annoncée). On utilise st.iframe si disponible ; repli
# automatique sur l'ancienne API sinon.
# POUR REVENIR EN ARRIÈRE : remplacez tout ce bloc par la ligne commentée.
# from streamlit.components.v1 import html as _comp_html
# v7.8 — CORRECTIF : st.iframe (Streamlit 1.66+) REFUSE height=0
# (StreamlitInvalidHeightError) et, les appels étant blindés par
# try/except, TOUS les scripts (mesure entête, scroll top, liens même
# onglet) mouraient en silence. On passe donc par st.iframe avec une
# hauteur minimale de 1 px (les scripts y exécutent bien
# window.parent.document) ; repli components.html sur les anciennes
# versions de Streamlit dépourvues de st.iframe.
# v7.8.16 — ce mécanisme est CENTRALISÉ dans stcompat.py (même code pour
# app.py, components.py et cette vue) : les avertissements « Please replace
# st.components.v1.html with st.iframe » disparaissent des journaux Cloud.
from stcompat import comp_html as _comp_html
from components import ligne_intercession  # v7.13.0 — lignes sans redondance
from database import (c, commit_and_sync, verifier_reparer_intentions,
                      intention_du_prochain, intention_du_prochain_detail,
                      intentions_reserve_surplus,
                      contact_en_priere, date_intention_en_priere,
                      prise_en_charge_automatique, verser_intention_du_jour,
                      pointer_dizaine, dizaine_deja_pointee, compteur_dizaines_mois,
                      serie_dizaines_membre,
                      # v7.13.4 — l'espace visiteur temporaire (21 jours)
                      espace_visiteur_de_cle, espace_visiteur_jours_restants,
                      serie_dizaines_visiteur, compteur_dizaines_mois_visiteur,
                      # v7.27.4 — la porte du lendemain (l'appareil retient
                      # la clé de l'espace ouvert depuis lui)
                      visiteur_appareil_noter, visiteur_appareil_cle_active,
                      marquer_carte_vue, carte_deja_vue, dizaine_visiteur_pointee,
                      feuillet_questions_lister, feuillet_reponses_enregistrer,
                      feuillet_reponses_de_cle, importer_dizaines_hors_ligne,
                      # v7.12.0 — les rappels de la dizaine sur le téléphone
                      push_abonnement_enregistrer, push_abonnement_de_cle,
                      push_abonnement_note_jrnais,
                      # v7.10.2 — le questionnaire SOUMIS au diocèse
                      feuillet_questionnaire_publie,
                      # v7.14.0 — la caisse de la cotisation
                      cotis_parametres_lire, cotis_categorie_membre,
                      cotis_membre_nouveau,
                      # v7.14.3 — le numéro manquant se remplit tout seul
                      cotis_recu_numero_attribuer,
                      # v7.15.0 — le mémoire de l'aubergiste (Luc 10,35)
                      memoire_aubergiste,
                      # v7.15.1 — l'aubergiste qui me porte (Luc 10,35)
                      aubergiste_du_membre,
                      intention_reserve_pour_numero,
                      # v7.15.3 — « 💰 État de mes cotisations » (lecture pure)
                      cotis_div_etat, cotis_div_parametres_lire,
                      COTIS_DIV_TYPES,
                      # v7.16.0 — le « Total dû à ce jour » (dette mensuelle
                      # + abonnement, lecture pure)
                      cotis_div_total_du,
                      # v7.16.4 — le « Reçu par » des versements (la Note de
                      # la maison : équipe / paroisse / diocèse), lecture
                      # pure — la vue ne note jamais rien
                      cotis_destination_label,
                      # v7.16.5 — LA NOTE DANS L'ÉTAT DU MEMBRE : les dus
                      # ligne à ligne avec « Régler »/« Tout régler » (la
                      # déclaration du membre, confirmée par la trésorerie
                      # dans sa maison « 💰 Versement »), les « à choix »
                      # qui s'éteignent seules à minuit après leur échéance,
                      # et la section des réglés des dernières 24 h
                      # (fenêtre de trois jours, v7.16.8)
                      cotis_div_declare, cotis_div_declaration_annuler,
                      cotis_div_exp_label, cotis_div_echeance_vivante,
                      cotis_div_lignes, cotis_div_type_label,
                      COTIS_DIV_TYPES_EXP, COTIS_DESTINATIONS,
                      # v7.16.9 — LE REPORT D'ÉCHÉANCE : la carte
                      # d'abonnement dit la date qui répond pour le membre —
                      # le report accordé par sa caisse, sinon la date
                      # butoir du diocèse
                      cotis_report_abo_lire,
                      # v7.16.6 — LA MENSUELLE ET L'ABONNEMENT DÉCLARABLES
                      # (le « Régler » pose la déclaration — mode + « Reçu
                      # par » — que la trésorerie confirme dans sa maison)
                      cotis_declaration_poser, cotis_declaration_membre,
                      cotis_declaration_retirer,
                      # v7.18.0 — L'AUTORISATION EN GESTE BLOQUANT : la
                      # déclaration au-delà de sa maison attend l'accord du
                      # responsable direct (la règle, pour dire le mot juste)
                      cotis_autorisation_requise)
from services import (safe_date, compter_visite, lien_whatsapp, urls_galerie,
                      URL_ESPACE_SPIRITUEL, get_periode_pastorale)

import logging
logger = logging.getLogger(__name__)
from mysteres import get_mysteres_du_jour, COULEURS_TYPES, MYSTERES, get_mystere, get_theme_actif, get_sous_theme_du_mois, get_lien_mystere

# v7.9.8 — UNE SEULE version pour TOUTE la vue : la carte d'accueil affichait
# encore « v7.6 » (jamais suivie à chaque livraison) — désormais la carte et
# le pied de page lisent la MÊME constante, mise à jour à chaque version.
# v7.26.4 — la carte « 🔔 Me rappeler ma dizaine » vit au grand jour :
# preuve immédiate au oui, état vivant des rondes, vérité sur Telegram.
# v7.28.1 — la fiche d'ajout du portail de l'équipe s'appelle
# « ➕ Ajout membre » (plus de « Nouveau membre » : ajouter n'est
# pas naître « nouveau » — v7.28.0 a séparé l'ajout de la mention).
_VERSION_APPLI = "v7.28.2"

# v7.9.9 — la page Facebook du Mouvement / du diocèse : renseignée, l'icône
# apparaît dans la barre de copyright du pied de page (même disposition que
# le site du Mouvement) ; vide, elle reste discrètement absente.
LIEN_FACEBOOK = ""

# v7.9.17 — LA VIDÉO À LA DEMANDE : la vidéo YouTube de la chaîne
# « Équipes du Rosaire Grand-Bassam » s'affiche JUSTE AVANT LE PIED DE PAGE
# (v7.9.19 — elle a quitté la tête du fil d'actualité, à la demande :
# « s'il doit s'ouvrir, c'est juste avant le pied de page » ; v7.9.20 —
# la date du pèlerinage est passée, la carte porte son nom d'aujourd'hui :
# la vidéo reste disponible à la demande), avec le lecteur incorporé et un
# lien d'ouverture. Mettre "" dans la constante pour retirer la carte d'un
# seul geste, sans toucher au reste.
LIEN_YOUTUBE_VIDÉO_A_LA_DEMANDE = "https://www.youtube.com/watch?v=hYv04JVIALI&list=RDhYv04JVIALI&start_radio=1"

# v7.9.19 — L'ADRESSE DE LA CHAÎNE YOUTUBE (demande : « le lien de la
# chaîne youtube.com à ajouter comme adresse dans le pied de page ») :
# elle apparaît dans la colonne centrale du pied, sous le contact du
# responsable paroissial. Vide, elle reste discrètement absente.
LIEN_YOUTUBE_CHAINE = "https://www.youtube.com/channel/UCK3pN76H1lTlIyjsIrYMTXw"


# ====================================================================
# NAVIGATION
# ====================================================================
# v7.26.1 — LE TUTORIEL TEXTUEL PREND SA RETRAITE : « 🎓 Tutoriel » quitte
# les deux menus (la demande : « retirer le tutoriel anciennement mis sur
# l'espace ») — les indices ?r=0…4 public et ?r=0…5 membre, les liens codés
# en dur ?r=1 et ?r=2 restent exactement à leur place ; un vieux lien
# ?r=5 / ?r=6 (l'ancienne rubrique) retombe paisiblement sur l'accueil.
RUBRIQUES_MEMBRE = ["🏠 Actualités", "🕯️ Thème", "📿 Rosaire", "📅 Mes évènements", "🖼️ Galerie +", "📖 Archives"]
RUBRIQUES_PUBLIC = ["🏠 Actualités", "📿 Rosaire", "🕯️ Thème", "🖼️ Galerie +", "📖 Archives"]
SOUS_RUBRIQUES = {
    "🕯️ Thème": ["🔭 Vue d'ensemble", "🎓 Enseignements", "💬 Discussions"],
    "📿 Rosaire": ["Le Rosaire chez les Équipiers", "Le Rosaire thématique"],
    # v7.9.2 — « 🖼️ Galerie + » déplacée ENTRE « 📅 Mes évènements » et
    # « 📖 Archives » (demande user). Le public garde son ordre d'origine.
    # Les liens codés en dur ?r=1 (🕯️ Thème) restent valables : l'index
    # de Thème ne bouge pas dans les deux listes.
    "🖼️ Galerie +": ["Souvenirs", "Témoignages"],
    "📖 Archives": ["🙏 Prières", "📖 Méditations", "🎵 Musiques"],
}

# v7.9.3 — FIL D'ACTUALITÉ ALLÉGÉ : l'Accueil ne garde qu'UNE section, celle
# qui correspond à nos attentes — la prière/méditation DU JOUR (couronnée de
# l'alerte feuillet). « 🙏 Vos intentions à une équipe » est REMONTÉE juste
# avant « 🕯️ Un jour, une dizaine » (harmonisée avec cette dernière) et les
# blocs 📣 Coin Affiche, 📰 Actualités de la Paroisse et 📰 Actualités du
# diocèse quittent le fil. METTRE À False pour réafficher l'ancien fil
# complet (tout le code d'origine est conservé, rien n'est supprimé).
FIL_ALLEGEE = True

def _lire_nav(rubriques):
    """Rubrique/sous-rubrique lues dans l'URL (?r=..&s=..). Navigation par
    LIENS HTML purs : aucun pont JS fragile."""
    rub = rubriques[0]
    try:
        i = int(str(st.query_params.get("r", "")))
        if 0 <= i < len(rubriques):
            rub = rubriques[i]
    except (ValueError, TypeError):
        pass
    sous = SOUS_RUBRIQUES.get(rub)
    sub = None
    if sous:
        sub = sous[0]
        try:
            j = int(str(st.query_params.get("s", "")))
            if 0 <= j < len(sous):
                sub = sous[j]
        except (ValueError, TypeError):
            pass
    return rub, sub

# ====================================================================
# HELPERS
# ====================================================================
# v7.9.15 — LE LOGO PARTOUT : le fichier images/logo.png est désormais LIVRÉ
# dans le paquet (c'est le chapelet doré des Équipes du Rosaire). Il est
# cherché à plusieurs adresses certaines : à côté du module (où que
# l'application soit installée), puis depuis le dossier de lancement ; en
# dernier recours, le chapelet livré dans static/ prend le relais. Pour
# passer au logo officiel du Mouvement, il suffira de déposer la nouvelle
# image sous le même nom — aucun code à modifier.
_CHEMINS_LOGO = (
    os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir,
                 "images", "logo.png"),
    os.path.join("images", "logo.png"),
    os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir,
                 "static", "logo_equipes_rosaire.png"),
    os.path.join("static", "logo_equipes_rosaire.png"),
)


@st.cache_data
def _logo_base64():
    for _chemin in _CHEMINS_LOGO:
        try:
            with open(_chemin, "rb") as f:
                return base64.b64encode(f.read()).decode()
        except Exception:
            continue
    return None


PDF_URL_RE = re.compile(r'href="(https://res\.cloudinary\.com/[^"]+\.pdf)"')
DIV_PDF_RE = re.compile(r'<div[^>]*1px dashed #4527a0.*?</div>\s*', re.DOTALL)


def _extraire_pdf_legacy(contenu):
    if not contenu or ("cloudinary" not in contenu and "data:application/pdf" not in contenu):
        return contenu, None
    m = PDF_URL_RE.search(contenu)
    url = m.group(1) if m else None
    return DIV_PDF_RE.sub("", contenu).strip(), url


def _scroll_top(cle):
    """v7.8.2-e — RETOUR EN HAUT DE PAGE à chaque tour de page : à l'ouverture
    d'une nouvelle page, la lecture reprend TOUJOURS en haut (là où se trouve
    le titre), sans devoir scroller vers le haut.
    Double correctif :
    ① CONTENEUR : Streamlit 1.66 ne scrolle PAS la fenêtre (window.scrollTo
      reste inopérant) mais la section <section class="main"> ; on remet à
      zéro le scrollTop de TOUS les conteneurs possibles (main, appView,
      documentElement, body, window) pour rester compatible.
    ② NONCE : le `cle` (page affichée) est injecté dans le script → chaque
      page produit un script DIFFÉRENT → Streamlit recharge l'iframe → le
      scroll s'exécute (sans nonce, l'iframe identique était réutilisée).
    Un 2e passage à 400 ms passe au-dessus de la restauration interne."""
    nonce = re.sub(r"[^0-9A-Za-z_-]", "", str(cle) or "x")
    _js = ("var d=window.parent.document;"
           "var els=d.querySelectorAll('section.main,[data-testid=\"stMain\"],"
           "[data-testid=\"stAppViewContainer\"]');"
           "for(var i=0;i<els.length;i++){els[i].scrollTop=0;}"
           "d.documentElement.scrollTop=0;d.body.scrollTop=0;"
           "try{window.parent.scrollTo(0,0);}catch(e){};")
    try:
        _comp_html("<script>/*" + nonce + "*/"
                   "try{" + _js + "}catch(e){}"
                   "setTimeout(function(){try{" + _js + "}catch(e){}},400);"
                   "</script>", height=0)
    except Exception:
        pass


def _feuillement_livret(cle, sens="avant"):
    """v7.13.15 — LE FEUILLETAGE DU LIVRET (le modèle du téléphone, transposé).
    Les pages se tournent de la DROITE vers la GAUCHE : la nouvelle page
    entre par le bord droit, comme un feuillet qu'on soulève ; en revenant
    en arrière (« ◀ Précédent », « 📑 Sommaire »), elle revient par la gauche.
    Même mécanique « nonce » que _scroll_top : le couple (page, sens) est
    injecté dans le style → chaque tour produit un style DIFFÉRENT →
    Streamlit recharge le bloc → l'animation rejoue à chaque tour, et
    SEULEMENT à chaque tour (le zoom A−/A+ et les interactions dans la page
    ne feuillettent pas — le contenu identique réutilise l'élément).
    Retourne (style_html, classe) : la classe enveloppe la carte de la page."""
    nonce = re.sub(r"[^0-9A-Za-z_-]", "", str(cle) or "x")
    _a_gauche = (str(sens or "avant") != "arriere")
    _nom = "flt_feuill_" + nonce
    _keyframes = (
        "@keyframes feuillette_dg{from{transform:perspective(1400px) "
        "rotateY(-9deg) translateX(46%);opacity:.15;}"
        "to{transform:perspective(1400px) rotateY(0deg) translateX(0);opacity:1;}}"
        "@keyframes feuillette_gd{from{transform:perspective(1400px) "
        "rotateY(9deg) translateX(-46%);opacity:.15;}"
        "to{transform:perspective(1400px) rotateY(0deg) translateX(0);opacity:1;}}"
    )
    _anim = "feuillette_dg" if _a_gauche else "feuillette_gd"
    _origine = "left" if _a_gauche else "right"
    _style = (
        "<style>" + _keyframes
        + ".stApp{overflow-x:hidden;}"
        + "." + _nom + "{animation:" + _anim + " .55s cubic-bezier(.22,.61,.36,1) both;"
        + "transform-origin:" + _origine + " center;will-change:transform,opacity;}"
        + "</style>"
    )
    return _style, _nom


def _feuillette_geste(recul=True, grain=False):
    """v7.16.3 — ON TOURNE LA PAGE D'UN GLISSEMENT DU DOIGT (dossier b —
    « les pages qu'on tourne de la droite vers la gauche », le modèle du
    téléphone en lieu et place du seul clic). Le doigt glisse vers la
    GAUCHE : la page tourne en avant (elle entre par la droite, comme un
    feuillet qu'on soulève) ; glisse vers la DROITE (livret seulement) :
    elle revient par la gauche. Le geste commande les mêmes boutons que
    d'habitude — « Suivant ▶ » et « ◀ Précédent » restent là pour la souris
    et par sécurité. Le geste ne naît jamais sur ce qui réclame le doigt
    (champs, formulaires, boutons, expanders, envois de fichiers) ni d'un
    mouvement vertical (le défilement reste le défilement). Un SEUL couple
    d'écouteurs vit sur la page, quel que soit le nombre de tours : le
    précédent est retiré avant que le nouveau ne s'installe. La base n'est
    jamais touchée.
    v7.16.5 — `grain` (le livre de la dizaine seulement) : sur les pages
    des dix « Je vous salue Marie », le décompte des 20 secondes est le roi
    — tant que `__diz_grain__` (posé par la page elle-même) est vrai, le
    geste se TAIT : la page tourne toute seule à zéro, le doigt ne la
    devance pas (la maison l'a dit : « le geste ne doit pas être le roi »).
    Si le décompte n'a jamais pu démarrer, le drapeau retombe et le geste
    reste la sécurité. `grain=false` (le livret du feuillet, et les pages
    qui ne comptent pas) ne lit pas le drapeau — rien ne change."""
    _recul_js = ("else { b = bouton('◀ Précédent'); }" if recul else "")
    _grain_js = "true" if grain else "false"
    _script = """
    <script>
    (function(){
      var d = null;
      try { d = window.parent.document; } catch(e) { d = document; }
      if (!d || !d.body) { return; }
      var x0 = 0, y0 = 0, t0 = 0, ok = false;
      function part(t){
        var el = t.target;
        while (el) {
          var n = (el.tagName || "").toLowerCase();
          if (n === "input" || n === "textarea" || n === "select" || n === "button" || n === "a" || n === "label") { return true; }
          if (el.getAttribute && el.getAttribute("contenteditable") === "true") { return true; }
          var tid = el.getAttribute ? (el.getAttribute("data-testid") || "") : "";
          if (tid.indexOf("stForm") === 0 || tid.indexOf("stExpander") === 0 || tid.indexOf("stTabs") === 0 || tid === "stFileUploaderDropzone") { return true; }
          var cl = el.classList || null;
          if (cl && (cl.contains("stTextArea") || cl.contains("stTextInput") || cl.contains("stSelectbox") || cl.contains("stMultiselect") || cl.contains("stRadio") || cl.contains("stCheckbox") || cl.contains("stButton") || cl.contains("stDownloadButton") || cl.contains("stFileUploader") || cl.contains("stDateInput") || cl.contains("stNumberInput") || cl.contains("stForm"))) { return true; }
          el = el.parentElement;
        }
        return false;
      }
      function bouton(txt){
        var bs = d.querySelectorAll("button");
        for (var i = 0; i < bs.length; i++) {
          if (((bs[i].textContent || "").trim()) === txt) { return bs[i]; }
        }
        return null;
      }
      function auDepart(e){
        ok = false;
        if (!e.touches || e.touches.length !== 1) { return; }
        x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; t0 = Date.now();
        ok = !part(e);
      }
      function aLArrivee(e){
        if (!ok) { return; }
        ok = false;
        var t = e.changedTouches && e.changedTouches[0];
        if (!t) { return; }
        var dx = t.clientX - x0, dy = t.clientY - y0, dt = Date.now() - t0;
        if (dt > 900 || Math.abs(dx) < 70 || Math.abs(dx) < 2.2 * Math.abs(dy)) { return; }
        var b = null;
        if (dx < 0) { b = bouton("Suivant ▶"); } %RECUL%
        if (b) {
          // v7.16.5 — LE GESTE N'EST PAS LE ROI SUR LES GRAINS (dossier b —
          // la suite de la maison) : sur les dix « Je vous salue Marie » du
          // livre de la dizaine, le décompte des 20 secondes conduit et la
          // page tourne TOUTE SEULE à zéro — le doigt ne la devance pas.
          // Le drapeau `__diz_grain__` est posé par la page du livre elle-
          // même (vrai sur un grain tant que le décompte court, faux
          // ailleurs) ; si le décompte n'a jamais pu démarrer, le drapeau
          // retombe et le geste reste la sécurité. Le livret du feuillet
          // (grain=false) ne lit pas ce drapeau et ne bouge pas.
          if (%GRAIN% && d.__diz_grain__) { return; }
          b.click();
        }
      }
      if (d.__flt_geste__) {
        try {
          d.removeEventListener("touchstart", d.__flt_geste__.s);
          d.removeEventListener("touchend", d.__flt_geste__.e);
        } catch(e) { }
      }
      d.__flt_geste__ = {s: auDepart, e: aLArrivee};
      d.addEventListener("touchstart", auDepart, {passive: true});
      d.addEventListener("touchend", aLArrivee, {passive: true});
    })();
    </script>
    """.replace("%RECUL%", _recul_js).replace("%GRAIN%", _grain_js)
    try:
        _comp_html(_script, height=0)
    except Exception:
        pass


def _dizaine_ecran_telephone(idx, decompte=False):
    """v7.16.4 — LE LIVRE DE LA DIZAINE, CÔTÉ TÉLÉPHONE (dossier b — la
    suite du geste v7.16.3, validé) : sur le téléphone, le bouton
    « Suivant ▶ » quitte l'écran du livre — les pages se tournent au
    doigt (le geste qui tourne de la droite vers la gauche) — et sur les
    pages des dix « Je vous salue Marie », le DÉCOMPTE DES 20 SECONDES
    prend le relais : la prière reste affichée, la petite horloge dorée
    compte vingt secondes, puis la page tourne toute seule vers la
    suivante. Sur l'ordinateur, rien ne change : « Suivant ▶ » reste là
    pour la souris et par sécurité — comme au livret du feuillet, qui ne
    bouge pas du tout (le livre de la dizaine SEULEMENT, l'écran du
    téléphone seulement). Le décompte porte un jeton de page (la même
    mécanique « nonce » que les feuillets) : si la page a tourné entre-
    temps — au doigt ou autrement — le vieux décompte se tait, et la
    nouvelle page repart de vingt. L'adresse ?…&tel=1 force le côté
    téléphone (banc d'essai au navigateur). La base n'est jamais touchée.
    v7.16.6 — LE DÉCOMPTE SECRET (dossier b — la suite, la maison l'a
    dit : « le décompteur ne doit pas être visible. Il travaille
    secrètement. Quand il arrive à 0 et seulement à ce moment là, la page
    tourne elle seule ») : L'HORLOGE QUITTE L'ÉCRAN — ni chiffre qui
    descend, ni barre qui s'écoule, aucune boîte dorée : le décompte des
    20 secondes coule INVISIBLE, dans le silence de la page ; il tourne
    SEULEMENT à zéro (et le geste, déjà roi depuis la note passée, ne
    peut toujours pas devancer — le drapeau `__diz_grain__` le fait
    taire tant que les vingt secondes coulent). Rien d'autre ne bouge :
    la prière reste affichée sur la page, le bouton reste caché côté
    téléphone, le livret du feuillet ne compte pas, l'ordinateur garde
    son bouton pour la souris.
    NOTE DE LA VERSION PASSÉE (v7.16.5, toujours vraie) :
    1) la prière reste affichée sur la PAGE (le « ??? » signalé avait
    quitté la boîte de l'horloge — la boîte entière quitte maintenant
    l'écran) ;
    2) LE BOUTON SE CACHE POUR DE BON — le bloc du décompte peut
    s'exécuter avant que Streamlit n'ait posé le bouton : il est cherché
    avec patience (25 essais, 5 secondes), et caché sitôt tenu ; si la
    page a tourné entre-temps, le vieux chercheur se tait ; si vraiment
    rien ne vient, le drapeau du grain retombe et le geste reste la
    sécurité (la page ne reste jamais prisonnière) ;
    3) LE GESTE N'EST PAS LE ROI SUR LES GRAINS — tant que le décompte
    court, le drapeau `__diz_grain__` (vrai sur un grain, faux ailleurs)
    fait taire le geste : la page tourne TOUTE SEULE à zéro, le doigt ne
    la devance pas."""
    _token = "diz_ecran_" + re.sub(r"[^0-9A-Za-z_-]", "", str(idx) or "x")
    # v7.16.6 — LE DÉCOMPTE SECRET : rien ne se dessine, rien ne se
    # met à jour à l'écran — le compteur coule dans le silence et ne
    # parle qu'à zéro, d'un seul clic que la page tourne elle seule.
    _tic_js = "" if not decompte else (
        'var reste=20;'
        'function tic(){'
        'if(d.__diz_ecran__!==token){return;}'
        'reste-=1;'
        'if(reste<=0){b.click();return;}'
        'setTimeout(tic,1000);'
        '}'
        'setTimeout(tic,1000);'
    )
    _script = """
    <script>
    (function(){
      var d = null;
      try { d = window.parent.document; } catch(e) { d = document; }
      if (!d || !d.body) { return; }
      var tel = false;
      try { tel = !!(window.matchMedia && (window.matchMedia("(pointer: coarse)").matches || window.matchMedia("(max-width: 640px)").matches)); } catch(e) { tel = false; }
      try { if ((window.parent.location.search || "").indexOf("tel=1") >= 0) { tel = true; } } catch(e) {}
      if (!tel) { return; }
      // v7.16.5 — LE DRAPEAU DU GRAIN, posé AVANT tout le reste, sur
      // TOUTES les pages du livre de la dizaine : vrai sur un grain (le
      // décompte conduit), faux ailleurs (le doigt tourne comme avant).
      // C'est ce drapeau que le geste du livre lit pour se taire tant que
      // les vingt secondes coulent — « le geste ne doit pas être le roi ».
      d.__diz_grain__ = %GRAIN%;
      function bouton(txt){
        var bs = d.querySelectorAll("button");
        for (var i = 0; i < bs.length; i++) {
          if (((bs[i].textContent || "").trim()) === txt) { return bs[i]; }
        }
        return null;
      }
      // v7.16.5 — LE BOUTON SE CACHE POUR DE BON : le bloc du décompte
      // peut s'exécuter AVANT que Streamlit n'ait posé le bouton dans la
      // page — la vieille version abandonnait alors (le bouton restait
      // affiché, le décompte manquait). On cherche avec patience
      // (25 essais, 5 secondes) ; on cache sitôt tenu ; si la page a
      // tourné entre-temps, le vieux chercheur se tait ; si vraiment rien
      // ne vient, le drapeau du grain retombe et le geste reste la
      // sécurité (la page ne reste jamais prisonnière).
      var token = "%TOKEN%";
      d.__diz_ecran__ = token;
      var b = null, essais = 0;
      function pose(){
        if (d.__diz_ecran__ !== token) { return; }
        b.style.display = "none";
        %TIC%
      }
      function cherche(){
        if (d.__diz_ecran__ !== token) { return; }
        essais += 1;
        b = bouton("Suivant ▶");
        if (b) { pose(); return; }
        if (essais < 25) { setTimeout(cherche, 200); }
        else { d.__diz_grain__ = false; }
      }
      cherche();
    })();
    </script>
    """.replace("%TOKEN%", _token).replace("%GRAIN%", "true" if decompte else "false").replace("%TIC%", _tic_js)
    try:
        _comp_html(_script, height=0)
    except Exception:
        pass


def _scroll_top_si_nouvelle_page(cle, rub, sub):
    """v7.9.3 — LES PAGES REMONTENT À LEUR OUVERTURE (comme nous l'avons
    fait pour les feuillets) : quand la rubrique/sous-rubrique affichée
    CHANGE — c'est-à-dire à l'ouverture d'une page — la lecture repart DU
    HAUT (même mécanisme « nonce » que _scroll_top). Les interactions DANS
    la page (expander, bouton, formulaire) ne repositionnent PAS l'écran :
    seul le changement de page déclenche le retour en haut."""
    _cle_prec = "nav_page_prec_" + str(cle)
    _actuel = (str(rub), str(sub or ""))
    if st.session_state.get(_cle_prec) != _actuel:
        st.session_state[_cle_prec] = _actuel
        _scroll_top("nav" + str(cle) + re.sub(r"\W", "", str(rub))
                    + re.sub(r"\W", "", str(sub or "")))


def _liens_meme_onglet(cle):
    """v7.21.0 — LES LIENS DU MENU ET DU PIED DE PAGE NAVIGUENT EN PLACE,
    SUR TOUTES LES PLATEFORMES (le correctif qui tient enfin). Le dossier
    complet, établi par tests réels sur le déploiement Cloud :
    · L'adresse *.streamlit.app est servie DANS UN HABILLAGE DE LA
      PLATEFORME (« coquille Streamlit ») : son propre manifeste (le bateau
      rouge), son favicon, et l'application embarquée dans une iframe
      SANDBOXÉE SANS « allow-top-navigation ».
    · Constatations faites en test réel (navigateur instrumenté) :
      ① l'assignation window.top.location lève SecurityError — même avec
         un clic réel (activation utilisateur complète) ;
      ② un clic NATIF sur une ancre rendue par st.markdown — même avec
         target="_self" écrit dans le HTML — est intercepté par la
         plateforme et « éclaté » vers un NOUVEL onglet à la route brute
         /~/+… (les trois fenêtres empilées de l'atelier = trois clics) ;
      ③ une ancre qui N'EST PAS dans un bloc markdown navigue bien en
         place : c'est le bloc markdown, pas Streamlit lui-même ;
      ④ naviguer window.parent.location (le document de l'application,
         PAS celui de la coquille) est AUTORISÉ : la page se recharge en
         place, aucun nouvel onglet, validé en test réel.
    · La parade antérieure tentait window.top (la coquille !) au lieu de
      window.parent (l'application) : UN SEUL mot fautif — tout le mal.
      Sa boucle s'arrêtait en outre après 36 s et n'était pas ré-armée au
      rerun (iframe identique réutilisée, cf. _scroll_top ② nonce).
    La parade v7.21.0 :
      ① intercepteur : naviguer w.location (w = window.parent = le
         document de l'application) puis preventDefault() ; si
         SecurityError (hors habillage, où parent == top), ne RIEN
         annuler : l'ancre suit nativement (target="_self" y suffit) ;
      ② UN SEUL poste de garde par chargement de page (drapeau posé sur
         le document parent) : les reruns ne réexécutent l'install que
         s'ils recréent l'iframe, et le drapeau empile rien ;
      ③ OBSERVATEUR DE MUTATIONS permanent : toute ancre ajoutée par un
         rerun (menu, pied, boutons eqr-self) est armée en ~150 ms — plus
         aucun délai d'expiration."""
    script = (
        "<script>(function(){"
        "var w=window.parent;var d=w.document;"
        "try{var p=window.frameElement.parentElement;"
        "p.style.height='0px';p.style.overflow='hidden';"
        "p.style.margin='-16px 0';p.style.padding='0';"
        "p.style.background='transparent';}catch(e){}"
        "try{if(w.__eqrNav76){return;}w.__eqrNav76=true;}catch(e){}"
        "var SEL='.menu-ligne a,.mob-panneau a,.pdr-v910 a,.pdr-rub,.eqr-self';"
        "function armer(a){"
        "if(a.getAttribute('data-self76')){return;}"
        "a.setAttribute('data-self76','1');a.setAttribute('target','_self');"
        "a.addEventListener('click',function(e){"
        "try{w.location.href=a.href;"
        "if(e&&e.preventDefault){e.preventDefault();}}"
        "catch(err){}});}"
        "function balayer(){var as=d.querySelectorAll(SEL);"
        "for(var i=0;i<as.length;i++){armer(as[i]);}}"
        "balayer();"
        "var prevu=false;"
        "try{new MutationObserver(function(){"
        "if(prevu){return;}prevu=true;"
        "setTimeout(function(){prevu=false;balayer();},150);"
        "}).observe(d.body,{childList:true,subtree:true});}catch(e){}"
        "})();</script>")
    try:
        _comp_html(script, height=0)
    except Exception:
        pass


def _fixer_liens_ecoute():
    """v7.8.9 — CORRECTIF SANITISEUR pour les liens du lecteur compagnon.
    Constat (test navigateur) : Streamlit 1.66 injecte target="_blank" +
    rel="noopener noreferrer" dans TOUTES les ancres de st.markdown → les
    boutons 🎧 / ◀️ Revenir ouvraient un NOUVEL onglet au lieu de naviguer
    dans l'onglet courant (la mémoire sessionStorage suivait l'ancien
    onglet : musique perdue de vue). Parade (motif éprouvé _liens_meme_onglet,
    v7.8.1) : après rendu, on réécrit `target` en JS sur le DOM vivant et on
    attache un intercepteur « essai sans risque » :
      ① tenter la nav JS du document parent (top) ;
      ② si elle réussit → preventDefault() ;
      ③ si SecurityError (sandbox) → ne RIEN annuler : l'ancre native suit
        (target="_self" réécrit garantit l'onglet courant).
    Cibles : « 🎧 Écouter en priant » (mobile, _self), « ◀️ Revenir à
    l'appli » (_self). Le bouton PC n'est PAS intercepté : on lui rend
    seulement son nom de fenêtre « rosaire_ecoute » (onglet réutilisé,
    window.name sert à la détection compagnon côté page d'écoute).
    `rel` est RETIRÉ sur les trois : le rel=noopener imposé empêche la
    réutilisation d'un onglet nommé (2e clic = 2e onglet).
    Boucle durable : le DOM est recréé à chaque rerun Streamlit."""
    # v7.21.0 — MÊME CORRECTIF QUE _liens_meme_onglet : naviguer le
    # document de l'application (window.parent), PAS la coquille
    # (window.top — SecurityError) ; observateur permanent à la place de
    # l'intervalle expirant. Le bouton PC garde sa fenêtre compagnon
    # nommée « rosaire_ecoute » (les popups sont permises par la
    # sandbox : allow-popups) — seul le nom de fenêtre est posé.
    script = (
        "<script>(function(){"
        "var w=window.parent;var d=w.document;"
        "try{if(w.__eqrEco89){return;}w.__eqrEco89=true;}catch(e){}"
        "var cibles=[['a.btn-eco.mob','_self',true],"
        "['a.btn-rv','_self',true],"
        "['a.btn-eco.pc','rosaire_ecoute',false]];"
        "function armer(a,t,mem){"
        "if(a.getAttribute('data-eco89')){return;}"
        "a.setAttribute('data-eco89','1');"
        "a.setAttribute('target',t);"
        "a.removeAttribute('rel');"
        "if(mem){a.addEventListener('click',function(e){"
        "try{w.location.href=a.href;"
        "if(e&&e.preventDefault){e.preventDefault();}}"
        "catch(err){}});}}"
        "function balayer(){for(var j=0;j<cibles.length;j++){"
        "var as=d.querySelectorAll(cibles[j][0]);"
        "for(var i=0;i<as.length;i++){armer(as[i],cibles[j][1],cibles[j][2]);}}}"
        "balayer();"
        "var prevu=false;"
        "try{new MutationObserver(function(){"
        "if(prevu){return;}prevu=true;"
        "setTimeout(function(){prevu=false;balayer();},200);"
        "}).observe(d.body,{childList:true,subtree:true});}catch(e){}"
        "})();</script>")
    try:
        _comp_html(script, height=0)
    except Exception:
        pass


def _debug_bandes(pid, bandes_filtre):
    """🔎 v7.21.3 — LA LIGNE QUI TRANCHE (visible seulement avec &debug=1).
    Le diagnostic précédent disait ce que la page RETENAIT (« cible_stockée »
    = la portée « defaut/membre » rangée dans fichier_url) mais il laissait
    deux questions sans réponse : d'où vient le contexte paroissial (URL ?
    session ?) et que contient la table EN TOUT ? La ligne répond à tout :
      · pid=…        le contexte réellement appliqué au filtre SQL ;
      · URL p=…      le ?p= reçu dans l'adresse (la porte du lien public) ;
      · session=…    le contexte gardé en mémoire (QR précédent, pied…) ;
      · retenues ici les bandes qui passent le filtre (diocèse + pid) ;
      · en base      TOUTES les bandes actives avec LEUR paroisse_cible —
                     on voit d'un coup d'œil si une bande « paroisse »
                     existe vraiment, et pour qui elle a été écrite."""
    _p_raw = st.query_params.get("p")
    if isinstance(_p_raw, list):
        _p_raw = _p_raw[0] if _p_raw else None
    _retenues = " || ".join(
        f"«{(b[0] or '')[:25]}» portée={b[1] if len(b) > 1 else None}"
        for b in bandes_filtre) or "aucune"
    _tout = "en base : aucune bande défilante"
    try:
        _rows = c.execute("""SELECT contenu_texte, fichier_url, paroisse_cible
                             FROM espace_spirituel
                             WHERE type_contenu='annonce_defilante'
                             ORDER BY date_publication DESC, id DESC LIMIT 8""").fetchall()
        if _rows:
            _tout = "en base (toutes cibles) : " + " || ".join(
                f"«{(r[0] or '')[:20]}» (paroisse "
                + (str(r[2]) if r[2] is not None else "toute la mission")
                + f", portée={r[1]})" for r in _rows)
    except Exception:
        _tout = "en base : lecture impossible"
    st.caption(f"🔎 DEBUG bandes — pid={pid} | URL p={_p_raw} | "
               f"session.paroisse_origine={st.session_state.get('paroisse_origine')} | "
               f"retenues ici : {_retenues} | {_tout}")


def _compter_bandes(membre=False, pid=None):
    """Compte les bandes RÉELLEMENT affichées. v7.6 : accès par INDEX
    (jamais d'unpack) — blindé contre tout décalage de colonnes.
    LOT C5 : compte selon le même filtre que l'affichage."""
    cond, prm = ("AND (paroisse_cible IS NULL OR paroisse_cible = ?)", [pid]) if pid \
        else ("AND paroisse_cible IS NULL", [])
    try:
        bandes = c.execute(f"""SELECT contenu_texte, fichier_url FROM espace_spirituel
                              WHERE type_contenu='annonce_defilante' {cond}
                              ORDER BY date_publication DESC, id DESC LIMIT 3""", prm).fetchall()
    except Exception:
        return 0
    # 🔎 Diagnostic (s'affiche avec &debug=1) — v7.21.3 : la ligne complète
    # de _debug_bandes (pid, URL p, session, retenues, TOUTES les bandes).
    if st.query_params.get("debug") == "1":
        _debug_bandes(pid, bandes)
    n = 0
    for ligne in bandes:
        if len(ligne) < 1:
            continue
        texte = ligne[0]
        cible = ligne[1] if len(ligne) > 1 else None
        if cible == "membre" and not membre:
            continue
        if not texte:
            continue
        n += 1
    return n


def _render_theme(compact=False):
    """CSS de l'espace. CONCATÉNATION (jamais de f-string avec du CSS).
    v7.15.1 — LE VIDE D'ATERRISSAGE RÉGLÉ À LA RACINE : l'entête quitte
    « position: fixed » (hors flux) pour « position: sticky » (dans le
    flux). Avant, le contenu était poussé par un padding-top de secours
    (330 à 380 px) corrigé par un script qui mesurait l'entête toutes les
    400 ms — dès que ce script ne pouvait plus joindre la page (montée de
    version Streamlit, iframe, navigateur), le secours restait tout seul :
    un grand vide sombre sous l'entête, à chaque atterrissage. Désormais
    l'entête OCCUPE sa vraie place dans le document et le contenu commence
    juste dessous : plus aucun padding de secours, plus aucune mesure, plus
    aucun vide possible — sur aucun téléphone, aucune version de Streamlit.
    Lecture (livre ouvert, compact=True) : l'entête redevient statique et
    s'efface en scrollant ; la barre du feuillet (.flt-barre) prend le
    relais, collée en haut — le même réglage à la racine.
    LA COLLE AU SOMMET : chaque st.markdown est emballé dans un
    stElementContainer dont le PARENT (stVerticalBlock) couvre toute la
    page — c'est donc LUI (et non .sticky-header, dont le parent n'a que
    la hauteur de l'entête) qui porte « position: sticky ». Vérifié au
    navigateur (Streamlit 1.67, mobile 430px) : l'entête colle au sommet
    pendant que le contenu passe dessous. Si un vieux navigateur dort sur
    :has(), l'entête reste simplement dans le flux — sans jamais laisser
    de vide."""
    # v7.15.1 — la règle de colle (normal) ; compact : rien, l'entête défile.
    regle_sticky = ("" if compact else
        '[data-testid="stElementContainer"]:has(.sticky-header) '
        '{ position: sticky; top: 0; z-index: 9999; }\n')
    regle_contenu = (
        ".block-container { padding-top: 0px !important;"
        " padding-bottom: 4rem !important; max-width: 1050px !important; }"
    )
    # v7.15.2 — LA MACHINERIE INVISIBLE NE LAISSE AUCUN VIDE AU-DESSUS DE
    # L'ENTÊTE : le CSS du thème et le div caché du pont (#pont_memoire)
    # sont muets mais leurs conteneurs Streamlit gardaient leur interligne
    # de 16 px — quatre d'entre eux s'empilent avant l'entête à chaque
    # atterrissage (66 à 150 px de vide sombre selon les écrans, captures
    # du diocèse). Ces porteurs remontent d'un interligne : l'entête
    # touche le haut de l'écran, sur tout téléphone, sans aucun script.
    regle_machinerie = (
        '[data-testid="stElementContainer"]'
        ':has([data-testid="stMarkdownContainer"] > style:first-child), '
        '[data-testid="stElementContainer"]'
        ':has([data-testid="stMarkdownContainer"] > div[hidden]) '
        '{ margin-top: -16px !important; }\n'
    )
    st.markdown(
        '<style>'
        # v7.8.11 — police manuscrite des titres de section du livret
        # (@import DOIT précéder toute règle CSS) ; repli local si hors-ligne.
        + "@import url('https://fonts.googleapis.com/css2?family=Caveat:wght@600;700&display=swap');\n"
        + regle_contenu + "\n" + regle_machinerie + regle_sticky +
        """
    [data-testid="stHeader"] { display: none !important; }
    .stApp, [data-testid="stAppViewContainer"] { background-color: #0a0f2c !important; }
    .stApp .stMarkdown, .stApp .stMarkdown p, .stApp .stMarkdown li, .stApp .stMarkdown span,
    .stApp .stMarkdown h1, .stApp .stMarkdown h2, .stApp .stMarkdown h3, .stApp .stMarkdown h4,
    .stApp .stMarkdown strong, .stApp .stMarkdown em { color: #e8eaf6 !important; }
    /* v7.13.4 — les liens ordinaires restent lilas, MAIS le bouton Telegram
       (class btn-telegram-ro) porte SA couleur : plus jamais de texte lilas
       écrasé par ce sélecteur sur le bouton. */
    /* v7.13.7 — le bouton « ◀️ Revenir à l'Espace de Prière » porte SA
       classe : il n'est plus repeint lilas par le sélecteur des liens. */
    .stApp .stMarkdown a:not(.btn-telegram-ro) { color: #b39ddb !important; }
    /* v7.13.4 — LE BOUTON LISIBLE POUR DE BON (leçon de la démo réelle) :
       Streamlit retire les déclarations !important des styles EN LIGNE —
       l'encre blanche du style inline ne partait jamais au rendu, et le
       bleu-lien du thème gagnait (encre bleue sur bleu nuit : illisible,
       c'est exactement ce que l'œil avisé avait vu). La règle vit donc ICI,
       dans la feuille du module : classe au lieu de style inline — rien ne
       la retire, et l'encre blanche gagne pour de bon, clair comme sombre. */
    .stApp a.btn-telegram-ro, .stApp a.btn-telegram-ro span {
        display: inline-block !important;
        background: #1A237E !important;
        color: #ffffff !important;
        padding: 11px 24px !important;
        border-radius: 30px !important;
        border: 1px solid #FFD700 !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.28) !important;
        font-weight: bold !important;
        text-decoration: none !important; }
    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: #9fa6d8 !important; }
    [data-testid="stExpander"] { background-color: #121a45 !important; border: 1px solid #27306b !important; border-radius: 12px !important; }
    details, [data-testid="stExpanderDetails"] { background-color: transparent !important; }
    [data-testid="stExpander"] summary,
    [data-testid="stExpanderToggleVisible"],
    [data-testid="stExpander"] > div { background-color: transparent !important; }
    summary, [data-testid="stExpander"] p { color: #e8eaf6 !important; }
    [data-baseweb="tab-list"] { border-bottom-color: #27306b !important; }
    [data-baseweb="tab"] p { color: #e8eaf6 !important; font-weight: 600 !important; }
    [data-baseweb="tab"][aria-selected="true"] p { color: #ffffff !important; }
    [data-baseweb="tab-highlight"] { background-color: #7b1fa2 !important; }
    .stButton > button { background-color: #1a2150 !important; color: #e8eaf6 !important; border: 1px solid #2a3160 !important; }
    .stButton > button[kind="primary"] { background-color: #4527a0 !important; border-color: #5e35b1 !important; color: #ffffff !important; }
    .stApp [data-testid="stDownloadButton"] > button { background-color: #1a2150 !important; color: #e8eaf6 !important; border: 1px solid #2a3160 !important; }
    .stApp [data-testid="stAlert"], .stApp [data-testid="stAlertContainer"],
    .stApp .stAlertContainer { background-color: #151b3d !important; border-radius: 10px !important; }
    .stApp [data-testid="stAlert"] p { color: #e8eaf6 !important; }
    /* === v7.18.1 — LE FOND VISIBLE (la leçon du téléphone en thème clair) ===
       Streamlit a refondu l'alerte : le fond natif se peint désormais sur le
       CONTENEUR INTÉRIEUR (stAlertContainer), pas sur stAlert — la règle
       ancienne, qui ne peignait que stAlert, laissait la boîte native ambre
       visible sous le texte clair forcé : le mot doux du pont devenait
       illisible chez les lecteurs en thème clair. On peint AUJOURD'HUI les
       deux conteneurs, quelle que soit la version de Streamlit, et le liseré
       de la nature de l'alerte se lit par le contenu (:has) — les navigateurs
       sans :has gardent la boîte lisible, simplement sans liseré. */
    .stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) { border-left: 4px solid #FFD700 !important; }
    .stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) { border-left: 4px solid #66BB6A !important; }
    .stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) { border-left: 4px solid #EF5350 !important; }
    .stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) { border-left: 4px solid #64B5F6 !important; }
    [data-testid="stPopover"] { width: fit-content !important; max-width: 260px !important; margin-left: 0 !important; }
    [data-testid="stPopover"] button { background-color: #4527a0 !important; color: #ffffff !important; border: 1px solid #5e35b1 !important; border-radius: 20px !important; font-weight: 600 !important;
        /* v7.16.1 — le libellé se déplie sur DEUX LIGNES (titre puis le dû) : le bouton grandit en hauteur au lieu de sortir de la marge (téléphone surtout). */
        white-space: pre-line !important; height: auto !important; min-height: 38px !important; line-height: 1.35 !important; text-align: left !important; }
    [data-testid="stPopover"] button p { white-space: pre-line !important; }
    [data-testid="stPopover"] button:hover { background-color: #5e35b1 !important; }
    [data-testid="stNumberInput"] { max-width: 220px !important; margin-left: auto !important; margin-right: auto !important; }
    [data-testid="stNumberInputStepUp"], [data-testid="stNumberInputStepDown"] { display: none !important; }
    .menu-ligne { display:flex; flex-wrap:wrap; gap:6px; justify-content:center; margin:8px auto 0 auto; max-width:1200px; }
    .menu-item { position:relative; }
    .menu-lien { display:block; background-color:#1a2150; color:#e8eaf6; border:1px solid #2a3160; border-radius:20px; padding:6px 14px; font-weight:600; font-size:0.85rem; text-decoration:none; white-space:nowrap; cursor:pointer; }
    .menu-item.actif .menu-lien { background-color:#4527a0; border-color:#5e35b1; color:#ffffff; }
    .menu-item:hover .menu-lien { background-color:#5e35b1; color:#ffffff; }
    .sous-ruban { display:none; position:absolute; top:100%; left:50%; transform:translateX(-50%); z-index:10001; background:#121a45; border:1px solid #27306b; border-radius:10px; padding:6px; min-width:210px; box-shadow:0 6px 18px rgba(0,0,0,0.5); }
    .menu-item:hover .sous-ruban { display:flex; flex-direction:column; gap:4px; }
    .menu-sub { display:block; background:#1a2150; color:#e8eaf6; border:1px solid #2a3160; border-radius:14px; padding:6px 12px; font-size:0.82rem; font-weight:600; text-decoration:none; white-space:nowrap; }
    .menu-sub.actif { background:#4527a0; border-color:#5e35b1; color:#ffffff; }
    .menu-sub:hover { background:#5e35b1; color:#ffffff; }
    .menu-mobile { display:none; }
    @media (max-width:640px) {
        .menu-ligne { display:none; }
        .menu-mobile { display:block; position:relative; margin:6px auto 0 auto; width:fit-content; }
        .menu-mobile summary { list-style:none; background:#4527a0; color:#ffffff; border:1px solid #5e35b1; border-radius:20px; padding:6px 22px; font-size:1.1rem; font-weight:bold; cursor:pointer; }
        .menu-mobile summary::-webkit-details-marker { display:none; }
        .menu-mobile[open] summary { background:#5e35b1; }
        .mob-panneau { position:absolute; top:calc(100% + 6px); left:50%; transform:translateX(-50%); width:250px; max-height:60vh; overflow-y:auto; background:#121a45; border:1px solid #27306b; border-radius:12px; padding:8px; z-index:10001; box-shadow:0 6px 18px rgba(0,0,0,0.5); display:flex; flex-direction:column; gap:4px; }
        .mob-lien { display:block; background:#1a2150; color:#e8eaf6; border:1px solid #2a3160; border-radius:14px; padding:8px 12px; font-weight:600; font-size:0.9rem; text-decoration:none; }
        .mob-lien.actif { background:#4527a0; border-color:#5e35b1; color:#ffffff; }
        .mob-sous { display:block; color:#c7cdf5; padding:4px 10px 4px 22px; font-size:0.85rem; text-decoration:none; }
        .mob-sous.actif { color:#ffd000; font-weight:700; }
    }
    .sticky-header { position: static; top: 0; left: 0; right: 0; z-index: 9999;
        background-color: #0a0f2c; border-bottom: 1px solid #27306b; padding: 12px 16px 0 16px; }
    .header-inner { max-width: 1200px; margin: 0 auto; display: flex; justify-content: space-between; align-items: flex-start; }
    /* v7.9.3 — entête un PEU plus compacte (pages remontées à l'affichage,
    comme les feuillets) : logo réduit de 190 à 170 px. v7.15.1 — la
    hauteur n'est plus mesurée : l'entête est dans le flux, le contenu
    commence juste dessous, quelle que soit sa hauteur réelle. */
    .logo-bloc { width: 170px; text-align: center; }
    .logo-bloc img { width: 100%; height: auto; border-radius: 10px; display: block; margin: 0 auto; }
    .logo-titre-svg { display: block; width: 100%; margin-top: 6px; }
    .bande-defilante { overflow: hidden; white-space: nowrap;
        background: linear-gradient(90deg, #1a2150, #27306b);
        border-top: 1px solid #27306b; }
    .bande-defilante-inner { display: inline-block; padding: 8px 0; white-space: nowrap;
        color: #ffd000 !important; font-weight: 600; font-size: 0.9rem;
        animation: defilement 30s linear infinite; }
    .bande-defilante:hover .bande-defilante-inner { animation-play-state: paused; }
    @keyframes defilement { 0% { transform: translateX(100vw); } 100% { transform: translateX(-100%); } }
    @media (prefers-reduced-motion: reduce) {
        .bande-defilante-inner { animation: none; padding: 8px 15px; }
    }
    @media (max-width: 640px) {
        .logo-bloc { width: 136px; }
        [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width: 0 !important; }
        /* v7.16.1 — LES DEUX ENCARTS s'empilent l'un sous l'autre sur téléphone
           (une ligne chacun, pleine largeur) : le bouton « 💰 État de mes
           cotisations » ne sort plus de la marge. :has() tient au bloc qui
           CONTIENT un popover — aucun autre empilement n'est touché ; sans
           :has(), les deux colonnes restent côte à côte avec le libellé
           replié sur 2 lignes (dégradation gracieuse). */
        .stApp [data-testid="stHorizontalBlock"]:has([data-testid="stPopover"])
            { flex-direction: column !important; gap: 8px !important; }
        .stApp [data-testid="stHorizontalBlock"]:has([data-testid="stPopover"])
            > [data-testid="stColumn"]
            { width: 100% !important; min-width: 100% !important;
              flex: 1 1 100% !important; }
        [data-testid="stPopover"] { max-width: 100% !important; }
    }
    @media (max-width: 360px) {
        .logo-bloc { width: 126px; }
    }
    /* === TITRES DORÉS/BLEUS GEORGIA — classes haute spécificité (battent le thème) === */
    .stApp .stMarkdown .dpl-titre-g,
    .stApp .stMarkdown .dpl-titre-g * {
        font-family: Georgia, serif !important;
        color: #FFD000 !important;
        font-weight: bold !important;
    }
    .stApp .stMarkdown .dpl-txt-g,
    .stApp .stMarkdown .dpl-txt-g * {
        font-family: Georgia, serif !important;
        color: #FFD000 !important;
    }
    .stApp .stMarkdown .dpl-titre-b,
    .stApp .stMarkdown .dpl-titre-b * {
        font-family: Georgia, serif !important;
        color: #1A237E !important;
        font-weight: bold !important;
    }
    .stApp .stMarkdown .dpl-p-blanc,
    .stApp .stMarkdown .dpl-p-blanc * {
        color: #ffffff !important;
        font-weight: bold !important;
    }
    .stApp .stMarkdown .dpl-titre-or,
    .stApp .stMarkdown .dpl-titre-or * {
        font-family: Georgia, serif !important;
        color: #B8860B !important;
        font-weight: bold !important;
    }
    /* === STYLE RUBRIQUES (langage du dépliant) === */
    .stApp .stMarkdown .rub-carte {
        background: #121a45 !important;
        border: 1px solid #27306b !important;
        border-left: 5px solid #FFD700 !important;
        border-radius: 12px !important;
    }
    .stApp .stMarkdown .rub-carte-titre,
    .stApp .stMarkdown .rub-carte-titre * {
        font-family: Georgia, serif !important;
        color: #FFD000 !important;
        font-weight: bold !important;
    }
    .stApp .stMarkdown .rub-carte-txt,
    .stApp .stMarkdown .rub-carte-txt * {
        color: #e8eaf6 !important;
    }
    /* Expander à liseré doré (Archives, Actualités, Rosaire) */
    .stApp div[data-testid="stExpander"] {
        border-left: 5px solid #FFD700 !important;
        border-radius: 4px 12px 12px 4px !important;
    }
    /* Images des rubriques : style dépliant (cadre, hauteur fixe) */
    .stApp .stMarkdown .rub-photo {
        width:100%; max-width:860px; height:150px; object-fit:contain;
        background:#0a0f2c; border-radius:8px; display:block; margin:10px auto;
    }
    @media (min-width:769px) {
        .stApp .stMarkdown .rub-photo { height:230px; }
    }
    .stApp .stMarkdown h3 { color: #FFD000 !important; font-size: clamp(0.95rem, 4.2vw, 1.25rem) !important; }
    /* === CARTES PRIÈRE v7.7.4 — verrouillage lisibilité (bat le thème sombre) === */
    .stApp .stMarkdown .carte-priere { background:#FFF9C4 !important; border-radius:12px; padding:14px 16px; margin:8px 6px; }
    .stApp .stMarkdown .carte-priere, .stApp .stMarkdown .carte-priere * { font-family:Georgia, serif !important; color:#1a1a1a !important; }
    .stApp .stMarkdown .carte-priere .cp-para { font-size:0.95rem; text-align:left; line-height:1.7; margin:6px 0; }
    .stApp .stMarkdown .carte-priere .cp-titre { color:#1A237E !important; font-weight:bold; font-size:1.02rem; border-bottom:1.5px solid #1A237E; padding-bottom:3px; margin:12px 0 8px 0; }
    .stApp .stMarkdown .carte-priere .cp-rouge { color:#D32F2F !important; font-weight:bold; font-size:0.98rem; text-align:inherit; line-height:1.6; margin:16px 0 4px 0; }
    .stApp .stMarkdown .carte-priere .cp-italique { font-style:italic !important; text-align:center; }
    .stApp .stMarkdown .carte-priere .cp-trait { border:none; border-top:1px solid #1A237E; margin:14px auto; }
    .stApp .stMarkdown .carte-priere .cp-bande { font-weight:bold; border-radius:8px; padding:8px 12px; text-align:center; margin:0 0 10px 0; font-family:sans-serif !important; }
    .stApp .stMarkdown .carte-priere .cp-photo { width:100%; max-width:860px; height:150px; object-fit:contain; border-radius:8px; display:block; margin:0 auto 10px auto; }
    .stApp .stMarkdown .carte-priere .cp-accent { color:var(--c) !important; font-weight:bold; font-size:0.98rem; margin:10px 0 2px 0; }
    .stApp .stMarkdown .carte-priere .cp-accent-inline { color:var(--c) !important; font-weight:bold; }
    .stApp .stMarkdown .carte-priere .cp-accent-bg { background:var(--c) !important; color:#ffffff !important; }
    .stApp .stMarkdown .details-mystere { background:#121a45; border:1px solid #27306b; border-left:6px solid var(--c); border-radius:12px; margin:8px 6px; overflow:hidden; }
    .stApp .stMarkdown .details-mystere summary { list-style:none; cursor:pointer; background:var(--c) !important; color:#ffffff !important; font-weight:bold; font-family:sans-serif !important; padding:10px 16px; font-size:1rem; }
    .stApp .stMarkdown .details-mystere summary::-webkit-details-marker { display:none; }
    @media (min-width:769px) { .stApp .stMarkdown .carte-priere .cp-photo { height:230px; } }
    /* === v7.10.4 — TOUT LE RESTE LISIBLE AUSSI (bat le thème du navigateur) ===
       L'Espace est peint bleu nuit : texte courant clair, notes bleu-gris
       clair, alertes sur fond nuit, titres d'expanders clairs — quel que
       soit le mode (clair/sombre) choisi par le téléphone du lecteur. Les
       cartes jaunes gardent leur encre foncée (règle plus fine au-dessus). */
    .stApp .stMarkdown { color:#e8eaf6 !important; }
    .stApp label, .stApp label p, .stApp label div { color:#e8eaf6 !important; }
    .stApp [data-testid="stWidgetLabel"] p { color:#e8eaf6 !important; }
    .stApp [data-testid="stCaptionContainer"],
    .stApp [data-testid="stCaptionContainer"] * { color:#9fa6d8 !important; }
    .stApp [data-testid="stAlert"] .stMarkdown,
    .stApp [data-testid="stAlert"] p,
    .stApp [data-testid="stAlert"] div,
    .stApp [data-testid="stAlert"] span,
    .stApp [data-testid="stAlert"] li { color:#e8eaf6 !important; }
    .stApp details summary, .stApp details summary p,
    .stApp details summary div { color:#e8eaf6 !important; }
    .stApp [data-testid="stPopoverBody"] { background:#121a45 !important;
        border:1px solid #27306b !important; }
    /* === v7.11.0 — LES LIBELLÉS, SOUS TOUTES LEURS FORMES ===
       Le questionnaire se lit à la vitrine comme à la fin du livret : ses
       libellés restent clairs sur bleu nuit quelle que soit la façon dont
       la page dessine ses champs (toutes les formes connues), le formulaire
       ne dessine plus de cadre clair, et ce qui s'écrit DANS un champ reste
       foncé sur blanc — lisible dans les deux sens, quel que soit l'écran. */
    .stApp label, .stApp label *,
    .stApp [data-testid="stWidgetLabel"], .stApp [data-testid="stWidgetLabel"] *,
    .stApp [data-testid="stForm"] label, .stApp [data-testid="stForm"] label *,
    .stApp [data-testid="stTextInput"] label, .stApp [data-testid="stTextArea"] label,
    .stApp [data-testid="stRadio"] label, .stApp [data-testid="stCheckbox"] label,
    .stApp [data-testid="stSelectbox"] label,
    .stApp [data-testid="stDateInput"] label { color:#e8eaf6 !important; }
    .stApp [data-testid="stForm"] { background:transparent !important;
        border-color:#27306b !important; }
    .stApp .stTextInput input, .stApp .stTextArea textarea,
    .stApp [data-baseweb="input"], .stApp [data-baseweb="textarea"] {
        background-color:#ffffff !important; color:#12163a !important;
        border:1px solid #3a4585 !important; }
    .stApp .stTextInput input::placeholder,
    .stApp .stTextArea textarea::placeholder { color:#5a6398 !important;
        opacity:1 !important; }
    /* === LIVRET MENSUEL EN AUTONOMIE v7.8 === */
    /* v7.15.1 — la barre du feuillet collée EN HAUT (position: sticky) :
    avec l'entête statique du livre ouvert, elle prend le relais au
    scroll — plus de top calculé par script, plus de repli faux. */
    .flt-barre { position: sticky; top: 0; left: 0; right: 0; z-index: 600;
        background: #0a0f2c; border-bottom: 1px solid #27306b; padding: 8px 16px; }
    .flt-barre-titre { color: #FFD000; font-weight: bold; text-align: center;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
        font-family: Georgia, serif; font-size: 0.98rem; }
    .flt-pagination { text-align: center; color: #9fa6d8; font-size: 0.9rem;
        margin: 0 0 14px 0; font-family: sans-serif; }
    /* === LIVRET v7.8.11 — MISE EN PAGE TYPOGRAPHIQUE DU FEUILLET === */
    .flt-barre-titre { font-family:'Caveat','Segoe Print','Bradley Hand',cursive;
        font-size:1.3rem; }
    .stApp .stMarkdown .carte-priere .fe-titre-rubrique,
    .stApp .stMarkdown .carte-priere .fe-titre-rubrique * {
        font-family:'Caveat','Segoe Print','Bradley Hand','Comic Sans MS',cursive !important;
        font-size:1.62rem !important; font-weight:700 !important; line-height:1.25 !important; }
    .stApp .stMarkdown .carte-priere .fe-p { margin:0 0 12px 0; }
    .stApp .stMarkdown .carte-priere .fe-gras,
    .stApp .stMarkdown .carte-priere .fe-gras * { font-weight:bold !important; }
    .stApp .stMarkdown .carte-priere .fe-marq { font-weight:bold !important; }
    .stApp .stMarkdown .carte-priere .fe-accueil { color:#1A237E !important;
        font-weight:bold !important; font-size:1.08rem !important;
        text-decoration:underline !important; margin:4px 0 10px 0; }
    .stApp .stMarkdown .carte-priere .fe-passage { font-style:italic !important;
        text-align:center; font-weight:normal !important; }
    .stApp .stMarkdown .carte-priere .fe-photo-cadre { background:#ffffff;
        border:1px solid #C9A227; box-shadow:0 3px 10px rgba(0,0,0,.30);
        border-radius:8px; padding:5px; display:inline-block; }
    .stApp .stMarkdown .carte-priere .fe-photo-cadre .cp-photo { margin:0 auto; }
    .stApp .stMarkdown .carte-priere .fe-photo-droite { float:right; width:47%;
        max-width:320px; margin:4px 0 10px 16px; }
    .stApp .stMarkdown .carte-priere .fe-photo-gauche { float:left; width:47%;
        max-width:320px; margin:4px 16px 10px 0; }
    .stApp .stMarkdown .carte-priere .fe-photo-droite .cp-photo,
    .stApp .stMarkdown .carte-priere .fe-photo-gauche .cp-photo { width:100%;
        height:150px; object-fit:cover; margin:0; }
    @media (min-width:769px) {
        .stApp .stMarkdown .carte-priere .fe-photo-droite .cp-photo,
        .stApp .stMarkdown .carte-priere .fe-photo-gauche .cp-photo { height:170px; }
    }
    .stApp .stMarkdown .carte-priere .fe-cadre-vide { border:2px dashed #C9A227;
        background:#FFFDE7; color:#8d6e08 !important; border-radius:10px;
        padding:12px 10px; text-align:center; font-size:0.9rem;
        margin:4px auto 14px auto; max-width:430px; }
    @media (max-width:640px) {
        .stApp .stMarkdown .carte-priere .fe-photo-droite,
        .stApp .stMarkdown .carte-priere .fe-photo-gauche { float:none !important;
            width:100% !important; max-width:100% !important; margin:4px 0 12px 0 !important; }
    }
    /* v7.8.11 — photos flottantes de la carte Prière/Méditation du fil */
    .stApp .stMarkdown .rub-photo-fd { float:right; width:44%; max-width:300px;
        height:auto; max-height:240px; object-fit:cover; border-radius:8px;
        margin:4px 0 10px 14px; }
    .stApp .stMarkdown .rub-photo-fg { float:left; width:44%; max-width:300px;
        height:auto; max-height:240px; object-fit:cover; border-radius:8px;
        margin:4px 14px 10px 0; }
    @media (max-width:640px) {
        .stApp .stMarkdown .rub-photo-fd, .stApp .stMarkdown .rub-photo-fg {
            float:none; width:100%; max-width:100%; margin:0 0 10px 0; }
    }
    /* === LIVRET v7.8.14 — BANDE DU TITRE : titre sur les ¾ à gauche,
       photo sur le quart à l'extrême droite (emplacement pointillé sinon) === */
    .stApp .stMarkdown .carte-priere .fe-bande-titre { display:flex;
        align-items:stretch; gap:10px; margin:2px 0 12px 0; }
    .stApp .stMarkdown .carte-priere .fe-bande-titre-txt { flex:1 1 75%;
        min-width:0; display:flex; align-items:center; }
    .stApp .stMarkdown .carte-priere .fe-bande-titre-txt .cp-titre {
        flex:1; border-bottom:1.5px solid #1A237E; margin:0; text-align:left; }
    .stApp .stMarkdown .carte-priere .fe-bande-photo { flex:0 0 24%;
        max-width:24%; min-width:70px; display:flex; align-items:center;
        justify-content:center; }
    .stApp .stMarkdown .carte-priere .fe-bande-photo img { width:100%;
        height:auto; max-height:92px; object-fit:contain; border-radius:8px;
        border:1px solid #C9A227; background:#ffffff; padding:2px;
        box-shadow:0 2px 8px rgba(0,0,0,.25); display:block; }
    .stApp .stMarkdown .carte-priere .fe-bande-vide { width:100%;
        border:2px dashed #C9A227; background:#FFFDE7; color:#8d6e08 !important;
        border-radius:8px; text-align:center; font-size:1.15rem; padding:12px 4px; }
    /* === LIVRET v7.8.14 — PHOTOS DU CORPS aux 4 coins : ~¼ de page, texte
       habillé, proportions d'origine (la position centrée disparaît) === */
    .stApp .stMarkdown .carte-priere .fe-photo-hd { float:right; width:26%;
        max-width:26%; margin:4px 0 10px 16px; }
    .stApp .stMarkdown .carte-priere .fe-photo-hg { float:left; width:26%;
        max-width:26%; margin:4px 16px 10px 0; }
    .stApp .stMarkdown .carte-priere .fe-photo-bd { float:right; width:26%;
        max-width:26%; margin:14px 0 6px 16px; }
    .stApp .stMarkdown .carte-priere .fe-photo-bg { float:left; width:26%;
        max-width:26%; margin:14px 16px 6px 0; }
    .stApp .stMarkdown .carte-priere .fe-photo-hd .cp-photo,
    .stApp .stMarkdown .carte-priere .fe-photo-hg .cp-photo,
    .stApp .stMarkdown .carte-priere .fe-photo-bd .cp-photo,
    .stApp .stMarkdown .carte-priere .fe-photo-bg .cp-photo { width:100%;
        height:auto; object-fit:contain; margin:0; }
    @media (max-width:640px) {
        .stApp .stMarkdown .carte-priere .fe-photo-hd,
        .stApp .stMarkdown .carte-priere .fe-photo-hg,
        .stApp .stMarkdown .carte-priere .fe-photo-bd,
        .stApp .stMarkdown .carte-priere .fe-photo-bg { float:none !important;
            width:88% !important; max-width:88% !important;
            margin:6px auto 12px auto !important; }
        .stApp .stMarkdown .carte-priere .fe-bande-titre { flex-wrap:wrap; }
        .stApp .stMarkdown .carte-priere .fe-bande-photo { flex:0 0 34%;
            max-width:34%; }
    }
    /* v7.13.11 — LE RACCOURCI PREND SA RETRAITE : les classes de la page
       d'installation partent avec elle — plus aucune page de la
       maison ne les porte. */
    </style>""", unsafe_allow_html=True)


def _bandes_defilantes_html(membre=False, pid=None):
    """HTML des bandes défilantes. v7.6 : accès par INDEX (blindé).
    LOT C5 : filtre par contexte paroissial (bandes diocèse + paroisse du contexte)."""
    cond, prm = ("AND (paroisse_cible IS NULL OR paroisse_cible = ?)", [pid]) if pid \
        else ("AND paroisse_cible IS NULL", [])
    try:
        bandes = c.execute(f"""SELECT contenu_texte, fichier_url FROM espace_spirituel
                              WHERE type_contenu='annonce_defilante' {cond}
                              ORDER BY date_publication DESC, id DESC LIMIT 3""", prm).fetchall()
    except Exception:
        return ""
    # 🔎 Diagnostic (s'affiche avec &debug=1) — v7.21.3 : la MÊME ligne que
    # le comptage (_debug_bandes) — un seul format, aucune ligne qui se
    # contredit entre le haut de page et l'entête.
    if st.query_params.get("debug") == "1":
        _debug_bandes(pid, bandes)
    morceaux = []
    for ligne in bandes:
        if len(ligne) < 1:
            continue
        texte = ligne[0]
        cible = ligne[1] if len(ligne) > 1 else None
        if cible == "membre" and not membre:
            continue
        if not texte:
            continue
        duree = max(15, min(60, len(texte) // 2))
        texte_html = html.escape(texte)
        morceaux.append(
            f'<div class="bande-defilante"><div class="bande-defilante-inner" style="animation-duration:{duree}s;">'
            f"📻 {texte_html} &nbsp;&nbsp;📻 {texte_html}</div></div>")
    return "".join(morceaux)


def _render_header(membre=None, matloc=None, masquer_bandes=False,
                   rubriques=None, rub_act=None, sub_act=None, pid=None):
    """Entête FIGÉE — v7.6 : menu en liens HTML avec target="_self"
    (navigation DANS l'onglet courant ; l'intercepteur _liens_meme_onglet
    tente la nav JS puis LAISSE la navigation native agir si le sandbox
    la refuse — v7.8.1). PC : ruban au survol. Mobile : ☰ en <details>."""
    logo_b64 = _logo_base64()
    logo_html = (f'<img src="data:image/png;base64,{logo_b64}" alt="Logo">'
                 if logo_b64 else '<div style="font-size:4rem;">📿</div>')

    titre_svg = ('<svg class="logo-titre-svg" viewBox="0 0 190 22" width="100%" height="22" '
                 'preserveAspectRatio="none" role="img" aria-label="Diocèse de Grand-Bassam">'
                 '<text x="95" y="17" text-anchor="middle" textLength="188" lengthAdjust="spacingAndGlyphs" '
                 'style="fill:#e8eaf6; font-weight:600; font-size:14px;">Diocèse de Grand-Bassam</text></svg>')

    badge_txt = "Espace Membre" if (membre and matloc) else "Espace communautaire"
    droite = ('<div style="padding-top:14px;">'
              '<div style="background-color:#4527a0; color:#ffffff;'
              ' padding:10px 18px; border-radius:30px; font-weight:bold;'
              ' font-size:0.9rem; display:inline-block; white-space:nowrap;">'
              + badge_txt + '</div></div>')

    menu_html = ""
    if rubriques:
        base = "?espace=1"
        if matloc:
            base += "&matloc=" + str(matloc)
        # LOT C5 : le contexte paroissiel voyage avec la navigation interne
        # (chaque clic de menu recharge la page → session neuve → sans p=,
        # paroisse_origine serait perdu)
        if pid:
            base += "&p=" + str(pid)
        items = []
        for i, r in enumerate(rubriques):
            href_r = base + "&nav=1&r=" + str(i)
            sous = SOUS_RUBRIQUES.get(r)
            ruban = ""
            if sous:
                sitems = ""
                for k, s in enumerate(sous):
                    href_s = href_r + "&s=" + str(k)
                    cls = "menu-sub" + (" actif" if (r == rub_act and s == sub_act) else "")
                    sitems += '<a class="' + cls + '" href="' + href_s + '" target="_self">' + s + "</a>"
                ruban = '<div class="sous-ruban">' + sitems + "</div>"
            cls_item = "menu-item" + (" actif" if r == rub_act else "")
            items.append('<div class="' + cls_item + '"><a class="menu-lien" href="' + href_r + '" target="_self">' + r + "</a>" + ruban + "</div>")
        menu_html = '<div class="menu-ligne">' + "".join(items) + "</div>"
        mitems = []
        for i, r in enumerate(rubriques):
            href_r = base + "&nav=1&r=" + str(i)
            mitems.append('<a class="mob-lien' + (" actif" if r == rub_act else "") + '" href="' + href_r + '" target="_self">' + r + "</a>")
            sous = SOUS_RUBRIQUES.get(r)
            if sous:
                for k, s in enumerate(sous):
                    href_s = href_r + "&s=" + str(k)
                    cls = "mob-sous" + (" actif" if (r == rub_act and s == sub_act) else "")
                    mitems.append('<a class="' + cls + '" href="' + href_s + '" target="_self">· ' + s + "</a>")
        menu_html += ('<details class="menu-mobile"><summary>☰</summary>'
                      '<div class="mob-panneau">' + "".join(mitems) + "</div></details>")

    bandes_html = "" if masquer_bandes else _bandes_defilantes_html(membre=bool(membre), pid=pid)

    st.markdown(
        '<div class="sticky-header"><div class="header-inner">'
        '<div class="logo-bloc">' + logo_html + titre_svg + "</div>"
        + droite + "</div>"
        + menu_html + bandes_html + "</div>", unsafe_allow_html=True)


# ====================================================================
# MA DIZAINE AU QUOTIDIEN — portage web de l'application Android
# © MOTIAN TOFFÉ Ahua Innocent — intégrée avec son autorisation
# ====================================================================
DIZ_INTRO1 = "Au Nom du Père, et du Fils et du Saint-Esprit! Amen!\n\nPRIÈRE D’ENTRÉE\n\nSeigneur Jésus, nous nous disposons à prier\nce Rosaire en communion avec la Vierge Marie.\nViens, Esprit Saint, remplis les cœurs de tes fidèles et allume en eux le feu de ton amour.\nDonne-nous la grâce de méditer profondément les mystères de ta vie, pour que, en les imitant, nous obtenions les promesses qu’ils renferment.\nPar le Christ, notre Seigneur. Amen.\n\nJE CROIS EN DIEU\n\nJe crois en Dieu, le Père Tout-Puissant, Créateur du ciel et de la terre.\nEt en Jésus-Christ, son Fils unique, Notre Seigneur, qui a été conçu du Saint-Esprit, est né de la Vierge Marie, a souffert sous Ponce Pilate, a été crucifié, est mort et a été enseveli, est descendu aux enfers, le troisième jour est ressuscité des morts, est monté aux cieux, est assis à la droite de Dieu le Père Tout-Puissant, d’où il viendra juger les vivants et les morts.\nJe crois en l’Esprit-Saint, à la Sainte Église catholique, à la communion des Saints, à la rémission des péchés, à la résurrection de la chair, à la vie éternelle.\nAmen."
DIZ_INTRO2 = "NOTRE PÈRE\n\nNotre Père, qui es aux cieux,\nque ton nom soit sanctifié,\nque ton règne vienne,\nque ta volonté soit faite\nsur la terre comme au ciel.\n\nDonne-nous aujourd’hui notre pain de ce jour. Pardonne-nous nos offenses, comme nous pardonnons aussi à ceux qui nous ont offensés. Et ne nous laisse pas entrer en tentation, mais délivre-nous du Mal. Amen!\n\n3 JE VOUS SALUE MARIE\n\nJe vous salue Marie, pleine de grâce,\nle Seigneur est avec vous. Vous êtes bénie entre toutes les femmes, et Jésus, le fruit de vos entrailles, est béni.\n\nSainte Marie, Mère de Dieu, priez pour nous pauvres pécheurs, maintenant et à l’heure de notre mort. Amen!\n\nGLORIA PATRI\n\nGloria patri, et Filio, et Spiritui Sancto.\nSicut erat in principio, et nunc, et semper, et in saecula saeculorum. Amen!"
DIZ_INTRO3 = "PRIÈRE À LA VIERGE DU PÈRE EYQUEM\n\n[R]Vers Toi je lève les yeux,\nSainte Mère de Dieu;[/R]\ncar je voudrais faire de ma maison,\nune maison où Jésus vienne, selon sa promesse,\nquand plusieurs se réunissent en son nom.\nTu as accueilli le message de l’ange comme\nun message venant de Dieu, et Tu as reçu,\nen raison de ta foi,\nl’incomparable grâce d’accueillir\nen Toi Dieu Lui-même.\nTu as ouvert aux bergers puis aux mages\nla porte de ta maison, sans que\nnul ne se sente gêné\npar sa pauvreté ou sa richesse.\n\n[R]Sois Celle qui chez moi reçoit.[/R]\nAfin que ceux qui ont besoin\nd’être réconfortés le soient;\nceux qui ont le désir de\nrendre grâce puissent le faire ;\nceux qui cherchent la paix la trouvent.\nEt que chacun reparte vers sa propre maison\navec la joie d’avoir rencontré Jésus lui-même,\nLui, le Chemin, la Vérité, la Vie.\nAmen!\n\n[I]Frère Joseph EYQUEM, o.p.,\nFondateur des Équipes du Rosaire[/I]"
DIZ_OUTRO = "SALVE REGINA\n\nSalve Regina, Mater misericordiae;\nvita, dulcedo, et spes nostra salve.\nAd te clamamus, exsules filii Hevae.\nAd te suspiramus, gementes et flentes\nin hac lacrimarum valle.\nEia ergo, advocata nostra,\nillos tuos misericordes oculos ad nos converte;\nEt Iesum, benedictum fructum ventris tui,\nnobis, post hoc exsilium ostende.\nO Clemens, O pia, O dulcis, Virgo Maria.\n\nOra pro nobis, Sancta Dei Genitrix.\nUt digni efficiamur promissionibus Christi.\n\nPRIÈRE FINALE\n\nÔ Dieu, dont le Fils unique nous a acquis\npar sa vie, sa mort et sa résurrection\nles récompenses du salut éternel,\nnous vous supplions : faites que,\nméditant les mystères du très\nSaint Rosaire de\nla Bienheureuse Vierge Marie,\nnous imitions ce qu’ils contiennent\net obtenons ce qu’ils promettent.\nPar le Christ, notre Seigneur. Amen!\n\nÔ Marie, conçue sans péché!\nPriez pour nous qui avons recours à vous!\n\nÔ Marie, conçue sans péché!\nPriez pour nous qui avons recours à vous!\n\nÔ Marie, conçue sans péché!\nPriez pour nous qui avons recours à vous!\n\nAu Nom du Père, et du Fils et du Saint-Esprit! Amen!"


def _diz_txt(texte, couleur="#333333", taille="0.95rem", gras=False, centre=False):
    txt_html = html.escape(str(texte)).replace("\n", "<br>")
    poids = "bold" if gras else "normal"
    align = "center" if centre else "left"
    return (f'<div style="color:{couleur}; font-size:{taille}; font-weight:{poids};'
            f' text-align:{align}; line-height:1.7; margin:8px 0;">{txt_html}</div>')


MOIS_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
           "août", "septembre", "octobre", "novembre", "décembre"]

COULEURS_CLAIRES = {"joyeux": "#FF80AB", "lumineux": "#9FA8DA",
                    "douloureux": "#F48FB1", "glorieux": "#A5D6A7"}


def _rendre_intro_eyquem(titre_carte="INTRODUCTION", afficher_titres=True, trait_debut=False):
    """v7.7.4 — carte de la prière du Père Eyquem, conforme au dépliant.
    Refrains rouges SANS soulignement, alignés comme le texte ; trait de
    début optionnel (page Rosaire) ; titres optionnels (livre de la dizaine)."""
    texte = DIZ_INTRO3
    _morceaux = texte.split("\n", 1)
    titre_priere = _morceaux[0].strip()
    reste = _morceaux[1].strip() if len(_morceaux) > 1 else ""
    t_esc = html.escape(reste).replace("\n", "<br>")
    t_esc = t_esc.replace("[R]", '</div><div class="cp-rouge">')
    t_esc = t_esc.replace("[/R]", '</div><div class="cp-para">')
    t_esc = t_esc.replace("[I]", '</div><div class="cp-italique">')
    t_esc = t_esc.replace("[/I]", "</div>")
    corps = '<div class="cp-para">' + t_esc
    _entete = ""
    if afficher_titres:
        _entete = ('<div class="cp-titre">' + html.escape(titre_carte) + "</div>"
                   '<div class="cp-titre" style="text-align:center;">' + html.escape(titre_priere) + "</div>")
    _trait = '<div class="cp-trait" style="margin-top:4px;"></div>' if trait_debut else ""
    return '<div class="carte-priere">' + _trait + _entete + corps + "</div>"

def _texte_sur(couleur_hex):
    """v7.7.6 — contraste automatique : renvoie un texte BLEU FONCÉ si le fond
    est clair, BLANC sinon. Utilisé pour les textes posés sur la couleur d'un
    chapelet (en-têtes des mystères, numéros des Ave)."""
    try:
        _h = str(couleur_hex).lstrip("#")
        _r, _g, _b = int(_h[0:2], 16), int(_h[2:4], 16), int(_h[4:6], 16)
        _lum = (0.299 * _r + 0.587 * _g + 0.114 * _b) / 255
        return "#1A237E" if _lum > 0.6 else "#ffffff"
    except Exception:
        return "#ffffff"


# ====================================================================
# PAGES DES RUBRIQUES
# ====================================================================
def _render_page_livret_thematique():
    """📿 Rosaire → Le Rosaire thématique : VITRINE du livret de méditation
    du mois du Rosaire (protection commerciale pendant la vente en paroisse).
    PUBLIER_LIVRET = True dans livret_thematique.py → contenu complet en ligne."""
    try:
        from views.livret_thematique import (
            PUBLIER_LIVRET, AFFICHE_LIVRET, AUTEURS_LIVRET, DEROULEMENT,
            ACTION_GRACE, CONFITEOR, PRIERE_ESPRIT_SAINT, PRIERE_VIERGE_MARIE,
            INTENTION_GENERALE, CREDO, CHANT_REGARDE_ETOILE, SALVE_REGINA,
            REGINA_COELI, ANGELUS, PRIERE_FINALE_LIVRET, LITANIE,
            SOUS_TITRES_GROUPES, MYSTERES_THEMATIQUES,
            OU_SE_PROCURER, CONTACT_LIVRET_WHATSAPP, PHOTOS_MYSTERES_THEMATIQUE)
    except ImportError:
        from views.livret_thematique import (
            PUBLIER_LIVRET, AFFICHE_LIVRET, AUTEURS_LIVRET, DEROULEMENT,
            ACTION_GRACE, CONFITEOR, PRIERE_ESPRIT_SAINT, PRIERE_VIERGE_MARIE,
            INTENTION_GENERALE, CREDO, CHANT_REGARDE_ETOILE, SALVE_REGINA,
            REGINA_COELI, ANGELUS, PRIERE_FINALE_LIVRET, LITANIE,
            SOUS_TITRES_GROUPES, MYSTERES_THEMATIQUES,
            OU_SE_PROCURER, CONTACT_LIVRET_WHATSAPP, PHOTOS_MYSTERES_THEMATIQUE)

    st.markdown('<div style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
                ' padding:20px; border-radius:15px; text-align:center; margin:10px;'
                ' border:2px solid #FFD700;">'
                '<div style="color:#FFD700 !important; font-size:1.15rem; font-weight:bold;">📿 Le Rosaire thématique</div>'
                '<div style="color:#e8eaf6 !important; font-size:0.9rem; margin-top:6px;">Livret de méditation du mois du Rosaire · « Il posait des questions. Force de la foi ! »</div></div>',
                unsafe_allow_html=True)

    # ---------- VITRINE (toujours visible) ----------
    if AFFICHE_LIVRET and str(AFFICHE_LIVRET).startswith("http"):
        st.markdown('<img src="' + AFFICHE_LIVRET + '" alt="Affiche du livret" '
                    'style="width:100%; max-width:480px; display:block; margin:10px auto; '
                    'border-radius:12px; border:2px solid #FFD700;">', unsafe_allow_html=True)
    st.markdown(_carte_priere(
        '<div class="cp-para">Un livret conçu pour le <b>mois du Rosaire</b> par '
        + html.escape(AUTEURS_LIVRET) + ' : prières, méditations et clausules '
        'déclinant le thème pastoral de l\'année dans chacun des vingt mystères.</div>'),
        unsafe_allow_html=True)
    with st.expander("📋 Déroulement de la prière (aperçu)"):
        st.markdown(_carte_priere(_trait_debut_page()
                    + '<div class="cp-para">' + html.escape(DEROULEMENT).replace("\n", "<br>") + "</div>"),
                    unsafe_allow_html=True)

    _wa_btn = ""
    if CONTACT_LIVRET_WHATSAPP:
        _lien_wa = lien_whatsapp(CONTACT_LIVRET_WHATSAPP,
                                 "Bonjour, je souhaite me procurer le livret de méditation du mois du Rosaire. 📿")
        if _lien_wa:
            _wa_btn = ('<div style="text-align:center; margin:10px 0;">'
                       '<a href="' + _lien_wa + '" target="_blank" '
                       'style="display:inline-block; background:#25D366; color:#ffffff;'
                       ' padding:10px 22px; border-radius:30px; font-weight:bold; text-decoration:none;">'
                       '📱 Commander / renseignements par WhatsApp</a></div>')
    st.markdown(_carte_priere(
        '<div class="cp-para">🛒 <b>Où se procurer le livret ?</b><br>'
        + html.escape(OU_SE_PROCURER) + "</div>"), unsafe_allow_html=True)
    st.markdown(_wa_btn, unsafe_allow_html=True)

    if not PUBLIER_LIVRET:
        st.info("📖 Le contenu intégral du livret (méditations et clausules des vingt "
                "mystères) n'est pas encore mis en ligne : il reste disponible en "
                "paroisse tout le mois du Rosaire.")
        return

    # ---------- CONTENU COMPLET (PUBLIER_LIVRET = True) ----------
    st.markdown(_carte_etape("✝️ DÉBUT DE LA CÉLÉBRATION"), unsafe_allow_html=True)
    _ouvertures = [
        ("🙏 Action de grâce (remerciements)", ACTION_GRACE),
        ("🙏 Confiteor (je confesse à Dieu tout puissant)", CONFITEOR),
        ("🙏 Prière à l'Esprit-Saint", PRIERE_ESPRIT_SAINT),
        ("🙏 Prière à la Vierge Marie", PRIERE_VIERGE_MARIE),
        ("✝️ Credo (Symbole de Nicée)", CREDO),
        ("🙏 Intention générale", INTENTION_GENERALE),
    ]
    for _lib, _txt in _ouvertures:
        if not _txt:
            continue
        with st.expander(_lib):
            st.markdown(_carte_priere(_trait_debut_page() + _rendre_texte_priere(_txt)), unsafe_allow_html=True)

    for nom_type, debut, fin, resume in GROUPES_CHAPELETS:
        couleur_forte = COULEURS_TYPES.get(nom_type.lower(), "#9E9E9E")
        couleur_claire = COULEURS_CLAIRES.get(nom_type.lower(), "#e8eaf6")
        _sous_titre = SOUS_TITRES_GROUPES.get(debut, "")
        st.markdown(
            '<div style="background:#121a45; border-radius:15px; margin:10px 10px 4px 10px; padding:14px 20px; border:1px solid #27306b; border-left:6px solid ' + couleur_forte + ';">'
            '<div style="color:' + couleur_claire + ' !important; font-weight:bold; font-size:1.05rem;">✝️ Mystères ' + nom_type + "</div>"
            '<div style="color:#c7cdf5 !important; font-size:0.85rem; margin-top:2px;">' + html.escape(_sous_titre) + "</div>"
            "</div>", unsafe_allow_html=True)
        for _mid in range(debut, fin + 1):
            _mt = MYSTERES_THEMATIQUES.get(_mid)
            if not _mt:
                continue
            _c_txt = _texte_sur(couleur_forte)
            _summary = (str(_mid).zfill(2) + " — " + html.escape(_mt.get("titre", "").title())
                        + " · " + html.escape(_mt.get("reference", "")))
            # Carte 1 — photo du mystère, citation, méditation, intention
            _photo_th = PHOTOS_MYSTERES_THEMATIQUE.get(_mid) or ""
            _photo_th_html = ('<img class="cp-photo" src="' + _photo_th + '" alt="">'
                              if _photo_th.startswith("http") else "")
            _corps_1 = (_trait_debut_page() + _photo_th_html
                        + '<div class="cp-para" style="font-style:italic;">« ' + html.escape(_mt.get("citation", "")) + ' »</div>'
                        + '<div class="cp-accent" style="--c:' + couleur_forte + ';">Méditation</div>'
                        + '<div class="cp-para">' + html.escape(_mt.get("meditation", "")) + "</div>"
                        + '<div class="cp-accent" style="--c:' + couleur_forte + ';">Intention de prière</div>'
                        + '<div class="cp-para">' + html.escape(_mt.get("intention", "")) + "</div>")
            # Carte 2 — NOTRE PÈRE complet (récitation visible, comme en Équipe)
            _corps_np = _rendre_texte_priere(_DIZ_NOTREPERE)
            # Carte 3 — les DIX « Je vous salue Marie » avec la clausule du livret
            _cla = _mt.get("clausules", [])
            _grains = ""
            for _g in range(1, 11):
                _clausule = _cla[_g - 1] if _g <= len(_cla) else ""
                _clausule = "" if _clausule is None else str(_clausule)
                _grains += ('<div class="cp-para" style="text-align:center; margin:12px 0;">'
                            '<span class="cp-accent-bg" style="--c:' + couleur_forte + '; color:' + _c_txt + ' !important; display:inline-block; width:22px; height:22px; border-radius:4px; font-size:0.72rem; line-height:22px;">' + str(_g) + "</span><br>"
                            "Je vous salue Marie, pleine de grâce,<br>le Seigneur est avec vous.<br>Vous êtes bénie entre toutes les femmes,<br>"
                            '<span class="cp-accent-inline" style="--c:' + couleur_forte + ';">et Jésus, ' + html.escape(_clausule) + "</span><br>"
                            "le fruit de vos entrailles, est béni.<br>"
                            "Sainte Marie, Mère de Dieu,<br>priez pour nous pauvres pécheurs,<br>maintenant et à l’heure de notre mort. Amen!</div>")
            # Carte 4 — GLORIA complet
            _corps_gl = _rendre_texte_priere(_DIZ_GLORIA)
            _details = ('<details class="details-mystere" style="--c:' + couleur_forte + ';">'
                        '<summary style="color:' + _c_txt + ' !important;">' + _summary + "</summary>"
                        '<div style="padding:6px 8px 8px 8px;">'
                        + _carte_priere(_corps_1, couleur_forte)
                        + _carte_priere(_corps_np, couleur_forte)
                        + _carte_priere(_grains, couleur_forte)
                        + _carte_priere(_corps_gl, couleur_forte)
                        + "</div></details>")
            st.markdown(_details, unsafe_allow_html=True)

    st.markdown(_carte_etape("🕯️ FIN DE LA CÉLÉBRATION"), unsafe_allow_html=True)
    _fins = [
        ("🕯️ Litanie de la Vierge Marie", LITANIE),
        ("🕯️ Salve Regina", SALVE_REGINA),
        ("🕯️ Regina Coeli (au temps pascal)", REGINA_COELI),
        ("🕯️ L'Angelus", ANGELUS),
        ("🙏 Prière finale", PRIERE_FINALE_LIVRET),
        ("🎶 Chant : Regarde l'étoile", CHANT_REGARDE_ETOILE),        
    ]
    for _lib, _txt in _fins:
        if not _txt:
            continue
        with st.expander(_lib):
            st.markdown(_carte_priere(_trait_debut_page() + _rendre_texte_priere(_txt)), unsafe_allow_html=True)

# Lecteurs du feuillet — CONSTANTE unique (jamais de libellé retapé dans
# les comparaisons). Les marqueurs R./T./1./2./3. du TEXTE restent la
# référence ligne par ligne pour le futur pupitre.
LBL_LECTEURS_FEUILLET = {"T": "Tous ensemble", "R": "Responsable",
                         "1": "1er lecteur", "2": "2e lecteur", "3": "Chantre",
                         "tous": "Tous ensemble"}


def _badges_lecteurs_feuillet(v):
    """« R,1,T » → 'Responsable · 1er lecteur · Tous ensemble'."""
    if not v:
        return ""
    _codes = [x.strip() for x in str(v).split(",") if x.strip()]
    _libelles = [LBL_LECTEURS_FEUILLET.get(x, x) for x in _codes]
    return " · ".join(html.escape(x) for x in _libelles)


# ====================================================================
# 📖 FEUILLET MENSUEL DE PRIÈRE — v7.8 (aménagement de la zone « Sous-thème »)
# Le feuillet remplace le sous-thème du mois : VITRINE (badge N°, « Mois de… »,
# Sommaire, bouton Ouvrir le livret) puis LIVRET EN AUTONOMIE comme la
# dizaine du jour : entête réduite au logo + carte de l'espace (membre /
# communautaire), sans bandes défilantes, sans le thème de l'année, titre de
# page toujours visible en haut, pagination seule en pied de page.
# ====================================================================
MOIS_PASTORAL_NOMS = ["septembre", "octobre", "novembre", "décembre", "janvier",
                      "février", "mars", "avril", "mai", "juin", "juillet", "août"]


def _feuillet_sections(annee_debut, mois_pastoral):
    """Sections du feuillet ayant un contenu, triées par ordre (blindé).
    v7.8.14 — 9 colonnes (lignes complétées à 9 cases dans tous les replis) :
      0 ordre · 1 titre · 2 contenu · 3 lecteur · 4 image_url · 5 pos_image ·
      6 image_titre (photo de la BANDE du titre) · 7 image_url2 · 8 pos_image2.
    Migration douce : le premier lecteur (public ou Communication) ajoute les
    3 colonnes v7.8.14 au schéma, une seule fois par session."""
    if "fe_mig_7814" not in st.session_state:
        st.session_state["fe_mig_7814"] = True
        for _alt in ("ALTER TABLE feuillet_sections ADD COLUMN image_titre TEXT",
                     "ALTER TABLE feuillet_sections ADD COLUMN image_url2 TEXT",
                     "ALTER TABLE feuillet_sections ADD COLUMN pos_image2 TEXT"):
            try:
                c.execute(_alt)
                commit_and_sync()
            except Exception:
                pass
    try:
        rows = c.execute("""SELECT ordre, titre, contenu, lecteur, image_url, pos_image,
                                   image_titre, image_url2, pos_image2
                            FROM feuillet_sections
                            WHERE annee_debut=? AND mois=? ORDER BY ordre""",
                         (annee_debut, mois_pastoral)).fetchall()
    except Exception:
        try:
            rows = [r + (None, None, None) for r in c.execute(
                """SELECT ordre, titre, contenu, lecteur, image_url, pos_image
                   FROM feuillet_sections
                   WHERE annee_debut=? AND mois=? ORDER BY ordre""",
                (annee_debut, mois_pastoral)).fetchall()]
        except Exception:
            try:
                rows = [r + (None, None, None, None) for r in c.execute(
                    """SELECT ordre, titre, contenu, lecteur, image_url
                       FROM feuillet_sections
                       WHERE annee_debut=? AND mois=? ORDER BY ordre""",
                    (annee_debut, mois_pastoral)).fetchall()]
            except Exception:
                return []
    return [s for s in rows if s[2]]


def _annee_civile_feuillet(annee_debut, mois_pastoral):
    """Mois pastoral → année civile (sept.→déc. = année de départ ; janv.→août = +1)."""
    return annee_debut if mois_pastoral <= 4 else annee_debut + 1


def _couverture_feuillet_html(annee_debut, mois_pastoral, compact=False,
                              lien=None, titre_haut=None):
    """🎨 Couverture du livret (v7.8.10) — carte visuelle du feuillet, du même
    style que la couverture de la dizaine (bleu nuit + or). La couverture
    accompagne : ① l'alerte « 📖 Nouveau feuillet » du fil d'actualité
    (compact=True, mention via titre_haut, bouton-lien via `lien`) ; ② le
    livret lui-même (au-dessus du sommaire). Si la cellule a saisi une image
    de couverture (🎨 expander du feuillet, table feuillets_couvertures),
    elle est montrée ; sinon la carte seule fait office de couverture.
    RETOURNE le HTML — l'appelant l'affiche via st.markdown."""
    _img = None
    try:
        _r = c.execute("""SELECT image_url FROM feuillets_couvertures
                          WHERE annee_debut=? AND mois=?""",
                       (annee_debut, mois_pastoral)).fetchone()
        _img = (_r[0] or "").strip() if _r else None
    except Exception:
        _img = None
    if _img and not str(_img).startswith("http"):
        _img = None
    _theme = None
    try:
        _t = c.execute("""SELECT texte_theme FROM themes_pastoraux
                          WHERE annee_debut=? ORDER BY actif DESC LIMIT 1""",
                       (annee_debut,)).fetchone()
        _theme = (_t[0] or "").strip() if _t else None
    except Exception:
        _theme = None
    _mois_civ = str(_annee_civile_feuillet(annee_debut, mois_pastoral))
    _pad_haut, _pad_bas, _taille_num, _wimg = (
        ("12px 14px 6px", "4px 14px 14px", "1.85rem", 36) if compact
        else ("20px 18px 8px", "6px 18px 24px", "2.4rem", 46))
    _img_html = ""
    if _img:
        # v7.8.14 — FIN DU ROGNAGE : l'image de couverture s'affiche TELLE
        # QUELLE (proportions d'origine), bornée à 420 px de haut.
        _img_html = (
            '<img src="' + html.escape(str(_img)) + '" alt="" '
            'style="width:auto; max-width:calc(100% - ' + str(_wimg) + 'px); '
            'height:auto; max-height:420px; object-fit:contain; border-radius:10px; '
            'border:1px solid rgba(255,215,0,.55); display:block; margin:12px auto 0; '
            'box-shadow:0 4px 14px rgba(0,0,0,.35);">')
    _haut_html = ""
    if titre_haut:
        _haut_html = ('<div style="color:#FFD000 !important; font-weight:bold; '
                      'font-size:0.95rem; padding:14px 16px 0;">'
                      + html.escape(str(titre_haut)) + '</div>')
    _theme_html = ""
    if _theme:
        _theme_html = ('<div style="color:#c5cae9; font-size:0.8rem; font-style:italic; '
                       'margin:10px 14px 0;">« ' + html.escape(_theme) + ' »</div>')
    _lien_html = ""
    if lien:
        _lien_html = '<div style="padding:' + _pad_bas + ';">' + str(lien) + '</div>'
    return (
        '<div style="background:linear-gradient(160deg,#0d1440 0%,#1A237E 55%,#283593 100%); '
        'border:2px solid #FFD700; border-radius:16px; overflow:hidden; text-align:center; '
        'margin:15px 10px 6px 10px; box-shadow:0 6px 18px rgba(0,0,0,.30);">'
        + _haut_html + _img_html
        + '<div style="padding:' + _pad_haut + ';">'
        '<div style="color:#FFD700; letter-spacing:2.5px; font-size:0.7rem; font-weight:bold;">'
        '📿 ÉQUIPES DU ROSAIRE</div>'
        '<div style="color:#ffffff; font-weight:bold; font-size:1.12rem; margin-top:8px;">'
        '📖 Le feuillet mensuel de prière</div>'
        '<div style="color:#FFD700; font-size:' + _taille_num + '; font-weight:bold; line-height:1.15;">'
        'N° ' + str(mois_pastoral) + '</div>'
        '<div style="color:#e8eaf6; font-size:0.95rem; text-transform:uppercase; '
        'letter-spacing:1.5px; margin-top:4px;">'
        + html.escape(MOIS_PASTORAL_NOMS[mois_pastoral - 1]) + " " + _mois_civ + '</div>'
        + _theme_html
        + '</div>' + _lien_html + '</div>')


def _nettoyer_params_livret():
    """Retire ?flt=1&fa=&fm= de l'URL : une fois ouvert, le livret vit dans la
    session (sinon « Fermer » rouvrirait immédiatement le livret)."""
    for _k in ("flt", "fa", "fm"):
        try:
            if _k in st.query_params:
                del st.query_params[_k]
        except Exception:
            pass


def _traiter_lien_profond_livret():
    """v7.8-h · v7.8.2-i — Lien profond ?flt=1&fa=ANNÉE&fm=MOIS : ouvre
    directement le livret en autonomie. Utilisé par les liens « 📖 Relire ce
    feuillet » des expanders d'archivage (Vue d'ensemble) — l'alerte du fil,
    elle, mène désormais à la vitrine de Vue d'ensemble. Sans fa/fm :
    feuillet courant du thème actif."""
    if st.query_params.get("flt") != "1":
        return
    _fa = _fm = None
    try:
        _fa = int(str(st.query_params.get("fa", "")))
    except (ValueError, TypeError):
        _fa = None
    try:
        _fm = int(str(st.query_params.get("fm", "")))
    except (ValueError, TypeError):
        _fm = None
    if not (_fa and _fm and 1 <= _fm <= 12):
        theme = get_theme_actif()
        if theme:
            _fa = theme[2]
            _fm = ((date.today().month - 9) % 12) + 1
        else:
            st.session_state["flt_ouvert"] = False
            _nettoyer_params_livret()
            return
    st.session_state["flt_cle"] = f"{_fa}-{_fm}"
    # v7.16.1 — LA RELIRE ENVOIE AU SOMMAIRE (demande du diocèse) : le
    # livret s'ouvre sur la couverture et son sommaire (page -1), comme le
    # bouton « 📖 Ouvrir le livret » de la vitrine — et non plus sur la
    # première section (page 0).
    st.session_state["flt_page"] = -1
    st.session_state["flt_sens"] = "avant"
    st.session_state["flt_ouvert"] = True
    st.session_state.pop("diz_ouvert", None)
    _nettoyer_params_livret()
    st.rerun()


def _render_feuillet_vitrine(annee_debut, mois_pastoral, en_attente_de=None):
    """📖 VITRINE du feuillet (v7.8 — remplace la zone « Sous-thème du mois ») :
    badge « LE FEUILLET MENSUEL DE PRIÈRE N° X », « Mois de … », Sommaire du
    feuillet, bouton « Ouvrir le livret ». Rien ne s'affiche (qu'une info) si
    aucune section n'est saisie.
    v7.21.5 — `en_attente_de` (libellé du mois pastoral courant) : quand la
    vitrine expose un feuillet RELÈVE (le dernier publié, en attendant la
    parution du mois courant), une mention discrète l'explique sous le
    sommaire — la communauté comprend pourquoi elle prie encore le mois
    écoulé, et le feuillet du mois prendra cette place tout seul."""
    sections = _feuillet_sections(annee_debut, mois_pastoral)
    if not sections:
        st.info("📖 Le feuillet mensuel de prière de ce mois n'a pas encore été publié.")
        return
    st.markdown(_carte_etape("📖 LE FEUILLET MENSUEL DE PRIÈRE N° " + str(mois_pastoral)),
                unsafe_allow_html=True)
    # v7.8.12 — l'état de PUBLICATION est affiché : la vitrine montre aussi un
    # feuillet simplement SAISI (aperçu, lien profond, sommaire) ; sans ce
    # bandeau, la cellule croyait le mois « publié » alors que l'alerte 🔔 du
    # fil annonce toujours le dernier mois PUBLIÉ par le diocèse (principe SAS :
    # la cellule soumet, le diocèse seul publie).
    try:
        _pub_vit = c.execute("""SELECT 1 FROM feuillets_publications
                                WHERE annee_debut=? AND mois=?""",
                             (annee_debut, mois_pastoral)).fetchone()
    except Exception:
        _pub_vit = None
    if not _pub_vit:
        _dern = None
        try:
            _dern = c.execute("""SELECT annee_debut, mois FROM feuillets_publications
                                 ORDER BY annee_debut DESC, mois DESC LIMIT 1""").fetchone()
        except Exception:
            _dern = None
        _txt_dern = ""
        if _dern:
            _txt_dern = (" — l'alerte 🔔 du fil annonce toujours : N° " + str(_dern[1])
                         + " · " + MOIS_PASTORAL_NOMS[_dern[1] - 1] + " "
                         + str(_annee_civile_feuillet(_dern[0], _dern[1])) + ".")
        st.warning("🟡 **Livret en préparation** — le diocèse n'a pas encore publié ce "
                   "feuillet (circuit « 📨 Soumettre le feuillet au diocèse » → validation)"
                   + _txt_dern + " Une fois validé, l'alerte passera automatiquement "
                   "à ce mois, avec sa couverture.")
    _pluriel = "page" if len(sections) == 1 else "pages"
    _lignes = "".join(
        '<div class="cp-para" style="margin:2px 0;">📖 <b>' + str(s[0]) + "</b> — "
        + html.escape(s[1] or "") + "</div>" for s in sections)
    st.markdown(_carte_priere(
        _trait_debut_page()
        + '<div class="cp-titre fe-titre-rubrique" style="text-align:center;">Mois de '
        + html.escape(MOIS_PASTORAL_NOMS[mois_pastoral - 1]) + " "
        + str(_annee_civile_feuillet(annee_debut, mois_pastoral)) + "</div>"
        + '<div class="cp-accent" style="--c:#1A237E;">Sommaire du feuillet</div>'
        + _lignes
        + '<div class="cp-para" style="text-align:center; font-size:0.85rem;">'
        + str(len(sections)) + " " + _pluriel
        + " · ouvrez le livret pour feuilleter</div>"),
        unsafe_allow_html=True)

    # v7.21.5 — la mention de relève : la vitrine montre le dernier feuillet
    # PUBLIÉ tant que le mois courant n'est pas paru (plus jamais de vitrine
    # vide pendant qu'un feuillet validé attend sa communauté).
    if en_attente_de:
        st.caption("📖 Feuillet du mois écoulé — il reste en vitrine en attendant "
                   "la parution du feuillet de " + html.escape(en_attente_de)
                   + ". Dès sa publication, il prendra cette place.")

    if st.button("📖 Ouvrir le livret", key="flt_open", width="stretch", type="primary"):
        st.session_state["flt_cle"] = f"{annee_debut}-{mois_pastoral}"
        # v7.8.10 — ouverture À LA COUVERTURE (couverture → sommaire → pages),
        # parcours naturel d'un livret papier.
        st.session_state["flt_page"] = -1
        # v7.13.15 — l'ouverture tourne la page en avant (droite → gauche).
        st.session_state["flt_sens"] = "avant"
        st.session_state["flt_ouvert"] = True
        st.session_state.pop("diz_ouvert", None)
        st.rerun()


# ====================================================================
# v7.10.0 — LE QUESTIONNAIRE DU FEUILLET (côté fidèles)
# Sous le feuillet du mois (🕯️ Thème → Vue d'ensemble), ses questions et
# exercices deviennent un questionnaire : les MEMBRES répondent sous leur
# MatLoc (ils retrouvent leurs réponses et peuvent les corriger), les
# VISITEURS signent du nom qu'ils choisissent. Répondre à nouveau
# remplace SES réponses — jamais celles des autres.
# ====================================================================
def _qf_cle_visiteur(nom):
    """Clé douce du visiteur signant ses réponses (« N:jean-kouassi »)."""
    _n = unicodedata.normalize("NFKD", str(nom or "").strip().lower())
    _n = "".join(ch for ch in _n if not unicodedata.combining(ch))
    _n = re.sub(r"[^a-z0-9]+", "-", _n).strip("-")
    return ("N:" + _n[:60]) if _n else None


def _render_questionnaire_mensuel(annee_debut, mois_pastoral,
                                  est_membre=False, matloc=None,
                                  nom_membre=None, equipe_id=None,
                                  paroisse_id=None):
    # v7.10.2 — LE VOILE : le questionnaire ne paraît aux fidèles qu'APRÈS
    # la validation du diocèse (comme le feuillet lui-même). Tant que la
    # soumission du mois n'est pas passée à « publie » au SAS, rien ne se
    # montre ici — préparé ne veut pas dire paraître.
    if not feuillet_questionnaire_publie(annee_debut, mois_pastoral):
        return
    questions = feuillet_questions_lister(annee_debut, mois_pastoral, True)
    if not questions:
        return
    _cle = None
    _deja = {}
    _nom_v = ""
    if est_membre and matloc:
        _cle = "M:" + str(matloc).upper().strip()
        _deja = feuillet_reponses_de_cle(annee_debut, mois_pastoral, _cle)
    else:
        _cle = st.session_state.get("qf_cle_visiteur")
        if _cle:
            _deja = feuillet_reponses_de_cle(annee_debut, mois_pastoral, _cle)
    _an_civ = annee_debut if mois_pastoral <= 4 else annee_debut + 1

    st.markdown(_carte_etape("📝 LE QUESTIONNAIRE DU FEUILLET — N° "
                             + str(mois_pastoral)), unsafe_allow_html=True)
    st.markdown(_carte_priere(
        '<div class="cp-para">Le feuillet de ce mois pose des questions et '
        'propose des exercices — réponds ci-dessous, à ton rythme. Tes '
        'réponses nourrissent la marche de tout le Mouvement.'
        + ("</div><div class=\"cp-para\"><b>Tu as déjà répondu</b> : tes "
           "réponses t'attendent en bas — tu peux les corriger et renvoyer."
           if _deja else "")
        + "</div>"), unsafe_allow_html=True)

    _erreurs = []
    with st.form("form_questionnaire_feuillet", clear_on_submit=False):
        if not est_membre:
            _nom_v = st.text_input(
                "Ton nom et prénoms (pour signer tes réponses)",
                value=st.session_state.get("qf_nom_visiteur", ""))
        _valeurs = {}
        for (_qid, _ord, _q_txt, _t, _ch, _ob, _ac) in questions:
            _lbl = (f"Q{_ord}. {_q_txt}"
                    + ("  *" if _ob else ""))
            _rep0 = _deja.get(_qid, "")
            if _t == "texte":
                _valeurs[_qid] = st.text_area(_lbl, value=_rep0, height=70,
                                              key=f"qf_w_{_qid}")
            elif _t == "oui_non":
                _opts = ["Oui", "Non"]
                _idx = _opts.index(_rep0) if _rep0 in _opts else None
                _valeurs[_qid] = st.radio(_lbl, _opts, index=_idx,
                                          horizontal=True, key=f"qf_w_{_qid}")
            else:  # choix
                _opts = [x.strip() for x in (_ch or "").split(",")
                         if x.strip()] or ["Oui", "Non"]
                _idx = _opts.index(_rep0) if _rep0 in _opts else None
                if len(_opts) <= 3:
                    _valeurs[_qid] = st.radio(_lbl, _opts, index=_idx,
                                              horizontal=True,
                                              key=f"qf_w_{_qid}")
                else:
                    _valeurs[_qid] = st.selectbox(_lbl, ["—"] + _opts,
                                                  index=None,
                                                  format_func=(
                                                      lambda x, _o=_opts:
                                                      x if x != "—" else
                                                      "Choisis…"),
                                                  key=f"qf_w_{_qid}")
                    if _rep0 in _opts:
                        _valeurs[_qid] = _rep0
        if st.form_submit_button("📨 Envoyer mes réponses", type="primary",
                                 width="stretch"):
            _manquantes = [f"Q{q[1]}" for q in questions
                           if q[5] and not str(_valeurs.get(q[0]) or "").strip()
                           and str(_valeurs.get(q[0]) or "—") not in ("Oui", "Non")]
            if not est_membre and not (_nom_v or "").strip():
                _erreurs.append("Écris d'abord ton nom et prénoms pour signer "
                                "tes réponses.")
            if _manquantes:
                _erreurs.append("Réponse attendue pour : "
                                + ", ".join(_manquantes) + ".")
            if _erreurs:
                for _e in _erreurs:
                    st.error(_e)
            else:
                _cle_envoi = _cle or _qf_cle_visiteur(_nom_v)
                _n = feuillet_reponses_enregistrer(
                    annee_debut, mois_pastoral, _valeurs, _cle_envoi,
                    qui_nom=(nom_membre if est_membre else _nom_v.strip()),
                    qui_type=("membre" if est_membre else "visiteur"),
                    equipe_id=equipe_id, paroisse_id=paroisse_id)
                if _n:
                    if not est_membre:
                        st.session_state["qf_cle_visiteur"] = _cle_envoi
                        st.session_state["qf_nom_visiteur"] = _nom_v.strip()
                    st.session_state["flash_success"] = (
                        "✅ Merci pour tes " + str(_n) + " réponse(s) ! Le "
                        "Seigneur qui posait des questions écoute les tiennes "
                        "— Que La Vierge Marie te garde. 🕊️")
                    st.rerun()
                else:
                    st.error("Tes réponses n'ont pas pu être notées — "
                             "réessaie.")


def _render_feuillet_livret(annee_debut, mois_pastoral, autonome=True, pfx="flt",
                            lecteur=None):
    """📖 Lecteur du livret — v7.8 : une section = une page.
    autonome=True  : mode plein écran (barre de titre fixe, fermeture) ;
    autonome=False : lecture encastrée (réservé à un usage interne).
    v7.8-e : titre de la page toujours visible en haut (barre fixe, mode
    autonome) · v7.8.2-e : retour en HAUT de page à chaque tour (_scroll_top
    avec nonce) · v7.8-f : sans badge de lecteurs · v7.8-g : pagination seule
    en pied de page sous un trait fin.
    v7.10.4 : `lecteur` (dict est_membre/matloc/nom_membre/equipe_id/
    paroisse_id) — à la FIN de la lecture, le questionnaire du feuillet
    revient avec lui : celui qui n'avait pas répondu peut encore répondre,
    où que soit le mois (feuillet du moment comme feuillets relus)."""
    sections = _feuillet_sections(annee_debut, mois_pastoral)
    if not sections:
        st.info("📖 Ce feuillet n'est pas disponible.")
        if autonome:
            if st.button("✕ Fermer", key=pfx + "_vide_fermer", width="stretch"):
                st.session_state["flt_ouvert"] = False
                _nettoyer_params_livret()
                st.rerun()
        return
    _cle = f"{annee_debut}-{mois_pastoral}"
    _k_page, _k_cle = pfx + "_page", pfx + "_cle"
    if st.session_state.get(_k_cle) != _cle:
        st.session_state[_k_cle] = _cle
        st.session_state[_k_page] = -1
    if _k_page not in st.session_state:
        st.session_state[_k_page] = -1
    idx = st.session_state[_k_page]
    if idx >= len(sections):
        idx = -1
        st.session_state[_k_page] = -1

    # v7.13.15 — le SENS du feuilletage : « avant » (la page entre par la
    # droite, comme le livret du téléphone) ou « arriere » (elle revient par
    # la gauche). Chaque geste de tourne-page le pose avant le rerun.
    _k_sens = pfx + "_sens"
    sens = st.session_state.get(_k_sens, "avant")

    _entete_livret = ("📖 Feuillet mensuel de prière N° " + str(mois_pastoral)
                      + " · Mois de " + MOIS_PASTORAL_NOMS[mois_pastoral - 1] + " "
                      + str(_annee_civile_feuillet(annee_debut, mois_pastoral)))

    # ---------- v7.8.14 — ZOOM DU LIVRET : mini-boutons A− / A+ ----------
    # (90 → 150 %, mémorisés pour la session — très petits, en haut du livret)
    if autonome:
        try:
            _zoom = min(1.5, max(0.9, float(st.session_state.get("flt_zoom", 1.0))))
        except (TypeError, ValueError):
            _zoom = 1.0
        st.session_state["flt_zoom"] = round(_zoom, 2)
        _za, _zb, _zt = st.columns([0.065, 0.065, 0.87], gap="small",
                                   vertical_alignment="center")
        with _za:
            if st.button("A−", key=f"{pfx}_zoom_moins", width="stretch",
                         help="Réduire le texte du livret (jusqu'à 90 %)"):
                st.session_state["flt_zoom"] = round(max(0.9, _zoom - 0.1), 2)
                st.rerun()
        with _zb:
            if st.button("A+", key=f"{pfx}_zoom_plus", width="stretch",
                         help="Agrandir le texte du livret (jusqu'à 150 %)"):
                st.session_state["flt_zoom"] = round(min(1.5, _zoom + 0.1), 2)
                st.rerun()
        with _zt:
            st.caption("🔍 Taille du texte : " + str(int(round(_zoom * 100)))
                       + " % · A− / A+ en haut du livret")
        if abs(_zoom - 1.0) > 0.001:
            st.markdown('<style>.stApp .stMarkdown .carte-priere { zoom: '
                        + str(_zoom) + '; }</style>', unsafe_allow_html=True)

    # ---------- SOMMAIRE (page -1) ----------
    if idx < 0:
        # v7.8.10 — la COUVERTURE du livret ouvre la lecture, avant le
        # sommaire (même parcours qu'un livret papier : couverture → sommaire).
        st.markdown(_couverture_feuillet_html(annee_debut, mois_pastoral),
                    unsafe_allow_html=True)
        # v7.8.5-② — présentation UNIQUE : la liste statique doublonnée dans
        # la carte est retirée ; chaque entrée cliquable « 📖 N — Titre »
        # (sans « ▶ », confondu avec un expander) tient lieu de sommaire.
        # v7.13.15 — le sommaire aussi se feuillette : il arrive par la
        # gauche quand on revient à lui, par la droite à l'ouverture.
        _style_feuil, _classe_feuil = _feuillement_livret(f"{pfx}som{idx}{sens}", sens)
        st.markdown(_style_feuil, unsafe_allow_html=True)
        st.markdown('<div class="' + _classe_feuil + '">' + _carte_priere(
            _trait_debut_page()
            + '<div class="cp-titre fe-titre-rubrique" style="text-align:center;">' + _entete_livret + "</div>"
            + '<div class="cp-accent" style="--c:#1A237E;">Sommaire du feuillet</div>') + "</div>",
            unsafe_allow_html=True)
        for _i, _s in enumerate(sections):
            if st.button("📖 " + str(_s[0]) + " — " + (_s[1] or "Section " + str(_s[0])),
                         key=f"{pfx}_som_{_i}", width="stretch"):
                st.session_state[_k_sens] = "avant"   # v7.13.15 — ouvrir une page tourne en avant
                st.session_state[_k_page] = _i
                st.rerun()
        if autonome:
            if st.button("✕ Fermer le livret", key=pfx + "_som_fermer", width="stretch"):
                st.session_state["flt_ouvert"] = False
                _nettoyer_params_livret()
                st.rerun()
        return

    # ---------- UNE PAGE = UNE SECTION ----------
    # v7.8.14 — 9 colonnes : …4 image_url · 5 pos_image · 6 image_titre ·
    # 7 image_url2 · 8 pos_image2 (lignes anciennes complétées à None).
    _ligne = list(sections[idx]) + [None] * 9
    ordre, titre, contenu = _ligne[0], _ligne[1], _ligne[2]
    _img_url1 = str(_ligne[4]).strip() if _ligne[4] else ""
    _pos1_raw = _ligne[5] if len(_ligne) > 5 else None
    _img_titre = str(_ligne[6]).strip() if len(_ligne) > 6 and _ligne[6] else ""
    _img_url2 = str(_ligne[7]).strip() if len(_ligne) > 7 and _ligne[7] else ""
    _pos2_raw = _ligne[8] if len(_ligne) > 8 else None
    _titre_page = titre or ("Section " + str(ordre))

    if autonome:
        # v7.8-e — le titre de la page en lecture reste TOUJOURS visible en haut
        st.markdown('<div class="flt-barre"><div class="flt-barre-titre">📖 '
                    + html.escape(_titre_page) + "</div></div>", unsafe_allow_html=True)

    # ---------- v7.8.14 — BANDE DU TITRE (nouvelle spécification) ----------
    # La page ouvre sur une BANDE : le titre occupe les ¾ à gauche, la photo
    # le quart restant à l'EXTRÊME DROITE ; sans photo, emplacement pointillé 📷.
    _img_titre_ok = bool(_img_titre and _img_titre.startswith("http"))
    if _img_titre_ok:
        _cellule_photo = ('<div class="fe-bande-photo"><img src="'
                          + html.escape(_img_titre) + '" alt=""></div>')
    else:
        _cellule_photo = '<div class="fe-bande-photo"><div class="fe-bande-vide">📷</div></div>'
    _page_html = ('<div class="fe-bande-titre">'
                  '<div class="fe-bande-titre-txt">'
                  '<div class="cp-titre fe-titre-rubrique">'
                  + html.escape(_titre_page) + "</div></div>"
                  + _cellule_photo + "</div>")

    # ---------- v7.8.14 — PHOTOS DU CORPS (2 max, 4 coins, texte habillé) ----------
    # Chaque photo (~¼ de page) se place en haut gauche/droite ou bas
    # gauche/droite, le texte habille, proportions d'origine. Les anciennes
    # valeurs « haut / droite / gauche » sont converties (le centré disparaît).
    _POS_COINS_FE = ("haut_droite", "haut_gauche", "bas_droite", "bas_gauche")
    _POS_LEGACY_FE = {"haut": "haut_gauche", "droite": "haut_droite",
                      "gauche": "haut_gauche"}

    def _coin_fe(_v):
        _s = str(_v).strip() if _v else ""
        return _s if _s in _POS_COINS_FE else _POS_LEGACY_FE.get(_s, "haut_droite")

    _pp1, _u1 = _parser_pos_photo(_img_url1)   # ancien préfixe [droite]/[gauche]
    _pos1_fe = _pos1_raw or _pp1
    _photos_haut, _photos_bas = [], []
    for _u, _p in ((_u1, _pos1_fe), (_img_url2, _pos2_raw)):
        if _u and _u.startswith("http"):
            _pc = _coin_fe(_p)
            (_photos_haut if _pc.startswith("haut") else _photos_bas).append((_u, _pc))

    def _cadre_coin(_u, _pc):
        return ('<div class="fe-photo-cadre fe-photo-' + _pc + '">'
                + '<img src="' + html.escape(_u) + '" alt="" class="cp-photo"></div>')

    _corps_fe = _mise_en_page_feuillet(titre, contenu)
    if _photos_haut or _photos_bas:
        _page_html += ('<div class="fe-corps">'
                       + "".join(_cadre_coin(*_p) for _p in _photos_haut)
                       + _corps_fe
                       + "".join(_cadre_coin(*_p) for _p in _photos_bas)
                       + '<div style="clear:both;"></div></div>')
    else:
        _page_html += _corps_fe
    # v7.13.15 — LE FEUILLETAGE : la page entre par la DROITE et se pose
    # vers la GAUCHE (le même geste que le livret du téléphone) ; en revenant
    # en arrière, elle revient par la gauche. Le couple (page, sens) est
    # injecté dans le style (même mécanique « nonce » que _scroll_top) :
    # l'animation rejoue à chaque tour, et seulement à chaque tour.
    _style_feuil, _classe_feuil = _feuillement_livret(f"{pfx}{idx}{sens}", sens)
    st.markdown(_style_feuil, unsafe_allow_html=True)
    st.markdown('<div class="' + _classe_feuil + '">'
                + _carte_priere(_trait_debut_page() + _page_html) + "</div>",
                unsafe_allow_html=True)
    _scroll_top(f"{pfx}{idx}")

    # ---------- NAVIGATION (comme le livre de la dizaine) ----------
    c_prev, c_next = st.columns(2)
    with c_prev:
        if idx > 0:
            if st.button("◀ Précédent", key=f"{pfx}_prev_{idx}", width="stretch"):
                st.session_state[_k_sens] = "arriere"   # v7.13.15 — revenir : la page revient par la gauche
                st.session_state[_k_page] = idx - 1
                st.rerun()
        else:
            if st.button("📑 Sommaire", key=f"{pfx}_home_{idx}", width="stretch"):
                st.session_state[_k_sens] = "arriere"   # v7.13.15 — revenir au sommaire
                st.session_state[_k_page] = -1
                st.rerun()
    with c_next:
        if idx < len(sections) - 1:
            if st.button("Suivant ▶", key=f"{pfx}_next_{idx}", width="stretch", type="primary"):
                st.session_state[_k_sens] = "avant"   # v7.13.15 — avancer : la page entre par la droite
                st.session_state[_k_page] = idx + 1
                st.rerun()
        else:
            if st.button("✕ Fermer le livret", key=f"{pfx}_end_{idx}", width="stretch"):
                if autonome:
                    st.session_state["flt_ouvert"] = False
                    _nettoyer_params_livret()
                st.session_state[_k_page] = -1
                st.rerun()

    # ---------- PIED DE PAGE : pagination seule sous un trait fin (v7.8-g) ----------
    st.markdown('<div style="border:none; border-top:1px solid #4527a0; '
                'margin:16px auto 6px auto;"></div>'
                '<div class="flt-pagination">Page ' + str(idx + 1) + " / "
                + str(len(sections)) + "</div>", unsafe_allow_html=True)

    # ---------- v7.16.3 — ON TOURNE D'UN GLISSEMENT (dossier b) ----------
    # Le doigt glisse de la droite vers la gauche : la page tourne. Vers la
    # droite : elle revient. Les boutons restent pour la souris et par
    # sécurité — le geste et le clic commandent la même mécanique.
    _feuillette_geste(recul=True)

    # ---------- v7.10.4 — LE QUESTIONNAIRE REVIENT AVEC SON FEUILLET ----------
    # À la DERNIÈRE page, le questionnaire du mois attend à la fin de la
    # lecture, comme les exercices au dos d'un livret papier. Le voile reste
    # la règle : rien ne se montre tant que le diocèse n'a pas validé (le
    # contrôle est dans _render_questionnaire_mensuel). Celui qui répond ici
    # nourrit le même mois que la vitrine — mêmes réponses, mêmes corrections.
    if idx == len(sections) - 1:
        _rd = lecteur or {}
        _render_questionnaire_mensuel(
            annee_debut, mois_pastoral,
            est_membre=bool(_rd.get("est_membre")),
            matloc=_rd.get("matloc"), nom_membre=_rd.get("nom_membre"),
            equipe_id=_rd.get("equipe_id"), paroisse_id=_rd.get("paroisse_id"))


def _render_feuillet_autonome(lecteur=None):
    """📖 Livret ouvert EN AUTONOMIE (comme la dizaine du jour) : l'entête se
    réduit au logo + à la carte de l'espace (membre / communautaire), sans
    bandes défilantes, sans le thème de l'année.
    v7.10.4 — `lecteur` voyage : le questionnaire du feuillet attend à la fin
    de la lecture, feuillet du moment comme feuillets relus."""
    _cle = st.session_state.get("flt_cle", "")
    try:
        _annee, _mois = (int(x) for x in str(_cle).split("-"))
    except (ValueError, AttributeError):
        st.session_state["flt_ouvert"] = False
        st.rerun()
        return
    _render_feuillet_livret(_annee, _mois, autonome=True, pfx="flt",
                            lecteur=lecteur)


def _render_feuillets_archives_expanders(annee_theme, mois_courant):
    """📚 v7.8.2-i — ARCHIVAGE des feuillets précédents, directement dans
    🕯️ Thème → 🔭 Vue d'ensemble : un expander par feuillet déjà paru (hors
    celui affiché dans la vitrine du mois), chaque expander portant un lien
    « 📖 Relire ce feuillet » qui rouvre le livret EN AUTONOMIE via le lien
    profond ?flt=1&fa=ANNÉE&fm=MOIS (même lecteur que le livret du mois)."""
    try:
        pubs = c.execute("""SELECT annee_debut, mois, numero, date_publication
                            FROM feuillets_publications
                            ORDER BY annee_debut DESC, mois DESC""").fetchall()
    except Exception:
        return
    _prec = [p for p in pubs
             if not (p[0] == annee_theme and p[1] == mois_courant)]
    # v7.8.5-④ — l'emplacement est ANNONCÉ même sans feuillet précédent :
    # l'archivage reste visible « juste après le bouton Ouvrir ».
    st.markdown('<div class="cp-accent" style="--c:#1A237E; margin-top:22px;">'
                "📚 Les feuillets précédents</div>", unsafe_allow_html=True)
    if not _prec:
        st.caption("Les feuillets des mois passés s'archiveront ici, dès la "
                   "publication du prochain feuillet mensuel.")
        return
    # Base du lien profond : l'espace courant voyage (membre : matloc — QR : p=)
    base = "?espace=1"
    _mat = st.query_params.get("matloc")
    if isinstance(_mat, list):
        _mat = _mat[0] if _mat else None
    if _mat:
        base += "&matloc=" + str(_mat)
    _pp = st.query_params.get("p")
    if isinstance(_pp, list):
        _pp = _pp[0] if _pp else None
    if _pp:
        base += "&p=" + str(_pp)
    _r_theme = 1 if _mat else 2   # index de 🕯️ Thème (membre / public)
    for (a, m, num, dp) in _prec:
        _titre = ("📖 Feuillet N° " + str(num or m) + " — Mois de "
                  + MOIS_PASTORAL_NOMS[m - 1] + " " + str(_annee_civile_feuillet(a, m)))
        with st.expander(_titre):
            _meta = "Feuillet mensuel de prière archivé"
            _d = safe_date(dp) if dp else None
            if _d:
                _meta += " · publié le " + _d.strftime("%d/%m/%Y")
            st.caption(_meta)
            _href = (base + "&nav=1&r=" + str(_r_theme) + "&s=0"
                     + "&flt=1&fa=" + str(a) + "&fm=" + str(m))
            st.markdown('<a class="eqr-self" href="' + _href + '" target="_self" '
                        'style="display:inline-block; background:#4527a0; color:#ffffff; '
                        'padding:9px 22px; border-radius:30px; font-weight:bold; '
                        'font-size:0.9rem; text-decoration:none; margin-top:6px;">'
                        "📖 Relire ce feuillet</a>", unsafe_allow_html=True)


def _render_page_theme_ensemble(est_membre=False, matloc=None,
                                nom_membre=None, equipe_id=None,
                                paroisse_id=None):
    """🕯️ Thème → Vue d'ensemble — v7.7.7 : langage du dépliant (bannière
    bleu-or, badge d'étape, carte jaune verrouillée, trait fin).
    v7.10.0 — le questionnaire du feuillet répond sous la vitrine (membres
    ET visiteurs) ; la signature s'est élargie pour connaître qui répond."""
    theme = get_theme_actif()
    if not theme:
        st.info("🕯️ Aucun thème pastoral n'est actuellement actif. "
                "Il sera publié par le diocèse.")
        return
    texte_theme, mystere_principal, annee_debut = theme
    # Affiche du thème (optionnelle)
    try:
        _row_aff = c.execute("SELECT affiche_url FROM themes_pastoraux WHERE annee_debut=?",
                             (annee_debut,)).fetchone()
        affiche_theme = _row_aff[0] if _row_aff else None
    except Exception:
        affiche_theme = None
    ligne_mystere = ""
    try:
        mm = get_mystere(int(mystere_principal)) if mystere_principal else None
    except (ValueError, TypeError):
        mm = None
    if mm:
        ligne_mystere = ('<div style="color:#e8eaf6 !important; font-size:0.92rem; margin-top:10px;">'
                         "📿 Mystère principal : N°" + str(mm.get("id", "?")) + " — "
                         + html.escape((mm.get("titre") or "").title()) + " ("
                         + html.escape(mm.get("reference") or "") + ")</div>")
    st.markdown(
        '<div style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
        ' padding:24px; border-radius:15px; text-align:center; margin:10px;'
        ' border:2px solid #FFD700;">'
        '<div style="color:#FFD000 !important; font-size:0.85rem; letter-spacing:1px;">🕯️ THÈME PASTORAL '
        + str(annee_debut) + " - " + str(annee_debut + 1) + " · v7.7</div>"
        '<div style="font-family:Georgia, serif !important; color:#FFD700 !important; font-size:1.25rem; font-weight:bold; margin-top:8px; line-height:1.5;">« '
        + html.escape(texte_theme or "") + ' »</div>'
        + ligne_mystere + "</div>", unsafe_allow_html=True)
    if affiche_theme and str(affiche_theme).startswith("http"):
        st.markdown('<img src="' + str(affiche_theme) + '" alt="Affiche du thème" '
                    'style="width:100%; max-width:720px; display:block; margin:10px auto; '
                    'border-radius:12px; border:2px solid #FFD700;">', unsafe_allow_html=True)
    elif affiche_theme:
        try:
            st.image(affiche_theme, width="stretch")
        except Exception:
            pass

    # Mois PASTORAL (Sept=1 … Août=12) — v7.8 : la zone « 📅 LE SOUS-THÈME DU
    # MOIS » est supprimée ; sa place est occupée par le feuillet mensuel de
    # prière (badge N°, Mois de, Sommaire, Ouvrir le livret).
    _mois_pastoral = ((date.today().month - 9) % 12) + 1

    # v7.21.5 — LA VITRINE NE RESTE JAMAIS VIDE : le feuillet du mois courant
    # n'a encore aucune section saisie ? C'est le DERNIER feuillet PUBLIÉ qui
    # prend la vitrine, mention discrète à l'appui — même principe que
    # l'alerte 🔔 du fil (v7.8.11 : elle annonce le dernier mois pastoral
    # paru). Un feuillet validé en fin de mois (ex. N°3 de novembre validé le
    # 5 décembre) reste donc VISIBLE de la communauté et des membres jusqu'à
    # la parution du suivant, au lieu d'être relégué aux seules archives.
    # Le mois courant garde toujours la priorité : dès qu'il a du contenu
    # (aperçu cellule avec bandeau jaune, ou publication), il reprend la
    # vitrine tout seul. Blindages : publication sans section = ignorée
    # (le clic mènerait à un livret vide) ; base muette = repli inchangé.
    _an_vit, _mois_vit, _attente = annee_debut, _mois_pastoral, None
    if not _feuillet_sections(annee_debut, _mois_pastoral):
        try:
            _dern = c.execute("""SELECT annee_debut, mois FROM feuillets_publications
                                 ORDER BY annee_debut DESC, mois DESC
                                 LIMIT 1""").fetchone()
        except Exception:
            _dern = None
        if _dern and _feuillet_sections(_dern[0], _dern[1]):
            _an_vit, _mois_vit = _dern[0], _dern[1]
            if (_an_vit, _mois_vit) != (annee_debut, _mois_pastoral):
                _attente = MOIS_PASTORAL_NOMS[_mois_pastoral - 1]

    # ---------- 📖 LE FEUILLET MENSUEL DE PRIÈRE (v7.8) ----------
    _render_feuillet_vitrine(_an_vit, _mois_vit, en_attente_de=_attente)

    # ---------- 📝 LE QUESTIONNAIRE DU FEUILLET (v7.10.0) ----------
    # juste sous la vitrine : les questions et exercices du mois AFFICHÉ
    # (v7.21.5 — celui de la vitrine, pas celui du calendrier), ouverts
    # aux membres comme aux visiteurs.
    _render_questionnaire_mensuel(_an_vit, _mois_vit,
                                  est_membre=est_membre, matloc=matloc,
                                  nom_membre=nom_membre, equipe_id=equipe_id,
                                  paroisse_id=paroisse_id)

    # ---------- 📚 FEUILLETS PRÉCÉDENTS (v7.8.2-i) : archivage en expanders ----------
    # v7.21.5 — l'exclusion porte sur le feuillet AFFICHÉ (la vitrine), pas
    # sur le mois du calendrier : le feuillet en relève ne revient pas en
    # doublon dans les archives juste en dessous.
    _render_feuillets_archives_expanders(_an_vit, _mois_vit)


def _render_page_en_preparation(emoji, titre, description):
    """Page « en préparation » élégante."""
    st.markdown(
        '<div style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
        ' padding:28px; border-radius:15px; text-align:center; margin:10px;'
        ' border:2px solid #FFD700;">'
        '<div style="font-size:2.2rem;">🚧</div>'
        '<div style="color:#FFD700 !important; font-size:1.15rem; font-weight:bold; margin-top:8px;">'
        + emoji + " " + html.escape(titre) + "</div>"
        '<div style="color:#e8eaf6 !important; font-size:0.95rem; margin-top:10px; line-height:1.7;">'
        + html.escape(description) + "</div></div>", unsafe_allow_html=True)


GROUPES_CHAPELETS = [
    ("Joyeux", 1, 5, "Annoncé, né, présenté, retrouvé — la vie cachée et la lumière de l’enfance"),
    ("Lumineux", 6, 10, "Le Baptême, Cana, l’annonce du Royaume, la Transfiguration, l’Eucharistie"),
    ("Douloureux", 11, 15, "L’agonie, la flagellation, le couronnement d’épines, le portement de croix, la mort sur la croix"),
    ("Glorieux", 16, 20, "La Résurrection, l’Ascension, la Pentecôte, l’Assomption, le Couronnement de Marie"),
]


# ================= ROSAIRE COMPLET EN ÉQUIPE — v7.7.3 =================
# Interrupteur : True = titres de sections visibles (style livre) ;
# False = chaque titre devient un simple trait fin bleu (flux continu).
AFFICHER_TITRES_SECTIONS = False

# 🖼️ PHOTOS DES MYSTÈRES — collez ici vos liens imgbb (Direct link) :
PHOTOS_MYSTERES = {
    1: "https://i.ibb.co/fdsv8yVd/mysteres-1.webp", 2: "https://i.ibb.co/dJL5GpXz/mysteres-2.webp", 3: "https://i.ibb.co/spXgWNQG/mysteres-3.webp", 4: "https://i.ibb.co/35HmgkLB/mysteres-4.webp", 5: "https://i.ibb.co/9kFZDf3X/mysteres-5.webp",
    6: "https://i.ibb.co/GBcT1JJ/mysteres-6.webp", 7: "https://i.ibb.co/0yqC0kMj/mysteres-7.webp", 8: "https://i.ibb.co/xKdZnJGg/mysteres-8.webp", 9: "https://i.ibb.co/JWcN0FfL/mysteres-9.webp", 10: "https://i.ibb.co/20bHZjfr/mysteres-10.webp",
    11: "https://i.ibb.co/s9MNpJSZ/mysteres-11.webp", 12: "https://i.ibb.co/pBfD7qpV/mysteres-12.webp", 13: "https://i.ibb.co/23FyJvNY/mysteres-13.webp", 14: "https://i.ibb.co/M5c9m7hj/mysteres-14.webp", 15: "https://i.ibb.co/LzxLrd5G/mysteres-15.webp",
    16: "https://i.ibb.co/HL89nG7K/mysteres-16.webp", 17: "https://i.ibb.co/CsnpR8JV/mysteres-17.webp", 18: "https://i.ibb.co/8ncVZgcy/mysteres-18.webp", 19: "https://i.ibb.co/5gnfKCrs/mysteres-19.webp", 20: "https://i.ibb.co/vvMdjknN/mysteres-20.webp",
}

_DIZ_NOTREPERE = ("Notre Père, qui es aux cieux,\nque ton nom soit sanctifié,\nque ton règne vienne,\n"
                  "que ta volonté soit faite\nsur la terre comme au ciel.\n\n"
                  "Donne-nous aujourd’hui notre pain de ce jour. Pardonne-nous nos offenses, "
                  "comme nous pardonnons aussi à ceux qui nous ont offensés. Et ne nous laisse pas "
                  "entrer en tentation, mais délivre-nous du Mal. Amen!")

_DIZ_GLORIA = ("Gloria patri, et Filio, et Spiritui Sancto.\nSicut erat in principio, et nunc, "
               "et semper, et in saecula saeculorum. Amen!\n\nÔ mon Jésus, pardonne-nous nos péchés; "
               "préserve-nous du feu de l’Enfer, attire au Ciel toutes les âmes, principalement "
               "celles qui ont le plus besoin de ta miséricorde. Amen!\n\n"
               "Notre Dame du très Saint Rosaire!\nPriez pour nous!")

_DIZ_INTRO2_ESPACE = (
    "NOTRE PÈRE\n\n"
    "Notre Père, qui es aux cieux,\nque ton nom soit sanctifié,\nque ton règne vienne,\n"
    "que ta volonté soit faite\nsur la terre comme au ciel.\n\n"
    "Donne-nous aujourd’hui notre pain de ce jour. Pardonne-nous nos offenses, comme nous "
    "pardonnons aussi à ceux qui nous ont offensés. Et ne nous laisse pas entrer en tentation, "
    "mais délivre-nous du Mal. Amen!\n\n"
    "3 JE VOUS SALUE MARIE\n\n\n"
    "Je vous salue Marie, pleine de grâce,\nle Seigneur est avec vous. Vous êtes bénie entre "
    "toutes les femmes, et Jésus, le fruit de vos entrailles, est béni.\n\n"
    "Sainte Marie, Mère de Dieu, priez pour nous pauvres pécheurs, maintenant et à l’heure de "
    "notre mort. Amen!\n\n\n"
    "Je vous salue Marie, pleine de grâce,\nle Seigneur est avec vous. Vous êtes bénie entre "
    "toutes les femmes, et Jésus, le fruit de vos entrailles, est béni.\n\n"
    "Sainte Marie, Mère de Dieu, priez pour nous pauvres pécheurs, maintenant et à l’heure de "
    "notre mort. Amen!\n\n\n"
    "Je vous salue Marie, pleine de grâce,\nle Seigneur est avec vous. Vous êtes bénie entre "
    "toutes les femmes, et Jésus, le fruit de vos entrailles, est béni.\n\n"
    "Sainte Marie, Mère de Dieu, priez pour nous pauvres pécheurs, maintenant et à l’heure de "
    "notre mort. Amen!\n\n"
    "GLORIA PATRI\n\n"
    "Gloria patri, et Filio, et Spiritui Sancto.\nSicut erat in principio, et nunc, et semper, "
    "et in saecula saeculorum. Amen!")


def _rendre_texte_priere(texte):
    """v7.7.4 — rendu d'un texte de prière. Ligne TOUT MAJUSCULES : trait fin
    (ou titre bleu si AFFICHER_TITRES_SECTIONS). Ligne « ===TRAIT=== » :
    trait de séparation inséré manuellement."""
    _sortie = ""
    _paragraphe = []
    for _ligne in str(texte).split("\n"):
        _l = _ligne.strip()
        if _l == "===TRAIT===":
            if _paragraphe:
                _sortie += '<div class="cp-para">' + "<br>".join(_paragraphe) + "</div>"
                _paragraphe = []
            _sortie += '<div class="cp-trait"></div>'
            continue
        _est_titre = (len(_l) >= 3 and _l == _l.upper() and any(ch.isalpha() for ch in _l))
        if _est_titre:
            if _paragraphe:
                _sortie += '<div class="cp-para">' + "<br>".join(_paragraphe) + "</div>"
                _paragraphe = []
            if AFFICHER_TITRES_SECTIONS:
                _sortie += '<div class="cp-titre">' + html.escape(_l) + "</div>"
            else:
                _sortie += '<div class="cp-trait"></div>'
        elif not _l:
            if _paragraphe:
                _sortie += '<div class="cp-para">' + "<br>".join(_paragraphe) + "</div>"
                _paragraphe = []
        else:
            _paragraphe.append(html.escape(_l))
    if _paragraphe:
        _sortie += '<div class="cp-para">' + "<br>".join(_paragraphe) + "</div>"
    return _sortie


# ================= MISE EN PAGE DU FEUILLET — v7.8.11 =================
# Marqueur de rubrique : R. / T. / 1. / 2. / 3. / 3+T. (suivis de . : — – -).
_RE_MARQ_FE = re.compile(r"^\s*(R|T|1|2|3)(\s*\+\s*T)?\s*[.:=—–-]\s*")
# Titre du passage biblique (section « À l'écoute de la Parole de Dieu ») :
# reste en style normal (italique) quand toute la section passe en gras.
_RE_PASSAGE_FE = re.compile(
    r"^(au livre|évangile\b|lecture (de|du|des|d')|première lecture|deuxième lecture"
    r"|livre (de|du|des)|lettre (de|du|des))", re.I)


def _sans_accents_fe(t):
    """Minuscules sans accents (comparaison robuste des titres)."""
    return unicodedata.normalize("NFD", str(t or "").lower()).encode("ascii", "ignore").decode("utf-8")


def _parser_pos_photo(url):
    """v7.8.11 — un lien d'image peut porter un préfixe « [droite] » ou
    « [gauche] » (position choisie à la soumission). Retourne le couple
    (position, url_propre) — position = None si pas de préfixe."""
    if not url:
        return None, url
    _u = str(url).strip()
    _low = _u.lower()
    if _low.startswith("[droite]"):
        return "droite", _u[8:].strip()
    if _low.startswith("[gauche]"):
        return "gauche", _u[8:].strip()
    return None, _u


def _mise_en_page_feuillet(titre, contenu):
    """v7.8.11 — mise en page typographique du texte d'une section du livret
    (demande n°4), d'après le livret papier :
      a. les marqueurs R. / T. / 1. / 2. / 3+T. sont EN GRAS (seul le marqueur) ;
      b. le texte des réponses « T. » et « 3+T. » est ENTIEREMENT en gras
         (y compris les vers qui suivent, jusqu'à la ligne vide) ;
      c. section « À l'écoute de la Parole de Dieu » : TOUT en gras sauf le
         titre du passage (Évangile… / Au Livre…, rendu en italique centré) ;
      d. section « Salve Regina » : TOUT en gras ;
      e. interligne plus généreux entre deux marqueurs (classe fe-p) ;
      h. « Célébrons en équipe » : la légende des rôles (R — Responsable… /
         1 — 1er lecteur · 2 — 2e lecteur · 3 — Chantre · T — Tous ensemble)
         est en gras, et la ligne « Accueil » devient une puce soulignée de
         taille sous-titre.
    Le comportement de _rendre_texte_priere est conservé pour le reste
    (===TRAIT=== → trait, lignes tout-majuscules → trait fin)."""
    _t = _sans_accents_fe(titre)
    _est_sec7 = "ecoute de la parole" in _t
    _est_salve = "salve regina" in _t
    _est_sec4 = "celebrons en equipe" in _t

    _blocs = []
    _para = []          # [(html_ligne, en_gras)] — paragraphe en cours
    _bloc_tous = False  # v7.8.11 — True tant que court un bloc « T. »/« 3+T. »

    def _flush():
        if not _para:
            return
        if all(g for _h, g in _para):
            _blocs.append('<div class="cp-para fe-p fe-gras">'
                          + "<br>".join(h for h, _g in _para) + "</div>")
        elif not any(g for _h, g in _para):
            _blocs.append('<div class="cp-para fe-p">'
                          + "<br>".join(h for h, _g in _para) + "</div>")
        else:
            _blocs.append('<div class="cp-para fe-p">'
                          + "<br>".join(("<b>" + h + "</b>") if g else h
                                        for h, g in _para) + "</div>")
        _para.clear()

    for _brut in str(contenu or "").split("\n"):
        _l = _brut.strip()
        if _l == "===TRAIT===":
            _flush()
            _bloc_tous = False
            _blocs.append('<div class="cp-trait"></div>')
            continue
        if not _l:
            _flush()
            _bloc_tous = False
            continue
        # (c) titre du passage — jamais en gras, en italique centré
        if _est_sec7 and len(_l) <= 95 and _RE_PASSAGE_FE.match(_l):
            _flush()
            _bloc_tous = False
            _blocs.append('<div class="cp-para fe-p fe-passage">'
                          + html.escape(_l) + "</div>")
            continue
        # Titre tout-majuscules → trait fin (comportement conservé)
        if len(_l) >= 3 and _l == _l.upper() and any(ch.isalpha() for ch in _l):
            _flush()
            _bloc_tous = False
            _blocs.append('<div class="cp-trait"></div>')
            continue
        # (h) puce « Accueil » — sous-titre souligné, Célébrons en équipe
        if _est_sec4 and _l.rstrip(":.").strip().lower() == "accueil":
            _flush()
            _bloc_tous = False
            _blocs.append('<div class="cp-para fe-p fe-accueil">•&nbsp;Accueil</div>')
            continue
        _m = _RE_MARQ_FE.match(_l)
        if _m:
            _token = _l[:_m.end()].strip()
            _reste = _l[_m.end():]
            _est_tous = (_m.group(1) == "T") or ("+" in (_m.group(2) or ""))
            _legende = (_est_sec4 and any(w in _l.lower() for w in
                        ("responsable", "lecteur", "chantre", "tous ensemble")))
            _flush()
            if _est_salve or _est_sec7 or _legende:
                # (c)(d)(h) tout en gras
                _para.append((html.escape(_l), True))
                _bloc_tous = False
                _flush()
            elif _est_tous:
                # (b) réponse « Tous » : marqueur + texte en gras, le bloc
                # continue tant que des vers suivent (ligne vide = fin)
                _para.append((html.escape(_l), True))
                _bloc_tous = True
            else:
                # (a) seul le marqueur est en gras
                _para.append(("<b>" + html.escape(_token) + "</b> "
                              + html.escape(_reste), False))
                _bloc_tous = False
            continue
        if _est_salve or _est_sec7:
            # (c)(d) tout en gras
            _para.append((html.escape(_l), True))
        else:
            _para.append((html.escape(_l), bool(_bloc_tous)))
    _flush()
    return "".join(_blocs)


def _carte_priere(corps_html, couleur=None):
    """v7.7.3 — carte jaune SANS en-tête ; liseré gauche coloré (option)."""
    _b = ' style="border-left:6px solid ' + couleur + ';"' if couleur else ""
    return '<div class="carte-priere"' + _b + ">" + corps_html + "</div>"


def _trait_debut_page():
    """Trait fin bleu en début de page (demande 2)."""
    return '<div class="cp-trait"></div>'


def _carte_etape(libelle):
    """Badge d'étape : bleu foncé, texte doré."""
    return ('<div style="background:#1A237E; border-radius:10px; padding:10px 18px; text-align:center; margin:12px 6px 8px 6px;">'
            '<div style="color:#FFD000 !important; font-weight:bold; font-size:1.05rem;">' + libelle + "</div></div>")


def _est_intention_chaine(ligne):
    """v7.9.0 — reconnaît la ligne « Intention du prochain dans la chaine de
    prière » placée en fin des intentions de chaque mystère (mysteres.py) :
    c'est elle qui devient DYNAMIQUE (chaîne de prière universelle)."""
    l = (ligne or "").strip().lstrip("*").strip().lower()
    return "intention du prochain" in l


def _ligne_chaine(jour_visiteur=None, matloc=None):
    """v7.9.1 — la ligne dynamique du livret, au MODÈLE demandé :
      « 🕯️ Vierge Marie, mère de Dieu, intercède pour {Prénom - Nom du
        visiteur} : {son intention} » ;
      « … intercède pour cet anonyme : {intention} » (intention anonyme) ;
      « … intercède : {intention universelle} » (3ᵉ choix de la chaîne).
    Le tirage dépend du N° méd. du lecteur (jour de naissance) et reste
    stable au sein d'une fenêtre de 20 jours (intention_du_prochain_detail) :
    les visiteurs du jour reçoivent les intentions de leurs prochains selon
    leurs N° méd. et méditent avec, sur 20 jours.
    v7.9.4 — le membre transmet son MatLoc : son intention lui est
    ATTACHÉE sur sa période désignée (membre), comme sur 20 jours pour
    le visiteur.
    v7.9.19 — LE SURPLUS : « Si un N° méd. contient plus d'une intention,
    le membre comme le visiteur qui médite ce N° méd. verra ses intentions
    augmentées selon le surplus. » Chaque intention en plus du N° méd. du
    lecteur s'ajoute à la ligne, l'une sous l'autre."""
    _txt, _qui = intention_du_prochain_detail(jour_visiteur=jour_visiteur,
                                              matloc=matloc)
    # v7.13.0 — LIGNES SANS REDONDANCE : quand l'intention nomme déjà sa
    # bénéficiaire (« pour Innocent Ahua … afin que… »), la ligne ne répète
    # plus son nom — fini le « pour AKA Jeanne : pour Jeanne A. … ».
    _lignes = [ligne_intercession(_qui, _txt)]
    try:
        _surplus = intentions_reserve_surplus(jour_visiteur=jour_visiteur,
                                              matloc=matloc, texte_exclu=_txt)
        for (_s_txt, _s_qui) in _surplus:
            _lignes.append(ligne_intercession(_s_qui, _s_txt, aussi=True))
    except Exception:
        pass
    return "\n".join(_lignes)


def _render_page_rosaire_eyquem():
    """📿 Rosaire → Le Rosaire complet en Équipe (v7.7.4).
    v7.9.0 — la dernière intention de chaque mystère (« Intention du prochain
    dans la chaine de prière ») devient DYNAMIQUE : elle porte l'intention du
    prochain tirée dans la chaîne de prière universelle (choix de la paroisse
    dans « 🙏 Coins des Intentions »). Le jour de naissance connu en session
    écarte les intentions du lecteur lui-même — personne ne prie la sienne."""
    st.markdown('<div style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
                ' padding:20px; border-radius:15px; text-align:center; margin:10px;'
                ' border:2px solid #FFD700;">'
                '<div style="color:#FFD700 !important; font-size:1.15rem; font-weight:bold;">📿 Le Rosaire chez les Équipiers</div>'
                '<div style="color:#e8eaf6 !important; font-size:0.9rem; margin-top:6px;">Vingt mystères médités en chaîne universelle · v7.7</div></div>',
                unsafe_allow_html=True)

    # ---------- A. DÉBUT ----------
    st.markdown(_carte_etape("✝️ DÉBUT DU ROSAIRE COMPLET"), unsafe_allow_html=True)
    with st.expander("🚩 Débutons notre méditation"):
        st.markdown(_carte_priere(_trait_debut_page() + _rendre_texte_priere(DIZ_INTRO1)), unsafe_allow_html=True)
    with st.expander("📿 Introduction de la prière"):
        st.markdown(_carte_priere(_rendre_texte_priere(_DIZ_INTRO2_ESPACE)), unsafe_allow_html=True)
    with st.expander("🙏 Prière à la Vierge du Père Eyquem"):
        st.markdown(_rendre_intro_eyquem("INTRODUCTION", afficher_titres=False, trait_debut=True), unsafe_allow_html=True)

    # ---------- B-E. LES 20 MYSTÈRES ----------
    # v7.9.0/7.9.1 — l'intention du prochain est tirée UNE fois pour tout le
    # livret (le lecteur ne prie jamais sa propre intention) ; la ligne
    # suit le modèle « intercède pour {qui} : {intention} ».
    _chaine = _ligne_chaine(st.session_state.get("diz_jrnais"))
    for nom_type, debut, fin, resume in GROUPES_CHAPELETS:
        couleur_forte = COULEURS_TYPES.get(nom_type.lower(), "#9E9E9E")
        couleur_claire = COULEURS_CLAIRES.get(nom_type.lower(), "#e8eaf6")
        st.markdown(
            '<div style="background:#121a45; border-radius:15px; margin:10px 10px 4px 10px; padding:14px 20px; border:1px solid #27306b; border-left:6px solid ' + couleur_forte + ';">'
            '<div style="color:' + couleur_claire + ' !important; font-weight:bold; font-size:1.05rem;">✝️ Mystères ' + nom_type + "</div>"
            '<div style="color:#c7cdf5 !important; font-size:0.85rem; margin-top:2px;">' + html.escape(resume) + "</div>"
            "</div>", unsafe_allow_html=True)
        for m in MYSTERES:
            if not (debut <= m.get("id", 0) <= fin):
                continue
            _mid = m.get("id", 0)
            _photo = PHOTOS_MYSTERES.get(_mid) or ""
            _photo_html = '<img class="cp-photo" src="' + _photo + '" alt="">' if _photo.startswith("http") else ""
            _corps_1 = (_trait_debut_page() + _photo_html
                        + '<div class="cp-accent" style="--c:' + couleur_forte + ';">Passage</div>'
                        + '<div class="cp-para">' + html.escape(m.get("passage") or "").replace("\n", "<br>") + "</div>"
                        + '<div class="cp-accent" style="--c:' + couleur_forte + ';">Méditation</div>'
                        + '<div class="cp-para">' + html.escape(m.get("meditation") or "").replace("\n", "<br>") + "</div>")
            _t_actif = get_theme_actif()
            if _t_actif:
                _lien_txt = get_lien_mystere(_t_actif[2], _mid)
                if _lien_txt:
                    _corps_1 += ('<div class="cp-accent" style="--c:' + couleur_forte + ';">🔗 Lien thématique — '
                                 + html.escape(_t_actif[0] or "") + "</div>"
                                 '<div class="cp-para">' + html.escape(_lien_txt).replace("\n", "<br>") + "</div>")
            _intentions = ('<div class="cp-accent" style="--c:' + couleur_forte + ';">Intentions</div>'
                           + "".join(
                               _diz_txt(_chaine if _est_intention_chaine(_l)
                                        else "🕯️ Vierge Marie, mère de Dieu, intercède : "
                                             + _l.strip().lstrip("*").strip(),
                                        "#1a1a1a", gras=_est_intention_chaine(_l))
                               for _l in (m.get("intentions") or "").split("\n") if _l.strip()))
            _fruits = ('<div class="cp-accent" style="--c:' + couleur_forte + ';">Fruits du mystère</div>'
                       + "".join(
                           _diz_txt("✨ " + _l.strip(), "#1a1a1a")
                           for _l in (m.get("fruits") or "").split("\n") if _l.strip()))
            _cla = m.get("clausules") or []
            _grains = ""
            for _g in range(1, 11):
                _clausule = _cla[_g - 1] if _g <= len(_cla) else ""
                _clausule = "" if _clausule is None else str(_clausule)
                _grains += ('<div class="cp-para" style="text-align:center; margin:12px 0;">'
                            '<span class="cp-accent-bg" style="--c:' + couleur_forte + '; display:inline-block; width:22px; height:22px; border-radius:4px; font-size:0.72rem; line-height:22px;">' + str(_g) + "</span><br>"
                            "Je vous salue Marie, pleine de grâce,<br>le Seigneur est avec vous.<br>Vous êtes bénie entre toutes les femmes,<br>"
                            '<span class="cp-accent-inline" style="--c:' + couleur_forte + ';">et Jésus, ' + html.escape(_clausule) + "</span><br>"
                            "le fruit de vos entrailles, est béni.<br>"
                            "Sainte Marie, Mère de Dieu,<br>priez pour nous pauvres pécheurs,<br>maintenant et à l’heure de notre mort. Amen!</div>")
            _details = ('<details class="details-mystere" style="--c:' + couleur_forte + ';">'
                        "<summary>" + str(_mid).zfill(2) + " — " + html.escape((m.get("titre") or "").title())
                        + " · " + html.escape(m.get("reference") or "") + "</summary>"
                        '<div style="padding:6px 8px 8px 8px;">'
                        + _carte_priere(_corps_1, couleur_forte)
                        + _carte_priere(_intentions + _fruits, couleur_forte)
                        + _carte_priere(_rendre_texte_priere(_DIZ_NOTREPERE), couleur_forte)
                        + _carte_priere(_grains, couleur_forte)
                        + _carte_priere(_rendre_texte_priere(_DIZ_GLORIA), couleur_forte)
                        + "</div></details>")
            st.markdown(_details, unsafe_allow_html=True)

    # ---------- F. FIN ----------
    st.markdown(_carte_etape("🕯️ FIN DU ROSAIRE"), unsafe_allow_html=True)
    with st.expander("Prière finale"):
        _txt_fin = DIZ_OUTRO.replace("Ô Marie, conçue sans péché!", "===TRAIT===\nÔ Marie, conçue sans péché!", 1)
        st.markdown(_carte_priere(_rendre_texte_priere(_txt_fin)), unsafe_allow_html=True)

    st.info("📿 La dizaine du jour vous attend sur l'Accueil (🏠 Actualités) — "
            "chaque membre fait avancer la chaîne selon son numéro.")


def _render_page_rosaire_theme():
    """📿 Rosaire → Le thème de l'année : les 20 mystères avec leur lien."""
    theme = get_theme_actif()
    if not theme:
        st.info("🕯️ Aucun thème pastoral n'est actuellement actif.")
        return
    texte_theme, mystere_principal, annee_debut = theme
    st.markdown('<div style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
                ' padding:20px; border-radius:15px; text-align:center; margin:10px;'
                ' border:2px solid #FFD700;">'
                '<div style="color:#9fa6d8 !important; font-size:0.85rem;">📿 LE ROSAIRE SELON LE THÈME DE L’ANNÉE · ' + _VERSION_APPLI + '</div>'
                '<div style="color:#FFD700 !important; font-size:1.1rem; font-weight:bold; margin-top:6px;">« '
                + html.escape(texte_theme or "") + " »</div></div>", unsafe_allow_html=True)
    manquants = 0
    for m in MYSTERES:
        lien = get_lien_mystere(annee_debut, m.get("id", 0))
        couleur = COULEURS_CLAIRES.get((m.get("type") or "").lower(), "#e8eaf6")
        if lien:
            corps_lien = ('<div style="background:#ffffff; border:2px solid #FFD700; border-radius:10px; padding:10px 14px; margin-top:8px;">'
                          '<div style="color:#1A237E !important; font-weight:bold; font-size:0.85rem;">🔗 Lien thématique</div>'
                          '<div style="color:#1a1a1a !important; font-size:0.9rem; line-height:1.7; margin-top:4px;">'
                          + html.escape(lien).replace("\n", "<br>") + "</div></div>")
        else:
            manquants += 1
            corps_lien = ('<div style="color:#c7cdf5 !important; font-size:0.85rem; font-style:italic; margin-top:8px;">'
                          "— lien thématique à préciser par le diocèse —</div>")
        st.markdown(
            '<div style="background:#121a45; border-radius:15px; margin:10px; padding:16px; border-left:6px solid ' + couleur + ';">'
            '<div style="color:' + couleur + ' !important; font-weight:bold; font-size:1rem;">' + str(m.get("id", 0)).zfill(2) + " — "
            + html.escape((m.get("titre") or "").title()) + "</div>"
            '<div style="color:#c7cdf5 !important; font-size:0.82rem;">📖 ' + html.escape(m.get("reference") or "") + "</div>"
            + corps_lien + "</div>", unsafe_allow_html=True)
    if manquants:
        st.caption(f"🔗 {manquants} lien(s) thématique(s) restent à saisir dans l'interface diocèse.")


def _pid_contexte(membre_paroisse_id=None):
    """Contexte paroissial du visiteur (LOT C5) :
    - membre connecté → paroisse de son équipe ;
    - visiteur via QR signé → paroisse du QR ;
    - sinon None (diocèse uniquement)."""
    if membre_paroisse_id:
        return membre_paroisse_id
    return st.session_state.get("paroisse_origine")


def _render_page_archives_textes(type_contenu, message_vide, pid=None):
    """Archives Prières / Méditations. Photo en WIDGET NATIF st.image.
    LOT C5 : ne montre que le diocèse (paroisse_cible NULL) + la paroisse du contexte."""
    cond, prm = ("AND (paroisse_cible IS NULL OR paroisse_cible = ?)", [pid]) if pid \
        else ("AND paroisse_cible IS NULL", [])
    lignes = c.execute(f"""SELECT titre, contenu_texte, image_url, fichier_url FROM espace_spirituel
                          WHERE type_contenu=? {cond} ORDER BY date_publication DESC, id DESC""",
                       [type_contenu] + prm).fetchall()
    if not lignes:
        st.info(message_vide)
        return
    for p in lignes:
        with st.expander(f"📖 {p[0]}"):
            texte, url_pdf = (p[1] or ""), p[3]
            if not url_pdf:
                texte, url_pdf = _extraire_pdf_legacy(texte)
            _pu, _purl = _parser_pos_photo(p[2])
            if _purl and _purl.startswith("http"):
                st.markdown(f'<img src="{_purl}" alt="" class="rub-photo">', unsafe_allow_html=True)
            if texte:
                st.markdown(texte, unsafe_allow_html=True)
            if url_pdf:
                _render_pdf_inline(url_pdf)


def _pistes_du_contexte(pid=None):
    """v7.8.9 — pistes MP3 + vidéos YouTube du contexte paroissial.
    FACTORISÉ : sert la page d'écoute 🎧 ET la mini-barre compagnon."""
    cond, prm = ("AND (paroisse_cible IS NULL OR paroisse_cible = ?)", [pid]) if pid \
        else ("AND paroisse_cible IS NULL", [])
    audios = c.execute(f"""SELECT titre, fichier_url FROM espace_spirituel
                          WHERE type_contenu='audio' {cond} ORDER BY date_publication DESC, id DESC""",
                       prm).fetchall()
    pistes, videos_yt = [], []
    for a in audios:
        u = str(a[1]) if a[1] is not None else ""
        if not u.startswith("http"):
            continue
        # Titre blindé : jamais None, jamais de HTML/JS injecté dans le lecteur
        titre_sur = str(a[0]) if a[0] is not None else "(sans titre)"
        if ("youtube.com/" in u) or ("youtu.be/" in u):
            videos_yt.append({"title": titre_sur, "url": u})
        else:
            pistes.append({"title": html.escape(titre_sur), "url": u})
    return pistes, videos_yt


def _render_page_archives_audios(pid=None):
    """Archives Musiques — LECTEUR COMPLET (playlist, ⏮️⏭️, 🔀, 🔁, sélection).
    Les MP3 en lien direct alimentent la playlist ; les liens YouTube
    s'affichent séparément. LOT C5 : filtre par contexte paroissial.
    v7.8.9 — LECTEUR COMPAGNON : ① bouton d'ouverture intelligent (popup
    nommé sur PC / même onglet sur téléphone) ; ② barre « ◀️ Revenir à
    l'appli » sur la page d'écoute ; ③ la position de lecture est mémorisée
    (sessionStorage) pour la mini-barre compagnon ; ④ Media Session + 📺."""
    pistes, videos_yt = _pistes_du_contexte(pid)
    if not pistes and not videos_yt:
        st.info("Aucun fichier audio.")
        return

    # v7.8.9 — bouton d'ouverture intelligent, masqué sur la page d'écoute
    # elle-même (sinon il réapparaissait dans l'onglet d'écoute, ce qui est
    # inutile). Téléphone (≤ 820 px) : MÊME onglet — la barre « ◀️ Revenir »
    # puis la mini-barre compagnon prennent le relais, la musique suit le
    # visiteur page après page. PC : fenêtre compagnon nommée
    # « rosaire_ecoute » (réutilisée à chaque clic, jamais dupliquée).
    if st.query_params.get("musique") != "1":
        _lien_ecoute = "?espace=1&musique=1" + (f"&p={pid}" if pid else "")
        # v7.8.9 — st.markdown SANITISE le HTML (onclick supprimé, rel=noopener
        # ajouté) : la bascule téléphone/PC se fait donc en CSS PUR (@media) —
        # deux boutons, un seul visible selon la largeur d'écran.
        # Téléphone (≤ 820 px) : lien MÊME onglet « 🎧 Écouter en priant » —
        # la barre « ◀️ Revenir » puis la mini-barre compagnon prennent le
        # relais, la musique suit le visiteur page après page.
        # PC : fenêtre/onglet compagnon nommé « rosaire_ecoute » (réutilisé à
        # chaque clic, jamais dupliqué — le nom sert aussi à la détecter).
        st.markdown(
            '<style>'
            '.btn-eco { display:inline-block; background:#4527a0; color:#ffffff;'
            ' padding:10px 22px; border-radius:30px; font-weight:bold; text-decoration:none;'
            ' margin:0 4px; }'
            '.btn-eco.mob { display:none; }'
            '@media (max-width: 820px) { .btn-eco.mob { display:inline-block; }'
            ' .btn-eco.pc { display:none; } }'
            '</style>'
            '<div style="text-align:center; margin:0 0 6px 0;">'
            '<a class="btn-eco pc" href="' + _lien_ecoute + '" target="rosaire_ecoute">'
            '🎧 Ouvrir l’onglet d’écoute dédié</a>'
            '<a class="btn-eco mob" href="' + _lien_ecoute + '">'
            '🎧 Écouter en priant</a></div>'
            '<div style="text-align:center; color:#9fa6d8 !important; font-size:0.8rem;'
            ' margin:0 0 14px 0;">📱 La musique vous suit ensuite de page en page —'
            ' tapez « ◀️ Revenir à l’appli » pour continuer à prier. 🎶</div>',
            unsafe_allow_html=True)
        _fixer_liens_ecoute()

    # v7.8.9 — barre « ◀️ Revenir à l'appli » (page d'écoute uniquement).
    # Même onglet (téléphone) : un tap ramène à l'Espace de Prière et la
    # mini-barre compagnon reprend la musique. Fenêtre compagnon (PC) :
    # le lecteur masque le bouton et affiche l'astuce « réduisez la fenêtre ».
    if st.query_params.get("musique") == "1" and pistes:
        _lien_retour = "?espace=1" + (f"&p={pid}" if pid else "")
        st.markdown(
            '<style>'
            '.block-container { padding-bottom: 130px !important; }'
            '#bar-revenir { position:fixed; bottom:0; left:0; right:0; z-index:999999;'
            ' background:linear-gradient(135deg,#1A237E 0%,#4527a0 100%);'
            ' border-top:2px solid #FFD700; text-align:center;'
            ' padding:12px 12px calc(12px + env(safe-area-inset-bottom));'
            ' box-shadow:0 -6px 22px rgba(0,0,0,0.45); }'
            '#bar-revenir a.btn-rv { display:inline-block; background:#FFD700; color:#1A237E;'
            ' font-weight:bold; text-decoration:none; padding:12px 38px; border-radius:30px;'
            ' font-size:1.05rem; }'
            '#bar-revenir .hint-rv { display:none; color:#e8eaf6 !important; font-size:0.85rem;'
            ' line-height:1.5; }'
            '</style>'
            '<div id="bar-revenir">'
            '<a class="btn-rv" id="btn-rv-meme" href="' + _lien_retour + '">'
            '◀️ Revenir à l’appli</a>'
            '<div class="hint-rv" id="hint-rv-popup">🖥️ Fenêtre compagnon : réduisez-la,'
            ' la musique continue pendant que vous priez dans la fenêtre principale. 🎶</div>'
            '</div>',
            unsafe_allow_html=True)
        _fixer_liens_ecoute()

    if pistes:
        player_html = """
        <div style="font-family: sans-serif; max-width: 600px; margin: auto; padding: 15px; border: 1px solid #27306b; border-radius: 15px; background: #121a45;">
            <h3 style="text-align:center; color:#ffe082; margin-top:0;">🎵 Lecteur Spirituel</h3>
            <div id="now-playing" style="text-align:center; font-weight:bold; font-size:1.1rem; margin-bottom:15px; min-height: 30px; color:#e8eaf6;">
                Cliquez sur une piste
            </div>
            <div style="display: flex; justify-content: center; gap: 10px; margin-bottom: 15px; flex-wrap: wrap;">
                <button id="btn-prev" style="background:none; border:none; font-size:20px; cursor:pointer; padding:5px;">⏮️</button>
                <button id="btn-shuffle" style="background:none; border:none; font-size:20px; cursor:pointer; opacity:0.5; padding:5px;">🔀</button>
                <button id="btn-loop" style="background:none; border:none; font-size:20px; cursor:pointer; opacity:0.5; padding:5px;">🔁</button>
                <button id="btn-next" style="background:none; border:none; font-size:20px; cursor:pointer; padding:5px;">⏭️</button>
                <button id="btn-pip" style="background:none; border:none; font-size:20px; cursor:pointer; padding:5px; display:none;" title="Vignette flottante">📺</button>
                <button id="btn-play-selection" style="background:#4527a0; color:white; border:none; font-size:14px; cursor:pointer; opacity:0.5; padding:5px 10px; border-radius:15px;">▶️ Sélection</button>
            </div>
            <video id="audio-player" controls controlsList="nodownload" style="width: 100%; outline:none; max-height: 150px; background:black; border-radius:8px;"></video>
            <ul id="playlist" style="list-style: none; padding: 0; margin-top: 15px; max-height: 350px; overflow-y: auto; border-top: 1px solid #27306b; padding-top: 10px;"></ul>
        </div>
        <script>
            const tracks = TRACKS_DATA;
            let currentTrackIndex = 0;
            let isShuffled = false;
            let loopMode = 0;
            let playbackOrder = tracks.map((_, i) => i);
            let selectedTracks = new Set();
            const audio = document.getElementById('audio-player');
            const nowPlaying = document.getElementById('now-playing');
            const playlistEl = document.getElementById('playlist');
            const btnShuffle = document.getElementById('btn-shuffle');
            const btnLoop = document.getElementById('btn-loop');
            const btnPlaySel = document.getElementById('btn-play-selection');
            function renderPlaylist() {
                playlistEl.innerHTML = '';
                playbackOrder.forEach((origIndex) => {
                    const li = document.createElement('li');
                    li.style.padding = '8px';
                    li.style.margin = '4px 0';
                    li.style.background = origIndex === currentTrackIndex ? '#4527a0' : '#1a2150';
                    li.style.borderRadius = '8px';
                    li.style.cursor = 'pointer';
                    li.style.borderLeft = origIndex === currentTrackIndex ? '5px solid #FFD700' : '5px solid transparent';
                    li.style.color = '#e8eaf6';
                    const checkbox = document.createElement('input');
                    checkbox.type = 'checkbox';
                    checkbox.checked = selectedTracks.has(origIndex);
                    checkbox.style.marginRight = '10px';
                    checkbox.style.transform = 'scale(1.3)';
                    checkbox.style.cursor = 'pointer';
                    checkbox.onclick = (e) => {
                        e.stopPropagation();
                        if (selectedTracks.has(origIndex)) selectedTracks.delete(origIndex);
                        else selectedTracks.add(origIndex);
                        updateSelectionButton();
                    };
                    li.prepend(checkbox);
                    const textSpan = document.createElement('span');
                    textSpan.innerHTML = '<span style="color:#FFD700">🎵</span> ' + tracks[origIndex].title;
                    li.appendChild(textSpan);
                    li.onclick = () => playTrack(origIndex);
                    playlistEl.appendChild(li);
                });
                updateSelectionButton();
            }
            function updateSelectionButton() {
                if (selectedTracks.size > 0) {
                    btnPlaySel.style.opacity = '1';
                    btnPlaySel.innerText = '▶️ Lecture (' + selectedTracks.size + ')';
                } else {
                    btnPlaySel.style.opacity = '0.5';
                    btnPlaySel.innerText = '▶️ Sélection';
                }
            }
            function playSelection() {
                if (selectedTracks.size === 0) return;
                playbackOrder = Array.from(selectedTracks);
                playTrack(playbackOrder[0]);
            }
            function playTrack(index) {
                currentTrackIndex = index;
                audio.src = tracks[index].url;
                nowPlaying.innerText = tracks[index].title;
                audio.play().catch(e => console.error("Erreur de lecture:", e));
                renderPlaylist();
            }
            function nextTrack() {
                let currentDisplayIndex = playbackOrder.indexOf(currentTrackIndex);
                if (currentDisplayIndex < playbackOrder.length - 1) {
                    playTrack(playbackOrder[currentDisplayIndex + 1]);
                } else if (loopMode === 1) {
                    playTrack(playbackOrder[0]);
                }
            }
            function prevTrack() {
                if (audio.currentTime > 3) {
                    audio.currentTime = 0;
                } else {
                    let currentDisplayIndex = playbackOrder.indexOf(currentTrackIndex);
                    if (currentDisplayIndex > 0) {
                        playTrack(playbackOrder[currentDisplayIndex - 1]);
                    } else if (loopMode === 1) {
                        playTrack(playbackOrder[playbackOrder.length - 1]);
                    }
                }
            }
            function toggleShuffle() {
                isShuffled = !isShuffled;
                btnShuffle.style.opacity = isShuffled ? '1' : '0.5';
                if (isShuffled) {
                    for (let i = playbackOrder.length - 1; i > 0; i--) {
                        const j = Math.floor(Math.random() * (i + 1));
                        [playbackOrder[i], playbackOrder[j]] = [playbackOrder[j], playbackOrder[i]];
                    }
                } else {
                    playbackOrder = tracks.map((_, i) => i);
                }
                renderPlaylist();
            }
            function toggleLoop() {
                loopMode = (loopMode + 1) % 3;
                if (loopMode === 0) {
                    audio.loop = false;
                    btnLoop.style.opacity = '0.5';
                    btnLoop.innerText = '🔁';
                }
                else if (loopMode === 1) {
                    audio.loop = false;
                    btnLoop.style.opacity = '1';
                    btnLoop.innerText = '🔁';
                }
                else {
                    audio.loop = true;
                    btnLoop.style.opacity = '1';
                    btnLoop.innerText = '🔂';
                }
            }
            audio.addEventListener('ended', () => {
                if (!audio.loop) {
                    nextTrack();
                }
            });
            document.getElementById('btn-prev').addEventListener('click', prevTrack);
            document.getElementById('btn-next').addEventListener('click', nextTrack);
            document.getElementById('btn-shuffle').addEventListener('click', toggleShuffle);
            document.getElementById('btn-loop').addEventListener('click', toggleLoop);
            document.getElementById('btn-play-selection').addEventListener('click', playSelection);

            // ================= v7.8.9 — LECTEUR COMPAGNON =================
            var CLE_ETAT = 'rosaire_lecteur_etat_v1';
            function sauverEtat(enLecture) {
                try {
                    var p = tracks[currentTrackIndex];
                    if (!p) return;
                    sessionStorage.setItem(CLE_ETAT, JSON.stringify({
                        u: p.url, titre: p.title, t: audio.currentTime || 0,
                        playing: !!enLecture, ts: Date.now()
                    }));
                } catch (e) {}
            }
            function majMetaMedia() {
                if (!('mediaSession' in navigator)) return;
                try {
                    var p = tracks[currentTrackIndex];
                    navigator.mediaSession.metadata = new MediaMetadata({
                        title: p ? p.title : 'Lecteur Spirituel',
                        artist: 'Équipes du Rosaire',
                        album: 'Chapelet en musique'
                    });
                } catch (e) {}
            }
            audio.addEventListener('play', function () {
                sauverEtat(true); majMetaMedia();
                if ('mediaSession' in navigator) {
                    try { navigator.mediaSession.playbackState = 'playing'; } catch (e) {}
                }
            });
            audio.addEventListener('pause', function () {
                sauverEtat(false);
                if ('mediaSession' in navigator) {
                    try { navigator.mediaSession.playbackState = 'paused'; } catch (e) {}
                }
            });
            audio.addEventListener('timeupdate', function () { if (!audio.paused) sauverEtat(true); });
            if ('mediaSession' in navigator) {
                try { navigator.mediaSession.setActionHandler('play', function () { audio.play(); }); } catch (e) {}
                try { navigator.mediaSession.setActionHandler('pause', function () { audio.pause(); }); } catch (e) {}
                try { navigator.mediaSession.setActionHandler('previoustrack', prevTrack); } catch (e) {}
                try { navigator.mediaSession.setActionHandler('nexttrack', nextTrack); } catch (e) {}
            }
            // — vignette flottante 📺 (Picture-in-Picture, si le navigateur le permet) —
            (function () {
                var pipOk = false;
                try { pipOk = document.pictureInPictureEnabled && !!audio.requestPictureInPicture; } catch (e) {}
                var pipIOS = !!(audio.webkitSupportsPresentationMode && typeof audio.webkitSetPresentationMode === 'function');
                if (!pipOk && !pipIOS) return;
                var b = document.getElementById('btn-pip');
                b.style.display = 'inline-block';
                try {
                    audio.poster = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(
                        '<svg xmlns="http://www.w3.org/2000/svg" width="320" height="180">'
                        + '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
                        + '<stop offset="0" stop-color="#1A237E"/><stop offset="1" stop-color="#4527a0"/>'
                        + '</linearGradient></defs><rect width="100%" height="100%" fill="url(#g)"/>'
                        + '<text x="160" y="84" font-size="52" text-anchor="middle">🎵</text>'
                        + '<text x="160" y="132" font-size="17" fill="#FFD700" text-anchor="middle" '
                        + 'font-family="sans-serif" font-weight="bold">Équipes du Rosaire</text></svg>');
                } catch (e) {}
                b.addEventListener('click', function () {
                    try {
                        if (document.pictureInPictureElement) { document.exitPictureInPicture(); return; }
                        if (pipOk) {
                            audio.requestPictureInPicture().catch(function () { b.style.opacity = '0.35'; });
                            return;
                        }
                        if (pipIOS) {
                            audio.webkitSetPresentationMode(
                                audio.webkitPresentationMode === 'picture-in-picture' ? 'inline' : 'picture-in-picture');
                        }
                    } catch (e) { b.style.opacity = '0.35'; }
                });
            })();
            // — reprise automatique là où la musique s'était arrêtée —
            (function () {
                var brut = null;
                try { brut = sessionStorage.getItem(CLE_ETAT); } catch (e) {}
                if (!brut) return;
                var etat = null;
                try { etat = JSON.parse(brut); } catch (e) {}
                if (!etat || !etat.u || Date.now() - (etat.ts || 0) > 7200000) return;
                var idx = -1;
                for (var i = 0; i < tracks.length; i++) { if (tracks[i].url === etat.u) { idx = i; break; } }
                if (idx < 0) return;
                currentTrackIndex = idx;
                audio.src = tracks[idx].url;
                nowPlaying.innerText = tracks[idx].title;
                renderPlaylist();
                var reprendreA = (etat.t && isFinite(etat.t)) ? etat.t : 0;
                if (reprendreA > 0) {
                    audio.addEventListener('loadedmetadata', function () {
                        try { audio.currentTime = reprendreA; } catch (e) {}
                    }, { once: true });
                }
                if (etat.playing) {
                    audio.play().catch(function () {
                        console.log('Reprise automatique bloquée par le navigateur : appuyez sur ▶️');
                    });
                }
            })();
            // — adaptation de la barre « Revenir » selon le mode d'ouverture —
            // Fenêtre compagnon (PC, ouverte par window.open) : masquer le bouton
            // « ◀️ Revenir » et afficher l'astuce ; même onglet (téléphone) : le
            // bouton reste visible (par défaut) et ramène à l'Espace de Prière.
            (function () {
                try {
                    var w = window.parent.window;
                    // rel=noopener (ajouté par Streamlit) coupe window.opener :
                    // on identifie la fenêtre/onglet compagnon par son NOM
                    // « rosaire_ecoute » (posé par target=), opener en secours.
                    var estFenetreCompagnon = (w.name === 'rosaire_ecoute') || !!w.opener;
                    var doc = window.parent.document;
                    var bm = doc.getElementById('btn-rv-meme');
                    var bh = doc.getElementById('hint-rv-popup');
                    if (bm && bh && estFenetreCompagnon) {
                        bm.style.display = 'none';
                        bh.style.display = 'inline-block';
                    }
                } catch (e) {}
            })();
            renderPlaylist();
        </script>
        """.replace("TRACKS_DATA", json.dumps(pistes).replace("</", "<\\/"))

        _comp_html(player_html, height=750)

    if videos_yt:
        # v7.7 — PLAYLIST CONTINUE : les vidéos s'enchaînent seules grâce au
        # paramètre natif « playlist » du lecteur YouTube intégré. Elle est
        # aussi présente dans l'onglet d'écoute 🎧 (musique ET vidéos en continu).
        st.markdown("### 🎬 Playlist continue")
        st.caption("Appuyez ▶️ une seule fois : les vidéos s'enchaînent toutes seules. "
                   "Le bouton ⏭️ du lecteur passe à la suivante.")
        _ids_yt = []
        for v in videos_yt:
            _m = re.search(r"(?:youtu\.be/|v=|shorts/|embed/)([A-Za-z0-9_-]{6,})", str(v["url"]))
            if _m:
                _ids_yt.append(_m.group(1))
        if len(_ids_yt) >= 2:
            _src_pl = ("https://www.youtube.com/embed/" + _ids_yt[0]
                       + "?playlist=" + ",".join(_ids_yt[1:]) + "&rel=0")
        elif len(_ids_yt) == 1:
            _src_pl = "https://www.youtube.com/embed/" + _ids_yt[0] + "?rel=0"
        else:
            _src_pl = None
        if _src_pl:
            st.markdown(
                '<div style="border-radius:12px; overflow:hidden; border:1px solid #27306b; margin:0 10px 15px 10px;">'
                '<iframe src="' + _src_pl + '" width="100%" height="360" style="border:none;" '
                'title="Playlist" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe></div>',
                unsafe_allow_html=True)
        st.markdown("### 🎬 Morceaux en vidéo")

        for v in videos_yt:
            with st.expander("🎵 " + (v["title"] or "(sans titre)")):
                try:
                    st.video(v["url"])
                except Exception:
                    st.markdown(f"🎬 [Écouter la vidéo]({v['url']})")

# ====================================================================
# v7.8.9 — MINI-BARRE COMPAGNON (musique en continu, page après page)
# ====================================================================
def _render_mini_lecteur(pid=None):
    """MINI-BARRE COMPAGNON — barre flottante en bas de l'écran, présente sur
    TOUTES les pages de l'Espace de Prière (sauf la page d'écoute 🎧 elle-même).
    Dès qu'une musique a été lancée (page d'écoute ou mini-barre), elle se
    REPREND automatiquement là où elle s'était arrêtée : on prie dans
    « 📿 Rosaire chez les Équipiers », le livret ou les archives pendant que
    le chapelet musical continue. Mémoire : sessionStorage (un onglet).
    ⚠️ L'iframe se repositionne LUI-MÊME en position fixe dans la page
    parente via window.frameElement (même origine).
    Ne rend RIEN (iframe escamotée) sans lecture récente."""
    # v7.8.16 — barre décorative : une micro-coupure vers la base (Turso,
    # « connection closed », http error…) escamote simplement la barre au lieu
    # de faire planter toute la page de l'Espace de Prière.
    try:
        pistes, _yt = _pistes_du_contexte(pid)
    except Exception:
        return
    if not pistes:
        return
    pistes_json = json.dumps(pistes).replace("</", "<\\/")
    mini_html = """
<style>
  html, body { margin:0; padding:0; overflow:hidden; background:transparent; }
  #mini { display:none; align-items:center; gap:8px; height:54px; padding:0 10px;
          box-sizing:border-box; font-family:sans-serif;
          background:linear-gradient(135deg,#1A237E 0%,#4527a0 100%); }
  #mini button { background:rgba(255,255,255,0.12); border:1px solid #FFD700; color:#FFD700;
                 font-size:16px; border-radius:50%; width:38px; height:38px; min-width:38px;
                 cursor:pointer; padding:0; line-height:1; }
  #m-titre { flex:1; color:#e8eaf6; font-size:0.85rem; font-weight:bold;
             white-space:nowrap; overflow:hidden; text-overflow:ellipsis; text-align:left; }
</style>
<div id="mini">
  <button id="m-play" title="Lecture / pause">▶️</button>
  <div id="m-titre"></div>
  <button id="m-next" title="Piste suivante">⏭️</button>
  <button id="m-pip" title="Vignette flottante" style="display:none;">📺</button>
</div>
<audio id="m-audio" playsinline preload="none"></audio>
<script>
(function () {
    var CLE = 'rosaire_lecteur_etat_v1';
    var pistes = PISTES_DATA;
    var audio = document.getElementById('m-audio');
    var box = document.getElementById('mini');
    var btnP = document.getElementById('m-play');
    var titreEl = document.getElementById('m-titre');
    var urlCourante = null, titreCourant = '', idxCourant = -1;

    function escamoter() {
        try {
            var f = window.frameElement;
            if (f) { f.style.display = 'none'; }
            // v7.15.2 — le conteneur Streamlit de l'iframe se replie aussi
            // (hauteur nulle + interligne mangé) : jamais de vide au-dessus
            // de l'entête, même escamoté.
            var p = f ? f.parentElement : null;
            if (p) { p.style.height = '0px'; p.style.overflow = 'hidden';
                     p.style.margin = '-16px 0'; p.style.padding = '0';
                     p.style.background = 'transparent'; }
        } catch (e) {}
    }
    function flotter() {
        try {
            var f = window.frameElement;
            if (!f) return;
            f.style.display = 'block';
            f.style.position = 'fixed'; f.style.bottom = '12px'; f.style.left = '50%';
            f.style.transform = 'translateX(-50%)';
            f.style.width = 'min(360px, 94vw)'; f.style.height = '56px';
            f.style.minHeight = '56px'; f.style.maxHeight = '56px';
            f.style.zIndex = '999999'; f.style.border = '1px solid #FFD700';
            f.style.borderRadius = '30px'; f.style.boxShadow = '0 8px 26px rgba(0,0,0,0.5)';
            f.style.background = 'transparent';
            try {
                var p = f.parentElement;
                if (p) { p.style.height = '0px'; p.style.overflow = 'hidden';
                         p.style.margin = '-16px 0'; p.style.padding = '0';
                         p.style.background = 'transparent'; }
            } catch (e) {}
            var doc = f.ownerDocument;
            var bc = doc.querySelector('.block-container');
            if (bc) bc.style.setProperty('padding-bottom', '96px', 'important');
        } catch (e) {}
    }

    var etat = null;
    try { etat = JSON.parse(sessionStorage.getItem(CLE) || 'null'); } catch (e) {}
    if (!etat || !etat.u || Date.now() - (etat.ts || 0) > 7200000) { escamoter(); return; }

    for (var i = 0; i < pistes.length; i++) { if (pistes[i].url === etat.u) { idxCourant = i; break; } }
    urlCourante = etat.u;
    titreCourant = etat.titre || (idxCourant >= 0 ? pistes[idxCourant].title : 'Musique');
    titreEl.innerText = '🎵 ' + titreCourant;
    audio.src = urlCourante;
    box.style.display = 'flex';
    flotter();

    function sauver(enLecture) {
        try {
            sessionStorage.setItem(CLE, JSON.stringify({
                u: urlCourante, titre: titreCourant, t: audio.currentTime || 0,
                playing: !!enLecture, ts: Date.now()
            }));
        } catch (e) {}
    }
    function majMeta() {
        if (!('mediaSession' in navigator)) return;
        try {
            navigator.mediaSession.metadata = new MediaMetadata({
                title: titreCourant, artist: 'Équipes du Rosaire', album: 'Chapelet en musique'
            });
        } catch (e) {}
    }
    function lancer() {
        audio.play().then(function () { btnP.innerText = '⏸️'; sauver(true); majMeta(); })
                    .catch(function () {
                        btnP.innerText = '▶️';
                        titreEl.innerText = '▶️ Tapez pour reprendre — ' + titreCourant;
                    });
    }
    function changerPiste(p) {
        if (!p) return;
        urlCourante = p.url; titreCourant = p.title;
        idxCourant = pistes.indexOf(p);
        titreEl.innerText = '🎵 ' + titreCourant;
        audio.src = urlCourante;
        lancer();
    }
    btnP.addEventListener('click', function () {
        if (audio.paused) { if (audio.src) lancer(); }
        else { audio.pause(); btnP.innerText = '▶️'; sauver(false); }
    });
    var nxt = document.getElementById('m-next');
    if (pistes.length > 1) {
        nxt.addEventListener('click', function () {
            changerPiste(pistes[(idxCourant + 1) % pistes.length]);
        });
    } else { nxt.style.display = 'none'; }
    audio.addEventListener('play', function () { btnP.innerText = '⏸️'; sauver(true); majMeta(); });
    audio.addEventListener('pause', function () { btnP.innerText = '▶️'; sauver(false); });
    audio.addEventListener('timeupdate', function () { if (!audio.paused) sauver(true); });
    audio.addEventListener('ended', function () {
        if (pistes.length > 1) changerPiste(pistes[(idxCourant + 1) % pistes.length]);
    });
    if ('mediaSession' in navigator) {
        try { navigator.mediaSession.setActionHandler('play', function () { lancer(); }); } catch (e) {}
        try { navigator.mediaSession.setActionHandler('pause', function () { audio.pause(); }); } catch (e) {}
        try { navigator.mediaSession.setActionHandler('nexttrack', function () {
            if (pistes.length > 1) changerPiste(pistes[(idxCourant + 1) % pistes.length]);
        }); } catch (e) {}
    }
    var reprendreA = (etat.t && isFinite(etat.t)) ? etat.t : 0;
    if (reprendreA > 0) {
        audio.addEventListener('loadedmetadata', function () {
            try { if (Math.abs(audio.currentTime - reprendreA) > 1) audio.currentTime = reprendreA; } catch (e) {}
        }, { once: true });
    }
    if (etat.playing) lancer(); else btnP.innerText = '▶️';

    // — vignette flottante 📺 (si le navigateur le permet) —
    var pipOk = false;
    try { pipOk = document.pictureInPictureEnabled && !!audio.requestPictureInPicture; } catch (e) {}
    var pipIOS = !!(audio.webkitSupportsPresentationMode && typeof audio.webkitSetPresentationMode === 'function');
    if (pipOk || pipIOS) {
        var bp = document.getElementById('m-pip');
        bp.style.display = 'inline-block';
        try {
            audio.poster = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(
                '<svg xmlns="http://www.w3.org/2000/svg" width="320" height="180">'
                + '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
                + '<stop offset="0" stop-color="#1A237E"/><stop offset="1" stop-color="#4527a0"/>'
                + '</linearGradient></defs><rect width="100%" height="100%" fill="url(#g)"/>'
                + '<text x="160" y="84" font-size="52" text-anchor="middle">🎵</text>'
                + '<text x="160" y="132" font-size="17" fill="#FFD700" text-anchor="middle" '
                + 'font-family="sans-serif" font-weight="bold">Équipes du Rosaire</text></svg>');
        } catch (e) {}
        bp.addEventListener('click', function () {
            try {
                if (document.pictureInPictureElement) { document.exitPictureInPicture(); return; }
                if (pipOk) {
                    audio.requestPictureInPicture().catch(function () { bp.style.opacity = '0.35'; });
                    return;
                }
                if (pipIOS) audio.webkitSetPresentationMode(
                    audio.webkitPresentationMode === 'picture-in-picture' ? 'inline' : 'picture-in-picture');
            } catch (e) { bp.style.opacity = '0.35'; }
        });
    }
})();
</script>
""".replace("PISTES_DATA", pistes_json)
    try:
        _comp_html(mini_html, height=56)
    except Exception:
        pass


def _pointage_incognito(est_membre=False, matloc=None, nom_membre=None,
                        equipe_id=None, paroisse_id=None, jrnais=None):
    """v7.9.3 — LE POINTAGE INCOGNITO DU BOUTON « ✕ TERMINER » : chaque
    mystère du livre a sa fin (la page GLORIA PATRI) ; le bouton « ✕
    Terminer » qui y figure — « utile à notre cause incognito : en cliquant
    dessus, il est pointé » — note la dizaine SANS demander qui prie. Le
    membre est pointé par son MatLoc (1 fois/jour), le visiteur compte un
    passage anonyme (1 par session/jour). Une seule tentative, aucune
    erreur affichée : le livre se ferme dans tous les cas — le pointage
    explicite « ✅ J'ai égrené ma dizaine aujourd'hui » reste en fin de
    livre avec ses compteurs (flamme, mois)."""
    try:
        if est_membre:
            if matloc and not dizaine_deja_pointee(matloc):
                pointer_dizaine(matloc=matloc, nom=nom_membre,
                                equipe_id=equipe_id, paroisse_id=paroisse_id,
                                est_membre=True)
        elif jrnais:
            _cle_j = "diz_pointee_visiteur_" + date.today().isoformat()
            # v7.9.20 — le passage du visiteur est retrouvé en base : un
            # rechargement ne compte plus deux fois, et la présence du jour
            # redevient visible après le rechargement.
            if not st.session_state.get(_cle_j) and not dizaine_visiteur_pointee(jrnais):
                pointer_dizaine(jrnais=jrnais, paroisse_id=paroisse_id,
                                est_membre=False)
            st.session_state[_cle_j] = True
    except Exception:
        pass  # cause incognito : jamais de plantage pour un pointage


def _msg_dizaine_capitale(est_membre=False, matloc=None):
    """v7.9.4 — le remerciement qui suit la dizaine du jour : « Ta dizaine
    est capitale pour la chaîne — Merci pour ta fidélité! — X dizaine(s)
    ce mois — À demain! 🕊️ » (le compteur du mois est montré au membre ;
    le visiteur, lui, prie en toute simplicité)."""
    _txt = "📿 Ta dizaine est capitale pour la chaîne — Merci pour ta fidélité!"
    if est_membre and matloc:
        try:
            _mois, _fl = compteur_dizaines_mois(matloc)
            _txt += " — " + str(_mois) + " dizaine(s) ce mois"
        except Exception:
            pass
    return _txt + " — À demain! 🕊️"


# --- v7.10.0 — LA RÉCUPÉRATION DES DIZAINES PRIÉES HORS LIGNE --------------
# L'application de méditation du quotidien vit SANS internet : quand son
# fidèle la quitte, elle lui prépare un petit fichier de ses journées
# priées. Le livre « 🕯️ Un jour, une dizaine » le reçoit ici, à la même
# place que « ✕ Terminer » — et chaque journée retrouvée rejoint la
# chaîne, une seule fois, sans jamais recompter ce qui était déjà là.
_MOIS_FR_HL = {"janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5,
               "juin": 6, "juillet": 7, "aout": 8, "septembre": 9,
               "octobre": 10, "novembre": 11, "decembre": 12}


def _jour_valide_hl(_a, _m, _j):
    try:
        return date(int(_a), int(_m), int(_j)).isoformat()
    except (ValueError, TypeError):
        return None


def _jours_dans_texte_hl(_t):
    """Tire les journées (ISO) d'un texte : 2026-10-28 · 28/10/2026 ·
    28-10-2026 · « 28 octobre 2026 ». Rien qui ressemble à demain."""
    _t = unicodedata.normalize("NFKD", _t)
    _t = "".join(ch for ch in _t if not unicodedata.combining(ch))
    _trouvees = set()
    # ISO d'abord (2026-10-28, avec ou sans heure)
    for _m in re.finditer(r"\b(20[2-4]\d)-(\d{1,2})-(\d{1,2})\b", _t):
        _j = _jour_valide_hl(_m.group(1), _m.group(2), _m.group(3))
        if _j:
            _trouvees.add(_j)
    # JJ/MM/AAAA (ou JJ-MM-AAAA, JJ.MM.AAAA) — jour d'abord ; si le 2ᵉ
    # nombre dépasse 12, les deux étaient inversés
    for _m in re.finditer(r"\b(\d{1,2})[/.\-](\d{1,2})[/.\-](20[2-4]\d)\b", _t):
        _j1, _j2 = int(_m.group(1)), int(_m.group(2))
        if _j2 > 12 and _j1 <= 12:
            _j1, _j2 = _j2, _j1
        _j = _jour_valide_hl(_m.group(3), _j2, _j1)
        if _j:
            _trouvees.add(_j)
    # « 28 octobre 2026 » (et 1er mai 2026)
    for _m in re.finditer(r"\b(\d{1,2})(?:er)?\s+([a-zûé]+)\s+(20[2-4]\d)\b",
                          _t, re.IGNORECASE):
        _mois = _MOIS_FR_HL.get(_m.group(2).lower())
        _j = _jour_valide_hl(_m.group(3), _mois, _m.group(1)) if _mois else None
        if _j:
            _trouvees.add(_j)
    return _trouvees


def _lire_jours_dans_fichier(brut):
    """Le fichier de l'application hors ligne → liste de journées ISO,
    triées, sans doublon. JSON (liste de dates ou d'objets avec un champ
    date/jour) comme texte simple (une journée par ligne, séparateurs
    ; , ou tabulation). Tolérant : seules les vraies journées entrent."""
    if not brut:
        return []
    try:
        _t = brut.decode("utf-8", errors="ignore")
    except Exception:
        return []
    if not _t.strip():
        return []
    _extraits = []
    try:
        _j = json.loads(_t)
        if isinstance(_j, dict):
            _liste = None
            for _k, _v in _j.items():
                if isinstance(_v, list):
                    _kl = _k.lower()
                    if _liste is None or any(x in _kl for x in (
                            "date", "jour", "dizaine", "medit", "priere",
                            "histo", "liste", "data")):
                        _liste = _v
                        if any(x in _kl for x in ("date", "jour", "dizaine")):
                            break
            _j = _liste or []
        if isinstance(_j, list):
            for _el in _j:
                if isinstance(_el, str):
                    _extraits.append(_el)
                elif isinstance(_el, dict):
                    _v = None
                    for _k in ("date", "jour", "date_priere", "le", "when",
                               "day", "date_meditation", "timestamp"):
                        if _k in _el and _el.get(_k):
                            _v = str(_el[_k])
                            break
                    if _v:
                        _extraits.append(_v)
    except Exception:
        _extraits = _t.splitlines()
    _jours = set()
    for _el in _extraits:
        _jours |= _jours_dans_texte_hl(str(_el))
    _auj = date.today().isoformat()
    return sorted(j for j in _jours if j <= _auj)


_RECUP_HORS_LIGNE_ACTIVEE = True   # v7.13.12 — la porte rouvre (le mot du fidèle)


def _recuperer_dizaines_hors_ligne(est_membre=False, matloc=None,
                                   nom_membre=None, equipe_id=None,
                                   paroisse_id=None, jrnais=None):
    """📥 La porte de la récupération — ouverte en fin de livre, à côté du
    pointage du jour, pour le membre comme pour le visiteur. La
    récupération ne recompte jamais une journée déjà dans la chaîne.
    v7.13.0 — l'expander passe en VEILLEUSE pour l'instant (demande) :
    repasser _RECUP_HORS_LIGNE_ACTIVEE à True pour le rouvrir."""
    if not _RECUP_HORS_LIGNE_ACTIVEE:
        return
    with st.expander("📿 Tu as prié hors ligne ? Remets tes journées dans la chaîne"):
        st.caption("Choisis le fichier que ton application de méditation t'a "
                   "préparé (bouton Partager / Exporter). Chaque journée "
                   "retrouvée rejoint ta chaîne — une seule fois, même si tu "
                   "repasses le même fichier.")
        _fichier = st.file_uploader("Fichier de ton application",
                                    type=None,
                                    key="pdr_hl_fichier")
        if _fichier is None:
            return
        _jours = _lire_jours_dans_fichier(_fichier.getvalue())
        if not _jours:
            st.warning("Aucune journée reconnaissable dans ce fichier — "
                       "vérifie qu'il vient bien de ton application de "
                       "méditation, ou demande le fichier d'un autre jour.")
            return
        _derniers = ", ".join(_jours[-10:])
        st.info("🕯️ **" + str(len(_jours)) + "** journée(s) priée(s) retrouvée(s)"
                + (" — les dernières : " + _derniers if len(_jours) <= 10
                   else " — les 10 dernières : " + _derniers))
        if st.button("✅ Les remettre dans ma chaîne", key="pdr_hl_ok",
                     type="primary", width="stretch"):
            _aj, _dj, _ig = importer_dizaines_hors_ligne(
                matloc=matloc, nom=nom_membre, jrnais=jrnais,
                equipe_id=equipe_id, paroisse_id=paroisse_id,
                est_membre=est_membre, jours=_jours)
            _msgs = []
            if _aj:
                _msgs.append("📿 " + str(_aj) + " journée(s) rejointe(s) ta "
                             "chaîne de prière — Merci Sainte Mère pour ta "
                             "fidélité ! 🕊️")
            if _dj:
                _msgs.append("🌿 " + str(_dj) + " journée(s) y figuraient "
                             "déjà — rien n'a été recompté.")
            if _ig:
                _msgs.append("🧹 " + str(_ig) + " ligne(s) laissée(s) de côté "
                             "(dates à venir ou non reconnues).")
            if _aj:
                st.success("  ".join(_msgs))
            else:
                st.info(" ".join(_msgs) or "Rien à ajouter pour le moment.")


def _rendre_page_pointage(est_membre=False, matloc=None, nom_membre=None,
                          equipe_id=None, paroisse_id=None, jrnais=None,
                          idx_merci=None):
    """v7.13.1 — LA DERNIÈRE PAGE DE CONTENU DU LIVRE, au mot près de la
    demande (sous le parchemin jaune du Gloria) :
    « 📿 La chaîne compte sur Toi » seulement — la présence du jour et la
    gratitude envers La Vierge Marie pour l'écoute, avec le bouton
    « ✅ Merci Sainte Mère pour ton aide de ce jour ! ». Le clic (comme
    « ✕ Terminer ») ouvre la NOUVELLE dernière page, celle du remerciement.
    (Héritière du pointage v7.9.2/7.9.4 : membre pointé par MatLoc, visiteur
    en passant discret, jamais deux fois par jour.)"""
    st.markdown('<div style="margin:14px 6px 0 6px; background:linear-gradient(135deg,#E8EAF6 0%,#F3E5F5 100%);'
                ' border:1px solid #C5CAE9; border-radius:12px; padding:14px 16px;">'
                '<div style="color:#1A237E; font-weight:bold; font-size:1rem;">📿 La chaîne compte sur Toi</div>'
                '<div style="color:#3949AB; font-size:0.88rem; margin-top:4px;">'
                'Marque ta présence du jour et ta gratitude envers La Vierge Marie '
                'pour l\'écoute</div></div>',
                unsafe_allow_html=True)
    if est_membre:
        if dizaine_deja_pointee(matloc):
            st.info("✅ Ta présence du jour est déjà marquée — À demain! 🕊️")
            if st.button("✕ Terminer", key="diz_pointage_m_fermer",
                         width="stretch"):
                st.session_state["flash_success"] = "📿 À demain! 🕊️"
                st.session_state["diz_ouvert"] = False
                st.session_state["diz_page"] = 0
                st.rerun()
        else:
            # v7.13.3 — LE BOUTON EST UN VRAI BOUTON : la consigne dit ce
            # qu'il fait — marquer la présence du jour et ouvrir la page
            # du remerciement. Fini la double perception.
            st.markdown('<div style="text-align:center; color:#e8eaf6;'
                        ' font-size:0.85rem; margin:0 4px 6px 4px;">'
                        '👆 Touche ce bouton pour marquer ta présence du'
                        ' jour — la page du remerciement s\u2019ouvrira'
                        ' ensuite.</div>', unsafe_allow_html=True)
            if st.button("✅ Merci Sainte Mère de Dieu pour ton aide de ce jour !",
                         key="diz_pointage_m", width="stretch", type="primary"):
                _st, _msg = pointer_dizaine(matloc=matloc, nom=nom_membre,
                                            equipe_id=equipe_id, paroisse_id=paroisse_id,
                                            est_membre=True)
                if _st == "ok" and idx_merci is not None:
                    st.session_state["diz_page"] = idx_merci
                    st.rerun()
                st.warning(_msg)
    else:
        _cle_j = "diz_pointee_visiteur_" + date.today().isoformat()
        # v7.9.20 — la présence du visiteur est retrouvée en base (par son
        # jour de naissance) : après un rechargement, le remerciement
        # revient au lieu de re-proposer le bouton (et de compter deux fois).
        _deja_v = bool(st.session_state.get(_cle_j))
        if not _deja_v and jrnais:
            _deja_v = bool(dizaine_visiteur_pointee(jrnais))
        if _deja_v:
            st.info("✅ Ta présence du jour est déjà marquée — À demain! 🕊️")
            if st.button("✕ Terminer", key="diz_pointage_v_fermer",
                         width="stretch"):
                st.session_state["flash_success"] = "📿 À demain! 🕊️"
                st.session_state["diz_ouvert"] = False
                st.session_state["diz_page"] = 0
                st.rerun()
        else:
            st.markdown('<div style="text-align:center; color:#e8eaf6;'
                        ' font-size:0.85rem; margin:0 4px 6px 4px;">'
                        '👆 Touche ce bouton pour marquer ta présence du'
                        ' jour — la page du remerciement s\u2019ouvrira'
                        ' ensuite.</div>', unsafe_allow_html=True)
            if st.button("✅ Merci Sainte Mère de Dieu pour ton aide de ce jour !",
                         key="diz_pointage_v", width="stretch", type="primary"):
                _st, _msg = pointer_dizaine(jrnais=jrnais, paroisse_id=paroisse_id,
                                            est_membre=False)
                if _st != "erreur":
                    st.session_state[_cle_j] = True
                    if idx_merci is not None:
                        st.session_state["diz_page"] = idx_merci
                    st.rerun()
                st.warning(_msg)

    # v7.13.12 — la porte de la récupération rouvre (le mot demandé) :
    # ICI, à côté du pointage du jour, comme à la v7.13.0 — le fichier de
    # fidélité de MA DIZAINE rejoint la chaîne, chaque journée une seule
    # fois, jamais recomptée.
    _recuperer_dizaines_hors_ligne(est_membre=est_membre, matloc=matloc,
                                   nom_membre=nom_membre, equipe_id=equipe_id,
                                   paroisse_id=paroisse_id, jrnais=jrnais)


def _rendre_page_merci(est_membre=False, matloc=None):
    """v7.13.0 — LA NOUVELLE DERNIÈRE PAGE DU LIVRE : elle s'affiche quand
    le bouton « ✅ Merci Sainte Mère pour ton aide de ce jour ! » a été
    touché (comme « ✕ Terminer »). Elle porte tout ce qui suit :
    « 📿 Ta dizaine est capitale pour la chaîne — Merci pour ta fidélité! —
    N dizaine(s) ce mois — À demain! 🕊️ » — sauf les textes de la prière ;
    l'expander de la récupération passe en veilleuse pour l'instant."""
    _msg = _msg_dizaine_capitale(est_membre=est_membre, matloc=matloc)
    st.markdown(
        '<div style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
        ' border:2px solid #FFD700; border-radius:15px; padding:30px 20px;'
        ' text-align:center; margin:14px 6px;">'
        '<div style="font-size:2.4rem; line-height:1;">📿</div>'
        '<div style="color:#FFD700; font-size:1.12rem; font-weight:bold;'
        ' margin-top:12px; line-height:1.65;">' + html.escape(_msg) + '</div>'
        '</div>',
        unsafe_allow_html=True)


# ─── v7.24.1 — LE LIVRET INCRUSTÉ (trois gestes, zéro adresse demandée) ──
# Chez l'hébergeur, le sas du nuage retient les adresses /app/static/…
# (redirection vers sa page de connexion — les « boucles indéfinies »).
# Le remède : le livret ne voyage plus par une adresse — l'application
# le lit sur son propre disque et l'incruste dans la page du fil.
# v7.24.2 — la lecture devient blindée : réparation du double-encodage
# puis contrôle des organes vitaux avant l'incrustation.

_MOJIBAKE_SIGNE = "Ã"
# Les paires caractéristiques du double-encodage (« é » lu comme « Ã© »…) :
# leur nombre dans une page saine est nul ou négligeable.
_MOJIBAKE_PAIRES = ("Ã©", "Ã¨", "Ã¢", "Ã‰", "Ã§", "Ã»", "Ã´", "Ã®",
                    "Â·", "Â©", "â€")


def _reparer_double_encodage(txt):
    """Répare une page à double-encodage (v7.24.2).

    Le mal : le fichier a traversé un outil qui a lu ses octets UTF-8 comme
    du CP1252 puis resauvé le résultat en UTF-8 — « é » est devenu « Ã© »,
    « — » est devenu « â€" », et le JS portant un nom accentué mourait
    d'un SyntaxError. Le remède : reboucher chaque caractère CP1252 vers
    son octet d'origine, puis relire ces octets comme de l'UTF-8.

    Rend (page_réparée, booléen « réparée »). Si la page est saine (aucun
    signe du mal) ou si la réparation n'améliore rien, elle rend la page
    à l'identique et False — on ne touche jamais à une page saine."""
    _signes = sum(txt.count(_p) for _p in _MOJIBAKE_PAIRES)
    if txt.count(_MOJIBAKE_SIGNE) < 5 or _signes < 5:
        return txt, False
    try:
        _reparee = txt.encode("cp1252", errors="replace").decode(
            "utf-8", errors="replace")
    except Exception:
        return txt, False
    _signes_apres = sum(_reparee.count(_p) for _p in _MOJIBAKE_PAIRES)
    if _signes_apres < _signes:
        return _reparee, True
    return txt, False


def _page_livret_valide(txt):
    """La page du livret peut-elle vivre ? (v7.24.2)

    Trois organes vitaux : ses données (const MYSTERES), sa fin
    (</html>) et son pré-réglage incorporé (le script du livret lit
    __PREGEL_LIVRET__ — une page d'avant v7.24.1 l'ignorerait et resterait
    en accueil autonome dans l'incrustation). Un fichier versé amputé
    (transfert tronqué) ou trop vieux rend False : l'appelant laisse le
    livre intérieur prendre le relais — jamais de coquillage vide."""
    return ("const MYSTERES" in txt
            and "</html>" in txt
            and "__PREGEL_LIVRET__" in txt)


def _chemin_livret_hors_ligne():
    """Le chemin du livret sur le disque (v7.24.1).

    Trois portes, la première qui s'ouvre gagne :
      1. à côté du script principal (app.py) — le dépôt de l'hébergeur
         (racine) comme le kit lancé dans son dossier ;
      2. depuis le dossier courant ;
      3. à côté de CE fichier (views/…) — le paquet.
    Rend None si aucune porte ne s'ouvre : le livre intérieur prend alors
    le relais — jamais de page vide, jamais de boucle."""
    _candidats = []
    try:
        _principal = sys.modules.get("__main__")
        _fichier = getattr(_principal, "__file__", None)
        if _fichier:
            _candidats.append(os.path.join(
                os.path.dirname(os.path.abspath(_fichier)),
                "static", "livret_dizaine.html"))
    except Exception:
        pass
    _candidats.append(os.path.join(
        os.getcwd(), "static", "livret_dizaine.html"))
    try:
        _candidats.append(os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "static", "livret_dizaine.html"))
    except Exception:
        pass
    for _chemin in _candidats:
        try:
            if os.path.isfile(_chemin):
                return _chemin
        except Exception:
            pass
    return None


def _livret_html_embarque(num, matloc=None, jrnais=None, chaine=None):
    """La page du livret, lue sur le disque, réparée et pré-réglée (v7.24.2).

    Le pré-réglage (numéro de méditation, mode embarqué, matloc du membre
    ou jrnais du visiteur) est déposé dans window.__PREGEL_LIVRET__, juste
    après <body> : la page du livret le lit AVANT son propre script —
    l'adresse n'a plus rien à porter. Rend None si la page manque au
    disque OU si elle reste blessée après réparation (versement amputé,
    page trop vieille) : le livre intérieur prend alors le relais —
    jamais de coquillage vide à l'écran.
    v7.25.3 — `chaine` porte les lignes vivantes de la chaîne de prière
    (_ligne_chaine, principale + surplus) : déposées elles aussi dans le
    pré-réglage (JSON ASCII pur), elles remplacent dans le livret la
    dernière intention statique de chaque mystère — la ligne « Intention
    du prochain dans la chaine de prière » devient liée à la ⛓️ Chaîne de
    la dernière séance / 🙏 Vos intentions à une équipe / 📌 Suivi et
    Agenda, comme le demande la maison. None (pocket hors ligne) laisse
    la ligne statique : personne n'invente une intention sans la base."""
    _chemin = _chemin_livret_hors_ligne()
    if not _chemin:
        return None
    try:
        with open(_chemin, "r", encoding="utf-8") as _f:
            _src = _f.read()
    except Exception:
        return None
    # v7.24.2 — LA RÉPARATION AVANT TOUT : si le versement chez l'hébergeur
    # a double-encodé la page (« DiocÃ¨se », « carrÃ©s » → SyntaxError JS),
    # elle est rebouchée ICI, à la lecture — le livre s'affiche propre même
    # si le fichier blessé dort toujours chez l'hébergeur.
    _src, _reparee = _reparer_double_encodage(_src)
    if _reparee:
        try:
            logger.info("livret_dizaine.html : double-encodage réparé "
                        "à la lecture (%s)", _chemin)
        except Exception:
            pass
    # v7.24.2 — LE CONTRÔLE DES ORGANES VITAUX : données présentes, page
    # entière, pré-réglage compris par la page. Une page blessée au point
    # de ne pas vivre (fichier tronqué, page trop vieille) n'est PAS
    # incrustée : None → le livre intérieur prend le relais.
    if not _page_livret_valide(_src):
        try:
            logger.warning("livret_dizaine.html : page impropre à "
                           "l'incrustation (%s) — livre intérieur",
                           _chemin)
        except Exception:
            pass
        return None
    _pregel = {"num": int(num), "embarque": 1}
    if matloc:
        _pregel["matloc"] = str(matloc)
    elif jrnais:
        try:
            _pregel["jrnais"] = int(jrnais)
        except (TypeError, ValueError):
            pass
    # v7.27.4 — LA CLÉ DE L'ESPACE DANS LE PRÉ-RÉGLAGE : quand le livret
    # vit dans l'espace personnel du visiteur (?vis=… porté par l'adresse),
    # la clé voyage avec le pont — « 🔗 Remettre mes journées dans la
    # chaîne » ramène devant SON espace, jamais sur le fil sans sa clé.
    try:
        _vis_ctx = st.query_params.get("vis")
        if isinstance(_vis_ctx, list):
            _vis_ctx = _vis_ctx[0] if _vis_ctx else None
        if _vis_ctx:
            _pregel["vis"] = str(_vis_ctx).strip()
    except Exception:
        pass
    if chaine:
        # v7.25.3 — LES LIGNES VIVANTES DE LA CHAÎNE (l'observation 02) :
        # la dernière intention de chaque mystère reçoit la ligne tirée
        # dans la réserve — la même que la page du Rosaire affiche. JSON
        # ASCII pur (\u00e9…) : aucun accent dans le code injecté — la
        # leçon du 9 décembre tient toujours.
        try:
            _pregel["chaine"] = json.dumps(
                [str(_l).strip() for _l in str(chaine).split("\n")
                 if str(_l).strip()],
                ensure_ascii=True)
        except Exception:
            pass
    _injection = ('<script>window.__PREGEL_LIVRET__ = '
                  + json.dumps(_pregel, ensure_ascii=True) + ';</script>')
    if re.search(r"<body[^>]*>", _src):
        # Le remplacement passe par une fonction : aucune interprétation
        # des barres obliques du pré-réglage (matloc quelconque).
        _src = re.sub(r"<body([^>]*)>",
                      lambda _m: _m.group(0) + _injection, _src, count=1)
    else:
        _src = _injection + _src
    return _src


def _livret_iframe(_html):
    """Incruste la page du livret dans celle du fil (v7.24.1).

    st.iframe (Streamlit 1.66+) pose une iframe de même origine dont le
    cadre se taille au contenu (height="content") — JavaScript et accès
    à la page exprès promis par l'API : le livret tourne son moteur, se
    taille son cadre et pose son pont. Rend True quand le rendu est
    parti ; False sinon (l'appelant prend le repli vétuste)."""
    _st_iframe = getattr(st, "iframe", None)
    if _st_iframe is None:
        return False
    try:
        _st_iframe(_html, height="content",
                   alt="Le livret de la dizaine")
        return True
    except Exception:
        return False


def _render_dizaine_du_jour(numero_meditation=None, est_membre=False, matloc=None,
                            nom_membre=None, equipe_id=None, paroisse_id=None):
    """La dizaine du jour — UNIQUEMENT sur l'Accueil. Livre = page autonome."""
    # v7.9.6 — « J'ai honoré mon engagement de ce jour » REFERME LA CARTE
    # ENTIÈRE, comme « 📌 Marquer comme lue » referme la sienne : bannière
    # « 📿 Ta dizaine du jour », bouton « 📿 Égrener la dizaine » et le
    # bouton lui-même s'effacent jusqu'à demain. Le livre déjà ouvert
    # reste prioritaire (on ne ferme pas une lecture en cours).
    # v7.9.17 — le masquage SURVIT AU RECHARGEMENT : le clic pose aussi un
    # cookie d'un jour dans le navigateur (« engagement honoré aujourd'hui »)
    # — la session seule est vidée à chaque F5/actualisation. La pose se fait
    # ICI, à chaque passage tant que la session le porte (idempotent) ; le
    # cookie est lu avant tout affichage. Si le navigateur refuse les
    # cookies, le comportement redevient celui d'avant (carte revenue au
    # rechargement) : aucun blocage, aucun message.
    # v7.9.20 — la mémoire tient DÉSORMAIS EN BASE (clé du lecteur) : elle
    # survit au rechargement même quand le navigateur refuse les cookies
    # (consultation depuis une page extérieure) — même tenue, même promesse.
    _jour_eng = date.today().isoformat()
    _cle_lecteur = _cle_lecteur_pdr()
    _eng_session = bool(st.session_state.get("engagement_honore_" + _jour_eng))
    if _eng_session:
        _poser_cookie_pdr("pdr_engagement", _jour_eng)
        marquer_carte_vue(_cle_lecteur, "dizaine_engagement")
    if (not st.session_state.get("diz_ouvert")
            and (_eng_session or _lire_cookie_pdr("pdr_engagement") == _jour_eng
                 or carte_deja_vue(_cle_lecteur, "dizaine_engagement"))):
        # v7.24.0 — le focus ne laisse pas une page vide derrière lui : la
        # carte refermée renvoie le fidèle à son fil de l'actualité.
        st.session_state.pop("diz_focus", None)
        return

    st.markdown("---")

    st.session_state.pop("nettoyage_diz", None)
    st.session_state.pop("diz_saisie", None)

    num = None
    if est_membre:
        try:
            num = int(numero_meditation) if numero_meditation else None
        except (ValueError, TypeError):
            num = None
        if not num or not (1 <= num <= 20):
            st.info("📿 Votre numéro de méditation (1-20) n’est pas encore renseigné. "
                    "Demandez-le à votre responsable d’équipe pour recevoir votre dizaine du jour.")
            return
    else:
        if st.session_state.get("diz_ouvert"):
            jrnais = st.session_state.get("diz_jrnais", 0)
            if not jrnais:
                st.session_state["diz_ouvert"] = False
                return
            num = jrnais - 20 if jrnais > 20 else jrnais
        elif "diz_jrnais" in st.session_state:
            # v7.25.0 — LA PAGE QUI SUIT LA VALIDATION (la suggestion 01
            # renouvelée) : le badge « 🕯️ Un jour, une dizaine » et sa
            # saisie ne reviennent PLUS une fois le jour connu — la page
            # porte l'entête, le pack « 📿 Ta dizaine du jour », le bouton
            # « ← Retour au fil de l'actualité » et le pied de page, rien
            # d'autre. Le fil du lendemain (nouvelle session) retrouve la
            # saisie ; le jour connu parle assez tout seul.
            jrnais = st.session_state["diz_jrnais"]
            # v7.12.0 — le jour de naissance dévoilé alimente l'abonnement
            # push de CE téléphone (chaque rendu le confirme, idempotent).
            try:
                push_abonnement_note_jrnais(_cle_lecteur_pdr(), jrnais)
            except Exception:
                pass
            num = jrnais - 20 if jrnais > 20 else jrnais
        else:
            st.markdown('<div style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
                        ' padding:16px; border-radius:15px; text-align:center; margin:0 10px 6px 10px;'
                        ' border:2px solid #FFD700;">'
                        '<div class="dpl-titre-g" style="font-size:clamp(1.05rem, 4.5vw, 1.2rem);">'
                        '🕯️ Un jour, une dizaine</div>'
                        '<div style="color:#ffffff; font-size:0.85rem; margin-top:4px;">'
                        'Entrez dans la zone en blanc ci-bas votre jour de naissance (1 - 31), Cliquez ✅, puis sur  "📿 Égrener la dizaine"  et rejoignez la chaîne de prière universelle</div></div>',
                        unsafe_allow_html=True)

            _, c_saisie, c_btn, _ = st.columns([0.07, 4.5, 1.2, 0.07],
                                               gap="small", vertical_alignment="bottom")
            with c_saisie:
                saisie = st.number_input("Jour de naissance",
                                         min_value=1, max_value=31, value=None, step=1,
                                         label_visibility="collapsed", key="diz_jour")
            with c_btn:
                if st.button("✅", key="diz_valider", width="stretch", type="primary",
                             help="Valider votre jour de naissance"):
                    if saisie is not None and 1 <= int(saisie) <= 31:
                        st.session_state["diz_jrnais"] = int(saisie)
                        st.session_state.pop("diz_erreur", None)
                        # v7.24.0 — LA PAGE RESSERRÉE (la suggestion 01 de la
                        # maison) : la validation dépose le fidèle devant SON
                        # registre — l'entête, le pack « 📿 Ta dizaine du
                        # jour », le pied de page. Rien d'autre. Le fil de
                        # l'actualité l'attend derrière « ← Retour au fil ».
                        st.session_state["diz_focus"] = True
                        st.rerun()
                    else:
                        st.session_state["diz_erreur"] = "Entrez d'abord votre jour de naissance (chiffre entre 1 et 31)."
            if st.session_state.get("diz_erreur"):
                st.warning(st.session_state.pop("diz_erreur"))

            if "diz_jrnais" not in st.session_state:
                return
            jrnais = st.session_state["diz_jrnais"]
            # v7.12.0 — le jour de naissance dévoilé alimente l'abonnement
            # push de CE téléphone : les rondes sauront s'il a déjà prié.
            try:
                push_abonnement_note_jrnais(_cle_lecteur_pdr(), jrnais)
            except Exception:
                pass
            num = jrnais - 20 if jrnais > 20 else jrnais

    mysteres_jour = get_mysteres_du_jour(num)
    if not mysteres_jour:
        return

    # v7.9.0/7.9.1 — l'intention du prochain (chaîne de prière universelle) est
    # tirée UNE fois pour tout le livre ; pour le visiteur, son jour de
    # naissance écarte ses PROPRES intentions du tirage (personne ne prie
    # la sienne) et son N° méd. désigne l'intention de SON prochain, stable
    # sur la fenêtre de 20 jours. v7.10.1 — RÈGLE D'OR POUR LE MEMBRE AUSSI :
    # sa fiche (jour de naissance ET nom) écarte ses propres intentions du
    # tirage comme du surplus — une intention notée à son nom dans la
    # chaîne de séance ne lui revient plus. La ligne suit le modèle
    # « intercède pour {qui} : … ».
    _chaine = _ligne_chaine(
        st.session_state.get("diz_jrnais") if not est_membre else None,
        matloc=matloc if est_membre else None)

    if st.session_state.get("diz_num") != num:
        st.session_state["diz_num"] = num
        st.session_state["diz_ouvert"] = False
        st.session_state["diz_page"] = 0

    # ---------- COUVERTURE ----------
    if not st.session_state.get("diz_ouvert"):
        pastilles = "".join(
            f'<div style="width:52px; height:52px; border-radius:50%; background:#FFD700;'
            f' color:#1A237E; font-weight:bold; font-size:1.2rem; display:flex;'
            f' align-items:center; justify-content:center;">{m["id"]:02d}</div>'
            for m in mysteres_jour)
        titres = " • ".join((m.get("titre") or "").title() for m in mysteres_jour)
        _bann_chaine = (
            '<div style="display:inline-block; margin-top:12px; background:rgba(255,215,0,0.14);'
            ' border:1px solid #FFD700; border-radius:20px; padding:5px 16px; max-width:94%;'
            ' color:#FFD000; font-size:0.8rem; line-height:1.6;">🕯️ Au cœur de votre dizaine :'
            ' l\u2019intention du prochain, à porter pendant 20 jours (20 mystères)'
            ' — LA CHAÎNE DE PRIÈRE UNIVERSELLE</div>')
        st.markdown(
            f'<div style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
            f' padding:24px; border-radius:15px; text-align:center; margin:10px;'
            f' border:2px solid #FFD700;">'
            f'<div style="color:#FFD700; font-size:1.3rem; font-weight:bold;">📿 Ta dizaine du jour</div>'
            f'<div style="display:flex; justify-content:center; gap:10px; margin:18px 0;">{pastilles}</div>'
            f'<div style="color:#ffffff; font-size:1rem;">{html.escape(titres)}</div>'
            f'{_bann_chaine}'
            f'<div style="color:#9fa6d8; font-size:0.85rem; margin-top:8px;">'
            f'N° méd. {num} — {date.today().strftime("%d/%m/%Y")} · {_VERSION_APPLI}</div>'
            f'</div>', unsafe_allow_html=True)
        _scroll_top("cov")
        if st.button("📿 Égrener la dizaine", key="diz_commencer", width="stretch", type="primary"):
            st.session_state["diz_ouvert"] = True
            st.session_state["diz_page"] = 0
            # v7.24.0 — LE LIVRET HORS-LIGNE VIT ICI (la suggestion 02 de la
            # maison) : le clic « Égrener » ouvre le livret embarqué — la
            # page autonome qui prie sans la base lointaine — dans le même
            # onglet, entre l'entête et le pied de page.
            st.session_state["diz_livret"] = True
            st.session_state.pop("flt_ouvert", None)  # v7.8 : un seul livre ouvert à la fois
            st.rerun()
        # v7.9.4 — AU RETOUR DE LA MÉDITATION : « J'ai honoré mon engagement
        # de ce jour » s'affiche juste après « 📿 Égrener la dizaine ».
        # v7.9.6 — un clic REFERME LA CARTE ENTIÈRE (bannière + « 📿 Égrener
        # la dizaine » + le bouton) jusqu'à demain, exactement comme
        # « 📌 Marquer comme lue » — la garde en tête de fonction s'en charge
        # au rendu suivant (aucun commentaire affiché).
        # v7.9.20 — le bouton REVIENT AUSSI APRÈS UN RECHARGEMENT pour le
        # visiteur : sa présence du jour est retrouvée en base (par son jour
        # de naissance), au lieu de vivre dans la seule session — et un
        # passage ne compte plus deux fois.
        _cle_eng = "engagement_honore_" + date.today().isoformat()
        if not st.session_state.get(_cle_eng):
            _fait_auj = False
            if est_membre:
                _fait_auj = bool(dizaine_deja_pointee(matloc))
            else:
                _fait_auj = bool(st.session_state.get(
                    "diz_pointee_visiteur_" + date.today().isoformat()))
                if not _fait_auj and st.session_state.get("diz_jrnais"):
                    _fait_auj = bool(dizaine_visiteur_pointee(
                        st.session_state.get("diz_jrnais")))
            if _fait_auj:
                if st.button("J'ai honoré mon engagement de ce jour",
                             key="diz_engagement", width="stretch"):
                    st.session_state[_cle_eng] = True
                    marquer_carte_vue(_cle_lecteur, "dizaine_engagement")
                    # v7.24.0 — l'engagement honoré referme le focus avec la
                    # carte : le fil de l'actualité revient aussitôt.
                    st.session_state.pop("diz_focus", None)
                    st.rerun()
        # v7.24.0 — « ← Retour au fil de l'actualité » (la suggestion 01) :
        # la page resserrée se referme et le fil retrouve tout son monde.
        if st.session_state.get("diz_focus"):
            if st.button("← Retour au fil de l'actualité", key="diz_retour_fil",
                         width="stretch"):
                st.session_state.pop("diz_focus", None)
                st.rerun()
        return

    # ---------- LE LIVRET HORS-LIGNE EMBARQUÉ (v7.24.1, suggestion 02) ----------
    # La demande de la maison : « ce qui se passe après le clic sur
    # 📿 Ta dizaine du jour » — la page qui s'affiche se présente ainsi :
    # l'entête, le livret hors-ligne et le pied de page, DANS LE MÊME
    # ONGLET du fil de l'actualité.
    # v7.24.1 — L'INCRUSTATION : chez l'hébergeur, le sas du nuage retenait
    # l'adresse /app/static/livret_dizaine.html (redirection vers sa page
    # de connexion — les « boucles indéfinies » observées le 9 décembre).
    # Le livret ne demande PLUS son adresse : l'application lit SA page
    # (static/livret_dizaine.html) sur son propre disque, dépose le
    # pré-réglage dans window.__PREGEL_LIVRET__ et l'incruste dans la page
    # même du fil (st.iframe, même origine, cadre taillé au contenu). La
    # mémoire du téléphone (localStorage) et le pont (?pont_jours=…)
    # restent au même endroit ; le livre intérieur prend le relais si la
    # page manque au disque — jamais de cadre qui tourne dans le vide.
    if st.session_state.get("diz_livret"):
        _html = _livret_html_embarque(
            num,
            matloc=(matloc if est_membre else None),
            jrnais=(st.session_state.get("diz_jrnais") if not est_membre else None),
            chaine=_chaine)
        if _html:
            if not _livret_iframe(_html):
                _comp_html(_html, height=1200)
            # v7.25.0 — LA PAGE DU LIVRET (la suggestion 02 renouvelée) :
            # l'entête du site, le livret, le pied de page — ni badge,
            # ni « 📿 Égrener la dizaine » (le livret ouvre directement ses
            # pages, sa couverture se tait en embarqué), ni « ✖ Fermer le
            # livre » (retiré dès l'affichage, demandé par la maison).
            # v7.25.2 — LA PAGE SANS AUCUNE PORTE (la demande de la maison) :
            # « ← Retour au fil de l'actualité » quitte la page du livret —
            # « l'idée est d'accentuer la concentration du priant et de ne
            # pas tenter le Diable ». L'entête, le livret, le pied de page,
            # rien d'autre : pendant la méditation, plus rien ne ramène au
            # fil. Le fil de l'actualité attend derrière le geste de retour
            # du navigateur — ou derrière un rafraîchissement de la page,
            # qui repart alors propre, le livre refermé.
            return
        # v7.24.1 — la page du livret manque au disque (versement incomplet
        # chez l'hébergeur) : le livre intérieur prend le relais, la page
        # ne reste jamais vide et rien ne tourne dans le vide.
        st.session_state.pop("diz_livret", None)
        st.caption("📴 La page du livret est introuvable chez l'hébergeur — "
                   "le livre intérieur prend le relais.")

    # ---------- LE LIVRE (l'ancien, gardé en secours — une session ouverte
    # avant la mise à jour finit sa lecture sans surprise) ----------
    pages = []
    for m in mysteres_jour:
        if m["id"] == 1:
            pages.append({"t": "intro1"})
            pages.append({"t": "intro2"})
            pages.append({"t": "intro3"})
        pages.append({"t": "contenu", "m": m})
        pages.append({"t": "intentions", "m": m})
        pages.append({"t": "notrepere", "m": m})
        for g in range(1, 11):
            pages.append({"t": "grain", "m": m, "g": g})
        pages.append({"t": "gloria", "m": m})
        if m["id"] == 20:
            pages.append({"t": "outro"})
    # v7.13.1 — LA DERNIÈRE PAGE AJOUTÉE : le remerciement. Le pointage,
    # lui, vit désormais SUR la dernière page de contenu — le parchemin
    # jaune du Gloria (ou de la Salve Regina le jour du N° 20) — juste
    # sous « 📿 La chaîne compte sur Toi ».
    pages.append({"t": "merci"})

    if "diz_page" not in st.session_state or st.session_state["diz_page"] >= len(pages):
        st.session_state["diz_page"] = 0
    idx = st.session_state["diz_page"]
    page = pages[idx]

    m = page.get("m")
    couleur = COULEURS_TYPES.get((m.get("type") or "").lower(), "#9E9E9E") if m else "#1A237E"

    if page["t"] in ("intro1", "intro2", "intro3"):
        texte = {"intro1": DIZ_INTRO1, "intro2": DIZ_INTRO2, "intro3": DIZ_INTRO3}[page["t"]]
        if "[R]" in texte:
            html_page = _rendre_intro_eyquem("INTRODUCTION")
        else:
            html_page = (
                f'<div style="background:#FFF9C4; border-radius:12px; padding:18px; margin:6px;">'
                f'<div style="color:#1A237E; font-weight:bold; font-size:1.05rem; border-bottom:2px solid #1A237E; padding-bottom:6px; margin-bottom:10px;">INTRODUCTION</div>'
                f'{_diz_txt(texte, "#1a1a1a")}</div>')

    elif page["t"] == "outro":
        html_page = (
            f'<div style="background:#FFF9C4; border-radius:12px; padding:18px; margin:6px;">'
            f'<div style="color:#1A237E; font-weight:bold; font-size:1.05rem; border-bottom:2px solid #1A237E; padding-bottom:6px; margin-bottom:10px;">FIN DU ROSAIRE</div>'
            f'{_diz_txt(DIZ_OUTRO, "#1a1a1a")}</div>')

    elif page["t"] == "merci":
        html_page = ""  # v7.13.1 — rendu interactif juste après la page

    else:
        tete = (
            f'<div style="background:{couleur}; border-radius:12px 12px 0 0; padding:12px 16px; margin:6px 6px 0 6px;">'
            f'<div style="color:#ffffff; font-weight:bold; font-size:1.05rem;">{m.get("id", "?")} — {html.escape(m.get("titre") or "")}</div>'
            f'<div style="color:#ffffff; font-size:0.85rem;">📖 {html.escape(m.get("reference") or "")}</div></div>'
            f'<div style="background:#FFF9C4; border-radius:0 0 12px 12px; padding:18px; margin:0 6px 6px 6px;">')

        if page["t"] == "contenu":
            corps = (_diz_txt("PASSAGE", couleur, "1rem", gras=True)
                     + _diz_txt(m.get("passage") or "", "#1a1a1a")
                     + _diz_txt("MÉDITATION", couleur, "1rem", gras=True)
                     + _diz_txt(m.get("meditation") or "", "#1a1a1a"))
            t_actif = get_theme_actif()
            if t_actif:
                lien_txt = get_lien_mystere(t_actif[2], m.get("id", 0))
                if lien_txt:
                    corps += ('<div class="cp-accent" style="--c:' + couleur + ';">🔗 Lien thématique — '
                              + html.escape(t_actif[0] or "") + "</div>"
                              '<div class="cp-para">' + html.escape(lien_txt).replace("\n", "<br>") + "</div>")

        elif page["t"] == "intentions":
            intentions_html = ""
            for ligne in (m.get("intentions") or "").split("\n"):
                l = ligne.strip().lstrip("*").strip()
                if not l:
                    continue
                # v7.9.0/7.9.1 — la ligne « Intention du prochain dans la chaine de
                # prière » devient DYNAMIQUE au modèle demandé (intercède pour
                # {Prénom Nom} / cet anonyme), mise en gras pour se distinguer
                # des intentions fixes.
                if _est_intention_chaine(l):
                    intentions_html += _diz_txt(_chaine, "#1a1a1a", gras=True)
                else:
                    intentions_html += _diz_txt("🕯️ Vierge Marie, mère de Dieu, intercède : " + l, "#1a1a1a")
            fruits_html = "".join(
                _diz_txt("✨ " + ligne.strip(), "#1a1a1a")
                for ligne in (m.get("fruits") or "").split("\n") if ligne.strip())
            corps = (_diz_txt("INTENTIONS", couleur, "1rem", gras=True)
                     + intentions_html
                     + _diz_txt("FRUITS DU MYSTÈRE", couleur, "1rem", gras=True)
                     + fruits_html)

        elif page["t"] == "notrepere":
            corps = (_diz_txt("NOTRE PÈRE", couleur, "1rem", gras=True)
                     + _diz_txt("Notre Père, qui es aux cieux,\nque ton nom soit sanctifié,\nque ton règne vienne,\nque ta volonté soit faite\nsur la terre comme au ciel.\n\nDonne-nous aujourd’hui notre pain de ce jour. Pardonne-nous nos offenses, comme nous pardonnons aussi à ceux qui nous ont offensés. Et ne nous laisse pas entrer en tentation, mais délivre-nous du Mal. Amen!", "#1a1a1a"))

        elif page["t"] == "grain":
            g = page["g"]
            _cla = m.get("clausules") or []
            clausule = _cla[g - 1] if g <= len(_cla) else ""
            clausule = "" if clausule is None else str(clausule)
            carrés = "".join(
                f'<div style="width:22px; height:22px; border-radius:4px; display:flex; align-items:center;'
                f' justify-content:center; font-size:0.7rem; font-weight:bold;'
                f' background:{"#1A237E" if i <= g else "#cccccc"}; color:{"#ffffff" if i == g else "#888888"};">{i}</div>'
                for i in range(1, 11))
            corps = (
                f'<div style="display:flex; gap:5px; margin:6px 0;">{carrés}</div>'
                + _diz_txt("Je vous salue Marie, pleine de grâce,\nle Seigneur est avec vous.\nVous êtes bénie entre toutes les femmes,", "#1a1a1a")
                + _diz_txt("et Jésus, " + clausule, couleur, "1.1rem", gras=True)
                + _diz_txt("le fruit de vos entrailles, est béni.", "#1a1a1a")
                + _diz_txt("Sainte Marie, Mère de Dieu,\npriez pour nous pauvres pécheurs,\nmaintenant et à l’heure de notre mort.\nAmen!", "#1a1a1a"))

        else:  # gloria
            corps = (_diz_txt("GLORIA PATRI", couleur, "1rem", gras=True)
                     + _diz_txt("Gloria patri, et Filio, et Spiritui Sancto.\nSicut erat in principio, et nunc, et semper, et in saecula saeculorum. Amen!\n\nÔ mon Jésus, pardonne-nous nos péchés; préserve-nous du feu de l’Enfer, attire au Ciel toutes les âmes, principalement celles qui ont le plus besoin de ta miséricorde. Amen!\n\nNotre Dame du très Saint Rosaire!\nPriez pour nous!", "#1a1a1a"))

        html_page = tete + corps + '</div>'

    if page["t"] == "merci":
        # v7.13.1 — la page du remerciement (interactive — pas de feuilletage).
        _rendre_page_merci(est_membre=est_membre, matloc=matloc)
    else:
        # v7.13.16 — LE LIVRE DE LA DIZAINE SE FEUILLETTE : chaque page entre
        # par la DROITE et se pose vers la GAUCHE, exactement le geste du
        # téléphone et celui du livret du feuillet (v7.13.15). Ici on ne
        # recule jamais — chaque tour est un tour en avant ; la clé porte la
        # page (mécanique « nonce ») : l'animation rejoue à chaque tour, et
        # seulement à chaque tour.
        _style_feuil, _classe_feuil = _feuillement_livret("diz" + str(idx), "avant")
        st.markdown(_style_feuil, unsafe_allow_html=True)
        st.markdown('<div class="' + _classe_feuil + '">' + html_page + '</div>',
                    unsafe_allow_html=True)
    _scroll_top(f"p{idx}")

    # v7.13.1 — LE POINTAGE SUR LE PARCHEMIN JAUNE : la DERNIÈRE page de
    # contenu porte elle-même « 📿 La chaîne compte sur Toi » et le bouton
    # « ✅ Merci Sainte Mère de Dieu pour ton aide de ce jour ! » — sans
    # Suivant, sans ✕ Terminer, sans expander (en veilleuse). Le clic
    # ouvre la page du remerciement.
    if page["t"] != "merci" and idx == len(pages) - 2:
        _rendre_page_pointage(est_membre=est_membre, matloc=matloc,
                              nom_membre=nom_membre, equipe_id=equipe_id,
                              paroisse_id=paroisse_id,
                              jrnais=st.session_state.get("diz_jrnais"),
                              idx_merci=idx + 1)

    # --- Navigation : ON NE RECULE PAS quand on égrène une dizaine ☺️ ---
    # v7.9.3 — CHAQUE MYSTÈRE A SA FIN (la page GLORIA PATRI, « dernière
    # page » du mystère) : un bouton « ✕ Terminer » y figure désormais À
    # CÔTÉ de « Suivant ▶ ». Le cliquer note la dizaine en toute discrétion
    # (cause incognito — « en cliquant dessus, il est pointé ») et referme
    # le livre : celui qui s'arrête après un seul mystère est compté aussi.
    if page["t"] == "merci":
        # v7.13.1 — « ✕ Terminer » referme le livre et ramène au fil de
        # l'actualité.
        if st.button("✕ Terminer", key=f"diz_end_{idx}", width="stretch",
                     type="primary"):
            st.session_state["flash_success"] = "📿 À demain! 🕊️"
            st.session_state["diz_ouvert"] = False
            st.session_state["diz_page"] = 0
            st.rerun()
    elif idx < len(pages) - 2:
        # v7.13.1 — PAS de bouton sur la dernière page de contenu (elle
        # porte le pointage) ni sur la page du merci : seul le bouton ✅
        # (puis « ✕ Terminer ») commande la suite.
        c_av, c_term = st.columns(2)
        with c_av:
            if st.button("Suivant ▶", key=f"diz_next_{idx}", width="stretch",
                         type="primary"):
                st.session_state["diz_page"] = idx + 1
                st.rerun()
        with c_term:
            if page["t"] == "gloria" and idx < len(pages) - 2:
                if st.button("✕ Terminer", key=f"diz_fin_{idx}", width="stretch"):
                    _pointage_incognito(est_membre=est_membre, matloc=matloc,
                                        nom_membre=nom_membre, equipe_id=equipe_id,
                                        paroisse_id=paroisse_id,
                                        jrnais=st.session_state.get("diz_jrnais"))
                    # v7.9.6 — discrétion identique à la sortie de fin de livre.
                    st.session_state["flash_success"] = "📿 À demain! 🕊️"
                    st.session_state["diz_ouvert"] = False
                    st.session_state["diz_page"] = 0
                    st.rerun()
        # v7.16.4 — CÔTÉ TÉLÉPHONE, LE BOUTON SE RETIRE ET LA PRIÈRE SE
        # COMPTE (dossier b) : « Suivant ▶ » quitte l'écran du livre de la
        # dizaine — les pages se tournent au doigt (le geste v7.16.3) — et
        # sur les dix « Je vous salue Marie » le DÉCOMPTE DES 20 SECONDES
        # prend le relais : la page tourne toute seule quand les vingt
        # secondes sont posées. Sur l'ordinateur, le bouton reste là pour
        # la souris et par sécurité ; le livret du feuillet, lui, ne
        # bouge pas (le livre de la dizaine seulement).
        _dizaine_ecran_telephone(idx, decompte=(page["t"] == "grain"))

    # v7.16.3 — LE GESTE AUSSI DANS LE LIVRE DE LA DIZAINE (dossier b) :
    # le doigt glisse de la droite vers la gauche, la page tourne. Ici on ne
    # recule jamais — le glissement vers la droite ne tourne rien ; le
    # « Suivant ▶ » reste là pour la souris et par sécurité.
    # v7.16.5 — sur les pages des dix « Je vous salue Marie », le décompte
    # est le roi : grain=True lit le drapeau posé par la page et fait taire
    # le geste tant que les vingt secondes coulent (la page tourne toute
    # seule à zéro) ; sur les autres pages du livre, le doigt tourne comme
    # avant — et le livret du feuillet (recul=True) ne bouge pas.
    _feuillette_geste(recul=False, grain=(page["t"] == "grain"))


def _render_pdf_inline(url_pdf):
    """PDF — v7.6.6 : l'iframe embarque directement le VISUALISEUR GOOGLE.
    Pourquoi : GitHub Raw (comme certains CDN) envoie des en-têtes qui
    INTERDISENT l'affichage dans une iframe ; le lecteur Google les contourne,
    fiable sur tous les navigateurs. Sous le cadre : ouverture directe."""
    try:
        _src = ("https://docs.google.com/viewer?url="
                + urllib.parse.quote(url_pdf, safe="") + "&embedded=true")
    except Exception:
        _src = url_pdf
    st.markdown(
        f'<div style="margin:12px 10px 18px 10px; border-radius:12px; overflow:hidden; border:1px solid #27306b;">'
        f'<iframe src="{_src}" width="100%" height="700" style="border:none;" title="Document"></iframe>'
        f'<div style="text-align:center; padding:8px; background:#121a45;">'
        f'<a href="{url_pdf}" target="_blank" style="color:#b39ddb; font-size:0.85rem;">📄 Ouvrir le document ici</a>'
        f'</div></div>', unsafe_allow_html=True)


def _render_coin_affiche(pid=None):
    """v7.8.6 — le Coin Affiche respecte le périmètre paroissial :
    un évènement créé par une ÉQUIPE n'y apparaît que dans le contexte de
    SA paroisse (QR paroissial ou membre de la paroisse). Sans contexte
    paroissial, seuls les évènements diocèse/paroisse sont visibles."""
    _filtre_eq, _prm_eq = ("(equipe_id IS NULL OR equipe_id IN "
                           "(SELECT id FROM equipes WHERE paroisse_id=?))", [pid]) if pid \
        else ("equipe_id IS NULL", [])
    lignes = []
    erreur_sql = None
    try:
        lignes = c.execute(f"""SELECT type_evenement, date_evenement, lieu, affiche_url, video_url FROM evenements
                              WHERE (affiche_url IS NOT NULL OR video_url IS NOT NULL) AND date_evenement >= ?
                              AND {_filtre_eq}
                              ORDER BY date_evenement ASC LIMIT 5""",
                          [date.today().isoformat()] + _prm_eq).fetchall()
    except Exception as e:
        erreur_sql = str(e)
        lignes = []

    if st.query_params.get("debug") == "1":
        with st.expander("🔎 DEBUG Coin Affiche"):
            st.write("Aujourd'hui :", date.today().isoformat())
            if erreur_sql:
                st.error(f"REQUÊTE PRINCIPALE EN ÉCHEC : {erreur_sql}")
            try:
                st.write("Évènements avec visuel (tous) :",
                         c.execute("SELECT id, type_evenement, date_evenement, affiche_url, video_url FROM evenements WHERE affiche_url IS NOT NULL OR video_url IS NOT NULL").fetchall())
            except Exception as e:
                st.write("ERREUR SQL :", e)

    visuel = None
    for a in lignes:
        if len(a) >= 5 and safe_date(a[1]):
            visuel = a
            break

    if visuel:
        d_v = safe_date(visuel[1])
        date_txt = d_v.strftime("%d/%m/%Y") if d_v else "Date à définir"
        img_part = (f'<img src="{visuel[3]}" alt="Affiche" style="width:100%; height:auto; display:block; border-bottom:3px solid #7b1fa2;">'
                    if visuel[3] else "")
        st.markdown(
            f'<div style="background:#121a45; border-radius:15px; overflow:hidden; border:1px solid #27306b; margin:0 10px 15px 10px; box-shadow:0 2px 8px rgba(0,0,0,0.4);">'
            f'{img_part}'
            f'<div style="padding:15px; text-align:center;">'
            f'<h4 style="margin:0 0 5px 0; color:#e8eaf6; font-size:1.1rem;">📣 {html.escape(visuel[0] or "")}</h4>'
            f'<p style="margin:0; color:#9fa6d8; font-size:0.9rem;">{date_txt} - {html.escape(visuel[2] or "Lieu à définir")}</p>'
            f'</div></div>', unsafe_allow_html=True)
        if visuel[4]:
            try:
                st.video(visuel[4])
            except Exception:
                st.markdown(f"🎬 [Voir la vidéo]({visuel[4]})")
    else:
        try:
            prochain = c.execute(f"""SELECT type_evenement, date_evenement, lieu FROM evenements
                                    WHERE date_evenement >= ? AND {_filtre_eq}
                                    ORDER BY date_evenement ASC LIMIT 1""",
                                 [date.today().isoformat()] + _prm_eq).fetchone()
        except Exception:
            prochain = None
        if prochain and len(prochain) >= 3:
            d = safe_date(prochain[1])
            date_txt = d.strftime("%d/%m/%Y") if d else "Date à définir"
            icone = {"Prière mensuelle": "🧎", "Prière commune": "🙏", "Prière spéciale": "✨",
                     "Pèlerinage": "🚶‍♂️", "Réunion": "🤝"}.get(prochain[0], "📅")
            st.markdown(
                f'<div style="background:linear-gradient(135deg,#1a2150 0%,#121a45 100%); border-radius:15px; margin:0 10px 15px 10px; border:1px solid #27306b;">'
                f'<div style="padding:15px; text-align:center;">'
                f'<h4 style="margin:0 0 5px 0; color:#e8eaf6; font-size:1.1rem;">{icone} {html.escape(prochain[0] or "")}</h4>'
                f'<p style="margin:0; color:#9fa6d8; font-size:0.9rem;">{date_txt} - {html.escape(prochain[2] or "Lieu à définir")}</p>'
                f'</div></div>', unsafe_allow_html=True)

# ====================================================================
# v7.26.1 — LE DÉPLIANT REPREND SA PLACE DANS LE FIL (la demande :
# « retirer le tutoriel anciennement mis sur l'espace ») : le corps du
# dépliant « 📿 Découvrez les Équipes du Rosaire ! » (bandeau, sections,
# carte « rejoindre une équipe ») redevient le dépliant pliable d'antan,
# affiché dans le fil de l'actualité du public.
# ====================================================================
# 📿 v7.26.2 — la période de présentation (la rentrée pastorale) est finie :
# le dépliant se présente PLIÉ À L'ARRIVÉE — l'Accueil redevient court et la
# rubrique « 🙏 Vos intentions à une équipe » reprend sa place à l'œil.
# Repassez à True pour une nouvelle campagne de présentation (dépliant
# déplié à l'arrivée), puis à False une fois la campagne passée.
DEPLIANT_OUVERT = False
def _depliant_mouvement(paroisse_id=None):
    """📿 Dépliant « vivant » du Mouvement — Espace COMMUNAUTAIRE uniquement.
    Toutes les images se configurent dans le bloc PHOTOS ci-dessous."""
    # ============ 📷 IMAGES DU DÉPLIANT — collez vos URLs ici ============
    PHOTO_BANDEAU    = "https://i.ibb.co/wZxs04Pn/Ekip0.jpg"   # grande photo sous le bandeau https://i.ibb.co/LdM54KB3/Ekip1.jpg(facultatif)
    PHOTO_QUI        = "https://i.ibb.co/PZPF16qV/Ekip2.jpg"   # section 📜 Qui sommes-nous ?
    PHOTO_COMMENT    = "https://i.ibb.co/tw62DQC8/Ekip4.jpg"   # section ⛪ Comment ça marche ?
    PHOTO_PRIERES    = "https://i.ibb.co/1fdZKksR/Ekip5.jpg"   # section 🙏 Deux temps de prière
    PHOTO_MISSION    = "https://i.ibb.co/0R1JQKTD/Ekip3.jpg"   # section ❤️ Notre mission
    PHOTO_RESSOURCES = "https://i.ibb.co/y2SvKp5/Ekip6.jpg"   # section 📖 Ressources
    # =====================================================================

    _resp, _wa, _etiquette = None, None, "responsable diocésain"
    if paroisse_id:
        _etiquette = "responsable paroissial"
        try:
            _r = c.execute("SELECT responsable, whatsapp_responsable FROM paroisses WHERE id=?", (paroisse_id,)).fetchone()
            if _r and _r[0]:
                _resp = _r[0]
            if _r and len(_r) > 1 and _r[1]:
                _wa = _r[1]
        except Exception:
            pass
    else:
        try:
            _d = c.execute("SELECT responsable, whatsapp_responsable FROM diocese WHERE id=?", (1,)).fetchone()
            if _d and _d[0]:
                _resp = _d[0]
            if _d and len(_d) > 1 and _d[1]:
                _wa = _d[1]
        except Exception:
            pass

    _logo_b64 = _logo_base64()
    _logo_html = (f'<img src="data:image/png;base64,{_logo_b64}" alt="Logo" '
                  'style="width:56px; border-radius:10px; border:2px solid #FFD700; display:block;">'
                  if _logo_b64 else '<div style="font-size:2.4rem; line-height:1;">📿</div>')

    def _img(url, classe="dpl-photo"):
        return f'<img src="{url}" alt="" class="{classe}">' if url else ""

    _perles = "".join('<div style="width:12px; height:12px; border-radius:50%; background:#FFD700; '
                      'box-shadow:0 0 5px rgba(255,215,0,0.8);"></div>' for _ in range(10))
    _chapelet = ('<div style="display:flex; align-items:center; justify-content:center; gap:6px; margin-top:10px;">'
                 + _perles + '<div style="font-size:1.3rem; margin-left:6px;">✝️</div></div>')

    def _section(emoji, titre, corps, photo=None):
        return ('<div style="background:#1a2150 !important; border:1px solid #27306b; '
                'border-left:5px solid #FFD700; border-radius:10px; padding:12px 14px; margin:10px 0;">'
                + _img(photo) +
                '<div class="dpl-titre-g" style="font-size:clamp(0.95rem, 4vw, 1.02rem); margin-bottom:6px;">' + emoji + ' ' + titre + '</div>'
                '<div style="color:#e8eaf6 !important; font-size:0.92rem; line-height:1.75;">' + corps + '</div></div>')

    _bouton = ""
    if _wa:
        _msg = ("Bonjour, je souhaite rejoindre une Équipe du Rosaire. " if not paroisse_id
                else "Bonjour, je souhaite rejoindre une Équipe du Rosaire dans notre paroisse. ")
        _lien = lien_whatsapp(_wa, _msg + "Merci de me renseigner. 📿")
        if _lien:
            _bouton = ('<div style="text-align:center; margin-top:12px;">'
                       '<a href="' + _lien + '" target="_blank" '
                       'style="display:inline-block; background:#25D366 !important; color:#ffffff !important; '
                       'padding:11px 24px; border-radius:30px; font-weight:bold; text-decoration:none; '
                       'font-size:0.95rem;">📱 Écrire au ' + _etiquette + '</a></div>')

    _bandeau = (
        '<div style="background:linear-gradient(135deg,#1A237E,#4527a0); border-radius:12px; padding:14px 12px 12px 12px; text-align:center;">'
        '<div style="display:flex; justify-content:flex-start; margin-bottom:4px;">' + _logo_html + '</div>'
        '<div class="dpl-titre-g" style="font-size:clamp(1.0rem, 5.2vw, 1.45rem); '
        'white-space:nowrap; overflow:hidden; text-overflow:ellipsis; letter-spacing:0.5px;">'
        'LES ÉQUIPES DU ROSAIRE</div>'
        '<div class="dpl-txt-g" style="font-size:clamp(0.7rem, 3.1vw, 0.88rem); margin-top:7px; line-height:1.7;">'
        '• Un Mouvement d’Église &nbsp;• Une École de Prière &nbsp;• Un Esprit Missionnaire<br>— depuis 1955 —</div>'
        + _chapelet + '</div>')
    
    _blocs = ['<div style="padding:12px;">', _bandeau]
    if PHOTO_BANDEAU:
        _blocs.append(_img(PHOTO_BANDEAU, "dpl-photo-bandeau"))
    _blocs.append(_section("📜", "Qui sommes-nous ?",
        "Fondé en 1955 par <b><font color='#FFD700'>le Révérend Père Joseph Eyquem (1917-1990)</font></b>, Prêtre dominicain, les \"Équipes du Rosaire\" est un mouvement catholique de prière et d’apostolat des laïcs, reconnu par l’Église "
        "et par l’Ordre des Prêcheurs (Dominicains) en 1972. En Côte d’Ivoire, "
        "<b><font color='#FFD700'>Dominique YOVAN</font></b> introduit le Mouvement en octobre 1980 — "
        "première équipe à l’Église Sainte Famille de la Riviera à Cocody — et en devient le 1er Responsable "
        "National, jusqu’à son rappel à Dieu le 10 juillet 2015 à Abidjan.", PHOTO_QUI))
    _blocs.append(_section("⛪", "Comment ça marche ?",
        "Une équipe est le regroupement de 3 à 12 personnes, ancrée dans un quartier, une rue, un immeuble "
        "ou un village autour de la Vierge Marie, Mère de Notre Seigneur Jésus-Christ, afin de méditer \"Son Rosaire\" et d'avoir une vie de fraternité. Chaque membre reçoit <b><font color='#FFD000'> un numéro de méditation compris entre 01 et 20 (Numéro dans l'équipe) </font></b> "
        "qui lui permet de méditer \"sa dizaine quotidienne\" dans l'Esprit du Frère fondateur; — ainsi ensemble, sans se voir, les 20 mystères du Rosaire "
        "sont couverts chaque jour. C’est la chaîne de prière universelle. Les équipes et paroisses sont coordonnées "
        "par des responsables d'équipe, paroissiaux, diocésains, nationaux. Les équipiers sont encadrés par des aumôniers sectoriels, diocésains et nationaux pour le suivi spirituel.",
        PHOTO_COMMENT))
    _blocs.append(_section("🙏", "Deux temps de prière",
        "<b class='dpl-p-blanc'>• La prière personnelle quotidienne</b> : méditer un mystère du Rosaire, l’Évangile, "
        " dans l'Esprit du <b><i><font color='#FFD700'>Père Joseph EYQUEM</font></i></b>, en communion avec toute la chaîne de prière.<br>"
        "<b class='dpl-p-blanc'>• La rencontre mensuelle</b> : prière commune chez un membre, méditation "
        "de la Parole de Dieu, partage d’intentions et de la vie quotidienne, guidée par le feuillet mensuel "
        "« Le Rosaire en Équipe ».", PHOTO_PRIERES))
    _blocs.append(_section("❤️", "Notre mission",
        "Animés par la passion de l’Évangile et le salut des hommes, nous avons un objectif missionnaire local : "
        "aider amis et voisins à vivre l’Évangile avec Marie, même ceux qui n’ont pas l’habitude d’aller à l’église. "
        "Les équipes favorisent un climat fraternel, convivial et accessible à tous.", PHOTO_MISSION))
    _blocs.append(_section("📖", "Ressources",
        "Chaque année, un thème. Chaque mois, un sous-thème : contenu dans un feuillet \"Le Rosaire en Équipe\" propose la prière du mois, des enseignements "
        "théologiques accessibles et des réflexions pour la vie quotidienne — des outils qui structurent la prière "
        "et renforcent la cohésion de l’équipe.", PHOTO_RESSOURCES))
    _blocs.append(
        '<div style="background:#FFF9C4 !important; border:2px solid #FFD700; border-radius:12px; padding:14px; '
        'margin-top:12px; text-align:center;">'
        '<div class="dpl-titre-g" style="font-size:clamp(1.0rem, 4.2vw, 1.15rem);">'
        'Voulez-vous rejoindre une équipe ?</div>'
        '<div style="color:#4527a0 !important; font-size:0.92rem; line-height:1.6; margin-top:6px;">Adressez-vous au '
        + _etiquette + ' <b style="color:#1A237E !important;">' + html.escape((str(_resp).strip() if _resp else "") or "du Mouvement")
        + '</b>.<br>Juste en dessous : confiez votre intention à une équipe '
        '(« 🙏 Vos intentions à une équipe »), puis entrez votre jour de naissance '
        'dans « 🕯️ Un jour, une dizaine » et priez avec nous. 🕊️</div>' + _bouton + '</div>')
    _blocs.append('</div>')
    _corps = "".join(_blocs)

    st.markdown('<style>'
                '.depliant-eq76 summary::-webkit-details-marker{display:none;}'
                '.depliant-eq76 summary{list-style:none;}'
                '.dpl-photo { width:100%; max-width:860px; height:150px; object-fit:contain; '
                'background:#0a0f2c; border-radius:8px; display:block; margin:0 auto 10px auto; }'
                '.dpl-photo-bandeau { width:100%; border-radius:12px; display:block; margin-top:12px; }'
                '@media (min-width:769px) { .dpl-photo { height:230px; } }'
                '</style>', unsafe_allow_html=True)

    _attr_ouvert = " open" if DEPLIANT_OUVERT else ""
    # v7.13.0 — la consigne VIT avec le dépliant : « cliquez pour replier ▴ »
    # quand il est déplié, « cliquez pour déplier ▾ » quand il est plié.
    _consigne = "cliquez pour replier ▴" if DEPLIANT_OUVERT else "cliquez pour déplier ▾"
    st.markdown(
        '<details class="depliant-eq76"' + _attr_ouvert + ' style="background:#121a45 !important; border:1px solid #FFD700; '
        'border-radius:15px; margin:12px 10px; overflow:hidden;">'
        '<summary style="cursor:pointer; padding:12px 14px; background:linear-gradient(135deg,#1A237E,#4527a0); text-align:center;">'
        '<div class="dpl-titre-g" style="font-size:clamp(0.95rem, 4.3vw, 1.25rem); '
        'white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">'
        '📿 Découvrez les Équipes du Rosaire !</div>'
        '<div id="dpl-dec-consigne" style="color:#e8eaf6 !important; font-size:clamp(0.7rem, 3vw, 0.82rem); font-weight:normal; margin-top:2px;">'
        + _consigne + '</div></summary>' + _corps + '</details>', unsafe_allow_html=True)
    try:
        _comp_html(
            "<script>(function(){"
            "var d=window.parent.document;"
            "var dt=d.querySelector('details.depliant-eq76'); if(!dt) return;"
            "var c=d.getElementById('dpl-dec-consigne'); if(!c) return;"
            "var maj=function(){c.textContent= dt.hasAttribute('open') ?"
            " 'cliquez pour replier ▴' : 'cliquez pour déplier ▾';};"
            "maj(); dt.addEventListener('toggle', maj);})();</script>", height=0)
    except Exception:
        pass


def _render_actualites(pid=None):
    """📰 Actualités (publications « actualite » du Service Communication :
    affiche +/ou BA, enseignements, salves…). 5 dernières, les plus récentes
    d'abord. LOT C5 : ne montre que le diocèse (cible NULL) + la paroisse du
    contexte. v7.9.18 — titre simplifié (« Actualités » : les publications
    ciblées sur une paroisse y figurent aussi) et appel DANS le fil
    d'actualité (_render_fil_actualites), où elles avaient disparu."""
    cond, prm = ("AND (paroisse_cible IS NULL OR paroisse_cible = ?)", [pid]) if pid \
        else ("AND paroisse_cible IS NULL", [])
    try:
        lignes = c.execute(f"""SELECT titre, contenu_texte, image_url, fichier_url, date_publication
                              FROM espace_spirituel
                              WHERE type_contenu='actualite' {cond}
                              ORDER BY date_publication DESC, id DESC LIMIT 5""", prm).fetchall()
    except Exception:
        return
    if not lignes:
        return
    st.markdown('<h3 style="font-family:Georgia, serif;">📰 Actualités</h3>', unsafe_allow_html=True)
    for a in lignes:
        with st.expander("📰 " + (a[0] or "(sans titre)")):
            st.caption(f"Publié le {a[4] or '—'}")
            _au, _aurl = _parser_pos_photo(a[2])
            if _aurl and _aurl.startswith("http"):
                st.markdown(f'<img src="{_aurl}" alt="" class="rub-photo">', unsafe_allow_html=True)
            if a[1]:
                st.markdown(a[1].replace("\n", "  \n"), unsafe_allow_html=True)
            if a[3] and str(a[3]).startswith("http"):
                try:
                    st.video(a[3], width="stretch")
                except Exception:
                    st.markdown(f"🎬 [Voir la vidéo]({a[3]})")


# ──────────────────────────────────────────────────────────────────────
# v7.9.17 — LA MÉMOIRE D'UN JOUR : « 📌 Marquer l'alerte comme lue » et
# « J'ai honoré mon engagement de ce jour » masquaient leur carte jusqu'au
# rechargement seulement (l'état vivait dans la session, vidée à chaque
# F5/actualisation). Un petit cookie d'un jour posé dans le navigateur
# porte désormais le « déjà traité aujourd'hui » : la carte reste masquée
# au rechargement et revient le lendemain (affichage 1 fois par jour, par
# navigateur). Le cookie est posé par un script invisible ; s'il ne peut
# pas l'être (réglages stricts), tout se comporte exactement comme avant.
# ──────────────────────────────────────────────────────────────────────
def _lire_cookie_pdr(nom):
    """Valeur du cookie `nom` posé par l'application côté navigateur, ou
    '' si absent / indisponible (tests, cookies bloqués)."""
    try:
        _entetes = getattr(st, "context", None)
        if _entetes is None:
            return ""
        _brut = ""
        try:
            for _k, _v in (_entetes.headers or {}).items():
                if str(_k).lower() == "cookie":
                    _brut = str(_v or "")
                    break
        except Exception:
            _brut = ""
        if not _brut:
            return ""
        for _partie in _brut.split(";"):
            _k, _sep, _v = _partie.strip().partition("=")
            if _sep and _k == nom:
                return _v.strip()
    except Exception:
        pass
    return ""


def _poser_cookie_pdr(nom, valeur):
    """Pose (côté navigateur) le cookie `nom=valeur` pour une journée
    (max-age 86400). Silencieux en cas d'échec : aucun message, aucun
    blocage — la carte se comporte alors comme avant la v7.9.17."""
    try:
        _comp_html(
            "<script>(function(){try{document.cookie='" + str(nom) + "="
            + str(valeur) + "; path=/; max-age=86400; SameSite=Lax';}"
            "catch(e){}})();</script>", height=0)
    except Exception:
        pass


# ──────────────────────────────────────────────────────────────────────
# v7.9.20 — LA CLÉ DU LECTEUR : la mémoire d'un jour tient DÉSORMAIS EN
# BASE (voir marquer_carte_vue / carte_deja_vue dans database.py) — le
# cookie, lui, ne suffit plus : la session est vidée à chaque rechargement
# et, quand l'Espace est vu depuis une page extérieure (le site), le
# navigateur refuse les cookies dits « tierce partie » — la carte
# réapparaissait donc au rechargement. La clé identifie le lecteur SANS
# cookie ni session : le membre par son MatLoc (dans l'adresse), le
# visiteur par l'empreinte de sa consultation (navigateur + adresse
# réseau, hachée — aucune donnée personnelle n'est gardée). Elle est
# stable au rechargement comme à la navigation.
# ──────────────────────────────────────────────────────────────────────
def _cle_lecteur_pdr():
    """La clé du lecteur pour la mémoire d'un jour (v7.9.20) : « M:… » pour
    un membre reconnu (MatLoc porté par l'adresse), « N:… » pour un visiteur
    (empreinte hachée de sa consultation). Stable au rechargement."""
    try:
        _mat = st.query_params.get("matloc")
        if _mat:
            return "M:" + str(_mat).upper().strip()
    except Exception:
        pass
    _ua, _ip = "", ""
    try:
        _entetes = getattr(st, "context", None)
        if _entetes is not None:
            for _k, _v in (_entetes.headers or {}).items():
                _kl = str(_k).lower()
                if _kl == "user-agent":
                    _ua = str(_v or "")
                elif _kl == "x-forwarded-for":
                    _ip = str(_v or "").split(",")[0].strip()
    except Exception:
        pass
    import hashlib as _hl
    return "N:" + _hl.sha256((_ua + "|" + _ip).encode(
        "utf-8", "ignore")).hexdigest()[:24]


# ====================================================================
# v7.12.0 — LES RAPPELS DE LA DIZAINE SUR LE TÉLÉPHONE
# ====================================================================
# « Peut-on alerter directement une personne sur son téléphone pour faire
# sa dizaine ? » — la suite de la route : le rappel CALENDRIER (.ics, le
# téléphone sonne tout seul chaque jour) et la NOTIFICATION de l'appli
# (le téléphone qui a dit oui reçoit le rappel aux 4 rondes : 06h00,
# 12h00, 18h00, 21h00). Une seule carte, membres et visiteurs.
# ====================================================================
def abonnement_depuis_url(donnees_b64, cle_lecteur, matloc=None):
    """Le téléphone qui vient de dire « oui » revient avec son abonnement
    posé dans l'adresse (?push_abo=…, base64url de {endpoint, keys}) : on
    le décode et on le note. Retourne True si l'abonnement est écrit."""
    try:
        _s = str(donnees_b64).replace("-", "+").replace("_", "/")
        _s += "=" * (-len(_s) % 4)
        _d = json.loads(base64.b64decode(_s).decode("utf-8"))
        _endpoint = str(_d.get("endpoint") or "").strip()
        _keys = _d.get("keys") or {}
        _p256dh = str(_keys.get("p256dh") or "").strip()
        _auth = str(_keys.get("auth") or "").strip()
        if not (_endpoint and _p256dh and _auth):
            return False
        return push_abonnement_enregistrer(cle_lecteur, _endpoint, _p256dh,
                                           _auth, matloc=matloc)
    except Exception as _e:
        logger.warning(f"abonnement_depuis_url : {_e!r}")
        return False


def _fichier_rappel_ics(heure="18:00"):
    """Le rendez-vous récurrent « Ma dizaine du jour » (.ics) : ajouté
    UNE fois au calendrier du téléphone, il sonne CHAQUE JOUR à l'heure
    choisie — même sans internet, même sans ouvrir l'appli."""
    try:
        _h, _m = str(heure).split(":")[:2]
    except Exception:
        _h, _m = "18", "00"
    _auj = date.today()
    _txt_desc = ("L'intention du prochain t'attend dans la CHAÎNE DE PRIÈRE "
                 "UNIVERSELLE — ouvre ton Espace de Prière : "
                 + URL_ESPACE_SPIRITUEL + "/?espace=1")
    _txt_desc = _txt_desc.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
    _lignes = [
        "BEGIN:VCALENDAR", "VERSION:2.0",
        "PRODID:-//Equipes du Rosaire//Rappel dizaine//FR", "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH", "BEGIN:VEVENT",
        f"UID:dizaine-{_h}{_m}-{_auj.strftime('%Y%m%d')}@equipesrosaire",
        f"DTSTAMP:{_auj.strftime('%Y%m%d')}T000000Z",
        f"DTSTART:{_auj.strftime('%Y%m%d')}T{_h}{_m}00",
        "DURATION:PT15M", "RRULE:FREQ=DAILY",
        "SUMMARY:📿 Ma dizaine du jour",
        f"DESCRIPTION:{_txt_desc}",
        "BEGIN:VALARM", "TRIGGER:-PT0M", "ACTION:DISPLAY",
        "DESCRIPTION:📿 Ma dizaine du jour", "END:VALARM",
        "END:VEVENT", "END:VCALENDAR",
    ]
    return "\r\n".join(_lignes) + "\r\n"


def _carte_rappels_dizaine(est_membre=False, matloc=None, ouvert=False):
    """🔔 LA CARTE DES RAPPELS (v7.12.0) — sur l'accueil de l'Espace :
    ① le rendez-vous calendrier (.ics à ajouter une fois) ; ② la
    notification de l'appli (le téléphone dit oui une fois, les rondes de
    06h00/12h00/18h00/21h00 le réveillent tant qu'il n'a pas prié).
    Membres et visiteurs ont la même carte."""
    _cle = _cle_lecteur_pdr()
    _deja = 0
    try:
        _deja = push_abonnement_de_cle(_cle)
    except Exception:
        pass
    with st.expander("🔔 Me rappeler ma dizaine sur mon téléphone",
                     expanded=bool(ouvert)):
        st.caption("La chaîne fait sa ronde 4 fois par jour : **06h00 · "
                   "12h00 · 18h00 · 21h00**. Choisis comment ton téléphone "
                   "te réveille — les deux canaux peuvent vivre ensemble.")
        # v7.26.4 — LA CHAÎNE EN DIRECT : l'état vivant des rondes, lu en
        # base (la dernière servie aujourd'hui, les rappels partis, la
        # prochaine à venir) — le fidèle voit que la chaîne respire, il ne
        # devine plus dans le noir. Jamais d'exception vers la carte.
        try:
            from services import rondes_etat_texte as _etat_chaine
            _etat_ch = (_etat_chaine() or "").strip()
        except Exception:
            _etat_ch = ""
        if _etat_ch:
            st.caption(_etat_ch)
        _c1, _c2 = st.columns(2)
        with _c1:
            st.markdown("**📅 Le rendez-vous du calendrier**")
            _heure = st.radio("Heure du rappel", ["06:00", "12:00", "18:00",
                                                  "21:00"],
                              index=2, horizontal=True,
                              key="rappel_ics_heure",
                              label_visibility="collapsed")
            st.download_button(
                "📅 Poser le rappel (fichier calendrier)",
                data=_fichier_rappel_ics(_heure).encode("utf-8"),
                file_name=f"rappel_dizaine_{_heure.replace(':', 'h')}.ics",
                mime="text/calendar", width="stretch",
                key="dl_rappel_ics")
            st.caption("Ajoute-le une seule fois : ton téléphone sonnera "
                       "chaque jour, même sans internet.")
        with _c2:
            st.markdown("**🔔 La notification de l'application**")
            if _deja:
                st.success("✅ Ce téléphone a dit oui — il recevra le rappel "
                           "aux 4 rondes tant que ta dizaine attend.")
            else:
                try:
                    from services import vapid_cles
                    _cle_pub = (vapid_cles()[1] or "")
                except Exception:
                    _cle_pub = ""
                if _cle_pub:
                    _mat_js = urllib.parse.quote(str(matloc)) if matloc else ""
                    _js = """
<div style="text-align:center;"><button id="btn_push_ro" onclick="activer_push_ro()"
 style="background:#1A237E; color:#fff; border:1px solid #FFD700;
 border-radius:24px; padding:9px 18px; font-weight:bold; font-size:0.9rem;
 cursor:pointer;">🔔 Dire oui aux rappels</button></div>
<div id="etat_push_ro" style="color:#9fa6d8; font-size:0.78rem; text-align:center;
 margin-top:6px;"></div>
<script>
function _b64u_en_octets_ro(s){ s=s.replace(/-/g,'+').replace(/_/g,'/');
 while(s.length%4) s+='='; var brut=atob(s); var t=new Uint8Array(brut.length);
 for(var i=0;i<brut.length;i++) t[i]=brut.charCodeAt(i); return t; }
async function activer_push_ro(){
  var etat=document.getElementById('etat_push_ro');
  try {
    if(!('serviceWorker' in navigator)||!('PushManager' in window)){
      etat.textContent='Ce navigateur ne connaît pas encore les rappels — le rendez-vous du calendrier reste là pour toi.'; return; }
    var perm = await Notification.requestPermission();
    if(perm!=='granted'){ etat.textContent='Les notifications restent silencieuses — tu pourras dire oui plus tard.'; return; }
    etat.textContent='Un instant…';
    var reg = await navigator.serviceWorker.register('/app/static/sw.js?v=71312');
    await navigator.serviceWorker.ready;
    var sub = await reg.pushManager.getSubscription();
    if(!sub){ sub = await reg.pushManager.subscribe({userVisibleOnly:true,
      applicationServerKey:_b64u_en_octets_ro('%CLE%')}); }
    var j = sub.toJSON();
    var charge = btoa(unescape(encodeURIComponent(JSON.stringify({endpoint:j.endpoint, keys:j.keys}))))
      .replace(/\\+/g,'-').replace(/\\//g,'_').replace(/=+$/,'');
    var u = new URL(window.parent.location.href);
    u.searchParams.set('push_abo', charge);%MATLOC%
    window.parent.location.href = u.href;
  } catch(e) { etat.textContent='Le oui n’a pas pu être noté — réessaie dans un instant.'; }
}
</script>"""
                    _js = _js.replace("%CLE%", _cle_pub)
                    _js = (_js.replace("%MATLOC%",
                                       f"\n    u.searchParams.set('matloc', '{_mat_js}');"
                                       ) if _mat_js else _js.replace(
                                           "%MATLOC%", ""))
                    _comp_html(_js, height=96)
                else:
                    st.caption("Les notifications ne sont pas encore "
                               "disponibles — le rendez-vous du calendrier "
                               "reste là pour toi.")
                st.caption("Sur iPhone : ajoute d'abord cette page à "
                           "l'écran d'accueil (bouton Partager ⬆️ → "
                           "« Sur l'écran d'accueil »), puis dis oui "
                           "(iOS 16.4 ou plus).")
        # v7.13.3 — ✈️ LA TROISIÈME VOIE : LE RAPPEL PAR TELEGRAM (membres).
        # Un lien, « Démarrer », et c'est en marche pour de bon : le rappel
        # part tout seul aux 4 rondes tant que la dizaine attend — et la
        # boîte ne reçoit QUE lui, jamais les publications (elles restent
        # au chat des responsables).
        st.markdown("---")
        st.markdown("**✈️ Ou par Telegram**")
        try:
            from services import telegram_bot_nom as _tg_nom
            _bot_tg = (_tg_nom() or "").strip()
        except Exception:
            _bot_tg = ""
        if est_membre and matloc:
            _lie_tg = False
            try:
                from database import telegram_liaison_de_matloc as _tg_de
                _lie_tg = bool(_tg_de(matloc))
            except Exception:
                _lie_tg = False
            if _lie_tg:
                st.success("✅ Ton Telegram est à l\u2019écoute — le rappel "
                           "partira tout seul aux 4 rondes tant que ta "
                           "dizaine attend. Ta boîte ne recevra que lui, "
                           "jamais les publications.")
            elif _bot_tg:
                _lien_tg = ("https://t.me/" + _bot_tg + "?start="
                            + urllib.parse.quote(
                                str(matloc).upper().strip()))
                # v7.13.4 — LE BOUTON LISIBLE POUR DE BON : bleu nuit maison,
                # encre blanche portée en !important (le sélecteur global des
                # liens ne peut plus l'écraser), liseré or. Lisible dans les
                # deux modes, clair comme sombre.
                st.markdown(
                    '<a href="' + html.escape(_lien_tg) + '" target="_blank" '
                    'class="btn-telegram-ro" '
                    'style="display:inline-block; background:#1A237E;'
                    ' color:#ffffff !important; padding:11px 24px;'
                    ' border-radius:30px; border:1px solid #FFD700;'
                    ' box-shadow:0 2px 8px rgba(0,0,0,0.28);'
                    ' font-weight:bold; text-decoration:none; margin-top:4px;">'
                    '<span style="color:#ffffff !important;">'
                    '✈️ Recevoir le rappel par Telegram</span></a>',
                    unsafe_allow_html=True)
                st.caption("Un tap : Telegram s\u2019ouvre, tu appuies sur "
                           "« Démarrer » — le message y est déjà écrit, "
                           "c\u2019est tout. Le rappel partira tout seul aux "
                           "4 rondes tant que ta dizaine attend.")
            else:
                # v7.26.4 — LA VÉRITÉ SUR TELEGRAM : tant que le token du
                # bot n'est pas branché sur la maison (st.secrets), la carte
                # le dit honnêtement au lieu d'envoyer attendre un rappel
                # qui ne peut pas partir.
                st.caption("✈️ Le rappel Telegram n'est pas encore branché "
                           "sur cette maison — le rendez-vous du calendrier "
                           "et la notification de l'appli font déjà le "
                           "travail.")
        else:
            st.caption("✈️ Le rappel Telegram est offert aux membres de la "
                       "chaîne ; les visiteurs gardent le rendez-vous du "
                       "calendrier et la notification de l\u2019appli.")


def _alerte_feuillet_fil(lien_theme=None):
    """v7.8-h · v7.8.2-h — Alerte « nouveau feuillet » en tête du fil d'actualité.
    v7.11.1 — visible UNE SEMAINE à partir de la PREMIÈRE diffusion du
    feuillet (colonne `premiere_diffusion`, posée une seule fois : une
    républication d'une version corrigée ne rallonge ni ne rouvre rien) ;
    pendant cette semaine, elle revient chaque jour tant qu'elle n'est pas
    marquée lue ce jour-là. Le clic OUVRE DIRECTEMENT le livret du feuillet
    annoncé (lien profond ?flt=1&fa=ANNÉE&fm=MOIS — v7.8.4, même mécanisme
    que les liens d'archive) ; « 📌 Marquer comme lue » la masque pour la
    session en cours. Blindage v7.8.3 : pas d'alerte si le feuillet annoncé
    n'a aucune section saisie."""
    try:
        _pubs = c.execute("""SELECT annee_debut, mois, numero, date_publication,
                                    premiere_diffusion
                             FROM feuillets_publications
                             ORDER BY annee_debut DESC, mois DESC""").fetchall()
    except Exception:
        return
    if not _pubs:
        return
    # v7.8.11 — l'alerte annonce le DERNIER MOIS PASTORAL paru récemment (et
    # non la dernière publication en date) : republier le feuillet de
    # septembre après celui d'octobre ne renvoie plus l'alerte sur septembre.
    # Une publication dont la date est illisible est considérée comme « à
    # annoncer » (sans mention de date) : auto-réparation des lignes à date
    # mal formatée. v7.11.1 — la semaine se compte depuis la PREMIÈRE
    # diffusion (repli : date_publication) ; hors délai de 7 jours : pas
    # d'alerte.
    pub, _dpub = None, None
    for _p in _pubs:
        _d = safe_date((_p[4] or "") or _p[3])
        if _d is None or (date.today() - _d).days <= 7:
            pub, _dpub = _p, _d
            break
    if not pub:
        return
    # v7.8.3 — pas d'alerte pour une publication sans contenu (sinon le clic
    # mènerait à une vitrine « pas encore publié »).
    if not _feuillet_sections(pub[0], pub[1]):
        return
    # v7.9.17 — le masquage SURVIT AU RECHARGEMENT : le clic pose aussi un
    # cookie d'un jour (clé du feuillet + date du jour) ; la carte revient
    # le lendemain, ou dès qu'une NOUVELLE publication remplace la clé.
    # v7.9.20 — la mémoire tient DÉSORMAIS EN BASE (clé du lecteur) : elle
    # survit au rechargement même quand le navigateur refuse les cookies
    # (consultation depuis une page extérieure) — même tenue, même promesse.
    _cle = f"{pub[0]}-{pub[1]}"
    _jour_al = date.today().isoformat()
    _val_cookie = _cle + "|" + _jour_al
    _cle_lecteur = _cle_lecteur_pdr()
    _carte_jour = "feuillet:" + _cle
    _lue_session = st.session_state.get("alerte_feuillet_lue") == _cle
    if _lue_session:
        _poser_cookie_pdr("pdr_alerte_feuillet", _val_cookie)
        marquer_carte_vue(_cle_lecteur, _carte_jour)
    if (_lue_session
            or _lire_cookie_pdr("pdr_alerte_feuillet") == _val_cookie
            or carte_deja_vue(_cle_lecteur, _carte_jour)):
        return
    _lien = ""
    if lien_theme:
        # v7.8.4 — RETOUR au comportement initial : le clic ouvre DIRECTEMENT
        # le livret du feuillet annoncé (lien profond ?flt=1&fa=&fm=, même
        # mécanisme que les liens « 📖 Relire ce feuillet » des archives) ;
        # fa/fm pointent la publication annoncée, quel que soit le mois lu.
        _lien = ('<a href="' + lien_theme + "&flt=1&fa=" + str(pub[0])
                 + "&fm=" + str(pub[1])
                 + '" class="eqr-self" target="_self" style="display:inline-block; background:#4527a0; '
                 'color:#ffffff; padding:10px 24px; border-radius:30px; font-weight:bold; '
                 'text-decoration:none; margin-top:6px;">📖 Ouvrir le livret du feuillet</a>')
    # v7.8.10 — la couverture du livret ACCOMPAGNE l'alerte : carte visuelle
    # (bleu nuit + or, image personnalisée si saisie par la cellule) portant
    # N°, mois, thème de l'année et le bouton d'ouverture.
    _mention = "🔔 Nouveau : le feuillet mensuel de prière est disponible !"
    if _dpub:
        # v7.11.1 — la mention porte la PREMIÈRE diffusion (celle qui ouvre
        # la semaine d'affichage) : une républication ne change pas l'horloge.
        _mention += " · en diffusion depuis le " + _dpub.strftime("%d/%m/%Y")
    st.markdown(_couverture_feuillet_html(
        pub[0], pub[1], compact=True, lien=_lien, titre_haut=_mention),
        unsafe_allow_html=True)
    if st.button("📌 Marquer l'alerte comme lue", key="alerte_feuillet_lu_btn"):
        st.session_state["alerte_feuillet_lue"] = _cle
        marquer_carte_vue(_cle_lecteur, _carte_jour)
        st.rerun()


def _render_page_galerie(sub):
    """🖼️ GALERIE + (v7.9.1) — nouvelle rubrique de l'Espace de Prière avec
    2 sous-rubriques :
      • « Souvenirs » — les photos de notre marche ensemble (pèlerinages,
        prières mensuelles, moments d'équipe) ;
      • « Témoignages » — les grâces reçues, racontées par ceux qui les vivent.
    v7.27.0 — LA CHAÎNE VRAIE : le Service Communication pose (onglet
    « 🖼️ Galerie + » de son canal, avant « 🎵 Musique »), le diocèse valide
    au SAS et retire (« 📋 Contenu existant » du portail gestionnaire) ;
    ici la communauté lit. 🤫 Le principe « être une tombe » des intentions
    n'est pas touché : un témoignage n'entre ici qu'avec l'accord de celui
    qui le vit."""
    _rub = "souvenirs" if sub == "Souvenirs" else "temoignages"
    if _rub == "souvenirs":
        _titre, _sous = ("🏞️ Souvenirs",
                         "Les photos de notre marche ensemble — pèlerinages, prières "
                         "mensuelles, moments d’équipe.")
        _vide = ("🏞️ Aucun souvenir publié pour l’instant. Les photos des évènements "
                 "paraîtront ici dès leur publication par le diocèse.")
    else:
        _titre, _sous = ("💬 Témoignages",
                         "« Rendez grâce en toute occasion » — les grâces reçues, "
                         "racontées par ceux qui les vivent.")
        _vide = ("💬 Aucun témoignage publié pour l’instant. Les grâces reçues "
                 "racontées paraîtront ici, avec l’accord de ceux qui les vivent.")
    st.markdown(
        '<div style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
        ' padding:16px; border-radius:15px; text-align:center; margin:10px;'
        ' border:1px solid #FFD700;">'
        '<div style="color:#FFD700 !important; font-size:1.15rem; font-weight:bold;">'
        '🖼️ Galerie + — ' + html.escape(_titre) + '</div>'
        '<div style="color:#e8eaf6 !important; font-size:0.85rem; margin-top:5px;">'
        + html.escape(_sous) + '</div></div>', unsafe_allow_html=True)
    try:
        items = c.execute(
            """SELECT titre, texte, image_url, date_event, lieu, auteur_nom, date_publication
               FROM galerie_plus WHERE rubrique=?
               ORDER BY COALESCE(date_event, date_publication) DESC, id DESC""",
            (_rub,)).fetchall()
    except Exception:
        items = []
    if not items:
        st.info(_vide)
        return
    for (titre, texte, img, devt, lieu, auteur, dpub) in items:
        _meta = []
        _d = safe_date(devt or dpub)
        if _d:
            _meta.append("📅 " + _d.strftime("%d/%m/%Y"))
        if (lieu or "").strip():
            _meta.append("📍 " + str(lieu).strip())
        if (auteur or "").strip():
            _meta.append("✍️ " + str(auteur).strip())
        _corps = ""
        # v7.9.18 — PLUSIEURS PHOTOS par entrée (téléversement en un seul
        # envoi côté diocèse) : toutes les URLs sont affichées l'une après
        # l'autre, même style ; une entrée d'avant la v7.9.18 (une seule
        # URL) se rend exactement comme avant.
        for _u_gal in urls_galerie(img):
            # v7.9.19 — les photos rangées dans l'application (secours local
            # sans hébergeur) portent une adresse /app/static/… : elles
            # s'affichent exactement comme les photos hébergées.
            if (_u_gal.startswith("http") or _u_gal.startswith("/app/static/")
                    or _u_gal.startswith("app/static/")):
                _corps += ('<img src="' + html.escape(_u_gal) + '" alt="" '
                           'style="width:100%; max-width:560px; border-radius:10px; '
                           'display:block; margin:0 auto 10px auto; border:1px solid #C9A227;">')
        if (texte or "").strip():
            _corps += ('<div style="line-height:1.7; color:#1a1a1a; white-space:pre-wrap;">'
                       + html.escape(str(texte)) + '</div>')
        st.markdown(
            '<div style="background:#FFF9C4; border-radius:12px; padding:14px 16px;'
            ' margin:10px 6px; border-left:6px solid #C9A227;">'
            '<div style="color:#1A237E; font-weight:bold; font-size:1.02rem;">'
            + html.escape(titre or "…") + '</div>'
            + ('<div style="color:#4527a0; font-size:0.8rem; margin:2px 0 8px 0;">'
               + html.escape(" · ".join(_meta)) + '</div>' if _meta else "")
            + _corps + '</div>', unsafe_allow_html=True)
        st.markdown("", unsafe_allow_html=True)


def _assurer_table_intentions():
    """v7.8.14 — table des intentions confiées aux équipes (création douce).
    statut : 'recue' → 'en_priere' → 'archivee' (côté responsable d'équipe).
    v7.8.15 — colonne auteur_contact (WhatsApp / adresse mail du fidèle).
    v7.8.17 — pont vers la RÉPARATION CENTRALISÉE (database.verifier_reparer_
    intentions) : sonde de lecture + ALTER doux de CHAQUE colonne attendue +
    reconnexion si le cache de statements est périmé. Les bases distantes
    créées par un brouillon antérieur peuvent manquer de n'importe quelle
    colonne — plus seulement anonyme/auteur_contact."""
    verifier_reparer_intentions()


def _render_intentions_equipes(pid=None, equipe_membre_id=None, auteur_nom=None):
    """🙏 VOS INTENTIONS À UNE ÉQUIPE (v7.8.15) — présenté COMME LE DÉPLIANT :
    UN SEUL CADRE DORÉ (fond bleu nuit #121a45, liseré or #FFD700) englobant
    la bannière, les badges, l'expanseur « Choix de l'équipe » et tous les
    champs (les champs ont un liséré doré). Champs : Nom et Prénom*, Contact
    WhatsApp / Adresse mail*, Jour de naissance (1-31)*, Intention de
    prière* ; case d'acceptation (anti-spam) obligatoire.
    v7.9.0 — LA CHAÎNE DE PRIÈRE UNIVERSELLE : plus de case d'anonymat (le
    fidèle signe son intention) ; le JOUR DE NAISSANCE devient la clé
    discrète de la chaîne (il garantit que le fidèle ne priera jamais SA
    propre intention dans « 🕯️ Un jour, une dizaine ») ; après l'envoi, un
    appel « 📿 Prier ma dizaine maintenant » ouvre directement le livret pour
    porter l'intention du prochain. L'intention arrive DIRECTEMENT au
    responsable de l'équipe (onglet « 🙏 » de « 📌 Suivi et Agenda »), sans
    passer par le fil public ni par le diocèse.
    v7.9.3 — REMONTÉE + HARMONISATION : la rubrique quitte le fil
    d'actualité et se place JUSTE AVANT « 🕯️ Un jour, une dizaine » ; sa
    bannière reprend EXACTEMENT le langage visuel de cette dernière
    (dégradé #1A237E→#283593, liseré or 2 px, mêmes marges) pour un Accueil
    homogène.
    v7.26.3 — LA RUBRIQUE NE S'EFFACE PLUS (le mot de la maison : « Vos
    intentions à une équipe n'est toujours pas disponible », capture à
    l'appui) : jusqu'ici, un visiteur arrivé au niveau DIOCÈSE (sans QR de
    paroisse — ni ?p=, ni paroisse_origine) voyait la carte se taire en
    silence (`if not pid: return`) — la rubrique semblait « disparue » bien
    qu'elle fût dans le code. Désormais :
    ① paroisse du contexte d'abord (entrée par QR paroissial : ses équipes
       à elle, sans étiquette) ;
    ② sinon — ou si cette paroisse n'a encore aucune équipe — TOUTES les
       équipes du diocèse sont proposées, CHACUNE ÉTIQUETÉE DE SA PAROISSE
       (« Équipe Jean-Paul II — Saint-Joseph ») : l'intention part toujours
       chez l'équipe choisie, son responsable la reçoit dans « 📌 Suivi et
       Agenda → 🙏 », et la Zone du jour de SA paroisse la recueille (le
       sas paroissial lit l'équipe, jamais le lieu du visiteur) ;
    ③ si la base ne compte AUCUNE équipe du tout, la carte reste à l'œil
       avec sa bannière et un mot d'attente — elle ne s'efface plus jamais
       en silence."""
    _assurer_table_intentions()
    _eq_paroisse = []
    if pid:
        try:
            _eq_paroisse = c.execute("""SELECT e.id, e.nom_equipe, e.paroisse_id, p.nom
                                        FROM equipes e LEFT JOIN paroisses p
                                          ON e.paroisse_id = p.id
                                        WHERE e.paroisse_id=? ORDER BY e.nom_equipe""",
                                     (pid,)).fetchall()
        except Exception:
            _eq_paroisse = []
    equipes = _eq_paroisse
    _liste_diocese = False  # True = la liste porte sur TOUT le diocèse
    if not equipes:
        try:
            equipes = c.execute("""SELECT e.id, e.nom_equipe, e.paroisse_id, p.nom
                                   FROM equipes e LEFT JOIN paroisses p
                                     ON e.paroisse_id = p.id
                                   ORDER BY p.nom, e.nom_equipe""").fetchall()
            _liste_diocese = bool(equipes)
        except Exception:
            equipes = []
    if not equipes:
        # v7.26.3 — AUCUNE équipe dans toute la base : la carte reste
        # visible (la bannière d'or + le mot d'attente), fidèle à sa place
        # entre le dépliant et « 🕯️ Un jour, une dizaine ».
        st.markdown(
            '<div id="int-bann-carte" style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
            ' border:2px solid #FFD700; border-radius:15px; padding:16px;'
            ' text-align:center; margin:12px 10px;">'
            '<div class="dpl-titre-g" style="color:#FFD000 !important;'
            ' font-family:Georgia,serif !important; font-weight:bold !important;'
            ' font-size:clamp(1.05rem, 4.5vw, 1.25rem);">'
            '🙏 Vos intentions à une équipe</div>'
            '<div style="color:#ffffff; font-size:clamp(0.85rem, 3.6vw, 1rem);'
            ' margin-top:6px; line-height:1.6;">'
            'Confie à Notre Dame du Rosaire ton intention de prière<br>'
            'par le canal d’une équipe</div>'
            '<div style="display:inline-block; margin-top:9px; background:rgba(255,215,0,0.14);'
            ' border:1px dashed #FFD700; border-radius:20px; padding:6px 16px; max-width:94%;'
            ' color:#FFD000; font-size:0.78rem; line-height:1.65;">🕊️ Aucune équipe n’est '
            'encore ouverte aux intentions — revenez bientôt, la chaîne de prière vous attend.</div></div>',
            unsafe_allow_html=True)
        return
    # v7.26.3 — l'ÉTIQUETTE PAROISSIALE : hors contexte paroissial, chaque
    # équipe porte le nom de sa paroisse (le visiteur du diocèse choisit
    # en connaissance de cause) ; dans le contexte d'une paroisse, le nom
    # seul suffit — toutes viennent de la même maison.
    def _etiquette_equipe(_i):
        _e = equipes[_i]
        _pnom = str(_e[3]).strip() if len(_e) > 3 and _e[3] else ""
        if _liste_diocese and _pnom:
            return f"{_e[1]} — {_pnom}"
        return str(_e[1])
    # ── CSS du CADRE DORÉ (v7.8.15) : le container bordé (st.container
    # border=True) reçoit la classe .int-cadre-or par un mini-script (même
    # mécanisme que injecter_icone_pwa) — le CSS ne touche donc QUE ce cadre :
    # fond bleu nuit, expanseurs à liseré or, champs à liséré or.
    st.markdown('<style>'
        '.int-cadre-or [data-testid="stExpander"] { border:1.5px solid #C9A227'
        ' !important; border-radius:10px !important; background:rgba(255,215,0,0.07)'
        ' !important; }'
        '.int-cadre-or [data-testid="stExpander"] summary { color:#FFD000'
        ' !important; font-weight:600 !important; }'
        '.int-cadre-or input, .int-cadre-or textarea { border:1.5px solid #C9A227'
        ' !important; border-radius:8px !important; background:#0d1338 !important;'
        ' color:#ffffff !important; }'
        '.int-cadre-or input::placeholder, .int-cadre-or textarea::placeholder'
        ' { color:#8a93c9 !important; }'
        '.int-cadre-or div[data-baseweb="select"] > div { border:1.5px solid'
        ' #C9A227 !important; border-radius:8px !important; background:#0d1338'
        ' !important; color:#ffffff !important; }'
        '.int-cadre-or label, .int-cadre-or label p { color:#e8eaf6 !important; }'
        '.int-cadre-or [data-testid="stCaptionContainer"] p { color:#b8c0e8'
        ' !important; }'
        '.int-depliant-or summary { background:linear-gradient(135deg,#1A237E,'
        ' #4527a0) !important; text-align:center; border-radius:0 !important;'
        ' display:block !important; }'
        '.int-depliant-or summary p, .int-depliant-or summary div {'
        ' color:#FFD000 !important; font-weight:600 !important; }'
        '.int-depliant-or details { background:transparent !important; }'
        '/* v7.13.1 — le visage doré dès le premier rendu, même si le script'
        '   tarde : le cadre et le titre sont dorés par CSS (:has), et le'
        '   script hisse ensuite la carte complète en titre du dépliant. */'
        'div[data-testid="stExpander"]:has(#int-or-marker) { border:2px solid #FFD700'
        ' !important; border-radius:15px !important; background:#121a45 !important;'
        ' overflow:hidden; }'
        'div[data-testid="stExpander"]:has(#int-or-marker) summary {'
        ' background:linear-gradient(135deg,#1A237E,#4527a0) !important; }'
        'div[data-testid="stExpander"]:has(#int-or-marker) summary p {'
        ' color:#FFD000 !important; font-weight:600 !important; }'
        '/* v7.13.2 — une fois hissée dans le résumé, la bannière ne se trouve'
        '   plus sous .stMarkdown : sa règle dorée perdait face à la règle'
        '   blanche des summaries (plus spécifique). Or posé PAR IDENTIFIANT,'
        '   plus fort que tout, dès le premier rendu. */'
        '#int-bann-carte .dpl-titre-g { color:#FFD000 !important;'
        ' font-family:Georgia,serif !important; font-weight:bold !important; }'
        '</style>', unsafe_allow_html=True)
    # v7.9.17 — DEMANDE UTILISATRICE : la rubrique est CONTENUE DANS UN
    # DÉPLIANT, comme « 📿 Découvrez les Équipes du Rosaire ! ». L'expander
    # porte le titre ; le mini-script ci-dessous (marker int-or-marker)
    # habille l'EXPANDER lui-même (bordure + fond + summary dégradé).
    # v7.9.19 — DEMANDE UTILISATRICE : « est dans un expander pas dans un
    # dépliant, comme « 📿 Découvrez les Équipes du Rosaire ! », sous la
    # forme de carte lorsqu'elle est repliée » — la rubrique reste un
    # expander (pas le bloc details du dépliant de découverte), habillé
    # EXACTEMENT comme la carte du dépliant (même dégradé, même liseré or,
    # mêmes coins arrondis), et elle se présente REPLIÉE À L'ARRIVÉE : une
    # carte, qui s'ouvre d'un clic. La mini-ligne « cliquez pour déplier ▾ »
    # du dépliant de découverte est reprise (posée par le mini-script, qui
    # la retourne au clic) ; un formulaire soumis (messages de reprise
    # visibles) ou le CTA « 📿 Prier ma dizaine maintenant » la maintient
    # ouverte.
    # v7.27.5 — L'OUVERTURE NE SE PERD PLUS (le constat du cloud : au
    # choix de l'équipe, le menu se repliait ENCORE) : certaines versions
    # de Streamlit ne mémorisent pas l'état ouvert d'un expanseur sans
    # clé — au premier rerun (le clic du radio), il repartait fermé.
    # L'état ouvert vit désormais en SESSION : le choix de l'équipe pose
    # le drapeau int_choix_fait (callback on_change du radio, exécuté
    # AVANT le rerun) et l'expanseur est rendu OUVERT tant que le fidèle
    # n'a pas achevé son geste. Sur les versions qui mémorisent (1.67 et
    # 1.69 éprouvés au banc), rien ne change : le drapeau confirme
    # l'état déjà ouvert.
    _depl_int_ouvert = (bool(st.session_state.get("form_intention_equipe"))
                        or (st.session_state.get("int_derniere") is not None)
                        or bool(st.session_state.get("int_choix_fait")))
    with st.expander("🙏 Vos intentions à une équipe",
                     expanded=_depl_int_ouvert):
            st.markdown('<div id="int-or-marker"></div>', unsafe_allow_html=True)
            # ── BANNIÈRE (v7.9.3 — harmonisée avec « 🕯️ Un jour, une dizaine » :
            # même dégradé #1A237E→#283593, même liseré or de 2 px, même titre
            # dpl-titre-g) — tout est DANS le cadre doré
            st.markdown(
                '<div id="int-bann-carte" style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
                ' border:2px solid #FFD700; border-radius:15px; padding:16px;'
                ' text-align:center; margin:2px 4px 10px 4px;">'
                '<div class="dpl-titre-g" style="color:#FFD000 !important;'
                ' font-family:Georgia,serif !important; font-weight:bold !important;'
                ' font-size:clamp(1.05rem, 4.5vw, 1.25rem);">'
                '🙏 Vos intentions à une équipe</div>'
                '<div style="color:#ffffff; font-size:clamp(0.85rem, 3.6vw, 1rem);'
                ' margin-top:6px; line-height:1.6;">'
                'Confie à Notre Dame du Rosaire ton intention de prière<br>'
                'par le canal d\u2019une équipe</div>'
                '<div style="display:inline-block; margin-top:9px; background:rgba(255,215,0,0.14);'
                ' border:1px solid #FFD700; border-radius:20px; padding:6px 16px; max-width:94%;'
                ' color:#FFD000; font-size:0.78rem; line-height:1.65;">🤫 « Tu es le prochain'
                ' de l\u2019équipe qui prie pour toi. En retour, va dans « 🕯️ Un jour, une dizaine »'
                ' et confie ton prochain à la Vierge Marie : c\u2019est LA CHAÎNE DE PRIÈRE'
                ' UNIVERSELLE »</div></div>',
                unsafe_allow_html=True)
            _idx_def = 0
            if equipe_membre_id:
                for _i, _e in enumerate(equipes):
                    if _e[0] == equipe_membre_id:
                        _idx_def = _i
                        break
            # ── CHOIX DE L'ÉQUIPE : expanseur HORS formulaire — le choix est
            # mémorisé en session ; les champs restent dans le formulaire.
            # v7.27.4 — LE TITRE NE BOUGE PLUS (constat de tournage) : le
            # titre qui changeait à chaque choix refermait l'expanseur à
            # chaque rerun — Streamlit traite un titre nouveau comme un
            # widget nouveau, et l'état ouvert se perdait (il fallait le
            # déplier à la main pour continuer). Le titre est fixe ; le
            # choix se relit DANS l'expanseur, ligne dorée sous le radio.
            _idx_choisi = st.session_state.get("int_eq_choix")
            if not isinstance(_idx_choisi, int) or _idx_choisi < 0 or _idx_choisi >= len(equipes):
                st.session_state.pop("int_eq_choix", None)  # index obsolète
                _idx_choisi = _idx_def

            def _noter_choix_equipe():
                # v7.27.5 — le drapeau d'ouverture : posé AVANT le rerun
                # que déclenche le clic, il rouvre l'expanseur au tour
                # suivant — sur TOUTES les versions de Streamlit.
                st.session_state["int_choix_fait"] = True

            with st.expander("👥 Choix de l’équipe",
                             expanded=bool(st.session_state.get("int_choix_fait"))):
                st.radio("À quelle équipe confier votre intention ?",
                         list(range(len(equipes))), index=_idx_choisi,
                         format_func=_etiquette_equipe,
                         key="int_eq_choix", label_visibility="collapsed",
                         on_change=_noter_choix_equipe)
            # v7.26.3/v7.27.5 — l'étiquette complète (nom + paroisse hors
            # contexte paroissial) SORT de l'expanseur : le fidèle relit
            # son choix d'un œil, même si sa version de Streamlit referme
            # le « 👥 Choix de l'équipe » au rerun.
            if "int_eq_choix" in st.session_state:
                st.caption("🕊️ Équipe choisie : **"
                           + _etiquette_equipe(_idx_choisi) + "**")
            # ── v7.9.0 — CTA « à vous de prier » : après un envoi réussi, le
            # fidèle est invité à égrener SA dizaine immédiatement (la chaîne de
            # prière universelle) ; le clic ouvre directement le livret.
            if st.session_state.get("int_derniere") is not None:
                # v7.27.4 — CETTE PAGE N'EST PLUS VUE SI L'ESPACE EST NÉ :
                # l'envoi pose ?vis=… dans l'adresse et le rerun ouvre TOUT
                # SEUL l'espace personnel (le badge « 📿 Ta dizaine du jour »
                # y porte le mystère du jour). Le bloc ci-dessous ne parle
                # donc plus qu'au cas de repli — l'intention est partie, la
                # clé d'espace n'a pas pu naître (base injoignable) : le
                # fidèle prie quand même, ici, sans quitter le fil.
                _jn_cta = st.session_state["int_derniere"]
                st.markdown('<div style="background:rgba(255,215,0,0.10); border:1px dashed #FFD700;'
                            ' border-radius:10px; padding:10px 12px; margin:0 4px 10px 4px;'
                            ' text-align:center;">'
                            '<div style="color:#FFD000; font-weight:600;">🙏 Votre intention est'
                            ' partie — à vous de prier maintenant !</div>'
                            '<div style="color:#e8eaf6; font-size:0.85rem; margin-top:4px;">'
                            'Égrenez votre dizaine et portez l’intention du prochain dans'
                            ' la chaîne de prière universelle.</div></div>',
                            unsafe_allow_html=True)
                if st.button("📿 Prier ma dizaine maintenant", key="int_cta_dizaine",
                             type="primary", width="stretch"):
                    st.session_state["diz_jrnais"] = int(_jn_cta)
                    st.session_state["diz_ouvert"] = True
                    st.session_state["diz_page"] = 0
                    # v7.27.4 — le livret embarqué ici aussi : le même
                    # format que chez les membres, jamais le vieux livre.
                    st.session_state["diz_livret"] = True
                    # v7.27.5 — le N° méd. posé d'avance : le livret s'ouvre
                    # DIRECTEMENT au clic, sans passer par la couverture.
                    st.session_state["diz_num"] = (int(_jn_cta) - 20
                                                   if int(_jn_cta) > 20
                                                   else int(_jn_cta))
                    st.session_state.pop("int_derniere", None)
                    st.session_state.pop("flt_ouvert", None)  # un seul livre ouvert à la fois
                    st.rerun()
            with st.form("form_intention_equipe", clear_on_submit=False):
                # ── CHAMPS (liséré doré via CSS ci-dessus)
                st.markdown('<div style="color:#FFD000; font-size:0.85rem;'
                            ' margin:2px 2px 6px 2px;">« * » indique les champs'
                            ' obligatoires</div>', unsafe_allow_html=True)
                # Clés PAR GÉNÉRATION (v7.8.15) : les widgets d'un st.form ne se
                # resynchronisent pas au rerun → au succès, int_gen s'incrémente
                # et les champs renaissent NEUFS (vides), sans perdre la saisie
                # en cas de validation refusée (clear_on_submit reste False).
                _gen = st.session_state.get("int_gen", 0)
                _k = lambda b: b + "_" + str(_gen)
                if _k("int_nom") not in st.session_state and (auteur_nom or "").strip():
                    st.session_state[_k("int_nom")] = auteur_nom
                _nom = st.text_input("Nom et Prénom *", key=_k("int_nom"), max_chars=80,
                                     placeholder="Ex : N’guess KONÉ")
                _contact = st.text_input("Contact WhatsApp / Adresse mail *",
                                         key=_k("int_contact"), max_chars=120,
                                         placeholder="Ex : +225 07 00 00 00 00 ou nguekon@exemple.com")
                # v7.9.0 — JOUR DE NAISSANCE : clé discrète de la chaîne de prière.
                # Pré-rempli si le visiteur a déjà validé son jour au livret.
                _jn_pre = st.session_state.get("diz_jrnais")
                _jn_pre = _jn_pre if isinstance(_jn_pre, int) and 1 <= _jn_pre <= 31 else None
                _jour = st.number_input("Jour de naissance (1 - 31) *", min_value=1,
                                        max_value=31, value=_jn_pre, step=1,
                                        key=_k("int_jour"),
                                        help="Votre jour de naissance devient votre clé discrète "
                                             "dans la chaîne de prière universelle : c’est lui qui "
                                             "garantit que vous ne prierez jamais votre propre "
                                             "intention dans « 🕯️ Un jour, une dizaine ».")
                _txt = st.text_area("Intention de prière *", key=_k("int_txt"), height=110,
                                    max_chars=600,
                                    placeholder="Pour la santé de…, pour ma famille…, "
                                                "pour les vocations…")
                # v7.9.1 — retour de la case d'anonymat (demande user) : l'auteur
                # non signé reste inconnu du responsable (« Anonyme »), mais son
                # contact est quand même enregistré — c'est lui qui porte la règle
                # d'unicité (un numéro = une seule intention prise en charge).
                _anon = st.checkbox(
                    "🕊️ Rester anonyme (le responsable verra « Anonyme »)",
                    key=_k("int_anon"))
                _rgpd = st.checkbox(
                    "En envoyant cette intention, j’accepte que certaines données techniques "
                    "soient utilisées à des fins de sécurité et de lutte contre les envois "
                    "automatisés (spam) — voir la politique de confidentialité, en pied "
                    "de page.",
                    key=_k("int_rgpd"))
                if st.form_submit_button("📨 Confier cette intention", type="primary",
                                         width="stretch"):
                    _manque = []
                    if not (_nom or "").strip() and not _anon:
                        _manque.append("votre nom et prénom (ou cochez « 🕊️ Rester anonyme »)")
                    if not (_contact or "").strip():
                        _manque.append("un contact (WhatsApp ou adresse mail)")
                    if _jour is None:
                        _manque.append("votre jour de naissance (chiffre entre 1 et 31)")
                    if not (_txt or "").strip():
                        _manque.append("votre intention de prière")
                    if not _rgpd:
                        _manque.append("l’acceptation (case ☑) de la politique de confidentialité")
                    if _manque:
                        st.warning("Il manque : " + " ; ".join(_manque) + ".")
                    # v7.9.1 — UNICITÉ PAR NUMÉRO : un même numéro de téléphone ne
                    # peut pas porter 2 intentions prises en charge en même temps.
                    # v7.9.4 — le message parle au cœur (date + Matthieu 7.12) :
                    # ni leçon, ni mécanisme — la chaîne ne se brise pas.
                    elif contact_en_priere(_contact):
                        _d_emit = date_intention_en_priere(_contact)
                        _depuis = _d_emit.strftime("%d/%m/%Y") if _d_emit else ""
                        st.warning("📿 Tu es déjà porté(e) en prière"
                                   + (f" depuis le {_depuis}" if _depuis else "")
                                   + ". Ne brise pas la CHAÎNE DE PRIÈRE. Continue de méditer "
                                   "ta dizaine à CAUSE DE TON PROCHAIN.\n\n"
                                   "Matthieu 7.12 : « Faites pour les autres tout ce que vous "
                                   "voudriez qu’ils fassent pour vous, car c’est là tout "
                                   "l’enseignement de la Loi et des prophètes.»")
                    else:
                        _i = st.session_state.get("int_eq_choix")
                        if not isinstance(_i, int) or not (0 <= _i < len(equipes)):
                            _i = 0
                        _eq = equipes[_i]
                        _auteur = ("Anonyme" if _anon
                                   else (_nom or "").strip() or "Visiteur de l’Espace de Prière")
                        # v7.8.16 — envoi blindé : une micro-coupure vers la base
                        # (Turso) affiche un message doux et CONSERVE la saisie au
                        # lieu de faire planter toute la page ; le fidèle peut
                        # réessayer d'un clic sans rien retaper.
                        _err_envoi = False
                        try:
                            c.execute("""INSERT INTO intentions_equipes
                                         (equipe_id, texte, auteur_nom, auteur_contact, anonyme,
                                          jour_naissance, statut, date_soumission)
                                         VALUES (?, ?, ?, ?, ?, ?, 'recue', ?)""",
                                      (_eq[0], _txt.strip(), None if _anon else _auteur,
                                       (_contact or "").strip(),
                                       1 if _anon else 0, int(_jour), date.today().isoformat()))
                            # v7.13.4 — l'id de l'intention (pour l'espace visiteur)
                            _id_intention = None
                            try:
                                _r_id = c.execute("""SELECT id FROM intentions_equipes
                                                     WHERE auteur_contact=?
                                                     ORDER BY id DESC LIMIT 1""",
                                                  ((_contact or "").strip(),)).fetchone()
                                _id_intention = _r_id[0] if _r_id else None
                            except Exception:
                                _id_intention = None
                            commit_and_sync()
                            # v7.9.4 — LA ZONE DU JOUR : l'intention confiée aujourd'hui
                            # y est recueillie ; v7.9.10 — le SAS : la paroisse est notée
                            # sur la ligne (le sas paroissial la reconnaît d'emblée).
                            verser_intention_du_jour(_txt.strip(), auteur_nom=None if _anon else _auteur,
                                                     auteur_contact=(_contact or "").strip(),
                                                     anonyme=_anon, jour_naissance=int(_jour),
                                                     equipe_id=_eq[0],
                                                     paroisse_id=(_eq[2] if len(_eq) > 2 else None))
                        except Exception:
                            _err_envoi = True
                            st.error("⚠️ L’envoi n’a pas pu aboutir (connexion instable "
                                     "vers la base de données). Merci de réessayer dans "
                                     "quelques instants — votre saisie est conservée.")
                        if not _err_envoi:
                            st.session_state["int_gen"] = _gen + 1  # champs renaissent vides
                            for _b in ("int_nom", "int_contact", "int_txt", "int_jour", "int_rgpd"):
                                st.session_state.pop(_b + "_" + str(_gen), None)
                            # v7.9.0 — le jour de naissance devient l'identité de
                            # chaîne du fidèle (il ne priera jamais sa propre
                            # intention) et le CTA « prier ma dizaine » s'affiche.
                            st.session_state["diz_jrnais"] = int(_jour)
                            # v7.12.0 — l'abonnement push de CE téléphone connaît
                            # désormais son jour de naissance (les rondes sauront).
                            try:
                                push_abonnement_note_jrnais(_cle_lecteur_pdr(), int(_jour))
                            except Exception:
                                pass
                            # v7.13.4 — L'ESPACE PERSONNEL DU VISITEUR (21 jours) :
                            # sa clé naît à l'envoi ; le lien apparaîtra sous la
                            # carte dorée. Si l'ouverture n'a pas pu être notée,
                            # rien ne bloque : l'intention est déjà en sécurité.
                            try:
                                from database import espace_visiteur_creer as _evc
                                _cle_vis = _evc(nom=None if _anon else _auteur,
                                                contact=(_contact or "").strip(),
                                                jrnais=int(_jour),
                                                intention_id=_id_intention,
                                                equipe_id=_eq[0],
                                                paroisse_id=(_eq[2] if len(_eq) > 2 else None))
                            except Exception:
                                _cle_vis = None
                            if _cle_vis:
                                st.session_state["vis_cle_nouvelle"] = _cle_vis
                                # v7.27.4 — LA PORTE DU LENDEMAIN : l'appareil
                                # retient la clé de l'espace qu'il vient
                                # d'ouvrir — demain, sans le lien sous la
                                # main, l'Accueil le reconnaîtra (carte
                                # « Ton espace personnel t'attend ») et les
                                # rondes 🔔 ramèneront directement chez lui.
                                try:
                                    visiteur_appareil_noter(_cle_lecteur_pdr(),
                                                            str(_cle_vis))
                                except Exception:
                                    pass
                            if _cle_vis:
                                # v7.27.4 — LA PAGE S'OUVRE TOUTE SEUL SUR SON
                                # ESPACE (préconisation de la maison) : la clé
                                # voyage dans l'adresse (?espace=1&vis=…) et le
                                # rerun pose le fidèle devant son espace — son
                                # intention relue, son badge « 📿 Ta dizaine du
                                # jour » au mystère du jour, 21 jours ouverts.
                                # L'adresse RESTE la clé : un favori, un
                                # « Ajouter à l'écran d'accueil », et l'espace
                                # vit sans rien d'autre.
                                try:
                                    st.query_params["espace"] = "1"
                                    st.query_params["vis"] = str(_cle_vis)
                                    st.session_state.pop("int_derniere", None)
                                except Exception:
                                    st.session_state["int_derniere"] = int(_jour)
                            else:
                                # repli (clé non née) : le fil reste la maison,
                                # l'invitation « à vous de prier » s'affiche.
                                st.session_state["int_derniere"] = int(_jour)
                            st.session_state["flash_success"] = (
                                # v7.26.3 — l'étiquette complète (nom + paroisse
                                # hors contexte paroissial) dans le message.
                                "🙏 Votre intention a été confiée à " + _etiquette_equipe(_i)
                                + ". Elle arrive directement au responsable — elle sera portée "
                                "en prière, en toute confidentialité. 📿 À vous maintenant : "
                                "égrenez une dizaine et porter en prière votre prochain — c’est LA "
                                "CHAÎNE DE PRIÈRE UNIVERSELLE.")
                            st.rerun()
            # ── Mini-script (dernier élément du dépliant, remonte au bloc puis à
            # l'EXPANDER) : l'habillage doré (bordure, fond, ombre) se pose sur
            # l'expander lui-même (classe .int-depliant-or → summary dégradé via
            # le CSS ci-dessus) et le bloc interne garde la classe
            # .int-cadre-or (champs à liséré or). Comme injecter_icone_pwa :
            # tourne à chaque rerun, iframe invisible.
            # v7.9.19 — le mini-script ajoute AUSSI la mini-ligne du dépliant
            # de découverte (« cliquez pour déplier ▾ » / « cliquez pour
            # replier ▴ ») sous le titre, retournée à chaque clic.
            # v7.13.1 — le script est PATIENT : il réessaie jusqu'à 10 s
            # (le DOM de l'expander monte de façon asynchrone) et le CSS
            # :has ci-dessus garantit déjà le visage doré entre-temps.
            # v7.8.16 — via stcompat (st.iframe) : height=0 est borné à 1 px.
            try:
                _comp_html(
                    "<script>(function(){"
                    "var d=window.parent.document;"
                    "var essais=0;"
                    "function poser(){"
                    "essais++;"
                    "var m=d.getElementById('int-or-marker');"
                    "if(!m){ if(essais<50){ setTimeout(poser, 200); } return; }"
                    "var w=m.closest('div[data-testid=\"stVerticalBlock\"]'); if(!w) return;"
                    "w.classList.add('int-cadre-or');"
                    "var e=m.closest('div[data-testid=\"stExpander\"]')"
                    "||m.closest('details[data-testid=\"stExpander\"]')||w;"
                    "e.style.border='2px solid #FFD700';"
                    "e.style.borderRadius='15px';"
                    "e.style.overflow='hidden';"
                    "e.style.background='#121a45';"
                    "e.style.boxShadow='0 4px 14px rgba(0,0,0,0.35)';"
                    "e.classList.add('int-depliant-or');"
                    "w.style.padding='10px 6px';"
                    "var dt=e.querySelector('details')||e;"
                    "var s=e.querySelector('summary');"
                    "if(s){"
                    "var b=d.getElementById('int-bann-carte');"
                    "if(!b){ if(essais<50){ setTimeout(poser, 200); } return; }"
                    "if(b && b.parentElement!==s){"
                    "b.style.border='none';"
                    "b.style.borderBottom='2px solid #FFD700';"
                    "b.style.borderRadius='0';"
                    "b.style.margin='0';"
                    "s.appendChild(b);}"
                    "var p=s.querySelector('p');"
                    "if(p){p.style.display='none';}"
                    "var cons=s.querySelector('.int-consigne');"
                    "if(!cons){"
                    "cons=d.createElement('div');"
                    "cons.className='int-consigne';"
                    "cons.style.cssText='width:100%; color:#e8eaf6 !important;"
                    " font-size:0.78rem; font-weight:normal !important;"
                    " text-align:center; padding:4px 0 12px 0;';"
                    "s.appendChild(cons);"
                    "s.style.display='block';}"
                    "var maj=function(){"
                    "var ouvert=dt.hasAttribute('open');"
                    "cons.textContent= ouvert ? 'cliquez pour replier ▴' :"
                    " 'cliquez pour déplier ▾';};"
                    "maj();"
                    "s.addEventListener('click', function(){ setTimeout(maj, 60); });"
                    "}else{ if(essais<50){ setTimeout(poser, 200); } }"
                    "}"
                    "poser();})();</script>", height=0)
            except Exception:
                pass


def _carte_vidéo_a_la_demande():
    """🛕 VIDÉO À LA DEMANDE (v7.9.17 ; nom d'aujourd'hui v7.9.20) — la vidéo
    YouTube de la chaîne « Équipes du Rosaire Grand-Bassam », ouverte juste
    avant le pied de page tant que LIEN_YOUTUBE_VIDÉO_A_LA_DEMANDE (en tête
    de module) est renseigné.
    Lecteur incorporé responsive (16:9, même mécanique que la playlist du
    contexte paroissial) + lien d'ouverture directe sur YouTube."""
    _url = str(LIEN_YOUTUBE_VIDÉO_A_LA_DEMANDE or "").strip()
    if not _url:
        return
    _m = re.search(r"(?:youtu\.be/|v=|shorts/|embed/)([A-Za-z0-9_-]{6,})", _url)
    if not _m:
        return
    _src = "https://www.youtube.com/embed/" + _m.group(1) + "?rel=0"
    st.markdown(
        '<div style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
        ' border:2px solid #FFD700; border-radius:15px; padding:16px;'
        ' text-align:center; margin:10px;">'
        '<div class="dpl-titre-g" style="font-size:clamp(1.05rem, 4.5vw, 1.25rem);">'
        '🛕 Vidéo à la demande</div>'
        '<div style="color:#ffffff; font-size:clamp(0.85rem, 3.6vw, 1rem);'
        ' margin-top:6px; line-height:1.6;">'
        'Regardez la vidéo à la demande sur la chaîne des Équipes du Rosaire —'
        ' Diocèse de Grand-Bassam</div>'
        '<div style="position:relative; width:100%; padding-top:56.25%;'
        ' border-radius:12px; overflow:hidden; border:1px solid #FFD700;'
        ' margin:12px 0 0 0;">'
        '<iframe src="' + _src + '" title="Vidéo à la demande"'
        # v7.10.1 — CHARGEMENT PARESSEUX : le lecteur ne se réveille que
        # quand le fidèle descend le voir — l'arrivée dans l'Espace et la
        # navigation ne l'attendent plus (la lenteur ressentie à l'ouverture).
        ' loading="lazy"'
        ' style="position:absolute; top:0; left:0; width:100%; height:100%;'
        ' border:none;" allow="encrypted-media; picture-in-picture"'
        ' allowfullscreen></iframe></div>'
        '<a href="' + html.escape(_url) + '" target="_blank" rel="noopener"'
        ' style="display:inline-block; margin-top:10px; background:rgba(255,215,0,0.14);'
        ' border:1px solid #FFD700; border-radius:20px; padding:6px 16px;'
        ' color:#FFD000; text-decoration:none; font-size:0.8rem;'
        ' max-width:94%;">🎬 Ouvrir la vidéo sur YouTube</a></div>',
        unsafe_allow_html=True)


def _carte_cotisation_membre(membre):
    """v7.14.2 — « Abonnement - Réabonnement » : LA CARTE QUI CONNAÎT SON
    MEMBRE, posée sur l'accueil entre la mémoire des dizaines et la berge.
    La personnalisation demandée par le diocèse : l'équipe dit adulte/jeune
    (hors équipe Jeune / équipe Jeune), la mention « NOUVEAU » du champ
    « Statut » dit abonnement/réabonnement — et chaque situation a SON
    titre (« ⏳ Rappel - Réabonnement » pour celui qui se réabonne,
    « ⏳ Information - Abonnement » pour le nouveau), SON montant, SON
    échéance (délai de rigueur du 15/12/2026 pour les réabonnements,
    31/12/2026 pour les nouveaux) et le même chemin de paiement chez le
    responsable d'équipe. À jour : carte verte, numéro de reçu, reçu PDF
    téléchargeable — l'échéance suit alors la nature du reçu posé. Ici, on
    ne PAIE pas, on SAIT où on en est. Le membre tuple porte :
    id, nom, prenom, matloc, whatsapp, adhesion, photo, n° méditation,
    équipe, paroisse, equipe_id, paroisse_id."""
    from components import recu_cotisation_pdf, COTIS_MODES
    if not membre:
        return
    _mid = membre[0]
    _annee = get_periode_pastorale()[0]
    _reglages = cotis_parametres_lire()
    try:
        _recu = c.execute("""SELECT numero_recu, montant, type_abonnement,
                                    date_paiement, mode_paiement, origine, enregistre_par,
                                    montant_attendu
                             FROM abonnements
                             WHERE membre_id=? AND annee_debut=? AND statut='paye'""",
                          (_mid, _annee)).fetchone()
    except Exception:
        _recu = None

    # v7.14.2 — l'échéance qui S'AFFICHE suit la nature de l'abonnement :
    # réabonnement (délai de rigueur) ou abonnement des nouveaux.
    _ech_cle = ("cotis_echeance_abo"
                if (_recu and (_recu[2] or "") == "abonnement")
                else "cotis_echeance")
    _echeance_aff = str(_reglages.get(_ech_cle, "2026-12-15"))
    try:
        _d_ech = date.fromisoformat(_echeance_aff)
        _echeance_aff = _d_ech.strftime("%d/%m/%Y")
        _ech_passee = date.today() > _d_ech
    except Exception:
        _ech_passee = False

    if _recu:
        # v7.14.3 — le numéro manquant se remplit tout seul : un paiement
        # posé « payé » sans reçu numéroté (lignes d'avant la caisse,
        # chemin « ✏️ ») reçoit son numéro la première fois où la carte le
        # relit — une seule fois, jamais renuméroté après.
        if not _recu[0]:
            cotis_recu_numero_attribuer(_mid, _annee)
            _recu = c.execute("""SELECT numero_recu, montant, type_abonnement,
                                        date_paiement, mode_paiement, origine, enregistre_par,
                                        montant_attendu
                                 FROM abonnements
                                 WHERE membre_id=? AND annee_debut=? AND statut='paye'""",
                              (_mid, _annee)).fetchone() or _recu
        # v7.14.3 — la carte dit LA NATURE DE L'OPÉRATION (« ✅ Abonnement —
        # à jour » / « ✅ Réabonnement — à jour »), la ligne ne montre que
        # ce que le diocèse a demandé : nature · année · montant · date.
        _nature = "Abonnement" if _recu[2] == "abonnement" else "Réabonnement"
        _mont_txt = f"{int(_recu[1] or 0):,}".replace(",", " ")
        _d_p = safe_date(_recu[3])
        _d_aff = _d_p.strftime("%d/%m/%Y") if _d_p else (_recu[3] or "")
        _ligne_recu = (f'🧾 Reçu n° <b>{_recu[0]}</b>' if _recu[0]
                       else '🧾 Reçu n° en cours d\'attribution — repasse dans un instant')
        # v7.21.6 — LE VERSEMENT PARTIEL SE DIT SUR LA CARTE : le membre voit
        # ce qu'il a versé, ce qui reste — et le reçu porte la même vérité.
        _att_carte = (_recu[7] if len(_recu) > 7 else None)
        _vers_carte = int(_recu[1] or 0)
        _partiel_carte = (_att_carte is not None
                          and _vers_carte < int(_att_carte))
        _recu_pdf = (recu_cotisation_pdf(
            {"numero_recu": _recu[0], "montant": _recu[1],
             "type_abonnement": _recu[2], "date_paiement": _recu[3],
             "annee_debut": _annee, "mode_paiement": _recu[4],
             "nom": membre[1], "prenom": membre[2], "matloc": membre[3],
             "equipe": membre[8], "paroisse": membre[9],
             "enregistre_par": _recu[6], "origine": _recu[5],
             "montant_attendu": _att_carte},
            porteur=_reglages.get("cotis_porteur"),
            echeance_iso=str(_reglages.get(_ech_cle)))
            if _recu[0] else None)
        # v7.27.1 — LA FENÊTRE DES SEPT JOURS (la demande de la maison) :
        # la grande carte verte campe SEPT JOURS après l'émission du reçu
        # (`cree_le`, sinon sa date), puis une ligne compacte prend le
        # relais. Le versement partiel ne dort jamais : il attend son
        # complément, la carte reste tant qu'il reste à régler.
        # v7.28.2 — LE GREFFON REVIENT : la fusion du 24/12 l'avait laissé
        # sur la berge de l'atelier — depuis v7.27.4, la grande carte
        # campait à jamais.
        _lim_carte = datetime.now() - timedelta(days=7)
        _inst_carte = ((_recu[8] if len(_recu) > 8 and _recu[8] else _recu[3])
                       or "")
        try:
            _fraiche_carte = (datetime.fromisoformat(str(_inst_carte))
                              >= _lim_carte)
        except Exception:
            try:
                _fraiche_carte = (date.fromisoformat(str(_inst_carte)[:10])
                                  >= (date.today() - timedelta(days=7)))
            except Exception:
                _fraiche_carte = False
        if _partiel_carte:
            _reste_carte = int(_att_carte) - _vers_carte
            _att_txt = f"{int(_att_carte):,}".replace(",", " ")
            _reste_txt = f"{_reste_carte:,}".replace(",", " ")
            st.markdown(
                '<div style="background:linear-gradient(135deg,#fff8e1 0%,#ffe0b2 100%);'
                ' border:1.5px solid #ffb300; border-radius:15px; padding:16px;'
                ' margin:10px;">'
                f'<div style="color:#e65100; font-size:1.08rem; font-weight:bold;">🟡 {_nature} — versement partiel</div>'
                '<div style="color:#bf360c; font-size:0.9rem; margin-top:6px; line-height:1.65;">'
                f'Déjà versé : <b>{_mont_txt} FCFA</b> sur {_att_txt} FCFA'
                f' · reste <b>{_reste_txt} FCFA</b> à régler à ton responsable'
                f' · dernier versement le {_d_aff}<br>'
                f'{_ligne_recu}</div>'
                '</div>', unsafe_allow_html=True)
        elif _fraiche_carte:
            st.markdown(
                '<div style="background:linear-gradient(135deg,#e8f5e9 0%,#c8e6c9 100%);'
                ' border:1.5px solid #66bb6a; border-radius:15px; padding:16px;'
                ' margin:10px;">'
                f'<div style="color:#1b5e20; font-size:1.08rem; font-weight:bold;">✅ {_nature} — à jour</div>'
                '<div style="color:#2e7d32; font-size:0.9rem; margin-top:6px; line-height:1.65;">'
                f'{_nature} · année pastorale {get_periode_pastorale()[0]}/{get_periode_pastorale()[0] + 1}'
                f' · {_mont_txt} FCFA · payée le {_d_aff}<br>'
                f'{_ligne_recu}</div>'
                '</div>', unsafe_allow_html=True)
        else:
            # v7.27.1 — LA LIGNE COMPACTE DES SEPT JOURS PASSÉS : la bonne
            # nouvelle a fait son temps de vérification ; l'année reste dite,
            # en une ligne fine, et le reçu ne quitte jamais la maison — il
            # se télécharge ici comme avant, et vit dans « 💰 État de mes
            # cotisations » (les archives le dorment versement par
            # versement).
            st.markdown(
                '<div style="background:#e8f5e9; border:1px solid #a5d6a7;'
                ' border-radius:10px; padding:8px 12px; margin:10px;'
                ' color:#1b5e20; font-size:0.86rem; line-height:1.6;">'
                f'✅ {_nature} — à jour · année pastorale '
                f'{get_periode_pastorale()[0]}/{get_periode_pastorale()[0] + 1}'
                f' · {_mont_txt} FCFA · payée le {_d_aff} · {_ligne_recu}</div>',
                unsafe_allow_html=True)
        if _recu_pdf:
            st.download_button("🧾 Mon reçu numéroté (PDF)",
                               data=_recu_pdf,
                               file_name=f"recu_{_recu[0]}.pdf",
                               mime="application/pdf",
                               key=f"cotis_recu_pdf_{_annee}")
        st.caption("🧾 Scanne le QR du reçu (ou ouvre son lien) : l'écran public "
                   "confirme son authenticité — un reçu inventé ne vérifie rien.")
        if not _partiel_carte:
            if _fraiche_carte:
                st.caption("🕊️ Cette carte campe sept jours après l'émission du "
                           "reçu, le temps de vérifier tranquille — puis une ligne "
                           "compacte prend le relais, ton reçu reste téléchargeable "
                           "ici.")
            else:
                st.caption("🕊️ La grande carte des sept jours est passée : ton reçu "
                           "reste téléchargeable ici, et le détail de l'année vit "
                           "dans « 💰 État de mes cotisations ».")
    else:
        # v7.14.2 — LA PERSONNALISATION : une seule ligne de tarif par
        # carte, celle du membre qui la lit ; les deux échéances de
        # l'année pastorale (la différence est normale — le diocèse le dit
        # lui-même) ; le fond quitte le jaune pour le violet foncé du pied
        # de page, liseré et titres dorés — les boutons dorés du web
        # gardent leur éclat sur cette nuit-là.
        _cat = cotis_categorie_membre(_mid)
        _nouveau = cotis_membre_nouveau(_mid)
        _m_nat = int(_reglages.get("cotis_montant_" + _cat
                                   + ("_abo" if _nouveau else "_reab"), 5000))
        _m_txt = f"{_m_nat:,}".replace(",", " ")
        # v7.14.2 — l'échéance se recalcule pour LA NATURE DU MEMBRE (sans
        # reçu posé, la clé globale ci-dessus sert au seul reçu) : les
        # nouveaux regardent le 31/12, les anciens le délai de rigueur.
        # v7.16.9 — L'ÉCHÉANCE EFFECTIVE : un report accordé par la caisse
        # répond avant la date butoir du diocèse — la carte porte la date
        # reportée et le dit (« Report accordé »).
        _rep_abo = cotis_report_abo_lire(_mid, _annee)
        _echeance_aff = (str(_rep_abo["echeance_reportee"]) if _rep_abo
                         else str(_reglages.get(
                             "cotis_echeance_abo" if _nouveau else "cotis_echeance",
                             "2026-12-15")))
        try:
            _d_ech = date.fromisoformat(_echeance_aff)
            _echeance_aff = _d_ech.strftime("%d/%m/%Y")
            _ech_passee = date.today() > _d_ech
        except Exception:
            _ech_passee = False
        if _nouveau:
            _titre = "⏳ Information - Abonnement"
            _ligne_mont = f'📝 Abonnement <b>{_m_txt}</b> FCFA'
            _ligne_ech = (("🗓️ Report accordé — à régler au plus tard le <b>" + _echeance_aff + "</b>")
                          if (_rep_abo and not _ech_passee) else
                          ('⏰ Le ' + _echeance_aff + ' est passé — va voir ton responsable dès aujourd&#39;hui.'
                           if _ech_passee else
                           '🗓️ À régler au plus tard le <b>' + _echeance_aff + '</b>'))
            _badge_mention = ('<div style="display:inline-block; background:rgba(255,215,0,0.14);'
                              ' border:1px solid #FFD700; border-radius:9px; padding:3px 10px;'
                              ' margin-top:9px; color:#FFD000; font-size:0.8rem;">'
                              '🌱 Mention « Nouveau » — première année dans la base</div>')
        else:
            _titre = "⏳ Rappel - Réabonnement"
            _ligne_mont = f'🔄 Réabonnement <b>{_m_txt}</b> FCFA'
            _ligne_ech = (("🗓️ Report accordé — à régler au plus tard le <b>" + _echeance_aff + "</b>")
                          if (_rep_abo and not _ech_passee) else
                          ('⏰ Le délai de rigueur du ' + _echeance_aff + ' est passé — va voir ton responsable dès aujourd&#39;hui.'
                           if _ech_passee else
                           '🗓️ À régler au plus tard le <b>' + _echeance_aff + '</b> délai de rigueur'))
            _badge_mention = ""
        st.markdown(
            '<div style="background:linear-gradient(165deg,#241042 0%,#3B1177 55%,#4A148C 100%);'
            ' border:2px solid #FFD700; border-radius:15px; padding:16px; margin:10px;">'
            '<div style="color:#FFD000; font-size:1.08rem; font-weight:bold;">' + _titre + '</div>'
            '<div style="color:#e6dcf7; font-size:0.92rem; margin-top:6px; line-height:1.75;">'
            f'Année pastorale {_annee} - {_annee + 1}<br>'
            + _ligne_mont + '<br>'
            + _ligne_ech + '<br>'
            '💼 Paie auprès de ton responsable d&#39;équipe — en espèces ou en mobile '
            'money (Wave, Orange Money) : il note ton paiement et t&#39;édite ton '
            'reçu numéroté immédiatement.<br>'
            + _badge_mention + '</div></div>',
            unsafe_allow_html=True)
        st.caption("💳 Le paiement direct par Wave s'ouvrira bientôt ici — "
                   "en attendant, la caisse de ton équipe te reçoit.")


def _dues_expeditions_membre(_lignes):
    """v7.16.5 — LES EXPÉDITIONS DUES (la Note de la maison, point 1 :
    « toute expédition d'une trésorerie, qu'importe sa provenance
    hiérarchique, est un dû ») : les lignes pas encore réglées, quelle que
    soit la trésorerie qui les a posées — sauf les « à choix » ÉTEINTES
    (minuit après leur échéance passé) : elles disparaissent seules, sans
    un geste, de l'état comme de la dette. Retourne les lignes dans
    l'ordre du registre (du plus récent au plus ancien)."""
    _dues = []
    for _l in (_lignes or []):
        if (_l[8] if len(_l) > 8 else False):
            continue   # réglée — elle vit dans les archives
        _texp = (str(_l[10]).strip().lower()
                 if (len(_l) > 10 and _l[10]) else "obligatoire")
        if _texp not in ("obligatoire", "choix"):
            _texp = "obligatoire"
        if _texp == "choix" and not cotis_div_echeance_vivante(
                _l[11] if len(_l) > 11 else None):
            continue   # à choix éteinte — disparue seule
        _dues.append(_l)
    return _dues


def _suite_declaration_membre(dest_code, aut_etat, aut2_etat=None):
    """v7.18.0 → v7.19.0 — LA SUITE DU BADGE AMBRE du membre, au mot juste
    selon la destination et l'état de la CHAÎNE d'autorisation : chez sa
    maison, le mot d'antan ; au-delà, les autorisations se disent dans
    leur ordre — l'équipe d'abord (« ⏳ »), puis le responsable paroissial
    (vers le diocèse, la porte armée « ⏳ »), puis l'accord complet (« ✋ »),
    ou d'antan sans état."""
    _d = str(dest_code or "").strip().lower()
    _a = str(aut_etat or "").strip().lower()
    _a2 = str(aut2_etat or "").strip().lower()
    if _d == "paroisse":
        if _a == "attente":
            return (" — ⏳ l'autorisation de ta responsable d'équipe attend : "
                    "la caisse de la paroisse confirmera après son ✋")
        if _a == "accordee":
            return " — ✋ autorisée : la caisse de la paroisse confirmera"
        return " — la caisse de la paroisse confirme"
    if _d == "diocese":
        if _a == "attente":
            return (" — ⏳ l'autorisation de ta responsable d'équipe attend : "
                    "le responsable de ta paroisse puis la caisse du "
                    "diocèse suivront après")
        if _a == "accordee" and _a2 == "attente":
            return (" — ⏳ l'autorisation du responsable de ta paroisse "
                    "attend : la caisse du diocèse confirmera après son ✋")
        if _a == "accordee":
            return " — ✋ autorisée : la caisse du diocèse confirmera"
        return " — la caisse du diocèse confirme"
    return " — ta responsable d'équipe confirme"


def _etat_cotisations_membre(membre, _du=None):
    """v7.16.0 — « 💰 État de mes cotisations » : LE REGISTRE DU MEMBRE,
    posé en face de « 👤 Mon profil » sur la même ligne.
    v7.16.5 — LA NOTE DE LA MAISON RÉORGANISE L'ÉTAT EN TROIS ZONES :
    — LES DUS, LIGNE PAR LIGNE (point 1) : toute expédition d'une
      trésorerie, qu'importe sa provenance hiérarchique, est un dû ; elle
      s'affiche ligne après ligne, chacune avec son bouton « Régler » — le
      membre DÉCLARE son versement (mode + « Reçu par ») et la trésorerie
      CONFIRME dans sa maison « 💰 Versement » (le registre ne dit réglé
      que par elle) ; les « à choix » (point 2) s'affichent jusqu'à minuit
      après leur échéance puis disparaissent seules ; la mensuelle et
      l'abonnement suivent le même mode (obligatoire — affichés jusqu'au
      règlement) ; « 💰 Tout régler » campe au bout du « Total dû à ce
      jour » ; la RELANCE, elle, n'est pas une expédition : elle
      n'apparaît jamais ici (point 4) — ses canaux sont ailleurs ;
    — LES RÉGLÉS DES DERNIÈRES 24 HEURES (point 5) : ce qui vient d'être
      confirmé reste trois jours sous les yeux, le temps de vérifier
      tranquillement — puis rejoint les archives ;
    — LES ARCHIVES (point 5) : le registre de l'année, versement par
      versement — date · précision · montant · mode · « Reçu par »
      (v7.16.4) — replié dans SON EXPANDER (v7.16.8) : le tiroir s'ouvre
      quand on veut, il ne dérange pas la lecture des dues ; où les
      réglés dorment après leurs trois jours. Le tableau des cotisations
      mensuelles y reste retiré (v7.16.4, demande de la maison).
    La ligne en attente garde son vert « ⏳ à régler » ; le « Total dû à
    ce jour » garde ses trois dettes (mensuelle écoulée, abonnement,
    autres catégories vivantes). Pas de reçu numéroté ici pour le
    registre : le reçu reste réservé à l'abonnement annuel.
    v7.23.0 — LE REGISTRE DIT À QUI IL APPARTIENT : l'identité du membre
    (nom, MatLoc, équipe, paroisse) campe en tête du registre — la page
    ne peut plus être confondue avec celle d'un autre."""
    if not membre:
        return
    _mid = membre[0]
    _annee = get_periode_pastorale()[0]
    _etat = cotis_div_etat(_mid, _annee)
    _reglages_div = cotis_div_parametres_lire()
    if _du is None:
        _du = cotis_div_total_du(_mid, _annee)
    _modes_lbls = {"especes": "💵 Espèces", "wave": "🌊 Wave",
                   "orange_money": "📱 Orange Money", "mtn_momo": "🟡 MTN MoMo",
                   "autre": "💳 Autre"}

    def _fr(_n):
        return f"{int(_n):,}".replace(",", " ")

    def _fr_liste(_lst):
        if not _lst:
            return ""
        if len(_lst) == 1:
            return _lst[0]
        return ", ".join(_lst[:-1]) + " et " + _lst[-1]

    st.caption(f"Année pastorale {_annee} - {_annee + 1} — noté par ta "
               "responsable d'équipe")
    # v7.23.0 — LE REGISTRE DIT À QUI IL APPARTIENT (l'observation 01 de
    # la maison) : aucun élément ne distinguait le registre d'un membre
    # d'un autre. L'identité campe en tête — nom, MatLoc, équipe,
    # paroisse — et le « Tout régler » se lit pour ce qu'il est : le
    # geste de CE membre, jamais celui de l'équipe.
    _nom_etat = ((membre[1] or "") + " " + (membre[2] or "")).strip() or "Membre"
    _mat_etat = str(membre[3] or "").strip()
    _seg_etat = []
    if membre[8]:
        _seg_etat.append("👥 Équipe : <b>" + html.escape(str(membre[8])) + "</b>")
    if membre[9]:
        _seg_etat.append("🏘️ Paroisse : <b>" + html.escape(str(membre[9])) + "</b>")
    _seg_txt = (" · " + " · ".join(_seg_etat)) if _seg_etat else ""
    st.markdown(
        '<div style="background:linear-gradient(135deg,#ede7f6 0%,#e8eaf6 100%);'
        ' border:1px solid #b39ddb; border-radius:10px; padding:8px 12px;'
        ' margin-top:4px; font-size:0.9rem; color:#311b92; line-height:1.6;">'
        '👤 <b>' + html.escape(_nom_etat) + '</b>'
        + (f' · 🏷️ MatLoc <code>{html.escape(_mat_etat)}</code>' if _mat_etat else '')
        + _seg_txt + '</div>', unsafe_allow_html=True)
    if not _etat["lignes"]:
        st.info("🕊️ Rien de noté pour l'instant — ta responsable d'équipe "
                "ouvrira ton registre dès ta première cotisation (mensuelle, "
                "spéciale, évènementielle ou extraordinaire).")
        if int(_du["total"]) <= 0 and _du["abonnement_paye"]:
            return

    _tarif_mens = int(_reglages_div.get("cotis_div_montant_mensuelle", 0))
    _mois_payes = len(_etat["mois"])

    # ─── ZONE 1 — LES DUS, LIGNE PAR LIGNE (la Note, point 1) ───────────
    # Chaque expédition vivante pas encore réglée s'affiche avec son
    # « Régler » ; une ligne déclarée porte sa déclaration (ambre) jusqu'à
    # ce que la trésorerie confirme ; la mensuelle et l'abonnement suivent
    # le même mode (obligatoire — affichés jusqu'au règlement).
    _dues = _dues_expeditions_membre(_etat["lignes"])
    _abonnement_du = ((not _du["abonnement_paye"])
                      and int(_du["abonnement"]) > 0)
    if _dues or int(_du["mensuelle"]) > 0 or _abonnement_du:
        st.markdown("**⏳ À régler — ligne par ligne**")
        for _l in _dues:
            _d_l = safe_date(_l[3])
            _d_txt = _d_l.strftime("%d/%m/%Y") if _d_l else (_l[3] or "—")
            _prec = str(_l[7] or "").strip() if len(_l) > 7 else ""
            _seg_prec = f" · {_prec}" if _prec else ""
            _texp = (str(_l[10]).strip().lower()
                     if (len(_l) > 10 and _l[10]) else "obligatoire")
            _seg_exp = ""
            if _texp == "choix":
                _ech_c = safe_date(_l[11] if len(_l) > 11 else None)
                _seg_exp = (" · 🕊️ À choix · jusqu'au "
                            + (_ech_c.strftime("%d/%m/%Y") if _ech_c
                               else str(_l[11] or "?")))
            _decl_le = _l[12] if len(_l) > 12 else None
            # v7.22.0 — LE VERSEMENT PARTIEL SE DIT : ce qui est déjà
            # confirmé (montant_verse) et ce qui reste, au mot juste.
            _verse_l = int(_l[17] or 0) if len(_l) > 17 else 0
            _restant_l = max(0, int(_l[2] or 0) - _verse_l)
            _seg_partiel = (f" · déjà versé {_fr(_verse_l)} · restant "
                            f"{_fr(_restant_l)} FCFA"
                            if (_verse_l > 0 and _restant_l > 0
                                and not _decl_le) else "")
            if _decl_le:
                # v7.16.5 — LA DÉCLARATION EST POSÉE (ambre) : le membre a
                # dit son mode et son « Reçu par » ; la trésorerie confirme
                # dans « 💰 Versement » — le registre reste à elle.
                # v7.22.0 — le montant déclaré voyage avec elle (le
                # versement partiel de la maison).
                _dh_d = None
                try:
                    _dh_d = datetime.fromisoformat(str(_decl_le))
                except Exception:
                    _dh_d = None
                _d_decl = (_dh_d.strftime("%d/%m à %H:%M") if _dh_d
                           else str(_decl_le)[:16])
                _mode_decl = _modes_lbls.get(_l[13] or "", _l[13] or "—")
                _dest_decl = (cotis_destination_label(_l[14])
                              if (len(_l) > 14 and _l[14]) else None)
                _decl_mont = (int(_l[18]) if (len(_l) > 18 and _l[18] is not None)
                              else int(_l[2] or 0))
                # v7.18.0 — la suite dit l'autorisation au mot juste
                # v7.19.0 — la chaîne entière (les deux portes) voyage
                _suite_l = _suite_declaration_membre(
                    _l[14] if len(_l) > 14 else None,
                    _l[15] if len(_l) > 15 else None,
                    _l[16] if len(_l) > 16 else None)
                st.markdown(
                    "<span style='font-size:0.8rem; color:#8a6d1a;"
                    " background:#fff8e1; border:1px solid #ffe082;"
                    " border-radius:8px; padding:2px 8px; display:"
                    "inline-block; margin:1px 0;'>🕊️ versé et déclaré le "
                    f"{_d_decl} · {_mode_decl}"
                    + (f" · {_dest_decl}" if _dest_decl else "")
                    + f"{_seg_prec} · {_fr(_decl_mont)} FCFA"
                    + (f" (sur {_fr(_l[2] or 0)})"
                       if _decl_mont < int(_l[2] or 0) else "")
                    + _suite_l + "</span>", unsafe_allow_html=True)
                if st.button("✖ Retirer ma déclaration",
                             key=f"cotis_decl_ret_{_l[0]}",
                             help="Tu t'es trompé de mode ou de caisse ? "
                                  "Retire ta déclaration — la ligne reprend "
                                  "son « ⏳ à régler » paisible."):
                    cotis_div_declaration_annuler(_l[0])
                    st.rerun()
            else:
                st.markdown(
                    "<span style='font-size:0.8rem; color:#1b5e20;"
                    " background:#e8f5e9; border:1px solid #a5d6a7;"
                    " border-radius:8px; padding:2px 8px; display:"
                    "inline-block; margin:1px 0;'>⏳ à régler · "
                    f"{_d_txt}{_seg_prec}{_seg_exp} · {_fr(_l[2])} FCFA"
                    f"{_seg_partiel}"
                    "</span>", unsafe_allow_html=True)
                if st.button("Régler", key=f"cotis_decl_btn_{_l[0]}",
                             help="Tu as versé ? Déclare-le : ton mode de "
                                  "paiement et ton « Reçu par » partent à "
                                  "ta responsable d'équipe, qui confirme "
                                  "dans sa caisse (« 💰 Versement »)."):
                    st.session_state['cotis_decl_id'] = _l[0]
                    st.rerun()
        # LA MENSUELLE DUE (obligatoire — le même mode que les expéditions,
        # la Note point 2) : les mois écoulés que rien ne couvre, au tarif
        # réglé. v7.16.6 — ELLE EST DÉCLARABLE (la maison : « toutes les
        # expéditions sorties d'une trésorerie sont dues — à ce titre,
        # elles subissent le même mode opératoire que les autres
        # cotisations ») : le « Régler » ouvre la déclaration (mode + «
        # Reçu par » + les mois réglés) ; la trésorerie confirme dans SA
        # maison « 💰 Versement » — chaque mois déclaré se vend à sa
        # confirmation.
        _mois_lbls_z1 = {1: "Janv.", 2: "Févr.", 3: "Mars", 4: "Avr.",
                         5: "Mai", 6: "Juin", 7: "Juil.", 8: "Août",
                         9: "Sept.", 10: "Oct.", 11: "Nov.", 12: "Déc."}
        _mois_ordre_z1 = (9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8)
        _mois_dus_n = ([_m for _m in _mois_ordre_z1[:int(_du["mois_ecoules"])]
                        if int(_etat["mois"].get(_m, 0)) <= 0]
                       if int(_du["tarif_mensuel"]) > 0 else [])
        _decl_mens = cotis_declaration_membre(_mid, _annee, "mensuelle")
        if int(_du["mensuelle"]) > 0:
            if _decl_mens:
                # v7.16.6 — LA DÉCLARATION EST POSÉE (ambre) : le membre a
                # dit son mode et son « Reçu par » ; la maison qui porte le
                # « Reçu par » confirme dans « 💰 Versement ».
                _dh_m = None
                try:
                    _dh_m = datetime.fromisoformat(
                        str(_decl_mens["declare_le"]))
                except Exception:
                    _dh_m = None
                _d_decl_m = (_dh_m.strftime("%d/%m à %H:%M") if _dh_m
                             else str(_decl_mens["declare_le"])[:16])
                _mode_decl_m = _modes_lbls.get(
                    _decl_mens["declare_mode"] or "",
                    _decl_mens["declare_mode"] or "—")
                _dest_decl_m = (cotis_destination_label(
                    _decl_mens["declare_dest"])
                    if _decl_mens["declare_dest"] else None)
                _mois_decl_m = _fr_liste([_mois_lbls_z1.get(_m, str(_m))
                                          for _m in _decl_mens["mois"]])
                # v7.18.0 — la suite dit l'autorisation au mot juste
                # v7.19.0 — la chaîne entière (les deux portes) voyage
                _suite_m = _suite_declaration_membre(
                    _decl_mens.get("declare_dest"),
                    _decl_mens.get("autorisation_etat"),
                    _decl_mens.get("autorisation2_etat"))
                st.markdown(
                    "<span style='font-size:0.8rem; color:#8a6d1a;"
                    " background:#fff8e1; border:1px solid #ffe082;"
                    " border-radius:8px; padding:2px 8px; display:"
                    "inline-block; margin:1px 0;'>🕊️ versé et déclaré le "
                    f"{_d_decl_m} · 🧮 Mensuelle ({_mois_decl_m}) · "
                    f"{_fr(_decl_mens['montant'])} FCFA · {_mode_decl_m}"
                    + (f" · {_dest_decl_m}" if _dest_decl_m else "")
                    + _suite_m + "</span>",
                    unsafe_allow_html=True)
                if st.button("✖ Retirer ma déclaration",
                             key="cotis_declret_mens",
                             help="Tu t'es trompé de mode ou de caisse ? "
                                  "Retire ta déclaration — la mensuelle "
                                  "reprend son « ⏳ à régler » paisible."):
                    cotis_declaration_retirer(_decl_mens["id"])
                    st.rerun()
                _mois_restants = [_m for _m in _mois_dus_n
                                  if _m not in (_decl_mens["mois"] or [])]
                if _mois_restants:
                    _mont_restant = (int(_du["tarif_mensuel"])
                                     * len(_mois_restants))
                    st.markdown(
                        "<span style='font-size:0.8rem; color:#1b5e20;"
                        " background:#e8f5e9; border:1px solid #a5d6a7;"
                        " border-radius:8px; padding:2px 8px; display:"
                        "inline-block; margin:1px 0;'>⏳ à régler · 🧮 "
                        "Mensuelle — "
                        + _fr_liste([_mois_lbls_z1.get(_m, str(_m))
                                     for _m in _mois_restants])
                        + f" · {_fr(_mont_restant)} FCFA</span>",
                        unsafe_allow_html=True)
                    if st.button("Régler ces mois",
                                 key="cotis_declmens_btn",
                                 help="Tu as versé la mensuelle ? Déclare-le "
                                      ": ton mode de paiement et ton « Reçu "
                                      "par » partent à ta trésorerie, qui "
                                      "confirme dans sa caisse (« 💰 "
                                      "Versement »)."):
                        st.session_state['cotis_decl_cible'] = "mensuelle"
                        st.rerun()
            else:
                st.markdown(
                    "<span style='font-size:0.8rem; color:#1b5e20;"
                    " background:#e8f5e9; border:1px solid #a5d6a7;"
                    " border-radius:8px; padding:2px 8px; display:"
                    "inline-block; margin:1px 0;'>⏳ à régler · 🧮 Mensuelle — "
                    f"{_fr_liste(_du['mois_dus'])} · {_fr(_du['mensuelle'])}"
                    " FCFA · chez ta responsable d'équipe</span>",
                    unsafe_allow_html=True)
                if st.button("Régler", key="cotis_declmens_btn",
                             help="Tu as versé la mensuelle ? Déclare-le : "
                                  "ton mode de paiement et ton « Reçu par » "
                                  "partent à ta trésorerie, qui confirme "
                                  "dans sa caisse (« 💰 Versement »)."):
                    st.session_state['cotis_decl_cible'] = "mensuelle"
                    st.rerun()
        # L'ABONNEMENT DUE (obligatoire — le même mode, la Note point 2) :
        # le montant attendu pour CE membre et son échéance.
        # v7.16.6 — IL EST DÉCLARABLE AUSSI : le « Régler » pose la
        # déclaration (mode + « Reçu par ») ; la trésorerie confirme dans
        # SA maison — le reçu numéroté naît à sa confirmation, pas avant.
        _decl_abo = cotis_declaration_membre(_mid, _annee, "abonnement")
        if _abonnement_du:
            _nat_z1 = ("Abonnement" if _du["abonnement_nature"] == "abonnement"
                       else "Réabonnement")
            _ech_z1 = str(_du["abonnement_echeance"] or "")
            try:
                _d_z1 = date.fromisoformat(_ech_z1)
                _ech_z1 = _d_z1.strftime("%d/%m/%Y")
            except Exception:
                pass
            if _decl_abo:
                _dh_a = None
                try:
                    _dh_a = datetime.fromisoformat(
                        str(_decl_abo["declare_le"]))
                except Exception:
                    _dh_a = None
                _d_decl_a = (_dh_a.strftime("%d/%m à %H:%M") if _dh_a
                             else str(_decl_abo["declare_le"])[:16])
                _mode_decl_a = _modes_lbls.get(
                    _decl_abo["declare_mode"] or "",
                    _decl_abo["declare_mode"] or "—")
                _dest_decl_a = (cotis_destination_label(
                    _decl_abo["declare_dest"])
                    if _decl_abo["declare_dest"] else None)
                # v7.18.0 — la suite dit l'autorisation au mot juste
                # v7.19.0 — la chaîne entière (les deux portes) voyage
                _suite_a = _suite_declaration_membre(
                    _decl_abo.get("declare_dest"),
                    _decl_abo.get("autorisation_etat"),
                    _decl_abo.get("autorisation2_etat"))
                st.markdown(
                    "<span style='font-size:0.8rem; color:#8a6d1a;"
                    " background:#fff8e1; border:1px solid #ffe082;"
                    " border-radius:8px; padding:2px 8px; display:"
                    "inline-block; margin:1px 0;'>🕊️ versé et déclaré le "
                    f"{_d_decl_a} · 📅 {_nat_z1} {_annee} - {_annee + 1} · "
                    f"{_fr(_decl_abo['montant'])} FCFA · {_mode_decl_a}"
                    + (f" · {_dest_decl_a}" if _dest_decl_a else "")
                    + _suite_a + " (reçu numéroté)</span>",
                    unsafe_allow_html=True)
                if st.button("✖ Retirer ma déclaration",
                             key="cotis_declret_abo",
                             help="Tu t'es trompé de mode ou de caisse ? "
                                  "Retire ta déclaration — l'abonnement "
                                  "reprend son « ⏳ à régler » paisible."):
                    cotis_declaration_retirer(_decl_abo["id"])
                    st.rerun()
            else:
                # v7.22.0 — LE VERSEMENT PARTIEL SE DIT AU CHIP : ce qui est
                # déjà versé sur l'abonnement (le reçu posé à sa première
                # confirmation) et le restant, au mot juste.
                _verse_abo_z1 = int(_du.get("abonnement_verse") or 0)
                _seg_partiel_abo = (f" · déjà versé {_fr(_verse_abo_z1)}"
                                    f" · restant {_fr(_du['abonnement'])} FCFA"
                                    if _verse_abo_z1 > 0 else "")
                st.markdown(
                    "<span style='font-size:0.8rem; color:#1b5e20;"
                    " background:#e8f5e9; border:1px solid #a5d6a7;"
                    " border-radius:8px; padding:2px 8px; display:"
                    "inline-block; margin:1px 0;'>⏳ à régler · 📅 "
                    f"{_nat_z1} {_annee} - {_annee + 1} · "
                    f"{_fr(_du['abonnement'])} FCFA"
                    + _seg_partiel_abo
                    + (f" · échéance le {_ech_z1}" if _ech_z1 else "")
                    + " · chez ta responsable d'équipe (reçu numéroté)"
                    "</span>", unsafe_allow_html=True)
                if st.button("Régler", key="cotis_declabo_btn",
                             help="Tu as versé ton abonnement — en tout ou "
                                  "en partie ? Déclare-le : ton mode de "
                                  "paiement et ton « Reçu par » partent à "
                                  "ta trésorerie, qui confirme "
                                  "dans sa caisse (« 💰 Versement ») — le "
                                  "reçu numéroté naît à sa confirmation."):
                    st.session_state['cotis_decl_cible'] = "abonnement"
                    st.rerun()

    # LE TOTAL DÛ À CE JOUR (v7.16.0) avec son « Tout régler » (la Note,
    # point 1 : un bouton au bout du total). Les « à choix » éteintes ne
    # pèsent plus dans le total — elles ont quitté l'état seules.
    _du_tot = int(_du["total"])
    if _du_tot <= 0:
        st.markdown(
            '<div style="background:linear-gradient(135deg,#e8f5e9 0%,#f1f8e9 100%);'
            ' border:1px solid #a5d6a7; border-radius:10px; padding:8px 12px;'
            ' margin-top:6px; text-align:center; color:#1b5e20;'
            ' font-weight:bold;">💰 Total dû à ce jour : 0 FCFA — ✅ À jour</div>',
            unsafe_allow_html=True)
    else:
        st.markdown(
            '<div style="background:linear-gradient(135deg,#f3e5f5 0%,#e8eaf6 100%);'
            ' border:1px solid #d1c4e9; border-radius:10px; padding:8px 12px;'
            ' margin-top:6px; text-align:center; color:#4A148C;'
            ' font-weight:bold;">💰 Total dû à ce jour : '
            + _fr(_du_tot) + ' FCFA</div>', unsafe_allow_html=True)
    # v7.26.1 — le bouton campe dès qu'UNE dette existe (lignes, mensuelle
    # ou abonnement) : le panneau d'en dessous rassemble l'ensemble.
    if _dues or int(_du["mensuelle"]) > 0 or _abonnement_du:
        if st.button("💰 Tout régler", key="cotis_decl_tous_btn",
                     help="Tu as tout versé d'un coup (espèces, une Wave) ? "
                          "Déclare-le — TES lignes à régler, ta mensuelle et "
                          "ton abonnement s'ouvrent ENSEMBLE dans le panneau "
                          "(v7.26.1 : le « Tout régler » dit tout). SEULEMENT "
                          "tes propres dettes : ton geste ne touche jamais le "
                          "dû d'un autre membre. Ta responsable d'équipe "
                          "confirme chaque ligne dans sa caisse."):
            st.session_state['cotis_decl_tous'] = True
            st.rerun()

    # ─── ZONE 2 — LES RÉGLÉS DES DERNIÈRES 24 HEURES (la Note, point 5) ─
    # Ce qui vient d'être confirmé reste trois jours sous les yeux (la
    # fenêtre reste de trois jours), puis rejoint les archives. Les
    # règlements du registre portent leur instant (`regle_le`) ;
    # l'abonnement porte le sien (`cree_le`, sinon sa date).
    _limite72 = datetime.now() - timedelta(hours=72)
    _fresh = []
    for _l in _etat["lignes"]:
        _regle = _l[8] if len(_l) > 8 else None
        if not _regle:
            continue
        try:
            if datetime.fromisoformat(str(_regle)) >= _limite72:
                _fresh.append(_l)
        except Exception:
            pass
    _fresh_abo = False
    # v7.22.0 — LE VERSEMENT PARTIEL RÉCENT SE DIT AUSSI : un versement
    # d'abonnement confirmé il y a peu apparaît ici même si l'abonnement
    # n'est pas encore complet — le membre vérifie tranquillement.
    _r_ab72 = _du.get("abonnement_recu")
    _r_ab_partiel = False
    if _r_ab72:
        _inst_ab = _r_ab72.get("cree_le") or _r_ab72.get("date") or ""
        try:
            _fresh_abo = datetime.fromisoformat(str(_inst_ab)) >= _limite72
        except Exception:
            try:
                _fresh_abo = (date.fromisoformat(str(_inst_ab)[:10])
                              >= (date.today() - timedelta(days=3)))
            except Exception:
                _fresh_abo = False
        _r_ab_partiel = (not _du["abonnement_paye"]
                         and int(_du.get("abonnement_verse") or 0) > 0)
    if _fresh or _fresh_abo:
        st.markdown("**✅ Réglés — les dernières 24 heures**")
        for _l in _fresh:
            _d_l = safe_date(_l[3])
            _d_txt = _d_l.strftime("%d/%m/%Y") if _d_l else (_l[3] or "—")
            _prec = str(_l[7] or "").strip() if len(_l) > 7 else ""
            _seg_prec = f" · {_prec}" if _prec else ""
            _dest_l = (cotis_destination_label(_l[9])
                       if (len(_l) > 9 and _l[9]) else None)
            _seg_dest = f" · {_dest_l}" if _dest_l else ""
            st.markdown(f"<span style='font-size:0.8rem; color:#1b5e20;'>"
                        f"{_d_txt}{_seg_prec} · {_fr(_l[2])} FCFA · "
                        f"{_modes_lbls.get(_l[4] or '', _l[4] or '—')}"
                        f"{_seg_dest} ✅</span>", unsafe_allow_html=True)
        if _fresh_abo:
            _r_ab = _r_ab72
            _d_p = safe_date(_r_ab["date"])
            _d_ab = _d_p.strftime("%d/%m/%Y") if _d_p else (_r_ab["date"] or "—")
            _seg_mode_ab = (f" · {_modes_lbls.get(_r_ab['mode'] or '', _r_ab['mode'] or '—')}"
                            if _r_ab.get("mode") else "")
            _seg_dest_ab = (f" · {cotis_destination_label(_r_ab['destination'])}"
                            if _r_ab.get("destination") else "")
            # v7.22.0 — le versement partiel se dit : total versé, restant.
            _seg_partiel_ab = (" · versement partiel — total versé "
                               f"{_fr(_r_ab['montant'])} FCFA, reste "
                               f"{_fr(_du.get('abonnement_restant') or 0)} FCFA"
                               if _r_ab_partiel else "")
            st.markdown(f"<span style='font-size:0.8rem; color:#1b5e20;'>"
                        f"📅 {_d_ab} · {_fr(_r_ab['montant'])} FCFA"
                        + _seg_mode_ab + _seg_dest_ab + _seg_partiel_ab
                        + (f" · reçu {_r_ab['numero']}" if _r_ab["numero"] else "")
                        + (" ✅</span>" if not _r_ab_partiel
                           else " 🟡</span>"), unsafe_allow_html=True)
        st.caption("🕊️ Ce qui vient d'être confirmé reste trois jours sous les "
                   "yeux, le temps de vérifier tranquillement, puis rejoint "
                   "les archives ci-dessous.")

    # ─── ZONE 3 — LES ARCHIVES, DANS LEUR EXPANDER (la Note, point 5) ─
    # v7.16.8 — le registre de l'année se replie dans SON EXPANDER : le
    # tiroir s'ouvre quand on veut, il ne dérange plus la lecture des dues.
    # Les réglés y dorment après leurs trois jours ; les lignes encore à
    # régler y laissent leur renvoi (elles attendent en haut de l'état). La
    # RELANCE n'y entre jamais — elle n'est pas une expédition (la Note,
    # point 4).
    with st.expander("📚 Les archives — versement par versement"):
        for _code, _lbl in COTIS_DIV_TYPES:
            _icon_cat = "🧮" if _code == "mensuelle" else "✨"
            _lignes_t = [_l for _l in _etat["lignes"] if _l[1] == _code]
            _reglees_t = [_l for _l in _lignes_t
                          if (_l[8] if len(_l) > 8 else False)]
            _dues_t = [_l for _l in _lignes_t
                       if not (_l[8] if len(_l) > 8 else False)]
            if _reglees_t:
                if _code == "mensuelle":
                    st.markdown(f"**{_icon_cat} {_lbl} — {_mois_payes} mois sur 12 · "
                                f"{_fr(_etat['totaux']['mensuelle'])} FCFA**"
                                + (f" *(tarif réglé : {_fr(_tarif_mens)} FCFA/mois)*"
                                   if _tarif_mens > 0 else ""))
                else:
                    st.markdown(f"**{_icon_cat} {_lbl} — {_fr(_etat['totaux'][_code])} FCFA**")
                for _l in _reglees_t[:6]:
                    _d_l = safe_date(_l[3])
                    _d_txt = _d_l.strftime("%d/%m/%Y") if _d_l else (_l[3] or "—")
                    _prec = str(_l[7] or "").strip() if len(_l) > 7 else ""
                    _seg_prec = f" · {_prec}" if _prec else ""
                    _dest_l = (cotis_destination_label(_l[9])
                               if (len(_l) > 9 and _l[9]) else None)
                    _seg_dest = f" · {_dest_l}" if _dest_l else ""
                    st.markdown(f"<span style='font-size:0.8rem; color:#5a5470;'>"
                                f"{_d_txt}{_seg_prec} · {_fr(_l[2])} FCFA · "
                                f"{_modes_lbls.get(_l[4] or '', _l[4] or '—')}{_seg_dest} ✅</span>",
                                unsafe_allow_html=True)
                if len(_reglees_t) > 6:
                    st.markdown(f"<span style='font-size:0.8rem; color:#5a5470;'>"
                                f"… et {len(_reglees_t) - 6} autre(s) versement(s)</span>",
                                unsafe_allow_html=True)
                if _dues_t:
                    st.markdown(f"<span style='font-size:0.8rem; color:#1b5e20;'>"
                                f"⏳ {len(_dues_t)} ligne(s) à régler — elles "
                                "attendent en haut de l'état</span>",
                                unsafe_allow_html=True)
            elif _dues_t:
                st.markdown(f"<span style='font-size:0.8rem; color:#8a82a2;'>"
                            f"{_icon_cat} {_lbl} — rien de réglé pour l'instant · "
                            f"{len(_dues_t)} ligne(s) à régler en haut</span>",
                            unsafe_allow_html=True)
            else:
                st.markdown(f"<span style='font-size:0.8rem; color:#8a82a2;'>"
                            f"{_icon_cat} {_lbl} — rien de noté</span>",
                            unsafe_allow_html=True)

        # L'ABONNEMENT RÉGLÉ DORT DANS LES ARCHIVES (à régler, il attend en
        # haut de l'état) — avec son reçu numéroté s'il en a un.
        if _du["abonnement_paye"] and _du["abonnement_recu"]:
            _nat_lbl = ("Abonnement" if _du["abonnement_nature"] == "abonnement"
                        else "Réabonnement")
            _r_ab = _du["abonnement_recu"]
            _d_p = safe_date(_r_ab["date"])
            _d_ab = _d_p.strftime("%d/%m/%Y") if _d_p else (_r_ab["date"] or "—")
            st.markdown(f"**📅 {_nat_lbl} {_annee} - {_annee + 1} — ✅ réglé**")
            _seg_mode_ab = (f" · {_modes_lbls.get(_r_ab['mode'] or '', _r_ab['mode'] or '—')}"
                            if _r_ab.get("mode") else "")
            _seg_dest_ab = (f" · {cotis_destination_label(_r_ab['destination'])}"
                            if _r_ab.get("destination") else "")
            st.markdown(f"<span style='font-size:0.8rem; color:#5a5470;'>"
                        f"{_d_ab} · {_fr(_r_ab['montant'])} FCFA"
                        + _seg_mode_ab + _seg_dest_ab
                        + (f" · reçu {_r_ab['numero']}" if _r_ab["numero"] else "")
                        + "</span>", unsafe_allow_html=True)
        st.caption(f"🕊️ Déjà versé cette année pastorale : "
                   f"{_fr(_etat.get('total_regle', _etat['total']))} FCFA")

    # ─── ZONE 4 — ⏪ AVANT SEPTEMBRE : CE QUI RESTE DE L'ANNÉE PASSÉE ───
    # v7.16.9 (la maison : « Comment gérer les arriérés antérieurs à
    # septembre ? ») — chaque année pastorale vit sa propre vie : la
    # fenêtre s'ouvre le 1er septembre, et les impayés d'avant se règlent
    # dans le registre de l'année d'ORIGINE — ils ne remontent JAMAIS
    # dans la dette de l'année en cours. Cette zone est une LECTURE SEULE
    # : elle montre ce qui reste, pointe vers la trésorerie, et ne pose
    # aucun geste. Les 🕊️ « à choix » éteintes d'antan n'y entrent pas :
    # elles se sont effacées seules à minuit le lendemain de leur
    # échéance — elles ne sont plus des arriérés.
    _lignes_avant = []
    try:
        for _l_av in (cotis_div_lignes(_mid, _annee - 1) or []):
            _regle_av = _l_av[8] if len(_l_av) > 8 else False
            if _regle_av:
                continue
            if (len(_l_av) > 10
                    and str(_l_av[10] or "").strip().lower() == "choix"
                    and not cotis_div_echeance_vivante(
                        _l_av[11] if len(_l_av) > 11 else None)):
                continue
            _lignes_avant.append(_l_av)
    except Exception:
        _lignes_avant = []
    _abo_avant = False
    try:
        _abo_avant = c.execute("SELECT 1 FROM abonnements WHERE membre_id=? "
                               "AND annee_debut=? AND statut='paye'",
                               (_mid, _annee - 1)).fetchone() is None
    except Exception:
        _abo_avant = False
    if _lignes_avant or _abo_avant:
        with st.expander("⏪ Avant septembre — ce qui reste de l'année passée"):
            if _abo_avant:
                st.markdown(f"<span style='font-size:0.82rem; color:#4A148C;"
                            f";'>📅 Abonnement — Réabonnement "
                            f"{_annee - 1} - {_annee} — non réglé · ⏳</span>",
                            unsafe_allow_html=True)
            for _l_av in _lignes_avant:
                _d_av = safe_date(_l_av[3])
                _d_av_txt = _d_av.strftime("%d/%m/%Y") if _d_av else (_l_av[3] or "—")
                _prec_av = str(_l_av[7] or "").strip() if len(_l_av) > 7 else ""
                _seg_av = f" · {_prec_av}" if _prec_av else ""
                _lbl_av = cotis_div_type_label(_l_av[1]) or _l_av[1]
                st.markdown(f"<span style='font-size:0.8rem; color:#4A148C;'>"
                            f"{_d_av_txt} · {_lbl_av}{_seg_av} · "
                            f"{_fr(_l_av[2])} FCFA · ⏳</span>",
                            unsafe_allow_html=True)
            st.caption("🕊️ Lecture seule : ces arriérés se règlent auprès de ta "
                       "trésorerie, dans le registre de l'année d'origine "
                       f"({_annee - 1} - {_annee}) — ils ne pèsent pas sur "
                       "l'année en cours.")


def _cotis_regles_fil(membre):
    """v7.23.0 — LA NOTIFICATION DE VALIDATION AU FIL DE L'ACTUALITÉ
    (l'harmonisation demandée, observation 03) : la validation d'un
    paiement se voyait dans « 💰 État de mes cotisations » (✅ Réglés —
    les dernières 24 heures, fenêtre de trois jours), mais le fil lui
    même ne disait rien de la durée — rien de la validation. ICI, la MÊME
    notification campe sur le fil, MÊME TITRE, MÊME FENÊTRE : ce qui
    vient d'être confirmé reste trois jours sous les yeux aux deux
    endroits, puis se tait. Silencieuse quand il n'y a rien de frais —
    le fil allégé garde sa paix. Lecture pure : jamais d'écriture."""
    if not membre:
        return
    _mid_f = membre[0]
    _annee_f = get_periode_pastorale()[0]
    try:
        _etat_f = cotis_div_etat(_mid_f, _annee_f)
        _du_f = cotis_div_total_du(_mid_f, _annee_f)
    except Exception:
        return
    _modes_f = {"especes": "💵 Espèces", "wave": "🌊 Wave",
                "orange_money": "📱 Orange Money", "mtn_momo": "🟡 MTN MoMo",
                "autre": "💳 Autre"}
    _lim_f = datetime.now() - timedelta(hours=72)
    _frais = []
    for _l_f in _etat_f["lignes"]:
        _rg = _l_f[8] if len(_l_f) > 8 else None
        if not _rg:
            continue
        try:
            if datetime.fromisoformat(str(_rg)) >= _lim_f:
                _frais.append(_l_f)
        except Exception:
            pass
    _ab_f = None
    _part_f = False
    _r_ab_f = _du_f.get("abonnement_recu")
    if _r_ab_f:
        _inst_f = _r_ab_f.get("cree_le") or _r_ab_f.get("date") or ""
        try:
            _ab_frais = datetime.fromisoformat(str(_inst_f)) >= _lim_f
        except Exception:
            try:
                _ab_frais = (safe_date(str(_inst_f)[:10])
                             >= (date.today() - timedelta(days=3)))
            except Exception:
                _ab_frais = False
        if _ab_frais:
            _ab_f = _r_ab_f
            _part_f = ((not _du_f["abonnement_paye"])
                       and int(_du_f.get("abonnement_verse") or 0) > 0)
    if not _frais and not _ab_f:
        return
    # v7.23.0 — la bande se rend en UN SEUL bloc HTML (les divs ouverts
    # dans un appel st.markdown se referment au suivant — la boîte verte
    # doit porter ses lignes, pas s'ouvrir à vide).
    _bloc_f = [
        '<div style="background:linear-gradient(135deg,#e8f5e9 0%,#f1f8e9 100%);'
        ' border:1px solid #a5d6a7; border-radius:12px; padding:10px 14px;'
        ' margin:6px 10px;">'
        '<div style="color:#1b5e20; font-weight:bold; font-size:0.95rem;">'
        '✅ Réglés — les dernières 24 heures</div>']
    for _l_f in _frais[:3]:
        _d_f = safe_date(_l_f[3])
        _d_txt = _d_f.strftime("%d/%m/%Y") if _d_f else (_l_f[3] or "—")
        _dest_f = (cotis_destination_label(_l_f[9])
                   if (len(_l_f) > 9 and _l_f[9]) else None)
        _seg_d = f" · {_dest_f}" if _dest_f else ""
        _bloc_f.append(
            f"<div style='font-size:0.8rem; color:#1b5e20; margin-top:3px;'>"
            f"{_d_txt} · {_fr_cotis_fil(_l_f[2])} FCFA · "
            f"{_modes_f.get(_l_f[4] or '', _l_f[4] or '—')}"
            f"{_seg_d} ✅</div>")
    if _ab_f:
        _d_p_f = safe_date(_ab_f["date"])
        _d_ab = _d_p_f.strftime("%d/%m/%Y") if _d_p_f else (_ab_f["date"] or "—")
        _seg_ab = (" · versement partiel" if _part_f else "")
        _num_f = _ab_f.get("numero")
        _bloc_f.append(
            f"<div style='font-size:0.8rem; color:#1b5e20; margin-top:3px;'>"
            f"📅 {_d_ab} · {_fr_cotis_fil(_ab_f['montant'])} FCFA"
            + _seg_ab
            + (f" · reçu {_num_f}" if _num_f else "")
            + (" 🟡</div>" if _part_f else " ✅</div>"))
    _bloc_f.append(
        '<div style="font-size:0.75rem; color:#2e7d32; margin-top:6px;">'
        "🕊️ Ce qui vient d'être confirmé reste trois jours sous les yeux "
        "— la même fenêtre que dans l'encart cotisations.</div></div>")
    st.markdown("".join(_bloc_f), unsafe_allow_html=True)
    if len(_frais) > 3:
        st.caption(f"🕊️ Et {len(_frais) - 3} autre(s) dans l'encart « 💰 État "
                   "de mes cotisations ».")


def _fr_cotis_fil(_n):
    return f"{int(_n or 0):,}".replace(",", " ")


def _panneau_declaration_membre(membre):
    """v7.16.5 — LE PANNEAU DE LA DÉCLARATION (la Note de la maison,
    point 1 : « un bouton Régler en bout de la ligne affichée », « Tout
    régler » au bout du total). Le membre a touché « Régler » (une ligne)
    ou « 💰 Tout régler » dans son encart : le geste s'ouvre ICI, dans la
    page — le popover de l'encart se replie à chaque tour, le panneau lui
    survit. Le membre dit son mode de paiement et son « Reçu par » (la
    Note : l'équipe en espèces ou Wave, la paroisse avec l'accord de son
    responsable d'équipe, le diocèse avec l'accord du responsable
    paroissial en Wave) et pose sa DÉCLARATION — le registre ne dit réglé
    que par la trésorerie, qui confirme dans sa maison « 💰 Versement »
    ou refuse. Retourne sans rien si aucun geste n'est en attente.
    v7.16.6 — LA MENSUELLE ET L'ABONNEMENT DEVIENT DÉCLARABLES (la maison
    : « toutes les expéditions sorties d'une trésorerie sont dues — à ce
    titre, elles subissent le même mode opératoire que les autres
    cotisations ») : le « Régler » de la mensuelle ouvre le même panneau
    — le membre choisit les mois qu'il règle, son mode, son « Reçu par »
    — et celui de l'abonnement porte le montant attendu (le reçu
    numéroté naîtra à la confirmation de la trésorerie, pas avant).
    v7.26.1 — LE « TOUT RÉGLER » DIT TOUT : le panneau du « Tout régler »
    rassemble TOUTES les dettes du registre — les lignes d'expéditions
    dues, la mensuelle pas encore déclarée (l'union de ses mois, jamais
    une déclaration perdue) et le restant de l'abonnement — la
    déclaration se pose sur l'ensemble d'un seul geste."""
    if not membre:
        return
    _mono = st.session_state.get('cotis_decl_id')
    _tous = bool(st.session_state.get('cotis_decl_tous'))
    _cible = st.session_state.get('cotis_decl_cible')
    if not _mono and not _tous and not _cible:
        # le mot posé par la déclaration d'avant — relu puis effacé
        if st.session_state.get('cotis_decl_flash'):
            st.success(st.session_state['cotis_decl_flash'])
            del st.session_state['cotis_decl_flash']
        return
    _mid = membre[0]
    _annee = get_periode_pastorale()[0]
    _lbls_types = {code: lbl for code, lbl in COTIS_DIV_TYPES}
    _modes_lbls = {"especes": "💵 Espèces", "wave": "🌊 Wave",
                   "orange_money": "📱 Orange Money", "mtn_momo": "🟡 MTN MoMo",
                   "autre": "💳 Autre"}
    _dest_lbls = [lbl for _c, lbl in COTIS_DESTINATIONS]
    _dest_codes = {lbl: code for code, lbl in COTIS_DESTINATIONS}

    def _fr(_n):
        return f"{int(_n):,}".replace(",", " ")

    # ─── v7.16.6 — LE « RÉGLER » DE LA MENSUELLE OU DE L'ABONNEMENT ─────
    # Le même mode opératoire que les lignes : le membre déclare (mode +
    # « Reçu par »), la trésorerie confirme dans SA maison « 💰 Versement ».
    if _cible in ("mensuelle", "abonnement"):
        _du_p = cotis_div_total_du(_mid, _annee)
        if _cible == "mensuelle":
            _nat_c = "🧮 Ta mensuelle"
        else:
            _nat_c = ("📅 Ton abonnement"
                      if _du_p["abonnement_nature"] == "abonnement"
                      else "📅 Ton réabonnement")
        _mois_lbls_p = {1: "Janv.", 2: "Févr.", 3: "Mars", 4: "Avr.",
                        5: "Mai", 6: "Juin", 7: "Juil.", 8: "Août",
                        9: "Sept.", 10: "Oct.", 11: "Nov.", 12: "Déc."}
        _mois_codes = []
        if _cible == "mensuelle":
            _etat_p = cotis_div_etat(_mid, _annee)
            _mois_ordre_p = (9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8)
            _mois_dus_n = ([_m for _m in
                            _mois_ordre_p[:int(_du_p["mois_ecoules"])]
                            if int(_etat_p["mois"].get(_m, 0)) <= 0]
                           if int(_du_p["tarif_mensuel"]) > 0 else [])
            if not _mois_dus_n:
                del st.session_state['cotis_decl_cible']
                st.info("🕊️ Ta mensuelle est déjà à jour — rien à "
                        "déclarer. Ton encart dit la vérité du registre.")
                return
            _mois_map = {_mois_lbls_p[_m]: _m for _m in _mois_dus_n}
            _sel_mois = st.multiselect(
                "Les mois que tu règles",
                list(_mois_map.keys()),
                default=list(_mois_map.keys()),
                key="cotis_decl_mois",
                help="Chaque mois déclaré se vend à la confirmation de ta "
                     "trésorerie — la dette baisse mois par mois.")
            _mois_codes = [_mois_map[_l] for _l in _sel_mois]
            _montant_c = (int(_du_p["tarif_mensuel"]) * len(_sel_mois))
            st.info(f"🧮 {_fr(_montant_c)} FCFA — {len(_sel_mois)} mois × "
                    f"{_fr(_du_p['tarif_mensuel'])} FCFA (le tarif réglé "
                    "dans « 💼 Caisse du diocèse »). "
                    "💡 Régler une partie des mois dus, c'est déjà un "
                    "versement partiel — le restant attendra sa fois.")
        else:
            # v7.22.0 — LE RESTANT PARLE : l'abonnement partiellement versé
            # se déclare de son restant, et le membre choisit son geste —
            # partiel ou total, vers la trésorerie de son équipe.
            _montant_c = int(_du_p["abonnement_restant"]
                             if _du_p.get("abonnement_restant") else
                             _du_p["abonnement_attendu"])
            if _du_p["abonnement_paye"] or _montant_c <= 0:
                del st.session_state['cotis_decl_cible']
                st.info("🕊️ Ton abonnement est déjà à jour — rien à "
                        "déclarer. Ton encart dit la vérité du registre.")
                return
            _verse_abo_p = int(_du_p.get("abonnement_verse") or 0)
            _seg_verse_p = (f" Déjà versé : {_fr(_verse_abo_p)} FCFA sur "
                            f"{_fr(_du_p['abonnement_attendu'])} FCFA."
                            if _verse_abo_p > 0 else "")
            st.info(f"📅 {_fr(_montant_c)} FCFA restants — le reçu numéroté "
                    "naîtra à la confirmation de ta trésorerie, pas avant."
                    + _seg_verse_p)
        st.success(
            f"📮 Ta déclaration de versement — {_nat_c}. Dis comment tu as "
            "versé et où : ta trésorerie confirme dans sa caisse (« 💰 "
            "Versement »).")
        _mode_lbl = st.selectbox("Mode de paiement",
                                 list(_modes_lbls.values()),
                                 key="cotis_decl_mode",
                                 help="Comment ton versement est passé — "
                                      "espèces, Wave, Orange Money…")
        _dest_lbl = st.selectbox("Reçu par", _dest_lbls, key="cotis_decl_dest",
                                 help="La Note de la maison : 🏠 l'équipe "
                                      "(espèces ou Wave), ⛪ la paroisse avec "
                                      "l'accord de ton responsable d'équipe "
                                      "(espèces ou Wave), 🏘️ le diocèse avec "
                                      "l'accord de ton responsable d'équipe "
                                      "puis celui du responsable de ta "
                                      "paroisse (Wave).")
        # v7.22.0 — LA PRÉCISION DE LA MAISON : le versement PARTIEL ne
        # concerne que la trésorerie de l'équipe, depuis ton espace
        # personnel. Vers la paroisse ou le diocèse, le versement se
        # déclare TOTAL — et cela vaut pour toutes tes cotisations.
        if _cible == "abonnement":
            if _dest_codes[_dest_lbl] == "equipe":
                _montant_decl = st.number_input(
                    "Montant que tu déclares avoir versé (FCFA)",
                    min_value=1, max_value=max(1, _montant_c),
                    value=max(1, _montant_c), step=500,
                    key="cotis_decl_mont_abo",
                    help="Partiel ou total — un versement partiel compte "
                         "déjà : le restant se règle à ta prochaine "
                         "rencontre avec ta responsable.")
            else:
                _montant_decl = _montant_c
                st.caption("🏛️ Vers la paroisse ou le diocèse, le versement "
                           "se déclare TOTAL (" + _fr(_montant_c)
                           + " FCFA) — le versement partiel ne concerne "
                           "que la trésorerie de ton équipe.")
        else:
            _montant_decl = _montant_c
        _pc1, _pc2 = st.columns(2)
        with _pc1:
            if st.button("📮 Déclarer mon versement", key="cotis_decl_go_cible",
                         type="primary",
                         help="Ta déclaration part à ta trésorerie — elle "
                              "confirme dans sa caisse (« 💰 Versement »)."):
                _mode_code = {v: k for k, v in _modes_lbls.items()}[_mode_lbl]
                _dest_code = _dest_codes[_dest_lbl]
                _ok_c = False
                if _cible == "mensuelle":
                    if not _mois_codes:
                        st.warning("Choisis d'abord les mois que tu règles.")
                    else:
                        _ok_c = cotis_declaration_poser(
                            _mid, _annee, "mensuelle", _montant_c,
                            mois=_mois_codes, mode_paiement=_mode_code,
                            destination=_dest_code)
                else:
                    _ok_c = cotis_declaration_poser(
                        _mid, _annee, "abonnement", int(_montant_decl),
                        mode_paiement=_mode_code, destination=_dest_code)
                if st.session_state.get('cotis_decl_cible'):
                    del st.session_state['cotis_decl_cible']
                if _ok_c:
                    # v7.18.0 — LE MOT JUSTE : au-delà de ta maison, la
                    # déclaration attend l'accord du responsable direct
                    # avant d'arriver à la caisse qui reçoit.
                    # v7.19.0 — LA CHAÎNE : chaque porte se dit dans son
                    # ordre — l'équipe d'abord, puis la paroisse (diocèse).
                    _chaine_c = cotis_autorisation_requise(
                        _dest_code, membre[10], membre[11])
                    if _chaine_c:
                        _etapes_c = []
                        if "equipe" in _chaine_c:
                            _etapes_c.append("ta responsable d'équipe")
                        if "paroisse" in _chaine_c:
                            _etapes_c.append("le responsable de ta paroisse")
                        _qui_c = (" ; puis ".join(
                            ["l'autorisation de " + _q for _q in _etapes_c]))
                        _caisse = ("la caisse de la paroisse"
                                   if _dest_code == "paroisse"
                                   else "la caisse du diocèse")
                        st.session_state['cotis_decl_flash'] = (
                            "🕊️ Ta " + ("mensuelle est déclarée"
                                        if _cible == "mensuelle"
                                        else "déclaration d'abonnement est posée")
                            + " à " + _caisse + " — elle attend d'abord "
                            + _qui_c + " : une fois les accords posés, "
                            + _caisse + " confirmera.")
                    else:
                        # v7.22.0 — LE MOT JUSTE : un versement partiel se
                        # dit — le restant reste à régler, en toute clarté.
                        _partiel_c = (_cible == "abonnement"
                                      and int(_montant_decl) < int(_montant_c))
                        st.session_state['cotis_decl_flash'] = (
                            ("🕊️ Ta mensuelle est déclarée — ta trésorerie la "
                             "confirmera dans sa caisse (« 💰 Versement »), et "
                             "les mois déclarés se vendront à sa confirmation.")
                            if _cible == "mensuelle" else
                            ("🕊️ Ton versement d'abonnement ("
                             + _fr(_montant_decl) + " FCFA) est déclaré — ta "
                             "trésorerie le confirmera dans sa caisse (« 💰 "
                             "Versement ») ; le restant "
                             + _fr(int(_montant_c) - int(_montant_decl))
                             + " FCFA restera à régler, le reçu numéroté "
                               "naît à sa confirmation."
                             if _partiel_c else
                             "🕊️ Ton abonnement est déclaré — ta trésorerie le "
                             "confirmera dans sa caisse (« 💰 Versement ») ; le "
                             "reçu numéroté naît à sa confirmation."))
                else:
                    st.session_state['cotis_decl_flash'] = (
                        "La déclaration n'a pas pu être posée — réessaie.")
                st.rerun()
        with _pc2:
            if st.button("✖ Annuler", key="cotis_decl_non_cible",
                         help="Rien n'est posé — ton encart reste tel quel."):
                if st.session_state.get('cotis_decl_cible'):
                    del st.session_state['cotis_decl_cible']
                st.rerun()
        return

    _dues = _dues_expeditions_membre(cotis_div_lignes(_mid, _annee))
    # v7.26.1 — LE « TOUT RÉGLER » DIT TOUT (le mot de la maison : «
    # j'avais 2 lignes à régler, j'ai choisi 💰 Tout régler ; une seule
    # ligne s'affichait ») : le geste rassemble TOUTES les dettes du
    # registre — les lignes d'expéditions dues, ET la mensuelle pas encore
    # déclarée, ET le restant de l'abonnement — la déclaration se pose sur
    # l'ensemble d'un seul geste, jamais une ligne oubliée derrière le
    # total. (_mens_geste / _abo_geste ne vivent que dans ce geste-là ; le
    # « Régler » d'une seule ligne garde son mode d'antan, partiel compris.)
    _mens_geste = None
    _abo_geste = None
    if _mono:
        _cibles = [_l for _l in _dues if _l[0] == _mono]
        if not _cibles:
            del st.session_state['cotis_decl_id']
            st.info("🕊️ Cette ligne n'est déjà plus à régler — rien à "
                    "déclarer. Ton encart dit la vérité du registre.")
            return
    else:
        _cibles = _dues
        _du_t = cotis_div_total_du(_mid, _annee)
        # LA MENSUELLE : les mois écoulés pas encore couverts, MOINS ceux
        # qu'une déclaration en place porte déjà — l'union se re-pose
        # (la déclaration se remplace, ses mois ne se perdent jamais),
        # montant = le tarif réglé × le nombre de mois couverts.
        if int(_du_t["tarif_mensuel"]) > 0 and int(_du_t["mois_ecoules"]) > 0:
            _etat_t = cotis_div_etat(_mid, _annee)
            _mois_dus_t = [_m for _m in
                           (9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8)
                           [:int(_du_t["mois_ecoules"])]
                           if int(_etat_t["mois"].get(_m, 0)) <= 0]
            _decl_m_t = cotis_declaration_membre(_mid, _annee, "mensuelle")
            _deja_t = list(_decl_m_t["mois"]) if _decl_m_t else []
            _nouv_t = [_m for _m in _mois_dus_t if _m not in _deja_t]
            if _nouv_t:
                _mois_set_t = set(_deja_t) | set(_nouv_t)
                _mois_t_t = [_m for _m in
                             (9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8)
                             if _m in _mois_set_t]
                _mens_geste = {
                    "mois": _mois_t_t,
                    "montant": (int(_du_t["tarif_mensuel"])
                                * len(_mois_t_t))}
        # L'ABONNEMENT : le restant entier, s'il en reste un à régler —
        # le « Total dû à ce jour » l'y attendait, le geste l'y trouve.
        if ((not _du_t["abonnement_paye"])
                and int(_du_t["abonnement"] or 0) > 0):
            _abo_geste = int(_du_t["abonnement"])
        if not _cibles and _mens_geste is None and _abo_geste is None:
            del st.session_state['cotis_decl_tous']
            st.info("🕊️ Rien à régler — ton état est déjà à jour.")
            return

    # v7.22.0 — LE RESTANT PARLE : une ligne partiellement versée se
    # déclare de son restant (le montant de l'expédition moins ce qui est
    # déjà confirmé).
    _restants = {int(_l[0]): max(0, int(_l[2] or 0)
                                 - (int(_l[17] or 0)
                                    if len(_l) > 17 else 0))
                 for _l in _cibles}
    # v7.26.1 — le total du geste : les restants des lignes, PLUS la
    # mensuelle déclarée ici, PLUS le restant de l'abonnement.
    _tot_cibles = (sum(_restants.values())
                   + (_mens_geste["montant"] if _mens_geste else 0)
                   + (_abo_geste or 0))
    _n_dettes = (len(_cibles) + (1 if _mens_geste else 0)
                 + (1 if _abo_geste else 0))
    if _mens_geste or _abo_geste:
        _lbl_dettes = (f"{_n_dettes} dette{'s' if _n_dettes > 1 else ''}"
                       f" · {_fr(_tot_cibles)} FCFA")
    elif len(_cibles) > 1:
        _lbl_dettes = f"{len(_cibles)} ligne(s) · {_fr(_tot_cibles)} FCFA"
    else:
        _lbl_dettes = f"{_fr(_tot_cibles)} FCFA"
    st.success(
        "📮 Ta déclaration de versement — " + _lbl_dettes
        + ". Dis comment tu as versé et où : ta responsable d'équipe "
          "confirme dans sa caisse (« 💰 Versement ») et chaque dette "
          "passe réglée.")
    for _l in _cibles:
        _d_l = safe_date(_l[3])
        _d_txt = _d_l.strftime("%d/%m/%Y") if _d_l else (_l[3] or "—")
        _prec = str(_l[7] or "").strip() if len(_l) > 7 else ""
        _rest_l = _restants[int(_l[0])]
        st.markdown(f"<span style='font-size:0.8rem; color:#5a5470;'>"
                    f"{_lbls_types.get(_l[1], _l[1])}"
                    + (f" — {_prec}" if _prec else "")
                    + f" du {_d_txt} · {_fr(_rest_l)} FCFA"
                    + (f" (sur {_fr(_l[2] or 0)} — déjà versé "
                       f"{_fr(int(_l[2] or 0) - _rest_l)})"
                       if _rest_l < int(_l[2] or 0) else "")
                    + "</span>", unsafe_allow_html=True)
    # v7.26.1 — LES DETTES DU « TOUT RÉGLER » SE DISENT AUSSI : la
    # mensuelle et l'abonnement portent leur chip, comme dans l'encart —
    # le membre voit TOUT ce que le geste va déclarer.
    if _mens_geste:
        _mois_lbls_d = {1: "Janv.", 2: "Févr.", 3: "Mars", 4: "Avr.",
                        5: "Mai", 6: "Juin", 7: "Juil.", 8: "Août",
                        9: "Sept.", 10: "Oct.", 11: "Nov.", 12: "Déc."}
        st.markdown(
            "<span style='font-size:0.8rem; color:#1b5e20;"
            " background:#e8f5e9; border:1px solid #a5d6a7;"
            " border-radius:8px; padding:2px 8px; display:"
            "inline-block; margin:1px 0;'>⏳ à régler · 🧮 Mensuelle — "
            + ", ".join(_mois_lbls_d.get(_m, str(_m))
                        for _m in _mens_geste["mois"])
            + f" · {_fr(_mens_geste['montant'])} FCFA</span>",
            unsafe_allow_html=True)
    if _abo_geste:
        _nat_d = ("Abonnement"
                  if _du_t["abonnement_nature"] == "abonnement"
                  else "Réabonnement")
        _verse_d = int(_du_t.get("abonnement_verse") or 0)
        _seg_verse_d = (f" · déjà versé {_fr(_verse_d)}"
                        if _verse_d > 0 else "")
        _ech_d = str(_du_t.get("abonnement_echeance") or "")
        try:
            _ech_d = date.fromisoformat(_ech_d).strftime("%d/%m/%Y")
        except Exception:
            pass
        st.markdown(
            "<span style='font-size:0.8rem; color:#1b5e20;"
            " background:#e8f5e9; border:1px solid #a5d6a7;"
            " border-radius:8px; padding:2px 8px; display:"
            "inline-block; margin:1px 0;'>⏳ à régler · 📅 " + _nat_d
            + f" {_annee} - {_annee + 1} · {_fr(_abo_geste)} FCFA"
            + _seg_verse_d
            + (f" · échéance le {_ech_d}" if _ech_d else "")
            + "</span>", unsafe_allow_html=True)
    _mode_lbl = st.selectbox("Mode de paiement", list(_modes_lbls.values()),
                             key="cotis_decl_mode",
                             help="Comment ton versement est passé — "
                                  "espèces, Wave, Orange Money…")
    _dest_lbl = st.selectbox("Reçu par", _dest_lbls, key="cotis_decl_dest",
                             help="La Note de la maison : 🏠 l'équipe "
                                  "(espèces ou Wave), ⛪ la paroisse avec "
                                  "l'accord de ton responsable d'équipe "
                                  "(espèces ou Wave), 🏘️ le diocèse avec "
                                  "l'accord de ton responsable d'équipe puis "
                                  "celui du responsable de ta paroisse "
                                  "(Wave).")
    # v7.22.0 — LA PRÉCISION DE LA MAISON : le versement PARTIEL ne
    # concerne que la trésorerie de l'équipe, depuis ton espace personnel
    # (une ligne à la fois). Vers la paroisse ou le diocèse — comme avec
    # le « Tout régler » — le versement se déclare TOTAL.
    _montant_decl_l = None
    if _mono and _dest_codes[_dest_lbl] == "equipe" and len(_cibles) == 1:
        _l_u = _cibles[0]
        _rest_u = _restants[int(_l_u[0])]
        _montant_decl_l = st.number_input(
            "Montant que tu déclares avoir versé (FCFA)",
            min_value=1, max_value=max(1, _rest_u),
            value=max(1, _rest_u), step=500,
            key="cotis_decl_mont_ligne",
            help="Partiel ou total — un versement partiel compte déjà : "
                 "le restant se règle à ta prochaine rencontre avec ta "
                 "responsable.")
    elif _mono and len(_cibles) == 1:
        st.caption("🏛️ Vers la paroisse ou le diocèse, le versement se "
                   "déclare TOTAL (" + _fr(_tot_cibles)
                   + " FCFA) — le versement partiel ne concerne que la "
                   "trésorerie de ton équipe.")
    _pc1, _pc2 = st.columns(2)
    with _pc1:
        if st.button("📮 Déclarer mon versement", key="cotis_decl_go",
                     type="primary",
                     help="Ta déclaration part à ta responsable d'équipe — "
                          "elle confirme, la ligne passe réglée."):
            _mode_code = {v: k for k, v in _modes_lbls.items()}[_mode_lbl]
            _dest_code = _dest_codes[_dest_lbl]
            _ok_n = 0
            for _l in _cibles:
                _geste_l = None
                if (_montant_decl_l is not None and len(_cibles) == 1
                        and _dest_code == "equipe"
                        and int(_l[0]) == int(_cibles[0][0])):
                    _geste_l = int(_montant_decl_l)
                if cotis_div_declare(_l[0], _mode_code,
                                     destination=_dest_code,
                                     montant=_geste_l):
                    _ok_n += 1
            # v7.26.1 — LE « TOUT RÉGLER » POSE TOUT : la mensuelle (ses
            # mois) et l'abonnement (son restant) suivent les lignes, le
            # même mode et le même « Reçu par » pour l'ensemble du geste.
            if _mens_geste:
                if cotis_declaration_poser(
                        _mid, _annee, "mensuelle", _mens_geste["montant"],
                        mois=_mens_geste["mois"], mode_paiement=_mode_code,
                        destination=_dest_code):
                    _ok_n += 1
            if _abo_geste:
                if cotis_declaration_poser(
                        _mid, _annee, "abonnement", _abo_geste,
                        mode_paiement=_mode_code, destination=_dest_code):
                    _ok_n += 1
            if st.session_state.get('cotis_decl_id'):
                del st.session_state['cotis_decl_id']
            if st.session_state.get('cotis_decl_tous'):
                del st.session_state['cotis_decl_tous']
            if _ok_n:
                _plur = "s" if _ok_n > 1 else ""
                # v7.26.1 — le mot suit le geste : des dettes variées
                # (mensuelle, abonnement) ne s'appellent plus « lignes ».
                _lib_n = "dette" if (_mens_geste or _abo_geste) else "ligne"
                # v7.18.0 — LE MOT JUSTE : au-delà de ta maison, la
                # déclaration attend l'accord du responsable direct avant
                # d'arriver à la caisse qui reçoit.
                # v7.19.0 — LA CHAÎNE : chaque porte se dit dans son ordre —
                # l'équipe d'abord, puis la paroisse (diocèse).
                _chaine_n = cotis_autorisation_requise(
                    _dest_code, membre[10], membre[11])
                if _chaine_n:
                    _etapes_n = []
                    if "equipe" in _chaine_n:
                        _etapes_n.append("ta responsable d'équipe")
                    if "paroisse" in _chaine_n:
                        _etapes_n.append("le responsable de ta paroisse")
                    _qui_n = " ; puis ".join(
                        ["l'autorisation de " + _q for _q in _etapes_n])
                    _caisse_n = ("la caisse de la paroisse"
                                 if _dest_code == "paroisse"
                                 else "la caisse du diocèse")
                    st.session_state['cotis_decl_flash'] = (
                        "🕊️ Ton versement est déclaré à " + _caisse_n
                        + f" ({_ok_n} {_lib_n}{_plur}) — il attend d'abord "
                        + _qui_n + " : une fois les accords posés, "
                        + _caisse_n + " confirmera.")
                else:
                    # v7.22.0 — LE MOT JUSTE : un versement partiel se dit
                    # — la ligne garde son restant, en toute clarté.
                    _partiel_n = (_montant_decl_l is not None
                                  and len(_cibles) == 1
                                  and int(_montant_decl_l) < _tot_cibles)
                    st.session_state['cotis_decl_flash'] = (
                        "🕊️ Ton versement ("
                        + (_fr(int(_montant_decl_l)) if _montant_decl_l
                           else _fr(_tot_cibles))
                        + " FCFA) est déclaré — ta responsable d'équipe le "
                        f"confirmera dans sa caisse ({_ok_n} {_lib_n}{_plur}). "
                        + ("Le restant de la ligne reste à régler — le "
                           "membre le voit « ⏳ à régler »."
                           if _partiel_n else
                           "La ligne porte ta déclaration dans « 💰 État de "
                           "mes cotisations »."))
            else:
                st.session_state['cotis_decl_flash'] = (
                    "La déclaration n'a pas pu être posée — réessaie.")
            st.rerun()
    with _pc2:
        if st.button("✖ Annuler", key="cotis_decl_non",
                     help="Rien n'est posé — ton encart reste tel quel."):
            if st.session_state.get('cotis_decl_id'):
                del st.session_state['cotis_decl_id']
            if st.session_state.get('cotis_decl_tous'):
                del st.session_state['cotis_decl_tous']
            st.rerun()


def _cases_memoire(matloc, nb=14):
    """v7.15.1 — LA GRILLE DES DERNIERS JOURS, posée hors carte pour servir
    deux fois : « 📿 Mémoire de mes dizaines » (la mienne) et « 🛖 Mémoire
    de l'aubergiste » (celle de qui me porte). Retourne le HTML des cases
    (le jour récent d'abord, ✨ pour aujourd'hui) ou None si la lecture
    dort — jamais d'exception."""
    if not matloc:
        return None
    try:
        _serie = serie_dizaines_membre(matloc, nb)
    except Exception:
        return None
    _cases = ""
    for (_j, _fait) in reversed(_serie):  # le jour récent d'abord
        try:
            _lib = date.fromisoformat(_j).strftime("%d/%m")
        except Exception:
            _lib = _j[5:]
        _auj = "✨" if _j == date.today().isoformat() else ""
        _cases += ('<div style="min-width:42px; flex:1 0 42px; background:'
                   + ("#1b2a5e" if _fait else "#121a45")
                   + '; border:1px solid ' + ("#FFD700" if _fait else "#27306b")
                   + '; border-radius:8px; padding:5px 2px; text-align:center;">'
                     '<div style="color:' + ("#FFD000" if _fait else "#5a6398")
                   + '; font-weight:bold; font-size:0.82rem;">'
                   + ("✅" if _fait else "·") + '</div>'
                     '<div style="color:#8a93c9; font-size:0.62rem;">' + _auj
                   + _lib + '</div></div>')
    return _cases


def _carte_memoire_membre(matloc=None):
    """v7.13.1 — « 📿 Mémoire de mes dizaines », cadre bien doré posé entre
    la carte de bienvenue et « 📿 Ta dizaine du jour » : les 14 derniers
    jours (le plus récent d'abord, ✨03/11 → 02/11 → …), le compteur du
    mois et la flamme des jours de suite. La fidélité se voit — sans jamais
    surveiller. v7.15.1 — la grille vient de _cases_memoire, la même qui
    nourrit la carte de l'aubergiste."""
    if not matloc:
        return
    _cases = _cases_memoire(matloc, 14)
    if _cases is None:
        return
    try:
        _mois, _flamme = compteur_dizaines_mois(matloc)
        _serie = serie_dizaines_membre(matloc, 14)
    except Exception:
        return
    _total = sum(1 for (_j, _f) in _serie if _f)
    st.markdown(
        '<div style="background:#121a45; border:2px solid #FFD700; border-radius:15px;'
        ' padding:14px 16px; margin:10px;">'
        '<div style="color:#FFD000; font-weight:bold; font-size:1rem;">'
        '📿 Mémoire de mes dizaines</div>'
        '<div style="border-left:2px solid #FFD700; padding-left:8px;'
        ' margin-top:7px; color:#ffffff; font-weight:bold; font-size:0.72rem;'
        ' font-style:italic; line-height:1.5;">« Prends soin de cet homme. '
        'Et ce que tu dépenseras en plus, je te le rendrai quand je '
        'reviendrai. » — Luc 10,35</div>'
        '<div style="color:#8a93c9; font-size:0.78rem; margin-top:4px;">'
        'Ta fidélité du jour — les 14 derniers jours</div>'
        '<div style="display:flex; flex-wrap:wrap; gap:5px; margin:10px 0 6px 0;">'
        + _cases + '</div>'
        '<div style="color:#e8eaf6; font-size:0.85rem; margin-top:6px;">📿 '
        + str(_total) + ' dizaine(s) sur 14 jours · ' + str(_mois) + ' ce mois'
        + (" · 🔥 " + str(_flamme) + " jour(s) de suite" if _flamme else "")
        + '</div></div>', unsafe_allow_html=True)


def _carte_aubergiste(matloc=None):
    """v7.15.1 — « 🛖 Mémoire de l'aubergiste : Luc 10,35 », au mot près de
    la définition du diocèse : la « 📿 Mémoire de mes dizaines » de celui /
    celle qui ME porte dans la ⛓️ chaîne de prière — « Tout simplement ».
    La carte montre : SON maillon (« N° 14 — X prie pour Y — N° méd. 10. »,
    la voix même de la séance), « 🕯️ Son intention (N° méd. 10) » —
    l'intention posée à MON N° méd., celle qu'il/elle veille pour moi —,
    puis SA fidélité des 14 derniers jours, simplifiée. Sans séance
    enregistrée (ou hors de la chaîne du jour), les N° méd. entrent en
    action : ordre croissant, le N° méd. juste sous le mien me porte, la
    chaîne se referme toute seule. Sans intention posée à mon N° méd. :
    règle de la maison — « La Paix dans le monde » veille jusqu'à la
    prochaine séance. Lecture seule. v7.15.2 — à la demande du diocèse :
    le sous-titre « La 📿 mémoire de celui / celle qui me porte » et le
    garde-fou « Aucune dizaine notée… » quittent la carte (le titre et le
    sceau disent tout) ; le sceau de Luc 10,35 s'agrandit et passe en
    gras. La carte se montre à coup sûr (elle ne se dérobe jamais : quand
    l'aubergiste n'est pas encore identifiable, elle le dit)."""
    if not matloc:
        return

    def _esc(_t):
        return html.escape(str(_t or ""))

    def _d_fr(_iso):
        _d = safe_date(_iso)
        return _d.strftime("%d/%m/%Y") if _d else str(_iso or "")

    _or, _nuit, _doux = "#FFD700", "#121a45", "#8a93c9"
    _titres, _corps = "#FFD000", "#e8eaf6"
    _blocs = []

    # ---- l'en-tête ----
    _blocs.append('<div style="color:' + _titres + '; font-weight:bold; font-size:1rem;">'
                  '🛖 Mémoire de l’aubergiste — Luc 10,35</div>')

    # ---- qui me porte ? (la séance d'abord, les N° méd. ensuite) ----
    try:
        _aub = aubergiste_du_membre(matloc)
    except Exception as e:
        logger.warning(f"_carte_aubergiste (aubergiste) : {e!r}")
        _aub = None
    _mon_nom = None
    try:
        _r_moi = c.execute("SELECT nom, prenom FROM membres WHERE matloc=? LIMIT 1",
                           (str(matloc or "").upper().strip(),)).fetchone()
        if _r_moi:
            _mon_nom = (str(_r_moi[0] or "") + " " + str(_r_moi[1] or "")).strip() or None
    except Exception as e:
        logger.warning(f"_carte_aubergiste (mon nom) : {e!r}")

    if not _aub or not _aub.get("aub_matloc"):
        # L'aubergiste attend — la carte reste visible, elle explique.
        if not (_aub and _aub.get("equipe_id")):
            _blocs.append('<div style="color:' + _corps + '; font-size:0.85rem; margin-top:8px;">'
                          '🛖 L’aubergiste attend : dès que ton équipe sera reliée à la '
                          '⛓️ chaîne (prière mensuelle enregistrée), celui / celle qui te '
                          'porte montrera sa fidélité ici.</div>')
        else:
            _blocs.append('<div style="color:' + _corps + '; font-size:0.85rem; margin-top:8px;">'
                          '🛖 L’aubergiste attend : dès que les N° méd. de ton équipe '
                          'seront posés (1 à 20, dans « 👤 Mes membres »), la chaîne se '
                          'refermera toute seule et sa fidélité viendra ici.</div>')
        # v7.15.2 — le sceau agrandi et en gras (demande du diocèse).
        _blocs.append('<div style="border-top:1px solid ' + _or + '; margin-top:10px; padding-top:7px; '
                      'color:' + _doux + '; font-size:0.95rem; font-weight:bold; font-style:italic;">'
                      '« Prends soin de cet homme. Et ce que tu dépenseras en plus, je te le rendrai '
                      'quand je reviendrai. » — Luc 10,35</div>')
        st.markdown('<div style="background:' + _nuit + '; border:2px solid ' + _or
                    + '; border-radius:15px; padding:14px 16px; margin:10px;">'
                    + "".join(_blocs) + '</div>', unsafe_allow_html=True)
        return

    # ---- SON maillon (la voix même de la séance) ----
    _ml_moi = (f"{_esc(_mon_nom) if _mon_nom else 'moi'}"
               f" — N° méd. {int(_aub['mon_num']):02d}"
               if _aub.get("mon_num") is not None else "moi")
    if _aub.get("via") == "seance":
        _blocs.append('<div style="color:' + _corps + '; font-size:0.88rem; margin-top:8px;">'
                      '⛓️ Séance du <b>' + _d_fr(_aub.get("seance_date")) + '</b> — '
                      'N° ' + str(int(_aub["aub_num"])).zfill(2) + ' — <b>'
                      + _esc(_aub["aub_nom"]) + '</b> prie pour <b>' + _ml_moi + '</b>.</div>')
    else:
        _blocs.append('<div style="color:' + _corps + '; font-size:0.88rem; margin-top:8px;">'
                      '⛓️ Pas de séance enregistrée — les N° méd. entrent en action '
                      '(ordre croissant, la chaîne se referme toute seule) : '
                      'N° ' + str(int(_aub["aub_num"])).zfill(2) + ' — <b>'
                      + _esc(_aub["aub_nom"]) + '</b> prie pour <b>' + _ml_moi + '</b>.</div>')

    # ---- SON intention — l'intention posée à MON N° méd. ----
    # (pas de règle d'or ici, à dessein : c'est MA propre intention qu'il /
    # elle porte pour moi — la demande du diocèse, « Son intention (N° 10) ».)
    _depot = None
    if _aub.get("mon_num") is not None:
        try:
            _depot = intention_reserve_pour_numero(
                int(_aub["mon_num"]), equipe_id=int(_aub["equipe_id"]),
                en_place=True)
        except Exception as e:
            logger.warning(f"_carte_aubergiste (dépôt) : {e!r}")
            _depot = None
    if _depot and str(_depot[0] or "").strip():
        _blocs.append('<div style="background:#1b2a5e; border:1px solid ' + _or
                      + '; border-radius:10px; padding:8px 10px; margin:8px 0 4px 0;">'
                      '<div style="color:' + _titres + '; font-size:0.8rem;">🕯️ Son intention '
                      '(N° méd. ' + str(int(_aub["mon_num"])).zfill(2) + ')</div>'
                      '<div style="color:' + _corps + '; font-size:0.86rem; font-style:italic; margin-top:3px;">« '
                      + _esc(str(_depot[0]).strip()) + ' »</div></div>')
    else:
        _blocs.append('<div style="color:' + _corps + '; font-size:0.85rem; margin-top:6px;">'
                      '🕊️ Aucune intention posée à ton N° méd. '
                      + (str(int(_aub["mon_num"])).zfill(2) if _aub.get("mon_num") is not None else "—")
                      + ' : règle de la maison — ensemble, elle veille avec moi sur '
                      '<b>« La Paix dans le monde »</b> jusqu’à la prochaine séance.</div>')

    # ---- SA mémoire — la « 📿 Mémoire de mes dizaines » de qui me porte ----
    _cases = _cases_memoire(_aub["aub_matloc"], 14)
    if _cases is not None:
        _tot_a = 0
        _mois_a, _fl_a = 0, 0
        try:
            _serie_a = serie_dizaines_membre(_aub["aub_matloc"], 14)
            _tot_a = sum(1 for (_j, _f) in _serie_a if _f)
            _mois_a, _fl_a = compteur_dizaines_mois(_aub["aub_matloc"])
        except Exception as e:
            logger.warning(f"_carte_aubergiste (sa mémoire) : {e!r}")
        _blocs.append('<div style="color:' + _titres + '; font-size:0.85rem; font-weight:bold; margin-top:10px;">'
                      '📿 Sa mémoire de dizaines — les 14 derniers jours</div>'
                      '<div style="display:flex; flex-wrap:wrap; gap:5px; margin:8px 0 4px 0;">'
                      + _cases + '</div>'
                      '<div style="color:' + _corps + '; font-size:0.85rem;">📿 '
                      + str(_tot_a) + ' dizaine(s) sur 14 jours · ' + str(_mois_a) + ' ce mois'
                      + (" · 🔥 " + str(_fl_a) + " jour(s) de suite" if _fl_a else "")
                      + '</div>')

    # ---- le sceau de l'Écriture ----
    # v7.15.2 — le sceau agrandi et en gras (demande du diocèse).
    _blocs.append('<div style="border-top:1px solid ' + _or + '; margin-top:10px; padding-top:7px; '
                  'color:' + _doux + '; font-size:0.95rem; font-weight:bold; font-style:italic;">'
                  '« Prends soin de cet homme. Et ce que tu dépenseras en plus, je te le rendrai '
                  'quand je reviendrai. » — Luc 10,35</div>')

    st.markdown('<div style="background:' + _nuit + '; border:2px solid ' + _or
                + '; border-radius:15px; padding:14px 16px; margin:10px;">'
                + "".join(_blocs) + '</div>', unsafe_allow_html=True)


def _route_vers_application(route, matloc=None):
    """v7.13.14 — la route du téléphone, emballée pour les Navigateurs.

    Le lien nu « madizaine://… » laissait le Navigateur sur une page
    muette quand la porte du manifeste n'était pas trouvée : une nouvelle
    page s'ouvrait, plus rien ne se passait. L'emballage
    intent://…#Intent;scheme=…;package=…;S.browser_fallback_url=…;end dit
    AUSSI qui sonner (le paquet de MA DIZAINE), et s'il ne trouve
    l'application il REVIENT à la page Espace du membre — jamais une page
    d'erreur. Chrome reconstruit exactement « madizaine://pont?… » : le
    téléphone reçoit la même route qu'avant, recevoirPont est intact."""
    _secours = URL_ESPACE_SPIRITUEL + "/?espace=1"
    if matloc:
        _secours += "&matloc=" + urllib.parse.quote(str(matloc).strip().upper())
    return ("intent://" + route
            + "#Intent;scheme=madizaine"
            + ";package=com.example.madizaineapp"
            + ";S.browser_fallback_url=" + urllib.parse.quote(_secours, safe="")
            + ";end")


def _pont_memoire_hors_ligne(membre):
    """v7.13.13 — LE PONT DE LA MÉMOIRE ET DU PROFIL (hors-ligne ↔ Espace), l'unité
    demandée : « ce qui est saisi en hors-ligne se répercute dans le web et
    vice-versa sans intervention extérieure ».
    · REÇOIT — ?pont_jours=2026-11-08,2026-11-09 : les journées priées hors
      ligne que le téléphone glisse dans l'adresse quand le réseau revient.
      Elles sautent dans le journal par la MÊME porte que le livre
      (importer_dizaines_hors_ligne : UNIQUE(matloc, jour) — une journée ne
      se compte jamais deux fois), un mot doux le dit, puis l'adresse
      s'allège (le paramètre part, comme ?push_abo avant lui).
    · LA PORTE DU PROFIL (v7.13.13) — ?pont=profil : l'incursion demandée —
      la toute première fois et chaque changement de lien se font sur le
      net. L'Espace pose une carte dorée et UN bouton de la maison
      (« ✋ Reprendre dans l'application » — v7.13.14 : plus de bouton
      doré improvisé, la NOTE du pasteur) : la route madizaine://
      emballée en intent:// porte le profil complet (nom, équipe,
      paroisse, WhatsApp, N° méd.), l'intention portée et la fidélité du
      web. Lecture seule — la base ne se touche jamais.
    · DONNE — <div id="pont_memoire" hidden data-jours="…"> : la fidélité
      du membre (90 derniers jours), posée invisible dans la page ; le
      téléphone la lit dès que la page est peinte et sa carte « 📿 Mémoire
      de mes dizaines » se met à jour des deux côtés.
    La base n'est jamais touchée directement : tout passe par la porte
    existante, et seuls les jours véritables (ISO, jamais demain) entrent."""
    _mat = str(membre[3] or "").strip().upper()
    if not _mat:
        return
    _nom = ((membre[1] or "") + " " + (membre[2] or "")).strip()

    # ---- 0) LE MOT DOUX QUI SURVIT (v7.18.0) — la leçon du terrain ----
    # Le versement des journées allège l'adresse (del pont_jours), ce qui
    # relance la page AUSSITÔT : le mot doux rendu pendant le tour du
    # versement s'effaçait au tour suivant — sur un écran lent, le fidèle
    # ne le voyait JAMAIS et croyait le pointage perdu. Il est posé en
    # session au moment du versement et rendu ICI, au tour suivant, une
    # seule fois : il traverse le nettoyage de l'adresse et reste affiché.
    _flash_pont = st.session_state.pop("pont_flash", None)
    if _flash_pont:
        try:
            (st.success if _flash_pont[0] == "ok" else st.warning)(
                _flash_pont[1])
        except Exception:
            pass

    # ---- 1) REÇOIR : les journées annoncées par le téléphone ----
    _pj = st.query_params.get("pont_jours")
    if isinstance(_pj, list):
        _pj = _pj[0] if _pj else None
    if _pj:
        _jours = []
        for _b in str(_pj).split(","):
            _b = _b.strip()
            try:
                if date.fromisoformat(_b) <= date.today():
                    _jours.append(_b)
            except ValueError:
                continue
        if _jours:
            try:
                _aj, _dj, _ig = importer_dizaines_hors_ligne(
                    matloc=_mat, nom=_nom or None, equipe_id=membre[10],
                    paroisse_id=membre[11], est_membre=True, jours=_jours)
                st.session_state["pont_recues"] = int(_aj) + int(_dj)
                # v7.15.2 — le mot doux naît ICI (sous l'entête, depuis que
                # le pont vit après elle) et plus jamais au-dessus.
                # v7.18.0 — il se pose AUSSI en session (« pont_flash ») :
                # le nettoyage de l'adresse relance la page au tour suivant,
                # le mot rendu pendant ce tour s'effaçait avant d'être lu —
                # le fidèle croyait son pointage perdu. Le tour suivant le
                # rend (section 0), une seule fois.
                if _aj:
                    _mot_pont = (
                        "🕊️ " + str(_aj)
                        + (" journée" if _aj == 1 else " journées")
                        + " priée(s) hors ligne "
                        + ("vient de rejoindre" if _aj == 1 else "viennent de rejoindre")
                        + " ta chaîne de prière — Merci Sainte Mère pour ta fidélité ! 📿")
                    st.session_state["pont_flash"] = ("ok", _mot_pont)
                    st.success(_mot_pont)
                elif _dj:
                    _phr = ("Ta journée priée hors ligne était déjà dans la chaîne"
                            if _dj == 1 else
                            "Tes " + str(_dj) + " journées priées hors ligne étaient "
                            "déjà dans la chaîne")
                    _phr = _phr + " — rien n'a été recompté. 🕊️"
                    st.session_state["pont_flash"] = ("warn", _phr)
                    st.warning(_phr)
            except Exception:
                logger.warning("_pont_memoire_hors_ligne : réception manquée")
        # l'adresse s'allège — le paramètre a vécu
        try:
            del st.query_params["pont_jours"]
        except Exception:
            pass

    # ---- 2) DONNER : la fidélité du web, lisible par les deux berges ----
    try:
        _serie = serie_dizaines_membre(_mat, 90)
        _mes_jours = ",".join(str(_j) for (_j, _f) in _serie if _f)
    except Exception:
        _mes_jours = ""

    # ---- 3) LA PORTE DU PROFIL (v7.13.13) — l'incursion du téléphone :
    # ?pont=profil arrive de la première page (« Ton lien personnel ») ou
    # de « 🔄 Actualiser depuis l'Espace ». La carte ci-dessous porte TOUT
    # ce que le téléphone vient chercher, en UN bouton : le profil complet,
    # l'intention portée, et la fidélité déjà cochée ici (la seconde berge
    # fait le reste en continu, sous la carte mémoire).
    _pp = st.query_params.get("pont")
    if isinstance(_pp, list):
        _pp = _pp[0] if _pp else None
    if _pp and str(_pp).strip().lower() == "profil":
        _params = {"p": "1", "matloc": _mat}
        if str(membre[2] or "").strip():
            _params["prenom"] = str(membre[2]).strip()
        if str(membre[1] or "").strip():
            _params["nom"] = str(membre[1]).strip()
        if _nom:
            _params["ncomplet"] = _nom
        if str(membre[8] or "").strip():
            _params["equipe"] = str(membre[8]).strip()
        if str(membre[9] or "").strip():
            _params["paroisse"] = str(membre[9]).strip()
        if str(membre[4] or "").strip():
            _params["whatsapp"] = str(membre[4]).strip()
        if str(membre[7] or "").strip():
            _params["med"] = str(membre[7]).strip()
        try:
            _itx, _iqui = intention_du_prochain_detail(matloc=_mat)
            if _itx and str(_itx).strip():
                _params["intention"] = str(_itx).strip()
                if _iqui and str(_iqui).strip():
                    _params["qui"] = str(_iqui).strip()
        except Exception:
            logger.warning("pont profil : intention indisponible")
        # v7.15.2 — L'AUBERGISTE VOYAGE AVEC LE PROFIL : la carte « 🛖
        # Mémoire de l'aubergiste : Luc 10,35 » de l'application (MA DIZAINE)
        # dira la même chose que la carte de l'Espace, au mot près — SON N°,
        # SON nom, la séance en vigueur (ou rien), « Son intention » (celle
        # posée à MON N° méd., la voix même de la carte web) et SA fidélité
        # des 14 derniers jours. Lecture pure — la base n'est pas touchée.
        try:
            _aub_p = aubergiste_du_membre(_mat)
            if _aub_p and _aub_p.get("aub_matloc"):
                _params["aub"] = str(int(_aub_p["aub_num"]))
                _params["aubnom"] = str(_aub_p["aub_nom"]).strip()
                if _aub_p.get("via") == "seance" and _aub_p.get("seance_date"):
                    _params["aubdate"] = str(_aub_p["seance_date"])
                if _aub_p.get("mon_num") is not None:
                    try:
                        _sitx, _squ = intention_reserve_pour_numero(
                            int(_aub_p["mon_num"]),
                            equipe_id=int(_aub_p["equipe_id"]), en_place=True) \
                            or (None, None)
                        if _sitx and str(_sitx).strip():
                            _params["sitx"] = str(_sitx).strip()
                    except Exception:
                        logger.warning(
                            "pont profil : intention de l'aubergiste indisponible")
                try:
                    _sja = serie_dizaines_membre(
                        str(_aub_p["aub_matloc"]).strip().upper(), 14)
                    _aubj = ",".join(_j for (_j, _f) in _sja if _f)
                    if _aubj:
                        _params["aubj"] = _aubj
                except Exception:
                    pass
        except Exception:
            logger.warning("pont profil : aubergiste indisponible")
        # v7.27.0 — LES COTISATIONS VOYAGENT AVEC LE PROFIL (demande du
        # pasteur : « juste qu'elles voient le point de leurs cotisations ;
        # si elles veulent payer ou avoir d'amples informations elles se
        # rendent sur le web ») : le téléphone — l'autre berge du pont —
        # montre le POINT dans la carte « 👤 Mon profil », sur la même
        # ligne que le titre, même sans réseau. Deux champs de lecture
        # pure : cotis = le « Total dû à ce jour » (le même que le popover
        # « 💰 État de mes cotisations », « 0 » = à jour) et cotisan =
        # l'année pastorale. La base n'est jamais touchée ; une lecture
        # blessée ne retient personne — le pont vit quand même.
        # v7.28.2 — LE GREFFON REVIENT : la fusion du 24/12 l'avait laissé
        # sur la berge de l'atelier — depuis v7.27.4 la porte ne glissait
        # plus le montant dans la route madizaine:// et le point de la
        # carte « 👤 Mon profil » du téléphone restait « 💰 — » quoi qu'on
        # fasse.
        try:
            _du_pont = cotis_div_total_du(membre[0], get_periode_pastorale()[0])
            _params["cotis"] = str(int((_du_pont or {}).get("total") or 0))
            _an_pont = int(get_periode_pastorale()[0])
            _params["cotisan"] = str(_an_pont) + "-" + str(_an_pont + 1)
        except Exception:
            logger.warning("pont profil : cotisations indisponibles")
        if _mes_jours:
            _params["jours"] = _mes_jours
        _qs = urllib.parse.urlencode(_params, quote_via=urllib.parse.quote)
        _lien_espace = "?espace=1&matloc=" + urllib.parse.quote(_mat)
        _nb_jours = _mes_jours.count(",") + 1 if _mes_jours else 0
        _nb_infos = len(_params) - 2 - (1 if _nb_jours else 0)
        _resum = (str(_nb_infos) + " informations de ton profil"
                  if _nb_infos > 0 else "ton profil")
        if _nb_jours:
            _resum += (" · " + str(_nb_jours)
                       + (" journée" if _nb_jours == 1 else " journées")
                       + " de fidélité")
        _lien_app = _route_vers_application("pont?" + _qs, _mat)
        st.markdown(
            '<div style="background:#121a45; border:2px solid #FFD700; '
            'border-radius:15px; padding:16px 18px; margin:10px 10px 6px 10px; '
            'text-align:center;">'
            '<div style="color:#FFD000; font-weight:bold; font-size:1.1rem;">'
            '🕊 Le pont vers l\'application</div>'
            '<div style="color:#e8eaf6; font-size:0.92rem; margin:8px 0 4px 0;">'
            'Ton téléphone vient chercher ' + _resum + '.</div>'
            '<div style="color:#8a93c9; font-size:0.82rem;">'
            'Touche le bouton : tout voyage en une seule fois, sans rien retaper.</div>'
            '</div>',
            unsafe_allow_html=True)
        # v7.13.14 — le bouton de la maison (NOTE : pas de bouton doré
        # improvisé ; le même style que « 📿 Égrener la dizaine »).
        st.link_button("✋ Reprendre dans l'application", _lien_app,
                       type="primary", width="stretch")
        st.markdown(
            '<div style="text-align:center; margin:0 10px 10px 10px;">'
            '<a href="' + html.escape(_lien_espace, quote=True) + '" '
            'style="color:#9fa6d8; font-size:0.82rem; text-decoration:underline;">'
            'Continuer vers l\'Espace →</a></div>',
            unsafe_allow_html=True)
        # la porte s'est ouverte : l'adresse s'allège (le paramètre a vécu)
        try:
            del st.query_params["pont"]
        except Exception:
            pass

    # ---- 4) LA FIDÉLITÉ INVISIBLE (les berges qui savent la lisent) ----
    _recues = st.session_state.pop("pont_recues", None)
    _html = ('<div id="pont_memoire" hidden data-jours="'
             + html.escape(_mes_jours) + '"')
    if _recues is not None:
        _html += ' data-recues="' + str(_recues) + '"'
    _html += '></div>'
    st.markdown(_html, unsafe_allow_html=True)


def _pont_visiteur_hors_ligne():
    """v7.24.0 — LE PONT DU VISITEUR : le livret hors-ligne embarqué des
    visiteurs annonce ses journées priées (?jrnais=…&pont_jours=…) et la
    chaîne les reçoit par la MÊME porte que les membres
    (importer_dizaines_hors_ligne, est_membre=False — type='visiteur',
    contrôle (jrnais, jour) : une journée ne se compte jamais deux fois).
    Le mot doux se rend sous l'entête et survit au nettoyage de l'adresse
    (la leçon v7.18.0 : posé en session, rendu au tour suivant)."""
    # ---- 0) LE MOT DOUX QUI SURVIT — le nettoyage de l'adresse relance
    # la page ; le mot rendu pendant le versement s'effacerait avant d'être
    # lu. Posé en session au versement, rendu ICI au tour suivant.
    _flash_pont = st.session_state.pop("pont_flash", None)
    if _flash_pont:
        try:
            (st.success if _flash_pont[0] == "ok" else st.warning)(
                _flash_pont[1])
        except Exception:
            pass
    # ---- 1) REÇOIR : les journées annoncées par le livret du visiteur ----
    _pj = st.query_params.get("pont_jours")
    if isinstance(_pj, list):
        _pj = _pj[0] if _pj else None
    _jrn_brut = st.query_params.get("jrnais")
    if isinstance(_jrn_brut, list):
        _jrn_brut = _jrn_brut[0] if _jrn_brut else None
    if not _pj or not _jrn_brut:
        return
    try:
        _jrn = int(str(_jrn_brut).strip())
    except (TypeError, ValueError):
        return
    if not (1 <= _jrn <= 31):
        return
    _jours = []
    for _b in str(_pj).split(","):
        _b = _b.strip()
        try:
            if date.fromisoformat(_b) <= date.today():
                _jours.append(_b)
        except ValueError:
            continue
    if _jours:
        try:
            _aj, _dj, _ig = importer_dizaines_hors_ligne(
                jrnais=_jrn, est_membre=False, jours=_jours)
            if _aj:
                _mot_pont = (
                    "🕊️ " + str(_aj)
                    + (" journée" if _aj == 1 else " journées")
                    + " priée(s) hors ligne "
                    + ("vient de rejoindre" if _aj == 1 else "viennent de rejoindre")
                    + " la chaîne de prière universelle — Merci pour ta fidélité ! 📿")
                st.session_state["pont_flash"] = ("ok", _mot_pont)
                st.success(_mot_pont)
            elif _dj:
                _phr = ("Ta journée priée hors ligne était déjà dans la chaîne"
                        if _dj == 1 else
                        "Tes " + str(_dj) + " journées priées hors ligne étaient "
                        "déjà dans la chaîne")
                _phr = _phr + " — rien n'a été recompté. 🕊️"
                st.session_state["pont_flash"] = ("warn", _phr)
                st.warning(_phr)
        except Exception:
            logger.warning("_pont_visiteur_hors_ligne : réception manquée")
    # l'adresse s'allège — les paramètres ont vécu
    try:
        del st.query_params["pont_jours"]
    except Exception:
        pass
    try:
        del st.query_params["jrnais"]
    except Exception:
        pass


def _bouton_retour_application(matloc=None):
    """v7.13.13 — LA SECONDE BERGE, le « retour dans l'application » posé par
    l'Espace : un bouton sous la carte mémoire. La route madizaine:// porte
    les journées cochées ici (90 derniers jours) ; l'application les fond
    dans sa propre mémoire en UNION (ce qui y était reste, rien ne s'efface
    jamais). v7.13.14 : bouton de la maison (NOTE : pas de bouton doré
    improvisé) et route emballée en intent:// — le Navigateur sait qui
    sonner, et revient à l'Espace au lieu d'une page morte."""
    if not matloc:
        return
    try:
        _serie = serie_dizaines_membre(str(matloc).strip().upper(), 90)
        _jours = ",".join(str(_j) for (_j, _f) in _serie if _f)
    except Exception:
        return
    if not _jours:
        return
    _n = _jours.count(",") + 1
    _lien_app = _route_vers_application(
        "pont?jours=" + urllib.parse.quote(_jours), str(matloc).strip().upper())
    st.link_button(
        "📱 " + str(_n) + (" journée" if _n == 1 else " journées")
        + " de fidélité — reprendre dans l'application",
        _lien_app, type="primary", width="stretch")


def _render_fil_actualites(pid=None, lien_theme=None, equipe_membre_id=None,
                           auteur_nom=None, intentions=True, matloc=None):
    """v7.6 — fil du jour BLINDÉ : la ligne est complétée à 5 cases avant
    tout accès par index. LOT C5 : dernière publication VISIBLE du contexte.
    v7.8-h : une alerte « 📖 Nouveau feuillet » couronne le fil quand le
    diocèse vient de publier le feuillet mensuel de prière.
    v7.8.15 — « 🙏 Vos intentions à une équipe » est réservée à l'Espace
    COMMUNAUTAIRE : intentions=False côté vue Membre (elle ne s'y affiche
    plus).
    v7.9.3 — FIL ALLÉGÉ (FIL_ALLEGEE=True) : le fil ne garde plus que la
    section attendue — la prière/méditation DU JOUR. Le Coin Affiche, la
    rubrique intentions (remontée AVANT « 🕯️ Un jour, une dizaine ») et les
    Actualités de la Paroisse ne s'affichent plus ici (code conservé).
    v7.9.18 — les ACTUALITÉS (publications « 📰 actualite » du Service
    Communication : affiches, BA, enseignements…) reviennent dans le fil,
    après la carte du jour — le fil allégé les avait fait disparaître
    totalement : deux publications n'apparaissaient NULLE PART dans
    l'Espace de Prière."""
    _alerte_feuillet_fil(lien_theme)
    # v7.9.19 — la carte vidéo a quitté la tête du fil : elle s'ouvre
    # désormais JUSTE AVANT LE PIED DE PAGE (demande explicite), dans
    # show_espace_membre, sur toutes les pages de l'Espace de Prière.

    cond, prm = ("AND (paroisse_cible IS NULL OR paroisse_cible = ?)", [pid]) if pid \
        else ("AND paroisse_cible IS NULL", [])
    dernier = c.execute(f"""SELECT type_contenu, titre, contenu_texte, image_url, fichier_url
                           FROM espace_spirituel
                           WHERE type_contenu IN ('priere', 'meditation') {cond}
                           ORDER BY date_publication DESC, id DESC LIMIT 1""", prm).fetchone()

    if dernier:
        ligne = list(dernier) + [None] * max(0, 5 - len(dernier))
        etiquette = {"priere": "🙏 ", "meditation": "📖 "}.get(ligne[0], "📿 Du jour")
        texte = ligne[2] or ""
        url_pdf = ligne[4]
        if not url_pdf:
            texte, url_pdf = _extraire_pdf_legacy(texte)

        # v7.8.11 — position de la photo : préfixe [droite]/[gauche] du lien
        # (choisi à la soumission) → image flottante DANS la carte, le texte
        # habille ; sinon l'image reste au-dessus (comportement initial).
        _pos_fil, _url_fil = _parser_pos_photo(ligne[3])
        _img_flottante = ""
        if _pos_fil in ("droite", "gauche") and _url_fil and str(_url_fil).startswith("http"):
            _img_flottante = ('<img src="' + html.escape(str(_url_fil)) + '" alt="" class="'
                              + ("rub-photo-fd" if _pos_fil == "droite" else "rub-photo-fg") + '">')
        elif ligne[3] and str(ligne[3]).startswith("http"):
            st.markdown(f'<img src="{ligne[3]}" alt="" class="rub-photo">', unsafe_allow_html=True)

        texte_html = texte.replace("\n", "<br>")
        st.markdown(
            f'<div class="rub-carte" style="padding:20px; text-align:center; margin:15px 10px;">'
            f'{_img_flottante}'
            f'<div class="rub-carte-titre" style="font-size:1.15rem; border-bottom:1px solid #27306b; padding-bottom:8px; margin-bottom:12px;">{etiquette} - {html.escape(ligne[1] or "")}</div>'
            f'<div class="rub-carte-txt" style="font-size:0.98rem; line-height:1.7; text-align:left;">{texte_html}</div>'
            f'<div style="clear:both;"></div>'
            f'</div>', unsafe_allow_html=True)

        if url_pdf:
            _render_pdf_inline(url_pdf)
    else:
        st.info("Aucun contenu spirituel n'a encore été publié.")

    # v7.9.18 — LES ACTUALITÉS RENTRENT DANS LE FIL : les publications
    # « 📰 actualite » (enseignements, salves, affiches…) du diocèse et de
    # la paroisse du contexte s'affichent APRÈS la carte du jour, pour le
    # public comme pour les membres. Le fil allégé (v7.9.3) les masquait
    # totalement : elles n'apparaissaient NULLE PART. La fonction se tait
    # d'elle-même quand il n'y en a pas — aucun écran pollué à vide.
    _render_actualites(pid)

    # v7.9.3 — FIL D'ACTUALITÉ ALLÉGÉ : une seule section reste dans le fil
    # (la prière/méditation du jour, ci-dessus). Le reste est conservé mais
    # masqué — repasser FIL_ALLEGEE à False pour retrouver l'ancien fil.
    if not FIL_ALLEGEE:
        _render_coin_affiche(pid)
        # v7.8.15 — « 🙏 Vos intentions à une équipe » JUSTE AVANT les actualités
        # de la paroisse — ESPACE COMMUNAUTAIRE UNIQUEMENT (retirée côté Membre).
        if intentions:
            _render_intentions_equipes(pid=pid, equipe_membre_id=equipe_membre_id,
                                       auteur_nom=auteur_nom)
        _render_actualites_paroisse(pid)


def _render_actualites_paroisse(pid=None):
    """📰 Actualités de la Paroisse (v7.8.6) — le fil de l'espace communautaire
    de la paroisse : les prochains évènements créés par ses ÉQUIPES (et par la
    paroisse elle-même). Périmètre strict : visible UNIQUEMENT dans le contexte
    de cette paroisse (QR paroissial ou membre de la paroisse) — jamais au-delà.
    La Réponse de Communion reste dans « 📅 Mes évènements » côté membre."""
    if not pid:
        return  # aucun contexte paroissial → pas d'actualité paroissiale
    try:
        evts = c.execute("""SELECT e.id, e.date_evenement, e.type_evenement, e.lieu,
                                   e.affiche_url, e.video_url, e.auteur_nom,
                                   eq.nom_equipe, e.equipe_id
                            FROM evenements e
                            LEFT JOIN equipes eq ON e.equipe_id = eq.id
                            WHERE e.date_evenement >= ?
                              AND (eq.paroisse_id = ? OR e.paroisse_id = ?)
                            ORDER BY e.date_evenement ASC LIMIT 5""",
                         (date.today().isoformat(), pid, pid)).fetchall()
    except Exception:
        return
    if not evts:
        return
    st.markdown('<h3 style="font-family:Georgia, serif;">📰 Actualités de la Paroisse</h3>',
                unsafe_allow_html=True)
    st.caption("🕊️ Les prochains évènements de votre communauté paroissiale — "
               "annoncés par ses équipes. Membre : signez votre présence dans "
               "« 📅 Mes évènements ».")
    for evt in evts:
        d_e = safe_date(evt[1])
        date_txt = d_e.strftime("%d/%m/%Y") if d_e else "Date à définir"
        delta = (d_e - date.today()).days if d_e else None
        delai = "🔴 Aujourd'hui !" if delta == 0 else "🟠 Demain" if delta == 1 else \
                (f"📅 Dans {delta} jours" if delta is not None else "")
        icone = {"Prière mensuelle": "🧎", "Prière commune": "🙏", "Prière spéciale": "✨",
                 "Pèlerinage": "🚶‍♂️", "Réunion": "🤝"}.get(evt[2], "📅")
        organisateur = f"👥 {evt[7]}" if evt[7] else "🏘️ La paroisse"
        entete = f"{icone} {evt[2]} — {date_txt} · {delai}" if delai else f"{icone} {evt[2]} — {date_txt}"
        with st.expander(entete):
            st.write(f"**🏢 Organisé par :** {organisateur}")
            st.write(f"**📍 Lieu :** {evt[3] or 'Lieu à définir'}")
            _eu, _eurl = _parser_pos_photo(evt[4])
            if _eurl and _eurl.startswith("http"):
                st.markdown(f'<img src="{_eurl}" alt="" class="rub-photo">', unsafe_allow_html=True)
            if evt[5] and str(evt[5]).startswith("http"):
                try:
                    st.video(evt[5], width="stretch")
                except Exception:
                    st.markdown(f"🎬 [Voir la vidéo]({evt[5]})")


def _enregistrer_presence(membre_id, evt_id, choix):
    try:
        deja = c.execute("SELECT id FROM suivi_presences WHERE membre_id=? AND evenement_id=?",
                         (membre_id, evt_id)).fetchone()
        if deja:
            c.execute("UPDATE suivi_presences SET statut=? WHERE id=?", (choix, deja[0]))
        else:
            c.execute("INSERT INTO suivi_presences (membre_id, evenement_id, statut) VALUES (?, ?, ?)",
                      (membre_id, evt_id, choix))
        commit_and_sync()
    except Exception:
        st.session_state["flash_warning"] = "⚠️ Impossible d'enregistrer votre réponse pour le moment. Réessayez."
        st.rerun()
        return
    st.session_state["flash_success"] = "Merci pour votre engagement ! 🙏"
    st.rerun()


# v7.9.14 — le chapelet doré relevé une fois pour toutes (l'incorporation
# ne se refait pas à chaque page) ; None tant qu'il n'a pas été cherché.
_LOGO_PIED_MEMORISE = None

def _render_pied_de_page(matloc_membre=None):
    """🟣 PIED DE PAGE DU SITE (v7.9.3, refondu v7.9.9, disposition v7.9.10,
    assagi v7.9.11) — présent sur TOUTES les pages des Espaces de Prière
    (communautaire, membre, livre ouvert). TROIS colonnes :
      • Colonne 1 — 🔒 Politique de confidentialité · 🍪 Politique de cookies ;
      • Colonne 2 — le LOGO DU MOUVEMENT (le chapelet doré des Équipes du
        Rosaire, dessiné pour lui — v7.9.11 : ce n'est plus l'icône de
        l'application), LES ÉQUIPES DU ROSAIRE, DIOCÈSE DE GRAND-BASSAM,
        le nom de la paroisse du fidèle (reconnu discrètement) et
        « Contactez le responsable paroissial » (WhatsApp quand il est
        renseigné) ;
      • Colonne 3 — 🏠 Actualités · 📿 Rosaire · 🕯️ Thème · 🖼️ Galerie + ·
        📖 Archives : les cinq rubriques de l'Espace, dans l'ordre — le
        même menu que l'entête, naviguant dans l'onglet courant.
    v7.9.11 — les trois phrases d'appel quittent le pied (la chaîne se
    montre, elle ne se raconte plus) : il reste l'essentiel. Fond violet
    nuit du badge « Bienvenue » (du haut jusqu'en bas), barre noire de
    copyright en pied, icône Facebook (si LIEN_FACEBOOK est renseigné).
    Le mode écoute dédié (?musique=1) en est exempté.
    v7.9.14 — le chapelet doré est cherché à côté du module (adresse
    certaine, où que la maison soit installée) et le nom de la paroisse
    est dit chaque fois qu'il peut être connu : fidèle reconnu, ou
    paroisse qui a ouvert la porte (QR / lien paroissial), sinon pied
    sobre — jamais de vide qui ressemble à un oubli."""
    if st.query_params.get("musique") == "1":
        return
    # v7.9.10 — le fidèle est reconnu discrètement (paroisse + responsable) :
    # des lectures tolérantes, aucune fuite en cas d'imprévu.
    # v7.9.14 — le nom de la paroisse est montré chaque fois qu'il peut être
    # connu : celle du fidèle reconnu (même si son statut dort — le pied de
    # page ne décide rien, il dit bonjour), sinon celle qui a ouvert la porte
    # (le QR ou le lien paroissial qui a mené ici). Sinon, pied sobre.
    _nom_par, _wa_par, _pid_par = None, None, None
    _est_membre = False
    if matloc_membre:
        _ml = str(matloc_membre).upper().strip()
        try:
            _row_par = c.execute("""SELECT p.nom, p.whatsapp_responsable, p.id
                                    FROM membres m
                                    JOIN paroisses p ON m.paroisse_id = p.id
                                    WHERE m.matloc=? AND m.statut='actif'
                                    LIMIT 1""", (_ml,)).fetchone()
            if _row_par:
                _nom_par, _wa_par, _pid_par = _row_par[0], _row_par[1], _row_par[2]
                _est_membre = True
        except Exception:
            _nom_par, _wa_par, _pid_par = None, None, None
        if not _est_membre:
            try:
                _row_par = c.execute("""SELECT p.nom, p.whatsapp_responsable, p.id
                                        FROM membres m
                                        JOIN paroisses p ON m.paroisse_id = p.id
                                        WHERE m.matloc=?
                                        LIMIT 1""", (_ml,)).fetchone()
                if _row_par:
                    _nom_par, _wa_par, _pid_par = _row_par[0], _row_par[1], _row_par[2]
                    _est_membre = True
            except Exception:
                pass
    if not _nom_par:
        try:
            _pid_accueil = st.session_state.get("paroisse_origine")
            if _pid_accueil:
                _row_acc = c.execute("""SELECT nom, whatsapp_responsable, id
                                        FROM paroisses WHERE id=?""",
                                     (_pid_accueil,)).fetchone()
                if _row_acc:
                    _nom_par, _wa_par, _pid_par = _row_acc[0], _row_acc[1], _row_acc[2]
        except Exception:
            pass
    # v7.9.10 — la colonne 3 pilote le MÊME menu que l'entête (?r=index) :
    # l'ordre des six rubriques et l'index diffèrent (membre ≠ public).
    # v7.26.1 — le Tutoriel quitte les portes du pied de page (retrait du
    # tutoriel textuel — l'enseignement vit dans les vidéos de la maison).
    _rubriques_pied = [
        ("🏠 Actualités", "Actualités"),
        ("📿 Rosaire", "Rosaire"),
        ("🕯️ Thème", "Thème"),
        ("🖼️ Galerie +", "Galerie +"),
        ("📖 Archives", "Archives"),
    ]
    _index_rub = {"🏠 Actualités": 0, "📿 Rosaire": 1, "🕯️ Thème": 2,
                  "🖼️ Galerie +": 3, "📖 Archives": 4}
    if _est_membre:
        _index_rub = {"🏠 Actualités": 0, "📿 Rosaire": 2, "🕯️ Thème": 1,
                      "🖼️ Galerie +": 4, "📖 Archives": 5}
    _base_lien = "?espace=1&nav=1"
    _p_ctx = None
    if _est_membre:
        # membre reconnu : le lien emporte SON adresse (matloc + paroisse)
        # et la colonne 3 suit l'ordre des rubriques membre
        _base_lien += "&matloc=" + urllib.parse.quote(str(matloc_membre))
        _p_ctx = _pid_par
    else:
        _p_ctx = st.session_state.get("paroisse_origine")
    if _p_ctx:
        _base_lien += "&p=" + str(_p_ctx)
    _menu_pied = "".join(
        '<li><a class="pdr-rub" href="' + _base_lien + "&r="
        + str(_index_rub[_lib]) + '" target="_self">' + _lib + '</a></li>'
        for (_lib, _alt) in _rubriques_pied)
    # v7.9.11 — le LOGO DU MOUVEMENT, INCORPORÉ (aucune adresse à manquer) :
    # le chapelet doré des Équipes du Rosaire (static/logo_equipes_rosaire.png),
    # dessiné pour lui — ce n'est plus l'icône de l'application.
    # v7.9.14 — LE LOGO QUI NE SE PERD PLUS : il est cherché d'abord À CÔTÉ
    # DU MODULE (l'adresse certaine, où que la maison soit installée), puis
    # au coin habituel ; relevé une seule fois puis gardé en mémoire, il ne
    # dépend plus du lieu d'où la page parle.
    global _LOGO_PIED_MEMORISE
    _logo_pied = _LOGO_PIED_MEMORISE
    if _logo_pied is None:
        try:
            import base64 as _b64
            _ici = os.path.dirname(os.path.abspath(__file__))
            # v7.9.15 — images/logo.png D'ABORD : livré dans le paquet, et
            # remplaçable un jour par le logo officiel (même nom) sans toucher
            # au code — l'entête, la page d'accueil et le pied restent alors
            # assortis. Le chapelet dessiné de static/ reste en secours.
            for _cand in (os.path.join(_ici, os.pardir, "images", "logo.png"),
                          os.path.join("images", "logo.png"),
                          os.path.join(_ici, os.pardir, "static",
                                       "logo_equipes_rosaire.png"),
                          os.path.join("static", "logo_equipes_rosaire.png")):
                if os.path.exists(_cand):
                    with open(_cand, "rb") as _f:
                        # v7.9.16 — plus d'attributs width/height figés : la
                        # taille est pilotée par le CSS (.pdr-img)
                        _logo_pied = ('<img class="pdr-img" src="data:image/png;base64,'
                                      + _b64.b64encode(_f.read()).decode("ascii")
                                      + '" alt="Les Équipes du Rosaire">')
                    break
        except Exception:
            _logo_pied = None
        if not _logo_pied:
            _logo_pied = '<div class="pdr-logo">📿</div>'
        _LOGO_PIED_MEMORISE = _logo_pied
    # v7.9.10 — « Contactez le responsable paroissial » : WhatsApp quand la
    # paroisse l'a renseigné, une simple invitation sinon.
    _wa_chiffres = "".join(_ch for _ch in str(_wa_par or "") if _ch.isdigit())
    if _wa_chiffres:
        _contact_html = ('<a class="pdr-contact" href="https://wa.me/' + _wa_chiffres
                         + '" target="_blank" rel="noopener">📞 Contactez le responsable'
                         ' paroissial</a>')
    else:
        _contact_html = ('<div class="pdr-contact">📞 Contactez le responsable'
                         ' paroissial</div>')
    _fb = str(LIEN_FACEBOOK or "").strip()
    _fb_html = ('<a class="pdr-fb" href="' + html.escape(_fb, quote=True) +
                '" target="_blank" rel="noopener" aria-label="Facebook">f</a>') if _fb else ''
    # v7.9.19 — L'ADRESSE DE LA CHAÎNE YOUTUBE (demande : « le lien de la
    # chaîne youtube.com à ajouter comme adresse dans le pied de page ») :
    # une ligne de plus dans la colonne centrale, sous le contact du
    # responsable paroissial, comme une adresse du Mouvement.
    _yt = str(LIEN_YOUTUBE_CHAINE or "").strip()
    _yt_html = ('<a class="pdr-contact pdr-yt" href="' + html.escape(_yt, quote=True)
                + '" target="_blank" rel="noopener">▶️ Notre chaîne YouTube</a>') if _yt else ''
    st.markdown('<style>'
                '.pdr-v910 { margin:30px 10px 18px 10px; border-radius:16px; overflow:hidden;'
                ' background:linear-gradient(165deg, #241042 0%, #3B1177 55%, #4A148C 100%);'
                ' box-shadow:0 6px 22px rgba(26,10,60,.45); }'
                '.pdr-v910 .pdr-cols { display:flex; flex-wrap:wrap; gap:8px 26px;'
                ' padding:22px 20px 14px 20px; }'
                '.pdr-v910 .pdr-col { flex:1 1 210px; min-width:190px; color:#e6dcf7;'
                ' font-size:0.86rem; line-height:1.8; }'
                # v7.9.15 — disposition d'origine (base mobile) : la 3e
                # colonne (menu) part du même rang que les autres, et le
                # bloc @media ci-dessous règle les écrans larges (v7.9.19 :
                # trois colonnes de MÊME largeur — colonne centrale
                # équidistante des deux extrêmes, menu calé à droite).
                # Sur téléphone (< 700 px), les colonnes s'empilent
                # comme avant — aucun changement mobile.
                '.pdr-v910 .pdr-col-droite { flex:1 1 210px; }'
                # v7.9.19 — LA COLONNE CENTRALE ÉQUIDISTANTE DES DEUX EXTRÊMES
                # (demande : « la 2ᵉ colonne semble plus proche de la 3ᵉ ») :
                # sur les écrans larges, les TROIS colonnes ont exactement la
                # même largeur (flex:1 1 0) — le centre du logo/nom tombe au
                # juste milieu ; le menu de droite reste calé à droite. Sur
                # téléphone (< 700 px), l'empilement ne change pas.
                '@media (min-width:700px) {'
                '.pdr-v910 .pdr-cols { flex-wrap:nowrap; }'
                '.pdr-v910 .pdr-col { flex:1 1 0; min-width:0; }'
                '.pdr-v910 .pdr-col-droite { flex:1 1 0; min-width:0;'
                ' margin-left:0; padding-left:0; text-align:right; }'
                '.pdr-v910 ul.pdr-menu { text-align:right; }'
                '}'
                '.pdr-v910 .pdr-col-milieu { text-align:center; }'
                # v7.9.16 — LE LOGO AGRANDI : même largeur que le nom
                # « LES ÉQUIPES DU ROSAIRE » (≈ 240 px), proportion carrée
                # conservée, réduit proprement si l'écran est étroit
                # (max-width:100%). L'ombre suit la forme ronde du chapelet
                # (drop-shadow), pas un carré autour des coins transparents.
                '.pdr-v910 .pdr-img { width:240px; max-width:100%; height:auto;'
                ' filter:drop-shadow(0 3px 10px rgba(0,0,0,.45)); }'
                '.pdr-v910 .pdr-logo { font-size:2.1rem; line-height:1.2;'
                ' filter:drop-shadow(0 2px 6px rgba(0,0,0,.4)); }'
                '.pdr-v910 .pdr-nom { color:#FFFFFF; font-weight:bold; letter-spacing:.06em;'
                ' font-family:Georgia, serif; font-size:1.02rem; margin-top:8px; }'
                '.pdr-v910 .pdr-dio { color:#FFD54F; font-size:0.84rem; letter-spacing:.05em; }'
                '.pdr-v910 .pdr-par { color:#e6dcf7; font-size:0.84rem; margin-top:2px; }'
                '.pdr-v910 ul.pdr-menu { list-style:none; margin:0 0 10px 0; padding:0; }'
                '.pdr-v910 ul.pdr-menu li { padding:3px 0; }'
                '.pdr-v910 ul.pdr-menu a { color:#e6dcf7; text-decoration:none;'
                ' font-size:0.88rem; }'
                '.pdr-v910 ul.pdr-menu a:hover { color:#FFD54F; text-decoration:underline; }'
                '.pdr-v910 p { margin:0 0 12px 0; }'
                '.pdr-v910 details { margin:0 0 10px 0; }'
                '.pdr-v910 summary { cursor:pointer; list-style:none; color:#FFD54F;'
                ' font-size:0.84rem; font-weight:600; padding:3px 0; }'
                '.pdr-v910 summary::-webkit-details-marker { display:none; }'
                '.pdr-v910 summary::before { content:"▸ "; color:#FFD54F; }'
                '.pdr-v910 details[open] summary::before { content:"▾ "; }'
                '.pdr-v910 .pdr-corps { color:#cfc2ea; font-size:0.8rem; line-height:1.75;'
                ' margin-top:6px; }'
                '.pdr-v910 .pdr-corps b { color:#e8eaf6; }'
                '.pdr-v910 .pdr-contact { display:inline-block; color:#FFD54F;'
                ' font-size:0.84rem; text-decoration:none; margin-top:4px; }'
                '.pdr-v910 a.pdr-contact:hover { text-decoration:underline; }'
                # v7.9.19 — la ligne YouTube de la colonne centrale
                '.pdr-v910 .pdr-yt { display:block; margin-top:6px; }'
                '.pdr-v910 .pdr-bas { background:rgba(5,2,12,.88); padding:10px 16px;'
                ' display:flex; flex-wrap:wrap; gap:4px 18px; align-items:center;'
                ' justify-content:space-between; }'
                '.pdr-v910 .pdr-cop { color:#b9a8e0; font-size:0.76rem; }'
                '.pdr-v910 .pdr-fb { display:inline-flex; align-items:center; justify-content:center;'
                ' width:26px; height:26px; border-radius:50%; background:#1877F2; color:#fff;'
                ' font-weight:bold; font-size:0.9rem; text-decoration:none;'
                ' font-family:Georgia, serif; }'
                '</style>', unsafe_allow_html=True)
    st.markdown(
        '<footer class="pdr-v910">'
        '<div class="pdr-cols">'
        '<div class="pdr-col">'
        '<details><summary>🔒 Politique de confidentialité</summary>'
        '<div class="pdr-corps">'
        '<b>1 · Ce que nous recueillons.</b> Les intentions confiées à une équipe '
        'enregistrent le nom (sauf si vous cochez « 🕊️ Rester anonyme »), un contact '
        '(WhatsApp ou adresse mail) et le jour de naissance — cette dernière donnée '
        'sert uniquement de clé discrète dans la chaîne de prière universelle : elle '
        'n&#8217;identifie personne et garantit seulement que vous n&#8217;y prierez jamais votre '
        'propre intention. Le pointage de dizaine (boutons « ✅ J’ai égrené ma dizaine '
        'aujourd’hui » et « ✕ Terminer ») note seulement la participation du jour : '
        'le membre par son matricule (MatLoc), le visiteur en simple passage anonyme — '
        'jamais le contenu de votre prière.<br>'
        '<b>2 · Ce que nous en faisons.</b> Vos données servent exclusivement à la vie '
        'de prière du Mouvement : identifier votre intention auprès du responsable '
        'd&#8217;équipe (et, s’il le souhaite, vous répondre), compter les participations et '
        'assurer la sécurité de l&#8217;espace (lutte contre les envois automatisés — spam). '
        'Elles ne sont ni vendues, ni partagées, ni utilisées à des fins commerciales. '
        '🤫 Principe « être une tombe » : les intentions se portent en prière, elles ne '
        'se racontent pas et ne sortent jamais de l&#8217;équipe.<br>'
        '<b>3 · Vos droits.</b> Vous pouvez demander à tout moment la suppression de '
        'votre intention ou de vos données auprès du responsable de votre équipe ou du '
        'responsable paroissial ; la demande est honorée dans les meilleurs délais. Des '
        'traces techniques minimales (date, session) peuvent être conservées pour la '
        'sécurité de l&#8217;espace.'
        '</div></details>'
        '<details><summary>🍪 Politique de cookies</summary>'
        '<div class="pdr-corps">L&#8217;Espace de Prière ne dépose aucune trace '
        'publicitaire : seuls quelques réglages strictement nécessaires à ta visite '
        'restent dans ton navigateur — jamais ailleurs.</div></details>'
        '</div>'
        '<div class="pdr-col pdr-col-milieu">'
        + _logo_pied +
        '<div class="pdr-nom">LES ÉQUIPES DU ROSAIRE</div>'
        '<div class="pdr-dio">DIOCÈSE DE GRAND-BASSAM</div>'
        # v7.9.16 — la ligne paroisse porte son libellé : « 🕯️ Paroisse : Nom »
        + ('<div class="pdr-par">🕯️ Paroisse : ' + html.escape(str(_nom_par)) + '</div>' if _nom_par else '') +
        _contact_html +
        # v7.9.19 — l'adresse de la chaîne YouTube, comme une adresse du Mouvement
        _yt_html +
        '</div>'
        '<div class="pdr-col pdr-col-droite">'
        '<ul class="pdr-menu">' + _menu_pied + '</ul>'
        '</div>'
        '</div>'
        '<div class="pdr-bas">'
        '<div class="pdr-cop">© 2026 Les Équipes du Rosaire — Diocèse de Grand-Bassam</div>'
        + _fb_html +
        '</div>'
        '</footer>', unsafe_allow_html=True)


# ====================================================================
# v7.13.4 — L'ESPACE VISITEUR TEMPORAIRE (21 JOURS)
# Le fidèle qui vient de confier une intention reçoit un lien
# (?espace=1&vis=CLÉ) : sa page à lui — intention relue, mémoire de ses
# dizaines, livret du jour positionné — épurée, sans les rubriques
# complètes. 21 jours, puis l'espace s'achève doucement.
# ====================================================================
def _carte_memoire_visiteur(jrnais):
    """« 📿 Mémoire de mes dizaines » du visiteur — l'écho de la carte du
    membre (v7.13.4) : les 14 derniers jours, le compteur du mois, la
    flamme. Le même cadre doré, porté par son jour de naissance."""
    try:
        _serie = serie_dizaines_visiteur(jrnais, 14)
        _mois, _flamme = compteur_dizaines_mois_visiteur(jrnais)
    except Exception:
        return
    _cases = ""
    for (_j, _fait) in reversed(_serie):
        try:
            _lib = date.fromisoformat(_j).strftime("%d/%m")
        except Exception:
            _lib = _j[5:]
        _auj = "✨" if _j == date.today().isoformat() else ""
        _cases += ('<div style="min-width:42px; flex:1 0 42px; background:'
                   + ("#1b2a5e" if _fait else "#121a45")
                   + '; border:1px solid ' + ("#FFD700" if _fait else "#27306b")
                   + '; border-radius:8px; padding:5px 2px; text-align:center;">'
                     '<div style="color:' + ("#FFD000" if _fait else "#5a6398")
                   + '; font-weight:bold; font-size:0.82rem;">'
                   + ("✅" if _fait else "·") + '</div>'
                     '<div style="color:#8a93c9; font-size:0.62rem;">' + _auj
                   + _lib + '</div></div>')
    _total = sum(1 for (_j, _f) in _serie if _f)
    st.markdown(
        '<div style="background:#121a45; border:2px solid #FFD700; border-radius:15px;'
        ' padding:14px 16px; margin:10px;">'
        '<div style="color:#FFD000; font-weight:bold; font-size:1rem;">'
        '📿 Mémoire de mes dizaines</div>'
        '<div style="border-left:2px solid #FFD700; padding-left:8px;'
        ' margin-top:7px; color:#ffffff; font-weight:bold; font-size:0.72rem;'
        ' font-style:italic; line-height:1.5;">« Prends soin de cet homme. '
        'Et ce que tu dépenseras en plus, je te le rendrai quand je '
        'reviendrai. » — Luc 10,35</div>'
        '<div style="color:#8a93c9; font-size:0.78rem; margin-top:4px;">'
        'Ta fidélité du jour — les 14 derniers jours</div>'
        '<div style="display:flex; flex-wrap:wrap; gap:5px; margin:10px 0 6px 0;">'
        + _cases + '</div>'
        '<div style="color:#e8eaf6; font-size:0.85rem; margin-top:6px;">📿 '
        + str(_total) + ' dizaine(s) sur 14 jours · ' + str(_mois) + ' ce mois'
        + (" · 🔥 " + str(_flamme) + " jour(s) de suite" if _flamme else "")
        + '</div></div>', unsafe_allow_html=True)


def _render_espace_visiteur(esv):
    """La page du visiteur de 21 jours (v7.13.4) : bandeau, intention relue,
    mémoire, livret du jour positionné, rappels. Épurée — « comme un membre,
    mais juste pour faire sa dizaine »."""
    (_id_v, _cle_v, _nom_v, _contact_v, _jrn_v, _id_int_v, _eq_v, _par_v,
     _dc_v, _df_v) = esv
    _jrs, _fin_iso = espace_visiteur_jours_restants(_df_v)
    # ── 21 jours achevés : l'écran doux de l'achèvement ────────────────
    if _jrs <= 0:
        _render_header(masquer_bandes=True, rubriques=None, pid=_par_v)
        # v7.27.5 — LE PONT CHEZ LUI, MÊME ACHEVÉ : les journées priées
        # hors ligne (livret du téléphone) entrent dans la chaîne quoi
        # qu'il arrive — on ne refuse jamais une prière offerte.
        try:
            _pont_visiteur_hors_ligne()
        except Exception:
            pass
        st.markdown(
            '<div style="background:#121a45; border:2px solid #FFD700; border-radius:15px;'
            ' padding:18px; text-align:center; margin:12px;">'
            '<div style="color:#FFD000; font-weight:bold; font-size:1.1rem;">'
            '🕊️ Ton espace de 21 jours s’est achevé</div>'
            '<div style="color:#e8eaf6; font-size:0.92rem; margin-top:8px; line-height:1.7;">'
            'Merci pour ces jours de prière ! La chaîne de l’Espace de Prière reste '
            'ouverte : confie une nouvelle intention et reviens chaque jour — '
            'une équipe t’y accueille toujours.</div>'
            '<a href="?espace=1" class="eqr-self" target="_self" style="display:inline-block;'
            ' background:#1A237E; color:#ffffff !important; padding:10px 24px;'
            ' border-radius:30px; border:1px solid #FFD700; font-weight:bold;'
            ' text-decoration:none; margin-top:12px;">'
            '<span style="color:#ffffff !important;">📿 Retourner à l’Espace de'
            ' Prière</span></a></div>', unsafe_allow_html=True)
        return
    # ── sas déjà franchi : son jour de naissance est posé d'avance ─────
    if not st.session_state.get("diz_jrnais"):
        st.session_state["diz_jrnais"] = int(_jrn_v or 1)
    # ── bandeau de l'espace ─────────────────────────────────────────────
    try:
        _fin_aff = date.fromisoformat(str(_fin_iso)[:10]).strftime("%d/%m/%Y")
    except Exception:
        _fin_aff = str(_df_v or "")[:10]
    _bienvenue = ("🕊️ Bienvenue, " + str(_nom_v or "ami de la chaîne") + " !")
    _render_header(masquer_bandes=True, rubriques=None, pid=_par_v)
    # v7.27.5 — LE PONT CHEZ LUI (la méditation enfin notée — le constat
    # ④ du user) : le lien « 🔗 Remettre mes journées dans la chaîne » du
    # livret embarqué porte désormais ?espace=1&vis=…&jrnais=…&pont_jours=…
    # — mais le receveur du pont (_pont_visiteur_hors_ligne) ne vivait que
    # dans la branche PUBLIQUE de l'Accueil : arrivé avec ?vis=…, l'espace
    # se rendait et REPARTAIT sans jamais importer les journées. Le
    # receveur vit ICI aussi : les journées entrent dans le journal
    # (type='visiteur'), le mot doux se rend sous l'entête, et le badge du
    # jour passe à « Merci … À demain! » — la méditation EST notée.
    try:
        _pont_visiteur_hors_ligne()
    except Exception:
        pass
    # ── le livre ouvert (CTA cliqué) : la page entière au livre, RIEN
    # d'autre (v7.27.5 — le constat ③ du user : le bandeau « Bienvenue »
    # et la carte d'intention s'affichaient AUSSI sur la page du livret —
    # ils vivent désormais SOUS les portes du livre, comme chez les
    # membres : entête, livre, pied de page, rien d'autre) ──────
    if st.session_state.get("flt_ouvert"):
        _render_feuillet_autonome(lecteur={"est_membre": False,
                                           "paroisse_id": _par_v})
        return
    if st.session_state.get("diz_ouvert"):
        _render_dizaine_du_jour(est_membre=False, paroisse_id=_par_v)
        return
    # ── bandeau de l'espace ───────────────────────────────────────
    try:
        _fin_aff = date.fromisoformat(str(_fin_iso)[:10]).strftime("%d/%m/%Y")
    except Exception:
        _fin_aff = str(_df_v or "")[:10]
    st.markdown(
        '<div style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
        ' border:2px solid #FFD700; border-radius:15px; padding:16px;'
        ' text-align:center; margin:6px 4px 10px 4px;">'
        '<div style="color:#FFD000; font-family:Georgia,serif; font-weight:bold;'
        ' font-size:clamp(1.05rem, 4.5vw, 1.25rem);">' + _bienvenue + '</div>'
        '<div style="color:#ffffff; font-size:0.9rem; margin-top:6px; line-height:1.6;">'
        'Ton espace personnel — ouvert encore <b>' + str(_jrs) + ' jour(s)</b>,'
        ' jusqu’au ' + _fin_aff + '</div>'
        '<div style="display:inline-block; margin-top:8px; background:rgba(255,215,0,0.14);'
        ' border:1px solid #FFD700; border-radius:20px; padding:5px 14px;'
        ' color:#FFD000; font-size:0.78rem;">Relis ton intention, médite ta dizaine'
        ' du jour — la Vierge Marie veille sur toi 🙏</div></div>',
        unsafe_allow_html=True)
    # ── son intention relue ─────────────────────────────────────────────
    if _id_int_v:
        try:
            _itn = c.execute("""SELECT texte, date_soumission, anonyme, equipe_id
                                FROM intentions_equipes WHERE id=? LIMIT 1""",
                             (int(_id_int_v),)).fetchone()
        except Exception:
            _itn = None
        if _itn:
            _nom_eq = None
            try:
                _r_eq = c.execute("SELECT nom_equipe FROM equipes WHERE id=? LIMIT 1",
                                  (_itn[3],)).fetchone()
                _nom_eq = _r_eq[0] if _r_eq else None
            except Exception:
                _nom_eq = None
            _d_itn = safe_date(_itn[1]) if _itn[1] else None
            st.markdown(
                '<div style="background:#121a45; border:1px solid #27306b;'
                ' border-radius:12px; padding:12px 14px; margin:0 4px 10px 4px;">'
                '<div style="color:#8a93c9; font-size:0.78rem;">🕊️ Ton intention confiée'
                + ((" le " + _d_itn.strftime("%d/%m/%Y")) if _d_itn else "")
                + ((" à l’équipe " + html.escape(str(_nom_eq))) if _nom_eq else "")
                + '</div>'
                '<div style="color:#e8eaf6; font-size:0.95rem; margin-top:6px;'
                ' line-height:1.6; font-style:italic;">« '
                + html.escape(str(_itn[0] or "")) + ' »</div></div>',
                unsafe_allow_html=True)
    # ── le CTA du jour : le livret s'ouvre au mystère du jour ─────────
    # v7.27.5 — LE BADGE DIT LE MYSTÈRE DU JOUR (la préconisation de la
    # maison) : les pastilles du jour, leurs titres et le N° méd. du
    # fidèle — le jour de naissance au-delà de 20 porte la dizaine
    # correspondante (21 → 1, 31 → 11), comme au sas et dans le livret.
    # Le même visage que la couverture du livret et que le pack du membre.
    _num_vis = int(_jrn_v or 1)
    if _num_vis > 20:
        _num_vis -= 20
    _badge_mys = ""
    try:
        _mys_vis = get_mysteres_du_jour(_num_vis)
        if _mys_vis:
            _pastilles_vis = "".join(
                f'<div style="width:44px; height:44px; border-radius:50%;'
                f' background:#FFD700; color:#1A237E; font-weight:bold;'
                f' font-size:1.05rem; display:flex; align-items:center;'
                f' justify-content:center;">{m["id"]:02d}</div>'
                for m in _mys_vis)
            _titres_vis = " • ".join((m.get("titre") or "").title()
                                     for m in _mys_vis)
            _badge_mys = (
                '<div style="display:flex; justify-content:center; gap:8px;'
                ' margin:12px 0 6px 0;">' + _pastilles_vis + '</div>'
                '<div style="color:#ffffff; font-size:0.95rem;">'
                + html.escape(_titres_vis) + '</div>'
                '<div style="color:#9fa6d8; font-size:0.82rem; margin-top:6px;">'
                'N° méd. ' + str(_num_vis) + ' — '
                + date.today().strftime("%d/%m/%Y") + '</div>')
    except Exception:
        _badge_mys = ""
    st.markdown('<div id="ev-cta-zone"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
        ' border:2px solid #FFD700; border-radius:15px; padding:16px;'
        ' text-align:center; margin:2px 4px 10px 4px;">'
        '<div class="dpl-titre-g" style="color:#FFD000 !important;'
        ' font-family:Georgia,serif !important; font-weight:bold !important;'
        ' font-size:clamp(1.05rem, 4.5vw, 1.25rem);">📿 Ta dizaine du jour</div>'
        + _badge_mys +
        '<div style="color:#ffffff; font-size:0.88rem; margin-top:6px; line-height:1.6;">'
        'Ton livret t’attend, déjà positionné au mystère du jour — égrene ta dizaine,'
        ' porte ton prochain dans la chaîne.</div></div>',
        unsafe_allow_html=True)
    _deja_v = bool(dizaine_visiteur_pointee(_jrn_v or 1))
    if _deja_v:
        st.success("📿 Merci Sainte Mère de Dieu pour ton aide de ce jour ! "
                   "— À demain! 🕊️")
    else:
        if st.button("📿 Égrener ma dizaine maintenant", key="ev_cta_dizaine",
                     type="primary", width="stretch"):
            st.session_state["diz_ouvert"] = True
            st.session_state["diz_page"] = 0
            # v7.27.4 — LE NOUVEAU LIVRET ICI AUSSI (constat de tournage) :
            # le CTA du visiteur ouvre le livret embarqué — le même format
            # que chez les membres — et non plus le vieux livre de secours.
            st.session_state["diz_livret"] = True
            # v7.27.5 — DÈS QU'IL CLIQUE (le constat ③ du re-test) : le N°
            # méd. est déjà posé, la couverture ne referme plus le livre —
            # le clic ouvre DIRECTEMENT le livret. (Sans cela, le premier
            # clic atterrissait sur la couverture et un SECOND clic
            # « 📿 Égrener la dizaine » était réclamé avant le livret.)
            st.session_state["diz_num"] = _num_vis
            st.session_state.pop("flt_ouvert", None)
            st.rerun()
    # ── mémoire + rappels ───────────────────────────────────────────────
    _carte_memoire_visiteur(_jrn_v or 1)
    _carte_rappels_dizaine(est_membre=False)
    # v7.27.4 — LA PORTE DU FIL : de son espace, le fidèle peut aller lire
    # le fil de l'actualité (l'adresse s'allège de vis=) — et retrouver son
    # espace aussitôt par la carte de son appareil (l'Accueil le reconnaît,
    # v7.27.4) ou par le favori/écran d'accueil de son téléphone.
    if st.button("📰 Aller au fil de l’actualité", key="ev_vers_fil",
                 width="stretch"):
        # v7.27.5 — le drapeau de session repart avec la clé : le fidèle
        # a choisi de lire le fil, on ne le ramène plus chez lui.
        st.session_state.pop("vis_cle_nouvelle", None)
        try:
            del st.query_params["vis"]
        except Exception:
            pass
        st.rerun()


# ====================================================================
# PAGE PRINCIPALE
# ====================================================================
def show_espace_membre(matloc_membre=None):
    """Point d'entrée de l'Espace de Prière (v7.9.3) : le corps de page
    (_corps_espace_membre, code d'origine inchangé), PUIS le pied de page
    du site — présent sur toutes les pages, y compris le livre ouvert.
    v7.9.10 — le pied de page connaît le fidèle (paroisse + responsable) :
    v7.9.19 — la carte vidéo s'ouvre JUSTE AVANT le pied de page, sur
    toutes les pages de l'Espace de Prière (demande : « s'il doit
    s'ouvrir, c'est juste avant le pied de page »).
    v7.9.20 — elle porte son nom d'aujourd'hui : la vidéo à la demande.
    v7.10.1 — la vidéo NE SUIT PLUS le lecteur partout : elle ne s'ouvre
    plus comme un second pied de page sous la méditation et la prière des
    intentions. Elle retrouve sa place de carte d'accueil : visible sur la
    page d'arrivée (« 🏠 Actualités »), absente du livre ouvert et des
    autres pages — la prière reste toute à la prière."""
    _corps_espace_membre(matloc_membre)
    # v7.10.1 — accueil SEULEMENT : ni livre ouvert (dizaine, livret), ni
    # autre rubrique (Rosaire, Thème, Galerie, Archives, évènements…).
    # v7.13.11 — la page d'installation a pris sa retraite avec le
    # raccourci : plus aucune condition d'installation ici.
    if not (st.session_state.get("diz_ouvert") or st.session_state.get("flt_ouvert")
            or st.session_state.get("diz_focus")):
        # v7.24.0 — le focus vit comme le livre ouvert : pas de carte vidéo.
        # v7.13.4 — la page visiteur (21 jours) reste épurée : pas de carte vidéo.
        _vis_q = st.query_params.get("vis")
        if isinstance(_vis_q, list):
            _vis_q = _vis_q[0] if _vis_q else None
        if _vis_q:
            _render_pied_de_page(matloc_membre)
            return
        try:
            _rub_v = _lire_nav(RUBRIQUES_MEMBRE if matloc_membre
                               else RUBRIQUES_PUBLIC)[0]
        except Exception:
            _rub_v = "🏠 Actualités"
        if _rub_v == "🏠 Actualités":
            _carte_vidéo_a_la_demande()
    _render_pied_de_page(matloc_membre)


def _corps_espace_membre(matloc_membre=None):
    # v7.8 — lien profond « Ouvrir le livret » (?flt=1&fa=&fm=) AVANT tout
    # affichage : il positionne la session et force un rerun propre.
    _traiter_lien_profond_livret()
    # v7.24.0 — LE FOCUS DE LA DIZAINE (la suggestion 01 de la maison) vit
    # comme un livre ouvert : l'entête, le pack « 📿 Ta dizaine du jour »,
    # le pied de page — rien d'autre. Et il ne vit qu'à l'accueil : une
    # navigation vers une autre rubrique le referme sans prévenir.
    if st.session_state.get("diz_focus"):
        try:
            _rub_focus, _ = _lire_nav(RUBRIQUES_MEMBRE if matloc_membre
                                      else RUBRIQUES_PUBLIC)
            if _rub_focus != "🏠 Actualités":
                st.session_state.pop("diz_focus", None)
        except Exception:
            pass
    livre_ouvert = (st.session_state.get("diz_ouvert", False)
                    or st.session_state.get("flt_ouvert", False)
                    or bool(st.session_state.get("diz_focus")))

    _render_theme(compact=livre_ouvert)

    # QR signé ?p=ID — AVANCÉ en tête : le contexte paroissial doit être
    # connu AVANT le comptage des bandes et l'entête.
    # v7.21.3 — LE LIEN EST LA VÉRITÉ QUAND IL PARLE : un ?p= valide porté
    # par l'adresse GAGNE toujours, même si une session déjà ouverte gardait
    # une autre paroisse (avant : le premier contexte gagnait — deux QR de
    # paroisses différentes testés à la suite ne montraient que le premier).
    # Sans ?p=, rien n'est touché : les navigations internes qui voyagent
    # sans p= ne perdent pas leur contexte.
    p_raw = st.query_params.get("p")
    if isinstance(p_raw, list):
        p_raw = p_raw[0] if p_raw else None
    if p_raw:
        try:
            p_int = int(p_raw)
            if c.execute("SELECT id FROM paroisses WHERE id=?", (p_int,)).fetchone():
                st.session_state["paroisse_origine"] = p_int
        except (ValueError, TypeError):
            pass

    # v7.15.1 — le dimensionnement VIT DANS LE CSS : l'entête est dans le
    # flux (sticky), le contenu commence juste dessous — plus aucun script
    # de mesure. L'ancien comptage est conservé QUE pour le diagnostic
    # (&debug=1), avec le BON contexte paroissial.
    if st.query_params.get("debug") == "1":
        _compter_bandes(membre=bool(matloc_membre),
                        pid=st.session_state.get("paroisse_origine"))

    # v7.6 : les liens du menu naviguent dans l'onglet courant
    _liens_meme_onglet("nav")

    # v7.6.9 — MODE ÉCOUTE DÉDIÉ (?musique=1) : page-lecteur seule, pensée pour
    # être ouverte dans un 2e onglet du navigateur. La musique y joue en continu
    # pendant que l'espace est parcouru dans le premier onglet.
    if st.query_params.get("musique") == "1":
        _render_theme(compact=True)
        st.markdown('<style>.block-container { padding-top: 2rem !important; }</style>', unsafe_allow_html=True)
        st.markdown("<div style=\"background:linear-gradient(135deg,#1A237E 0%,#283593 100%);"
                    " padding:14px; border-radius:15px; text-align:center; margin:10px;"
                    " border:2px solid #FFD700;\">"
                    "<div style=\"color:#FFD700 !important; font-weight:bold;\">🎧 Onglet d’écoute dédié</div>"
                    "<div style=\"color:#e8eaf6 !important; font-size:0.85rem; margin-top:4px;\">"
                    "Lancez la musique, puis « ◀️ Revenir à l’appli » : elle continue et vous suit de page en page. 📿🎶</div></div>",
                    unsafe_allow_html=True)
        _render_page_archives_audios(pid=st.session_state.get("paroisse_origine"))
        return

    # v7.8.9 — MINI-BARRE COMPAGNON : dès qu'une musique a été lancée, elle
    # suit le visiteur sur TOUTES les pages de l'Espace de Prière (accueil,
    # 📿 Rosaire chez les Équipiers, livret, archives…) — reprise automatique
    # là où elle s'était arrêtée. Ne rend RIEN sans lecture récente.
    _render_mini_lecteur(pid=st.session_state.get("paroisse_origine"))

    msg_ok = st.session_state.pop("flash_success", None)
    if msg_ok:
        st.success(msg_ok)
    msg_warn = st.session_state.pop("flash_warning", None)
    if msg_warn:
        st.warning(msg_warn)

    # v7.13.11 — LE RACCOURCI PREND SA RETRAITE : la page d'installation
    # n'existe plus (?espace=1&installer=1). Les adresses d'avant — venues
    # d'un message ancien ou d'une icône déjà posée — atterrissent
    # simplement dans l'Espace : le paramètre, s'il voyage encore, n'est
    # plus lu par personne.

    # ====== ÉTAT 1 BIS : L'ESPACE VISITEUR TEMPORAIRE (v7.13.4) ======
    # Arrivé par le lien reçu à l'envoi de son intention (?espace=1&vis=CLÉ)
    # : sa page à lui, épurée. Inconnu ou achevé : un mot doux, puis rien.
    # v7.27.5 — LA CLÉ QUI NE SE PERD PLUS (le constat du cloud : après
    # l'envoi, la page restait sur le fil) : posée dans l'adresse pendant
    # le tour du formulaire, la clé peut repartir perdue selon la version
    # de Streamlit (l'URL du navigateur ne suit pas toujours les
    # st.query_params écrits au milieu d'une soumission). La SESSION la
    # garde : c'est elle qui ouvre l'espace au rerun suivant — et elle
    # repousse la clé dans l'adresse, pour le favori / « Ajouter à
    # l'écran d'accueil ». « 📰 Aller au fil de l'actualité » retire le
    # drapeau avec la clé : le fidèle a choisi de sortir.
    _vis_brut = st.query_params.get("vis")
    if isinstance(_vis_brut, list):
        _vis_brut = _vis_brut[0] if _vis_brut else None
    if not _vis_brut and st.session_state.get("vis_cle_nouvelle"):
        _vis_brut = str(st.session_state["vis_cle_nouvelle"])
        try:
            st.query_params["espace"] = "1"
            st.query_params["vis"] = _vis_brut
        except Exception:
            pass
    if _vis_brut:
        _esv = espace_visiteur_de_cle(_vis_brut)
        if not _esv:
            st.warning("🕊️ Ce lien d'espace n'est plus reconnu — pas d'inquiétude : "
                       "l'Espace de Prière t'est toujours ouvert.")
            return
        _render_espace_visiteur(_esv)
        return

    # ================= ÉTAT 1 : VUE PUBLIQUE =================
    if not matloc_membre:
        # v7.6 : compteur fusionné — 1 visite = 1 ARRIVÉE (les navigations
        # internes portent &nav=1). Journal missionnaire si QR signé.
        if "nav" not in st.query_params and "visite_communaute" not in st.session_state:
            st.session_state["visite_communaute"] = True
            compter_visite("communautaire")
            _origine = st.session_state.get("paroisse_origine")
            if _origine:
                try:
                    c.execute("INSERT INTO visites_paroisse (paroisse_id, date_visite) VALUES (?, ?)",
                              (_origine, date.today().isoformat()))
                    commit_and_sync()
                except Exception:
                    try:
                        c.execute("""CREATE TABLE IF NOT EXISTS visites_paroisse (
                                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                                        paroisse_id INTEGER,
                                        date_visite TEXT)""")
                        c.execute("INSERT INTO visites_paroisse (paroisse_id, date_visite) VALUES (?, ?)",
                                  (_origine, date.today().isoformat()))
                        commit_and_sync()
                    except Exception:
                        pass

        rub, sub = _lire_nav(RUBRIQUES_PUBLIC)
        pid_pub = _pid_contexte()
        _render_header(masquer_bandes=livre_ouvert,
                       rubriques=(None if livre_ouvert else RUBRIQUES_PUBLIC),
                       rub_act=rub, sub_act=sub, pid=pid_pub)
        # v7.24.0 — LE PONT DU VISITEUR : le livret embarqué des visiteurs
        # annonce ses journées priées par la même porte que les membres
        # (?jrnais=…&pont_jours=…) — la chaîne compte le jour du visiteur
        # sans jamais le compter deux fois.
        _pont_visiteur_hors_ligne()
        # Accueil personnalisé si arrivée par QR paroissial signé
        _origine = st.session_state.get("paroisse_origine")
        if _origine:
            _nom_par = c.execute("SELECT nom FROM paroisses WHERE id=?", (_origine,)).fetchone()
            if _nom_par:
                st.caption("🕊️ Bienvenue ! Vous découvrez cet espace via la communauté **"
                           + _nom_par[0] + "** — toute la chaîne de prière du diocèse vous accompagne.")

        if livre_ouvert:
            if st.session_state.get("flt_ouvert"):
                # v7.8 — livret mensuel en autonomie (logo + carte espace)
                # v7.10.4 — le lecteur voyage : son questionnaire attend à la
                # fin de la lecture (feuillet du moment comme feuillets relus).
                _render_feuillet_autonome(lecteur={
                    "est_membre": False, "paroisse_id": pid_pub})
                return
            _render_dizaine_du_jour(est_membre=False)
            return

        # v7.9.3 — la page ouverte commence EN HAUT de l'écran (feuillets)
        _scroll_top_si_nouvelle_page("pub", rub, sub)

        # v7.7.2 — le badge de bienvenue n'apparaît QUE sur l'accueil
        if rub == "🏠 Actualités":
            st.markdown('<div style="background:linear-gradient(135deg,#f3e5f5 0%,#e8eaf6 100%); padding:20px; border-radius:15px; text-align:center; margin:15px 10px; box-shadow:0 4px 12px rgba(0,0,0,0.35); border:1px solid #d1c4e9;">'
                        '<div style="color:#4A148C; font-size:1.3rem; font-weight:bold;">Bienvenue dans votre Espace communautaire 🕊️</div>'
                        '<div style="color:#4527a0; font-size:0.9rem; margin-top:6px;">📿 Prières • Méditations • Dizaine du jour — Diocèse de Grand-Bassam · ' + _VERSION_APPLI + '</div>'
                        '</div>', unsafe_allow_html=True)
            # v7.27.4 — LA PORTE DU LENDEMAIN : l'appareil qui avait ouvert
            # un espace (l'envoi d'une intention) voit ici la porte dorée —
            # sans lien sous la main, sans compte, sans clé à retenir. La
            # clé n'est jamais réaffichée qu'à lui : elle vit dans l'adresse
            # qu'un clic rouvre, et les 21 jours gardent la porte ouverte.
            try:
                _vis_dev = visiteur_appareil_cle_active(_cle_lecteur_pdr())
            except Exception:
                _vis_dev = None
            if _vis_dev:
                _lien_dev = ("?espace=1&vis="
                             + urllib.parse.quote(str(_vis_dev)))
                st.markdown(
                    '<div style="background:#121a45; border:2px solid #FFD700;'
                    ' border-radius:15px; padding:14px; text-align:center;'
                    ' margin:0 10px 6px 10px;">'
                    '<div style="color:#FFD000; font-weight:bold; font-size:1.05rem;">'
                    '🕊️ Ton espace personnel t’attend</div>'
                    '<div style="color:#e8eaf6; font-size:0.88rem; margin-top:6px;'
                    ' line-height:1.6;">Ton intention y est relue et ton livret du jour y'
                    ' t’attend — il reste ouvert pour toi encore quelques jours.</div>'
                    '<a class="eqr-self" href="' + _lien_dev + '" target="_self"'
                    ' style="display:inline-block; background:#1A237E; color:#ffffff'
                    ' !important; padding:10px 24px; border-radius:30px;'
                    ' border:1px solid #FFD700; font-weight:bold;'
                    ' text-decoration:none; margin-top:10px;">'
                    '<span style="color:#ffffff !important;">📿 Ouvrir mon espace'
                    ' personnel</span></a></div>',
                    unsafe_allow_html=True)

        if rub == "📿 Rosaire":
            if sub == "Le Rosaire thématique":
                _render_page_livret_thematique()
            else:
                _render_page_rosaire_eyquem()
        elif rub == "📖 Archives":
            if sub == "📖 Méditations":
                _render_page_archives_textes("meditation", "Aucune méditation disponible.", pid=pid_pub)
            elif sub == "🎵 Musiques":
                _render_page_archives_audios(pid=pid_pub)
            else:
                _render_page_archives_textes("priere", "Aucune prière publiée.", pid=pid_pub)
        elif rub == "🕯️ Thème":
            if sub == "🎓 Enseignements":
                _render_page_en_preparation("🎓", "Enseignements",
                                            "Cet espace accueillera les résumés des enseignements reçus, publiés par le diocèse. Il est en préparation.")
            elif sub == "💬 Discussions":
                _render_page_en_preparation("💬", "Discussions",
                                            "Cet espace accueillera les cadres de discussions thématiques. Il est en préparation.")
            else:
                _render_page_theme_ensemble(est_membre=False,
                                            paroisse_id=pid_pub)
        elif rub == "🖼️ Galerie +":
            # v7.9.1 — souvenirs (photos) et témoignages (grâces reçues).
            _render_page_galerie(sub)
        else:
            # v7.26.1 — LE DÉPLIANT REPREND SA PLACE : la rubrique Tutoriel
            # est retirée — le fil re-rend le dépliant pliable d'antan,
            # mot pour mot, à sa place d'origine.
            _depliant_mouvement(st.session_state.get("paroisse_origine"))
            # v7.9.3 — « 🙏 Vos intentions à une équipe » REMONTÉE : elle
            # précède désormais « 🕯️ Un jour, une dizaine » (et lui est
            # harmonisée). Le livre ouvert la masque pour garder l'écran
            # tout à la prière ; le CTA « Prier ma dizaine » reste opérationnel.
            if not st.session_state.get("diz_ouvert"):
                _render_intentions_equipes(pid=pid_pub)
            _render_dizaine_du_jour(est_membre=False)
            if st.session_state.get("diz_ouvert"):
                return
            # v7.12.0 — la carte des rappels (calendrier + notification) :
            # le visiteur de la chaîne arme son téléphone une fois pour tout.
            _carte_rappels_dizaine(est_membre=False)
            _lien_theme_pub = ("?espace=1&nav=1&r=2"
                               + (f"&p={pid_pub}" if pid_pub else ""))
            _render_fil_actualites(pid=pid_pub, lien_theme=_lien_theme_pub)
            # v7.9.18 — les actualités sont rendues DANS le fil (voir
            # _render_fil_actualites) ; plus aucun appel séparé ici.
        return

    # ================= ÉTAT 2 : VUE MEMBRE =================
    matloc_membre = str(matloc_membre).upper().strip()

    # v7.21.1 — LA PORTE PARLE COMME LA MAISON (la demande : « le matloc
    # est généré par l'application » — un vrai MatLoc devait donc entrer).
    # La porte du lien profond était la SEULE lecture STRICTE de la maison
    # (`m.matloc=?`) : partout ailleurs, l'application lit ses MatLoc avec
    # tolérance — « membre_nom_de_matloc » lit UPPER(TRIM(matloc)), le reçu
    # public lit COALESCE(m.matloc, m.matricule), « _matloc_matricule »
    # laisse le matricule répondre quand le matloc dort. Résultat du
    # décalage : une majuscule qui dort en base, un espace de trop, ou un
    # identifiant né avant le renommage matricule→matloc, et un lien
    # personnel pourtant VALIDE tombait sur l'espace public.
    # ① lecture tolérante du MatLoc (UPPER/TRIM — l'écriture de la maison) ;
    # ② secours maison : le MATRICULE répond (l'identifiant du bureau
    #    national, rempli à l'ajout lorsqu'il est connu — même convention
    #    que le reçu public). Un seul et même fidèle, quel que soit
    #    l'identifiant qui voyage dans le lien.
    membre = c.execute("""
        SELECT m.id, m.nom, m.prenom, m.matloc, m.whatsapp, m.date_adhesion, m.photo_path,
               m.numero_meditation, e.nom_equipe, p.nom, m.equipe_id, m.paroisse_id
        FROM membres m
        LEFT JOIN equipes e ON m.equipe_id = e.id
        LEFT JOIN paroisses p ON m.paroisse_id = p.id
        WHERE UPPER(TRIM(m.matloc))=? AND m.statut='actif'
    """, (matloc_membre,)).fetchone()
    if not membre or len(membre) < 12:
        membre = c.execute("""
            SELECT m.id, m.nom, m.prenom, m.matloc, m.whatsapp, m.date_adhesion, m.photo_path,
                   m.numero_meditation, e.nom_equipe, p.nom, m.equipe_id, m.paroisse_id
            FROM membres m
            LEFT JOIN equipes e ON m.equipe_id = e.id
            LEFT JOIN paroisses p ON m.paroisse_id = p.id
            WHERE UPPER(TRIM(COALESCE(m.matricule,'')))=? AND m.statut='actif'
        """, (matloc_membre,)).fetchone()

    if not membre or len(membre) < 12:
        # v7.21.0 — LE MESSAGE QUI SAIT ORIENTER : le lien ouvert n'est pas
        # un lien personnel valide ; on nomme le chemin de secours (lien
        # WhatsApp reçu, espace public) — pensé pour l'atelier de tournage.
        # v7.21.1 — LE DIAGNOSTIC QUI TRANCHE (&debug=1) : au lieu de répéter
        # ce que l'app a reçue, il dit POURQUOI la porte n'a pas ouvert —
        # ① le membre EXISTE dans la base connectée à CE déploiement mais
        #    son statut n'est pas « actif » (archivé : le lien ne répond plus) ;
        # ② AUCUN membre (ni MatLoc, ni matricule) ne porte cet identifiant
        #    dans CETTE base — chaque déploiement lit la base de SES secrets.
        # (③ l'autre écriture du même identifiant a déjà été ouverte par la
        #    lecture tolérante ci-dessus.)
        st.error("🔗 Ce lien n'est pas un lien personnel valide "
                 "(MatLoc inconnu ou membre inactif).")
        st.info("💡 L'Espace de Prière public reste ouvert ci-dessous. Pour "
                "retrouver VOTRE espace : ouvrez le lien personnel reçu par "
                "WhatsApp (il contient « matloc= »), ou demandez-le à votre "
                "responsable d'équipe.")
        if st.query_params.get("debug") == "1":
            _diag = c.execute("""SELECT statut, matloc, matricule FROM membres
                                 WHERE UPPER(TRIM(COALESCE(matloc,'')))=?
                                    OR UPPER(TRIM(COALESCE(matricule,'')))=?
                                 LIMIT 1""",
                              (matloc_membre, matloc_membre)).fetchone()
            if _diag:
                _porte = ("MatLoc" if (_diag[1]
                                       and str(_diag[1]).upper().strip() == matloc_membre)
                          else "matricule")
                st.warning("🛠️ Diagnostic : le membre porté par ce " + _porte
                           + " (identifiant « " + str(matloc_membre) + " ») existe bien "
                           "dans la base, mais son statut est « " + str(_diag[0])
                           + " » : le lien personnel n'ouvre l'espace qu'aux membres "
                           "« actif » — un membre archivé ne répond plus à son lien. "
                           "Réactivez le membre (gestion des archives de l'équipe) "
                           "ou recréez son lien après réactivation.")
            else:
                st.warning("🛠️ Diagnostic : l'identifiant « " + str(matloc_membre)
                           + " » ne répond à AUCUN membre (ni MatLoc, ni matricule) dans la "
                           "base à laquelle CE déploiement est connecté — chaque déploiement "
                           "lit la base de SES secrets. Un MatLoc ressemble à « GBA-XXXXX » : "
                           "copiez-le depuis « Ajouté ! MatLoc: … », depuis la fiche du membre "
                           "(« 👤 Mes membres »), ou depuis le lien « matloc=… » expédié par "
                           "WhatsApp — et vérifiez que le compte a bien été créé sur CE "
                           "déploiement.")
        rub_pub, sub_pub = _lire_nav(RUBRIQUES_PUBLIC)
        _render_header(rubriques=RUBRIQUES_PUBLIC, rub_act=rub_pub, sub_act=sub_pub,
                       pid=st.session_state.get("paroisse_origine"))
        _render_fil_actualites(pid=st.session_state.get("paroisse_origine"),
                               lien_theme="?espace=1&nav=1&r=2")
        return

    # v7.6 : compteur membre — 1 visite = 1 ARRIVÉE (même sémantique)
    if "nav" not in st.query_params and "visite_membre" not in st.session_state:
        st.session_state["visite_membre"] = True
        compter_visite("membre")

    rub, sub = _lire_nav(RUBRIQUES_MEMBRE)
    pid_m = _pid_contexte(membre[11])
    _render_header(membre, matloc_membre, masquer_bandes=livre_ouvert,
                   rubriques=(None if livre_ouvert else RUBRIQUES_MEMBRE),
                   rub_act=rub, sub_act=sub, pid=pid_m)

    # v7.15.2 — LE PONT VIT SOUS L'ENTÊTE : la carte « 🕊 Le pont vers
    # l'application », son bouton et le flash des journées reçues ne se
    # posent plus AU-DESSUS de l'entête (ils la poussaient vers le bas —
    # captures du diocèse) : ils naissent ICI, juste après elle. La
    # machinerie muette (#pont_memoire) voyage avec, sans prendre de place.
    # v7.13.12 — LE PONT DE LA MÉMOIRE (hors-ligne ↔ Espace) : le téléphone
    # annonce ses journées priées (?pont_jours=…) et reçoit la fidélité du
    # web (#pont_memoire) — la base ne passe que par la porte du livre.
    _pont_memoire_hors_ligne(membre)

    if livre_ouvert:
        if st.session_state.get("flt_ouvert"):
            # v7.8 — livret mensuel en autonomie (logo + carte espace)
            # v7.10.4 — le lecteur voyage : le membre répond à la fin de la
            # lecture sous sa signature (MatLoc), comme dans la vitrine.
            _render_feuillet_autonome(lecteur={
                "est_membre": True, "matloc": membre[3],
                "nom_membre": ((membre[1] or "") + " " + (membre[2] or "")).strip(),
                "equipe_id": membre[10], "paroisse_id": membre[11]})
            return
        _render_dizaine_du_jour(numero_meditation=membre[7], est_membre=True,
                                matloc=membre[3],
                                nom_membre=((membre[1] or "") + " " + (membre[2] or "")).strip(),
                                equipe_id=membre[10], paroisse_id=membre[11])
        return

    # v7.9.3 — la page ouverte commence EN HAUT de l'écran (feuillets)
    _scroll_top_si_nouvelle_page("mbr", rub, sub)

    # v7.15.3 — LES DEUX CAMPENT ENSEMBLE SUR LA MÊME LIGNE (demande du
    # diocèse) : « 👤 Mon profil » à gauche, « 💰 État de mes cotisations »
    # à son opposé à droite — même forme (popover), deux registres dos à
    # dos. Le profil se relit comme avant, mot pour mot.
    # v7.16.2 — LES DEUX NE CAMPENT PLUS QU'AU FIL DE L'ACTUALITÉ : retour
    # à l'expression d'origine — visibles sur l'accueil (rubrique
    # « 🏠 Actualités »), ils ne suivent plus le membre dans les autres
    # rubriques (Thème, Rosaire, Mes évènements, Galerie, Archives), ni
    # pendant la lecture d'un feuillet ou de la dizaine, où l'écran reste
    # tout à la prière. La v7.16.1 les avait élargis partout en lisant
    # l'observation comme un défaut ; elle était la demande elle-même.
    if rub == "🏠 Actualités":
        _col_profil, _col_cotis = st.columns(2)
        with _col_profil:
            with st.popover("👤 Mon profil"):
                if membre[6]:
                    try: st.image(membre[6], width=130)
                    except Exception: pass
                st.markdown(f"**{membre[1]} {membre[2]}**")
                st.caption(f"MatLoc : `{membre[3]}`")
                st.write(f"👥 Équipe : **{membre[8] or '—'}**")
                st.write(f"🏘️ Paroisse : **{membre[9] or '—'}**")
                st.write(f"💬 WhatsApp : {membre[4] or '—'}")
                st.write(f"📿 N° méditation : {membre[7] or '—'}")
                d_adh = safe_date(membre[5])
                st.write(f"📅 Adhésion : {d_adh.strftime('%d/%m/%Y') if d_adh else '—'}")
        with _col_cotis:
            # v7.16.0 — le montant du « Total dû à ce jour » campe dans le
            # titre de l'encart, visible d'un coup d'œil sans l'ouvrir
            # (demande du diocèse). La lecture se fait une fois ici puis
            # voyage jusqu'à la fonction — lecture pure des deux côtés.
            _du_pop = None
            try:
                _du_pop = cotis_div_total_du(membre[0], get_periode_pastorale()[0])
            except Exception:
                _du_pop = None
            _du_txt = f"{int(_du_pop['total']) if _du_pop else 0:,}".replace(",", " ")
            # v7.16.1 — LE BOUTON HORS MARGE SE REPLIE : titre et message sur
            # DEUX LIGNES (demande du diocèse — téléphone surtout). Le CSS de
            # la maison passe le libellé du popover en pre-line ; quand rien
            # n'est dû, la deuxième ligne porte le « ✅ À jour ».
            if _du_pop and int(_du_pop['total']) > 0:
                _lbl_cotis = ("💰 État de mes cotisations\n"
                              f"— doit : {_du_txt} FCFA")
            else:
                _lbl_cotis = "💰 État de mes cotisations\n✅ À jour"
            with st.popover(_lbl_cotis):
                _etat_cotisations_membre(membre, _du=_du_pop)

        # v7.16.5 — LE PANNEAU DE LA DÉCLARATION (la Note, point 1) : le
        # « Régler » d'une ligne ou le « 💰 Tout régler » du total s'ouvre
        # ICI, dans la page — le popover se replie à chaque tour, le
        # panneau lui survit. Le membre déclare (mode + « Reçu par »), la
        # trésorerie confirme dans « 💰 Versement ».
        _panneau_declaration_membre(membre)

        # v7.23.0 — LA NOTIFICATION AU FIL (l'harmonisation demandée,
        # observation 03) : la validation d'un paiement se dit aussi ICI,
        # même titre, même fenêtre de trois jours que dans l'encart — le
        # membre la voit sans ouvrir l'encart.
        _cotis_regles_fil(membre)

    # v7.7.2 — le badge de bienvenue n'apparaît QUE sur l'accueil
    if rub == "🏠 Actualités":
        st.markdown('<div style="background:linear-gradient(135deg,#f3e5f5 0%,#e8eaf6 100%); padding:20px; border-radius:15px; text-align:center; margin:6px 10px; box-shadow:0 4px 12px rgba(0,0,0,0.35); border:1px solid #d1c4e9;">'
                    '<div style="color:#4A148C; font-size:1.3rem; font-weight:bold;">Bienvenue ' + html.escape(membre[2]) + ' 🕊️</div>'
                    '<div style="color:#4527a0; font-size:0.9rem; margin-top:6px;">Votre espace personnel — priez, participez, restez connecté(e) · ' + _VERSION_APPLI + '</div>'
                        '</div>', unsafe_allow_html=True)

        # v7.13.1 — « 📿 Mémoire de mes dizaines » entre la carte de
        # bienvenue et « 📿 Ta dizaine du jour ».
        _carte_memoire_membre(matloc_membre)
        # v7.15.0 — « 🛖 Mémoire de l'aubergiste : Luc 10,35 », la sœur du
        # mémoire : les deux deniers confiés par la chaîne, le surplus des
        # visiteurs, les portages refermés — la promesse du Samaritain,
        # jamais une note d'absence.
        _carte_aubergiste(matloc_membre)
        # v7.13.13 — LA SECONDE BERGE : le web rend sa fidélité au téléphone.
        _bouton_retour_application(matloc_membre)
        # v7.14.1 — « 💳 Abonnement - Réabonnement » : l'état de l'année
        # pastorale (reçu numéroté téléchargeable, ou montants et échéance
        # du diocèse), posé sur l'accueil comme la mémoire et la berge.
        _carte_cotisation_membre(membre)

    if rub == "📅 Mes évènements":
        if membre[10] is None:
            st.info("Vous n'êtes rattaché(e) à aucune équipe pour le moment.")
        else:
            st.markdown("### 📅 Mes prochains évènements")
            try:
                evts = c.execute('''
                    SELECT e.id, e.date_evenement, e.type_evenement, e.lieu,
                           (SELECT statut FROM suivi_presences WHERE membre_id=? AND evenement_id=e.id)
                    FROM evenements e
                    JOIN evenement_equipes ee ON e.id = ee.evenement_id
                    WHERE ee.equipe_id = ? AND e.date_evenement >= ?
                    ORDER BY e.date_evenement ASC
                ''', (membre[0], membre[10], date.today().isoformat())).fetchall()
            except Exception:
                evts = []
                st.warning("📅 La liste des évènements n'est pas disponible pour le moment.")

            if not evts:
                st.success("✅ Aucun événement à venir. Profitez de ce temps de repos !")
            else:
                for evt in evts:
                    d = safe_date(evt[1])
                    if not d:
                        continue
                    delta = (d - date.today()).days
                    delai = "🔴 Aujourd'hui !" if delta == 0 else "🟠 Demain" if delta == 1 else f"📅 Dans {delta} jours"
                    icone = {"Prière mensuelle": "🧎", "Prière commune": "🙏", "Prière spéciale": "✨",
                             "Pèlerinage": "🚶‍♂️", "Réunion": "🤝"}.get(evt[2], "📅")

                    statut = evt[4]
                    marqueur = "✅ " if statut in ('physique', 'spirituel') else ""

                    with st.expander(f"{marqueur}{icone} {evt[2]} — {d.strftime('%d/%m/%Y')} ({delai})",
                                     expanded=(delta <= 1)):
                        st.write(f"📍 {evt[3] or 'Lieu à définir'}")

                        if statut == 'physique':
                            st.success("✅ Votre réponse de communion : Présent(e) physiquement")
                        elif statut == 'spirituel':
                            st.success("🟡 Votre réponse de communion : Présent(e) spirituellement")
                        else:
                            st.caption("📿 Réponse de Communion — indiquez comment vous vous joignez à nous :")

                        c1, c2 = st.columns(2)
                        with c1:
                            if st.button("🟢 Présent physiquement", key=f"rsp_p_{evt[0]}",
                                         width="stretch",
                                         type="primary" if statut != 'physique' else "secondary"):
                                _enregistrer_presence(membre[0], evt[0], 'physique')
                        with c2:
                            if st.button("🟡 Présent spirituellement", key=f"rsp_s_{evt[0]}",
                                         width="stretch",
                                         type="primary" if statut != 'spirituel' else "secondary"):
                                _enregistrer_presence(membre[0], evt[0], 'spirituel')

    elif rub == "📿 Rosaire":
        if sub == "Le Rosaire thématique":
            _render_page_livret_thematique()
        else:
            _render_page_rosaire_eyquem()

    elif rub == "📖 Archives":
        if sub == "📖 Méditations":
            _render_page_archives_textes("meditation", "Aucune méditation disponible.", pid=pid_m)
        elif sub == "🎵 Musiques":
            _render_page_archives_audios(pid=pid_m)
        else:
            _render_page_archives_textes("priere", "Aucune prière publiée.", pid=pid_m)

    elif rub == "🕯️ Thème":
        if sub == "🎓 Enseignements":
            _render_page_en_preparation("🎓", "Enseignements",
                                        "Cet espace accueillera les résumés des enseignements reçus, publiés par le diocèse. Il est en préparation.")
        elif sub == "💬 Discussions":
            _render_page_en_preparation("💬", "Discussions",
                                        "Cet espace accueillera les cadres de discussions thématiques. Il est en préparation.")
        else:
            _render_page_theme_ensemble(est_membre=True, matloc=membre[3],
                                        nom_membre=((membre[1] or "") + " "
                                                    + (membre[2] or "")).strip(),
                                        equipe_id=membre[10],
                                        paroisse_id=membre[11])

    elif rub == "🖼️ Galerie +":
        # v7.9.1 — souvenirs (photos) et témoignages (grâces reçues),
        # identiques pour les membres et les visiteurs.
        _render_page_galerie(sub)

    # v7.26.1 — la rubrique « 🎓 Tutoriel » a pris sa retraite (retrait du
    # tutoriel textuel) : plus aucune porte membre n'y mène — l'enseignement
    # vit dans les vidéos du tutoriel de la maison.

    else:
        _render_dizaine_du_jour(numero_meditation=membre[7], est_membre=True,
                                matloc=membre[3],
                                nom_membre=((membre[1] or "") + " " + (membre[2] or "")).strip(),
                                equipe_id=membre[10], paroisse_id=membre[11])
        if st.session_state.get("diz_ouvert"):
            return
        # v7.12.0 — la carte des rappels (calendrier + notification) sous la
        # dizaine du jour : le membre arme son téléphone une fois pour tout.
        _carte_rappels_dizaine(est_membre=True, matloc=membre[3])
        # v7.23.0 — LE LIVRET HORS-LIGNE (l'observation 04 de la maison) :
        # la dizaine vit aussi SANS internet — une page autonome gardée
        # par le service worker, qui ne va plus chercher la base
        # lointaine ; les journées priées remontent par le pont
        # (?pont_jours=…), comme l'application du téléphone.
        # v7.25.0 — LE RACCOURCI À LA RETRAITE (l'observation b de la
        # maison) : le bouton « 📖 Le livret hors-ligne — prier sans
        # internet » et son explication quittent la page — le livret prie
        # désormais au cœur de l'Espace, derrière « 📿 Égrener la dizaine ».
        # Le livret de poche reste dans les téléphones qui l'ont sauvé : le
        # service worker garde sa page, la cache avance à chaque version.
        _lien_theme_m = ("?espace=1&matloc=" + str(matloc_membre)
                         + (f"&p={pid_m}" if pid_m else "") + "&nav=1&r=1")
        _render_fil_actualites(pid=pid_m, lien_theme=_lien_theme_m,
                               equipe_membre_id=membre[10],
                               auteur_nom=((membre[1] or "") + " " + (membre[2] or "")).strip(),
                               intentions=False,  # v7.8.15 : retiré côté Membre
                               matloc=membre[3])  # v7.13.0 — mémoire du tableau
        # v7.9.18 — les actualités sont rendues DANS le fil (voir
        # _render_fil_actualites) ; plus aucun appel séparé ici.
