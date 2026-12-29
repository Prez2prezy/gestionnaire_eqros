# ====================================================================
# scripts/test_v7282.py — LE BANC D'ÉPREUVE v7.28.2
# LES DEUX GREFFONS DE LA FUSION REVIENT AU KIT — la fusion du 24/12
# (v7.27.3) les avait posés ; chaque kit depuis v7.27.4 en est reparti
# sans eux, et deux béances ont suivi :
#   ① LE PONT DES COTISATIONS (v7.27.0) : la porte du profil
#     (?pont=profil) ne glissait plus cotis/cotisan dans la route
#     madizaine://pont?p=1&… — le point de la carte « 👤 Mon profil »
#     du téléphone restait « 💰 — » quoi qu'on fasse (le web, lui,
#     disait bien « Total dû à ce jour : N FCFA »).
#   ② LA FENÊTRE DES SEPT JOURS (v7.27.1) : la grande carte verte du
#     reçu campait à jamais — la ligne compacte des sept jours passés
#     n'existait plus.
# Banc : sources au peigne fin + vue importée avec le faux streamlit,
# la lecture des cotisations patchée (2 000 F, puis 0, puis une lecture
# blessée) et la PORTE éprouvée au bout du bouton « ✋ Reprendre dans
# l'application » : l'adresse intent:// portée contient le point.
# Lance : python3 scripts/test_v7282.py (depuis le dossier app)
# ====================================================================
import importlib.util
import os
import sys
import types

# Le faux streamlit : la vue s'importe sans Streamlit réel (la base
# loge dans un dossier temporaire — jamais la base de production).
_faux_st = types.ModuleType("streamlit")
_faux_st.secrets = {}
_faux_st.query_params = {}
_faux_st.session_state = {}


def _rien(*a, **k):
    return None


_faux_st.markdown = _rien
_faux_st.success = _rien
_faux_st.warning = _rien
_faux_st.info = _rien
_faux_st.error = _rien
_faux_st.caption = _rien
_faux_st.text = _rien
_faux_st.write = _rien
_faux_st.code = _rien
_faux_st.json = _rien
_faux_st.divider = _rien
_faux_st.toast = _rien
_faux_st.button = lambda *a, **k: False
_faux_st.columns = lambda *a, **k: [types.SimpleNamespace(
    __enter__=lambda s: s, __exit__=lambda s, *x: None) for _ in (a or [2])]
_faux_st.subheader = _rien
_faux_st.header = _rien


def _cache_resource(fn=None, *args, **kwargs):
    if fn is None:
        def _deco(f):
            return f
        return _deco
    return fn


_faux_st.cache_resource = _cache_resource
_faux_st.cache_data = _cache_resource

# Le bouton du pont est CAPTURÉ : l'adresse qu'il porte est l'épreuve.
_BOUTONS = []
_faux_st.link_button = lambda label, url, *a, **k: _BOUTONS.append((label, url))
sys.modules["streamlit"] = _faux_st

DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7282_")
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
    with open(os.path.join(APP, chemin), encoding="utf-8") as f:
        return f.read()


print("\n=== 1. LA VERSION ET LA COMPILATION ===")
_vue = lire("views/view_espace_membre.py")
ok('_VERSION_APPLI = "v7.28.2"' in _vue, "la vue dit v7.28.2 (actualisée)")
ok('v7.28.1">' not in _vue, "aucune vieille version n'affiche à l'écran")
ok('const VERSION' in lire("static/livret_dizaine.html"),
   "le livret hors ligne reste dans la maison")
ok("CACHE_LIVRET" in lire("static/sw.js"),
   "la cache du service worker reste en place")
import py_compile  # noqa: E402
for _mod in ("views/view_espace_membre.py", "views/view_equipe.py",
             "database.py", "components.py", "app.py", "mysteres.py",
             "services.py", "stcompat.py"):
    try:
        py_compile.compile(os.path.join(APP, _mod), doraise=True)
        ok(True, f"compile sans faute : {_mod}")
    except Exception as _e:
        ok(False, f"compile sans faute : {_mod} — {repr(_e)}")

print("\n=== 2. GREFFON ① — LE POINT DES COTISATIONS TRAVERSE LE PONT ===")
ok('_params["cotis"]' in _vue and '_params["cotisan"]' in _vue,
   "la porte pose cotis ET cotisan (le point + l'année pastorale)")
_pos_cotis = _vue.find('_params["cotis"]')
_pos_jours = _vue.find('_params["jours"]')
ok(0 < _pos_cotis < _pos_jours,
   "le point est posé AVANT les journées (le bloc de lecture est au chaud)")
ok("cotis_div_total_du(membre[0], get_periode_pastorale()[0])" in _vue,
   "le calcul est LE MÊME que le popover « 💰 État de mes cotisations »")
ok('str(int((_du_pont or {}).get("total") or 0))' in _vue,
   "« 0 » = à jour : le total manque ou nul voyage comme zéro")
ok('_params["cotisan"] = str(_an_pont) + "-" + str(_an_pont + 1)' in _vue,
   "l'année pastorale voyage (« 2026-2027 »)")
ok("pont profil : cotisations indisponibles" in _vue,
   "une lecture blessée ne retient personne (le pont vit quand même)")
ok("LES COTISATIONS VOYAGENT AVEC LE PROFIL" in _vue,
   "la porte raconte sa greffe (le commentaire v7.27.0 est revenu)")
# Le popover web reste exactement où il était (c'est LÀ que l'on paie).
ok('_lbl_cotis = "💰 État de mes cotisations\\n✅ À jour"' in _vue,
   "le popover web « 💰 État de mes cotisations » reste à sa place")
ok("_etat_cotisations_membre(membre, _du=_du_pop)" in _vue,
   "le registre complet reste ouvert dans le popover (payer = le web)")
ok("_route_vers_application(\"pont?\" + _qs, _mat)" in _vue,
   "la route intent:// de la maison est intacte")
ok('_pont_memoire_hors_ligne(membre)' in _vue,
   "le pont vit toujours sous l'entête de l'Espace membre")

print("\n=== 3. GREFFON ② — LA FENÊTRE DES SEPT JOURS ===")
ok("_lim_carte = datetime.now() - timedelta(days=7)" in _vue,
   "la fenêtre des sept jours est de retour (le compteur du reçu)")
ok("_fraiche_carte" in _vue, "le drapeau « carte fraîche » existe")
ok("        elif _fraiche_carte:\n            st.markdown(" in _vue,
   "la grande carte verte campe dans la fenêtre (elif _fraiche_carte)")
ok("LA LIGNE COMPACTE DES SEPT JOURS PASSÉS" in _vue,
   "la ligne compacte prend le relais après sept jours")
ok("Cette carte campe sept jours après l'émission du" in _vue,
   "la petite voix dit la fenêtre (caption « sept jours »)")
ok("La grande carte des sept jours est passée" in _vue,
   "la petite voix dit le relais (caption « la carte est passée »)")
ok("if not _partiel_carte:" in _vue,
   "le versement partiel ne dort jamais (la carte reste tant qu'il reste)")
ok("v7.21.6 — LE VERSEMENT PARTIEL SE DIT SUR LA CARTE" in _vue,
   "la carte du versement partiel reste entière (v7.21.6)")
ok("recu_cotisation_pdf(" in _vue,
   "le reçu numéroté (PDF) reste téléchargeable")

print("\n=== 4. LE BANC VIVANT — LA PORTE ÉPROUVÉE AU BOUT DU BOUTON ===")
_spec = importlib.util.spec_from_file_location(
    "vue_membre_banc_v7282", os.path.join(APP, "views", "view_espace_membre.py"))
_vue_vivante = importlib.util.module_from_spec(_spec)
sys.modules["vue_membre_banc_v7282"] = _vue_vivante
try:
    _spec.loader.exec_module(_vue_vivante)
    _banc_vivant = True
except Exception as _e:
    _banc_vivant = False
    ok(False, f"la vue s'importe avec le faux streamlit — {repr(_e)}")
if _banc_vivant:
    ok(True, "la vue s'importe avec le faux streamlit (base jamais ouverte)")
    # Le fidèle du banc : Marie KOUAME, MatLoc TEST-00001.
    _membre = (7, "KOUAME", "Marie", "TEST-00001", "+22507000000",
               "2025-01-15", None, 5, "Équipe Test", "Paroisse Test", 3, 2)

    def _eprouver_porte(total_du):
        """Ouvre la porte ?pont=profil avec la lecture patchée et rend
        l'adresse portée par « ✋ Reprendre dans l'application »."""
        from datetime import date as _d
        _BOUTONS.clear()
        _vue_vivante.cotis_div_total_du = (
            lambda mid, an: {"total": total_du} if total_du is not None
            else (_ for _ in ()).throw(RuntimeError("lecture blessée")))
        _vue_vivante.get_periode_pastorale = lambda: (2025, _d(2025, 9, 1),
                                                      _d(2026, 8, 31))
        _vue_vivante.st.query_params = {"espace": "1", "matloc": "TEST-00001",
                                        "pont": "profil"}
        _vue_vivante.st.session_state.clear()
        _vue_vivante._pont_memoire_hors_ligne(_membre)
        return [url for (lab, url) in _BOUTONS
                if "Reprendre dans l'application" in lab]

    # 4.1 — Il doit 2 000 FCFA : le point rouge traverse le pont.
    _urls = _eprouver_porte(2000)
    ok(len(_urls) == 1, "la porte pose UN bouton « ✋ Reprendre dans l'application »")
    _lien = _urls[0] if _urls else ""
    ok(_lien.startswith("intent://pont?") and "p=1" in _lien,
       "la route est bien la maison : intent://pont?…&p=1")
    ok("matloc=TEST-00001" in _lien, "le MatLoc du fidèle voyage")
    ok("cotis=2000" in _lien, "le POINT voyage : cotis=2000 (🔴 doit 2 000 F)")
    ok("cotisan=2025-2026" in _lien, "l'année pastorale voyage : cotisan=2025-2026")
    ok(_lien.find("cotis=") < _lien.find("jours=") if "jours=" in _lien
       else True, "le point campe avant les journées dans l'adresse")
    ok("ncomplet=" in _lien and "equipe=" in _lien,
       "le reste du profil voyage avec (rien n'a été retiré)")

    # 4.2 — Il ne doit RIEN : cotis=0 (à jour) voyage quand même.
    _urls0 = _eprouver_porte(0)
    _lien0 = _urls0[0] if _urls0 else ""
    ok("cotis=0" in _lien0, "à jour, le point voyage aussi : cotis=0 (✅)")

    # 4.3 — La lecture blessée : l'adresse vit sans le point, rien ne casse.
    _urlsx = _eprouver_porte(None)
    _lienz = _urlsx[0] if _urlsx else ""
    ok("cotis=" not in _lienz,
       "une lecture blessée ne retient personne : le pont vit sans le point")
    ok("p=1" in _lienz and "matloc=TEST-00001" in _lienz,
       "le profil reste complet malgré la lecture blessée")

    # 4.4 — Sans ?pont=profil, la porte ne pose RIEN (comportement inchangé).
    _BOUTONS.clear()
    _vue_vivante.st.query_params = {"espace": "1", "matloc": "TEST-00001"}
    _vue_vivante.st.session_state.clear()
    _vue_vivante._pont_memoire_hors_ligne(_membre)
    ok(len(_BOUTONS) == 0, "sans ?pont=profil, aucun bouton du porte-profil")

print("\n=== 5. LES RÉGRESSIONS DU JOUR ===")
_eq = lire("views/view_equipe.py")
ok('#### ➕ Ajout membre' in _eq,
   "la fiche d'ajout s'appelle toujours « ➕ Ajout membre » (v7.28.1)")
ok('➕ Ajouter un membre' in _eq,
   "le bouton « ➕ Ajouter un membre » reste à sa place")
ok('RUBRIQUES_MEMBRE = ["🏠 Actualités", "🕯️ Thème", "📿 Rosaire", '
   '"📅 Mes évènements", "🖼️ Galerie +", "📖 Archives"]' in _vue,
   "le menu membre garde ses six rubriques (rien ne bouge)")
ok("_carte_cotisation_membre(membre)" in _vue,
   "la carte « 💳 Abonnement - Réabonnement » reste sur l'accueil")
ok("_bouton_retour_application(matloc_membre)" in _vue,
   "la seconde berge reste sur l'accueil")

print(f"\n=== RÉSULTAT : {_OK} ✅  /  {len(_ERR)} ❌ ===")
if _ERR:
    print("LES ÉPREUVES QUI TOMBENT :")
    for _e in _ERR:
        print("  ❌", _e)
    sys.exit(1)
print("🕊 Les deux greffons sont rentrés à la maison — le point voyage, "
      "la carte sait s'effacer.")
