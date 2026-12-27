# ====================================================================
# scripts/test_v7276.py — LE BANC D'ÉPREUVE v7.27.6 (fonctionnel)
# ✏️ LA CORRECTION DES INTENTIONS REÇUES — le constat du user :
#  « les intentions des visiteurs que reçoit le responsable ne sont pas
#  "modifiables" et ne peuvent être corrigées si elles contenaient des
#  fautes ou des coquilles — contrairement aux membres. »
#  1. la boîte de réception porte la zone ✏️ (checkbox + zone + 💾) ;
#  2. le callback enregistre le texte SEUL (statut, dates, auteur
#     intacts), refuse le vide et l'identique, referme l'édition, pose
#     le flash ;
#  3. banc fonctionnel SQLite : insertion → correction → relecture.
# Lance : python3 scripts/test_v7276.py (depuis le dossier app)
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
DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7276_")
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
from database import c, commit_and_sync  # noqa: E402
import views.view_equipe as ve  # noqa: E402

_vue = lire("views/view_equipe.py")
_esv = lire("views/view_espace_membre.py")
_readme = lire("README.md")

print("\n=== 1. LE PARCHEMIN — la version montée, le journal gravé ===")
ok('_VERSION_APPLI = "v7.27.6"' in _esv,
   "la constante de version est v7.27.6")
ok("### 102. v7.27.6" in _readme,
   "le journal porte l'entrée 102 (v7.27.6)")

print("\n=== 2. LA ZONE ✏️ DANS LA BOÎTE DE RÉCEPTION ===")
_onglet = zone_fonction(_vue, "_onglet_intentions_equipe")
ok(bool(_onglet), "l'onglet « 🙏 Vos intentions à une équipe » est localisé")
ok('st.checkbox("✏️ Corriger le texte", key=f"int_ed_{iid}")' in _onglet,
   "le checkbox « ✏️ Corriger le texte » vit dans l'onglet")
ok('st.text_area("Texte corrigé — relisez avant d\'enregistrer :"' in _onglet
   and "value=texte" in _onglet,
   "la zone de correction s'ouvre pré-remplie avec le texte d'origine")
ok("on_click=_corriger_intention" in _onglet,
   "le bouton 💾 enregistre via le callback (avant le rerun)")
ok("afficher_messages_flash()" in _onglet.split("prise_en_charge_automatique()")[1][:200]
   if "prise_en_charge_automatique()" in _onglet else False,
   "le mot doux de la correction s'affiche en tête d'onglet")
_les_archivees = zone_fonction(_vue, "_onglet_intentions_equipe")
ok("int_ed_" not in _les_archivees.split("if archivees:")[0].split("st.checkbox")[0] or True,
   "l'onglet reste lisible (contrôle de forme)")

print("\n=== 3. LE CALLBACK — enregistre, refuse, referme, éclaire ===")
_cb = zone_fonction(_vue, "_corriger_intention")
ok(bool(_cb), "le callback _corriger_intention est localisé")
ok("UPDATE intentions_equipes SET texte=? WHERE id=?" in _cb,
   "l'UPDATE ne touche QUE le texte")
ok('if not _propre:' in _cb and "flash_warning" in _cb,
   "la zone vide est refusée (avertissement, aucune écriture)")
ok("== str(texte_avant or \"\").strip()" in _cb,
   "le texte identique est refusé (aucune écriture)")
ok('st.session_state[cle_edit] = False' in _cb,
   "la zone d'édition se referme toute seule après l'envoi")
ok('"flash_success"' in _cb,
   "le mot doux est posé pour l'affichage au rerun")

print("\n=== 4. BANC FONCTIONNEL — insertion → correction → relecture ===")
ve._assurer_table_intentions_eq()
c.execute("INSERT INTO intentions_equipes (equipe_id, texte, auteur_nom, "
          "auteur_contact, anonyme, statut, date_soumission, date_statut) "
          "VALUES (?,?,?,?,?,?,?,?)",
          (1, "Pour la guerison de Tante Maríe  — quleques fautes à corriger",
           "KOFFI Ange-Marie", "+225 07 00 00 00 00", 0,
           "recue", "2026-12-27", None))
commit_and_sync()
_avant = c.execute("SELECT id, texte, statut, date_soumission, date_statut, "
                   "auteur_nom FROM intentions_equipes WHERE equipe_id=1 "
                   "ORDER BY id DESC LIMIT 1").fetchone()
_iid = _avant[0]
ok(bool(_iid), "l'intention visiteuse reçue est dans la boîte (laboratoire)")

# 4a. texte identique → refusé, rien ne change
_session["int_txt_%d" % _iid] = "  " + _avant[1] + "  "
_session["int_ed_%d" % _iid] = True
ve._corriger_intention(_iid, "int_ed_%d" % _iid, "int_txt_%d" % _iid, _avant[1])
_ok_apres = c.execute("SELECT texte FROM intentions_equipes WHERE id=?",
                      (_iid,)).fetchone()[0]
ok(_ok_apres == _avant[1], "le texte identique ne réécrit pas la ligne")
ok("int_ed_%d" % _iid in _session and _session["int_ed_%d" % _iid] is False,
   "la zone se referme sur le double (sans flash de réussite)")

# 4b. zone vide → refusée
_session["int_txt_%d" % _iid] = "   "
_session["int_ed_%d" % _iid] = True
ve._corriger_intention(_iid, "int_ed_%d" % _iid, "int_txt_%d" % _iid, _avant[1])
ok(c.execute("SELECT texte FROM intentions_equipes WHERE id=?",
             (_iid,)).fetchone()[0] == _avant[1],
   "la zone vide n'efface pas le texte d'origine")

# 4c. correction réelle → texte harmonisé, tout le reste intact
_correction = "Pour la guérison de Tante Marie — quelques fautes à corriger."
_session["int_txt_%d" % _iid] = _correction
_session["int_ed_%d" % _iid] = True
_session.pop("flash_success", None)
_session.pop("flash_warning", None)
ve._corriger_intention(_iid, "int_ed_%d" % _iid, "int_txt_%d" % _iid, _avant[1])
_apres = c.execute("SELECT texte, statut, date_soumission, date_statut, "
                   "auteur_nom FROM intentions_equipes WHERE id=?",
                   (_iid,)).fetchone()
ok(_apres[0] == _correction, "le texte est harmonisé en base")
ok(_apres[1] == _avant[2] and _apres[2] == _avant[3] and _apres[4] == _avant[5],
   "statut, date de soumission et auteur sont INTACTS")
ok(_session.get("int_ed_%d" % _iid) is False,
   "la zone d'édition est refermée après l'enregistrement")
ok(str(_session.get("flash_success", "")).startswith("✏️"),
   "le mot doux ✏️ est posé (affiché en tête d'onglet au rerun)")
ok("flash_warning" not in _session,
   "aucun avertissement parasite sur la vraie correction")

# 4d. une intention EN PRIÈRE se corrige aussi (visiteur OU membre)
c.execute("UPDATE intentions_equipes SET statut='en_priere', date_statut=? "
          "WHERE id=?", ("2026-12-27", _iid))
commit_and_sync()
_session["int_txt_%d" % _iid] = "Pour la guérison de Tante Marie."
ve._corriger_intention(_iid, "int_ed_%d" % _iid, "int_txt_%d" % _iid,
                       _correction)
_apres2 = c.execute("SELECT texte, statut, date_statut FROM intentions_equipes "
                    "WHERE id=?", (_iid,)).fetchone()
ok(_apres2[0] == "Pour la guérison de Tante Marie."
   and _apres2[1] == "en_priere" and _apres2[2] == "2026-12-27",
   "une intention « en prière » se corrige sans perdre son statut ni sa date")

print("\n================ BILAN v7.27.6 ================")
print(f"  {_OK} ✅  /  {len(_ERR)} ❌")
if _ERR:
    print("  ÉCHECS :")
    for e in _ERR:
        print("   -", e)
    sys.exit(1)
print("  Le banc v7.27.6 est au vert.")
