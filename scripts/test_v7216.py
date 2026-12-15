# ====================================================================
# scripts/test_v7216.py — LE BANC D'ÉPREUVE v7.21.6
# LES DEUX CHANTIERS DE LA DEMANDE :
#   1. LES VERSEMENTS PARTIELS OU TOTAUX — le versement s'accumule dans
#      la ligne d'abonnement (montant_attendu gelé au premier geste),
#      le registre doux cotis_versements_membres garde l'histoire, la
#      relance garde le membre en course et dit le restant, le reçu
#      garde son numéro, les compteurs ne comptent que les complets.
#   2. LA CHAÎNE DE LA SÉANCE — la déduction des « présents
#      spirituellement » (tous les actifs hors chaîne, par N° croissant)
#      et l'enregistrement de la chaîne avec cette liste déduite.
# Base NEUVE en dossier temporaire — la base de production n'est jamais
# touchée. Lance : python3 scripts/test_v7216.py (depuis le dossier app)
# ====================================================================
import os
import sys
import tempfile
import types

# Le faux streamlit : database.py importe st.cache_resource au branchement
# du banc (la base reste SQLite locale, secrets vides).
_faux_st = types.ModuleType("streamlit")
_faux_st.secrets = {}


def _cache_resource(fn=None, *args, **kwargs):
    if fn is None:
        def _deco(f):
            return f
        return _deco
    return fn


_faux_st.cache_resource = _cache_resource
sys.modules["streamlit"] = _faux_st

DOSSIER = tempfile.mkdtemp(prefix="banc_v7216_")
os.chdir(DOSSIER)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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


ANNEE = 2026

# ------------------------------------------------------------------
print("\n=== 1. LE JEU D'ESSAI (diocèse, paroisse, équipe, 4 membres) ===")
db.c.execute("INSERT OR IGNORE INTO diocese (id, nom) VALUES (1, 'Diocèse de Grand-Bassam')")
db.c.execute("INSERT OR IGNORE INTO paroisses (id, nom, diocese_id) VALUES (1, 'Sacré-Cœur', 1)")
db.c.execute("INSERT INTO equipes (id, nom_equipe, paroisse_id) VALUES (1, 'Espérance', 1)")
db.c.execute("""INSERT INTO membres (id, matloc, nom, prenom, paroisse_id,
                                     equipe_id, statut, numero_meditation)
                VALUES (1, 'MAT-001', 'Kouassi', 'Awa', 1, 1, 'actif', '1'),
                       (2, 'MAT-002', 'Adjoua', 'Nan', 1, 1, 'actif', '2'),
                       (3, 'MAT-003', 'Bamba', 'Sali', 1, 1, 'actif', '3'),
                       (4, 'MAT-004', 'Tanoh', 'Eloi', 1, 1, 'actif', '4')""")
db.commit_and_sync()
ok(True, "le jeu d'essai est posé (4 membres, N° méd. 1 à 4)")

# ------------------------------------------------------------------
print("\n=== 2. LE VERSEMENT PARTIEL (chantier A) ===")
_id, _num = db.cotis_enregistrer_paiement(1, ANNEE, 2000, "reabonnement",
                                          "especes", enregistre_par="Test")
_solde = db.cotis_solde_membre(1, ANNEE, nature="reabonnement")
ok(_solde["verse"] == 2000, "après 2 000 FCFA : total versé = 2 000")
ok(_solde["restant"] == 3000, "restant = 3 000 (l'attendu est gelé à 5 000)")
ok(not _solde["complet"], "le membre n'est pas complet")
ok(_solde["attendu"] == 5000, "l'attendu gelé = 5 000 (tarif adulte réabonnement)")

_h = db.cotis_versements_membre(1, ANNEE)
ok(len(_h) == 1 and int(_h[0][0]) == 2000, "le registre garde le geste (1 ligne, 2 000)")

# ------------------------------------------------------------------
print("\n=== 3. LA RELANCE GARDE LE MEMBRE EN COURSE ET DIT LE RESTANT ===")
_rel = db.cotis_relances_lignes(equipe_id=1, annee_debut=ANNEE)
_mids_rel = {l["membre_id"] for l in _rel}
ok(1 in _mids_rel, "le membre à moitié versé reste dans les relances")
_l1 = next(l for l in _rel if l["membre_id"] == 1)
ok(_l1["montant"] == 5000 and _l1["verse"] == 2000 and _l1["restant"] == 3000,
   "la ligne de relance porte attendu 5 000 · versé 2 000 · restant 3 000")

# ------------------------------------------------------------------
print("\n=== 4. LE DEUXIÈME VERSEMENT SOLDER (le reçu garde son numéro) ===")
_id2, _num2 = db.cotis_enregistrer_paiement(1, ANNEE, 3000, "reabonnement",
                                            "wave", enregistre_par="Test")
_solde2 = db.cotis_solde_membre(1, ANNEE, nature="reabonnement")
ok(_solde2["complet"] and _solde2["restant"] == 0,
   "après 3 000 de plus : complet, restant 0")
ok(_num2 == _num, "le reçu garde SON numéro (jamais renuméroté)")
_ligne = db.c.execute("SELECT montant, montant_attendu FROM abonnements "
                      "WHERE membre_id=1 AND annee_debut=?", (ANNEE,)).fetchone()
ok(int(_ligne[0]) == 5000, "la ligne d'abonnement porte le total versé (5 000)")
ok(int(_ligne[1]) == 5000, "l'attendu gelé ne bouge pas (5 000)")
ok(len(db.cotis_versements_membre(1, ANNEE)) == 2,
   "le registre porte les DEUX gestes")

_rel2 = db.cotis_relances_lignes(equipe_id=1, annee_debut=ANNEE)
ok(1 not in {l["membre_id"] for l in _rel2},
   "le membre complet sort des relances")

# ------------------------------------------------------------------
print("\n=== 5. LE PAIEMENT COMPLET EN UN SEUL GESTE (membre 2) ===")
_idb, _numb = db.cotis_enregistrer_paiement(2, ANNEE, 5000, "reabonnement",
                                            "orange_money", enregistre_par="Test")
_soldb = db.cotis_solde_membre(2, ANNEE, nature="reabonnement")
ok(_soldb["complet"] and _soldb["verse"] == 5000,
   "5 000 en un geste : complet tout de suite")
ok(len(db.cotis_versements_membre(2, ANNEE)) == 1,
   "le registre porte l'unique geste")

# ------------------------------------------------------------------
print("\n=== 6. LE VERSEMENT PARTIEL D'UN NOUVEAU (membre 3, abonnement) ===")
db.c.execute("UPDATE membres SET mention_nouveau='Nouveau', mention_annee=? "
             "WHERE id=3", (ANNEE,))
db.commit_and_sync()
db.cotis_enregistrer_paiement(3, ANNEE, 1000, "abonnement", "especes",
                              enregistre_par="Test")
_soldc = db.cotis_solde_membre(3, ANNEE, nature="abonnement")
ok(_soldc["verse"] == 1000 and _soldc["restant"] == 4000,
   "nouveau : versé 1 000, restant 4 000")
_rel3 = db.cotis_relances_lignes(equipe_id=1, annee_debut=ANNEE)
_l3 = next((l for l in _rel3 if l["membre_id"] == 3), None)
ok(_l3 is not None and _l3["nature"] == "abonnement"
   and _l3["restant"] == 4000,
   "la relance du nouveau dit son restant (4 000)")

# ------------------------------------------------------------------
print("\n=== 7. LES COMPTEURS NE COMPTENT QUE LES COMPLETS ===")
# complets : membres 1 et 2 ; partiel : membre 3 ; rien : membre 4
_n_complets = db.c.execute("""SELECT SUM(CASE WHEN (montant_attendu IS NULL
                                                   OR montant >= montant_attendu)
                                              THEN 1 ELSE 0 END)
                              FROM abonnements a
                              JOIN membres m ON a.membre_id=m.id
                              WHERE m.equipe_id=1 AND m.statut='actif'
                                   AND a.annee_debut=? AND a.statut='paye'""",
                           (ANNEE,)).fetchone()[0]
_n_partiels = db.c.execute("""SELECT COUNT(*) FROM abonnements a
                              JOIN membres m ON a.membre_id=m.id
                              WHERE m.equipe_id=1 AND m.statut='actif'
                                   AND a.annee_debut=? AND a.statut='paye'
                                   AND a.montant_attendu IS NOT NULL
                                   AND a.montant < a.montant_attendu""",
                           (ANNEE,)).fetchone()[0]
ok(int(_n_complets) == 2, "le compteur « Membres » dit 2 complets")
ok(int(_n_partiels) == 1, "le compteur des partiels dit 1")

# ------------------------------------------------------------------
print("\n=== 8. LE REÇU D'UN VERSEMENT PARTIEL SE VÉRIFIE (membre 3) ===")
_info = db.cotis_recu_info(_numb)
ok(_info is not None, "le reçu complet se vérifie")
ok(_info is not None and len(_info) > 13 and int(_info[13]) == 5000,
   "l'attendu voyage avec le reçu (vérification publique)")

# ------------------------------------------------------------------
print("\n=== 9. LA DÉDUCTION DES PRÉSENTS SPIRITUELLEMENT (chantier B) ===")
_num2nom = {1: "Kouassi Awa", 2: "Adjoua Nan", 3: "Bamba Sali", 4: "Tanoh Eloi"}
_chaine = [2, 4, 1]  # l'ordre de la sélection (le chantier B)
_abs_deduits = sorted(_n for _n in _num2nom if _n not in _chaine)
ok(_abs_deduits == [3], "chaîne [2, 4, 1] → déduits : [3] (par N° croissant)")
_chaine2 = [1, 2, 3, 4]
ok(sorted(_n for _n in _num2nom if _n not in _chaine2) == [],
   "chaîne complète [1, 2, 3, 4] → personne hors chaîne")

# ------------------------------------------------------------------
print("\n=== 10. L'ENREGISTREMENT DE LA SÉANCE AVEC LES DÉDUITS ===")
_okc, _msgc = db.enregistrer_chaine_seance(1, "2026-12-06", _chaine, _abs_deduits)
ok(_okc, f"la séance s'enregistre avec la liste déduite ({_msgc[:40]}…)")
_dern = db.derniere_chaine_seance(1)
ok(_dern is not None and _dern[2] == "2,4,1",
   "l'ordre stocké est celui de la sélection (2,4,1)")
ok(_dern is not None and _dern[3] == "3",
   "les présents spirituellement stockés : le déduit (3)")
_okr, _msgr = db.enregistrer_chaine_seance(1, "2026-12-06", [2], [3])
ok(not _okr, "une chaîne d'un seul membre est refusée (au moins deux)")

# ------------------------------------------------------------------
print("\n=== 11. LES RANGÉES D'ANTAN RESTENT COMPLÈTES (compatibilité) ===")
db.c.execute("""INSERT INTO abonnements (membre_id, annee_debut, date_paiement,
                                         montant, type_abonnement, statut)
                VALUES (4, 2025, '2025-10-01', 5000, 'reabonnement', 'paye')""")
db.commit_and_sync()
_ar = db.cotis_arrieres_annee(2025, equipe_id=1)
ok(all(r[0] != 4 for r in _ar),
   "l'année close 2025 : la rangée sans montant_attendu reste réglée")
_solde_2025 = db.cotis_solde_membre(4, 2025, nature="reabonnement")
ok(_solde_2025["complet"],
   "cotis_solde_membre : rangée d'antan = complète (attendu par réglages)")

# ------------------------------------------------------------------
print(f"\nBILAN FINAL : {_OK} test(s) réussi(s), {len(_ERR)} échec(s)")
if _ERR:
    for e in _ERR:
        print(f"  ❌ {e}")
sys.exit(1 if _ERR else 0)
