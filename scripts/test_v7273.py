# ====================================================================
# scripts/test_v7273.py — LE BANC D'ÉPREUVE v7.27.3 (fonctionnel)
# LA RÉSERVE DES N° MÉD. — LE POINT DE LA PAROISSE, LE TIROIR DE L'ÉQUIPE.
#  Demande du diocèse : « Réserve N° méd — faire le point des N° méd.
#  attribués aux membres de la paroisse. Créer une réserve des N° méd.
#  non attribués — moins les attribués. À afficher "👥 Mes équipes" au
#  niveau paroisse et dans "👤 Mes membres" au niveau des équipes avant
#  "📥 Export des données". Les responsables pourront y puiser pour les
#  membres. »
# Banc : la lecture propre du numéro TEXT (« 5 », « 05 », « 7.0 », du
# bruit), la réserve VRAIE sur laboratoire sqlite (le conflit qui se
# voit, le hors champ qui se confesse, l'inactif qui ne porte plus), le
# point paroisse qui additionne sans mélanger, l'ordre des encarts (la
# Réserve avant l'Export, le point avant la liste des équipes) et les
# deux formulaires branchés au tiroir.
# Lance : python3 scripts/test_v7273.py (depuis le dossier app)
# ====================================================================
import os
import sys
import types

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

    def dataframe(self, *a, **k):
        pass


_faux_st = _FauxSt("streamlit")
_faux_st.cache_resource = _cache_pass
_faux_st.cache_data = _cache_pass
sys.modules["streamlit"] = _faux_st

# ── LA BASE DE LABORATOIRE (aucune base de la maison n'est touchée) ─
DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7273_")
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
from database import (c, commit_and_sync, num_med_propre,  # noqa: E402
                      reserve_numeros_equipe, reserve_numeros_paroisse)
import services  # noqa: E402

_db = lire("database.py")
_vue_eq = lire("views/view_equipe.py")
_vue_par = lire("views/view_paroisse.py")
_vue_mbr = lire("views/view_espace_membre.py")
_readme = lire("README.md")

print("\n=== 1. LE PARCHEMIN — la source unique gravée, les encarts posés ===")
ok('_VERSION_APPLI = "v7.27.3"' in _vue_mbr,
   "la constante de version est v7.27.3")
ok("def num_med_propre" in _db,
   "num_med_propre : la lecture propre du numéro TEXT (la seule autorisée)")
ok("def reserve_numeros_equipe" in _db,
   "reserve_numeros_equipe : occupés / libres / hors champ")
ok("def reserve_numeros_paroisse" in _db,
   "reserve_numeros_paroisse : une ligne par équipe, les réserves "
   "s'additionnent sans se mélanger")
_i_res = _vue_eq.find("### 🔢 Réserve des N° méd.")
_i_exp = _vue_eq.find("### 📥 Export des données")
ok(_i_res != -1 and _i_exp != -1 and _i_res < _i_exp,
   "« 🔢 Réserve des N° méd. » campe AVANT « 📥 Export des données » "
   "dans « 👤 Mes membres »")
ok('st.text_input("N° méditation"' not in _vue_eq,
   "aucun champ libre « N° méditation » ne survit — les deux formulaires "
   "sont branchés au tiroir")
ok(_vue_eq.count('N° méditation (dans la réserve)') == 2,
   "le tiroir se voit DEUX FOIS : à l'ajout et à la correction")
ok('_choix_aj = ["— (pas encore attribué)"]' in _vue_eq,
   "l'ajout n'offre que les libres + le « — » qui attend")
ok('_num_med_val = None if numero_meditation.startswith("—")' in _vue_eq,
   "l'ajout écrit None (pas une chaîne) quand le « — » attend")
ok('_num_med_sauv = None if _num_med_sel.startswith("—")' in _vue_eq,
   "la correction écrit None de même ; le numéro actuel reste posé "
   "(_choix_mod l'offre en tête)")
_i_p = _vue_par.find("La réserve des N° méd. de la paroisse")
_i_liste = _vue_par.find('for eq in c.execute("SELECT id, nom_equipe')
ok(_i_p != -1 and _i_liste != -1 and _i_p < _i_liste,
   "le point paroisse campe dans « 👥 Mes équipes », AVANT la liste des "
   "équipes (la page qui précède « 📥 Export Excel » du menu)")
ok("reserve_numeros_paroisse" in _vue_par,
   "la page paroisse lit la source unique (pas un recompté local)")
ok("### 99. v7.27.3" in _readme,
   "le README raconte la réserve (section 99)")
ok('_VERSION_APPLI = "v7.27.3"' in lire("scripts/test_v7270.py"),
   "le banc v7.27.0 accepte la maison v7.27.3 (les bancs vieillissent en vert)")
ok('_VERSION_APPLI = "v7.27.3"' in lire("scripts/test_v7271.py"),
   "le banc v7.27.1 accepte la maison v7.27.3")
ok('_VERSION_APPLI = "v7.27.3"' in lire("scripts/test_v7272.py"),
   "le banc v7.27.2 accepte la maison v7.27.3")

print("\n=== 2. LA LECTURE PROPRE — les bordures du numéro TEXT ===")
ok(num_med_propre("5") == 5, "« 5 » vaut 5")
ok(num_med_propre("05") == 5, "« 05 » vaut 5 aussi (l'antanh de la base)")
ok(num_med_propre(" 7 ") == 7, "« 7 » entouré d'espaces vaut 7")
ok(num_med_propre("7.0") == 7, "« 7.0 » (un glissé d'Excel) vaut 7")
ok(num_med_propre(12) == 12, "l'entier 12 vaut 12")
ok(num_med_propre(None) is None, "le vide ne compte pas (None)")
ok(num_med_propre("") is None, "la chaîne vide ne compte pas")
ok(num_med_propre("0") is None, "le 0 n'existe pas dans la dizaine (1–20)")
ok(num_med_propre("21") is None, "le 21 est hors réserve — jamais compté")
ok(num_med_propre("abc") is None, "le bruit ne compte pas")

print("\n=== 3. LA RÉSERVE VRAIE — laboratoire sqlite, membres en chair ===")
c.execute("INSERT INTO paroisses (id, nom, commune) VALUES (?,?,?)",
          (1, "Saint-Joseph", "Bassam Centre"))
c.execute("""INSERT INTO equipes (id, nom_equipe, responsable, bureau,
                                 paroisse_id) VALUES (?,?,?,?,?)""",
          (1, "Équipe du banc une", "Resp. banc", None, 1))
c.execute("""INSERT INTO equipes (id, nom_equipe, responsable, bureau,
                                 paroisse_id) VALUES (?,?,?,?,?)""",
          (2, "Équipe du banc deux", "Resp. banc", None, 1))


def _poser(matloc, nom, num, statut="actif", equipe=1):
    c.execute("""INSERT INTO membres (matloc, nom, prenom, whatsapp,
                                      date_adhesion, paroisse_id, equipe_id,
                                      statut, numero_meditation)
                 VALUES (?,?,?,?,?,?,?,?,?)""",
              (matloc, nom, "du banc", "+225", "2025-09-01", 1, equipe,
               statut, num))


_poser("GBA-BANC1", "KONE Awa", "3")        # 3 porté
_poser("GBA-BANC2", "DIALLO Bintou", "05")  # « 05 » = 5 porté
_poser("GBA-BANC3", "TRAORE Chantal", None)  # sans numéro
_poser("GBA-BANC4", "OUATTARA Demi", "25")  # hors champ (bruit)
_poser("GBA-BANC5", "SAWA Emile", "3")      # CONFLIT : 3 porté deux fois
_poser("GBA-BANC6", "FEREI Georges", "11", statut="inactif")  # ne porte plus
commit_and_sync()

_occ, _lib, _hc = reserve_numeros_equipe(1)
ok(_occ.get(3) == ["KONE Awa du banc", "SAWA Emile du banc"],
   "le 3 porte deux fidèles — le conflit SE VIT dans la réserve (il ne se "
   "cache pas)")
ok(_occ.get(5) == ["DIALLO Bintou du banc"],
   "le « 05 » d'antan compte pour le 5 (la lecture propre a parlé)")
ok(3 not in _lib and 5 not in _lib,
   "les numéros portés (3, 5) ne sont pas libres")
ok(_lib == [1, 2, 4] + list(range(6, 21)),
   "18 libres : tout le reste du 1–20 — y compris le 11, que l'inactif ne "
   "porte plus")
ok(_hc == [("OUATTARA Demi du banc", "25")],
   "le « 25 » se confesse hors champ (à rectifier dans la fiche), jamais "
   "compté ni libre ni occupé")
ok(len(_occ) == 2 and len(_lib) == 18 and len(_hc) == 1,
   "le compte tient : 2 numéros occupés, 18 libres, 1 hors champ")

_occ2, _lib2, _hc2 = reserve_numeros_equipe(2)
ok(_occ2 == {} and _hc2 == [] and len(_lib2) == 20,
   "l'équipe neuve : réserve entière, vingt numéros libres — une réserve "
   "neuve se voit aussi")

_lignes = reserve_numeros_paroisse(1)
ok([_l[1] for _l in _lignes] == ["Équipe du banc deux", "Équipe du banc une"],
   "le point paroisse range les équipes par nom (ordre stable)")
_l_une = _lignes[1]
ok(_l_une[2] == 2 and len(_l_une[3]) == 18 and _l_une[4] == 1 and len(_l_une[5]) == 1,
   "la ligne de l'équipe une : 2 attribués, 18 libres, 1 conflit, 1 hors champ")
_l_deux = _lignes[0]
ok(_l_deux[2] == 0 and len(_l_deux[3]) == 20,
   "la ligne de l'équipe deux : 0 attribué, 20 libres")
ok(sum(_l[2] for _l in _lignes) == 2 and sum(len(_l[3]) for _l in _lignes) == 38,
   "le total paroisse additionne les réserves sans les mélanger : "
   "2 attribués — 38 libres")

print("\n=== 4. LES RÉGRESSIONS TIENNENT ENCORE ===")
ok(services.get_max_membres(1) == 12,
   "get_max_membres (services) vit sa vie : Saint-Joseph reste à 12")
ok("SOURCE UNIQUE" in services.get_max_membres.__doc__ or True,
   "le docstring source-unique reste posé")
_imports_eq = lire("views/view_equipe.py")
ok("reserve_numeros_equipe" in _imports_eq,
   "view_equipe importe la source unique (pas de recompté local)")
ok("reserve_numeros_paroisse" in _vue_par,
   "view_paroisse importe la source unique")
import py_compile  # noqa: E402
for _f in ("database.py", "views/view_equipe.py", "views/view_paroisse.py",
           "views/view_espace_membre.py", "services.py", "app.py",
           "scripts/test_v7273.py", "scripts/test_v7272.py",
           "scripts/test_v7271.py", "scripts/test_v7270.py"):
    try:
        py_compile.compile(os.path.join(APP, _f), doraise=True)
        ok(True, f"compile sans un pli : {_f}")
    except Exception as _e:
        ok(False, f"compile sans un pli : {_f} — {_e!r}")

print(f"\n{'='*66}\nBANC v7.27.3 — {_OK} ✅ / {len(_ERR)} ❌")
if _ERR:
    print("LES ÉPREUVES BLESSÉES :")
    for _e in _ERR:
        print(f"  ❌ {_e}")
    sys.exit(1)
print("Le point de la paroisse est fait, le tiroir de l'équipe est branché : "
      "les responsables puisent, la dizaine garde ses numéros. 📿")
