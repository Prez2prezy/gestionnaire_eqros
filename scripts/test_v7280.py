# ====================================================================
# scripts/test_v7280.py — LE BANC D'ÉPREUVE v7.28.0 (fonctionnel)
# 📿 LE STATUT AU 1er RANG — la préoccupation du user :
#  « L'ajout d'un membre est vu par la plateforme comme un nouveau
#  membre et oblige ce dernier à un autre N° méd., ce qui fait des
#  grincements de dents ; l'habitude ayant pris le dessus. »
#  1. le « Statut » ouvre la fiche, au-dessus de « Nom »/« WhatsApp » ;
#  2. Statut « Ancien » ===> champ « N° méditation » LIBRE par défaut
#     (porte propre : nombre 1-20, « 05 » se pose 5, le vide rien) ;
#  3. Statut « Nouveau » ===> le tiroir de la réserve (v7.27.3) attend ;
#  4. banc fonctionnel SQLite : l'Ancien garde son N°, le Nouveau puise
#     la réserve, les mentions suivent le Statut.
# Lance : python3 scripts/test_v7280.py (depuis le dossier app)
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

    def success(self, texte, *a, **k):
        _RENDU.append(str(texte))

    def warning(self, texte, *a, **k):
        _RENDU.append(str(texte))

    def error(self, *a, **k):
        pass

    def write(self, *a, **k):
        pass

    def metric(self, *a, **k):
        pass

    def text_area(self, *a, **k):
        return ""

    def checkbox(self, *a, **k):
        return False

    def button(self, *a, **k):
        return False

    def columns(self, n, *a, **k):
        return [_Col() for _ in range(n)]

    def expander(self, *a, **k):
        return _Col()


class _Col:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __getattr__(self, nom):
        def _rien(*a, **k):
            pass
        return _rien


_faux_st = _FauxSt("streamlit")
_faux_st.cache_resource = _cache_pass
_faux_st.cache_data = _cache_pass
sys.modules["streamlit"] = _faux_st

# ── LA BASE DE LABORATOIRE (aucune base de la maison n'est touchée) ─
DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7280_")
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
from database import (c, commit_and_sync,  # noqa: E402
                      reserve_numeros_equipe, reserve_paroisse_usage,
                      reserve_ordre_paroisse, reserve_etiquette,
                      reserve_choix_valeur)
from services import get_periode_pastorale  # noqa: E402
import views.view_equipe as ve  # noqa: E402

_vue = lire("views/view_equipe.py")
_esv = lire("views/view_espace_membre.py")
_readme = lire("README.md")

# La fiche « ➕ Nouveau membre » entière (du titre à la pose en base)
_i_deb = _vue.find('st.markdown("---\\n#### ➕ Nouveau membre")')
_i_fin = _vue.find('st.success(f"Ajouté ! MatLoc', _i_deb)
_ajout = _vue[_i_deb:_i_fin]
_i_form = _ajout.find('st.form("form_ajout_eq")')
_form_bas = _ajout[_i_form:]
_i_boutons = _form_bas.find("col1, col2 = st.columns(2)")

print("\n=== 1. LE PARCHEMIN — la version montée, le journal gravé ===")
ok('_VERSION_APPLI = "v7.28.0"' in _esv,
   "la constante de version est v7.28.0")
ok("### 103. v7.28.0" in _readme,
   "le journal porte l'entrée 103 (v7.28.0)")

print("\n=== 2. LE STATUT AU 1er RANG — au-dessus du formulaire ===")
ok(_i_deb >= 0 and _i_form > 0, "la fiche « ➕ Nouveau membre » est localisée")
_i_statut = _ajout.find("statut_mention = st.selectbox(")
ok(_i_statut >= 0 and _i_statut < _i_form,
   "le « Statut » vit AU-DESSUS de st.form (1er rang de la fiche)")
ok('["Ancien", "Nouveau"]' in _ajout[:_i_form],
   "le « Statut » porte ses deux voies, « Ancien » d'abord (défaut libre)")
ok("l'habitude est respectée" in _ajout[:_i_form]
   and "puise son N° méd." in _ajout[:_i_form],
   "l'aide du « Statut » dit la règle des deux voies")
ok("statut_mention = st.selectbox" not in _form_bas[:_i_boutons],
   "l'ancien « Statut » du bas du formulaire est bien parti")
ok("au-dessus du formulaire" in _form_bas[:_i_boutons],
   "le commentaire du bas raconte la montée du « Statut » (v7.14.2 intact)")

print("\n=== 3. LES DEUX BRANCHES DU CHAMP « N° méditation » ===")
ok('if statut_mention == "Ancien":' in _form_bas[:_i_boutons],
   "la branche « Ancien » ouvre le champ conditionnel")
_branche = _form_bas[_form_bas.find('if statut_mention == "Ancien":'):]
_seg_ancien = _branche.split("else:", 1)[0]
_seg_nouveau = _branche.split("else:", 1)[1]
ok("st.text_input(" in _seg_ancien and '"N° méditation"' in _seg_ancien
   and "max_chars=2" in _seg_ancien,
   "Statut « Ancien » ===> un champ TEXTE LIBRE « N° méditation »")
ok("champ LIBRE par" in _seg_ancien,
   "le commentaire dit le champ libre par défaut")
ok("st.selectbox(" in _seg_nouveau
   and '"N° méditation (dans la réserve)"' in _seg_nouveau,
   "Statut « Nouveau » ===> le tiroir de la réserve (v7.27.3) attend")

print("\n=== 4. LA PORTE PROPRE — validation et pose du N° libre ===")
_ok_cond = ('elif statut_mention == "Ancien" and numero_meditation.strip() '
            'and (not numero_meditation.strip().isdigit() or not '
            '1 <= int(numero_meditation.strip()) <= 20):')
ok(_ok_cond in _vue, "la validation 1-20 garde la saisie libre")
ok("Le N° méd. doit être un nombre de 1 à 20." in _vue,
   "l'erreur douce nomme la règle")
ok("str(int(numero_meditation.strip()))" in _vue,
   "la pose libre est propre (« 05 » se pose 5)")
ok("if numero_meditation.strip() else None" in _vue,
   "le vide ne pose rien (comme le « — » du tiroir)")


def _erreur_nombre(saisie):
    """La copie EXACTE de la condition du banc — lue dans le source."""
    return bool(saisie.strip()) and (
        not saisie.strip().isdigit() or not 1 <= int(saisie.strip()) <= 20)


ok(_erreur_nombre("07") is False, "« 07 » passe (le N° d'habitude s'écrit)")
ok(_erreur_nombre("20") is False, "« 20 » passe (le dernier de la chaîne)")
ok(_erreur_nombre("25") is True, "« 25 » est refusé (hors chaîne)")
ok(_erreur_nombre("a5") is True, "« a5 » est refusé (pas un nombre)")
ok(_erreur_nombre("0") is True, "« 0 » est refusé (la chaîne commence à 1)")
ok(_erreur_nombre("   ") is False, "le vide passe — rien ne se pose")

print("\n=== 5. BANC FONCTIONNEL — l'Ancien garde, le Nouveau puise ===")
c.execute("INSERT INTO paroisses (id, nom, commune) VALUES (?,?,?)",
          (1, "Sainte-Famille du banc", "Bassam Vital"))
c.execute("""INSERT INTO equipes (id, nom_equipe, responsable, bureau,
                                   paroisse_id) VALUES (?,?,?,?,?)""",
          (1, "Équipe du banc une", "Resp. banc", None, 1))


def poser(matloc, nom, numero, statut_mention):
    """La pose EXACTE du bouton « ✅ Ajouter » (v7.28.0) : le N° libre
    s'écrit propre (Ancien), la réserve pose son étiquette (Nouveau),
    la mention suit le Statut."""
    if statut_mention == "Ancien":
        _num_med_val = (str(int(numero.strip()))
                        if numero.strip() else None)
    else:
        _num_med_val = reserve_choix_valeur(numero)
    c.execute("""INSERT INTO membres (matloc, nom, prenom, whatsapp,
                   date_adhesion, paroisse_id, equipe_id, statut,
                   numero_meditation, matricule, mention_nouveau,
                   mention_annee) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
              (matloc, nom, "du banc", "+225", "2026-12-28", 1, 1,
               "actif", _num_med_val, None,
               ("Nouveau" if statut_mention == "Nouveau" else None),
               (get_periode_pastorale()[0]
                if statut_mention == "Nouveau" else None)))


# — deux fidèles d'habitude, posés avant la v7.28.0 —
poser("GBA-B2801", "KONE Awa", "3", "Ancien")       # porte 3
poser("GBA-B2802", "DIALLO Bintou", "05", "Ancien")  # « 05 » d'antan = 5
commit_and_sync()

# 5a. L'ANCIEN GARDE SON N° — le responsable écrit « 07 » à la main
poser("GBA-B2803", "KOUAME Berthe", "07", "Ancien")
commit_and_sync()
_lu = c.execute("SELECT numero_meditation, mention_nouveau FROM membres "
                "WHERE matloc='GBA-B2803'").fetchone()
ok(_lu[0] == "7", "l'Ancien qui tape « 07 » porte le N° 7 — la pose est propre")
ok(_lu[1] is None, "l'Ancien ne porte pas la mention « Nouveau »")
_occ = reserve_numeros_equipe(1)[0]
ok(_occ.get(7) == ["KOUAME Berthe du banc"],
   "la réserve voit Berthe au 7 — la chaîne reconnaît l'habitude")

# 5b. LE NOUVEAU PUISE LA RÉSERVE — le tiroir, porte inchangée
_usage, _libres, _ch, _prox = reserve_paroisse_usage(1)
_premier = reserve_ordre_paroisse(_usage, _libres)[0]
_etiquette = reserve_etiquette(_premier, _usage) + "  ★ premier choix"
poser("GBA-B2804", "TRAORE Chantal", _etiquette, "Nouveau")
commit_and_sync()
_lu2 = c.execute("SELECT numero_meditation, mention_nouveau, mention_annee "
                 "FROM membres WHERE matloc='GBA-B2804'").fetchone()
ok(_lu2[0] == str(_premier),
   "le Nouveau reçoit le premier choix de la réserve (N° %s)" % _premier)
ok(_lu2[1] == "Nouveau" and _lu2[2] == get_periode_pastorale()[0],
   "la mention « Nouveau » et son année pastorale suivent le Statut")

# 5c. LE CONFLIT SE VIT, IL NE SE CACHE PAS — doctrine v7.27.3 intacte
poser("GBA-B2805", "SAWA Emile", "3", "Ancien")
commit_and_sync()
_occ2 = reserve_numeros_equipe(1)[0]
ok(len(_occ2.get(3, [])) == 2,
   "deux fidèles au 3 : le conflit se voit dans la réserve, il se corrige "
   "en connaissance")
_hc = reserve_numeros_equipe(1)[2]
ok(_hc == [], "aucun numéro hors champ : la porte libre ne rouvre le bruit")

print("\n================ BILAN v7.28.0 ================")
print(f"  {_OK} ✅  /  {len(_ERR)} ❌")
if _ERR:
    print("  ÉCHECS :")
    for e in _ERR:
        print("   -", e)
    sys.exit(1)
print("  Le banc v7.28.0 est au vert.")
