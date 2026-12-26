# ====================================================================
# scripts/test_v7272.py — LE BANC D'ÉPREUVE v7.27.2 (fonctionnel)
# L'AUTOPSIE DE LA RÈGLE DU CLOUD, ET LES ACCENTS QUI ONT DEUX VISAGES.
#  Le mot du user : « Ceci ne fonctionnait pas … J'ai dû faire cette
#  modification ainsi » — la garde resserrée à la main :
#  elif "thérèse" in nom_paroisse or "therese" in nom_paroisse
#       and "Avila" in nom_paroisse and "Port-bouet" in commune:
#  L'autopsie du banc : ① « Avila » / « Port-bouet » à majuscules dans des
#  chaînes déjà rabotées en minuscules — des aiguilles mortes (le §97
#  revient) ; ② la priorité des opérateurs — Python entend
#  A or B and C and D comme A or (B and C and D) : « and » est servi avant
#  « or ». La garde ajoutée ne participe donc JAMAIS, et la règle du cloud
#  devient exactement la première moitié de la règle v7.27.1.
#  Le geste v7.27.2 : NFC avant de chercher (unicodedata.normalize) — les
#  accents ont deux visages (é collé, ou e + accent décomposé) et une
#  aiguille NFC ne rencontre jamais un foin décomposé. La règle tolérante
#  reste : dans la base réelle, le nom est « Sainte-Thérèse » (Petit
#  Paris) — une aiguille « avila » y serait morte, la règle serait
#  retombée à 12.
# Banc : sources au peigne fin + épreuve VRAIE de get_max_membres sur la
# base réelle recopiée (torture NFD comprise) dans un laboratoire sqlite +
# l'autopsie prouvée par batterie de vérité + régressions.
# Lance : python3 scripts/test_v7272.py (depuis le dossier app)
# ====================================================================
import os
import sys
import types
import unicodedata

# ── LE FAUX STREAMLIT ENREGISTREUR ─────────────────────────────────
_RENDU = []


class _SessionState(dict):
    def get(self, cle, defaut=None):
        return dict.get(self, cle, defaut)


_session = _SessionState()


def _cache_pass(fn=None, *args, **kwargs):
    if fn is None:
        def _deco(f):
            return f
        return _deco
    return fn


class _FauxSt(types.ModuleType):
    secrets = {}
    query_params = {}
    session_state = _session

    def markdown(self, texte, *a, **k):
        _RENDU.append(str(texte))

    def caption(self, *a, **k):
        pass

    def info(self, *a, **k):
        pass

    def success(self, *a, **k):
        pass

    def warning(self, *a, **k):
        pass

    def error(self, *a, **k):
        pass

    def write(self, *a, **k):
        pass


_faux_st = _FauxSt("streamlit")
_faux_st.cache_resource = _cache_pass
_faux_st.cache_data = _cache_pass
sys.modules["streamlit"] = _faux_st

# ── LA BASE DE LABORATOIRE (aucune base de la maison n'est touchée) ─
DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7272_")
os.chdir(DOSSIER)
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, APP)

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


# ── IMPORT (la base de laboratoire naît ici, par database) ──────────
import database  # noqa: E402
from database import c, commit_and_sync  # noqa: E402
import services  # noqa: E402

_services = lire("services.py")
_vue = lire("views/view_espace_membre.py")
_readme = lire("README.md")

print("\n=== 1. LE PARCHEMIN — la règle intacte, le durcissement NFC gravé ===")
ok('_VERSION_APPLI = "v7.27.5"' in _vue, "la constante de version est v7.27.5")
ok('elif "thérèse" in nom_paroisse or "therese" in nom_paroisse:' in _services,
   "la règle tolérante est intacte : « thérèse » ou « therese », écrite elif")
ok("unicodedata.normalize('NFC', str(res[0] or ''))" in _services,
   "le nom passe par NFC avant le lower() (les accents ont deux visages)")
ok("unicodedata.normalize('NFC', str(res[1] or ''))" in _services,
   "la commune passe par NFC avant le lower() aussi")
ok('"Avila" in nom_paroisse' not in _services,
   "aucune aiguille « Avila » à majuscules dans un nom raboté (le piège №97)")
ok('and "Port-bouet" in commune' not in _services,
   "aucune aiguille « Port-bouet » à majuscule dans une commune rabotée")
ok("(A or B) and C" in _services,
   "la leçon des parenthèses est gravée : (A or B) and C — sinon « and » "
   "mange le « or »")
_i = _services.find('elif "thérèse"')
ok(_i != -1 and unicodedata.is_normalized("NFC", _services[_i:_i + 20]),
   "l'aiguille « thérèse » du parchemin est NFC (un seul visage d'accent)")
ok('_VERSION_APPLI = "v7.27.5"' in lire("scripts/test_v7270.py"),
   "le banc v7.27.0 accepte la maison v7.27.4 (les bancs vieillissent en vert)")
ok('_VERSION_APPLI = "v7.27.5"' in lire("scripts/test_v7271.py"),
   "le banc v7.27.1 accepte la maison v7.27.4 (les bancs vieillissent en vert)")
ok("### 98. v7.27.2" in _readme, "le README raconte l'autopsie (section 98)")

print("\n=== 2. ÉPREUVE VRAIE — la base réelle recopiée, torture NFD comprise ===")
# les paroisses du banc : la base réelle d'abord (enquête v7.27.2, NFC),
# puis tous les mondes possibles du même nom
_paroisses = [
    (1, "Saint-Joseph", "Bassam Centre"),                    # la règle commune
    (2, "Notre-Dame de la Paix", "Moossou"),                 # la règle commune
    (3, "Sainte-Thérèse", "Petit Paris"),                    # LA base réelle (NFC)
    (4, "Ste Thérèse d'Avila", "Grand-Bassam"),              # le libellé du user
    (5, "Sainte Therese d'Avila", "Petit Paris"),            # sans accent, sans trait d'union
    (6, "Notre Dame de l'Assomption", "Koumassi"),           # l'exception d'origine (sans trait d'union)
    (7, "Sainte-The\u0301re\u0300se", "Petit Paris"),        # LA TORTURE NFD : accents décomposés
    (8, "Sainte Thérèse de l'Enfant Jésus", "Treichville"),  # la tolérance assumée (§97)
]
for pid, nom, commune in _paroisses:
    c.execute("INSERT INTO paroisses (id, nom, commune) VALUES (?,?,?)",
              (pid, nom, commune))
for pid in (1, 2, 3, 4, 5, 6, 7, 8):
    c.execute("""INSERT INTO equipes (id, nom_equipe, responsable, bureau,
                                     paroisse_id)
                 VALUES (?,?,?,?,?)""",
              (pid, f"Équipe du banc {pid}", "Resp. banc", None, pid))
commit_and_sync()

ok(not unicodedata.is_normalized("NFC", "Sainte-The\u0301re\u0300se"),
   "l'épreuve de torture est vraiment décomposée (NFD, pas NFC)")
ok(services.get_max_membres(1) == 12, "Saint-Joseph (Bassam Centre) reste à 12")
ok(services.get_max_membres(2) == 12, "Notre-Dame de la Paix (Moossou) reste à 12")
ok(services.get_max_membres(3) == 20,
   "« Sainte-Thérèse » (Petit Paris) — la base réelle — monte à 20")
ok(services.get_max_membres(4) == 20,
   "« Ste Thérèse d'Avila » (le libellé du user) monte à 20")
ok(services.get_max_membres(5) == 20,
   "« Sainte Therese d'Avila » (sans accent) monte à 20 aussi")
ok(services.get_max_membres(6) == 20,
   "« Notre Dame de l'Assomption » (Koumassi) garde ses 20 (régression v7.x — "
   "NB : la règle NDA cherche « notre dame » avec espace, sans trait d'union)")
ok(services.get_max_membres(7) == 20,
   "LA TORTURE NFD : « Sainte-Thérèse » aux accents décomposés monte à 20 — "
   "le durcissement NFC vit (avant v7.27.2, l'aiguille ne rencontrait jamais)")
ok(services.get_max_membres(8) == 20,
   "« Sainte Thérèse de l'Enfant Jésus » (Treichville) est reçue aussi — "
   "tolérance assumée (§97) ; à resserrer nom + commune le jour venu")
ok(services.get_max_membres(999999) == 12,
   "une équipe sans paroisse connue retombe à la règle commune (12)")

print("\n=== 3. L'AUTOPSIE — la règle du cloud, prouvée main levée ===")


def regle_cloud(nom, com):
    return ("thérèse" in nom or "therese" in nom and "Avila" in nom
            and "Port-bouet" in com)


ok(not ("Avila" in "ste thérèse d'avila"),
   "piège №1 : « Avila » à majuscule n'existe plus dans un nom raboté en minuscules")
ok(not ("Port-bouet" in "port-bouët") and not ("bouet" in "port-bouët"),
   "piège №1 bis : « Port-bouet » à majuscule, et même « bouet » tout en "
   "minuscules, ne rencontre pas « bouët » — le ë a son mot")
ok(not ("therese" in "ste therese d'avila" and "Avila" in "ste therese d'avila"
        and "Port-bouet" in "port-bouet"),
   "même quand « therese » matche, la chaîne « and » reste morte à cause des majuscules")
_essais = [
    ("ste thérèse d'avila", "port-bouët"),
    ("sainte-thérèse", "petit paris"),
    ("sainte therese d'avila", "port-bouet"),
    ("sainte-thérèse", "koumassi"),
    ("saint joseph", "bassam centre"),
    ("sainte thérèse de l'enfant jésus", "treichville"),
    ("ste therese", "grand-bassam"),
]
ok(all(regle_cloud(n, c) == ("thérèse" in n) for n, c in _essais),
   "priorité des opérateurs prouvée sur 7 mondes : la règle du cloud ≡ "
   "« thérèse » in nom — la garde Avila/Port-bouet ne participe JAMAIS")
ok(all(not regle_cloud(n, c) or ("thérèse" in n or "therese" in n)
       for n, c in _essais),
   "donc si la règle du cloud « marche » quelque part, la règle v7.27.1 "
   "matchait aussi — le blocage venait du fichier qui tournait, pas de la règle")
ok(not regle_cloud("ste therese", "grand-bassam") and ("therese" in "ste therese"),
   "la preuve par la perte : « ste therese » sans accent matchait v7.27.1, "
   "la garde morte l'éteint dans la règle du cloud")

print("\n=== 4. LES RÉGRESSIONS TIENNENT ENCORE ===")
ok('"notre dame" in nom_paroisse and "assomption" in nom_paroisse and "koumassi" in commune' in _services,
   "la règle NDA Koumassi garde sa triple garde (nom, dédicace, commune)")
ok("SOURCE UNIQUE" in _services,
   "get_max_membres reste la source unique (remplace les copies divergentes)")
ok("publier_soumission" in _services and "INSERT INTO galerie_plus" in _services,
   "la chaîne v7.27.0 (Galerie + au SAS) vit toujours dans services.py")
ok('ou « therese » sans' in _services,
   "la règle dit toujours sa tolérance (le mot du docstring v7.27.1 reste gravé)")
import py_compile  # noqa: E402
for _f in ("services.py", "views/view_espace_membre.py", "app.py",
           "database.py", "scripts/test_v7272.py", "scripts/test_v7271.py",
           "scripts/test_v7270.py"):
    try:
        py_compile.compile(os.path.join(APP, _f), doraise=True)
        ok(True, f"compile sans un pli : {_f}")
    except Exception as _e:
        ok(False, f"compile sans un pli : {_f} — {_e!r}")

print(f"\n{'='*66}\nBANC v7.27.2 — {_OK} ✅ / {len(_ERR)} ❌")
if _ERR:
    print("LES ÉPREUVES BLESSÉES :")
    for _e in _ERR:
        print(f"  ❌ {_e}")
    sys.exit(1)
print("La règle du cloud autopsiée, les accents mis d'accord, Sainte-Thérèse "
      "garde ses 20 places. Le banc ne juge pas les mains — il éclaire. 📿")
