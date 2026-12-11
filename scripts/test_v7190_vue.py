# ====================================================================
# scripts/test_v7190_vue.py — LE BANC D'ÉPREUVE VUE v7.19.0 (AppTest)
# Les MAISONS des trésoreries se rendent sans exception avec les additifs :
# la note de la maison au mot juste, le bloc « 💼 Versements des équipes »
# chez la paroisse et le diocèse, le formulaire du trésorier dans la caisse
# d'équipe, et le bloc ✋ de la paroisse (les deux niveaux + la règle 3).
# Base NEUVE en dossier temporaire — la production n'est jamais touchée.
# Lance : python3 scripts/test_v7190_vue.py (depuis le dossier app)
# ====================================================================
import os
import sys
import tempfile

DOSSIER = tempfile.mkdtemp(prefix="banc_vue_v7190_")
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(DOSSIER)
sys.path.insert(0, APP)

from streamlit.testing.v1 import AppTest  # noqa: E402
import database as db  # noqa: E402

db.init_tables_and_migrations()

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


def _texte(at):
    """TOUT le texte rendu par la vue (valeurs et labels des éléments)."""
    _parts = []
    for _famille in (at.markdown, at.caption, at.info, at.success,
                     at.warning, at.error, at.title, at.header,
                     at.subheader, at.radio, at.selectbox, at.button,
                     at.number_input, at.text_input, at.multiselect):
        for _el in _famille:
            _parts.append(str(getattr(_el, "value", "") or ""))
            _parts.append(str(getattr(_el, "label", "") or ""))
    return " ".join(_parts)


ANNEE = 2026

# --- le jeu d'essai --------------------------------------------------
db.c.execute("INSERT OR IGNORE INTO diocese (id, nom) VALUES (1, 'Diocèse de Grand-Bassam')")
db.c.execute("INSERT OR IGNORE INTO paroisses (id, nom, diocese_id) VALUES (1, 'Sacré-Cœur', 1)")
db.c.execute("INSERT INTO equipes (id, nom_equipe, paroisse_id) VALUES (1, 'Espérance', 1)")
db.c.execute("""INSERT INTO membres (id, matloc, nom, prenom, paroisse_id,
                                     equipe_id, statut)
                VALUES (1, 'MAT-001', 'Kouassi', 'Awa', 1, 1, 'actif')""")
db.c.execute("""INSERT INTO utilisateurs (username, password, role,
                                          diocese_id, paroisse_id, equipe_id)
                VALUES ('resp-par', 'x', 'paroisse', NULL, 1, NULL),
                       ('tres-eq', 'x', 'tresorier', NULL, NULL, 1),
                       ('tres-par', 'x', 'tresorier_paroisse', NULL, 1, NULL),
                       ('tres-dio', 'x', 'tresorier_diocese', 1, NULL, NULL)""")
db.commit_and_sync()

from datetime import date  # noqa: E402

# une déclaration d'équipe vers le diocèse (attente) + une vers la paroisse
db.cotis_ve_poser(1, ANNEE, 50000, "wave", "diocese",
                  precision="Contribution diocésaine", declare_par="tres-eq")
db.cotis_ve_poser(1, ANNEE, 25000, "wave", "paroisse",
                  precision="Contribution paroissiale", declare_par="tres-eq")
# une déclaration de membre vers le diocèse (la chaîne complète)
_l = db.cotis_div_enregistrer(1, ANNEE, "speciale", 3000, date.today(),
                              enregistre_par="resp-eq")
db.cotis_div_declare(_l, "wave", destination="diocese")
db.commit_and_sync()


# ------------------------------------------------------------------
# LES MAISONS — chaque wrapper porte ses imports : AppTest.from_function
# sérialise la source et l'exécute dans SON contexte.
# ------------------------------------------------------------------
def _maison_paroisse():
    import sys as _sys
    _sys.path.insert(0, "/home/z/my-project/project/app")
    from views.view_caisse import show_caisse
    show_caisse("paroisse")


def _maison_diocese():
    import sys as _sys
    _sys.path.insert(0, "/home/z/my-project/project/app")
    from views.view_caisse import show_caisse
    show_caisse("diocese")


def _tresorerie_equipe():
    import sys as _sys
    _sys.path.insert(0, "/home/z/my-project/project/app")
    from views.view_equipe import show_equipe
    show_equipe()


def _vue_paroisse():
    import sys as _sys
    _sys.path.insert(0, "/home/z/my-project/project/app")
    from views.view_paroisse import show_paroisse
    show_paroisse()


# ------------------------------------------------------------------
print("\n=== 1. LA CAISSE DE LA PAROISSE (maison « 💰 Versement ») ===")
at = AppTest.from_function(_maison_paroisse)
at.session_state["role"] = "tresorier_paroisse"
at.session_state["paroisse_id"] = 1
at.session_state["username"] = "tres-par"
try:
    at.run(timeout=60)
    ok(not at.exception, "la maison de la paroisse se rend sans exception")
except Exception as e:
    ok(False, f"la maison de la paroisse se rend sans exception ({e})")
_txt = _texte(at)
ok("le ✋ de son responsable d'équipe" in _txt
   and "puis celui du responsable de sa paroisse" in _txt,
   "la note de la maison porte les additifs au mot juste")
ok("Versements des équipes" in _txt,
   "le bloc « 💼 Versements des équipes » campe dans la maison")
ok("Contribution paroissiale" in _txt,
   "le versement direct de l'équipe (paroisse) est visible")

# ------------------------------------------------------------------
print("\n=== 2. LA CAISSE DU DIOCÈSE (le versement n'y est PAS encore) ===")
at2 = AppTest.from_function(_maison_diocese)
at2.session_state["role"] = "tresorier_diocese"
at2.session_state["diocese_id"] = 1
at2.session_state["username"] = "tres-dio"
try:
    at2.run(timeout=60)
    ok(not at2.exception, "la maison du diocèse se rend sans exception")
except Exception as e:
    ok(False, f"la maison du diocèse se rend sans exception ({e})")
_txt2 = _texte(at2)
ok("Contribution diocésaine" not in _txt2,
   "le versement de l'équipe (diocèse, ⏳) N'APPARAÎT PAS avant le ✋")

# ------------------------------------------------------------------
print("\n=== 3. LA TRÉSORERIE D'ÉQUIPE (le formulaire du trésorier) ===")
at3 = AppTest.from_function(_tresorerie_equipe)
at3.session_state["role"] = "tresorier"
at3.session_state["equipe_id"] = 1
at3.session_state["username"] = "tres-eq"
at3.session_state["nav_eq"] = "💼 Trésorerie"
at3.session_state["caisse_onglet"] = "💰 Versement"
try:
    at3.run(timeout=60)
    ok(not at3.exception, "la trésorerie d'équipe se rend sans exception")
except Exception as e:
    ok(False, f"la trésorerie d'équipe se rend sans exception ({e})")
_txt3 = _texte(at3)
ok("Le versement de l'équipe" in _txt3,
   "la section « 💼 Le versement de l'équipe » campe dans la maison")
ok("Contribution diocésaine" in _txt3,
   "la déclaration de l'équipe se voit chez elle")
ok("l'autorisation du responsable de ta" in _txt3,
   "l'état ⏳ se dit au mot juste chez le trésorier")
ok("📮 Déclarer le versement de l'équipe" in _txt3,
   "le bouton de déclaration du trésorier est posé")

# ------------------------------------------------------------------
print("\n=== 4. LA PAROISSE (le bloc ✋ à deux niveaux + la règle 3) ===")
at4 = AppTest.from_function(_vue_paroisse)
at4.session_state["role"] = "paroisse"
at4.session_state["paroisse_id"] = 1
at4.session_state["username"] = "resp-par"
at4.session_state["nav_par"] = "💼 Ressources"
try:
    at4.run(timeout=60)
    ok(not at4.exception, "la vue paroisse se rend sans exception")
except Exception as e:
    ok(False, f"la vue paroisse se rend sans exception ({e})")
_txt4 = _texte(at4)
ok("Autorisations à accorder" in _txt4,
   "le bloc « ✋ Autorisations à accorder » campe chez la paroisse")
ok("Versements déclarés par tes équipes" in _txt4,
   "la partie « 💼 Versements déclarés par tes équipes » est là")
ok("Espérance" in _txt4,
   "le versement de l'équipe Espérance attend le ✋ de la paroisse")

# ------------------------------------------------------------------
print("\n=== 5. L'ACCORD PUIS LA CONFIRMATION (de bout en bout, vue) ===")
_ve = db.cotis_ve_autorisations_attente(1, annee_debut=ANNEE)
ok(len(_ve) == 1 and _ve[0][8] == "Espérance",
   "la paroisse relit UNE demande d'équipe (règle 3)")
ok(db.cotis_ve_autorisation_accorder(_ve[0][0], accode_par := "resp-par"),
   "le ✋ paroissial est posé")
at5 = AppTest.from_function(_maison_diocese)
at5.session_state["role"] = "tresorier_diocese"
at5.session_state["diocese_id"] = 1
at5.session_state["username"] = "tres-dio"
try:
    at5.run(timeout=60)
    ok(not at5.exception, "la maison du diocèse se rend à nouveau sans exception")
except Exception as e:
    ok(False, f"la maison du diocèse se rend à nouveau sans exception ({e})")
_txt5 = _texte(at5)
ok("Contribution diocésaine" in _txt5,
   "le versement de l'équipe PARAÎT chez le diocèse après le ✋")

# ------------------------------------------------------------------
print("\n=== 6. LE BADGE DU MEMBRE (la chaîne au mot juste) ===")
from views.view_espace_membre import _suite_declaration_membre  # noqa: E402
ok(_suite_declaration_membre("paroisse", "attente")
   == " — ⏳ l'autorisation de ta responsable d'équipe attend : "
      "la caisse de la paroisse confirmera après son ✋",
   "vers la paroisse : l'attente de l'équipe se dit")
ok(_suite_declaration_membre("diocese", "attente")
   == " — ⏳ l'autorisation de ta responsable d'équipe attend : "
      "le responsable de ta paroisse puis la caisse du "
      "diocèse suivront après",
   "vers le diocèse : la chaîne se dit dès la première porte")
ok(_suite_declaration_membre("diocese", "accordee", "attente")
   == " — ⏳ l'autorisation du responsable de ta paroisse "
      "attend : la caisse du diocèse confirmera après son ✋",
   "vers le diocèse : la porte paroissiale armée se dit")
ok(_suite_declaration_membre("diocese", "accordee", "accordee")
   == " — ✋ autorisée : la caisse du diocèse confirmera",
   "vers le diocèse : l'accord complet se dit")
ok(_suite_declaration_membre("equipe", None)
   == " — ta responsable d'équipe confirme",
   "chez soi : le mot d'antan reste")

# ------------------------------------------------------------------
print(f"\n{'=' * 60}")
print(f"BANC VUE v7.19.0 — {_OK} ✅ / {len(_ERR)} ❌")
if _ERR:
    print("ÉCHECS :")
    for _e in _ERR:
        print(f"  - {_e}")
    sys.exit(1)
print("Les maisons des trésoreries rendent les additifs. 🕊️")
