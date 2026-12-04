# Réparation d'urgence — `database.py` écrasé par le contenu de `services.py`

**Fichier livré :** `database.py` — la copie certifiée conforme de celui de vos
branches depuis la v7.19 (identique au `v7.19.0.zip`, au `v7.20.0.zip` et à la
copie locale ; empreinte md5 `f65cdc1cea79ce2ef9c3a37daeea84eb`). Les patches
v7.20, v7.21.x et v7.21.4 n'ont **jamais** touché `database.py` : celui-ci est
donc exactement celui que votre branche avait avant l'accident.

**Vérifié :** `python -m py_compile` OK · 7 317 lignes · commence par
`import sqlite3` · ne contient aucune ligne « import database ».

---

## Symptôme (votre log Streamlit, en boucle)

```
ImportError: cannot import name 'c' from partially initialized module 'database'
(most likely due to a circular import)
(/mount/src/gestionnaire_eqros/database.py)
```

## Cause

En posant le patch v7.21.4, le contenu de `services.py` a été collé dans
**`database.py`** — le mauvais fichier. On le voit dans le traceback :
`database.py` ligne 17-18 contient `import database` / `from database import
c, commit_and_sync` — c'est la signature de `services.py`. Un fichier nommé
`database.py` qui contient « import database » **s'importe lui-même** :
Python refuse (« circular import ») et l'app redémarre en boucle.

**La base Turso et toutes vos données : intactes.** Seul un fichier de code
sur GitHub est touché — l'armoire n'a pas bougé, c'est la porte qui est
coincée.

## Réparation A — revenir en arrière dans l'historique GitHub (exacte, ~1 min)

1. Dans Streamlit Cloud : **Manage app** de l'app qui plante — le coin bas
   gauche montre le repo et **la branche** (ex. `gestionnaire_eqros / main`
   ou `/ gestapp`). C'est sur CETTE branche que se fait la réparation.
2. GitHub → repo `gestionnaire_eqros` → sélectionnez la branche → ouvrez
   `database.py` → bouton **History** (haut droite du fichier).
3. Cliquez le **dernier commit AVANT celui de l'accident** (celui où vous
   avez recollé le patch) → **View file** → tout copier (Ctrl+A, Ctrl+C).
4. Revenez sur la version actuelle de `database.py` → crayon ✏️ **Edit** →
   Ctrl+A → coller → **Commit changes**.

Streamlit redéploie tout seul ; le log doit redevenir calme en 1-2 minutes.

## Réparation B — recoller la copie certifiée (si l'historique est embrouillé)

GitHub → branche qui plante → `database.py` → crayon ✏️ → tout sélectionner,
tout effacer → coller **l'intégralité** du `database.py` livré ici →
**Commit changes**. Un seul fichier, tout d'un coup, pas de demi-mesure.

## Vérifications après réparation

1. Le log Streamlit ne montre plus de Traceback ; l'app s'ouvre normalement.
2. Première ligne de `database.py` = `import sqlite3` (jamais
   « import database »).
3. La note douce d'`app.py` ne s'affiche plus : les marqueurs
   `tableau_pointages_equipe` et `tableau_pointages_visiteurs` sont de
   retour (lignes 1552 et 1599 de la copie saine).
4. Reprenez ensuite la manœuvre des plaques (remède A) là où vous l'aviez
   laissée — cet accident n'a rien changé aux adresses.

## Règle pour l'avenir

Un patch dit toujours quel fichier il remplace : « services.py (remplace
intégralement le vôtre) » ne concerne **que** `services.py`. En cas de doute,
regardez la première ligne : `database.py` commence toujours par
`import sqlite3`, `services.py` par `import os`.
