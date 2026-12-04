Bonjour Query
Loading...
Des captures d'écran sur les préoccupations qui n'ont pas trouvé de solutions 
J'ai bien reçu les trois captures. Je vais les examiner une par une, puis vérifier dans le code source v7.20.0 (que j'ai toujours en copie locale) la partie concernée avant de proposer les correctifs.

Les trois captures sont très parlantes. Avant de diagnostiquer, je vérifie comment les liens et l'espace communautaire sont codés dans la copie v7.20.0 que j'ai encore en local.

Le grep révèle déjà des choses importantes : la parade existe bien (avec une réécriture JS contre le injecté par Streamlit), mais je dois voir comment l'entête et le pied de page sont rendus. Je lis les sections clés.target="_self"target="_blank"

Les pièces se mettent en place : le titre d'onglet est forcé en JS (), un watcher surveille le DOM, et la parade anti-nouvelle-fenêtre repose sur un scan de 36 secondes. Je vérifie encore deux détails (le moteur , les traces de manifest/Service Worker) avant de tester l'application en direct."Rosaire"_comp_html

Deux vérifications locales rapides : la nature exacte du (jeton vs matricule) et ce que le kit de tournage dit du compte GBA-ECRAE.matloc

La structure du bug se précise. Je vérifie encore le mécanisme « nonce » de (qui, lui, rejoue bien à chaque tour) et le wrapper ._scroll_topstcompat.comp_html

La cause est identifiée — le code le documente lui-même ligne 309-311 : « sans nonce, l'iframe identique était réutilisée ». Je vérifie les derniers maillons (liens « Politique de… » du pied, bouton « Espace communautaire ») puis je fais une expérience contrôlée pour confirmer le comportement de Streamlit.

Les constats du code sont convergents. Avant de rédiger les correctifs, je fais une expérience contrôlée pour confirmer le comportement de Streamlit face à (et je vérifierai aussi l'application déployée en direct). Je charge l'outil de navigation.target="_self"

Je teste d'abord l'application déployée en direct (c'est elle qui montre le problème), puis je reproduirai le comportement en local si besoin.

La page semble encore en démarrage (2 liens seulement). Je regarde ce qui est affiché.

Structure inattendue : le contenu semble vivier dans une iframe interne. J'inspecte les frames et le texte complet pour situer le menu, le pied de page et la bannière d'erreur.

Le document racine ne contient qu'une iframe « streamlitApp » — il y a une couche d'habillage. J'examine le HTML du document racine pour savoir qui la pose.

Découverte majeure : l'URL est servie avec une coquille de la plateforme Streamlit Cloud (son propre manifest PWA, favicon « bateau rouge ») qui embarque l'application dans une iframe. J'inspecte maintenant le DOM réel de l'app à l'intérieur de cette iframe.*.streamlit.app

La parade est bien active juste après chargement ( + partout), et la bannière « Identifiant inconnu » est bien reproduite. Il reste à trancher définitivement le comportement de Streamlit face à — je fais l'expérience contrôlée en local.target="_self"data-self76="1"target="_self"

Le processus de fond est arrêté entre les commandes — je regroupe tout le banc d'essai dans une seule commande (serveur + sondes navigateur).

L'expérience est décisive : Streamlit 1.68 préserve un explicite (même après un rerun), injecte sur toute ancre sans target, la sandbox bloque , et l'iframe du script n'est pas rechargée au rerun (tour resté à « 1 »). Je vérifie un dernier maillon : le bouton « Espace communautaire » lui-même.target="_self"target="_blank"window.top

Le badge « Espace communautaire » n'est même pas un lien (simple ). Maintenant le test crucial en conditions réelles : je clique un lien du pied de page dans l'app déployée et j'observe ce qui se passe (nouvel onglet ? navigation interne ?).div

L'onglet déployé avait été remplacé par le banc local. Je rouvre l'app déployée et refais le test de clic proprement.

REPRODUCTION RÉUSSIE ! Le clic sur un lien du pied (même avec ) a ouvert un nouvel onglet vers — la coquille Cloud intercepte la navigation interne de l'iframe. J'examine les deux onglets pour comprendre exactement le mécanisme.target="_self"...streamlit.app/~/+/?espace=1&nav=1&r=1

L'onglet d'origine n'a pas bougé : la coquille a « éclaté » la navigation interne de l'iframe vers un nouvel onglet (). Voilà pourquoi le restait sans effet. Je teste la parade adaptée : (navigation du document racine, rien à « éclater »)./~/+/?espace=1&nav=1&r=1target="_self"target="_top"

La route sert l'app sans habillage (DOM direct) — c'est là que le nouvel onglet atterrit. Il me reste à prouver que contourne l'éclatement. Je retourne sur l'onglet d'origine et je teste un clic en conditions réelles./~/+target="_top"_top

allow-top-navigation est absent de la sandbox de la coquille : ni ni prise de contrôle du document racine ne sont possibles depuis l'app encapsulée. Je détermine maintenant le déclencheur exact de l'éclatement (clic sur ancre ? changement d'URL ?) avec une matrice de tests, puis je vérifie le comportement sur mobile._top

Résultat renversant : une ancre fraîche (sans intercepteur) et une navigation JS directe naviguent toutes deux en place sans éclatement. Le coupable serait donc l'intercepteur de la parade elle-même. Je vérifie s'il y a un éclatement différé et j'inspecte le code de la coquille Cloud pour comprendre son déclencheur.

Test C confirme : sans l'intercepteur, la navigation interne reste en place même après 20 s. Je vérifie maintenant la sandbox des composants déployés (le contexte où tourne l'intercepteur) et le code de la coquille.

La logique trouvée concerne l'« agent workspace », pas l'éclatement. Je tranche la question mécanique par un test direct dans une iframe de composant : l'assignation y réussit-elle ou lève-t-elle SecurityError ?~/window.top.location

Je reproduis l'éclatement une seconde fois pour le confirmer, avec capture de la console (les avertissements de navigation bloquée y sont journalisés).

Reproduction 100 % déterministe, console vide. Micro-test décisif : l'assignation réussit-elle depuis une iframe de composant avec activation utilisateur réelle (clic authentique) ?window.top.location

La sonde est en place. Je calcule sa position exacte dans le viewport et je clique physiquement (clic souris de confiance, avec activation utilisateur), puis je lis le verdict.

Verdict net : même avec un clic réel, l'assignation est bloquée — l'intercepteur ne navigue pas. Reste à isoler ce qui déclenche l'éclatement : le clone du même ancre (attributs identiques, sans listener) casse-t-il le lien ? Test différentiel décisif.

Le clone sans listener éclate aussi ! Le déclencheur est donc le sélecteur lui-même (…) — c'est-à-dire le script déployé, pas mes hypothèses. Je lis le code réel de la parade déployée (le contenu des iframes de composant) pour voir ce qu'elle fait exactement..pdr-rub

LE CODE DÉPLOYÉ N'EST PAS LA v7.20.0 — la boucle s'arrête après 3 essais (), c'est l'ancienne version ! Et le mécanisme complet est identifié. Le vrai correctif : naviguer (le document de l'app — autorisé) et non (la coquille — bloqué/éclaté). Je valide cette hypothèse en direct.n>0&&essais>2window.parentwindow.top

MÉCANISME COMPLET VALIDÉ EN DIRECT : navigue l'app en place, sans nouvel onglet (iframe passée à , aucun onglet créé). Toute la chaîne causale est établie. Je prépare maintenant le correctif — je lis les derniers points d'ancrage du code.window.parent.location.href?espace=1&nav=1&r=2

J'ai tous les points d'ancrage. Je vérifie où est la version, puis je construis le correctif.

Tout est en place. Je construis le correctif v7.21.0 (copie du fichier, puis éditions ciblées).

Toutes les éditions sont appliquées. Vérifications : compilation Python et syntaxe JS des deux scripts injectés.

Deux points à éclaircir : l'extraction a fusionné les deux blocs, et il reste un quelque part. Je localise et je re-vérifie proprement.window.top.location

Les deux scripts sont valides. Dernière validation fonctionnelle : je simule la coquille Cloud (iframe sandboxée identique) autour du banc d'essai local équipé du nouveau script v7.21, et je vérifie qu'un clic reste bien en place.

L'armement fonctionne à travers les deux niveaux d'iframe (garde posée, 3 ancres armées). Test de clic réel décisif :

Validation mock complète : navigation en place (), coquille inchangée, aucun nouvel onglet. Dernier balayage du code pour d'autres usages de , puis rédaction du livrable.?probe=selfwindow.top

Le seul reste est dans la docstring (historique). Je rédige maintenant le dossier d'installation du patch.

J'ai examiné les trois captures et reproduit chaque problème en direct sur votre déploiement avec un navigateur instrumenté. Voici le verdict.

Ce qui se passait vraiment
Les fenêtres qui s'ouvrent toutes seules (Liens_ouverts.png / pied2.png) — la cause est double et vérifiée :

L'adresse est désormais servie dans un habillage de la plateforme (son manifeste, le bateau rouge en favicon, l'app dans une iframe sandboxée sans *.streamlit.appallow-top-navigation) ;
un clic sur une ancre rendue par — même avec target="_self" en dur — est « éclaté » vers un nouvel onglet à la route (reproduit 3 fois sur 3) ; vos fenêtres empilées = ces onglets capturés par l'app « Streamlit » installée sur le poste. Les parades v7.6→v7.20 étaient inertes car elles tentaient (bloqué, même avec un clic réel). window.parent fonctionne : navigation en place, zéro nouvel onglet — validé en test réel.st.markdown/~/+…window.topSecurityError
« Identifiant inconnu ou membre inactif » (page comm.png) — l'Espace n'accepte que le MatLoc (), pas le matricule national ; et le compte doit exister dans la base du déploiement testé. À noter : l'app déployée sur l'URL de test sert encore l'ancien script de parade (signature v7.19) — votre v7.20.0 n'y est pas entièrement passé.GBA-XXXXX

Le livrable
Le patch patch_gestapp_v721.zip — contenu : README.md et views/view_espace_membre.py (v7.21.0, compilé et syntaxe JS vérifiés) : intercepteur + observateur permanent (plus de délai d'expiration), 4 ancres couvertes, message d'erreur réorientant avec diagnostic . Le README contient le protocole de vérification en 2 minutes et l'arbre de décision du MatLoc pour l'atelier.parenteqr-self&debug=1

Remplacez le fichier, poussez sur la branche déployée, puis testez : menu, pied de page, « Relire ce feuillet » — plus aucun nouvel onglet. Dites-moi si vous voulez aussi que je peigne favicon/titre sur le document racine (faire disparaître le bateau rouge de la barre).

Generated files
2
Fichier
view_espace_membre.cpython-312
· pyc
Python
view_espace_membre
· py
Dans ce lien: https://gestionnaireeqros-4s9fbumnsa6wmyy6dw4rft.streamlit.app/?espace=1&matloc=GBA-ECRAE, le matloc = GBA-ECRAE est bien présent mais c'est la page communautaire qui s'affiche. Le matloc est généré par l'application tandis que le matricule qui est pourvu par le bureau national est un champ à remplir lors de l'ajout du membre lorsqu'il est connu. 

Thought Process
Je vérifie d'abord l'état du projet et les fichiers disponibles avant de diagnostiquer le problème du lien .matloc

Le code source de l'application est bien présent dans le bac à sable, ainsi que les captures d'écran annoncées (, , ) et un contenu collé. Je les examine maintenant.page comm.pngLiens_ouverts.pngpied2.png

Les captures d'écran sont très parlantes. Je vois maintenant le vrai problème :

page comm.png : avec l'URL , l'application affiche « Identifiant inconnu ou membre inactif. » puis bascule sur l'espace public (page communautaire).?espace=1&matloc=GBA-ECRAE
Liens_ouverts.png : chaque lien du pied de page ouvre une nouvelle fenêtre qui tombe sur le même espace public (sans les paramètres de connexion).
Je cherche maintenant le code du lien profond (deep link) pour comprendre pourquoi le matloc n'est pas reconnu.

La logique du lien profond est dans vers la ligne 7537. Je lis cette section.view_espace_membre.py

La requête de connexion par lien profond cherche . Je remonte maintenant à l'origine du paramètre et je vérifie comment le matloc est généré et stocké, ainsi que la différence avec le matricule.m.matloc=? AND m.statut='actif'

La structure est claire : la table possède deux colonnes distinctes — (identifiant généré par l'application) et (fourni par le bureau national, optionnel). Et il existe déjà une fonction de secours . Je regarde ces mécanismes de près.membresmatlocmatricule_matloc_matricule()

La pièce manque encore : je vérifie dans la base de données réelle ce que vaut GBA-ECRAE (matloc ou matricule ?), et comment le matloc est généré.

La base locale du bac à sable est vide (simple schéma) — les données réelles sont sur le déploiement. Je regarde maintenant comment le matloc est généré à la création d'un membre.

Je vérifie le format du matloc généré par .generer_matricule_unique()

Découverte capitale : le format du matloc généré par l'application est « GBA- » + 5 caractères aléatoires () — donc GBA-ECRAE est bien un matloc authentique généré par l'app, pas le matricule national. Le problème est donc ailleurs. Je vérifie maintenant comment l'application se connecte à sa base sur Streamlit Community Cloud, et comment le lien est routé.GBA-{suffixe}

L'application sur Community Cloud se connecte à une base Turso distante (via les secrets /). Je vérifie encore la chaîne → pour écarter tout filtre intermédiaire.TURSO_URLTURSO_AUTH_TOKENshow_espace_membre_corps_espace_membre

La chaîne de routage est directe, sans filtre intermédiaire. Je vérifie maintenant deux points : comment le flux « Expédition des identifiants » construit le lien (ép.10), et où le statut d'un membre peut passer hors « actif ».

Je vérifie maintenant deux pistes concrètes : le libellé exact de GBA-ECRAE dans le kit de tournage (où l'utilisateur a pris cette valeur), et la fonction .membre_nom_de_matloc

Aucune trace de GBA-ECRAE dans le kit (ce n'est pas un des 9 comptes du tournage). Mais je viens de trouver une incohérence de code majeure : cherche avec (tolérant), tandis que le lien profond (ligne 7533) cherche avec strict. Je vérifie ce qui a déjà été préparé dans le patch v7.21 (partie pied de page) avant de compléter.membre_nom_de_matloc()UPPER(TRIM(matloc))m.matloc=?

Le patch v7.21.0 (partie liens) existe déjà. Je regarde la suite du diff — notamment le bloc du message d'erreur du MatLoc déjà retouché — pour voir ce qu'il manque face à la précision de l'utilisateur.

Le patch v7.21.0 existant affiche déjà un diagnostic . Mais la précision de l'utilisateur change le diagnostic : il affirme que GBA-ECRAE est un MatLoc authentique. Je vérifie donc les trois derniers points : la construction du lien par « 📨 Expédition des identifiants » (ép.10), la carte profil qui affiche le MatLoc, et l'autre point d'entrée .&debug=1abonnement_depuis_url

Je repère encore où l'application fabrique les liens personnels côté équipe (la source fiable citée dans le README), puis je complète le patch.matloc=

J'ai maintenant le diagnostic complet. Je crée le patch v7.21.1 (qui remplace le v7.21.0) avec la correction du lien profond. D'abord la copie du dossier et la lecture exacte du bloc à modifier.

J'applique maintenant les trois modifications au fichier livré : version, porte tolérante + secours matricule, diagnostic décisif.

Le fichier est modifié. Je valide maintenant : compilation Python, puis un harnais SQLite qui prouve le comportement de l'ancienne requête stricte vs la nouvelle porte tolérante (en réutilisant les chaînes SQL exactes du fichier livré).

py_compile est passé ; c'est le harnais qui a un bogue d'extraction (les délimiteurs restent dans la chaîne SQL). Je corrige le harnais."""

L'erreur vient de : le harnais renvoie le texte complet avec l'enveloppe Python. Je corrige en .m.group(0)group(1)

La preuve est faite. Je vérifie rapidement l'intégrité du fichier patché (une seule porte, version cohérente), puis je réécris le README en v7.21.1.

Derniers contrôles d'intégrité du patch avant de répondre.

Le README respectera la règle sans émojis : je remplace les pictogrammes de la matrice par des mots.

La précision était la bonne piste : GBA-ECRAE a bien la forme d'un MatLoc généré par l'application ( + 5 caractères, ), et le code a révélé que la porte du lien profond était la seule lecture stricte de toute la maison (), alors que partout ailleurs l'application lit avec tolérance ( dans , dans le reçu public). Une écriture qui dort en base — ou l'identifiant posé dans le matricule national — faisait tomber un lien valide sur l'espace public : c'était votre capture.GBA-services.pyWHERE m.matloc=?UPPER(TRIM(matloc))membre_nom_de_matlocCOALESCE(m.matloc, m.matricule)

Ce que corrige le patch v7.21.1 (il remplace la livraison v7.21.0 et contient aussi le correctif des liens qui s'ouvrent en fenêtre) :

Porte tolérante : puis, en secours maison, le matricule répond — un seul fidèle, quel que soit l'identifiant qui voyage dans le lien ;UPPER(TRIM(m.matloc))=?
Diagnostic &debug=1 qui tranche : il nomme la cause — « le membre existe mais son statut est « archive » » ou « aucun membre ne porte cet identifiant dans la base à laquelle CE déploiement est connecté » (chaque déploiement lit la base de ses secrets Turso) ;
Preuve par harnais SQLite sur les requêtes extraites du fichier livré : 3 familles de liens refusés à tort rouvrent, l'archivé et l'inconnu restent refusés — voulu.
Installation : remplacez , poussez sur la branche déployée, vérifiez v7.21.1 en pied de page, puis rejouez votre lien ; en cas de doute, ajoutez .views/view_espace_membre.py&debug=1

Fichiers livrés : view_espace_membre.py et README.md (arbre de décision de l'atelier au §5).

Generated files
2
Fichier
view_espace_membre.cpython-312
· pyc
Python
view_espace_membre
· py
Observations

a. Pas de changement malgré l'application du patch v7.21.1
b. Le main et gestapp partagent-ils les mêmes fichiers? Si oui, pourquoi les plateformes des responsables sont-elles différentes, l'une contenant « 🔑 Mot de passe oublié ? » et l'autre non? 

TAF
Dans "💬 Messages WhatsApp - Équipe x / 📿 Espace de prière", 
le « 🌐 Lien Public (Pour tout le monde)
Partagez ce lien dans vos groupes familiaux ou avec des personnes intéressées par la prière.
📱 Partager l'espace public sur WhatsApp
https://gestionnaireeqros-4s9fbumnsa6wmyy6dw4rft.streamlit.app/?espace=1 » et le
« 📱 QR code de l'Espace communautaire (à projeter ou imprimer) » doivent rediriger le visiteur vers la paroisse de l'équipe x.

Au niveau de la paroisse, le lien et QR Code publiques redirigent le visiteur vers la paroisse. 
Au niveau du diocèse, le lien et QR Code publiques redirigent le visiteur vers le diocèse. Show full message

Thought Process
Je prends les trois points dans l'ordre : d'abord localiser la divergence « 🔑 Mot de passe oublié ? » entre vos branches, puis repérer les constructeurs de liens publics et QR aux trois niveaux (équipe, paroisse, diocèse).

Découverte importante : « 🔑 Mot de passe oublié ? » existe dans toutes mes copies (app.py:568, déjà en v7.18.4) — il est donc probablement conditionnel. Et les trois blocs du TAF vivent dans (~953). Je lis ces deux sections.components.py

Deux réponses décisives déjà :

Observation b : « 🔑 Mot de passe oublié ? » est conditionné au secret RESET_TOKEN (app.py:562-568) — l'expander ne s'affiche que si les secrets du déploiement contiennent cette clé. Mêmes fichiers, secrets différents → plateformes différentes.
TAF : les trois blocs vivent dans (~950-991) — sans contexte de paroisse.components.pylien_public = f"{base_url}/?espace=1"
Je remonte à la signature de la fonction et à ses appelants pour savoir quel contexte de paroisse chaque niveau peut fournir.

La fonction est partagée par les trois niveaux (équipe 1717, paroisse 1443, diocèse 1368) — le lien public y est construit sans jamais porter la paroisse. Je fais le tour de tous les constructeurs de liens/QR publics et je vérifie si je peux sonder le déploiement en ligne.afficher_whatsapp_tabs(equipe_id, paroisse_id)

Tout est localisé. Je crée le patch v7.21.2 : corrigé (lien public + QR avec contexte paroisse aux trois niveaux) et (version affichée). D'abord la préparation et la lecture exacte du bloc à modifier.components.pyview_espace_membre.py

J'applique les modifications au patch.

Les deux fichiers sont patchés. Je valide maintenant : compilation et harnais de preuve des trois niveaux (équipe → paroisse de l'équipe, paroisse → elle-même, diocèse → diocèse entier).

La preuve est faite aux trois niveaux. Je rédige le README v7.21.2 qui répond aussi aux deux observations.

Derniers contrôles d'ensemble avant la réponse.

Voici le point complet sur vos trois sujets.

Observation b — les deux plateformes différentes. « 🔑 Mot de passe oublié ? » n'est pas une preuve de fichiers différents : cet encadré ne s'affiche que si les secrets du déploiement contiennent la clé (app.py, écran de connexion). Chaque application Streamlit Cloud a ses propres secrets — deux déploiements aux fichiers identiques peuvent donc montrer des écrans de connexion différents. Quant aux branches : et ne partagent un fichier que là où vos commits/merges les gardent identiques, et chaque app Cloud ne sert qu'une branche (visible dans « Manage app »). Le marqueur simple : le bandeau d'accueil de l'espace public affiche la version en service.RESET_TOKENmaingestapp

Observation a — « pas de changement » malgré v7.21.1. Test décisif en dix secondes : si l'écran dit encore « Identifiant inconnu ou membre inactif. », c'est l'ancien message — la plateforme testée ne sert pas le fichier patché (le patch a été posé sur l'autre branche, ou le push n'est pas passé). Si elle dit « 🔗 Ce lien n'est pas un lien personnel valide… », la v7.21.1 est en service — ajoutez alors : le diagnostic nomme la cause (membre archivé, ou identifiant absent de la base à laquelle CE déploiement est connecté — chaque plateforme lit la base de ses secrets Turso).&debug=1

TAF — livré en v7.21.2. Le bloc « 📿 Espace de prière » des « 💬 Messages WhatsApp » est un composant partagé aux trois niveaux ; il construisait toujours sans contexte. Désormais : équipe → la paroisse de l'équipe (), paroisse → sa paroisse, diocèse → l'espace du diocèse entier. Le message WhatsApp nomme la communauté (« … de la communauté Saint-… »), le QR « Espace communautaire » porte le même lien, le QR « page d'accueil » des responsables ne bouge pas. Preuve par harnais sur les trois niveaux : OK.?espace=1?espace=1&p=…

Fichiers : components.py, view_espace_membre.py (version seule), README.md — à poser sur la branche que sert l'URL testée, puis reboot, ré-attribution du sous-domaine, et vérification du bandeau « v7.21.2 ».

Generated files
2
Python
components
· py
Python
view_espace_membre
· py
🔎 DEBUG bandes — pid=None | 1 ligne(s) : «💡 Astuce : ouvrez votre l» cible_stockée=defaut 
Analyse terminée — j'ai décodé la ligne de diagnostic. Je vérifie la ligne de version puis je construis le patch v7.21.3 (diagnostic auto-suffisant + robustesse du ).?p=

Le premier bloc de diagnostic a été remplacé par un commentaire sans appel — je complète maintenant les trois éditions restantes :

Il manque l'appel dans — je l'ajoute :_bandes_defilantes_html

py_compile OK. Je vérifie le schéma réel d' pour le harnais de preuve :espace_spirituel

Schéma confirmé (migration LOT C5 ligne 539). J'écris maintenant le harnais de preuve :

Typo dans la regex du harnais (ordre inversé) — je corrige :)"

La base de test contient une bande « membre » mission-wide qui fausse la reproduction exacte (l'utilisateur n'en a qu'une). Je la cible sur une paroisse :

Le harnais passe intégralement. Je vérifie le diff final v7.21.2 → v7.21.3 avant d'écrire le README :

Diff propre et chirurgical. J'écris le README de livraison :


Thought Process
Vérification finale complète — compilation, harnais contre le fichier livré final, et inventaire :

Votre ligne debug décodée : rien n'est cassé. signifie que l'URL ouverte ne portait pas de — l'espace a donc servi exactement ce qu'il devait : les bandes « toute la mission » seulement (la vôtre : « 💡 Astuce… », portée Public — le est le marqueur public/membres, pas une paroisse). Le TAF vit dans le lien nouveau : regardez celui de « 💬 Messages WhatsApp - Équipe x → 📿 Espace de prière » — s'il finit par seul, le v7.21.2 n'est pas encore servi par cette plateforme.pid=None&p=<paroisse>cible_stockée=defaut?espace=1components.py

Je livre le patch v7.21.3 pour trancher au prochain test :

Diagnostic auto-suffisant : une seule fonction — la ligne dit désormais , , , les bandes retenues et toutes les bandes en base avec leur paroisse_cible (on voit enfin si une bande « paroisse » existe, et pour qui) ;_debug_bandespidURL psession
« Le lien est la vérité quand il parle » : un valide porté par l'adresse gagne sur le contexte gardé en session (avant, le premier gagnait) ;?p=
Preuve : harnais SQLite rejouant vos SQL — votre capture reproduite, puis → la bande paroisse passe devant l'Astuce. OK.pid=3py_compile
À faire : remplacez (les deux plateformes), poussez, reboot, ré-attribuez le sous-domaine, puis ouvrez le lien de l'équipe avec &debug=1 — la nouvelle ligne nomme tout.views/view_espace_membre.py

Fichiers : view_espace_membre.py · README.md

Generated files
2
Fichier
view_espace_membre.cpython-312
· pyc
Python
view_espace_membre
· py
Je crois avoir cerné la raison de «🔗Ce lien n'est pas un lien personnel valide (MatLoc inconnu ou membre inactif).
💡L'Espace de Prière public reste ouvert ci-dessous. Pour retrouver VOTRE espace : ouvrez le lien personnel reçu par WhatsApp (il contient « matloc= »), ou demandez-le à votre responsable d'équipe. »

Les liens et QR Code ne sont pas les bonnes adresses ---> https://gestionnaireeqros-4s9fbumnsa6wmyy6dw4rft.streamlit.app/ au lieu de https://gestionnaireeqros-fwapsfvphtmqjgumienb6a.streamlit.app/
Je ne sais comment et pourquoi l'atelier a recopié à l'identique le main. 

Thought Process
Découverte capitale — vos deux captures le prouvent : le QR d'accueil et le QR personnel (matloc=GBA-6G7YJ) portent tous deux le sous-domaine . J'investigue d'où l'application tire cette adresse quand elle fabrique ses liens et QR :4s9fbumnsa6wmyy6dw4rft

TROUVÉ. L'adresse est gravée en dur dans ligne 24 : . C'est bien « recopié à l'identique » — tout déploiement, même neuf, tamponne l'ancienne adresse sur tous ses liens et QR. Je cartographie tous les usages :services.pyURL_ESPACE_SPIRITUEL = "https://gestionnaireeqros-4s9fbumnsa6wmyy6dw4rft.streamlit.app"

Le serpent est dans l'œuf : une constante gravée. Je vérifie l'entête de (imports, contexte de la constante) et la version Streamlit :services.py

Le rituel v7.18.3 (ligne 8-9 du requirements.txt) le documentait déjà : « ré-attribuer le sous-domaine… elle est réclamable ». Tout se tient. Je vérifie que le livré en v7.21.2 hérite bien de la constante via services :components.py

Le plan est clair. Je construis le patch v7.21.4 — « L'adresse n'est plus une gravure » :

Maintenant le harnais de preuve — il rejoue le bloc livré sous les trois configurations de secrets et reproduit l'URL exacte de vos captures :

Harnais parfait — il reproduit à l'identique l'URL du QR personnel de votre capture (02:31). Vérification finale du diff :

Diffs chirurgicaux confirmés. J'écris le README de livraison :

Le « TODO » est un commentaire historique de votre code v7.20.0 (hachage pbkdf2 futur, ligne 70) — je n'y touche pas, le diff doit rester chirurgical. Vérification finale ajustée :

C'est l'exemple de format du diagnostic v7.21.1 — légitime et préexistant. Dernier passage :« GBA-XXXXX »

Votre diagnostic est juste — et j’ai trouvé le « pourquoi ». L’adresse vit gravée dans le code : , ligne 24 — . Personne à l’atelier n’a recopié quoi que ce soit : cette constante est la source unique de tous les liens et QR (22 références dans 5 fichiers — liens WhatsApp , QR personnels, QR communautaire, liens signés , reçus, liens magiques). Elle est identique sur les deux branches : chaque déploiement, quel qu’il soit, tamponne donc . Toute la chaîne se referme : GBA-ECRAE, GBA-6G7YJ (votre QR de 02:31, reproduit à l’identique par le harnais), « pas de changement malgré v7.21.1 », les deux plateformes aux secrets différents.services.pyURL_ESPACE_SPIRITUEL = "https://gestionnaireeqros-4s9fbumnsa6wmyy6dw4rft.streamlit.app"matloc=?p=4s9f…

La règle d’or : on ne réimprime pas un QR — on déplace la maison à l’adresse qu’il porte.

Remède A (recommandé, ~5 min, zéro réimpression) : dans Streamlit Cloud, renommez d’abord le sous-domaine de l’app ancienne (ex. ), puis l’app bonne (celle qui a les membres et les patches) réclame dans Settings — c’est votre rituel v7.18.3 (« l’URL est réclamable », déjà écrit dans votre requirements.txt). Testez ensuite vos deux QR des captures.gestionnaireeqros-anciengestionnaireeqros-4s9fbumnsa6wmyy6dw4rft
Remède B : garder comme adresse officielle → patch ci-dessous + clé dans ses secrets, puis régénérer chaque QR et renvoyer chaque lien déjà partis.fwap…URL_PUBLIQUE
Le patch v7.21.4 — « L’adresse n’est plus une gravure » : la constante lit désormais la clé des secrets du déploiement (repli historique inchangé — rien à faire après le remède A). La prochaine adresse, c’est une clé dans des secrets, plus une chasse aux gravures.URL_PUBLIQUE

Fichiers : services.py · view_espace_membre.py · README.md

Fichiers générés
4
Fichier
view_espace_membre.cpython-312
· PYC
Fichier
services.cpython-312
· PYC
Python
view_espace_membre
· py
Python
Services
· py
La règle d’or : on ne réimprime pas un QR — on déplace la maison à l’adresse qu’il porte.

Remède A (recommandé, ~5 min, zéro réimpression) : dans Streamlit Cloud, renommez d’abord le sous-domaine de l’app ancienne (ex. ), puis l’app bonne (celle qui a les membres et les patches) réclame dans Settings — c’est votre rituel v7.18.3 (« l’URL est réclamable », déjà écrit dans votre requirements.txt). Testez ensuite vos deux QR des captures.gestionnaireeqros-anciengestionnaireeqros-4s9fbumnsa6wmyy6dw4rft
Remède B : garder comme adresse officielle → patch ci-dessous + clé dans ses secrets, puis régénérer chaque QR et renvoyer chaque lien déjà partis.fwap…URL_PUBLIQUE

En toute honnêteté, je ne pige rien dans les remèdes proposées.


Connecter IM

GLM-5.3-Flash
Max
Patch v7.21.4 — « L’adresse n’est plus une gravure »
Fichiers livrés :

services.py (remplace intégralement le vôtre) — le correctif de fond ;
views/view_espace_membre.py — identique à la v7.21.3, seul le marqueur
passe à v7.21.4 (bandeau d’accueil ; ou changez la seule ligne en chez vous)._VERSION_APPLI = "v7.21.3""v7.21.4"
Base : votre v7.21.2/v7.21.3 · Cible : v7.21.4

Votre diagnostic est juste : les QR portent alors que la maison vit sur.
Ce patch explique le « comment et pourquoi », referme toute la chaîne des
mystères, et fait en sorte que ça ne puisse plus se reproduire.https://gestionnaireeqros-4s9fbumnsa6wmyy6dw4rft.streamlit.app/https://gestionnaireeqros-fwapsfvphtmqjgumienb6a.streamlit.app/

1. Pourquoi l’atelier « a recopié à l’identique » — personne n’a recopié
L’adresse vit gravée dans le code, services.py ligne 24 :

python
URL_ESPACE_SPIRITUEL = "https://gestionnaireeqros-4s9fbumnsa6wmyy6dw4rft.streamlit.app"  # SANS "/" final
C’est la source unique de tous les liens et QR de l’application — 22
références réparties dans cinq fichiers : les liens WhatsApp des membres
(), les QR personnels et le QR communautaire, les liens signés
des paroisses (), les liens magiques () et les reçus ().matloc=?p=?e=?recu=

Comme la gravure est identique sur les deux branches (main et gestapp),
l’atelier n’a rien copié à la main : il a simplement utilisé l’application,
et l’application a tamponné l’adresse qu’elle porte dans son code — sur
n’importe quel déploiement, depuis n’importe quelle branche. Et le
sous-domaine de la nouvelle app () est un suffixe donné par Streamlit
au redéploiement : votre rituel v7.18.3 existe précisément pour ça —
« ré-attribuer le sous-domaine (l’URL change sinon ; elle est
réclamable) ». Cette fois il n’a pas (ou pas sur la bonne app) été appliqué.fwap…

2. La chaîne des mystères se referme
Observation du fil
Explication avec la gravure
?espace=1&matloc=GBA-ECRAE → page communautaire	le lien ouvre 4s9f..., une autre maison (autre base Turso, via SES secrets) : le membre n’y existe pas → porte refusée → espace public
« Pas de changement malgré le patch v7.21.1 »	les patches étaient posés sur l’app que les QR n’ouvrent pas
Deux plateformes différentes (« 🔑 Mot de passe oublié ? » sur l’une)	deux applications Streamlit Cloud, chacune avec ses secrets ( présent sur l’une)RESET_TOKEN
Vos captures de 02:27 et 02:33	le QR personnel () et le QR d’accueil portent tous deux la gravure 4s9f...matloc=GBA-6G7YJ

3. Les deux remèdes — et celui qu’il faut choisir
Règle d’or : on ne réimprime pas un QR — on déplace la maison à l’adresse
Qu’il porte. Un QR n’est qu’une adresse imprimée : c’est l’app qui se
trouve derrière qui décide de tout.

Remède A — la ré-attribution (RECOMMANDÉ)
Remède B — la nouvelle adresse
Principe	l’app bonne (celle qui a les membres et les patches) réclame l’adresse imprimée 4s9f…	l’adresse officielle devient fwap…
QR et liens déjà imprimés / envoyés	✅ deviennent vrais sans rien refaire	❌ tous faux → régénérer chaque QR, réimprimer, renvoyer chaque lien personnel
Code à poser	aucun	le patch v7.21.4 + une clé dans les secrets
Secrets à toucher	aucun	URL_PUBLIQUE = "https://gestionnaireeqros-fwapsfvphtmqjgumienb6a.streamlit.app" sur l’application bonne
Après l’opération	le repli historique redevient LA VÉRITÉ — aucune clé requise	le repli ne suffit plus, la clé est obligatoire

Remède A — pas à pas (Streamlit Cloud, ~5 minutes)
L'app ancienne (celle qui sert aujourd'hui ) : Manage app →
⚙️ Settings → champ sous-domaine → posez-lui un autre nom libre (ex.
) → Save. On renomme, on ne supprime PAS —
tant que l'autre n'a pas réclamé l'adresse, une suppression la tuerait
pour tout le monde.4s9f…gestionnaireeqros-ancien
L'app bonne () : Manage app → ⚙️ Settings → champ sous-domaine
→ saisissez → Save.fwap…gestionnaireeqros-4s9fbumnsa6wmyy6dw4rft
Attendez une à deux minutes (propagation), puis testez avec vos deux
QR des captures :
QR accueil → doit ouvrir « Bienvenue dans votre Espace communautaire » ;
QR → doit ouvrir l'espace nominatif du membre (la porte
v7.21.1) — et non « MatLoc inconnu ».GBA-6G7YJ
Vérifiez aussi un lien d'équipe : « 💬 Messages WhatsApp - Équipe x →
📿 Espace de prière » → le lien porte et il s'ouvre.?espace=1&p=…
Remède B — pas à pas
Posez le patch v7.21.4 (§4) sur la branche de l'app bonne ;
Dans ses secrets, ajoutez = l'adresse URL_PUBLIQUEfwap… ;
Reboot, puis régénérez chaque QR imprimé (accueil, communautaire,
personnels) et renvoyez chaque lien personnel déjà parti par
WhatsApp — tout ce qui est imprimé dit encore .4s9f…
4. Le correctif de fond livré — pour que ça ne revienne plus
Fichier
Changement
services.py	la constante n'est plus une gravure : la clé URL_PUBLIQUE des secrets du déploiement gagne si elle existe, sinon la valeur historique sert de repli (comportement inchangé, rien à faire après le remède A) ; le « / » final éventuel est retiré ; les 22 références des cinq fichiers héritent d'un coup
views/view_espace_membre.py	marqueur v7.21.4

python -m py_compile : OK. Preuve comportementale (harnais rejouant le
bloc livré sous chaque configuration de secrets) :

text
① sans clé URL_PUBLIQUE            → 4s9f… (repli historique, l'état d'aujourd'hui)
② URL_PUBLIQUE = fwap…             → fwap… (chaque maison tamponne la sienne)
③ « / » final traînant             → retiré ; secrets absents → repli tient
④ QR personnel de votre capture    → …/?espace=1&matloc=GBA-6G7YJ reproduit à l'identique
⑤ après ré-attribution (remède A)  → 4s9f… redevient la vérité, sans aucun secret
5. Installation et vérification
Faites le remède A (§3) — c'est lui qui rend tout ce qui existe déjà.
Remplacez et sur la branche
de l'app bonne (les deux plateformes seulement si vous les gardez toutes
deux en service). Poussez, reboot, vérifiez le bandeau v7.21.4.services.pyviews/view_espace_membre.py
Aucune clé de secret n'est nécessaire après le remède A. Une seule règle
pour l'avenir : si l'app est un jour redéployée ailleurs, réclamez le
sous-domaine (rituel v7.18.3) ou posez — plus jamais de
QR « à l'identique ».URL_PUBLIQUE
6. Notes comportementales
L'ancienne app (renommée) garde sa gravure : si on l'utilise encore
pour générer des liens ou des QR, ils pointeront vers la bonne app.
Ne génère plus rien depuis elle ; après vérification, remettez-la au
sommeil (ou supprimez-la — là, la suppression est un retrait définitif,
pas un redémarrage).
Chaque déploiement lit la base de SES secrets et, avec v7.21.4,
peut désormais tamponner l'adresse de SES secrets aussi : base et
adresse voyagent ensemble.
Les QR déjà distribués ne sont ni faux ni à réimprimer après le remède A :
ils disent l'adresse, et c'est l'app derrière l'adresse qui a changé.
