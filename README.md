# Patch v7.21.4 — « L'adresse n'est plus une gravure »

**Fichiers livrés :**
- `services.py` (remplace intégralement le vôtre) — le correctif de fond ;
- `views/view_espace_membre.py` — identique à la v7.21.3, seul le marqueur
  passe à **v7.21.4** (bandeau d'accueil ; ou changez la seule ligne
  `_VERSION_APPLI = "v7.21.3"` en `"v7.21.4"` chez vous).

**Base : votre v7.21.2/v7.21.3 · Cible : v7.21.4**

Votre diagnostic est juste : les QR portent
`https://gestionnaireeqros-4s9fbumnsa6wmyy6dw4rft.streamlit.app/`
alors que la maison vit sur
`https://gestionnaireeqros-fwapsfvphtmqjgumienb6a.streamlit.app/`.
Ce patch explique le « comment et pourquoi », referme toute la chaîne des
mystères, et fait en sorte que ça ne puisse plus se reproduire.

---

## 1. Pourquoi l'atelier « a recopié à l'identique » — personne n'a recopié

L'adresse vit **gravée dans le code**, services.py ligne 24 :

```python
URL_ESPACE_SPIRITUEL = "https://gestionnaireeqros-4s9fbumnsa6wmyy6dw4rft.streamlit.app"  # SANS "/" final
```

C'est la source unique de **tous** les liens et QR de l'application — 22
références réparties dans cinq fichiers : les liens WhatsApp des membres
(`matloc=`), les QR personnels et le QR communautaire, les liens signés
des paroisses (`?p=`), les liens magiques (`?e=`) et les reçus (`?recu=`).

Comme la gravure est **identique sur les deux branches** (main et gestapp),
l'atelier n'a rien copié à la main : il a simplement utilisé l'application,
et l'application a tamponné l'adresse qu'elle porte dans son code — sur
n'importe quel déploiement, depuis n'importe quelle branche. Et le
sous-domaine de la nouvelle app (`fwap…`) est un suffixe donné par Streamlit
au redéploiement : votre rituel **v7.18.3** existe précisément pour ça —
« ré-attribuer le sous-domaine (l'URL change sinon ; **elle est
réclamable**) ». Cette fois il n'a pas (ou pas sur la bonne app) été appliqué.

## 2. La chaîne des mystères se referme

| Observation du fil | Explication avec la gravure |
|---|---|
| `?espace=1&matloc=GBA-ECRAE` → page communautaire | le lien ouvre **4s9f…**, une autre maison (autre base Turso, via SES secrets) : le membre n'y existe pas → porte refusée → espace public |
| « Pas de changement malgré le patch v7.21.1 » | les patches étaient posés sur l'app que les QR **n'ouvrent pas** |
| Deux plateformes différentes (« 🔑 Mot de passe oublié ? » sur l'une) | deux apps Streamlit Cloud, chacune avec **ses** secrets (`RESET_TOKEN` présent sur l'une) |
| Vos captures de 02:27 et 02:33 | le QR **personnel** (`matloc=GBA-6G7YJ`) et le QR **d'accueil** portent tous deux la gravure 4s9f… |

## 3. Les deux remèdes — et celui qu'il faut choisir

**Règle d'or : on ne réimprime pas un QR — on déplace la maison à l'adresse
qu'il porte.** Un QR n'est qu'une adresse imprimée : c'est l'app qui se
trouve derrière qui décide de tout.

| | **Remède A — la ré-attribution** (RECOMMANDÉ) | **Remède B — la nouvelle adresse** |
|---|---|---|
| Principe | l'app **bonne** (celle qui a les membres et les patches) **réclame** l'adresse imprimée `4s9f…` | l'adresse officielle devient `fwap…` |
| QR et liens déjà imprimés / envoyés | ✅ deviennent vrais **sans rien refaire** | ❌ tous faux → régénérer chaque QR, réimprimer, renvoyer chaque lien personnel |
| Code à poser | aucun | le patch v7.21.4 + une clé dans les secrets |
| Secrets à toucher | aucun | `URL_PUBLIQUE = "https://gestionnaireeqros-fwapsfvphtmqjgumienb6a.streamlit.app"` sur l'app bonne |
| Après l'opération | le repli historique redevient LA VÉRITÉ — aucune clé requise | le repli ne suffit plus, la clé est obligatoire |

### Remède A — pas à pas (Streamlit Cloud, ~5 minutes)

1. **L'app ancienne** (celle qui sert aujourd'hui `4s9f…`) : Manage app →
   ⚙️ Settings → champ sous-domaine → posez-lui un autre nom libre (ex.
   `gestionnaireeqros-ancien`) → Save. **On renomme, on ne supprime PAS** —
   tant que l'autre n'a pas réclamé l'adresse, une suppression la tuerait
   pour tout le monde.
2. **L'app bonne** (`fwap…`) : Manage app → ⚙️ Settings → champ sous-domaine
   → saisissez `gestionnaireeqros-4s9fbumnsa6wmyy6dw4rft` → Save.
3. Attendez une à deux minutes (propagation), puis testez avec **vos deux
   QR des captures** :
   - QR accueil → doit ouvrir « Bienvenue dans votre Espace communautaire » ;
   - QR `GBA-6G7YJ` → doit ouvrir l'espace **nominatif** du membre (la porte
     v7.21.1) — et non « MatLoc inconnu ».
4. Vérifiez aussi un lien d'équipe : « 💬 Messages WhatsApp - Équipe x →
   📿 Espace de prière » → le lien porte `?espace=1&p=…` et il s'ouvre.

### Remède B — pas à pas

1. Posez le patch v7.21.4 (§4) sur la branche de l'app bonne ;
2. Dans **ses** secrets, ajoutez `URL_PUBLIQUE` = l'adresse `fwap…` ;
3. Reboot, puis **régénérez chaque QR imprimé** (accueil, communautaire,
   personnels) et **renvoyez chaque lien personnel** déjà parti par
   WhatsApp — tout ce qui est imprimé dit encore `4s9f…`.

## 4. Le correctif de fond livré — pour que ça ne revienne plus

| Fichier | Changement |
|---|---|
| `services.py` | la constante n'est plus une gravure : la clé **`URL_PUBLIQUE`** des secrets du déploiement gagne si elle existe, sinon la valeur historique sert de repli (comportement inchangé, rien à faire après le remède A) ; le « / » final éventuel est retiré ; les 22 références des cinq fichiers héritent d'un coup |
| `views/view_espace_membre.py` | marqueur **v7.21.4** |

`python -m py_compile` : OK. Preuve comportementale (harnais rejouant le
bloc livré sous chaque configuration de secrets) :

```
① sans clé URL_PUBLIQUE            → 4s9f… (repli historique, l'état d'aujourd'hui)
② URL_PUBLIQUE = fwap…             → fwap… (chaque maison tamponne la sienne)
③ « / » final traînant             → retiré ; secrets absents → repli tient
④ QR personnel de votre capture    → …/?espace=1&matloc=GBA-6G7YJ reproduit à l'identique
⑤ après ré-attribution (remède A)  → 4s9f… redevient la vérité, sans aucun secret
```

## 5. Installation et vérification

1. Faites le **remède A** (§3) — c'est lui qui rend tout ce qui existe déjà.
2. Remplacez `services.py` et `views/view_espace_membre.py` sur la branche
   de l'app bonne (les deux plateformes seulement si vous les gardez toutes
   deux en service). Poussez, **reboot**, vérifiez le bandeau **v7.21.4**.
3. Aucune clé de secret n'est nécessaire après le remède A. Une seule règle
   pour l'avenir : si l'app est un jour redéployée ailleurs, **réclamez le
   sous-domaine** (rituel v7.18.3) ou posez `URL_PUBLIQUE` — plus jamais de
   QR « à l'identique ».

## 6. Notes comportementales

- **L'ancienne app (renommée) garde sa gravure** : si on l'utilise encore
  pour générer des liens ou des QR, ils pointeront vers la bonne app.
  Ne génère plus rien depuis elle ; après vérification, remettez-la au
  sommeil (ou supprimez-la — là, la suppression est un retrait définitif,
  pas un redémarrage).
- Chaque déploiement lit **la base de SES secrets** et, avec v7.21.4,
  peut désormais tamponner **l'adresse de SES secrets** aussi : base et
  adresse voyagent ensemble.
- Les QR déjà distribués ne sont ni faux ni à réimprimer après le remède A :
  ils disent l'adresse, et c'est l'app derrière l'adresse qui a changé.

