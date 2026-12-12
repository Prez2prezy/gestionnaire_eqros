# ====================================================================
# scripts/test_v7261.py — LE BANC D'ÉPREUVE v7.26.1 (fonctionnel)
# LE « 💰 TOUT RÉGLER » DIT TOUT — l'épreuve du feu du mot de la maison :
#  « j'avais 2 lignes à régler, j'ai choisi 💰 Tout régler ; une seule
#  ligne s'affichait au règlement ». Le scénario REJOINT LES CAPTURES :
#  une ligne Épiphanie de 3 000 à régler + un réabonnement de 5 000 dont
#  3 000 déjà versés (restant 2 000) — le geste du « Tout régler » doit
#  rassembler LES DEUX dettes (5 000) et poser DEUX déclarations.
#  Et la mensuelle suit : ses mois se posent en UNION avec une déclaration
#  en place (jamais de mois perdu), et un membre qui ne doit QUE son
#  abonnement trouve bien quelque chose à déclarer.
# Base NEUVE en dossier temporaire — la base de production n'est jamais
# touchée. Lance : python3 scripts/test_v7261.py (depuis le dossier app)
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

DOSSIER = __import__("tempfile").mkdtemp(prefix="banc_v7261_")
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


ANNEE = 2026   # l'année pastorale vivante (décembre 2026 : 4 mois écoulés)

# ------------------------------------------------------------------
print("\n=== 1. LE JEU D'ESSAI (le membre des captures) ===")
db.c.execute("INSERT OR IGNORE INTO diocese (id, nom) VALUES (1, 'Diocèse de Grand-Bassam')")
db.c.execute("INSERT OR IGNORE INTO paroisses (id, nom, diocese_id) VALUES (1, 'TEST — Paroisse Atelier', 1)")
db.c.execute("INSERT INTO equipes (id, nom_equipe, paroisse_id) VALUES (1, 'TEST — Équipe Atelier', 1)")
db.c.execute("""INSERT INTO membres (id, matloc, nom, prenom, paroisse_id,
                                     equipe_id, statut, numero_meditation)
                VALUES (1, 'GBA-6G7YJ', 'TEST', 'MEMBRE ATELIER', 1, 1, 'actif', '1'),
                       (2, 'GBA-AAAAA', 'MENSUEL', 'SEUL', 1, 1, 'actif', '2'),
                       (3, 'GBA-BBBBB', 'ABO', 'SEUL', 1, 1, 'actif', '3')""")
db.commit_and_sync()
ok(True, "le jeu d'essai est posé (3 membres — le membre 1 porte les captures)")
db.cotis_div_parametres_ecrire({"cotis_div_montant_mensuelle": 1000})
ok(db.cotis_div_montant_suggere("mensuelle") == 1000,
   "le tarif de la mensuelle est réglé à 1 000")

# ------------------------------------------------------------------
print("\n=== 2. LES DEUX DETTES DES CAPTURES ===")
# (a) La ligne Épiphanie de 3 000, expédiée, « ⏳ à régler ».
_n = db.cotis_div_envoyer_groupe([1], ANNEE, "evenementielle", 3000,
                                 date_versement="2026-09-15",
                                 enregistre_par="Trésorière",
                                 precision="Épiphanie")
ok(_n == 1, "l'expédition pose la ligne Épiphanie de 3 000 FCFA")
# (b) Le réabonnement de 5 000 dont 3 000 déjà versés (restant 2 000).
_res = db.cotis_enregistrer_paiement(1, ANNEE, 3000, "reabonnement", "wave",
                                     enregistre_par="Trésorière")
ok(bool(_res), "le versement partiel du réabonnement est noté (3 000)")
_du = db.cotis_div_total_du(1, ANNEE)
ok(_du["abonnement_attendu"] == 5000 and _du["abonnement_verse"] == 3000
   and _du["abonnement"] == 2000,
   "le réabonnement dit la vérité des captures : 5 000 attendu, "
   "3 000 versé, RESTANT 2 000")
ok(int(_du["total"]) == 3000 + 2000 + _du["mensuelle"],
   "le « Total dû à ce jour » porte les dettes (Épiphanie + réabonnement "
   "+ mensuelle)")
ok(_du["mois_ecoules"] == 4, "décembre : 4 mois écoulés (sept., oct., nov., déc.)")

# ------------------------------------------------------------------
print("\n=== 3. LE GESTE DU « TOUT RÉGLER » (la logique du panneau v7.26.1) ===")
# — le calcul des cibles, reproduit du panneau (v7.26.1) :
_lignes = db.cotis_div_lignes(1, ANNEE)
_dues = [l for l in _lignes
         if not (l[8] if len(l) > 8 else False)]   # _dues_expeditions_membre
_cibles = _dues                                    # le « Tout régler »
_du_t = db.cotis_div_total_du(1, ANNEE)
_mens_geste = None
_abo_geste = None
if int(_du_t["tarif_mensuel"]) > 0 and int(_du_t["mois_ecoules"]) > 0:
    _etat_t = db.cotis_div_etat(1, ANNEE)
    _mois_dus_t = [m for m in (9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8)
                   [:int(_du_t["mois_ecoules"])]
                   if int(_etat_t["mois"].get(m, 0)) <= 0]
    _decl_m_t = db.cotis_declaration_membre(1, ANNEE, "mensuelle")
    _deja_t = list(_decl_m_t["mois"]) if _decl_m_t else []
    _nouv_t = [m for m in _mois_dus_t if m not in _deja_t]
    if _nouv_t:
        _mois_set_t = set(_deja_t) | set(_nouv_t)
        _mois_t_t = [m for m in (9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8)
                     if m in _mois_set_t]
        _mens_geste = {"mois": _mois_t_t,
                       "montant": int(_du_t["tarif_mensuel"]) * len(_mois_t_t)}
if (not _du_t["abonnement_paye"]) and int(_du_t["abonnement"] or 0) > 0:
    _abo_geste = int(_du_t["abonnement"])
_n_dettes = len(_cibles) + (1 if _mens_geste else 0) + (1 if _abo_geste else 0)
_tot_cibles = (sum(max(0, int(l[2] or 0) - (int(l[17] or 0)
                                            if len(l) > 17 else 0))
                   for l in _cibles)
               + (_mens_geste["montant"] if _mens_geste else 0)
               + (_abo_geste or 0))
ok(_n_dettes >= 3,
   f"le geste voit TOUTES les dettes ({_n_dettes} dettes : ligne, mensuelle, "
   "abonnement) — avant, une seule ligne s'affichait")
ok(bool(_abo_geste) and _abo_geste == 2000,
   "l'ABONNEMENT entre au geste avec son restant (2 000) — le cœur du mot")
ok(_tot_cibles == 3000 + 4000 + 2000,
   f"le total du geste dit {_tot_cibles} FCFA (3 000 + mensuelle 4 000 + 2 000)")
# — la pose, reproduite du bouton « 📮 Déclarer mon versement » :
_mode, _dest = "especes", "equipe"
_ok_n = 0
for _l in _cibles:
    if db.cotis_div_declare(_l[0], _mode, destination=_dest):
        _ok_n += 1
if _mens_geste:
    if db.cotis_declaration_poser(1, ANNEE, "mensuelle",
                                  _mens_geste["montant"],
                                  mois=_mens_geste["mois"],
                                  mode_paiement=_mode, destination=_dest):
        _ok_n += 1
if _abo_geste:
    if db.cotis_declaration_poser(1, ANNEE, "abonnement", _abo_geste,
                                  mode_paiement=_mode, destination=_dest):
        _ok_n += 1
ok(_ok_n == _n_dettes,
   f"le geste pose {_ok_n} déclaration(s) sur {_n_dettes} dettes — rien "
   "n'est oublié derrière le total")
_l_apres = db.cotis_div_lignes(1, ANNEE, "evenementielle")[0]
ok(_l_apres[12] is not None and not _l_apres[8],
   "la ligne Épiphanie porte sa déclaration (ambre) — la trésorerie "
   "confirmera")
_dab = db.cotis_declaration_membre(1, ANNEE, "abonnement")
ok(_dab is not None and int(_dab["montant"]) == 2000,
   "la déclaration d'ABONNEMENT attend en caisse (2 000, le restant)")
_dmn = db.cotis_declaration_membre(1, ANNEE, "mensuelle")
ok(_dmn is not None and sorted(_dmn["mois"]) == [9, 10, 11, 12]
   and int(_dmn["montant"]) == 4000,
   "la déclaration de MENSUELLE attend en caisse (les 4 mois dus, 4 000)")

# ------------------------------------------------------------------
print("\n=== 4. L'UNION DES MOIS — UNE DÉCLARATION NE SE PERD JAMAIS ===")
# Le membre 2 a déjà déclaré sept. et oct. ; le « Tout régler » ajoute
# nov. et déc. SANS perdre les mois déjà posés (l'union se re-pose).
db.cotis_declaration_poser(2, ANNEE, "mensuelle", 2000, mois=[9, 10],
                           mode_paiement="wave", destination="equipe")
_deja2 = db.cotis_declaration_membre(2, ANNEE, "mensuelle")
ok(_deja2 is not None and _deja2["mois"] == [9, 10],
   "une déclaration de mensuelle en place porte sept. et oct.")
_etat2 = db.cotis_div_etat(2, ANNEE)
_mois_dus2 = [m for m in (9, 10, 11, 12)[:4]
              if int(_etat2["mois"].get(m, 0)) <= 0]
_nouv2 = [m for m in _mois_dus2 if m not in _deja2["mois"]]
_mois_set2 = set(_deja2["mois"]) | set(_nouv2)
_mois_t2 = [m for m in (9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8)
            if m in _mois_set2]
ok(_nouv2 == [11, 12], "le geste ne compte que les mois nouveaux (nov., déc.)")
ok(db.cotis_declaration_poser(2, ANNEE, "mensuelle", 1000 * len(_mois_t2),
                              mois=_mois_t2, mode_paiement="especes",
                              destination="equipe"),
   "l'union se re-pose en un seul geste")
_apres2 = db.cotis_declaration_membre(2, ANNEE, "mensuelle")
ok(_apres2["mois"] == [9, 10, 11, 12] and int(_apres2["montant"]) == 4000,
   "la déclaration porte les QUATRE mois (les anciens ne se perdent pas)")

# ------------------------------------------------------------------
print("\n=== 5. LE MEMBRE QUI NE DOIT QUE SON ABONNEMENT ===")
# Avant v7.26.1 : « Rien à régler » — le panneau ne voyait que les lignes.
# Après : le restant de l'abonnement SUFFIT à ouvrir le geste.
_cibles3 = []                       # aucune ligne d'expédition
_du3 = db.cotis_div_total_du(3, ANNEE)
_abo3 = int(_du3["abonnement"]) if (not _du3["abonnement_paye"]
                                    and int(_du3["abonnement"] or 0) > 0) else None
ok(_cibles3 == [] and _abo3 is not None and _abo3 == 5000,
   "aucune ligne, mais l'abonnement EST une dette (5 000) — le geste s'ouvre")
ok(not (_cibles3 == [] and _mens_geste is None and _abo3 is None),
   "le garde « rien à régler » ne se déclenche pas à tort")
ok(db.cotis_declaration_poser(3, ANNEE, "abonnement", _abo3,
                              mode_paiement="orange_money",
                              destination="equipe"),
   "la déclaration d'abonnement se pose sans aucune ligne d'expédition")

# ------------------------------------------------------------------
print("\n=== 6. VERS LA PAROISSE : LE TOUT RÉGLER SE DÉCLARE TOTAL ===")
# Le membre 3 change d'avis : tout vers LA PAROISSE — le montant porte le
# restant ENTIER (le versement partiel hors équipe se refuse toujours).
ok(not db.cotis_declaration_poser(3, ANNEE, "abonnement", 1000,
                                  mode_paiement="wave",
                                  destination="paroisse"),
   "un versement partiel vers la paroisse reste refusé (l'antan tient)")
ok(db.cotis_declaration_poser(3, ANNEE, "abonnement", _abo3,
                              mode_paiement="wave",
                              destination="paroisse"),
   "le « Tout régler » vers la paroisse porte le restant ENTIER — il passe")
_dab3 = db.cotis_declaration_membre(3, ANNEE, "abonnement")
ok(_dab3 is not None and int(_dab3["montant"]) == 5000
   and _dab3["declare_dest"] == "paroisse",
   "la déclaration remplacée porte le tout (5 000) vers la paroisse")

# ------------------------------------------------------------------
print("\n=== 7. LA CONFIRMATION — LE REGISTRE SE DIT PAR LA TRÉSORERIE ===")
# La trésorerie confirme l'abonnement du membre 1 : le reçu naît, le
# restant tombe à zéro — et la déclaration s'efface.
_dab1 = db.cotis_declaration_membre(1, ANNEE, "abonnement")
_res1 = db.cotis_declaration_confirmer_abonnement(
    _dab1["id"], 2000, "especes", destination="equipe",
    regle_par="Trésorière")
ok(bool(_res1), "la confirmation pose le reçu numéroté du restant (2 000)")
_du1b = db.cotis_div_total_du(1, ANNEE)
ok(_du1b["abonnement_paye"] and int(_du1b["abonnement"]) == 0,
   "l'abonnement du membre 1 est soldé (5 000 versés au total)")
ok(db.cotis_declaration_membre(1, ANNEE, "abonnement") is None,
   "la déclaration servie s'efface (le registre ne dit réglé que par elle)")

print("\n=== BILAN ===")
print(f"  {_OK} épreuves réussies, {len(_ERR)} échec(s)")
if _ERR:
    for _e in _ERR:
        print(f"  ❌ {_e}")
    sys.exit(1)
print("OK — le « 💰 Tout régler » rassemble TOUTES les dettes : les lignes,")
print("la mensuelle (ses mois en union) et le restant de l'abonnement. 🕊️")
