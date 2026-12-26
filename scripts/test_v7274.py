# ====================================================================
# scripts/test_v7274.py — LE BANC D'ÉPREUVE v7.27.4 (fonctionnel)
# L'ESPACE DU VISITEUR QUI RAMÈNE CHEZ LUI — LES CONSTATS DU TOURNAGE V1.
#  Demande du user (en filmant V1_S05A) : « 1. Lorsque le choix de
#  l'équipe est fait, le menu se replie. 2. la page s'ouvre directement
#  sur l'espace personnel du visiteur une fois l'envoi du formulaire
#  effectué avec le numéro de son mystère du jour dans le badge
#  "📿 Ta dizaine du jour". 3. Le nouveau format du livret comme chez
#  les membres dès qu'il clique sur "Égrener ma dizaine maintenant".
#  4. "x Terminer" doit le ramener à la page d'accueil de son espace
#  personnel puis un bouton pour le fil de l'actualité. 5. le lendemain
#  et les jours suivants comment accède-t-il à son espace personnel ? »
# Banc : le titre de l'expanseur fixe, la clé qui voyage dans l'adresse
# (?vis=…) et la page qui s'ouvre toute seule, le livret embarqué chez
# le visiteur, le pont qui connaît la maison (vis dans pontHref), la
# table des appareils sur laboratoire sqlite (l'appareil retient son
# espace, le dernier gagne, l'achevé n'ouvre plus, l'inconnu reste
# dehors) et les rondes 🔔 qui ramènent chez soi.
# Lance : python3 scripts/test_v7274.py (depuis le dossier app)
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
DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7274_")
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
from database import (c, commit_and_sync, espace_visiteur_creer,  # noqa: E402
                      visiteur_appareil_noter, visiteur_appareil_cle_active)

_vue = lire("views/view_espace_membre.py")
_db = lire("database.py")
_srv = lire("services.py")
_livret = lire("static/livret_dizaine.html")
_readme = lire("README.md")

print("\n=== 1. LE PARCHEMIN — la source gravée, la version montée ===")
ok('_VERSION_APPLI = "v7.27.5"' in _vue,
   "la constante de version est v7.27.5")
ok("### 100. v7.27.4" in _readme,
   "le journal porte l'entrée 100 (v7.27.4)")
ok("visiteur_appareil_noter, visiteur_appareil_cle_active" in _vue,
   "la vue importe la porte du lendemain (la source unique)")

print("\n=== 2. LE CHOIX D'ÉQUIPE NE SE REPLIE PLUS (constat ①) ===")
ok('with st.expander("👥 Choix de l\u2019équipe",\n'
   '                             expanded=bool(st.session_state.get('
   '"int_choix_fait")))' in _vue,
   "le titre du tiroir est FIXE et son état ouvert vit en session "
   "(drapeau v7.27.5)")
ok("_titre_ex" not in _vue,
   "l'ancien titre mouvant (« — nom de l'équipe ») a disparu du source")
ok("Équipe choisie : **" in _vue,
   "le choix se relit dans la ligne dorée (hors du tiroir, v7.27.5)")

print("\n=== 3. L'ESPACE S'OUVRE TOUT SEUL À L'ENVOI (constat ②) ===")
ok('st.query_params["vis"] = str(_cle_vis)' in _vue
   and 'st.query_params["espace"] = "1"' in _vue,
   "l'envoi pose ?espace=1&vis=… dans l'adresse (le rerun ouvre l'espace)")
ok("Ton espace personnel est prêt" not in _vue,
   "la carte-lien « Ton espace personnel est prêt » a pris sa retraite")
ok("visiteur_appareil_noter(_cle_lecteur_pdr()," in _vue,
   "l'appareil retient la clé de l'espace qu'il vient d'ouvrir")
ok('st.session_state.pop("int_derniere", None)' in _vue
   and _vue.count('st.session_state.pop("int_derniere", None)') >= 2,
   "l'invitation de repli ne suit plus l'envoi qui a réussi "
   "(int_derniere pose au succès, retiré quand l'espace s'ouvre)")

print("\n=== 4. LE NOUVEAU LIVRET CHEZ LE VISITEUR (constat ③) ===")
ok("# v7.27.4 — LE NOUVEAU LIVRET ICI AUSSI" in _vue
   and 'st.session_state["diz_livret"] = True' in _vue,
   "« 📿 Égrener ma dizaine maintenant » ouvre le livret embarqué")
ok("# v7.27.4 — le livret embarqué ici aussi" in _vue,
   "le CTA de repli (invitation au fil) ouvre le même livret")
ok('_pregel["vis"] = str(_vis_ctx).strip()' in _vue,
   "le pré-réglage porte la clé de l'espace (?vis=…)")

print("\n=== 5. LE PONT CONNAÎT LA MAISON (constat ④) ===")
ok("const PARAM_VIS" in _livret,
   "le livret lit la clé de l'espace (PARAM_VIS)")
ok('if (PARAM_VIS) u += "&vis=" + encodeURIComponent(PARAM_VIS);' in _livret,
   "pontHref() construit /?espace=1&vis=… — le retour des journées se "
   "fait devant SON espace")
ok('key="ev_vers_fil"' in _vue and 'del st.query_params["vis"]' in _vue,
   "« 📰 Aller au fil de l'actualité » allège l'adresse depuis l'espace")

print("\n=== 6. LES RONDES 🔔 RAMÈNENT CHEZ SOI (constat ⑤) ===")
ok("visiteur_appareil_cle_active(_cle)" in _srv
   and '"&vis=" + urllib.parse.quote(str(_vis_ronde))' in _srv,
   "le rappel du visiteur porte ?vis=… quand son appareil est connu")

print("\n=== 7. LA PORTE DU LENDEMAIND — LE LABORATOIRE SQLITE ===")
_cle_a = espace_visiteur_creer(nom="Jean Test", contact="+225 07 00 00 00 01",
                               jrnais=12, equipe_id=None, paroisse_id=None)
ok(bool(_cle_a) and str(_cle_a).startswith("V"),
   "l'espace de laboratoire naît avec sa clé (21 jours)")
ok(visiteur_appareil_noter("N:appareil-jean", _cle_a),
   "l'appareil de Jean retient son espace")
ok(visiteur_appareil_cle_active("N:appareil-jean") == _cle_a,
   "le lendemain, l'appareil rend la clé vivante")
_cle_b = espace_visiteur_creer(nom="Jean Test", contact="+225 07 00 00 00 01",
                               jrnais=12)
visiteur_appareil_noter("N:appareil-jean", _cle_b)
ok(visiteur_appareil_cle_active("N:appareil-jean") == _cle_b,
   "un espace plus récent ? la dernière note gagne")
c.execute("""INSERT INTO espaces_visiteurs
             (cle, nom, contact, jrnais, date_creation, date_expiration)
             VALUES (?, ?, ?, ?, ?, ?)""",
          ("VEXPIRE1", "Marie Vieille", "+225 07 00 00 00 02", 7,
           "2025-01-01", "2025-01-22"))
commit_and_sync()
visiteur_appareil_noter("N:appareil-marie", "VEXPIRE1")
ok(visiteur_appareil_cle_active("N:appareil-marie") is None,
   "l'espace achevé n'ouvre plus la porte (date passée → None)")
ok(visiteur_appareil_cle_active("N:inconnu-au-bataillon") is None,
   "l'appareil inconnu reste dehors")
ok(visiteur_appareil_noter("", "") is False
   and visiteur_appareil_cle_active("") is None,
   "les clés vides ne posent rien et n'ouvrent rien")

print("\n=== 8. LA CARTE DE L'ACCUEIL — LE FIDÈLE RECONNU ===")
ok("visiteur_appareil_cle_active(_cle_lecteur_pdr())" in _vue,
   "l'Accueil interroge l'appareil à chaque arrivée")
ok("Ton espace personnel t\u2019attend" in _vue
   and "Ouvrir mon espace" in _vue,
   "la carte dorée « 🕊️ Ton espace personnel t'attend » est posée")

print("\n=== 9. LES RÉGRESSIONS TIENNENT ENCORE ===")
ok("def espace_visiteur_creer" in _db and "def espace_visiteur_de_cle" in _db,
   "les fonctions d'antan de l'espace visiteur vivent leur vie")
ok("pont_jours=" in _livret and "pontEmbarque" in _livret,
   "le pont v7.25.4 (la vraie porte) reste en place")
ok("int_cta_dizaine" in _vue,
   "le CTA de repli garde sa clé de widget (pas de doublon de session)")
import py_compile  # noqa: E402
for _f in ("database.py", "services.py", "app.py",
           "views/view_espace_membre.py", "components.py", "stcompat.py",
           "scripts/test_v7274.py", "scripts/rondes_cron.py"):
    try:
        py_compile.compile(os.path.join(APP, _f), doraise=True)
        ok(True, f"compile sans un pli : {_f}")
    except Exception as _e:
        ok(False, f"compile sans un pli : {_f} — {_e!r}")

print(f"\n{'='*66}\nBANC v7.27.4 — {_OK} ✅ / {len(_ERR)} ❌")
if _ERR:
    print("LES ÉPREUVES BLESSÉES :")
    for _e in _ERR:
        print(f"  ❌ {_e}")
    sys.exit(1)
print("Le choix tient, la page s'ouvre chez lui, le pont connaît la maison : "
      "le visiteur retrouve son espace le lendemain — notification, carte "
      "de l'Accueil, adresse gardée. 🕊️")
