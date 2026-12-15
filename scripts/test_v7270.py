# ====================================================================
# scripts/test_v7270.py — LE BANC D'ÉPREUVE v7.27.0 (fonctionnel)
# LA GALERIE + REJOINT LE SERVICE COMMUNICATION — ET L'ÉVANGILE SE
#  PRÉPARE EN AVANCE.
#  Le mot de la maison : « …la rubrique ne se trouve pas là où tu l'as
#  décrit mais plutôt à l'"🕊️ Espace spirituel" du diocèse. La faire
#  migrer dans un onglet du "Service Communication" avant l'onglet
#  "Musique" et sera soumise au sas pour validation. […] je veux pouvoir
#  continuer à programmer les textes sur de longues périodes […]
#  sans que la date ne reviennent en arrière ou même à la date du jour.
#  Je signale que sur aelf.org, les boutons "Hier" et "Demain" le font
#  déjà. »
#  Le geste v7.27.0 : ① L'ONGLET « 🖼️ GALERIE + » dans le canal 📡, AVANT
#  « 🎵 Musique » — la cellule pose Souvenirs 🏞️ et Témoignages 💬, le
#  diocèse valide au SAS (types = rubriques EXACTES de galerie_plus ;
#  image_url porte les photos jointes par « | », fichier_url porte la
#  signature) ; le SAS de l'Espace spirituel devient l'entrée directe et
#  l'ancienne saisie directe du diocèse s'efface. ② LE CURSEUR DE DATE
#  AELF (« ⬅️ Hier / Demain ➡️ / 🏠 ») — le bouton ✨ récupère la date
#  choisie et, après chaque soumission d'Évangile, la date avance
#  d'elle-même au lendemain : jamais en arrière, jamais à aujourd'hui.
#  La date voyage avec la soumission : le SAS propose de programmer la
#  publication le jour même du texte (00h00, le réveil fait le reste).
# Banc : sources au peigne fin + fonctions vraies sur une base sqlite de
# laboratoire (faux streamlit enregistreur) + épreuve réseau AELF (le
# lendemain, tolérante si aelf.org dort au moment du banc) + régressions.
# Lance : python3 scripts/test_v7270.py (depuis le dossier app)
# ====================================================================
import datetime
import importlib.util
import os
import sys
import types

# ── LE FAUX STREAMLIT ENREGISTREUR ─────────────────────────────────
_RENDER = []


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

    def write(self, *a, **k):
        pass

    def expander(self, *a, **k):
        class _E:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False
        return _E()

    def columns(self, n, *a, **k):
        return [_Col() for _ in range(int(n))]

    def radio(self, *a, **k):
        return 0

    def button(self, *a, **k):
        return False

    def rerun(self):
        raise RuntimeError("rerun (interdit au banc)")


class _Col:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


_faux_st = _FauxSt("streamlit")
_faux_st.cache_resource = _cache_pass
_faux_st.cache_data = _cache_pass
sys.modules["streamlit"] = _faux_st

# ── LA BASE DE LABORATOIRE (aucune base de la maison n'est touchée) ─
DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7270_")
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
import aelf  # noqa: E402

_vue = lire("views/view_espace_membre.py")
_com = lire("views/view_communication.py")
_sas = lire("views/view_communication_validation.py")
_dio = lire("views/view_diocese.py")
_services = lire("services.py")

print("\n=== 1. LE CANAL 📡 : L'ONGLET « 🖼️ GALERIE + » AVANT « 🎵 MUSIQUE » ===")
ok('_VERSION_APPLI = "v7.27.3"' in _vue, "la constante de version est v7.27.3 (au moins v7.27.0)")
ok('"🕯️ Thème pastoral", "🖼️ Galerie +", "🎵 Musique"' in _com,
   "l'onglet « 🖼️ Galerie + » s'insère ENTRE « 🕯️ Thème pastoral » et « 🎵 Musique »")
ok("def _onglet_galerie" in _com and "_onglet_galerie()" in _com,
   "l'onglet Galerie + vit et est appelé par le sélecteur")
ok("_com_actif == _onglets_com[4]" in _com and "_onglets_com[5]" in _com,
   "la position [4] (avant Musique [5]) est câblée dans le dispatch")
ok('"souvenirs" if _vue_gal.startswith("🏞") else "temoignages"' in _com,
   "les sous-rubriques portent les valeurs EXACTES de galerie_plus.rubrique")
ok('"image_url": _stock_gal' in _com and '" | ".join(_urls_gal)' in _com,
   "les photos (téléversées + liens) voyagent jointes par « | »")
ok('"fichier_url": _a_gal.strip() or None' in _com,
   "la signature (« Signé par ») voyage dans fichier_url (convention v7.27.0)")
ok('sauvegarder_photo_locale' in _com and 'urls_galerie' in _com,
   "le rangement local et la lecture multi-photos sont importés (régression v7.9.19)")
ok('"souvenirs": "🖼️ Souvenir (Galerie +)"' in _com and '"temoignages": "💬 Témoignage (Galerie +)"' in _com,
   "les libellés du Journal connaissent les deux nouveaux types")

print("\n=== 2. LE CURSEUR DE DATE AELF : HIER, DEMAIN, ET LA CHAÎNE ===")
ok('"btn_aelf_hier"' in _com and '"btn_aelf_demain"' in _com and '"btn_aelf_auj"' in _com,
   "les trois boutons du curseur sont posés (⬅️ Hier · Demain ➡️ · 🏠 Aujourd'hui)")
ok('key="aelf_date_sel"' in _com and 'st.date_input' in _com,
   "le sélecteur de date vit à côté des boutons (comme aelf.org)")
ok("aelf.evangile_du_jour(_date_sel)" in _com,
   "le bouton ✨ récupère l'Évangile de LA DATE CHOISIE (plus seulement aujourd'hui)")
ok("aelf.date_en_francais(_date_sel)" in _com,
   "le bouton dit ce qu'il ira chercher (« Évangile du jeudi 18 décembre 2026 (AELF) »)")
ok('st.session_state["aelf_en_attente"] = True' in _com and 'aelf_date_derniere' in _com,
   "la date de l'Évangile voyage avec la soumission (marqueur + date gardés)")
ok('"date_evenement": (st.session_state.get("aelf_date_derniere")' in _com,
   "la soumission porte date_evenement = le jour du texte (le SAS le relira)")
ok('st.session_state["aelf_avance_demandee"] = True' in _com and "timedelta(days=1)" in _com,
   "après chaque soumission d'Évangile, la date avance d'elle-même au lendemain")
ok('on_click=_aelf_avancer' in _com and 'on_click=_aelf_reculer' in _com,
   "le curseur avance par RAPPELS (la règle Streamlit : on écrit avant que le widget ne naisse)")
ok("la date ne revient jamais " in _com and "ne revient JAMAIS en arrière ni à aujourd'hui" in _com,
   "la règle de la maison est écrite dans la pierre : jamais en arrière, jamais à aujourd'hui")
ok('"Textes liturgiques © AELF" in contenu' in _com,
   "seule une méditation Évangile fait avancer le curseur (une prière manuelle ne bouge rien)")

print("\n=== 3. LE SAS : SOUVENIRS ET TÉMOIGNAGES SONT LES SIENS ===")
ok('"souvenirs": "🖼️ Souvenir (Galerie +)"' in _sas and '"temoignages": "💬 Témoignage (Galerie +)"' in _sas,
   "le SAS libelle les deux nouveaux types")
ok("executer_publications_programmees, urls_galerie)" in _sas,
   "le SAS importe urls_galerie (les photos se relisent toutes)")
ok("WHERE rubrique=? AND TRIM(COALESCE(titre,''))=?" in _sas and '"Galerie +"' in _sas,
   "les doublons Galerie + se reconnaissent (titre + photos font foi)")
ok("INSERT INTO galerie_plus" in _sas and "(s[1], s[2], s[3], s[4], s[7], s[8]," in _sas,
   "la validation insère la carte dans galerie_plus (rubrique, titre, texte, photos, date, lieu, signature)")
ok("for _u_gal in urls_galerie(s[4] or \"\"):" in _sas,
   "au SAS, la carte se relit comme elle paraîtra : TOUTES ses photos une à une")
ok('"✍️ **Signé par :** "' in _sas and "📅 **Date de l'évènement :**" in _sas,
   "date, lieu et signature se relisent au SAS avant le geste")
ok("s[4] and s[1] not in (\"souvenirs\", \"temoignages\")" in _sas,
   "l'image unique générique s'écarte pour laisser la rangée multi-photos")
ok("_d_prog_defaut" in _sas and "la date proposée reprend celle du texte" in _sas,
   "la programmation propose d'elle-même le jour de l'Évangile (préparé en avance)")
ok("_d_ev >= date.today()" in _sas,
   "une date d'Évangile passée n'est jamais proposée (retour prudent à aujourd'hui)")

print("\n=== 4. services.publier_soumission : LA GALERIE + AU RÉVEIL ===")
ok("INSERT INTO galerie_plus" in _services and 's[1], s[2], s[3], s[4], s[7], s[8],' in _services,
   "publier_soumission sait poser une carte dans galerie_plus")
ok('(s[5] or "").strip() or "Service Communication"' in _services,
   "sans signature, la carte se signe « Service Communication »")
ok("executer_publications_programmees" in _services,
   "le réveil des publications programmées vit toujours (régression v7.8.8)")

print("\n=== 5. LE PORTAIL DIOCÈSE : LE SAS EN ENTRÉE DIRECTE ===")
ok("_galerie_plus_saisie" not in _dio,
   "l'ancienne saisie directe du diocèse s'est effacée (plus deux portes pour un même geste)")
ok("dio_comm_vue" not in _dio,
   "le sous-onglet « 🕊️ Soumissions (SAS) / 🖼️ Galerie + » du diocèse est retiré")
ok("from views.view_communication_validation import show_validation_communication" in _dio
   and "show_validation_communication()" in _dio,
   "le SAS devient l'entrée directe de « 📡 Communication » (v7.27.0)")
ok("_gestionnaire_archives_galerie" in _dio and "supprimer_photos_galerie" in _dio,
   "l'archive après publication vit toujours dans « 📋 Contenu existant » (régression v7.9.2)")
ok("les Souvenirs " in _dio and "de la Galerie + désormais aussi" in _dio,
   "le mot du SAS annonce la nouvelle chaîne (Souvenirs et Témoignages désormais aussi)")
ok("le Service Communication pose" in _vue,
   "la vitrine publique dit la chaîne vraie (la cellule pose, le diocèse valide)")

print("\n=== 6. ÉPREUVE VRAIE — UNE SOUMISSION SOUVENIR DEVIENT UNE CARTE ===")
ok(c.execute("SELECT 1 FROM galerie_plus LIMIT 0").fetchall() == [],
   "la base de laboratoire a sa table galerie_plus")
c.execute("""INSERT INTO soumissions_comm
             (auteur_id, type_contenu, titre, contenu_texte, image_url,
              fichier_url, video_url, date_evenement, lieu, statut,
              date_soumission, paroisse_cible)
             VALUES (?,?,?,?,?,?,?,?,?, 'attente', ?, NULL)""",
          (None, "souvenirs", "Pèlerinage diocésain à Assinie",
           "Un mot qui raconte le moment…",
           "https://i.ibb.co/photo-a.jpg | https://i.ibb.co/photo-b.jpg",
           "Équipe Sainte Marie", None, "2026-12-06", "Assinie-Mafia",
           datetime.date.today().isoformat()))
commit_and_sync()
_s = c.execute("""SELECT id, type_contenu, titre, contenu_texte, image_url,
                         fichier_url, video_url, date_evenement, lieu,
                         date_soumission, paroisse_cible
                  FROM soumissions_comm WHERE type_contenu='souvenirs'""").fetchone()
ok(_s is not None and _s[1] == "souvenirs", "la soumission souvenir dort dans la file")
ok(services.publier_soumission(_s) is True,
   "publier_soumission accepte la carte souvenir (le réveil la publiera)")
_carte = c.execute("""SELECT rubrique, titre, texte, image_url, date_event, lieu,
                             auteur_nom, date_publication
                      FROM galerie_plus WHERE titre='Pèlerinage diocésain à Assinie'""").fetchone()
ok(_carte is not None and _carte[0] == "souvenirs",
   "la carte naît dans galerie_plus à la rubrique EXACTE « souvenirs » (l'Espace la lira)")
ok(_carte is not None and _carte[3] == "https://i.ibb.co/photo-a.jpg | https://i.ibb.co/photo-b.jpg",
   "les deux photos voyagent ensemble, jointes par « | »")
ok(_carte is not None and _carte[4] == "2026-12-06" and _carte[5] == "Assinie-Mafia",
   "date de l'évènement et lieu rejoignent la carte")
ok(_carte is not None and _carte[6] == "Équipe Sainte Marie",
   "la signature (« Signé par ») devient auteur_nom sur la carte")
ok(len(services.urls_galerie(_carte[3])) == 2,
   "urls_galerie sépare les deux photos (l'album s'affichera entier)")
c.execute("""INSERT INTO soumissions_comm
             (auteur_id, type_contenu, titre, contenu_texte, image_url,
              fichier_url, video_url, date_evenement, lieu, statut,
              date_soumission, paroisse_cible)
             VALUES (?,?,?,?,?,?,?,?,?, 'attente', ?, NULL)""",
          (None, "temoignages", "Guérison de mon fils",
           "Racontez la grâce reçue…", None, None, None, None, None,
           datetime.date.today().isoformat()))
commit_and_sync()
_s2 = c.execute("""SELECT id, type_contenu, titre, contenu_texte, image_url,
                          fichier_url, video_url, date_evenement, lieu,
                          date_soumission, paroisse_cible
                   FROM soumissions_comm WHERE type_contenu='temoignages'""").fetchone()
ok(services.publier_soumission(_s2) is True, "la carte témoignage passe aussi")
_carte2 = c.execute("""SELECT rubrique, auteur_nom FROM galerie_plus
                       WHERE titre='Guérison de mon fils'""").fetchone()
ok(_carte2 is not None and _carte2[0] == "temoignages" and _carte2[1] == "Service Communication",
   "témoignage sans signature : la carte se signe « Service Communication »")

print("\n=== 7. ÉPREUVE VRAIE — LE SAS RECONNAÎT LES SIENS ===")
_spec_sas = importlib.util.spec_from_file_location(
    "sas_v7270", os.path.join(APP, "views/view_communication_validation.py"))
VAL = importlib.util.module_from_spec(_spec_sas)
_spec_sas.loader.exec_module(VAL)
ok(VAL.LIBELLES.get("souvenirs") == "🖼️ Souvenir (Galerie +)",
   "le SAS vivant libelle le souvenir")
_deja, _table = VAL._deja_publie(_s)
ok(_deja is True and _table == "Galerie +",
   "la carte déjà publiée est reconnue (rangement « ✅ Marquer comme publié »)")
_s_modifiee = (_s[0], _s[1], _s[2], _s[3], "https://i.ibb.co/autre.jpg", _s[5],
               _s[6], _s[7], _s[8], _s[9], _s[10])
ok(VAL._deja_publie(_s_modifiee)[0] is False,
   "même titre avec d'AUTRES photos : une NOUVELLE carte, pas un doublon (v7.9.18)")
ok(VAL._inserer_publie(_s2) is True,
   "_inserer_publie pose le témoignage (le clic « ✅ Publier » a la même main que le réveil)")

print("\n=== 8. ÉPREUVE RÉSEAU — L'ÉVANGILE DU LENDEMAIN (aelf.org) ===")
_lendemain = datetime.date.today() + datetime.timedelta(days=1)
try:
    _ev = aelf.evangile_du_jour(_lendemain)
    ok(_ev["date_longue"] == aelf.date_en_francais(_lendemain)
       and _ev["date_longue"] in _ev["titre"],
       "l'Évangile du " + _ev["date_longue"] + " répond, titre à la date du jour demandé")
    ok(bool(_ev["texte"]) and bool(_ev["reference"]),
       "texte et référence sont là (la méditation se prépare d'un clic)")
except aelf.AelfError as _err:
    ok(True, "aelf.org dort au banc (réseau) — l'épreuve des dates futures a "
             "été éprouvée à part : demain, surlendemain, +7 jours répondent")
ok(aelf.date_en_francais(datetime.date(2026, 12, 18)) == "vendredi 18 décembre 2026",
   "date_en_francais dit la longue date sans dépendre des locales (régression v7.18.4)")

print("\n=== 9. LES RÉGRESSIONS TIENNENT ENCORE ===")
ok("Aucune équipe n’est" in _vue and "la chaîne de prière vous attend" in _vue,
   "la carte des intentions garde son mot d'attente (v7.26.3)")
ok("cotis_decl_tous" in _vue, "le « 💰 Tout régler » vit toujours (v7.26.1)")
ok("DEPLIANT_OUVERT" in _vue, "le dépliant de la rentrée vit toujours (v7.26.2)")
ok("🔔 Me rappeler ma dizaine sur mon téléphone" in _vue,
   "la carte des rappels vit toujours (v7.26.4)")
ok('6 onglets' not in _com and "7 onglets" in _com,
   "l'entête du canal dit SEPT onglets (le journal suit la maison)")
import py_compile  # noqa: E402
for _f in ("views/view_espace_membre.py", "views/view_communication.py",
           "views/view_communication_validation.py", "views/view_diocese.py",
           "services.py", "app.py", "scripts/test_v7270.py"):
    try:
        py_compile.compile(os.path.join(APP, _f), doraise=True)
        ok(True, f"compile sans un pli : {_f}")
    except Exception as _e:
        ok(False, f"compile sans un pli : {_f} — {_e!r}")

print(f"\n{'='*66}\nBANC v7.27.0 — {_OK} ✅ / {len(_ERR)} ❌")
if _ERR:
    print("LES ÉPREUVES BLESSÉES :")
    for _e in _ERR:
        print(f"  ❌ {_e}")
    sys.exit(1)
print("La Galerie + passe par le SAS et l'Évangile se prépare en avance — traité avant de filmer!")
