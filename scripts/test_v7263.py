# ====================================================================
# scripts/test_v7263.py — LE BANC D'ÉPREUVE v7.26.3 (fonctionnel)
# LA RUBRIQUE « 🙏 VOS INTENTIONS À UNE ÉQUIPE » NE S'EFFACE PLUS —
#  le mot de la maison, capture à l'appui : « n'est toujours pas
#  disponible ». La cause vraie était SILENCIEUSE : un visiteur arrivé au
#  niveau DIOCÈSE (sans QR de paroisse — ni ?p=, ni paroisse_origine)
#  laissait pid=None et la carte se taisait (`if not pid: return`) — de
#  même pour une paroisse sans équipe.
#  Le geste v7.26.3 : ① paroisse du contexte d'abord (sans étiquette) ;
#  ② sinon TOUTES les équipes du diocèse, CHACUNE ÉTIQUETÉE DE SA PAROISSE
#  (« Équipe Jean-Paul II — Saint-Joseph ») au sélecteur, dans le titre du
#  choix et dans le message de succès ; ③ si la base ne compte aucune
#  équipe du tout, la carte reste à l'œil avec sa bannière et un mot
#  d'attente. L'intention part toujours chez l'équipe choisie.
# Banc : sources au peigne fin + LA VRAIE FONCTION appelée quatre fois sur
# une base sqlite de laboratoire (faux streamlit enregistreur) + les
# régressions v7.26.2 / v7.26.1 toujours vivantes.
# Lance : python3 scripts/test_v7263.py (depuis le dossier app)
# ====================================================================
import importlib.util
import os
import sys
import types

# ── LE FAUX STREAMLIT ENREGISTREUR ─────────────────────────────────
# Il note chaque markdown, chaque titre d'expander et chaque étiquette de
# radio — assez pour lire l'écran sans serveur ni navigateur.
_RENDER = []       # les appels st.markdown (texte)
_EXPANDEURS = []   # les titres d'expanseurs (dans l'ordre)
_RADIOS = []       # les étiquettes formatées de chaque st.radio


class _SessionState(dict):
    def get(self, cle, defaut=None):
        return dict.get(self, cle, defaut)

    def pop(self, cle, defaut=None):
        return dict.pop(self, cle, defaut) if cle in dict.keys(self) else defaut


_session = _SessionState()


def _cache_pass(fn=None, *args, **kwargs):
    if fn is None:
        def _deco(f):
            return f
        return _deco
    return fn


class _Expander:
    def __init__(self, titre, *a, **k):
        _EXPANDEURS.append(str(titre))

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class _Form:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class _FauxSt(types.ModuleType):
    secrets = {}
    query_params = {}
    session_state = _session

    def markdown(self, texte, *a, **k):
        _RENDER.append(str(texte))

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

    def expander(self, titre, *a, **k):
        return _Expander(titre)

    def form(self, *a, **k):
        return _Form()

    def radio(self, etiquette, options, index=0, format_func=None, **k):
        _etiq = [format_func(o) if format_func else str(o) for o in options]
        _RADIOS.append(_etiq)
        return index if isinstance(index, int) else 0

    def text_input(self, etiquette, value="", key=None, **k):
        return _session.get(key, "") if key else ""

    def number_input(self, etiquette, value=None, key=None, **k):
        return value

    def text_area(self, etiquette, value="", key=None, **k):
        return ""

    def checkbox(self, etiquette, key=None, **k):
        return False

    def form_submit_button(self, *a, **k):
        return False

    def button(self, *a, **k):
        return False

    def rerun(self):
        raise RuntimeError("rerun (interdit au banc)")

    def iframe(self, *a, **k):
        pass


_faux_st = _FauxSt("streamlit")
_faux_st.cache_resource = _cache_pass
_faux_st.cache_data = _cache_pass
sys.modules["streamlit"] = _faux_st

# ── LA BASE DE LABORATOIRE (aucune base de la maison n'est touchée) ─
DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7263_")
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


def semer():
    """Sème 3 paroisses et 4 équipes — la paroisse 3 n'a AUCUNE équipe."""
    c.execute("CREATE TABLE IF NOT EXISTS paroisses (id INTEGER PRIMARY KEY, nom TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS equipes (id INTEGER PRIMARY KEY, nom_equipe TEXT, paroisse_id INTEGER)")
    c.execute("DELETE FROM paroisses")
    c.execute("DELETE FROM equipes")
    for _id, _nom in [(1, "Saint-Joseph"), (2, "Notre-Dame de la Paix"), (3, "Sainte-Thérèse")]:
        c.execute("INSERT INTO paroisses (id, nom) VALUES (?, ?)", (_id, _nom))
    for _id, _nom, _p in [(1, "Équipe Jean-Paul II", 1), (2, "Équipe Mère Térésa", 1),
                          (3, "Équipe Saint Michel", 2), (4, "Équipe Sainte Bernadette", 2)]:
        c.execute("INSERT INTO equipes (id, nom_equipe, paroisse_id) VALUES (?, ?, ?)", (_id, _nom, _p))
    commit_and_sync()


def importer_vue():
    _spec = importlib.util.spec_from_file_location(
        "vue_v7263", os.path.join(APP, "views/view_espace_membre.py"))
    _vue = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_vue)
    return _vue


# ── IMPORT DE LA VUE (la base de laboratoire naît ici, par database) ─
import database  # noqa: E402
from database import c, commit_and_sync  # noqa: E402

_vue = lire("views/view_espace_membre.py")

print("\n=== 1. LES SOURCES AU PEIGNE FIN : PLUS AUCUN SILENCE ===")
import re as _re
ok(not _re.search(r"^\s*if not pid:\s*$",
                  _vue.split("def _render_intentions_equipes")[1].split("def _")[0],
                  _re.M),
   "la carte des intentions ne se tait plus quand pid est absent (garde retirée)")
ok("ORDER BY p.nom, e.nom_equipe" in _vue,
   "la liste diocésaine triée paroisse puis équipe existe")
ok("LEFT JOIN paroisses p" in _vue,
   "la requête joint les paroisses (l'étiquette a son nom)")
ok("def _etiquette_equipe" in _vue,
   "l'étiquette paroissiale (« Équipe — Paroisse ») est une fonction posée")
ok("_liste_diocese" in _vue,
   "le drapeau de liste diocésaine existe (étiquettes seulement hors contexte)")
ok("Aucune équipe n’est" in _vue and "la chaîne de prière vous attend" in _vue,
   "la base sans aucune équipe affiche la bannière + le mot d'attente")
ok('_VERSION_APPLI = "v7.27.3"' in _vue,
   "la constante de version est v7.27.3 (au moins v7.27.0 — les bancs "
   "vieillissent en vert)")
ok("v7.26.3 : LA RUBRIQUE « 🙏 VOS INTENTIONS À UNE ÉQUIPE » NE S'EFFACE PLUS" in _vue,
   "l'entête du fichier porte le journal de la version")

print("\n=== 2. LA VUE VIVANTE S'IMPORTE ===")
VUE = importer_vue()
ok(str(VUE._VERSION_APPLI).startswith("v7.27"),
   "la vue vivante lit la ligne v7.27 (au moins v7.27.0)")
ok(callable(VUE._render_intentions_equipes), "_render_intentions_equipes vit")

print("\n=== 3. ÉPREUVE A — VISITEUR AU NIVEAU DIOCÈSE (pid=None) : LA CARTE EST LÀ ===")
semer()
_RENDER.clear(); _EXPANDEURS.clear(); _RADIOS.clear(); _session.clear()
VUE._render_intentions_equipes(pid=None)
ok(any("🙏 Vos intentions à une équipe" in _m for _m in _RENDER),
   "la bannière dorée « 🙏 Vos intentions à une équipe » est rendue (plus de silence)")
ok(len(_RADIOS) == 1, "le sélecteur d'équipe est rendu")
if _RADIOS:
    _etiq = _RADIOS[0]
    ok(len(_etiq) == 4, f"les 4 équipes du diocèse sont proposées ({len(_etiq)}/4)")
    ok(all("—" in _e for _e in _etiq),
       "chaque équipe porte l'étiquette de SA paroisse")
    ok(any("Équipe Jean-Paul II — Saint-Joseph" in _e for _e in _etiq),
       "« Équipe Jean-Paul II — Saint-Joseph » est lisible au sélecteur")
    ok(any("Équipe Saint Michel — Notre-Dame de la Paix" in _e for _e in _etiq),
       "« Équipe Saint Michel — Notre-Dame de la Paix » est lisible au sélecteur")
ok(any("👥 Choix de l’équipe" in _e for _e in _EXPANDEURS),
   "l'expanseur « 👥 Choix de l’équipe » est rendu")

print("\n=== 4. ÉPREUVE B — ENTRÉE PAR QR PAROISSIAL (?p=1) : SES ÉQUIPES À ELLE ===")
_RENDER.clear(); _EXPANDEURS.clear(); _RADIOS.clear(); _session.clear()
VUE._render_intentions_equipes(pid=1)
ok(len(_RADIOS) == 1 and len(_RADIOS[0]) == 2,
   "la paroisse 1 propose SES 2 équipes (Jean-Paul II, Mère Térésa)")
ok(_RADIOS and all("—" not in _e for _e in _RADIOS[0]),
   "dans le contexte paroissial, le nom seul suffit (sans étiquette)")

print("\n=== 5. ÉPREUVE C — PAROISSE SANS ÉQUIPE (?p=3) : LE REPLI DIOCÉSAIN ===")
_RENDER.clear(); _EXPANDEURS.clear(); _RADIOS.clear(); _session.clear()
VUE._render_intentions_equipes(pid=3)
ok(any("🙏 Vos intentions à une équipe" in _m for _m in _RENDER),
   "la carte reste à l'œil malgré la paroisse vide")
ok(len(_RADIOS) == 1 and len(_RADIOS[0]) == 4,
   "le repli propose les 4 équipes du diocèse")
ok(_RADIOS and all("—" in _e for _e in _RADIOS[0]),
   "et chacune est étiquetée de sa paroisse")

print("\n=== 6. ÉPREUVE D — BASE SANS AUCUNE ÉQUIPE : LE MOT D'ATTENTE ===")
c.execute("DELETE FROM equipes")
commit_and_sync()
_RENDER.clear(); _EXPANDEURS.clear(); _RADIOS.clear(); _session.clear()
VUE._render_intentions_equipes(pid=None)
ok(any("🙏 Vos intentions à une équipe" in _m for _m in _RENDER),
   "la bannière reste rendue même sans équipe")
ok(any("Aucune équipe n’est encore ouverte aux intentions" in _m for _m in _RENDER),
   "le mot d'attente est dit (plus jamais un effacement silencieux)")
ok(not _RADIOS, "aucun sélecteur vide n'est rendu")
semer()

print("\n=== 7. LES RÉGRESSIONS : V7.26.2 ET V7.26.1 VIVENT ENCORE ===")
ok("DEPLIANT_OUVERT = False" in _vue,
   "le dépliant se présente toujours plié à l'arrivée (v7.26.2)")
ok('_render_intentions_equipes(pid=pid_pub)' in _vue,
   "l'accueil public appelle toujours la carte avant « 🕯️ Un jour, une dizaine »")
ok("RUBRIQUES_MEMBRE = [\"🏠 Actualités\", \"🕯️ Thème\", \"📿 Rosaire\", \"📅 Mes évènements\", \"🖼️ Galerie +\", \"📖 Archives\"]" in _vue,
   "le menu membre reste à 6 rubriques (Tutoriel retiré)")
ok("RUBRIQUES_PUBLIC = [\"🏠 Actualités\", \"📿 Rosaire\", \"🕯️ Thème\", \"🖼️ Galerie +\", \"📖 Archives\"]" in _vue,
   "le menu public reste à 5 rubriques (Tutoriel retiré)")
ok("intentions=False,  # v7.8.15 : retiré côté Membre" in _vue,
   "la règle v7.8.15 tient : les intentions restent réservées au public")
ok("Tout régler" in _vue.split("def _panneau_declaration_membre")[1].split("def _cases_memoire")[0],
   "le panneau du « 💰 Tout régler » vit toujours (v7.26.1)")

print("\n=== 8. LA COMPILE DES SOURCES TOUCHÉES ===")
import py_compile  # noqa: E402
for _mod in ("views/view_espace_membre.py",
             "scripts/test_v7254.py",
             "scripts/test_v7260.py",
             "scripts/test_v7261.py",
             "scripts/test_v7262.py",
             "scripts/test_v7263.py"):
    try:
        py_compile.compile(os.path.join(APP, _mod), doraise=True)
        ok(True, f"compile sans faute : {_mod}")
    except Exception as _e:
        ok(False, f"compile sans faute : {_mod} — {repr(_e)}")

print(f"\n{'='*66}\nBANC v7.26.3 — {_OK} ✅ / {len(_ERR)} ❌")
if _ERR:
    print("ÉPREUVES MANQUÉES :")
    for _l in _ERR:
        print("  ❌", _l)
    sys.exit(1)
print("LA RUBRIQUE DES INTENTIONS NE S'EFFACE PLUS — À L'ŒIL, À TOUT VISITEUR. 🙏")
