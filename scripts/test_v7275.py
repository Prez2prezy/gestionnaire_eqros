# ====================================================================
# scripts/test_v7275.py — LE BANC D'ÉPREUVE v7.27.5 (fonctionnel)
# LE RETOUR DU VISITEUR CHEZ LUI, À L'ÉPREUVE DES VERSIONS — les
# constats du RE-TEST V1 (v7.27.4 déployée) :
#  ① « Lorsque le choix de l'équipe est fait, le menu se replie »
#     — Toujours pas fonctionnel (l'état ouvert n'est pas mémorisé par
#     toutes les versions de Streamlit → drapeau en session).
#  ② « la page s'ouvre directement sur l'espace personnel » — Pas comme
#     préconisé (la clé posée dans l'adresse pendant le formulaire peut
#     repartir perdue → la session la garde).
#  ③ le livret s'affiche avec le badge « Bienvenue » + l'intention —
#     la page du livre doit être PURE (entête, livre, pied de page).
#  ④ « Remettre mes journées dans la chaîne » — la méditation n'est pas
#     notée (le pont ne vivait que dans la branche publique).
#  ⑥ « Retour à la couverture » à retirer de la dernière page.
# Lance : python3 scripts/test_v7275.py (depuis le dossier app)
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

    def dataframe(self, *a, **k):
        pass


_faux_st = _FauxSt("streamlit")
_faux_st.cache_resource = _cache_pass
_faux_st.cache_data = _cache_pass
sys.modules["streamlit"] = _faux_st

# ── LA BASE DE LABORATOIRE (aucune base de la maison n'est touchée) ─
DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7275_")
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


def zone_fonction(src, nom_fonction):
    """Le source de la fonction (de sa def à la def suivante au même niveau)."""
    import re
    m = re.search(r"^def " + nom_fonction + r"\(", src, re.M)
    if not m:
        return ""
    suite = re.search(r"^def \w+\(", src[m.end():], re.M)
    return src[m.start(): m.end() + (suite.start() if suite else len(src))]


# ── IMPORT (la base de laboratoire naît ici, par database) ──────────
import database  # noqa: E402
from database import (c, commit_and_sync, espace_visiteur_creer,  # noqa: E402
                      importer_dizaines_hors_ligne, dizaine_visiteur_pointee,
                      visiteur_appareil_noter, visiteur_appareil_cle_active)

_vue = lire("views/view_espace_membre.py")
_db = lire("database.py")
_livret = lire("static/livret_dizaine.html")
_readme = lire("README.md")

print("\n=== 1. LE PARCHEMIN — la version montée, le journal gravé ===")
ok('_VERSION_APPLI = "v7.27.5"' in _vue,
   "la constante de version est v7.27.5")
ok("### 101. v7.27.5" in _readme,
   "le journal porte l'entrée 101 (v7.27.5)")

print("\n=== 2. ① LE MENU NE SE REPLIE PLUS — l'état ouvert en session ===")
_esv_int = zone_fonction(_vue, "_rubrique_intentions_equipe")
if not _esv_int:
    _esv_int = _vue  # repli : recherche dans tout le module
ok("_depl_int_ouvert = (bool(st.session_state.get(\"form_intention_equipe\"))"
   in _vue and 'or bool(st.session_state.get("int_choix_fait")))'
   in _vue,
   "l'expander « 🙏 Vos intentions » s'ouvre sur le drapeau int_choix_fait")
ok("def _noter_choix_equipe():" in _vue
   and 'st.session_state["int_choix_fait"] = True' in _vue,
   "le callback du radio pose le drapeau AVANT le rerun")
ok("on_change=_noter_choix_equipe" in _vue,
   "le radio « À quelle équipe… » porte le callback on_change")
ok('with st.expander("👥 Choix de l’équipe",\n'
   '                             expanded=bool(st.session_state.get("int_choix_fait")))'
   in _vue,
   "le tiroir « 👥 Choix de l'équipe » est rendu ouvert quand le choix existe")
_lignes = _vue.split("\n")
_lg_caption = [i for i, l in enumerate(_lignes)
               if 'st.caption("🕊️ Équipe choisie' in l]
ok(bool(_lg_caption) and _lignes[_lg_caption[0]].startswith("            "),
   "la ligne dorée « Équipe choisie » vit HORS du tiroir du choix "
   "(indentation 12, directement dans l'expander principal)")

print("\n=== 3. ② LA CLÉ NE SE PERD PLUS — session puis adresse ===")
ok('if not _vis_brut and st.session_state.get("vis_cle_nouvelle"):' in _vue,
   "le corps lit le drapeau de session quand l'URL a perdu la clé")
ok('st.session_state["vis_cle_nouvelle"] = _cle_vis' in _vue,
   "l'envoi pose la clé en session (le rerun ouvre l'espace)")
ok('st.session_state.pop("vis_cle_nouvelle", None)' in _vue
   and '"ev_vers_fil"' in _vue,
   "« 📰 Aller au fil de l'actualité » retire le drapeau avec la clé")
ok('_badge_mys' in _vue and "get_mysteres_du_jour(_num_vis)" in _vue
   and "'N° méd. ' + str(_num_vis)" in _vue,
   "le badge « 📿 Ta dizaine du jour » porte les mystères du jour + le N° méd.")
ok("if _num_vis > 20:\n        _num_vis -= 20" in _vue,
   "le jour de naissance au-delà de 20 porte la dizaine correspondante")

print("\n=== 4. ③ LA PAGE DU LIVRET EST PURE — le livre avant le bandeau ===")
_f_esv = zone_fonction(_vue, "_render_espace_visiteur")
ok(bool(_f_esv), "_render_espace_visiteur est localisée")
if _f_esv:
    _i_portes = _f_esv.find('if st.session_state.get("diz_ouvert"):')
    _i_bandeau = _f_esv.find('margin:6px 4px 10px 4px;">\'')
    ok(0 < _i_portes < _i_bandeau,
       "les portes du livre (flt_ouvert / diz_ouvert) passent AVANT le bandeau")
    ok(_f_esv.count('if st.session_state.get("diz_ouvert"):') == 1,
       "une seule paire de portes (pas de bloc mort en double)")

print("\n=== 5. ④ LE PONT ENTRE CHEZ LUI — la méditation est notée ===")
ok(_f_esv.count("_pont_visiteur_hors_ligne()") >= 2,
   "le receveur du pont vit dans l'espace visiteur (normal + achèvement)")
ok("# v7.27.5 — LE PONT CHEZ LUI" in _vue,
   "la greffe est commentée (constat ④)")
# FONCTIONNEL : le pont importe les journées et le badge passe à « À demain! »
_cle = espace_visiteur_creer(nom="KOFFI Ange-Marie", contact="+225 07 00 00 00 00",
                             jrnais=7, intention_id=None, equipe_id=1,
                             paroisse_id=1)
ok(bool(_cle), "l'espace visiteur naît sur le laboratoire")
_auj = __import__("datetime").date.today().isoformat()
_aj, _dj, _ig = importer_dizaines_hors_ligne(jrnais=7, est_membre=False,
                                             jours=[_auj])
ok(_aj == 1, "la journée priée du jour entre dans le journal (type visiteur)")
ok(dizaine_visiteur_pointee(7) == 1,
   "le badge passe à « 📿 Merci … À demain! » (méditation notée)")
_aj2, _dj2, _ig2 = importer_dizaines_hors_ligne(jrnais=7, est_membre=False,
                                                jours=[_auj])
ok(_aj2 == 0 and _dj2 == 1,
   "le pont ne compte jamais deux fois la même journée")
# la porte du lendemain vit toujours (régression ⑤)
visiteur_appareil_noter("lecteur-labo", str(_cle))
ok(visiteur_appareil_cle_active("lecteur-labo") == str(_cle),
   "l'appareil retient toujours l'espace (la porte du lendemain, ⑤)")

print("\n=== 6. ⑥ LA DERNIÈRE PAGE SANS PORTE ===")
ok('<button class="btn btn-doux" onclick="retourAccueil()">📖 '
   'Retour à la couverture</button>' not in _livret,
   "« 📖 Retour à la couverture » a quitté la dernière page")
ok("v7.27.5 — « 📖 Retour à la couverture » retiré" in _livret,
   "le retrait est commenté dans le livret")
ok("pointerJour" in _livret and "pontEmbarque" in _livret,
   "la dernière page garde le ✅, la mémoire du téléphone et le pont")

print("\n=== 7. LES ORGANES VITAUX — régressions ===")
ok('st.session_state["diz_livret"] = True' in _vue
   and "# v7.27.4 — LE NOUVEAU LIVRET ICI AUSSI" in _vue,
   "« Égrener ma dizaine maintenant » ouvre toujours le livret embarqué")
ok(_vue.count('st.session_state["diz_num"] = _num_vis') >= 1
   and "st.session_state[\"diz_num\"] = (int(_jn_cta) - 20" in _vue,
   "le N° méd. est posé au clic — le livret s'ouvre DIRECTEMENT "
   "(pas de couverture intermédiaire)")
ok('st.query_params["vis"] = str(_cle_vis)' in _vue,
   "l'envoi pose toujours ?espace=1&vis=… dans l'adresse")
ok("visiteur_appareil_noter(_cle_lecteur_pdr()," in _vue,
   "l'appareil note la clé à l'envoi (v7.27.4)")
ok("Ton espace personnel est prêt" not in _vue,
   "la carte-lien « Ton espace personnel est prêt » reste à la retraite")
ok('with st.expander("🙏 Vos intentions à une équipe",\n'
   '                     expanded=_depl_int_ouvert):' in _vue,
   "l'expander principal garde son titre fixe et son expanded posé")

print("\n=== 8. LA COMPILE — tout le monde passe à la barre ===")
import py_compile  # noqa: E402
_bancs = [f for f in os.listdir(os.path.join(APP, "scripts"))
          if f.startswith("test_") and f.endswith(".py")]
_compile_ok = True
for _b in _bancs:
    try:
        py_compile.compile(os.path.join(APP, "scripts", _b), doraise=True)
    except Exception as _e:
        _compile_ok = False
        print("    compile KO:", _b, repr(_e)[:80])
ok(_compile_ok, f"les {len(_bancs)} bancs compilent")
try:
    py_compile.compile(os.path.join(APP, "views", "view_espace_membre.py"),
                       doraise=True)
    ok(True, "view_espace_membre.py compile")
except Exception as _e:
    ok(False, f"view_espace_membre.py compile — {repr(_e)[:80]}")

print(f"\n═══════════════════════════════════════════════")
print(f"  BANC v7.27.5 : {_OK} ✅ / {len(_ERR)} ❌")
if _ERR:
    print("  Échecs :")
    for _e in _ERR:
        print("   -", _e)
print(f"═══════════════════════════════════════════════")
sys.exit(1 if _ERR else 0)
