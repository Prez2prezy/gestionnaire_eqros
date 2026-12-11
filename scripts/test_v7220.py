# ====================================================================
# scripts/test_v7220.py — LE BANC D'ÉPREUVE v7.22.0
# LES DEUX PRÉCISIONS DE LA MAISON :
#   1. LE VERSEMENT PARTIEL OU TOTAL NE CONCERNE QUE LE MEMBRE QUI PAIE
#      À LA TRÉSORERIE DE SON ÉQUIPE depuis son espace personnel. Pas de
#      versement partiel de membre à paroisse, de membre à diocèse,
#      d'équipe à paroisse, d'équipe à diocèse, de paroisse à diocèse.
#   2. LE VERSEMENT PARTIEL CONCERNE TOUTES LES COTISATIONS adressées au
#      membre dans « 💰 État de mes cotisations » — les lignes du
#      registre (mensuelle, spéciale, évènementielle, extraordinaire)
#      comme l'abonnement — pas seulement « Abonnements - Réabonnement ».
# Base NEUVE en dossier temporaire — la base de production n'est jamais
# touchée. Lance : python3 scripts/test_v7220.py (depuis le dossier app)
# ====================================================================
import os
import sys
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
_faux_st.cache_data = _cache_resource
sys.modules["streamlit"] = _faux_st

DOSSIER = tempfile_dir = __import__("tempfile").mkdtemp(prefix="banc_v7220_")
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

# Les réglages du diocèse : la mensuelle à 1 000, la spéciale à 2 000.
db.cotis_div_parametres_ecrire({"cotis_div_montant_mensuelle": 1000,
                                "cotis_div_montant_speciale": 2000})
ok(db.cotis_div_montant_suggere("mensuelle") == 1000,
   "le tarif de la mensuelle est réglé à 1 000")
ok(db.cotis_div_montant_suggere("speciale") == 2000,
   "le tarif de la spéciale est réglé à 2 000")

# ------------------------------------------------------------------
print("\n=== 2. UNE LIGNE DUE — LA SPÉCIALE EXPÉDIÉE AU MEMBRE 1 ===")
_n = db.cotis_div_envoyer_groupe([1], ANNEE, "speciale", 2000,
                                 date_versement="2026-12-01",
                                 enregistre_par="Trésorière",
                                 precision="Épiphanie")
ok(_n == 1, "l'expédition pose UNE ligne « ⏳ à régler »")
_l1 = db.cotis_div_lignes(1, ANNEE)[0]
ok(_l1[2] == 2000 and not _l1[8], "la ligne porte 2 000 FCFA, pas réglée")
ok(db.cotis_div_restant(_l1) == 2000, "le restant de la ligne neuve = 2 000")

# ------------------------------------------------------------------
print("\n=== 3. LA DÉCLARATION PARTIELLE DU MEMBRE VERS SON ÉQUIPE ===")
ok(db.cotis_div_declare(_l1[0], "especes", destination="equipe",
                        montant=1000),
   "le membre déclare un versement PARTIEL de 1 000 vers l'équipe")
_l1b = db.cotis_div_lignes(1, ANNEE)[0]
ok(not _l1b[8], "la ligne reste « ⏳ à régler » (rien réglé)")
ok(_l1b[18] == 1000, "le montant déclaré voyage avec la ligne (1 000)")
ok(db.cotis_div_restant(_l1b) == 2000,
   "le restant ne bouge pas tant que la trésorerie n'a pas confirmé")

# ------------------------------------------------------------------
print("\n=== 4. LA CONFIRMATION DU VERSEMENT PARTIEL PAR LA TRÉSORERIE ===")
ok(db.cotis_div_regler(_l1[0], "especes", regle_par="Trésorière",
                       destination="equipe", montant=1000),
   "la trésorerie note le versement de 1 000 (partiel)")
_l1c = db.cotis_div_lignes(1, ANNEE)[0]
ok(not _l1c[8], "la ligne n'est PAS réglée (le versement est partiel)")
ok(int(_l1c[17] or 0) == 1000, "le versement cumulé porte 1 000")
ok(db.cotis_div_restant(_l1c) == 1000, "le restant descend à 1 000")
ok(_l1c[12] is None and _l1c[18] is None,
   "la déclaration du membre, une fois servie, s'efface")
_h = db.cotis_div_versements_ligne(_l1[0])
ok(len(_h) == 1 and int(_h[0][0]) == 1000 and _h[0][1] == "especes",
   "le registre des versements garde le geste (1 ligne, 1 000, espèces)")

# ------------------------------------------------------------------
print("\n=== 5. LE RESTANT SE DÉCLARE PUIS SE CONFIRME — LA LIGNE SE RÈGLE ===")
ok(db.cotis_div_declare(_l1[0], "wave", destination="equipe",
                        montant=1000),
   "le membre déclare le restant (1 000, vers l'équipe)")
ok(db.cotis_div_regler(_l1[0], "wave", regle_par="Trésorière",
                       destination="equipe", montant=1000),
   "la trésorerie confirme le second versement")
_l1d = db.cotis_div_lignes(1, ANNEE)[0]
ok(bool(_l1d[8]), "la ligne est RÉGLÉE (le versement complet est arrivé)")
ok(int(_l1d[17] or 0) == 2000, "le versement cumulé porte le total (2 000)")
ok(len(db.cotis_div_versements_ligne(_l1[0])) == 2,
   "le registre porte les DEUX gestes")

_etat = db.cotis_div_etat(1, ANNEE)
ok(_etat["total_regle"] == 2000 and _etat["total_a_regler"] == 0,
   "l'état du registre : réglé 2 000, à régler 0")

# ------------------------------------------------------------------
print("\n=== 6. LA PRÉCISION DE LA MAISON — PAS DE PARTIEL HORS ÉQUIPE ===")
db.cotis_div_envoyer_groupe([2], ANNEE, "speciale", 2000,
                            date_versement="2026-12-02",
                            enregistre_par="Trésorière", precision="Pâques")
_l2 = db.cotis_div_lignes(2, ANNEE)[0]
ok(not db.cotis_div_declare(_l2[0], "wave", destination="paroisse",
                            montant=800),
   "le versement partiel vers la PAROISSE est refusé (membre → paroisse)")
ok(not db.cotis_div_declare(_l2[0], "wave", destination="diocese",
                            montant=800),
   "le versement partiel vers le DIOCÈSE est refusé (membre → diocèse)")
ok(db.cotis_div_declare(_l2[0], "wave", destination="diocese"),
   "le versement TOTAL vers le diocèse se déclare (le geste d'antan)")
_l2b = db.cotis_div_lignes(2, ANNEE)[0]
ok(_l2b[18] == 2000, "la déclaration totale porte le restant entier (2 000)")
ok(not db.cotis_div_regler(_l2[0], "wave", regle_par="Caisse",
                           destination="paroisse", montant=500),
   "la confirmation d'un partiel vers la paroisse est refusée à la caisse")
ok(not db.cotis_div_regler(_l2[0], "wave", regle_par="Caisse",
                           destination="diocese", montant=1500),
   "la confirmation d'un partiel vers le diocèse est refusée à la caisse")
ok(db.cotis_div_regler(_l2[0], "wave", regle_par="Caisse diocèse",
                       destination="diocese"),
   "la confirmation TOTALE vers le diocèse passe (0 = le restant entier)")
_l2c = db.cotis_div_lignes(2, ANNEE)[0]
ok(bool(_l2c[8]) and int(_l2c[17] or 0) == 2000,
   "la ligne se règle d'un seul versement de 2 000")

# ------------------------------------------------------------------
print("\n=== 7. L'ABONNEMENT PARTIEL RESTE DÛ DE SON RESTANT ===")
# v7.22.0 — LA DETTE MENSUELLE CALCULÉE : les mois écoulés sans versement
# mensuel pèsent sur TOUS les membres (indépendante de l'abonnement) —
# le banc la mesure une fois pour toutes sur le membre 2 (à ce stade, il
# ne doit plus que la mensuelle calculée).
_mens_base = int(db.cotis_div_total_du(2, ANNEE)["mensuelle"])
ok(_mens_base > 0, f"la mensuelle calculée pèse {_mens_base} FCFA sur les membres")
db.cotis_enregistrer_paiement(1, ANNEE, 2000, "reabonnement", "especes",
                              enregistre_par="Trésorière")
_du = db.cotis_div_total_du(1, ANNEE)
ok(_du["abonnement"] == 3000 and _du["abonnement_verse"] == 2000,
   "le total dû porte le RESTANT de l'abonnement (5 000 attendu, 2 000 versé)")
ok(not _du["abonnement_paye"], "abonnement_paye ne dit VRAI qu'au complet")
ok(_du["total"] == 3000 + _mens_base,
   f"le « Total dû à ce jour » dit {3000 + _mens_base} (abonnement + mensuelle)")
_du2 = db.cotis_div_total_du(2, ANNEE)
ok(_du2["total"] == 5000 + _mens_base,
   f"le membre 2 ne doit plus que son abonnement + la mensuelle "
   f"({5000 + _mens_base})")
db.cotis_enregistrer_paiement(1, ANNEE, 3000, "reabonnement", "wave",
                              enregistre_par="Trésorière")
_du3a = db.cotis_div_total_du(1, ANNEE)
ok(_du3a["abonnement_paye"] and _du3a["abonnement"] == 0,
   "abonnement soldé : paye VRAI, restant 0")

# ------------------------------------------------------------------
print("\n=== 8. LA LIGNE PARTIELLE PÈSE DE SON RESTANT DANS LA DETTE ===")
db.cotis_div_envoyer_groupe([3], ANNEE, "evenementielle", 3000,
                            date_versement="2026-12-03",
                            enregistre_par="Trésorière", precision="Fête")
_l3 = db.cotis_div_lignes(3, ANNEE)[0]
db.cotis_div_declare(_l3[0], "especes", destination="equipe", montant=1000)
db.cotis_div_regler(_l3[0], "especes", regle_par="Trésorière",
                    destination="equipe", montant=1000)
_du4 = db.cotis_div_total_du(3, ANNEE)
ok(_du4["autres"] == 2000,
   "la ligne de 3 000 à moitié versée pèse de son RESTANT (2 000)")
ok(_du4["total"] == 7000 + _mens_base,
   f"le total dû du membre 3 dit {7000 + _mens_base} "
   "(abonnement + restant de la ligne + mensuelle)")
_etat3 = db.cotis_div_etat(3, ANNEE)
ok(_etat3["total_regle"] == 1000 and _etat3["total_a_regler"] == 2000,
   "l'état : réglé 1 000 · à régler 2 000")

# ------------------------------------------------------------------
print("\n=== 9. LA DÉCLARATION D'ABONNEMENT — PARTIEL CHEZ L'ÉQUIPE SEULE ===")
ok(db.cotis_declaration_poser(3, ANNEE, "abonnement", 1000,
                              mode_paiement="especes",
                              destination="equipe"),
   "la déclaration PARTIELLE vers l'équipe se pose")
ok(not db.cotis_declaration_poser(3, ANNEE, "abonnement", 1000,
                                  mode_paiement="wave",
                                  destination="diocese"),
   "la déclaration PARTIELLE vers le diocèse est refusée")
_decl3 = db.cotis_declaration_membre(3, ANNEE, "abonnement")
ok(_decl3 is not None and int(_decl3["montant"]) == 1000,
   "la déclaration en attente porte le montant PARTIEL (1 000)")
_res_ab = db.cotis_declaration_confirmer_abonnement(
    _decl3["id"], 1000, "especes", destination="equipe",
    regle_par="Trésorière")
ok(_res_ab is not None, "la confirmation pose le reçu du versement partiel")
_solde3 = db.cotis_solde_membre(3, ANNEE, nature="reabonnement")
ok(_solde3["verse"] == 1000 and _solde3["restant"] == 4000,
   "l'abonnement du membre 3 : versé 1 000, restant 4 000")

# ------------------------------------------------------------------
print("\n=== 10. LA MENSUELLE — UN VERSEMENT NOTÉ SOLDE SON MOIS ===")
db.cotis_div_envoyer_groupe([4], ANNEE, "mensuelle", 1000,
                            date_versement="2026-12-05",
                            enregistre_par="Trésorière")
_l4 = db.cotis_div_lignes(4, ANNEE, "mensuelle")[0]
_du_avant = db.cotis_div_total_du(4, ANNEE)
ok(_du_avant["mensuelle"] >= 1000,
   "la mensuelle est due (des mois écoulés sans versement)")
db.cotis_div_declare(_l4[0], "wave", destination="equipe", montant=500)
db.cotis_div_regler(_l4[0], "wave", regle_par="Trésorière",
                    destination="equipe", montant=500)
_etat4 = db.cotis_div_etat(4, ANNEE)
ok(int(_etat4["mois"].get(12, 0)) > 0,
   "un versement noté sur la ligne mensuelle soldes SON mois (grille > 0)")
ok(db.cotis_div_restant(db.cotis_div_lignes(4, ANNEE, "mensuelle")[0]) == 500,
   "la ligne mensuelle garde son restant (500) — le registre dit la vérité")

# ------------------------------------------------------------------
print("\n=== 11. L'ANTAN RESTE COMME AVANT (compatibilité) ===")
db.c.execute("""INSERT INTO cotisations_diverses
                (membre_id, annee_debut, type_cotisation, montant,
                 date_versement, mode_paiement, enregistre_par, origine,
                 regle_le, cree_le)
                VALUES (4, 2025, 'speciale', 2000, '2025-10-10', 'wave',
                        'Trésorière', 'caisse_equipe',
                        '2025-10-11T09:00:00', '2025-10-10T09:00:00')""")
db.commit_and_sync()
_an = db.cotis_div_lignes(4, 2025)[0]
ok(bool(_an[8]) and db.cotis_div_restant(_an) == 0,
   "la ligne d'antan réglée porte un restant nul")
_etat_an = db.cotis_div_etat(4, 2025)
ok(_etat_an["total_regle"] == 2000 and _etat_an["total_a_regler"] == 0,
   "l'état d'antan : réglé 2 000, à régler 0")
db.cotis_div_envoyer_groupe([4], 2025, "speciale", 1500,
                            date_versement="2025-11-01",
                            enregistre_par="Trésorière")
_an2 = db.cotis_div_lignes(4, 2025)[0]
ok(db.cotis_div_declare(_an2[0], "especes", destination="equipe"),
   "la déclaration sans montant (le geste d'antan) reste TOTAL")
ok(db.cotis_div_regler(_an2[0], "especes", regle_par="Trésorière",
                       destination="equipe"),
   "la confirmation sans montant (le geste d'antan) règle la ligne entière")
ok(db.cotis_div_restant(db.cotis_div_lignes(4, 2025)[0]) == 0,
   "la ligne d'antan se règle d'un seul geste, comme avant")

# ------------------------------------------------------------------
print("\n=== 12. L'HISTOIRE DES VERSEMENTS DIT LA VÉRITÉ ===")
_h3 = db.cotis_div_versements_ligne(_l3[0])
ok(len(_h3) == 1 and int(_h3[0][0]) == 1000,
   "la ligne du membre 3 porte son unique versement (1 000)")
_h4 = db.cotis_div_versements_ligne(_l4[0])
ok(len(_h4) == 1 and int(_h4[0][0]) == 500 and _h4[0][1] == "wave",
   "la ligne mensuelle porte son versement (500, Wave)")

# ------------------------------------------------------------------
print(f"\nBILAN FINAL : {_OK} test(s) réussi(s), {len(_ERR)} échec(s)")
if _ERR:
    for e in _ERR:
        print(f"  ❌ {e}")
sys.exit(1 if _ERR else 0)
