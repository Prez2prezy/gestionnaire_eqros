import streamlit as st
import pandas as pd
import io
import os
import json
import base64
import html
import logging
from datetime import date, timedelta
from database import (c, commit_and_sync, verifier_reparer_intentions, jours_depuis,
                      prise_en_charge_automatique, stats_dizaines_jour, serie_dizaines,
                      tableau_pointages_equipe, tableau_pointages_visiteurs,
                      _assurer_table_reserve, reserve_compteur, reserve_lignes,
                      retirer_intention_reserve, publier_reserve_due,
                      OBJECTIF_RESERVE,
                      # v7.27.3 — la réserve des N° méd. (le tiroir où puiser,
                      # dans l'ordre de la chaîne paroissiale)
                      reserve_numeros_equipe, reserve_paroisse_usage,
                      reserve_ordre_paroisse, reserve_etiquette,
                      reserve_choix_valeur, num_med_propre,
                      mission_creer, missions_equipe,
                      mission_rapport_enregistrer, mission_supprimer,
                      mission_prochaine_seance, derniere_chaine_seance,
                      # v7.14.0 — la caisse de la cotisation
                      cotis_parametres_lire, cotis_categorie_membre,
                      cotis_montant_suggere, cotis_enregistrer_paiement,
                      # v7.21.6 — le registre des versements (paiement
                      # partiel ou total : le restant se suit tout seul)
                      cotis_versements_membre, cotis_solde_membre,
                      # v7.14.2 — la mention « NOUVEAU » (champ « Statut »)
                      cotis_membre_nouveau, cotis_nature_membre,
                      # v7.14.3 — le numéro manquant se remplit tout seul
                      # v7.15.0 — la relance (v7.14.4) a déménagé au menu :
                      # cotis_relances_lignes et les messages de relance se
                      # vivent désormais dans components.afficher_whatsapp_tabs.
                      cotis_recu_numero_attribuer,
                      # v7.15.3 — le registre des cotisations (mensuelle,
                      # spéciale, évènementielle, extraordinaire)
                      # v7.15.4 — l'expédition : une ligne par membre choisi,
                      # toute l'équipe ou certains seulement
                      COTIS_DIV_TYPES, cotis_div_envoyer_groupe, cotis_div_etat,
                      cotis_div_montant_suggere, cotis_div_parametres_lire,
                      cotis_div_supprimer, cotis_div_supprimer_groupe,
                      cotis_div_regler, cotis_div_type_label,
                      # v7.16.4 — le « Reçu par » des versements (la Note
                      # de la maison : équipe / paroisse / diocèse)
                      COTIS_DESTINATIONS, cotis_destination_label,
                      # v7.16.9 — LE REPORT D'ÉCHÉANCE : la caisse accorde,
                      # membre par membre, une nouvelle date au-delà du
                      # délai de rigueur — l'échéance effective du membre
                      # devient la reportée jusqu'à son règlement
                      cotis_echeance_nature, cotis_report_abo_poser,
                      cotis_report_abo_lire, cotis_report_abo_lever,
                      cotis_reports_abo_annee,
                      # v7.17.0 — LES CONTRÔLES DU RESPONSABLE (lecture
                      # pure) : le livre des reports, les arriérés d'une
                      # année — la maison où il surveille sans jamais
                      # écrire à la place des caisses
                      cotis_reports_abo_livre, cotis_arrieres_annee,
                      # v7.17.0 — le regard hors course relit le livre des
                      # relances (la même source que la carte du membre)
                      cotis_relances_lignes,
                      # v7.16.5 — LA NOTE DANS LES ONGLETS : le type
                      # d'expédition (« obligatoire » / « à choix » avec son
                      # échéance), le pas de doublon (-1), les « à choix »
                      # éteintes qui quittent les attentes seules, et la
                      # déclaration du membre que la trésorerie confirme
                      cotis_div_declaration_annuler,
                      cotis_div_exp_label, cotis_div_echeance_vivante,
                      COTIS_DIV_TYPES_EXP, COTIS_DIV_CHOIX_VIVANT_SQL,
                      # v7.16.6 — LES MAISONS DE LA TRÉSORERIE : le routage
                      # des déclarations vers leur maison (le registre ne
                      # dit réglé que par elle), et la mensuelle /
                      # l'abonnement déclarables que la maison confirme
                      cotis_declarations_attente, cotis_declaration_retirer,
                      cotis_declaration_confirmer_mensuelle,
                      cotis_declaration_confirmer_abonnement,
                      cotis_div_total_du,
                      # v7.18.0 — L'AUTORISATION EN GESTE BLOQUANT : les
                      # déclarations adressées au-delà de la maison du
                      # membre attendent l'accord du responsable direct —
                      # le bloc « ✋ Autorisations demandées » de sa caisse
                      # v7.19.0 — LA CHAÎNE : le ✋ de l'équipe ouvre la
                      # route (paroisse) ou arme l'étape suivante (diocèse)
                      cotis_div_autorisations_attente,
                      cotis_div_autorisation_accorder,
                      cotis_div_autorisation_refuser,
                      cotis_declaration_autorisations_attente,
                      cotis_declaration_autorisation_accorder,
                      cotis_declaration_autorisation_refuser,
                      # v7.19.0 — LE VERSEMENT DÉCLARÉ PAR L'ÉQUIPE (la
                      # règle 3) : le trésorier pose la déclaration dans
                      # SA maison ; le ✋ paroissial ouvre la route vers le
                      # diocèse ; la caisse qui reçoit confirme
                      cotis_ve_poser, cotis_ve_equipe_attente,
                      cotis_ve_annuler)
from services import (sauvegarder_photo, supprimer_photo, archiver_membre, safe_date, 
                      afficher_situation, enregistrer_abonnement, verifier_abonnement, 
                      periode_affichage, generer_matricule_unique, get_periode_pastorale,
                      get_max_membres, synchroniser_menu_session, lire_menu_session,
                      afficher_messages_flash,
                      # v7.20.0 — LA DÉSIGNATION DU TRÉSORIER VIT DÉSORMAIS ICI :
                      # le compte trésorier se crée dans « 👥 Mon équipe ».
                      hash_password, generer_mot_de_passe)
from components import (ajouter_evenement_agenda, afficher_agenda_complet_universel, 
                        afficher_historique_suivi, afficher_whatsapp_tabs, widget_type_abonnement, 
                        enregistrer_presence_equipe, afficher_etat_presences_globales,
                        bloc_chaine_seance,
                        # v7.14.0 — la caisse de la cotisation (reçus numérotés)
                        recu_pdf_de_numero)
from stcompat import comp_html


def _bloc_dizaines_equipe(eid):
    """📿 LA CHAÎNE EN DIRECT (v7.9.2) — bloc en tête de l'onglet
    « 📊 Engagement spirituel » : le responsable voit QUI a égrené sa
    dizaine aujourd'hui (pointage volontaire en fin de livre) et la
    mémoire des jours passés. Les visiteurs (passages anonymes) restent
    globaux.
    v7.9.11 — LE TABLEAU DE LA CHAÎNE, à la demande du fondateur : les
    deux listes du jour (« ✅ Ont pointé » / « ⏳ Pas encore pointé »)
    laissent place à une grille jour par jour — les membres en colonnes,
    « ✅ » dans la case de qui a fait sa méditation, vide sinon. La ligne
    du jour vit en tête ; à 00h00 elle s'archive toute seule et demeure
    consultable à souhait, la ligne du nouveau jour s'affiche. Le même
    tableau sert aux visiteurs (passages anonymes, comptés jour par
    jour, sans jamais les nommer)."""
    st.markdown("#### 📿 Chaîne des dizaines — aujourd'hui")
    st.caption("Le pointage est volontaire : chaque équipier le fait en fin de « 🕯️ Un jour, "
               "une dizaine » (bouton « ✅ Merci Sainte Mère de Dieu pour ton aide de ce jour ! », ou "
               "« ✕ Terminer » en fin de mystère — v7.9.3). Il atteste d'une dizaine égrenée "
               "dans l'application — le contenu de la prière, lui, reste personnel.")
    _mbr, _vis, _liste = stats_dizaines_jour(equipe_id=eid)
    _total_eq = c.execute("SELECT COUNT(*) FROM membres WHERE equipe_id=? AND statut='actif'",
                          (eid,)).fetchone()[0]
    r_d = st.columns(4)
    r_d[0].metric("📿 Dizaines pointées aujourd'hui", f"{_mbr}/{_total_eq}")
    r_d[1].metric("🔥 Passages visiteurs", _vis,
                  delta="communauté (toutes paroisses)" if _vis else None,
                  delta_color="off")
    _pct = str(round(_mbr / _total_eq * 100)) + "%" if _total_eq else "0%"
    r_d[2].metric("📈 Participation de l'équipe", _pct)
    _ser = serie_dizaines(7, equipe_id=eid)
    _somme7 = sum(x[1] for x in _ser)
    r_d[3].metric("🗓️ Sur 7 jours", _somme7,
                  delta="dizaines membres cumulées", delta_color="off")

    # ---- v7.9.11 — LE TABLEAU DE LA CHAÎNE, jour par jour -----------------
    _periode = st.selectbox("Mémoire du tableau", [7, 14, 30], index=1,
                            format_func=lambda n: f"{n} derniers jours",
                            key="chaine_periode_jours")
    _jours, _membres, _grille, _totaux = tableau_pointages_equipe(
        _periode, equipe_id=eid)
    if not _membres:
        st.info("Aucun membre actif : le tableau attendra la première "
                "équipe. 🕊️")
    else:
        _auj = date.today().isoformat()
        _jours_fr = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]
        _lignes = []
        for _j in _jours:
            _d = date.fromisoformat(_j)
            _ligne = {"Jour": ("✨ " if _j == _auj else "")
                      + _d.strftime("%d/%m") + " (" + _jours_fr[_d.weekday()] + ")"}
            for (_mat, _lib) in _membres:
                _ligne[_lib] = "✅" if (_j, _mat) in _grille else ""
            _lignes.append(_ligne)
        # la ligne des totaux : les ✅ de la période, membre par membre
        # (en chaîne — le tableau mêle ✅ et nombres sans broncher)
        _total_l = {"Jour": "📿 Total"}
        for (_mat, _lib) in _membres:
            _total_l[_lib] = str(_totaux.get(_mat, 0))
        _lignes.append(_total_l)
        st.dataframe(pd.DataFrame(_lignes), width="stretch", hide_index=True)
        st.caption("La ligne du jour vit en tête (✨) ; à minuit elle "
                   "s'archive toute seule — les lignes passées demeurent "
                   "consultables à souhait.")
    # ---- v7.9.11 — LES VISITEURS, jour par jour (le même tableau) ---------
    with st.expander("🔥 Les visiteurs, jour par jour"):
        _visiteurs = tableau_pointages_visiteurs(_periode)
        st.dataframe(pd.DataFrame(
            [{"Jour": date.fromisoformat(_j).strftime("%d/%m"),
              "🔥 Visiteurs": ("✅ ×" + str(_n) if _n > 1 else ("✅" if _n else ""))}
             for (_j, _n) in _visiteurs]),
            width="stretch", hide_index=True)
        st.caption("Les visiteurs prient en passants anonymes : le tableau "
                   "note leurs passages, jour après jour, sans jamais les nommer.")

def _assurer_table_intentions_eq():
    """v7.8.14 — création douce de la table des intentions confiées aux équipes
    (statut : 'recue' → 'en_priere' → 'archivee').
    v7.8.15 — colonne auteur_contact (WhatsApp / adresse mail du fidèle).
    v7.8.17 — pont vers la RÉPARATION CENTRALISÉE (database.verifier_reparer_
    intentions) : sonde de lecture + ALTER doux de CHAQUE colonne attendue +
    reconnexion si le cache de statements est périmé — les bases distantes
    créées par un brouillon antérieur peuvent manquer de n'importe quelle
    colonne (correctif de « Impossible de lire les intentions »)."""
    verifier_reparer_intentions()


def _bloc_reserve_equipe(eid):
    """📚 RÉSERVE D'INTENTIONS (v7.9.19) — pour CHACUN des 20 N° de
    méditation, au moins UNE intention préparée à l'avance. « Que chacun
    ait sa dernière intention selon son N° méd. » Le responsable pose les
    intentions de SES membres en face de chaque membre, dans la ⛓️ Chaîne
    de la dernière séance (au-dessus) — c'est elle qui pourvoit la réserve.
    Un N° méd. peut porter plusieurs intentions : celui/celle qui médite ce
    N° voit ses intentions augmentées selon le surplus."""
    _assurer_table_reserve()
    publier_reserve_due()
    # le message de confirmation (chaîne enregistrée, intentions ajoutées)
    # s'affiche ici, en tête du bloc, APRÈS le rerun.
    afficher_messages_flash()
    st.markdown("---")
    st.markdown("### 📚 Réserve d'intentions")
    st.caption("Chaque N° méd. (1-20) porte AU MOINS une intention : c'est elle que le "
               "lecteur du jour reçoit selon SON N° méd. et médite pendant 20 jours — "
               "chacun a ainsi sa propre intention de prochain. Posez les intentions de "
               "vos membres dans la ⛓️ Chaîne de la dernière séance (au-dessus), en face "
               "de chaque membre. Compteurs toutes équipes confondues (la chaîne est "
               "universelle). 🤫 Comme toujours : être une tombe.")
    _cpt = reserve_compteur()
    _total = sum(_cpt.values())
    _grille = ""
    for n in range(1, 21):
        _nb = _cpt[n]
        _lib = (str(min(_nb, OBJECTIF_RESERVE)) + "/" + str(OBJECTIF_RESERVE)
                + (" +" + str(_nb - OBJECTIF_RESERVE) if _nb > OBJECTIF_RESERVE else ""))
        _grille += (
            '<div style="min-width:62px; flex:1 0 62px; background:'
            + ("#1b2a5e" if _nb else "#121a45")
            + '; border:1px solid '
            + ("#FFD700" if _nb >= OBJECTIF_RESERVE else ("#3a4585" if _nb else "#27306b"))
            + '; border-radius:9px; padding:6px 4px; text-align:center;">'
            + '<div style="color:' + ("#FFD000" if _nb else "#5a6398")
            + '; font-weight:bold; font-size:0.95rem;">' + str(n).zfill(2) + '</div>'
            + '<div style="color:' + ("#e8eaf6" if _nb else "#5a6398")
            + '; font-size:0.72rem;">' + _lib + '</div></div>')
    st.markdown('<div style="display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 4px 0;">'
                + _grille + '</div>', unsafe_allow_html=True)
    if _total >= 20 * OBJECTIF_RESERVE:
        st.success("🎯 Objectif atteint : les 20 N° méd. sont pourvus ("
                   + str(_total) + " intentions en réserve) — la chaîne ne tombera pas à sec.")
    else:
        st.caption("🎯 Objectif : 1 intention par N° méd. (20 au total) — réserve actuelle : "
                   + str(_total) + ".")
    _lignes = reserve_lignes(equipe_id=eid)
    if not _lignes:
        st.info("La réserve de l'équipe est vide : ouvrez « ⛓️ Chaîne de la dernière "
                "séance » (au-dessus) et écrivez les intentions en face de chaque "
                "membre — elles rejoindront cette réserve.")
        return
    with st.expander(f"🗂️ Intentions en réserve de l'équipe ({len(_lignes)})"):
        _n_par_num = {}
        for (rid, num, texte, auteur, _eqi, daj) in _lignes:
            _n_par_num[int(num)] = _n_par_num.get(int(num), 0) + 1
        for (rid, num, texte, auteur, _eqi, daj) in _lignes:
            _multi = (" · surplus N° " + str(int(num)).zfill(2)
                      if _n_par_num.get(int(num), 0) > 1 else "")
            st.markdown(f"**N° méd. {int(num):02d}** — *{auteur or 'Membre'}*"
                        + (f" · ajoutée le {daj}" if daj else "") + _multi)
            st.write(texte)
            if st.button("🗑️ Retirer de la réserve", key=f"res_del_{rid}"):
                retirer_intention_reserve(rid, equipe_id=eid)
                st.rerun()
            st.markdown("---")


def _corriger_intention(iid, cle_edit, cle_zone, texte_avant):
    """v7.27.6 — ✏️ LE CALLBACK DE LA CORRECTION — une faute ou une coquille
    glissée dans une intention reçue (VISITEUR comme MEMBRE) ne doit pas
    rester pour toujours : le responsable harmonise le texte à la main,
    sans toucher au reste (statut, dates de soumission et de prise en
    prière, auteur, contact — être une tombe, c'est aussi corriger sans
    raconter). Le callback tourne AVANT le rerun : y modifier l'état du
    checkbox est permis (le widget du nouveau run n'est pas encore
    instancié) — la zone d'édition se referme toute seule après l'envoi."""
    _propre = str(st.session_state.get(cle_zone, "") or "").strip()
    if not _propre:
        st.session_state["flash_warning"] = ("La zone est vide — rien à "
            "enregistrer ; pour sortir une intention de la boîte, servez-vous "
            "de 🗄️ Archiver.")
        return
    if _propre == str(texte_avant or "").strip():
        st.session_state["flash_warning"] = ("Le texte est identique — rien à "
            "corriger.")
        st.session_state[cle_edit] = False
        return
    c.execute("UPDATE intentions_equipes SET texte=? WHERE id=?",
              (_propre, iid))
    commit_and_sync()
    st.session_state[cle_edit] = False
    st.session_state["flash_success"] = ("✏️ Texte de l'intention harmonisé — "
        "le statut, les dates et l'auteur sont intacts.")


def _onglet_intentions_equipe(eid):
    """🙏 VOS INTENTIONS À UNE ÉQUIPE (v7.8.14) — onglet de « 📌 Suivi et
    Agenda » : la boîte de réception du responsable. Compteur, 🕊️ Prise en
    prière, 🗄️ Archiver, principe « être une tombe » rappelé."""
    _assurer_table_intentions_eq()
    # v7.9.1 — RÈGLE DU LENDEMAIN : le balayage tourne à chaque ouverture de
    # l'onglet — une intention reçue hier (ou avant) passe automatiquement
    # « en prière » pour 20 jours, sans action du responsable (qui garde le
    # bouton pour une prise en charge IMMÉDIATE le jour même).
    prise_en_charge_automatique()
    # v7.27.6 — le mot doux de la correction (✏️) s'affiche ici, en tête
    # d'onglet, APRÈS le rerun du bouton 💾.
    afficher_messages_flash()
    st.caption("🙏 Les intentions confiées à votre équipe depuis l’**Espace "
               "communautaire** (« 🙏 Vos intentions à une équipe », juste avant "
               "📰 Actualités de la Paroisse) arrivent ICI, directement à vous. "
               "🤫 **Principe « être une tombe »** : elles ne se racontent pas, "
               "ne se commentent pas et ne sortent jamais de l’équipe — elles se "
               "portent en prière, puis s’archivent. "
               "⏱️ *v7.9.1 : chaque intention reçue passe automatiquement « en "
               "prière » le lendemain de sa réception, pour 20 jours (20 mystères) — "
               "le bouton 🕊️ sert aux prises en charge immédiates du jour même.*")
    try:
        n_rec = c.execute("SELECT COUNT(*) FROM intentions_equipes "
                          "WHERE equipe_id=? AND statut='recue'", (eid,)).fetchone()[0]
        n_pri = c.execute("SELECT COUNT(*) FROM intentions_equipes "
                          "WHERE equipe_id=? AND statut='en_priere'", (eid,)).fetchone()[0]
        n_arc = c.execute("SELECT COUNT(*) FROM intentions_equipes "
                          "WHERE equipe_id=? AND statut='archivee'", (eid,)).fetchone()[0]
        en_attente = c.execute("""SELECT id, texte, auteur_nom, auteur_contact, anonyme,
                                         statut, date_soumission, date_statut
                                  FROM intentions_equipes
                                  WHERE equipe_id=? AND statut != 'archivee'
                                  ORDER BY date_soumission DESC, id DESC""",
                               (eid,)).fetchall()
        archivees = c.execute("""SELECT id, texte, auteur_nom, auteur_contact, anonyme,
                                        date_soumission, date_statut
                                 FROM intentions_equipes
                                 WHERE equipe_id=? AND statut='archivee'
                                 ORDER BY date_statut DESC, id DESC""",
                              (eid,)).fetchall()
    except Exception as _e:
        # v7.8.17 — JOURNALISE l'erreur réelle (le except muet rendait le
        # diagnostic impossible) puis message doux côté responsable.
        logging.getLogger(__name__).warning(
            f"Onglet intentions (équipe {eid}) : lecture impossible — {_e!r}")
        st.error("Impossible de lire les intentions pour le moment. "
                 "Si le problème persiste après un rafraîchissement, notez "
                 "l'heure : l'erreur réelle est inscrite dans les journaux "
                 "de l'application.")
        return
    m1, m2, m3 = st.columns(3)
    m1.metric("🆕 Reçues", n_rec)
    m2.metric("🕊️ En prière", n_pri)
    m3.metric("🗄️ Archivées", n_arc)
    st.markdown("---")
    if not en_attente:
        st.info("Aucune intention en attente : la boîte de réception est vide. "
                "Les fidèles les confient depuis « 🙏 Vos intentions à une "
                "équipe » de l'Espace communautaire.")
    for (iid, texte, auteur, contact, anon, statut, dsoum, dstat) in en_attente:
        badge = "🆕" if statut == 'recue' else "🕊️"
        qui = "Anonyme" if anon else (auteur or "Membre")
        with st.expander(f"{badge} {dsoum} — {qui}"):
            st.write(texte)
            if not anon and (contact or "").strip():
                st.caption("📞 Contact : " + str(contact).strip())
            if statut == 'en_priere':
                # v7.9.0 — règle des 20 mystères rappelée au responsable.
                _j = jours_depuis(dstat or dsoum)
                st.caption("🕊️ En prière depuis le " + str(dstat or dsoum) + " — J+"
                           + str(_j) + "/20 (minimum 20 jours — 20 mystères — sinon "
                           "jusqu’à la prochaine prière mensuelle)"
                           + (" ✅ à archiver à la prochaine prière mensuelle" if _j >= 20 else ""))
            else:
                st.caption("🆕 Reçue le " + str(dsoum))
            b1, b2 = st.columns(2)
            with b1:
                if statut == 'recue':
                    if st.button("🕊️ Prise en prière", key=f"int_pri_{iid}",
                                 width="stretch", type="primary"):
                        c.execute("UPDATE intentions_equipes SET statut='en_priere', "
                                  "date_statut=? WHERE id=?",
                                  (date.today().isoformat(), iid))
                        commit_and_sync()
                        st.rerun()
                else:
                    st.button("🕊️ En prière", key=f"int_pri_ok_{iid}",
                              width="stretch", disabled=True)
            with b2:
                if st.button("🗄️ Archiver", key=f"int_arc_{iid}", width="stretch"):
                    c.execute("UPDATE intentions_equipes SET statut='archivee', "
                              "date_statut=? WHERE id=?",
                              (date.today().isoformat(), iid))
                    commit_and_sync()
                    st.rerun()
            # v7.27.6 — ✏️ CORRIGER LE TEXTE (visiteurs comme membres) : la
            # boîte de réception ne proposait que 🕊️ et 🗄️ — une coquille
            # restait pour toujours. La correction vit dans un checkbox :
            # elle s'ouvre sans cliquer dans le texte, le 💾 enregistre via
            # le callback (statut et dates intacts) et referme la zone.
            if st.checkbox("✏️ Corriger le texte", key=f"int_ed_{iid}"):
                st.text_area("Texte corrigé — relisez avant d'enregistrer :",
                             value=texte, key=f"int_txt_{iid}", height=150)
                st.button("💾 Enregistrer la correction", key=f"int_sav_{iid}",
                          width="stretch", type="primary",
                          on_click=_corriger_intention,
                          args=(iid, f"int_ed_{iid}", f"int_txt_{iid}", texte))
    if archivees:
        st.markdown("---")
        with st.expander(f"🗄️ Archives des intentions ({len(archivees)})"):
            for (iid, texte, auteur, contact, anon, dsoum, dstat) in archivees:
                qui = "Anonyme" if anon else (auteur or "Membre")
                st.markdown("**" + str(dsoum) + " — " + qui + "**")
                if not anon and (contact or "").strip():
                    st.caption("📞 Contact : " + str(contact).strip())
                st.write(texte)
                if st.button("🗑️ Supprimer définitivement", key=f"int_del_{iid}"):
                    c.execute("DELETE FROM intentions_equipes WHERE id=?", (iid,))
                    commit_and_sync()
                    st.rerun()
                st.markdown("---")
    # v7.9.19 — LA CHAÎNE D'ABORD : c'est elle qui pourvoit la réserve —
    # dans « ⛓️ Enregistrer la chaîne d'une séance », la liste des membres
    # s'affiche à la verticale avec, en face de chacun, la zone de saisie de
    # son intention (elle rejoint directement la 📚 réserve, sans passer par
    # la 🕯️ Zone du jour). Puis la réserve, qui montre ce que la chaîne a
    # pourvu ; la traduction est au modèle demandé : « X prie pour Y — N°
    # méd. Z. »
    bloc_chaine_seance([(eid, "")], "eq")
    _bloc_reserve_equipe(eid)


# ====================================================================
# v7.10.0 — L'ENVOI EN MISSION (les deux fiches du responsable d'équipe)
# La FICHE D'ENVOI EN MISSION porte la proposition : objectif, date,
# lieu et la liste des personnes envoyées. La FICHE DE RAPPORT DE
# MISSION recueille le retour : déroulement, grâces, difficultés,
# propositions. Chaque fiche s'imprime (ou s'enregistre en PDF) d'un
# clic — elle seule sort sur le papier, rien d'autre de la page.
# ====================================================================
_ID_FICHE = "fiche-imprimable-mission"


def _logo_mission_b64():
    """Le chapelet doré des Équipes du Rosaire, porté par la fiche."""
    _ici = os.path.dirname(os.path.abspath(__file__))
    for _chemin in (os.path.join(_ici, "..", "images", "logo.png"),
                    os.path.join("images", "logo.png"),
                    os.path.join(_ici, "..", "static",
                                 "logo_equipes_rosaire.png")):
        try:
            if os.path.exists(_chemin):
                return ("data:image/png;base64,"
                        + base64.b64encode(open(_chemin, "rb").read()).decode())
        except Exception:
            continue
    return None


def _grille_participants(participants):
    """La table des envoyés, ligne à ligne — membres et venus d'ailleurs."""
    if not participants:
        return ('<div class="fm-ligne-vide">Personne n\u2019est encore inscrit '
                'sur cette mission.</div>')
    _lignes = ""
    for _i, p in enumerate(participants, start=1):
        _nom = html.escape(str(p.get("nom") or "—"))
        _num = html.escape(str(p.get("numero_med") or "—"))
        _contact = html.escape(str(p.get("contact") or "—"))
        _hors = (' <span class="fm-hors">hors équipe</span>'
                 if p.get("externe") else "")
        _lignes += ('<tr><td class="fm-num">' + str(_i) + '</td>'
                    '<td>' + _nom + _hors + '</td>'
                    '<td>' + _num + '</td>'
                    '<td>' + _contact + '</td></tr>')
    return ('<table class="fm-table">'
            '<thead><tr><th>N°</th><th>Nom et prénoms</th>'
            '<th>N° méd.</th><th>Contact</th></tr></thead>'
            '<tbody>' + _lignes + '</tbody></table>')


_CSS_FICHE = """
  .fm-fiche { font-family: Georgia, 'Times New Roman', serif; color:#1a1a2e;
              background:#ffffff; border:2px solid #1A237E; border-radius:12px;
              padding:26px 30px; margin:10px 4px; line-height:1.5; }
  .fm-fiche * { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .fm-tete { text-align:center; border-bottom:3px double #FFD700;
             padding-bottom:12px; margin-bottom:14px; }
  .fm-tete img { height:74px; margin-bottom:6px; }
  .fm-tete .fm-mouvement { font-size:0.98rem; font-weight:bold;
                           letter-spacing:2px; color:#1A237E;
                           text-transform:uppercase; }
  .fm-tete .fm-diocese { font-size:0.85rem; color:#4527a0; }
  .fm-titre { text-align:center; font-size:1.28rem; font-weight:bold;
              color:#1A237E; letter-spacing:1.5px; margin:14px 0 2px;
              text-transform:uppercase; }
  .fm-soustitre { text-align:center; font-size:0.88rem; font-style:italic;
                  color:#555; margin-bottom:14px; }
  .fm-bandeau { display:flex; flex-wrap:wrap; gap:6px 22px; font-size:0.92rem;
                background:#e8eaf6; border-radius:8px; padding:10px 14px;
                margin:10px 0 14px; }
  .fm-bandeau b { color:#1A237E; }
  .fm-bloc { margin:12px 0; }
  .fm-bloc .fm-etiquette { font-size:0.8rem; font-weight:bold;
                           text-transform:uppercase; letter-spacing:1px;
                           color:#1A237E; margin-bottom:4px; }
  .fm-bloc .fm-texte { border:1px solid #c5cae9; border-radius:8px;
                       padding:10px 12px; font-size:0.95rem;
                       background:#fafaff; white-space:pre-wrap; }
  .fm-table { width:100%; border-collapse:collapse; font-size:0.92rem;
              margin-top:6px; }
  .fm-table th { background:#1A237E; color:#ffffff; padding:7px 9px;
                 text-align:left; font-size:0.82rem; letter-spacing:0.5px; }
  .fm-table td { border:1px solid #c5cae9; padding:7px 9px; }
  .fm-table tr:nth-child(even) td { background:#f3f5fb; }
  .fm-num { width:34px; text-align:center; font-weight:bold; color:#1A237E; }
  .fm-hors { font-size:0.72rem; background:#fff3cd; border:1px solid #ffd54f;
             border-radius:8px; padding:1px 7px; margin-left:6px;
             font-style:italic; }
  .fm-ligne-vide { font-size:0.9rem; font-style:italic; color:#777;
                   padding:8px 0; }
  .fm-priere { text-align:center; font-style:italic; color:#4527a0;
               font-size:0.95rem; margin:18px 10px 6px; }
  .fm-signatures { display:flex; justify-content:space-between; gap:20px;
                   margin-top:26px; }
  .fm-signatures .fm-sig { flex:1; text-align:center; font-size:0.88rem; }
  .fm-signatures .fm-sig .fm-role { font-weight:bold; color:#1A237E;
                                    margin-bottom:52px; }
  .fm-signatures .fm-sig .fm-nom { border-top:1px solid #999;
                                   padding-top:5px; font-size:0.82rem;
                                   color:#444; }
  .fm-pied { text-align:center; font-size:0.72rem; color:#888;
             margin-top:16px; border-top:1px solid #e0e0e0; padding-top:8px; }
"""


def _entete_fiche_mission(titre_fiche, soustitre):
    """Tête commune des deux fiches (mouvement, diocèse, titre)."""
    _logo = _logo_mission_b64()
    return ('<div class="fm-tete">'
            + ('<img src="' + _logo + '" alt="">' if _logo else "")
            + '<div class="fm-mouvement">Équipes du Rosaire</div>'
            + '<div class="fm-diocese">Diocèse de Grand-Bassam — '
            + '« Équipier : l\u2019évangile avec Marie ! »</div></div>'
            + '<div class="fm-titre">' + titre_fiche + '</div>'
            + '<div class="fm-soustitre">' + soustitre + '</div>')


def _periode_mission_txt(mission, eid=None):
    """v7.11.1 — Le texte de la PÉRIODE d'une mission : « du 24/10/2026 au
    21/11/2026 », ou « du 24/10/2026 jusqu'à la prochaine séance » tant
    que la séance suivante n'a pas été enregistrée (dès qu'elle l'est, la
    période se referme toute seule sur sa date). Les missions anciennes
    (une seule date) affichent « du … » à la hauteur de leur date."""
    _deb = str(mission.get("date_debut") or mission.get("date_mission") or "").strip()
    _deb_txt = "—"
    try:
        if _deb:
            _deb_txt = safe_date(_deb).strftime("%d/%m/%Y")
    except Exception:
        _deb_txt = _deb or "—"
    _fin = str(mission.get("date_fin") or "").strip()
    if not _fin and eid and _deb:
        _fin = mission_prochaine_seance(eid, _deb) or ""
    if _fin:
        try:
            _fin_txt = safe_date(_fin).strftime("%d/%m/%Y")
        except Exception:
            _fin_txt = _fin
        return f"du {_deb_txt} au {_fin_txt}"
    return f"du {_deb_txt} jusqu'à la prochaine séance"


def _bandeau_mission(mission, nom_equipe, nom_paroisse, eid=None):
    """Ligne d'identité de la mission (équipe, paroisse, période, lieu).
    v7.11.1 — la DATE laisse place à la PÉRIODE (une mission se déroule du
    lendemain de la dernière séance de prière jusqu'à la prochaine séance)
    et le groupe envoyé s'affiche quand l'équipe se scinde."""
    _groupe = str(mission.get("groupe") or "").strip().upper()
    _grp_txt = (" — groupe " + _groupe) if _groupe else ""
    return ('<div class="fm-bandeau">'
            '<span>✈️ <b>Équipe :</b> ' + html.escape(nom_equipe) + _grp_txt
            + '</span>'
            '<span>🏘️ <b>Paroisse :</b> ' + html.escape(nom_paroisse or "—")
            + '</span>'
            '<span>🗓️ <b>Période :</b> '
            + html.escape(_periode_mission_txt(mission, eid)) + '</span>'
            '<span>📍 <b>Lieu :</b> ' + html.escape(mission.get("lieu") or "—")
            + '</span></div>')


def _fiche_envoi_html(mission, nom_equipe, nom_paroisse, resp_equipe,
                      resp_paroisse):
    """La FICHE D'ENVOI EN MISSION — la proposition remise au responsable :
    objectif de la mission et liste des personnes envoyées."""
    _participants = mission.get("participants") or []
    _corps = (
        _entete_fiche_mission(
            "Fiche d\u2019envoi en mission",
            "Proposition préparée par le responsable d\u2019équipe — "
            "à présenter pour bénédiction et accord")
        + _bandeau_mission(mission, nom_equipe, nom_paroisse)
        + '<div class="fm-bloc"><div class="fm-etiquette">🎯 Objectif de la mission</div>'
        + '<div class="fm-texte">' + html.escape(mission.get("objectif") or "—")
        + '</div></div>'
        + '<div class="fm-bloc"><div class="fm-etiquette">👥 Personnes envoyées en mission ('
        + str(len(_participants)) + ')</div>'
        + _grille_participants(_participants) + '</div>'
        + '<div class="fm-priere">« Allez partout dans le monde, et proclamez '
        'la Bonne Nouvelle à toute la création. » — Marc 16, 15<br>'
        'Que La Vierge Marie, Étoile de la nouvelle évangélisation, '
        'accompagne chaque envoyé.</div>'
        + '<div class="fm-signatures">'
        + '<div class="fm-sig"><div class="fm-role">Le Responsable de l\u2019équipe</div>'
        + '<div class="fm-nom">' + html.escape(resp_equipe or "") + '</div></div>'
        + '<div class="fm-sig"><div class="fm-role">Le Responsable paroissial</div>'
        + '<div class="fm-nom">' + html.escape(resp_paroisse or "") + '</div></div>'
        + '</div>'
        + '<div class="fm-pied">Fiche d\u2019envoi en mission — préparée le '
        + html.escape(str(mission.get("date_envoi") or ""))
        + ' par ' + html.escape(str(mission.get("auteur_nom") or "—"))
        + '</div>')
    return '<div class="fm-fiche" id="' + _ID_FICHE + '">' + _corps + '</div>'


def _fiche_rapport_html(mission, nom_equipe, nom_paroisse, resp_equipe):
    """La FICHE DE RAPPORT DE MISSION — le retour du responsable :
    déroulement, grâces reçues, difficultés, propositions."""
    _r = mission.get("rapport") or {}
    _eff = _r.get("participants_effectifs") or []
    _corps = (
        _entete_fiche_mission(
            "Fiche de rapport de mission",
            "Retour de la mission confiée — remis par le responsable "
            "d\u2019équipe après la mission")
        + _bandeau_mission(mission, nom_equipe, nom_paroisse)
        + '<div class="fm-bloc"><div class="fm-etiquette">🎯 Rappel de l\u2019objectif</div>'
        + '<div class="fm-texte">' + html.escape(mission.get("objectif") or "—")
        + '</div></div>'
        + '<div class="fm-bloc"><div class="fm-etiquette">👥 Personnes ayant porté la mission</div>'
        + '<div class="fm-texte">'
        + (html.escape(" · ".join(_eff)) if _eff
           else html.escape(" · ".join(str(p.get("nom") or "")
                                       for p in (mission.get("participants")
                                                 or [])) or "—"))
        + '</div></div>'
        + '<div class="fm-bloc"><div class="fm-etiquette">📖 Déroulement de la mission</div>'
        + '<div class="fm-texte">' + html.escape(_r.get("deroulement") or "—")
        + '</div></div>'
        + '<div class="fm-bloc"><div class="fm-etiquette">✨ Grâces reçues et moments forts</div>'
        + '<div class="fm-texte">' + html.escape(_r.get("graces") or "—")
        + '</div></div>'
        + '<div class="fm-bloc"><div class="fm-etiquette">🌫️ Difficultés rencontrées</div>'
        + '<div class="fm-texte">' + html.escape(_r.get("difficultes") or "—")
        + '</div></div>'
        + '<div class="fm-bloc"><div class="fm-etiquette">🌱 Propositions et suites à donner</div>'
        + '<div class="fm-texte">' + html.escape(_r.get("propositions") or "—")
        + '</div></div>'
        + '<div class="fm-priere">« Racontez-leur ce que le Seigneur a fait '
        'pour vous. » — Que la joie de cette mission porte du fruit.</div>'
        + '<div class="fm-signatures">'
        + '<div class="fm-sig"><div class="fm-role">Le Responsable du groupe</div>'
        + '<div class="fm-nom"></div></div>'
        + '<div class="fm-sig"><div class="fm-role">Le Responsable de l\u2019équipe</div>'
        + '<div class="fm-nom">' + html.escape(resp_equipe or "") + '</div></div>'
        + '</div>'
        + '<div class="fm-pied">Fiche de rapport de mission — mission « '
        + html.escape(str(mission.get("titre") or "")) + ' » · rapport noté le '
        + html.escape(str(mission.get("date_rapport") or ""))
        + '</div>')
    return '<div class="fm-fiche" id="' + _ID_FICHE + '">' + _corps + '</div>'


def _cp1252_propre(t):
    """Le texte prêt pour le PDF : les caractères que les polices de base
    ne connaissent pas (emoji…) sont retirés — le papier garde le français
    entier (accents, œ, guillemets, tirets)."""
    _out = []
    for _ch in str(t or ""):
        try:
            _ch.encode("cp1252")
            _out.append(_ch)
        except Exception:
            pass
    return "".join(_out)


def _fiche_pdf_bytes(genre, mission, nom_equipe, nom_paroisse,
                     sig_gauche_nom, sig_droite_nom):
    """v7.12.0 — LE VRAI PDF DE LA FICHE (« 📄 Enregistrer en PDF ») : une
    page A4 autonome, sobre et nette — en-tête du mouvement, bandeau
    d'identité (équipe, paroisse, période, lieu), blocs, tableau des
    envoyés (fiche d'envoi) et les DEUX signatures. Retourne les octets du
    fichier, ou None si reportlab manque."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm
        from reportlab.lib import colors
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                        Table, TableStyle, HRFlowable,
                                        Image as RLImage)
        import io as _io
    except Exception:
        return None

    _bleu = colors.HexColor("#1A237E")
    _bleuclair = colors.HexColor("#E8EAF6")
    _liseret = colors.HexColor("#C5CAE9")
    _or = colors.HexColor("#C9A227")

    def _sty(nom, taille=9.5, gras=False, ital=False, coul="#1a1a2e",
             centre=False, dessus=0, dessous=3):
        return ParagraphStyle(
            nom, fontName="Helvetica-Bold" if gras else
            ("Helvetica-Oblique" if ital else "Helvetica"), fontSize=taille,
            leading=taille * 1.45, textColor=colors.HexColor(coul),
            alignment=TA_CENTER if centre else 0, spaceBefore=dessous * 0 +
            dessus, spaceAfter=dessous)

    _s_mvt = _sty("mvt", 11, gras=True, coul="#1A237E", centre=True, dessous=1)
    _s_dio = _sty("dio", 8.5, ital=True, coul="#4527a0", centre=True, dessous=2)
    _s_titre = _sty("titre", 13.5, gras=True, coul="#1A237E", centre=True,
                    dessus=6, dessous=1)
    _s_soustitre = _sty("soustitre", 8.8, ital=True, coul="#555555",
                        centre=True, dessous=8)
    _s_etiq = _sty("etiq", 7.8, gras=True, coul="#1A237E", dessous=2)
    _s_txt = _sty("txt", 9.3, dessous=6)
    _s_priere = _sty("priere", 9, ital=True, coul="#4527a0", centre=True,
                     dessus=8, dessous=6)
    _s_role = _sty("role", 8.6, gras=True, coul="#1A237E", centre=True,
                   dessous=0)
    _s_nom = _sty("nom", 8.2, coul="#444444", centre=True, dessous=0)
    _s_pied = _sty("pied", 7.2, coul="#888888", centre=True, dessus=10,
                   dessous=0)
    _s_cell = _sty("cell", 9, dessous=0)
    _s_cell_h = _sty("cellh", 8.2, gras=True, coul="#ffffff", dessous=0)

    _histoire = []          # le fil de la page
    _logo = None
    for _chemin in (os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "..", "images", "logo.png"),
                    os.path.join("images", "logo.png"),
                    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "..", "static",
                                 "logo_equipes_rosaire.png")):
        if os.path.exists(_chemin):
            _logo = _chemin
            break

    def _bloc(etiquette, texte):
        _histoire.append(Paragraph(_cp1252_propre(etiquette), _s_etiq))
        _cellule = Table(
            [[Paragraph(_cp1252_propre(texte or "—"), _s_txt)]],
            colWidths=[176 * mm])
        _cellule.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.7, _liseret),
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FAFAFF")),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        _histoire.append(_cellule)
        _histoire.append(Spacer(1, 5 * mm))

    # ── l'en-tête du mouvement ────────────────────────────────────────
    if _logo:
        try:
            from PIL import Image as PILImage
            _l, _h = PILImage.open(_logo).size
            _img = RLImage(_logo, width=17 * mm, height=17 * mm * _h / max(_l, 1))
            _img.hAlign = "CENTER"
            _histoire.append(_img)
            _histoire.append(Spacer(1, 2 * mm))
        except Exception:
            pass
    _histoire.append(Paragraph(_cp1252_propre("ÉQUIPES DU ROSAIRE"), _s_mvt))
    _histoire.append(Paragraph(_cp1252_propre(
        "Diocèse de Grand-Bassam — « Équipier : l\u2019évangile avec Marie ! »"),
        _s_dio))
    _histoire.append(HRFlowable(width="100%", thickness=1.1, color=_or,
                                spaceBefore=2, spaceAfter=1.5))
    _histoire.append(HRFlowable(width="100%", thickness=1.1, color=_or,
                                spaceBefore=0, spaceAfter=4))

    if genre == "envoi":
        _titre = "FICHE D'ENVOI EN MISSION"
        _soustitre = ("Proposition préparée par le responsable d'équipe — "
                      "à présenter pour bénédiction et accord")
        _role_g, _role_d = ("Le Responsable de l'équipe",
                            "Le Responsable paroissial")
    else:
        _titre = "FICHE DE RAPPORT DE MISSION"
        _soustitre = ("Retour de la mission confiée — remis par le "
                      "responsable après la mission")
        _role_g, _role_d = ("Le Responsable du groupe",
                            "Le Responsable de l'équipe")
    _histoire.append(Paragraph(_cp1252_propre(_titre), _s_titre))
    _histoire.append(Paragraph(_cp1252_propre(_soustitre), _s_soustitre))

    # ── le bandeau d'identité (équipe + groupe, paroisse, période, lieu) ──
    _groupe = str(mission.get("groupe") or "").strip().upper()
    _bandeau = Table(
        [[Paragraph(_cp1252_propre("<b>Équipe :</b> " + nom_equipe
                                   + ((" — groupe " + _groupe) if _groupe else "")),
                    _s_cell),
          Paragraph(_cp1252_propre("<b>Paroisse :</b> " + (nom_paroisse or "—")),
                    _s_cell)],
         [Paragraph(_cp1252_propre("<b>Période :</b> "
                                   + _periode_mission_txt(mission)), _s_cell),
          Paragraph(_cp1252_propre("<b>Lieu :</b> "
                                   + (mission.get("lieu") or "—")), _s_cell)]],
        colWidths=[88 * mm, 88 * mm])
    _bandeau.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), _bleuclair),
        ("BOX", (0, 0), (-1, -1), 0.7, _liseret),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, _liseret),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    _histoire.append(_bandeau)
    _histoire.append(Spacer(1, 5 * mm))

    _tampon = lambda t: _cp1252_propre(t)
    if genre == "envoi":
        _bloc("Objectif de la mission", mission.get("objectif") or "—")
        _participants = mission.get("participants") or []
        _histoire.append(Paragraph(_tampon(
            "Personnes envoyées en mission (" + str(len(_participants)) + ")"),
            _s_etiq))
        _lignes_tab = [[Paragraph("N°", _s_cell_h),
                        Paragraph("Nom et prénoms", _s_cell_h),
                        Paragraph("N° méd.", _s_cell_h),
                        Paragraph("Contact", _s_cell_h)]]
        for _i, p in enumerate(_participants, start=1):
            _hors = " (hors équipe)" if p.get("externe") else ""
            _lignes_tab.append([
                Paragraph(str(_i), _s_cell),
                Paragraph(_tampon(str(p.get("nom") or "—") + _hors), _s_cell),
                Paragraph(_tampon(str(p.get("numero_med") or "—")), _s_cell),
                Paragraph(_tampon(str(p.get("contact") or "—")), _s_cell)])
        if not _participants:
            _lignes_tab.append([Paragraph("—", _s_cell),
                                Paragraph("Personne n'est encore inscrit sur "
                                          "cette mission.", _s_cell),
                                Paragraph("—", _s_cell), Paragraph("—", _s_cell)])
        _table = Table(_lignes_tab,
                       colWidths=[12 * mm, 86 * mm, 28 * mm, 50 * mm],
                       repeatRows=1)
        _table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), _bleu),
            ("GRID", (0, 0), (-1, -1), 0.5, _liseret),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F3F5FB")]),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 6)]))
        _histoire.append(_table)
        _histoire.append(Spacer(1, 4 * mm))
        _histoire.append(Paragraph(_tampon(
            "« Allez partout dans le monde, et proclamez la Bonne Nouvelle à "
            "toute la création. » — Marc 16, 15"), _s_priere))
        _histoire.append(Paragraph(_tampon(
            "Que La Vierge Marie, Étoile de la nouvelle évangélisation, "
            "accompagne chaque envoyé."), _s_priere))
    else:
        _r = mission.get("rapport") or {}
        _bloc("Rappel de l'objectif", mission.get("objectif") or "—")
        _eff = _r.get("participants_effectifs") or []
        _qui = (" · ".join(_eff) if _eff else
                " · ".join(str(p.get("nom") or "")
                           for p in (mission.get("participants") or [])) or "—")
        _bloc("Personnes ayant porté la mission", _qui)
        _bloc("Déroulement de la mission", _r.get("deroulement") or "—")
        _bloc("Grâces reçues et moments forts", _r.get("graces") or "—")
        _bloc("Difficultés rencontrées", _r.get("difficultes") or "—")
        _bloc("Propositions et suites à donner", _r.get("propositions") or "—")
        _histoire.append(Paragraph(_tampon(
            "« Racontez-leur ce que le Seigneur a fait pour vous. » — Que la "
            "joie de cette mission porte du fruit."), _s_priere))

    # ── les DEUX signatures ───────────────────────────────────────────
    def _signature(role, nom):
        _t = Table([[Paragraph(_tampon(role), _s_role)],
                    [Spacer(1, 15 * mm)],
                    [Paragraph(_tampon(nom or " "), _s_nom)]],
                   rowHeights=[4.5 * mm, 15 * mm, 6 * mm],
                   colWidths=[74 * mm])
        _t.setStyle(TableStyle([
            ("LINEBELOW", (0, 1), (0, 1), 0.6, colors.HexColor("#999999")),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "BOTTOM")]))
        return _t

    _sigs = Table([[_signature(_role_g, sig_gauche_nom),
                    _signature(_role_d, sig_droite_nom)]],
                  colWidths=[89 * mm, 89 * mm], hAlign="CENTER")
    _sigs.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4)]))
    _histoire.append(_sigs)

    if genre == "envoi":
        _pied = ("Fiche d'envoi en mission — préparée le "
                 + str(mission.get("date_envoi") or "") + " par "
                 + str(mission.get("auteur_nom") or "—"))
    else:
        _pied = ("Fiche de rapport de mission — mission « "
                 + str(mission.get("titre") or "") + " » · rapport noté le "
                 + str(mission.get("date_rapport") or ""))
    _histoire.append(Spacer(1, 4 * mm))
    _histoire.append(HRFlowable(width="100%", thickness=0.5,
                                color=colors.HexColor("#E0E0E0"),
                                spaceBefore=0, spaceAfter=3))
    _histoire.append(Paragraph(_tampon(_pied), _s_pied))

    _tampon_mem = _io.BytesIO()
    _doc = SimpleDocTemplate(
        _tampon_mem, pagesize=A4, leftMargin=17 * mm, rightMargin=17 * mm,
        topMargin=14 * mm, bottomMargin=14 * mm,
        title=_cp1252_propre(_titre), author="Équipes du Rosaire — "
        "Diocèse de Grand-Bassam")
    _doc.build(_histoire)
    return _tampon_mem.getvalue()


def _rendre_fiche_imprimable(fiche_html, nom_fichier, genre="envoi",
                             mission=None, nom_equipe="", nom_paroisse="",
                             sig_gauche_nom="", sig_droite_nom=""):
    """v7.12.0 — LA FICHE PRÊTE À SORTIR : ① le bouton DÉDIÉ
    « 📄 Enregistrer la fiche en PDF » (un vrai fichier A4, prêt à
    imprimer, à envoyer sur WhatsApp ou à garder) ; ② l'APERÇU DANS SON
    CADRE — la fiche vit seule dans son document (fond blanc, marges
    A4), comme elle sortira : le bouton 🖨️ posé DANS l'aperçu n'imprime
    qu'elle, jamais le reste de la page."""
    _c1, _c2 = st.columns(2)
    with _c1:
        _pdf = None
        if mission is not None:
            try:
                _pdf = _fiche_pdf_bytes(genre, mission, nom_equipe,
                                        nom_paroisse, sig_gauche_nom,
                                        sig_droite_nom)
            except Exception:
                _pdf = None
        if _pdf:
            st.download_button(
                "📄 Enregistrer la fiche en PDF",
                data=_pdf,
                file_name=nom_fichier.rsplit(".", 1)[0] + ".pdf",
                mime="application/pdf", width="stretch",
                key="pdf_" + nom_fichier)
        else:
            st.caption("📄 Le PDF n'est pas disponible ici — l'aperçu "
                       "ci-dessous reste imprimable.")
    with _c2:
        st.markdown(
            '<div style="font-size:0.82rem; opacity:0.8; margin-top:0.7rem;">'
            '🖨️ L\u2019impression se lance depuis le bouton DANS l\u2019aperçu '
            'ci-dessous : elle ne sort que la fiche.</div>',
            unsafe_allow_html=True)
    # l'aperçu : le document autonome DANS son cadre, à hauteur juste
    _css_cadre = '''
            html, body { background:#ffffff; margin:0; padding:0; }
            .fm-fiche { margin:8px auto; max-width:820px; }
            .barre { text-align:center; margin:10px 0 14px; }
            .barre button { background:#1A237E; color:#fff; border:none;
                border-radius:24px; padding:10px 26px; font-size:0.95rem;
                font-weight:bold; cursor:pointer; }
            @media print {
                html, body { background:#fff; padding:0; }
                .barre { display:none; }
                .fm-fiche { border:none; margin:0; border-radius:0; }
                @page { margin: 12mm; }
            }
        '''
    _script_cadre = '''
        <script>
        function _fm_ajuster(){ try { var f = window.frameElement;
            if (f) { f.style.height =
              (document.documentElement.scrollHeight + 26) + 'px'; } }
          catch(e) {} }
        window.addEventListener('load', _fm_ajuster);
        setTimeout(_fm_ajuster, 350); setTimeout(_fm_ajuster, 1400);
        </script></body></html>'''
    _autonome = (
        '<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, '
        'initial-scale=1"><title>' + html.escape(nom_fichier)
        + '</title><style>' + _CSS_FICHE + _css_cadre
        + '</style></head><body>'
        '<div class="barre"><button onclick="window.print()">🖨️ Imprimer '
        'la fiche</button></div>'
        + fiche_html + _script_cadre)
    _haut = max(1000, min(4200, 760 + len(fiche_html) // 4))
    comp_html(_autonome, height=_haut)


_STATUTS_MISSION = {"envoi": "🟡 Proposition prête (fiche d'envoi)",
                    "rapportee": "✅ Rapport de mission reçu"}


def _onglet_missions(eid, pid, nom_equipe):
    """✈️ ENVOI EN MISSION — le responsable prépare l'envoi (fiche
    imprimable : personnes + objectif) puis range le retour (fiche de
    rapport imprimable). Les fiches se gardent dans l'équipe, prêtes à
    être re-imprimées.
    v7.11.1 — LA MISSION SE DÉROULE SUR UNE PÉRIODE : du lendemain de la
    dernière séance de prière mensuelle jusqu'à la prochaine séance (la
    fin se referme toute seule dès que la séance suivante est
    enregistrée). ET L'ÉQUIPE PEUT SE SCINDER : chaque mission porte son
    groupe (A…Z) et l'onglet se range en « ✈️ Les missions de l'équipe :
    groupe A / groupe B / … »."""
    _info_eq = c.execute("SELECT responsable FROM equipes WHERE id=?",
                         (eid,)).fetchone()
    _resp_eq = (_info_eq[0] if _info_eq and _info_eq[0] else
                st.session_state.get('username', ""))
    _resp_par = None
    if pid:
        _r = c.execute("SELECT responsable FROM paroisses WHERE id=?",
                       (pid,)).fetchone()
        _resp_par = _r[0] if _r else None

    # v7.11.1 — le début PROPOSÉ : le lendemain de la dernière séance de
    # prière mensuelle enregistrée (chaîne de séance) ; sans séance connue,
    # aujourd'hui. La fin, elle, reste ouverte : « jusqu'à la prochaine
    # séance » tant que le responsable ne la fixe pas lui-même.
    _deb_defaut, _note_deb = date.today(), "aucune séance enregistrée pour "\
        "l'instant — le début est proposé à aujourd'hui"
    try:
        _derniere = derniere_chaine_seance(eid)
        if _derniere and _derniere[1]:
            _ds = safe_date(_derniere[1])
            if _ds:
                _deb_defaut = date.fromordinal(_ds.toordinal() + 1)
                _note_deb = ("le lendemain de la dernière séance ("
                             + _ds.strftime("%d/%m/%Y") + ")")
    except Exception:
        pass

    with st.expander("➕ Préparer une mission (fiche d'envoi en mission)"):
        with st.form("form_mission", clear_on_submit=True):
            _titre = st.text_input("Nom de la mission",
                                   placeholder="Ex. : Visite et prière avec "
                                               "les familles de Moossou")
            _objectif = st.text_area(
                "Objectif de la mission (ce que la mission vient chercher)",
                height=90,
                placeholder="Ex. : porter la prière du Rosaire aux familles "
                            "éloignées, retrouver les membres absents, "
                            "inviter de nouveaux équipiers…")
            _c1, _c2, _c3 = st.columns(3)
            with _c1:
                _date_deb = st.date_input(
                    "🗓️ Début de la mission", value=_deb_defaut,
                    help="Proposé d'office : " + _note_deb + ".")
            with _c2:
                _date_fin = st.date_input(
                    "Fin de la mission (facultatif)", value=None,
                    help="Laisse vide : la mission court jusqu'à la "
                         "prochaine séance de prière — dès qu'elle est "
                         "enregistrée, la période se referme sur sa date.")
            with _c3:
                _groupe = st.selectbox(
                    "✈️ Groupe envoyé en mission",
                    list("ABCDEFGHIJ"), index=0,
                    help="L'équipe peut se scinder en plusieurs groupes "
                         "(une équipe compte 12 membres au maximum — 20 à "
                         "Notre Dame de l'Assomption : même par groupes de "
                         "2, la lettre J suffit). Chaque groupe porte ses "
                         "propres missions.")
            with _c1:
                _lieu = st.text_input("Lieu / quartier / familles visitées")
            with _c2:
                st.markdown(
                    '<div style="font-size:0.82rem; opacity:0.75; '
                    'margin-top:0.6rem;">🛐 Une mission se déroule du '
                    'lendemain de la dernière séance de prière mensuelle '
                    'jusqu\u2019à la prochaine.</div>',
                    unsafe_allow_html=True)
            _membres = c.execute(
                """SELECT id, matloc, nom, prenom, numero_meditation,
                          whatsapp FROM membres
                   WHERE equipe_id=? AND statut='actif'
                   ORDER BY nom, prenom""", (eid,)).fetchall()
            _opts = {f"{m[2]} {m[3]} — N° méd. {m[4] or '?'}": m
                     for m in _membres}
            _choisis = st.multiselect(
                "👥 Personnes de l'équipe envoyées en mission",
                list(_opts.keys()))
            _hors = st.text_area(
                "➕ Personnes venues d'ailleurs (une par ligne — "
                "facultatif)", height=70,
                placeholder="Ex. : Frère Jean-Baptiste\nSœur Marie-Claire")
            if st.form_submit_button("✈️ Ouvrir la mission et préparer la fiche",
                                     type="primary", width="stretch"):
                if not _titre.strip():
                    st.error("Donne d'abord un nom à la mission.")
                elif not _objectif.strip():
                    st.error("L'objectif de la mission est le cœur de la "
                             "fiche — écris-le.")
                elif not _choisis and not _hors.strip():
                    st.error("Liste au moins une personne envoyée en mission.")
                elif (_date_deb and _date_fin and _date_fin < _date_deb):
                    st.error("La fin de la mission ne peut pas précéder son "
                             "début.")
                else:
                    _participants = []
                    for _lbl in _choisis:
                        _m = _opts[_lbl]
                        _participants.append({
                            "nom": f"{_m[2]} {_m[3]}".strip(),
                            "matloc": _m[1],
                            "numero_med": _m[4],
                            "contact": _m[5] or "",
                            "externe": 0})
                    for _l in _hors.split("\n"):
                        _l = _l.strip()
                        if _l:
                            _participants.append({"nom": _l, "matloc": None,
                                                  "numero_med": None,
                                                  "contact": "", "externe": 1})
                    _mid = mission_creer(
                        eid, pid, _titre.strip(), _objectif.strip(),
                        date_mission=(_date_deb.isoformat() if _date_deb
                                      else None),
                        lieu=(_lieu.strip() or None),
                        participants=_participants,
                        auteur_nom=st.session_state.get('username'),
                        date_debut=(_date_deb.isoformat() if _date_deb
                                    else None),
                        date_fin=(_date_fin.isoformat() if _date_fin
                                  else None),
                        groupe=_groupe)
                    if _mid:
                        st.session_state["flash_success"] = (
                            "✈️ Mission ouverte pour le groupe " + _groupe
                            + " ! Ta fiche d'envoi est prête juste en "
                              "dessous — imprime-la.")
                        st.rerun()
                    else:
                        st.error("La mission n'a pas pu être ouverte — "
                                 "réessaie.")

    _missions = missions_equipe(eid)
    if not _missions:
        st.info("Aucune mission pour le moment — ouvre la première : la fiche "
                "d'envoi en mission naîtra de ta préparation.")
        return
    # v7.11.1 — L'ÉQUIPE SE SCINDE : les missions se rangent par groupe
    # (A, B, … J), chacune sous son « ✈️ Les missions de l'équipe N : groupe
    # X ». Une mission ancienne sans groupe connu rejoint le groupe A —
    # rien ne se perd, rien ne se déplace hors de son groupe.
    # v7.12.0 — LE TITRE IDENTIFIE L'ÉQUIPE (« équipe 3 : groupe A ») et le
    # compteur de missions est retiré (demande : « ce compteur est de trop »).
    _par_groupe = {}
    for _m in _missions:
        _g = str(_m[13] if len(_m) > 13 else "").strip().upper() or "A"
        if not ("A" <= _g <= "J"):
            _g = "A"
        _par_groupe.setdefault(_g, []).append(_m)
    for _g in sorted(_par_groupe):
        _liste_g = _par_groupe[_g]
        st.markdown("#### ✈️ Les missions de l'équipe " + str(eid)
                    + " : groupe " + _g)
        for (_mid, _titre, _objectif, _date_m, _lieu, _part_json, _statut,
             _date_envoi, _auteur, _rapport_json, _date_rapport,
             _date_debut, _date_fin, _groupe_m) in _liste_g:
            try:
                _participants = json.loads(_part_json or "[]")
            except Exception:
                _participants = []
            try:
                _rapport = json.loads(_rapport_json or "{}")
            except Exception:
                _rapport = {}
            _mission = {"id": _mid, "titre": _titre, "objectif": _objectif,
                        "date_mission": _date_m, "lieu": _lieu,
                        "participants": _participants, "statut": _statut,
                        "date_envoi": _date_envoi, "auteur_nom": _auteur,
                        "rapport": _rapport, "date_rapport": _date_rapport,
                        "date_debut": _date_debut, "date_fin": _date_fin,
                        "groupe": _groupe_m}
            _periode = _periode_mission_txt(_mission, eid)
            _badge = _STATUTS_MISSION.get(_statut, _statut)
            with st.expander("✈️ " + _titre + " — " + _periode
                             + "   ·   " + _badge):
                _c1, _c2, _c3 = st.columns(3)
                with _c1:
                    if st.button("🖨️ Fiche d'envoi", key=f"mi_env_{_mid}",
                                 width="stretch", type="primary"):
                        st.session_state["mission_fiche"] = ("envoi", _mid)
                with _c2:
                    if st.button("📝 Rapport de mission", key=f"mi_rap_{_mid}",
                                 width="stretch"):
                        st.session_state["mission_fiche"] = ("rapport", _mid)
                with _c3:
                    if st.button("🗑️ Supprimer", key=f"mi_del_{_mid}",
                                 width="stretch",
                                 help="Retire définitivement cette mission "
                                      "(essai erroné)."):
                        st.session_state["mission_suppr"] = _mid
                if st.session_state.get("mission_suppr") == _mid:
                    st.warning("Retirer définitivement « " + _titre + " » et "
                               "son rapport ?")
                    _c1, _c2 = st.columns(2)
                    with _c1:
                        if st.button("✅ Oui, retirer", key=f"mi_del_ok_{_mid}",
                                     width="stretch"):
                            mission_supprimer(_mid)
                            st.session_state.pop("mission_suppr", None)
                            st.session_state["flash_success"] = (
                                "🗑️ Mission retirée.")
                            st.rerun()
                    with _c2:
                        if st.button("↩️ Non, la garder",
                                     key=f"mi_del_no_{_mid}",
                                     width="stretch"):
                            st.session_state.pop("mission_suppr", None)
                            st.rerun()

                st.markdown("🎯 **Objectif :** " + (_objectif or "—"))
                st.markdown("🗓️ **Période :** " + _periode
                            + "  ·  📍 **Lieu :** " + (_lieu or "—"))
                if _participants:
                    st.caption("👥 " + " · ".join(
                        str(p.get("nom") or "?")
                        + (" (hors équipe)" if p.get("externe") else "")
                        for p in _participants))
                if _rapport:
                    _r = _rapport
                    st.markdown("📝 **Rapport reçu le "
                                + str(_date_rapport or "?") + "** — "
                                "déroulement, grâces, difficultés et "
                                "propositions sont gardés dans la fiche de "
                                "rapport.")

                # ── la fiche demandée ────────────────────────────────
                _demande = st.session_state.get("mission_fiche")
                if _demande and _demande[1] == _mid:
                    _genre = _demande[0]
                    if _genre == "envoi":
                        st.markdown("### 🖨️ La fiche d'envoi en mission")
                        _rendre_fiche_imprimable(
                            _fiche_envoi_html(_mission, nom_equipe,
                                              _nom_par(pid), _resp_eq,
                                              _resp_par),
                            f"fiche_envoi_mission_{_mid}.html",
                            genre="envoi", mission=_mission,
                            nom_equipe=nom_equipe, nom_paroisse=_nom_par(pid),
                            sig_gauche_nom=(_resp_eq or ""),
                            sig_droite_nom=(_resp_par or ""))
                    else:
                        if not _rapport:
                            st.info("Le rapport n'est pas encore rempli — "
                                    "remplis-le ci-dessous, la fiche naîtra "
                                    "de tes mots.")
                        else:
                            st.markdown(
                                "### 🖨️ La fiche de rapport de mission")
                            _rendre_fiche_imprimable(
                                _fiche_rapport_html(_mission, nom_equipe,
                                                    _nom_par(pid), _resp_eq),
                                f"fiche_rapport_mission_{_mid}.html",
                                genre="rapport", mission=_mission,
                                nom_equipe=nom_equipe,
                                nom_paroisse=_nom_par(pid),
                                sig_gauche_nom="",
                                sig_droite_nom=(_resp_eq or ""))

                # ── le rapport : remplir / corriger ──────────────────
                with st.expander("📝 " + ("Corriger le rapport de mission"
                                          if _rapport else
                                          "Remplir le rapport de mission "
                                          "(après la mission)")):
                    with st.form(f"form_rapport_{_mid}"):
                        _r0 = _rapport or {}
                        _der = st.text_area("📖 Déroulement de la mission "
                                            "(ce qui s'est passé)",
                                            value=_r0.get("deroulement", ""),
                                            height=90)
                        _gra = st.text_area("✨ Grâces reçues et moments forts",
                                            value=_r0.get("graces", ""),
                                            height=80)
                        _dif = st.text_area("🌫️ Difficultés rencontrées",
                                            value=_r0.get("difficultes", ""),
                                            height=70)
                        _pro = st.text_area(
                            "🌱 Propositions et suites à donner",
                            value=_r0.get("propositions", ""), height=70)
                        _noms = [str(p.get("nom") or "")
                                 for p in _participants]
                        _eff0 = [n for n in (_r0.get("participants_effectifs")
                                             or []) if n in _noms]
                        _eff = st.multiselect(
                            "👥 Personnes ayant effectivement porté la "
                            "mission", _noms, default=_eff0)
                        if st.form_submit_button(
                                "💾 Enregistrer le rapport de mission",
                                type="primary", width="stretch"):
                            if not _der.strip():
                                st.error("Raconte au moins le déroulement — "
                                         "c'est le cœur du rapport.")
                            else:
                                mission_rapport_enregistrer(_mid, {
                                    "deroulement": _der.strip(),
                                    "graces": _gra.strip(),
                                    "difficultes": _dif.strip(),
                                    "propositions": _pro.strip(),
                                    "participants_effectifs": _eff})
                                st.session_state["flash_success"] = (
                                    "✅ Rapport de mission enregistré — la "
                                    "fiche de rapport est prête à être "
                                    "imprimée.")
                                st.rerun()


def _nom_par(pid):
    """Le nom de la paroisse de l'équipe (pour les fiches)."""
    if not pid:
        return None
    try:
        _r = c.execute("SELECT nom FROM paroisses WHERE id=?", (pid,)).fetchone()
        return _r[0] if _r else None
    except Exception:
        return None


def show_equipe():
    eid = st.session_state['equipe_id']
    equipe_info = c.execute("SELECT nom_equipe, responsable, bureau FROM equipes WHERE id=?", (eid,)).fetchone()
    nom_equipe = equipe_info[0] if equipe_info else "Mon équipe"
    
    pid_result = c.execute("SELECT paroisse_id FROM equipes WHERE id=?", (eid,)).fetchone()
    if not pid_result:
        st.error("Équipe introuvable temporairement. Veuillez actualiser la page (F5).")
        return
    pid = pid_result[0]
    max_membres = get_max_membres(eid)

    # v7.15.1 — LA RUBRIQUE « 💬 WhatsApp » RÉTABLIE (demande du diocèse) :
    # le menu retrouve son nom d'origine et la page son titre « 💬 Messages
    # WhatsApp - Équipe x ». La relance (née en v7.14.4 dans la caisse, mue
    # en onglet en v7.15.0) reste à sa place — l'onglet « 📣 Relances » dans
    # afficher_whatsapp_tabs, à la place de la section « 📢 Rappels
    # réabonnement ». Le meilleur des deux mondes, au mot près.
    # v7.16.3 — LA RUBRIQUE UNIQUE DU 💼 TRÉSORIER (dossier c) : la
    # trésorerie hors du responsable, à la manière du compte communication —
    # le menu ne montre QUE la caisse ; le reste du Gestionnaire ne s'ouvre
    # pas (ni « 👥 Mon équipe », ni les membres, ni le suivi).
    if st.session_state.get('role') == 'tresorier':
        _rubriques_eq = ["💼 Trésorerie"]
    else:
        # v7.16.7 — LA MUE DU RÔLE (le mot de la maison) : « le rôle
        # "Abonnement - Réabonnement" au niveau des entités se mue
        # "Ressources". Le responsable pourra y faire ses contrôles et
        # autres tâches qui lui sont dévolues concernant les finances. »
        # La maison des finances de l'équipe garde tout son contenu — le
        # 💼 Trésorier, lui, garde SA maison (« 💼 Trésorerie »).
        # v7.20.0 — LA NOUVELLE NAVIGATION ÉQUIPE (la disposition demandée) :
        # « 📌 Suivi » monte avant « 💼 Ressources » ; la maison de l'équipe
        # garde ses six rubriques — l'ordre suit la vie de la maison.
        _rubriques_eq = ["👥 Mon équipe", "👤 Mes membres", "📌 Suivi", "💼 Ressources", "💬 WhatsApp", "📦 Archives"]
    # v7.16.7 — la mémoire des sessions suit : l'ancien nom porte le nouveau.
    if st.session_state.get("nav_eq") == "📅 Abonnement - Réabonnement":
        st.session_state["nav_eq"] = "💼 Ressources"
    if "nav_eq" in st.session_state and st.session_state["nav_eq"] not in _rubriques_eq:
        del st.session_state["nav_eq"]
    if "nav_eq" not in st.session_state:
        _rub = lire_menu_session()
        if _rub == "📅 Abonnement - Réabonnement":
            _rub = "💼 Ressources"   # v7.16.7 — l'ancien nom porte le nouveau
        if _rub and _rub in _rubriques_eq:
            st.session_state["nav_eq"] = _rub
            st.session_state["_menu_sync"] = _rub
    menu = st.sidebar.radio("Navigation", _rubriques_eq, key="nav_eq")
    synchroniser_menu_session(menu)

    # CORRECTION MÉMOIRE : Ajout de 'modif_abo_id' au nettoyage pour éviter les formulaires fantômes
    if st.session_state.get('last_menu') != menu:
        for key in ['open_form_eq', 'delete_membre_id', 'modif_abo_id']:
            if key in st.session_state: del st.session_state[key]
        st.session_state['last_menu'] = menu

    if menu == "👥 Mon équipe":
        st.markdown(f'<h2 style="color:#1A237E; font-size: 1.4rem;">👥 {nom_equipe}</h2>', unsafe_allow_html=True)
        eq = c.execute("SELECT responsable, bureau FROM equipes WHERE id=?", (eid,)).fetchone()
        if eq:
            nb = c.execute("SELECT COUNT(*) FROM membres WHERE equipe_id=? AND statut='actif'", (eid,)).fetchone()[0]
            st.markdown(f'<div class="custom-info-box"><b>Responsable :</b> {eq[0]}<br><b>Bureau :</b> {eq[1]}<br><b>Effectif :</b> {nb}/{max_membres} membres</div>', unsafe_allow_html=True)
            with st.expander("✏️ Modifier les informations"):
                nouveau_resp = st.text_input("Nouveau responsable", value=eq[0] or "")
                nouveau_bureau = st.text_area("Nouveau bureau", value=eq[1] or "")
                if st.button("💾 Enregistrer les modifications", key="update_equipe"):
                    if nouveau_resp:
                        c.execute("UPDATE equipes SET responsable=?, bureau=? WHERE id=?", (nouveau_resp, nouveau_bureau, eid))
                        commit_and_sync(); st.success("Informations mises à jour ! ✅"); st.rerun()
                    else: st.error("Le nom du responsable est obligatoire.")

            # v7.16.3 — LE 💼 TRÉSORIER DE LA CAISSE (dossier c) : le
            # responsable voit QUI tient la trésorerie de son équipe.
            # v7.20.0 — LA DÉSIGNATION DÉMÉNAGE CHEZ L'ÉQUIPE (la demande) :
            # « déplacer "💼 Désigner un trésorier" dans "👥 Mon équipe",
            # en lieu et place de la carte "pas encore désigné" ». Le
            # responsable désigne lui-même la personne qui tiendra la caisse ;
            # la paroisse garde la vue du compte et le retrait de l'accès.
            _tres_eq = c.execute("SELECT username FROM utilisateurs WHERE equipe_id=? AND role='tresorier'", (eid,)).fetchone()
            if _tres_eq:
                st.info(f"💼 Trésorier de la caisse : **{_tres_eq[0]}** — cette personne "
                        "ouvre la trésorerie de l'équipe avec son propre accès (la caisse, rien d'autre).")
            else:
                st.info("💼 Trésorier de la caisse : pas encore désigné — désigne ici la personne "
                        "qui tiendra la trésorerie de l'équipe (son propre accès, la caisse rien d'autre).")
                if st.session_state.get('form_tres_eq'):
                    _pid_eq = c.execute("SELECT paroisse_id FROM equipes WHERE id=?", (eid,)).fetchone()
                    _pid_eq = _pid_eq[0] if _pid_eq else None
                    with st.form("form_tresorier_eq"):
                        _nom_tres = st.text_input("Identifiant du trésorier",
                                                  value=f"{st.session_state.get('username', 'equipe')}-tres",
                                                  key="tres_user_eq")
                        _mdp_tres = st.text_input("Mot de passe (laisser vide → généré automatiquement)",
                                                  type="password", key="tres_pwd_eq")
                        _ft1, _ft2 = st.columns(2)
                        if _ft1.form_submit_button("💼 Créer le compte Trésorier", use_container_width=True):
                            _ident_t = (_nom_tres or "").strip()
                            if not _ident_t:
                                st.error("❌ L'identifiant du trésorier est obligatoire.")
                            elif c.execute("SELECT id FROM utilisateurs WHERE username=?", (_ident_t,)).fetchone():
                                st.error("❌ Cet identifiant existe déjà.")
                            else:
                                _mdp_final_t = (_mdp_tres or "").strip() or generer_mot_de_passe()
                                c.execute("INSERT INTO utilisateurs (username, password, role, paroisse_id, equipe_id) VALUES (?,?,?,?,?)",
                                          (_ident_t, hash_password(_mdp_final_t), "tresorier", _pid_eq, eid))
                                commit_and_sync()
                                st.session_state['pwd_tres_eq'] = _mdp_final_t
                                st.session_state['form_tres_eq'] = False
                                st.rerun()
                        if _ft2.form_submit_button("✖ Renoncer", use_container_width=True):
                            st.session_state['form_tres_eq'] = False
                            st.rerun()
                elif st.button("💼 Désigner un trésorier",
                               help="Ouvre un second accès pour l'équipe : la trésorerie seulement, sans le reste du Gestionnaire."):
                    st.session_state['form_tres_eq'] = True
                    st.rerun()
            if st.session_state.get('pwd_tres_eq'):
                st.markdown(f"<div style='background:#e8f5e9;padding:15px;border-radius:10px;border:1px solid #c8e6c9;'>🔑 Nouveau mot de passe du trésorier : <code style='color:#d84315;font-size:1.2rem;'>{st.session_state['pwd_tres_eq']}</code></div>", unsafe_allow_html=True)
                if st.button("OK, j'ai noté le mot de passe"):
                    del st.session_state['pwd_tres_eq']; st.rerun()

    elif menu == "👤 Mes membres":
        st.markdown(f'<h2 style="color:#1A237E;">👤 Membres - {nom_equipe}</h2>', unsafe_allow_html=True)
        if 'open_form_eq' not in st.session_state: st.session_state['open_form_eq'] = None
        _par_row = c.execute("SELECT p.nom FROM paroisses p JOIN equipes e ON p.id = e.paroisse_id WHERE e.id=?", (eid,)).fetchone()
        paroisse_nom = _par_row[0] if _par_row and _par_row[0] else "(paroisse non définie)"
        nb = c.execute("SELECT COUNT(*) FROM membres WHERE equipe_id=? AND statut=?", (eid, 'actif')).fetchone()[0]
        st.info(f"{nb}/{max_membres} membres")
        
        if nb < max_membres:
            if st.button("➕ Ajouter un membre", key="btn_ajout_eq"):
                st.session_state['open_form_eq'] = "ajout" if st.session_state['open_form_eq'] != "ajout" else None
                st.rerun()
            
            if st.session_state.get('open_form_eq') == "ajout":
                with st.container():
                    st.markdown("---\n#### ➕ Ajout membre")
                    # v7.28.1 — la fiche s'appelle « ➕ Ajout membre » :
                    # ajouter un membre n'est plus le prendre pour un
                    # « nouveau » — l'Ancien comme le Nouveau s'ajoutent ici.
                    # v7.28.0 — LE STATUT AU 1er RANG (la demande de la maison) :
                    # l'ajout d'un membre ne doit plus le prendre de force pour
                    # un « nouveau » — l'habitude a pris le dessus, chacun garde
                    # son N°. Le « Statut » ouvre donc la fiche, AU-DESSUS de
                    # « Nom » et de « WhatsApp », et sert de repère à
                    # l'attribution des N° méd. : Statut « Ancien » ===> le champ
                    # « N° méditation » est LIBRE par défaut (on y écrit le N°
                    # que le membre porte déjà) ; Statut « Nouveau » ===>
                    # l'attribution ne concerne que lui — le tiroir de la
                    # réserve (v7.27.3) attend. Le « Statut » vit juste
                    # au-dessus du formulaire : un champ qui en dirige un autre
                    # doit se redessiner à son change — et dans un st.form, les
                    # widgets ne se parlent qu'au bouton final.
                    statut_mention = st.selectbox(
                        "Statut",
                        ["Ancien", "Nouveau"],
                        help="« Ancien » : le champ « N° méditation » reste LIBRE — "
                             "entre le N° que le membre porte déjà, "
                             "l'habitude est respectée. « Nouveau » : première année "
                             "pastorale dans la base — il s'abonne (abonnement) et "
                             "puise son N° méd. dans la réserve (tiroir ci-dessous). "
                             "La mention porte une année pastorale, puis retombe "
                             "d'elle-même.")
                    # v7.27.3 — LA RÉSERVE D'AVANT LA FORME : l'ordre du
                    # puisage se calcule une fois, hors du form — d'abord les
                    # numéros que la PAROISSE entière ne porte pas encore (de
                    # 01 à 20), puis les moins usités ; le « — » attend.
                    _occ_aj, _lib_aj, _hc_aj = reserve_numeros_equipe(eid)
                    _usage_par, _libres_par, _chaines_par, _prochain_par = reserve_paroisse_usage(pid)
                    _etiquettes_aj = [reserve_etiquette(_n, _usage_par) for _n in
                                      reserve_ordre_paroisse(_usage_par, _libres_par)]
                    if _etiquettes_aj:
                        _etiquettes_aj[0] += "  ★ premier choix"
                    _choix_aj = ["— (pas encore attribué)"] + _etiquettes_aj
                    with st.form("form_ajout_eq"):
                        c1, c2 = st.columns(2)
                        with c1: nom, prenom = st.text_input("Nom"), st.text_input("Prénom")
                        naissance = st.date_input("Date de naissance", min_value=date(1950,1,1), max_value=date.today())
                        with c2:
                            whatsapp = st.text_input("WhatsApp")
                            if statut_mention == "Ancien":
                                # v7.28.0 — Statut « Ancien » : champ LIBRE par
                                # défaut — le N° que le membre porte déjà
                                # s'écrit ici, et la chaîne le reconnaît.
                                numero_meditation = st.text_input(
                                    "N° méditation", max_chars=2,
                                    help="Statut « Ancien » : champ libre — entre le "
                                         "N° que le membre porte déjà (1 à 20). La "
                                         "réserve du bas de page montre qui porte quoi.")
                            else:
                                numero_meditation = st.selectbox(
                                    "N° méditation (dans la réserve)", _choix_aj,
                                    help="L'ordre du puisage sur la PAROISSE : d'abord les "
                                         "numéros qu'aucune équipe ne porte encore (de 01 à 20), "
                                         "puis les moins usités — à compte égal, on repart de 01 "
                                         "à 20. L'esprit : que la paroisse tisse ses chaînes des "
                                         "vingt mystères. Voir « 🔢 Réserve des N° méd. » en bas "
                                         "de page. Le N° méd. porte la dizaine du jour qui "
                                         "revient à la prière du membre.")
                        photo = st.file_uploader("Photo", type=['jpg','png','jpeg','webp'])
                        # COHABITATION : lien imgbb prioritaire, sinon fichier
                        photo_lien = st.text_input("…ou lien de photo (https://... — ex. imgbb : i.ibb.co/…)")
                        col_date, col_mle = st.columns(2)
                        with col_date: date_adhesion = st.date_input("Date d'adhésion", min_value=date(1950,1,1), max_value=date.today(), value=date.today())
                        with col_mle: matricule_nat = st.text_input("Matricule")
                        # v7.28.0 — le « Statut » (v7.14.2 : la mention du
                        # diocèse qui ouvre l'ABONNEMENT — adulte 5 000 /
                        # nouveau Jeune 3 500 — tout autre membre se RÉABONNE,
                        # une année puis retombée d'elle-même) a monté au
                        # 1er rang, au-dessus du formulaire.
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.form_submit_button("❌ Annuler"): st.session_state['open_form_eq'] = None; st.rerun()
                        with col2:
                            if st.form_submit_button("✅ Ajouter"):
                                if not (nom and prenom):
                                    st.error("Le nom et le prénom sont requis.")
                                elif c.execute("SELECT id FROM membres WHERE nom=? AND prenom=? AND date_naissance=? AND statut=?", (nom, prenom, naissance.isoformat(), 'actif')).fetchone():
                                    st.error("Membre déjà actif")
                                elif statut_mention == "Ancien" and numero_meditation.strip() and (not numero_meditation.strip().isdigit() or not 1 <= int(numero_meditation.strip()) <= 20):
                                    # v7.28.0 — le champ libre reste une porte
                                    # propre : un N° méd. se pose en nombre
                                    # (1 à 20).
                                    st.error("Le N° méd. doit être un nombre de 1 à 20.")
                                elif photo_lien.strip() and not photo_lien.strip().startswith("http"):
                                    st.error("Le lien de photo doit commencer par https://")
                                else:
                                    matloc = generer_matricule_unique()
                                    # v7.27.3 — le « — » de la réserve ne pose pas
                                    # encore de numéro (None, pas une chaîne) ;
                                    # l'étiquette « N° 16 — … » pose 16 — la même
                                    # porte propre pour tous les choix.
                                    # v7.28.0 — Statut « Ancien » : le N° libre
                                    # s'écrit propre (« 05 » se pose 5 ; le vide
                                    # ne pose rien) ; Statut « Nouveau » : la
                                    # réserve pose, porte inchangée.
                                    if statut_mention == "Ancien":
                                        _num_med_val = (str(int(numero_meditation.strip()))
                                                        if numero_meditation.strip() else None)
                                    else:
                                        _num_med_val = reserve_choix_valeur(numero_meditation)
                                    c.execute("""INSERT INTO membres (matloc, nom, prenom, date_naissance, whatsapp, date_adhesion, paroisse_id, equipe_id, statut, numero_meditation, matricule, mention_nouveau, mention_annee) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""", (matloc, nom, prenom, naissance.isoformat(), whatsapp, date_adhesion.isoformat(), pid, eid, 'actif', _num_med_val, matricule_nat, ('Nouveau' if statut_mention == "Nouveau" else None), (get_periode_pastorale()[0] if statut_mention == "Nouveau" else None)))
                                    mid = c.lastrowid
                                    # COHABITATION : lien imgbb prioritaire, sinon upload Cloudinary/local
                                    photo_finale = photo_lien.strip() if photo_lien.strip() else (sauvegarder_photo(photo, matloc) if photo else None)
                                    if photo_finale:
                                        c.execute("UPDATE membres SET photo_path=? WHERE id=?", (photo_finale, mid))
                                    commit_and_sync(); st.session_state['open_form_eq'] = None; st.success(f"Ajouté ! MatLoc: {matloc}"); st.rerun()
        
        st.markdown("---")
        membres = c.execute("""SELECT id, matloc, nom, prenom, whatsapp, photo_path, date_adhesion, numero_meditation, matricule, mention_nouveau, mention_annee FROM membres WHERE equipe_id=? AND statut=? ORDER BY nom""", (eid, 'actif')).fetchall()
        
        for m in membres:
            # v7.14.2 — la mention « Nouveau » se voit d'un coup d'œil sur la
            # liste, tant qu'elle porte (une année pastorale, pas plus).
            id_m, matloc, nom, prenom, whatsapp, photo_path, date_adhesion, num_med, matricule_nat, _mnt, _mnt_an = m
            _badge_mnt = (f" - 🌱 Nouveau {get_periode_pastorale()[0]}-{get_periode_pastorale()[0] + 1}"
                          if (str(_mnt or "").strip().lower() == "nouveau"
                              and _mnt_an is not None
                              and int(_mnt_an) == get_periode_pastorale()[0]) else "")
            with st.expander(f"{nom} {prenom} - {matloc}" + (f" - N° {num_med}" if num_med else "") + (f" - Mat: {matricule_nat}" if matricule_nat else "") + _badge_mnt):
                col1, col2 = st.columns([3,1])
                col1.write(f"🏘️ **Paroisse :** {paroisse_nom}\n💬 WhatsApp: {whatsapp}\n📅 Adhésion: {date_adhesion}")
                if photo_path: col1.image(photo_path, width=80)
                with col2:
                    if st.button("✏️ Modifier", key=f"eq_btn_mod_{id_m}"): st.session_state['open_form_eq'] = f"mod_{id_m}"; st.rerun()
                    if st.button("📦 Archiver", key=f"eq_btn_arch_{id_m}"): st.session_state['open_form_eq'] = f"arch_{id_m}"; st.rerun()
                    if st.button("🗑️ Supprimer", key=f"eq_btn_del_{id_m}"): st.session_state['delete_membre_id'] = id_m; st.rerun()
                
                if st.session_state.get('open_form_eq') == f"mod_{id_m}":
                    st.markdown("---\n#### ✏️ Modification")
                    # 1. ON AJOUTE date_naissance ET date_adhesion DANS LA REQUÊTE
                    # v7.14.2 — et la mention « Nouveau » avec elle.
                    m_data = c.execute("SELECT nom, prenom, date_naissance, whatsapp, photo_path, numero_meditation, date_adhesion, matricule, mention_nouveau, mention_annee FROM membres WHERE id=?", (id_m,)).fetchone()
                    if m_data:
                        # v7.27.3 — LA RÉSERVE DANS LA CORRECTION : le numéro
                        # actuel du membre reste posé (même si un confrère le
                        # porte — le conflit se voit dans la réserve et se
                        # corrige ici, en connaissance) ; les autres choix
                        # suivent l'ordre du puisage paroissial. Une valeur
                        # hors 1–20 se garde telle quelle tant qu'elle n'est
                        # pas corrigée.
                        _occ_mod, _lib_mod, _hc_mod = reserve_numeros_equipe(eid)
                        _usage_pm, _libres_pm, _chaines_pm, _prochain_pm = reserve_paroisse_usage(pid)
                        _brut_med = str(m_data[5] or "").strip()
                        _n_actuel = num_med_propre(_brut_med)
                        _choix_mod = ([_brut_med] if _brut_med
                                      else ["— (pas encore attribué)"])
                        # v7.27.3 — les autres choix suivent l'ordre du puisage
                        # paroissial (libres d'abord, moins usités ensuite) ; le
                        # numéro actuel ne se répète pas deux fois au tiroir.
                        _choix_mod += [reserve_etiquette(_n, _usage_pm) for _n in
                                       reserve_ordre_paroisse(_usage_pm, _libres_pm)
                                       if _n != _n_actuel]
                        with st.form(f"form_mod_eq_{id_m}"):
                            st.text_input("MatLoc", value=matloc, disabled=True)
                            new_nom, new_prenom = st.text_input("Nom", value=m_data[0]), st.text_input("Prénom", value=m_data[1])
                            
                            # 2. ON PRÉPARE LES DATES POUR LES AFFICHER CORRECTEMENT
                            dn_initiale = safe_date(m_data[2]) if m_data[2] else date.today()
                            da_initiale = safe_date(m_data[6]) if m_data[6] else date.today()
                            
                            new_whatsapp = st.text_input("WhatsApp", value=m_data[3])
                            _num_med_sel = st.selectbox(
                                "N° méditation (dans la réserve)", _choix_mod,
                                help="Le numéro actuel reste posé ; les autres choix "
                                     "suivent l'ordre du puisage paroissial : libres "
                                     "d'abord, puis les moins usités (1–20).")
                            
                            # 3. ON AJOUTE LES CASES DATES COMME DANS LE FORMULAIRE D'AJOUT
                            col_date, col_mle = st.columns(2)
                            with col_date: 
                                new_date_naissance = st.date_input("Date de naissance", value=dn_initiale)
                                new_date_adhesion = st.date_input("Date d'adhésion", value=da_initiale)
                            with col_mle: 
                                new_matricule = st.text_input("Matricule", value=m_data[7] or "")
                            # v7.14.2 — LE CHAMP « STATUT » dans « 👤 Mes membres » :
                            # la mention s'affiche à son état réel — posée cette
                            # année, ou retombée avec son année d'origine.
                            _annee_mnt = get_periode_pastorale()[0]
                            _mnt_encours = (str(m_data[8] or "").strip().lower() == "nouveau"
                                            and m_data[9] is not None
                                            and int(m_data[9]) == _annee_mnt)
                            statut_mention = st.selectbox(
                                "Statut", ["Ancien", "Nouveau"],
                                index=(1 if _mnt_encours else 0),
                                help="« Nouveau » : première année pastorale dans la base — "
                                     "il s'abonne (abonnement). La mention porte une année, "
                                     "puis retombe d'elle-même.")
                            if m_data[8] and not _mnt_encours:
                                st.caption(f"🌱 La mention « Nouveau » de l'année pastorale "
                                           f"{m_data[9]} - {(m_data[9] or 0) + 1} est retombée : "
                                           f"{m_data[0]} {m_data[1]} se réabonne désormais.")
                            
                            new_photo = st.file_uploader("Nouvelle photo", type=['jpg','png','jpeg','webp'])
                            # COHABITATION : lien imgbb prioritaire, sinon fichier
                            new_photo_lien = st.text_input("…ou lien de photo (https://... — ex. imgbb : i.ibb.co/…)",
                                                           placeholder="Laisser vide pour garder la photo actuelle")
                            col1, col2 = st.columns(2)
                            with col1:
                                if st.form_submit_button("❌ Annuler"): st.session_state['open_form_eq'] = None; st.rerun()
                            with col2:
                                if st.form_submit_button("💾 Enregistrer"):
                                    _lien_ok = True
                                    if new_photo_lien.strip() and not new_photo_lien.strip().startswith("http"):
                                        st.error("Le lien de photo doit commencer par https:// — la photo n'a pas été modifiée.")
                                        _lien_ok = False
                                    # 4. ON MET À JOUR LA BASE DE DONNÉES AVEC LES DATES
                                    # v7.14.2 — et la mention « Nouveau » (une année).
                                    # v7.27.3 — le « — » de la réserve ne pose pas
                                    # encore de numéro ; l'étiquette pose son N° —
                                    # la même porte propre qu'à l'ajout.
                                    _num_med_sauv = reserve_choix_valeur(_num_med_sel)
                                    c.execute("UPDATE membres SET nom=?, prenom=?, date_naissance=?, whatsapp=?, numero_meditation=?, date_adhesion=?, matricule=?, mention_nouveau=?, mention_annee=? WHERE id=?", 
                                              (new_nom, new_prenom, new_date_naissance.isoformat(), new_whatsapp, _num_med_sauv, new_date_adhesion.isoformat(), new_matricule, ('Nouveau' if statut_mention == "Nouveau" else None), (_annee_mnt if statut_mention == "Nouveau" else None), id_m))
                                    # COHABITATION : lien imgbb prioritaire, sinon fichier
                                    photo_finale = None
                                    if new_photo_lien.strip() and _lien_ok:
                                        photo_finale = new_photo_lien.strip()
                                    elif new_photo:
                                        photo_finale = sauvegarder_photo(new_photo, matloc)
                                    if photo_finale:
                                        supprimer_photo(m_data[4])
                                        c.execute("UPDATE membres SET photo_path=? WHERE id=?", (photo_finale, id_m))
                                    commit_and_sync(); st.session_state['open_form_eq'] = None; st.success("Membre modifié"); st.rerun()
                
                elif st.session_state.get('open_form_eq') == f"arch_{id_m}":
                    st.markdown("---\n#### 📦 Archivage")
                    with st.form(f"form_arch_eq_{id_m}"):
                        situation = st.radio("Situation", ["Transféré", "Déplacé", "Radié", "Défunt"])
                        c1, c2 = st.columns(2)
                        with c1: annee_debut_arch = st.number_input("Année début (Sept)", min_value=2000, max_value=date.today().year+5, value=date.today().year, step=1)
                        with c2: annee_fin_arch = st.number_input("Année fin (Sept)", min_value=2000, max_value=date.today().year+10, value=date.today().year+1, step=1)
                        commentaire = st.text_area("Commentaire")
                        equipe_destination = None
                        if situation == "Transféré":
                            equipes_dispo = c.execute("SELECT id, nom_equipe FROM equipes WHERE paroisse_id=? AND id != ?", (pid, eid)).fetchall()
                            if equipes_dispo:
                                dest_dict = {e[1]: e[0] for e in equipes_dispo}
                                dest_nom = st.selectbox("Équipe d'accueil", list(dest_dict.keys()))
                                equipe_destination = dest_dict[dest_nom]
                                if c.execute("SELECT COUNT(*) FROM membres WHERE equipe_id=? AND statut='actif'", (equipe_destination,)).fetchone()[0] >= get_max_membres(equipe_destination): st.error("Équipe pleine.")
                            else: st.warning("Aucune autre équipe.")
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.form_submit_button("❌ Annuler"): st.session_state['open_form_eq'] = None; st.rerun()
                        with col2:
                            if st.form_submit_button("✅ Archiver"):
                                if annee_fin_arch <= annee_debut_arch: st.error("Année invalide.")
                                elif situation == "Transféré" and not equipe_destination: st.error("Choisissez une équipe.")
                                elif situation == "Transféré":
                                    if c.execute("SELECT COUNT(*) FROM membres WHERE equipe_id=? AND statut='actif'", (equipe_destination,)).fetchone()[0] >= get_max_membres(equipe_destination):
                                        st.error("Impossible : l'équipe d'accueil est pleine.")
                                    else:
                                        c.execute("UPDATE membres SET statut='archive' WHERE id=?", (id_m,))
                                        c.execute('''INSERT INTO archives (membre_id, situation, date_debut, date_fin, commentaire, auteur_id, auteur_nom, auteur_role, paroisse_id, equipe_id) VALUES (?, 'Transféré', ?, ?, ?, ?, ?, ?, ?, ?)''', (id_m, date(annee_debut_arch, 9, 1).isoformat(), date(annee_fin_arch, 9, 1).isoformat(), f"Transféré vers {dest_nom}", st.session_state['user_id'], st.session_state['username'], 'equipe', pid, eid))
                                        c.execute("UPDATE membres SET equipe_id=?, statut='actif' WHERE id=?", (equipe_destination, id_m))
                                        commit_and_sync(); st.session_state['open_form_eq'] = None; st.success(f"Transféré vers {dest_nom} !"); st.rerun()
                                else:
                                    archiver_membre(id_m, situation, annee_debut_arch, annee_fin_arch, commentaire, st.session_state['user_id'], st.session_state['username'], 'equipe', pid, eid)
                                    st.session_state['open_form_eq'] = None; st.success("Membre archivé"); st.rerun()
        
        if 'delete_membre_id' in st.session_state:
            del_id = st.session_state['delete_membre_id']
            m_del = c.execute("SELECT nom, prenom, photo_path FROM membres WHERE id=?", (del_id,)).fetchone()
            if m_del:
                st.warning(f"⚠️ Supprimer définitivement {m_del[0]} {m_del[1]} ?")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✅ Oui, supprimer"):
                        if m_del[2]: supprimer_photo(m_del[2])
                        c.execute("DELETE FROM membres WHERE id=?", (del_id,))
                        c.execute("DELETE FROM abonnements WHERE membre_id=?", (del_id,))
                        # CORRECTION CRITIQUE : On supprime aussi ses présences pour ne pas fausser les statistiques !
                        c.execute("DELETE FROM suivi_presences WHERE membre_id=?", (del_id,))
                        commit_and_sync()
                        del st.session_state['delete_membre_id']; st.success("Membre supprimé"); st.rerun()
                with col2:
                    if st.button("❌ Annuler"): del st.session_state['delete_membre_id']; st.rerun()
        
        # v7.27.3 — LA RÉSERVE DES N° MÉD. (demande du diocèse) : le point
        # des numéros attribués, la liste des libres — le tiroir d'où l'on
        # puise avant d'ajouter ou de corriger un membre. Posé AVANT
        # « 📥 Export des données », et même si la liste est vide : une
        # réserve neuve se voit aussi.
        _occ, _lib, _hc = reserve_numeros_equipe(eid)
        st.markdown("---\n### 🔢 Réserve des N° méd.")
        st.caption("La dizaine du jour se partage en vingt numéros : le N° méd. "
                   "dit quelle dizaine revient à la prière du membre. Les numéros "
                   "✨ sont libres — tu y puises à l'ajout comme à la correction ; "
                   "les 🔒 portent déjà leur fidèle.")
        _cases_res = []
        for _n in range(1, 21):
            if _n in _occ:
                _qui = _occ[_n][0] if len(_occ[_n]) == 1 else "⚠️ " + " & ".join(_occ[_n])
                _cases_res.append(f"🔒 **{_n}** — {_qui}")
            else:
                _cases_res.append(f"✨ **{_n}**")
        _colA, _colB = st.columns(2)
        with _colA:
            st.markdown("  \n".join(_cases_res[:10]))
        with _colB:
            st.markdown("  \n".join(_cases_res[10:]))
        st.markdown(f"**{len(_occ)} numéro(s) attribué(s) — {len(_lib)} libre(s)**"
                    + (f" : {', '.join(str(_n) for _n in _lib)}" if _lib else ""))
        # v7.27.3 — L'ESPRIT DES CHAÎNES : le tiroir de l'équipe reprend le
        # point de la paroisse — le premier choix, puis les moins usités.
        _usage_par, _libres_par, _chaines_par, _prochain_par = reserve_paroisse_usage(pid)
        st.caption(f"Chaîne de la paroisse : {_chaines_par} chaîne(s) complète(s) — "
                   f"libres paroissialement : "
                   f"{', '.join(str(_n) for _n in _libres_par) or 'aucun'} — "
                   f"premier choix pour un nouveau membre : N° {_prochain_par} "
                   "(puis les moins usités, en repartant de 01 à 20).")
        if any(len(_p) > 1 for _p in _occ.values()):
            st.warning("⚠️ Un numéro porte plusieurs membres actifs — corrige "
                       "dans la fiche du membre ; la réserve tiendra le compte.")
        if _hc:
            st.warning("⚠️ Valeurs hors réserve (1–20) : "
                       + ", ".join(f"{_nomc} (valeur « {_v} »)" for (_nomc, _v) in _hc)
                       + " — à rectifier dans la fiche du membre.")
        
        if membres:
            st.markdown("---\n### 📥 Export des données")
            df_export = pd.DataFrame([(m[1], m[8] or "-", m[2], m[3], m[7], m[4], m[6]) for m in membres], columns=["MatLoc", "Matricule", "Nom", "Prénom", "N° méditation", "WhatsApp", "Date adhésion"])
            output = io.BytesIO()
            try:
                with pd.ExcelWriter(output, engine='openpyxl') as writer: df_export.to_excel(writer, sheet_name=f"Membres_{nom_equipe}", index=False)
                output.seek(0)
                st.download_button("📥 Exporter les membres (Excel)", data=output, file_name=f"membres_{nom_equipe}_{paroisse_nom}_{date.today()}.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key=f"export_membres_eq_{eid}_{date.today()}")
            except Exception as e: st.error(f"Erreur export: {e}")

    elif menu in ("💼 Ressources", "💼 Trésorerie"):
        # v7.16.3 — la même caisse reçoit le 💼 Trésorier (le GO du dossier c) :
        # son menu s'appelle « 💼 Trésorerie », le contenu est celui de la
        # caisse de l'équipe, à l'identique — versements, reçus, registre.
        # v7.16.7 — le responsable arrive par SA rubrique, mue « 💼
        # Ressources » : la maison où il fait ses contrôles et les tâches
        # qui lui sont dévolues concernant les finances.
        _titre_caisse = ("💼 Trésorerie" if st.session_state.get('role') == 'tresorier'
                         else "💼 Ressources")
        st.markdown(f'<h2 style="color:#1A237E;">{_titre_caisse} — {nom_equipe}</h2>', unsafe_allow_html=True)
        st.caption("💼 Caisse de l\u2019équipe — note les paiements reçus en main propre "
                   "et édite les reçus numérotés.")

        # v7.14.0 — LA CAISSE DE LA COTISATION (Phase 1 du paiement) : le
        # responsable note les paiements reçus en main propre — espèces ou
        # mobile money (Wave, Orange Money, MTN MoMo) — et chaque paiement
        # confirmé reçoit immédiatement son reçu numéroté
        # (COT-<année>-NNNNN) porteur d'un QR de vérification publique.

        # CORRECTION LOGIQUE : Année pastorale par défaut
        annee_pastorale_en_cours = get_periode_pastorale()[0]
        annee = st.number_input("Année de début", 2020, annee_pastorale_en_cours, annee_pastorale_en_cours)
        st.write(f"**Période :** {periode_affichage(annee)}")

        _membres_eq = c.execute("SELECT id, nom, prenom, matloc FROM membres WHERE equipe_id=? AND statut='actif' ORDER BY nom", (eid,)).fetchall()

        # v7.16.4 — LES TROIS ONGLETS DE LA TRÉSORERIE (demande de la
        # maison) : « 📅 Abonnement — Réabonnement » (les reçus numérotés),
        # « ✨ Cotisations diverses » (le registre et ses expéditions) et
        # « 💰 Versement » (les versements notés, mode et « Reçu par »).
        # Le sélecteur est PERSISTANT et PORTE SA CLÉ (la leçon v7.8.14 :
        # st.tabs ne garde AUCUNE mémoire — chaque bouton ramenait au
        # premier onglet) ; tant qu'un versement attend sa note, l'onglet
        # « 💰 Versement » s'ouvre AVANT le rendu — le geste ne se perd
        # pas en chemin.
        _onglets_caisse = ["📅 Abonnement — Réabonnement",
                           "✨ Cotisations diverses", "💰 Versement"]
        if st.session_state.get('cotis_regl_id') \
                and st.session_state.get("caisse_onglet") != "💰 Versement":
            st.session_state["caisse_onglet"] = "💰 Versement"
        onglet_caisse = st.radio("Section de la trésorerie", _onglets_caisse,
                                 key="caisse_onglet", horizontal=True,
                                 label_visibility="collapsed")
        st.markdown("---")

        # v7.17.0 — LES CONTRÔLES DU RESPONSABLE : son regard propre sur
        # les finances (lecture pure), au-dessus de la caisse — qui reste
        # sa maison de gestes à l'identique (v7.16.7). Le trésorier, lui,
        # garde sa caisse pure.
        if st.session_state.get('role') == 'equipe':
            _controles_responsable_equipe(eid, annee)

        if onglet_caisse == "💰 Versement":
            _section_versements_equipe(eid, annee)
        elif onglet_caisse == "✨ Cotisations diverses":
            # v7.15.4 — LE REGISTRE DES COTISATIONS : la suite naturelle de
            # la caisse — les cotisations mensuelles, spéciales,
            # évènementielles et extraordinaires, expédiées d'un seul geste
            # à toute l'équipe ou à certains membres. Chacun voit les
            # siennes aussitôt dans « 💰 État de mes cotisations », en face
            # de « 👤 Mon profil ». Pas de reçu numéroté ici : le registre
            # dit l'état ; le reçu reste réservé à l'abonnement annuel.
            _section_registre_equipe(eid, annee, _membres_eq)
        else:
            _section_abonnement_equipe(eid, annee, _membres_eq)

    elif menu == "📌 Suivi":
        st.markdown(f'<h2 style="color:#1A237E;">📌 Suivi et Agenda - {nom_equipe}</h2>', unsafe_allow_html=True)
        # v7.8.14 — SÉLECTEUR PERSISTANT (remplace st.tabs, qui ne garde AUCUNE
        # mémoire entre rafraîchissements : chaque coche ou bouton ramenait à
        # l'onglet primaire) + 4ᵉ onglet « 🙏 Vos intentions à une équipe ».
        # v7.10.0 — 5ᵉ onglet « ✈️ Envoi en mission » : la fiche d'envoi
        # (personnes + objectif) et la fiche de rapport, imprimables.
        _onglets_suivi = ["📅 Agenda", "🙏 Vos intentions à une équipe",
                          "✈️ Envoi en mission", "📝 Vie de prière de l'équipe",
                          "📊 Engagement spirituel"]
        _suivi_actif = st.radio("Section du suivi", _onglets_suivi,
                                key="eq_suivi_onglet", horizontal=True,
                                label_visibility="collapsed")
        st.markdown("---")
        if _suivi_actif == _onglets_suivi[0]:
            ajouter_evenement_agenda(equipe_id=eid, auteur_nom=st.session_state['username'])
            st.markdown("---")
            afficher_agenda_complet_universel(equipe_id=eid)
        elif _suivi_actif == _onglets_suivi[1]:
            _onglet_intentions_equipe(eid)
        elif _suivi_actif == _onglets_suivi[2]:
            _onglet_missions(eid, pid, nom_equipe)
        elif _suivi_actif == _onglets_suivi[3]:
            enregistrer_presence_equipe(equipe_id=eid)
        else:
            # v7.9.2 — le bloc « 📿 Chaîne des dizaines » ouvre l'onglet
            # 📊 Engagement spirituel, avant le détail des présences.
            _bloc_dizaines_equipe(eid)
            st.markdown("---")
            afficher_etat_presences_globales(equipe_id=eid)

    elif menu == "💬 WhatsApp":
        # v7.15.1 — LA PAGE REPREND SON TITRE : « 💬 Messages WhatsApp -
        # Équipe x » (rubrique rétablie). L'onglet « 📣 Relances » (déplacé de
        # la caisse) y reste à sa place ; les autres sections (Anniversaires,
        # Dizaines du jour, Espace de prière) gardent la leur.
        st.markdown(f'<h2 style="color:#1A237E;">💬 Messages WhatsApp - {nom_equipe}</h2>', unsafe_allow_html=True)
        afficher_whatsapp_tabs(equipe_id=eid)
    
    elif menu == "📦 Archives":
        st.markdown(f'<h2 style="color:#1A237E; font-size: 1.4rem;">📦 Archives - {nom_equipe}</h2>', unsafe_allow_html=True)
        membres_actifs = c.execute("SELECT id, nom, prenom, matloc FROM membres WHERE equipe_id=? AND statut='actif' ORDER BY nom", (eid,)).fetchall()
        archives_equipe = c.execute('''SELECT a.id, m.nom, m.prenom, m.matloc, a.situation, a.date_debut, a.date_fin, a.commentaire, m.id as membre_id FROM archives a JOIN membres m ON a.membre_id = m.id WHERE a.equipe_id = ? ORDER BY a.date_fin DESC''', (eid,)).fetchall()
        
        with st.expander("➕ Archiver un membre de l'équipe"):
            if not membres_actifs: st.warning("Aucun membre actif.")
            else:
                with st.form("archive_membre"):
                    membre_choisi = st.selectbox("Membre à archiver", membres_actifs, format_func=lambda x: f"{x[1]} {x[2]} ({x[3]})")
                    situation = st.radio("Situation", ["Transféré", "Déplacé", "Radié", "Défunt"])
                    c1, c2 = st.columns(2)
                    with c1: annee_debut_arch = st.number_input("Année début (Sept)", min_value=2000, max_value=date.today().year+5, value=date.today().year, step=1)
                    with c2: annee_fin_arch = st.number_input("Année fin (Sept)", min_value=2000, max_value=date.today().year+10, value=date.today().year+1, step=1)
                    commentaire = st.text_area("Commentaire (optionnel)")
                    equipe_destination = None
                    if situation == "Transféré":
                        equipes_dispo = c.execute("SELECT id, nom_equipe FROM equipes WHERE paroisse_id=? AND id != ?", (pid, eid)).fetchall()
                        if equipes_dispo:
                            dest_dict = {e[1]: e[0] for e in equipes_dispo}
                            dest_nom = st.selectbox("Équipe d'accueil", list(dest_dict.keys()))
                            equipe_destination = dest_dict[dest_nom]
                            if c.execute("SELECT COUNT(*) FROM membres WHERE equipe_id=? AND statut='actif'", (equipe_destination,)).fetchone()[0] >= get_max_membres(equipe_destination): st.error("Impossible : équipe pleine.")
                        else: st.warning("Aucune autre équipe.")
                    if st.form_submit_button("Archiver"):
                        if annee_fin_arch <= annee_debut_arch: st.error("Année invalide.")
                        elif situation == "Transféré" and not equipe_destination: st.error("Choisissez une équipe.")
                        elif situation == "Transféré":
                            if c.execute("SELECT COUNT(*) FROM membres WHERE equipe_id=? AND statut='actif'", (equipe_destination,)).fetchone()[0] >= get_max_membres(equipe_destination):
                                st.error("Impossible : l'équipe d'accueil est pleine.")
                            else:
                                c.execute("UPDATE membres SET statut='archive' WHERE id=?", (membre_choisi[0],))
                                c.execute('''INSERT INTO archives (membre_id, situation, date_debut, date_fin, commentaire, auteur_id, auteur_nom, auteur_role, paroisse_id, equipe_id) VALUES (?, 'Transféré', ?, ?, ?, ?, ?, ?, ?, ?)''', (membre_choisi[0], date(annee_debut_arch, 9, 1).isoformat(), date(annee_fin_arch, 9, 1).isoformat(), f"Transféré vers {dest_nom}", st.session_state['user_id'], st.session_state['username'], 'equipe', pid, eid))
                                c.execute("UPDATE membres SET equipe_id=?, statut='actif' WHERE id=?", (equipe_destination, membre_choisi[0]))
                                commit_and_sync(); st.success(f"Transféré vers {dest_nom} !"); st.rerun()
                        else:
                            archiver_membre(membre_choisi[0], situation, annee_debut_arch, annee_fin_arch, commentaire, st.session_state['user_id'], st.session_state['username'], 'equipe', pid, eid)
                            st.success(f"✅ {membre_choisi[1]} {membre_choisi[2]} archivé."); st.rerun()
        
        st.markdown(f'<h3 style="color:#1A237E;">✏️ Gérer les archives de votre équipe</h3>', unsafe_allow_html=True)
        if archives_equipe:
            for arch in archives_equipe:
                arch_id, nom, prenom, matloc, situation, date_debut_raw, date_fin_raw, commentaire, membre_id = arch
                d1, d2 = safe_date(date_debut_raw), safe_date(date_fin_raw)
                duree = (d2 - d1).days // 365 if d1 and d2 else 0
                with st.expander(f"{nom} {prenom} ({matloc}) – {afficher_situation(situation)} – {duree} an(s) - Sept {d1.year if d1 else '?'} – Sept {d2.year if d2 else '?'}"):
                    with st.form(f"edit_arch_{arch_id}"):
                        liste_situations = ["Transféré", "Déplacé", "Radié", "Défunt"]
                        index_sit = liste_situations.index(situation) if situation in liste_situations else 0
                        new_situation = st.selectbox("Situation", liste_situations, index=index_sit)
                        c1, c2 = st.columns(2)
                        with c1: new_ad = st.number_input("Année début (Sept)", min_value=2000, max_value=date.today().year+5, value=d1.year if d1 else date.today().year, step=1)
                        with c2: new_af = st.number_input("Année fin (Sept)", min_value=2000, max_value=date.today().year+10, value=d2.year if d2 else date.today().year+1, step=1)
                        new_com = st.text_area("Commentaire", value=commentaire or "")
                        
                        btn1, btn2 = st.columns(2)
                        with btn1:
                            if st.form_submit_button("💾 Mettre à jour"):
                                if new_af <= new_ad: st.error("Année invalide.")
                                else:
                                    c.execute("UPDATE archives SET situation=?, date_debut=?, date_fin=?, commentaire=? WHERE id=?", (new_situation, date(new_ad, 9, 1).isoformat(), date(new_af, 9, 1).isoformat(), new_com, arch_id))
                                    commit_and_sync(); st.success("Archive modifiée"); st.rerun()
                        with btn2:
                            if situation in ("Déplacé", "Radié"):
                                if st.form_submit_button("🔄 Réintégrer"):
                                    c.execute("UPDATE membres SET statut='actif' WHERE id=?", (membre_id,)); c.execute("DELETE FROM archives WHERE id=?", (arch_id,))
                                    commit_and_sync(); st.success(f"{nom} {prenom} réintégré(e)."); st.rerun()
                            else: st.info("Un transféré ou un défunt ne peut pas être réintégré.")
        else: 
            st.info("Aucune archive.")


def _controles_responsable_equipe(eid, annee):
    """v7.17.0 — LES CONTRÔLES DU RESPONSABLE (« 💼 Ressources ») : la
    maison où le responsable d'équipe fait SES contrôles sur les
    finances — lecture PURE, la base n'est jamais écrite ici ; les
    gestes restent à la caisse en dessous (qui lui reste ouverte à
    l'identique, v7.16.7). Quatre regards : les déclarations qui
    attendent la confirmation de la trésorerie, le livre des reports
    d'échéance accordés par sa caisse, les membres hors course (l'échéance
    effective passée sans règlement — feuillets suspendus, MatLoc gelé)
    et les arriérés de l'année passée (le règlement vit dans l'année
    d'origine — sélecteur d'année de la caisse)."""
    _att_eq = cotis_declarations_attente(dest="equipe", annee_debut=annee,
                                         equipe_id=eid)
    _rel_eq = cotis_relances_lignes(equipe_id=eid, annee_debut=annee)
    _hors_eq = [l for l in _rel_eq
                if l.get("jours") is not None and l["jours"] < 0]
    _livre_eq = cotis_reports_abo_livre(annee, equipe_id=eid)
    _vivants = [l for l in _livre_eq if l["vivant"]]
    _arr_avant = cotis_arrieres_annee(annee - 1, equipe_id=eid)

    st.markdown("### 🧭 Les contrôles du responsable")
    st.caption("🔎 Lecture pure — les gestes restent à la caisse, en dessous. "
               "Les contrôles disent ce que la base sait déjà.")
    _kc1, _kc2, _kc3, _kc4 = st.columns(4)
    _kc1.metric("⏳ Déclarations attendues", len(_att_eq),
                help="Les déclarations de tes équipiers qui attendent la "
                     "confirmation de ta trésorerie (onglet « 💰 Versement »).")
    _kc2.metric("⏳ Reports en course", len(_vivants),
                help="Les reports d'échéance accordés par ta caisse et "
                     "toujours vivants — la date reportée court encore.")
    _kc3.metric("⛔ Hors course", len(_hors_eq),
                help="Les équipiers dont l'échéance effective est passée "
                     "sans règlement — feuillets suspendus, MatLoc gelé "
                     "jusqu'au réabonnement.")
    _kc4.metric(f"⏪ Arriérés {annee - 1} - {annee}", len(_arr_avant),
                help="Les impayés de l'année passée que tes équipiers "
                     "portent encore — le règlement vit dans l'année "
                     "d'origine (sélecteur d'année de la caisse).")

    with st.expander(f"📋 Le livre des reports d'échéance — {len(_livre_eq)} accord(s) posé(s)"):
        st.caption("Chaque accord est une ligne : l'échéance d'origine → la "
                   "reportée, la signature, le mot — et l'état du membre "
                   "aujourd'hui. Le DERNIER accord répond pour lui ; les "
                   "accords d'antan restent la mémoire du registre.")
        if _livre_eq:
            _df_rep = pd.DataFrame([{
                "Membre": f"{l['nom']} {l['prenom']}",
                "MatLoc": l["matloc"] or "—",
                "D'origine": l["echeance_origine"],
                "Reportée au": l["echeance_reportee"],
                "Accordée par": (l["accordee_par_nom"] or "—")
                                + (f" ({l['accordee_par_role']})"
                                   if l["accordee_par_role"] else ""),
                "Posée le": l["pose_le"][:10] if l["pose_le"] else "—",
                "Le mot": l["motif"] or "—",
                "État": l["etat"],
            } for l in _livre_eq])
            _df_rep.index = _df_rep.index + 1
            st.dataframe(_df_rep, width="stretch")
        else:
            st.info("Aucun report posé pour cette année — les échéances "
                    "du diocèse répondent pour tous.")

    with st.expander(f"⛔ Hors course — {len(_hors_eq)} équipier(s) hors délai"):
        st.caption("L'échéance EFFECTIVE est passée sans règlement : le "
                   "membre n'est plus en course (feuillets suspendus, "
                   "MatLoc gelé) jusqu'au réabonnement. Règle son cas à la "
                   "caisse — paiement, ou report d'échéance.")
        if _hors_eq:
            _df_hc = pd.DataFrame([{
                "Membre": f"{l['nom']} {l['prenom']}",
                "MatLoc": l["matloc"] or "—",
                "Nature": "Abonnement" if l["nature"] == "abonnement"
                          else "Réabonnement",
                "Échéance effective": l["echeance_aff"],
                "Dépassée de": f"{-l['jours']} jour(s)",
                "Report": ("expiré" if l["report"] else "—"),
            } for l in _hors_eq])
            _df_hc.index = _df_hc.index + 1
            st.dataframe(_df_hc, width="stretch")
        else:
            st.success("✅ Personne hors délai — tous les équipiers sont en "
                       "course ou réglés.")

    with st.expander(f"⏪ Les arriérés de l'année passée ({annee - 1} - {annee}) — "
                     f"{len(_arr_avant)} équipier(s)"):
        st.caption("Chaque année pastorale vit sa propre vie : ces impayés "
                   "dorment dans l'année où ils sont nés — ils ne pèsent pas "
                   "sur l'année en cours. Le règlement se note au sélecteur "
                   "d'année de la caisse, là où la dette est née.")
        if _arr_avant:
            _df_av = pd.DataFrame([{
                "Membre": f"{a[1]} {a[2]}", "MatLoc": a[3] or "—",
            } for a in _arr_avant])
            _df_av.index = _df_av.index + 1
            st.dataframe(_df_av, width="stretch")
        else:
            st.success("✅ Aucun arriéré de l'année passée chez tes "
                       "équipiers.")
    st.markdown("---")


def _section_abonnement_equipe(eid, annee, membres_eq):
    """v7.16.4 — L'ONGLET « 📅 ABONNEMENT — RÉABONNEMENT » de la trésorerie :
    le contenu historique de la caisse, repris À L'IDENTIQUE (les deux
    échéances, les compteurs, les reçus numérotés et leur panneau, la
    boucle des membres, la correction, les trois listes). Une seule
    nouveauté, la Note de la maison : le « Reçu par » se note à
    l'enregistrement du paiement — là où le versement a été reçu (l'équipe,
    la paroisse avec l'accord du responsable d'équipe, le diocèse avec
    l'accord du responsable paroissial) — et voyage jusqu'aux listes comme
    jusqu'à l'état du membre."""
    _membres_eq = membres_eq
    # v7.14.0 — les réglages de la caisse (montants, échéance,
    # porteur des reçus)
    _reglages = cotis_parametres_lire()
    # v7.16.9 — l'année pastorale EN COURS sert de frontière au report :
    # dans une année close, plus aucun report ne se pose (le rattrapage
    # vit dans le registre de son année d'origine).
    _annee_cours = get_periode_pastorale()[0]

    def _fr(_n):
        return f"{int(_n):,}".replace(",", " ")

    _ech_aff = str(_reglages.get("cotis_echeance"))
    try:
        _ech_aff = date.fromisoformat(str(_reglages.get("cotis_echeance"))).strftime("%d/%m/%Y")
    except Exception:
        pass
    # v7.14.2 — DEUX échéances, la différence est normale : les anciens
    # (réabonnement) au délai de rigueur du 15/12/2026, les nouveaux
    # (abonnement) jusqu'au 31/12/2026.
    _ech_abo_aff = str(_reglages.get("cotis_echeance_abo"))
    try:
        _ech_abo_aff = date.fromisoformat(str(_reglages.get("cotis_echeance_abo"))).strftime("%d/%m/%Y")
    except Exception:
        pass
    # v7.14.3 — LE BLOC SE RÉDUIT À CE QUE LE RESPONSABLE DOIT VOIR :
    # les DEUX échéances de l'année pastorale — la différence entre
    # elles est normale et voulue (le diocèse le rappelle lui-même) —
    # les montants, eux, voyagent tout seuls avec le profil de chaque
    # membre ; les longues règles de la maison ne s'impriment plus ici.
    st.markdown('<div class="custom-info-box"><b>🗓️ Échéances :</b><br>'
                f'&nbsp;&nbsp;• Abonnement (nouveaux) — {_ech_abo_aff}<br>'
                f'&nbsp;&nbsp;• Réabonnement — {_ech_aff} (délai de rigueur)<br>'
                '&nbsp;&nbsp;• Report d&#39;échéance — accordé membre par membre, '
                'dans son expander (le report recule la date, jamais la '
                'dette)</div>', unsafe_allow_html=True)

    _nb_membres = len(_membres_eq)
    # v7.14.3 — LE COMPTEUR COMPTE CE QU'IL DIT : les membres dont le
    # paiement est posé (l'ancienne jointure comptait tout le monde,
    # payé ou non — d'où un « 9/9 » immuable).
    # v7.21.6 — LES VERSEMENTS PARTIELS NE COMPTENT PAS « COTISANTS » :
    # le compteur dit les paiements COMPLETS (montant >= montant_attendu ;
    # les rangées d'antan, sans montant_attendu, restent complètes) ; le
    # total collecté, lui, porte TOUS les versements posés.
    _totaux = c.execute("""SELECT SUM(CASE WHEN (a.montant_attendu IS NULL
                                                OR a.montant >= a.montant_attendu)
                                           THEN 1 ELSE 0 END),
                                  COALESCE(SUM(a.montant), 0)
                           FROM abonnements a
                           JOIN membres m ON a.membre_id=m.id
                           WHERE m.equipe_id=? AND m.statut='actif'
                                AND a.annee_debut=? AND a.statut='paye'""", (eid, annee)).fetchone()
    _cotisants = _totaux[0] or 0
    _total_fcfa = int(_totaux[1] or 0)
    _nb_partiels = c.execute("""SELECT COUNT(*) FROM abonnements a
                                JOIN membres m ON a.membre_id=m.id
                                WHERE m.equipe_id=? AND m.statut='actif'
                                     AND a.annee_debut=? AND a.statut='paye'
                                     AND a.montant_attendu IS NOT NULL
                                     AND a.montant < a.montant_attendu""",
                             (eid, annee)).fetchone()[0]
    _mc1, _mc2, _mc3 = st.columns(3)
    # v7.14.3 — « Membres 09/09 » remplace « ✅ Cotisants 9/9 » (zéros
    # devant, demande du diocèse)
    _mc1.metric("Membres", f"{_cotisants:02d}/{_nb_membres:02d}")
    _mc2.metric("💰 Total collecté", f"{_fr(_total_fcfa)} FCFA")
    _mc3.metric("⏳ Reste à régler", f"{max(_nb_membres - _cotisants, 0)}")
    # v7.21.6 — LES VERSEMENTS PARTIELS SE DENT sous le compteur : ils
    # sont en course, leur restant se règle à la prochaine rencontre.
    if _nb_partiels:
        st.caption(f"🟡 dont {_nb_partiels} versement(s) partiel(s) en course — "
                   "le restant se règle dans la carte du membre.")

    # v7.15.0 — LA RELANCE A DÉMÉNAGÉ : la section « 📣 Relances — NN
    # en attente » (v7.14.4) a quitté la caisse pour devenir l'onglet
    # « 📣 Relances » du menu — à la place de la section « 📢 Rappels
    # réabonnement » (préconisation du diocèse). La caisse garde ses
    # métriques et ses reçus ; la relance se vit maintenant au menu,
    # on ne la relit plus deux fois.

    # v7.14.0 — LE PANNEAU DU REÇU (posé à l'enregistrement d'un
    # paiement, ou ouvert par le bouton 🧾 d'une ligne) : le reçu se
    # télécharge autant de fois que besoin, jusqu'à fermeture.
    if st.session_state.get('cotis_recu_panel'):
        _pnl = st.session_state['cotis_recu_panel']
        _num_pnl = _pnl.get("numero", "")
        _pdf_pnl = recu_pdf_de_numero(_num_pnl,
                                      porteur=_reglages.get("cotis_porteur"))
        st.success(f"🧾 Reçu {_num_pnl} — {_pnl.get('titre', 'paiement noté')}. "
                   "Son QR mène à l'écran public de vérification ; le reçu reste téléchargeable ici.")
        if _pdf_pnl:
            st.download_button("📥 Télécharger le reçu numéroté (PDF)", data=_pdf_pnl,
                               file_name=f"recu_{_num_pnl}.pdf", mime="application/pdf",
                               key=f"cotis_dl_pnl_{_num_pnl}")
        if st.button("✖ Fermer le reçu", key=f"cotis_fermer_pnl_{_num_pnl}"):
            del st.session_state['cotis_recu_panel']; st.rerun()
        st.markdown("---")

    for m in _membres_eq:
        deja = verifier_abonnement(m[0], annee)
        if deja:
            # v7.14.3 — un paiement posé sans numéro de reçu (lignes
            # d'avant la caisse, chemin « ✏️ ») reçoit son numéro en
            # douceur dès que la caisse le relit — une seule fois.
            cotis_recu_numero_attribuer(m[0], annee)
            # v7.21.6 — LE SOLDE SE RELIT SUR LA LIGNE : le total versé,
            # l'attendu gelé au premier versement, le restant qui répond.
            abo_info = c.execute("SELECT type_abonnement, montant, numero_recu, mode_paiement, destination, montant_attendu FROM abonnements WHERE membre_id=? AND annee_debut=?", (m[0], annee)).fetchone()
            type_affiche = "Abonnement" if abo_info[0] == "abonnement" else "Réabonnement"
            _att_abo = int(abo_info[5]) if (len(abo_info) > 5 and abo_info[5] is not None) else None
            _vers_abo = int(abo_info[1] or 0)
            _restant_abo = (max(0, _att_abo - _vers_abo)
                            if _att_abo is not None else None)
            col_info, col_btn = st.columns([4, 1])
            with col_info:
                _l_mode = {"especes": "Espèces", "wave": "Wave",
                           "orange_money": "Orange Money",
                           "mtn_momo": "MTN MoMo"}.get(abo_info[3] or "", "—")
                _l_num = f" · 🧾 {abo_info[2]}" if abo_info[2] else ""
                # v7.16.4 — le « Reçu par » de la Note de la maison voyage
                # avec la ligne (les paiements d'antan se montent sans lui)
                _l_dest = cotis_destination_label(abo_info[4]) if len(abo_info) > 4 else None
                # v7.14.2 — le montant se montre en entier (5000, pas 5000.0)
                # v7.21.6 — LE VERSEMENT PARTIEL SE DIT 🟡 : déjà versé /
                # attendu / restant — et le reste se reçoit plus bas.
                if _restant_abo:
                    st.warning(f"{m[1]} {m[2]} ({m[3] or '—'}) – 🟡 {type_affiche} partiel — "
                               f"déjà versé {_fr(_vers_abo)} sur {_fr(_att_abo)} FCFA · "
                               f"reste {_fr(_restant_abo)} FCFA"
                               + (f" · {_l_mode}" if abo_info[3] else "")
                               + (f" · {_l_dest}" if _l_dest else "") + _l_num)
                else:
                    st.info(f"{m[1]} {m[2]} ({m[3] or '—'}) – ✅ {type_affiche} ({_fr(_vers_abo)} FCFA · {_l_mode})"
                            + (f" · {_l_dest}" if _l_dest else "") + _l_num)
            with col_btn:
                if abo_info[2] and st.button("🧾", key=f"recu_voir_{m[0]}_{annee}", help="Revoir / retélécharger le reçu"):
                    st.session_state['cotis_recu_panel'] = {
                        "numero": abo_info[2], "titre": f"{m[1]} {m[2]}"}
                    st.rerun()
                if st.button("✏️", key=f"mod_abo_{m[0]}_{annee}"): st.session_state['modif_abo_id'] = m[0]; st.rerun()
            # v7.21.6 — LE RESTANT SE REÇOIT ICI : le même geste que la
            # caisse, ouvert tant que le solde n'est pas nul ; le reçu
            # garde son numéro, le versement s'ajoute au total versé.
            if _restant_abo:
                with st.expander(f"💼 Recevoir le restant de {m[1]} {m[2]} "
                                 f"(reste {_fr(_restant_abo)} FCFA)"):
                    _mode_p = st.selectbox("Mode de paiement",
                                           ["💵 Espèces", "🌊 Wave", "📱 Orange Money",
                                            "🟡 MTN MoMo", "💳 Autre"],
                                           key=f"cotis_modep_{m[0]}_{annee}")
                    _dest_p = st.selectbox("Reçu par",
                                           [lbl for _c, lbl in COTIS_DESTINATIONS],
                                           key=f"cotis_destp_{m[0]}_{annee}")
                    _verse_p = st.number_input("Montant versé aujourd'hui (FCFA)",
                                               min_value=0,
                                               value=int(_restant_abo), step=500,
                                               key=f"cotis_versp_{m[0]}_{annee}",
                                               help="Laissez le restant pour solder ; "
                                                    "tapez moins pour un nouveau "
                                                    "versement partiel.")
                    _note_p = st.text_input("Note (facultative)",
                                            key=f"cotis_notep_{m[0]}_{annee}")
                    if _verse_p > _restant_abo:
                        st.caption("⚠️ Ce montant dépasse le restant — le surplus "
                                   "sera compté dans l'abonnement.")
                    _h_vs = cotis_versements_membre(m[0], annee)
                    if _h_vs:
                        st.caption("🧾 Versements déjà notés : " + " · ".join(
                            f"{_fr(_v[0])} FCFA le {str(_v[6] or '')[:10]}"
                            for _v in _h_vs))
                    if st.button("✅ Enregistrer le versement + éditer le reçu",
                                 key=f"cotis_gop_{m[0]}_{annee}",
                                 type="primary"):
                        if int(_verse_p) <= 0:
                            st.error("Tapez d'abord le montant versé aujourd'hui.")
                        else:
                            _mode_code_p = {"💵 Espèces": "especes", "🌊 Wave": "wave",
                                            "📱 Orange Money": "orange_money",
                                            "🟡 MTN MoMo": "mtn_momo",
                                            "💳 Autre": "autre"}[_mode_p]
                            _dest_code_p = {lbl: code for code, lbl in COTIS_DESTINATIONS}[_dest_p]
                            cotis_enregistrer_paiement(
                                m[0], annee, int(_verse_p), abo_info[0],
                                _mode_code_p,
                                enregistre_par=st.session_state.get('username'),
                                note=_note_p or None, destination=_dest_code_p)
                            _reste_apres = max(0, _att_abo - (_vers_abo + int(_verse_p)))
                            st.session_state['cotis_recu_panel'] = {
                                "numero": abo_info[2],
                                "titre": (f"{m[1]} {m[2]} — versement noté"
                                          + (f" · reste {_fr(_reste_apres)} FCFA"
                                             if _reste_apres else
                                             " — abonnement complet 🎉"))}
                            st.rerun()
        else:
            # v7.14.3 — LA NATURE N'EST PLUS UN CHOIX : le champ
            # « Statut » de « 👤 Mon profil » la pose (mention
            # « Nouveau » → Abonnement, sinon Réabonnement) et le
            # montant suit tout seul — connu d'avance selon le profil,
            # non modifiable. La ligne garde le mode et la note.
            _nature = cotis_nature_membre(m[0], annee)
            _sug, _ = cotis_montant_suggere(m[0], _nature)
            _lbl_nature = ("📝 Abonnement (mention NOUVEAU)" if _nature == "abonnement"
                           else "🔄 Réabonnement")
            # v7.16.9 — LE REPORT D'ÉCHÉANCE (la maison : « il est impérieux
            # de faire un report d'échéance ») : l'abonnement est ⛓️
            # obligatoire ET à échéance — quand la date butoir ne peut pas
            # être tenue, la caisse accorde un report : une nouvelle date,
            # signée, membre par membre. L'échéance EFFECTIVE du membre
            # devient la reportée ; les conséquences de la clôture
            # attendent la date reportée, pas avant. Le report recule la
            # date, jamais la dette.
            _rep = cotis_report_abo_lire(m[0], annee)
            _ech_eff = (str(_rep["echeance_reportee"]) if _rep
                        else cotis_echeance_nature(_nature))
            try:
                _ech_eff_aff = date.fromisoformat(_ech_eff[:10]).strftime("%d/%m/%Y")
            except Exception:
                _ech_eff_aff = str(_ech_eff)
            _ech_depassee = False
            try:
                _ech_depassee = date.today() > date.fromisoformat(_ech_eff[:10])
            except Exception:
                pass
            with st.expander(f"{m[1]} {m[2]} ({m[3] or '—'}) – ❌ Non enregistré · {_lbl_nature}"):
                if _rep:
                    _d_rep = safe_date(_rep["pose_le"])
                    _d_rep_txt = (_d_rep.strftime("%d/%m/%Y") if _d_rep
                                  else (_rep["pose_le"] or "—"))
                    try:
                        _origine_aff = date.fromisoformat(
                            str(_rep["echeance_origine"])[:10]).strftime("%d/%m/%Y")
                    except Exception:
                        _origine_aff = str(_rep["echeance_origine"]) or "—"
                    st.info(f"⏳ Report d'échéance accordé — à régler au plus "
                            f"tard le **{_ech_eff_aff}** (au lieu de {_origine_aff})"
                            + (f" — par {_rep['accordee_par_nom']} "
                               f"({_rep['accordee_par_role']})" if _rep["accordee_par_nom"] else "")
                            + f" · posé le {_d_rep_txt}"
                            + (f" · {_rep['motif']}" if _rep["motif"] else ""))
                elif _ech_depassee:
                    if annee < _annee_cours:
                        # v7.16.9 — année CLOSE : le report n'y vit plus, le
                        # rattrapage se note dans le registre de l'année.
                        st.warning(f"⏰ La date butoir du {_ech_eff_aff} est passée — "
                                   f"l'année {annee} - {annee + 1} est close : le "
                                   "rattrapage se note ici (paiement ci-dessus) ; "
                                   "le report d'échéance vit dans l'année en cours.")
                    else:
                        st.warning(f"⏰ La date butoir du {_ech_eff_aff} est passée — "
                                   "le membre n'est plus en course (feuillets "
                                   "suspendus, MatLoc gelé) : règle son cas — "
                                   "paiement, ou report d'échéance ci-dessous.")
                else:
                    st.caption(f"🗓️ Échéance de la maison : au plus tard le "
                               f"**{_ech_eff_aff}** — au-delà, le membre "
                               "n'est plus en course : un report peut être "
                               "accordé ci-dessous.")
                # v7.14.3 — le montant se montre, ne se discute plus :
                # il suit la nature lue selon « 👤 Mon profil ».
                # v7.21.6 — LE VERSEMENT PARTIEL OU TOTAL (la demande de la
                # maison) : le tarif reste celui du diocèse (verrouillé) ;
                # le « versé aujourd'hui » se tape — le tarif entier pour un
                # paiement complet, moins pour un versement partiel, dont le
                # restant se suit tout seul (relance, carte, listes).
                _montant = st.number_input("Montant attendu (FCFA)", value=int(_sug), disabled=True,
                                           key=f"cotis_mont_{m[0]}_{annee}_{_nature}")
                _verse_jour = st.number_input("Montant versé aujourd'hui (FCFA)",
                                              min_value=0, value=int(_sug), step=500,
                                              key=f"cotis_vers_{m[0]}_{annee}",
                                              help="Tarif entier = paiement complet ; "
                                                   "moins = versement partiel — le "
                                                   "restant reste suivi et la relance le dit.")
                st.caption("💡 Paiement total ou partiel : le restant se suit "
                           "tout seul et la relance le porte jusqu'au complet.")
                if _verse_jour > int(_sug):
                    st.caption("⚠️ Ce montant dépasse le tarif attendu — le surplus "
                               "sera compté dans l'abonnement.")
                _mode_lbl = st.selectbox("Mode de paiement", ["💵 Espèces", "🌊 Wave", "📱 Orange Money", "🟡 MTN MoMo", "💳 Autre"], key=f"cotis_mode_{m[0]}_{annee}")
                # v7.16.4 — LE « REÇU PAR » (la Note de la maison) : là où le
                # versement a été reçu — l'équipe, la paroisse avec l'accord
                # du responsable d'équipe, le diocèse avec l'accord du
                # responsable paroissial. Il voyage jusqu'aux listes comme
                # jusqu'à l'état du membre.
                _dest_lbl = st.selectbox("Reçu par", [lbl for _c, lbl in COTIS_DESTINATIONS],
                                         key=f"cotis_dest_{m[0]}_{annee}")
                _note = st.text_input("Note (facultative)", key=f"cotis_note_{m[0]}_{annee}")
                if st.button("✅ Enregistrer le versement + éditer le reçu", key=f"cotis_go_{m[0]}_{annee}"):
                    if int(_verse_jour) <= 0:
                        st.error("Tapez d'abord le montant versé aujourd'hui.")
                    else:
                        _mode_code = {"💵 Espèces": "especes", "🌊 Wave": "wave",
                                      "📱 Orange Money": "orange_money",
                                      "🟡 MTN MoMo": "mtn_momo", "💳 Autre": "autre"}[_mode_lbl]
                        _dest_code = {lbl: code for code, lbl in COTIS_DESTINATIONS}[_dest_lbl]
                        _id_abo, _num = cotis_enregistrer_paiement(
                            m[0], annee, int(_verse_jour), _nature, _mode_code,
                            enregistre_par=st.session_state.get('username'),
                            note=_note or None, destination=_dest_code)
                        _reste_ap = max(0, int(_sug) - int(_verse_jour))
                        st.session_state['cotis_recu_panel'] = {
                            "numero": _num,
                            "titre": (f"{m[1]} {m[2]} — versement noté"
                                      + (f" · reste {_fr(_reste_ap)} FCFA"
                                         if _reste_ap else
                                         " — abonnement complet 🎉"))}
                        st.rerun()
                # v7.16.9 — LE GESTE DU REPORT : une nouvelle date, un mot,
                # une signature. Posé au-delà du délai de rigueur (ou du
                # report vivant), il devient l'échéance qui répond pour le
                # membre — sa carte, sa relance et les listes la portent.
                # Il ne se pose QUE dans l'année EN COURS (une année close
                # n'accorde plus de report — le rattrapage vit dans son
                # registre), et il ne franchit JAMAIS la clôture de l'année
                # pastorale (le 31 août : au-delà, c'est la rentrée suivante).
                if annee < _annee_cours:
                    st.caption("📕 Année close — le report ne se pose plus ici : "
                               "le rattrapage se note dans le registre de cette "
                               "année (paiement ci-dessus ou sélecteur d'année "
                               "de la caisse).")
                else:
                  with st.expander("⏳ Report d'échéance" +
                                   (" — repositionner ou lever" if _rep else "")):
                    _borne_max = date(annee + 1, 8, 31)
                    _def_rep = date.today() + timedelta(days=15)
                    try:
                        _d_cur = date.fromisoformat(str(_ech_eff)[:10])
                        if _d_cur >= date.today():
                            _def_rep = _d_cur + timedelta(days=15)
                    except Exception:
                        pass
                    # v7.16.9 — LES BORNES TIENNENT TOUJOURS : la valeur
                    # proposée et les bornes du champ restent cohérentes
                    # (aujourd'hui ≤ proposition ≤ clôture de l'année),
                    # quel que soit le report vivant ou le jour même.
                    if _def_rep > _borne_max:
                        _def_rep = _borne_max
                    if _def_rep < date.today():
                        _def_rep = date.today()
                    _nouv_ech = st.date_input("Nouvelle échéance",
                                              value=_def_rep,
                                              min_value=date.today(),
                                              max_value=_borne_max,
                                              key=f"cotis_rep_date_{m[0]}_{annee}")
                    _motif_rep = st.text_input("Le mot du report (facultatif)",
                                               key=f"cotis_rep_motif_{m[0]}_{annee}")
                    if st.button("📝 Accorder le report", key=f"cotis_rep_go_{m[0]}_{annee}"):
                        _ok_rep = cotis_report_abo_poser(
                            m[0], annee, _nouv_ech.isoformat(),
                            motif=_motif_rep or None,
                            accordee_par_nom=st.session_state.get('username'),
                            accordee_par_role="Responsable d'équipe",
                            nature=_nature)
                        if _ok_rep:
                            st.success(f"⏳ Report accordé — {m[1]} {m[2]} est "
                                       f"en course jusqu'au "
                                       f"{_nouv_ech.strftime('%d/%m/%Y')}.")
                            st.rerun()
                        else:
                            st.error("Le report n'a pas pu être posé — la "
                                     "date recule-t-elle vraiment l'échéance ?")
                    if _rep and st.button("🗑️ Lever le report",
                                          key=f"cotis_rep_lever_{m[0]}_{annee}",
                                          help="L'échéance du diocèse reprend "
                                               "sa place (le délai de rigueur, "
                                               "ou le 31 décembre pour les "
                                               "nouveaux)."):
                        cotis_report_abo_lever(m[0], annee)
                        st.rerun()

    if 'modif_abo_id' in st.session_state:
        mod_id = st.session_state['modif_abo_id']
        m_info = c.execute("SELECT nom, prenom, matricule FROM membres WHERE id=?", (mod_id,)).fetchone()
        abo_info = c.execute("SELECT type_abonnement, montant FROM abonnements WHERE membre_id=? AND annee_debut=?", (mod_id, annee)).fetchone()
        if m_info and abo_info:
            st.markdown(f"### ✏️ Modifier l'abonnement de {m_info[1]} {m_info[0]}")
            with st.form(f"modif_abo_form_{mod_id}"):
                index_type = 0 if abo_info[0] == "abonnement" else 1
                new_type = st.radio("Nature", ["📝 Abonnement (mention NOUVEAU)", "🔄 Réabonnement"], index=index_type, horizontal=True, key=f"mod_type_{mod_id}")
                montant_actuel = int(abo_info[1]) if abo_info[1] is not None else 0
                new_montant = st.number_input("Montant (FCFA)", min_value=0, value=montant_actuel, step=500, key=f"mod_mont_{mod_id}")
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.form_submit_button("💾 Mettre à jour", width="stretch"):
                        type_str = "abonnement" if "Abonnement" in new_type else "reabonnement"
                        enregistrer_abonnement(mod_id, annee, new_montant, type_str); del st.session_state['modif_abo_id']; st.success("Modifié ✅"); st.rerun()
                with col2:
                    if st.form_submit_button("🗑️ Supprimer", width="stretch"):
                        c.execute("DELETE FROM abonnements WHERE membre_id=? AND annee_debut=?", (mod_id, annee)); commit_and_sync(); del st.session_state['modif_abo_id']; st.warning("Supprimé."); st.rerun()
                with col3:
                    if st.form_submit_button("❌ Annuler", width="stretch"): del st.session_state['modif_abo_id']; st.rerun()

    st.markdown("---")
    # v7.21.6 — LE MONTANT DES LISTES DIT LE RESTANT quand un versement
    # partiel est en course (le tarif attendu voyage dans la ligne).
    def _cell_montant_liste(_row):
        _m_v, _m_a = int(_row[4] or 0), _row[7]
        if _m_a is not None and _m_v < int(_m_a):
            return f"{_m_v} FCFA · reste {int(_m_a) - _m_v} FCFA"
        return f"{_m_v} FCFA"

    tab_liste = st.tabs(["📝 Abonnés", "🔄 Réabonnés", "❌ Non enregistrés"])
    with tab_liste[0]:
        abonnes = c.execute('''SELECT m.matloc, m.nom, m.prenom, a.date_paiement, a.montant, a.numero_recu, a.destination, a.montant_attendu FROM membres m JOIN abonnements a ON m.id=a.membre_id WHERE m.equipe_id=? AND a.annee_debut=? AND a.type_abonnement='abonnement' AND a.statut='paye' ORDER BY m.nom''', (eid, annee)).fetchall()
        if abonnes:
            # v7.14.0 — le numéro du reçu voyage avec la ligne
            # v7.14.3 — l'identifiant de la maison : le MatLoc
            # v7.16.4 — le « Reçu par » voyage aussi
            data = [{"MatLoc": a[0], "Nom": a[1], "Prénom": a[2], "Date paiement": a[3], "Montant": _cell_montant_liste(a), "N° reçu": a[5] or "—", "Reçu par": cotis_destination_label(a[6]) or "—"} for a in abonnes]
            df = pd.DataFrame(data); df.index = df.index + 1; st.dataframe(df, width="stretch")
        else: st.info("Aucun abonné.")
    with tab_liste[1]:
        reabonnes = c.execute('''SELECT m.matloc, m.nom, m.prenom, a.date_paiement, a.montant, a.numero_recu, a.destination, a.montant_attendu FROM membres m JOIN abonnements a ON m.id=a.membre_id WHERE m.equipe_id=? AND a.annee_debut=? AND a.type_abonnement='reabonnement' AND a.statut='paye' ORDER BY m.nom''', (eid, annee)).fetchall()
        if reabonnes:
            # v7.14.0 — le numéro du reçu voyage avec la ligne
            # v7.14.3 — l'identifiant de la maison : le MatLoc
            # v7.16.4 — le « Reçu par » voyage aussi
            data = [{"MatLoc": r[0], "Nom": r[1], "Prénom": r[2], "Date paiement": r[3], "Montant": _cell_montant_liste(r), "N° reçu": r[5] or "—", "Reçu par": cotis_destination_label(r[6]) or "—"} for r in reabonnes]
            df = pd.DataFrame(data); df.index = df.index + 1; st.dataframe(df, width="stretch")
        else: st.info("Aucun réabonné.")
    with tab_liste[2]:
        # v7.16.9 — LA LISTE DIT L'ÉCHÉANCE EFFECTIVE : la nature de chaque
        # non enregistré, sa date butoir — et, s'il en porte un, son report
        # (⏳ la date reportée, signée de qui l'a accordée).
        _reports_eq = cotis_reports_abo_annee(annee)
        non_inscrits = c.execute('''SELECT m.id, m.matloc, m.nom, m.prenom,
                                           m.mention_nouveau, m.mention_annee
                                    FROM membres m
                                    WHERE m.equipe_id=? AND m.statut='actif'
                                    AND m.id NOT IN (SELECT a.membre_id FROM abonnements a WHERE a.annee_debut=? AND a.statut='paye') ORDER BY m.nom''', (eid, annee)).fetchall()
        if non_inscrits:
            _rows = []
            for n in non_inscrits:
                _nouv = (str(n[4] or "").strip().lower() == "nouveau"
                         and n[5] is not None and int(n[5]) == int(annee))
                _rep_n = _reports_eq.get(n[0])
                _ech_n = (str(_rep_n["echeance_reportee"]) if _rep_n
                          else (_ech_abo_aff if _nouv else _ech_aff))
                try:
                    _ech_n = date.fromisoformat(str(_ech_n)[:10]).strftime("%d/%m/%Y")
                except Exception:
                    _ech_n = str(_ech_n)
                _rows.append({"MatLoc": n[1], "Nom": n[2], "Prénom": n[3],
                              "Nature": ("Abonnement (NOUVEAU)" if _nouv
                                         else "Réabonnement"),
                              "Échéance": ("⏳ " + _ech_n + " — reporté" +
                                           (f" par {_rep_n['accordee_par_nom']}"
                                            if _rep_n and _rep_n.get("accordee_par_nom")
                                            else "")
                                           if _rep_n else _ech_n)})
            df = pd.DataFrame(_rows); df.index = df.index + 1; st.dataframe(df, width="stretch")
        else: st.success("🎉 Tous les membres sont à jour !")



def _section_versements_equipe(eid, annee):
    """v7.16.4 — L'ONGLET « 💰 VERSEMENT » de la trésorerie : le geste
    « ✅ Régler » de la v7.16.1 reçoit sa maison propre. La Note de la
    maison en fait la devanture : le membre verse à la trésorerie de SON
    équipe (espèces ou Wave), à la trésorerie de la paroisse avec l'accord
    de son responsable d'équipe (espèces ou Wave), ou à la trésorerie du
    diocèse avec l'accord du responsable paroissial (Wave) — chaque
    versement noté porte donc son mode ET son « Reçu par », et le membre
    les relit dans « 💰 État de mes cotisations ». L'abonnement, lui, se
    note dans son onglet : il porte son reçu numéroté. La base n'est
    écrite que par cotis_div_regler (une ligne à la fois, jamais deux
    fois).
    v7.16.6 — LES MAISONS DE LA TRÉSORERIE (le choix de la maison,
    validé : « le « Régler » du membre pose une déclaration (mode + «
    Reçu par ») que la trésorerie confirme dans sa maison « 💰
    Versement » — le registre ne dit réglé que par elle ») : chaque
    déclaration va DANS SA MAISON — celle que porte son « Reçu par ».
    Ici, la maison de l'équipe confirme les siennes (lignes « Régler »,
    mensuelle et abonnement déclarés) ; une déclaration adressée à la
    paroisse ou au diocèse campe ici pour information seule — elle se
    confirme dans la caisse de la paroisse ou du diocèse, sa maison."""
    _modes_lbls = {"especes": "💵 Espèces", "wave": "🌊 Wave",
                   "orange_money": "📱 Orange Money", "mtn_momo": "🟡 MTN MoMo",
                   "autre": "💳 Autre"}
    _dest_lbls = {lbl: code for code, lbl in COTIS_DESTINATIONS}

    def _fr(_n):
        return f"{int(_n):,}".replace(",", " ")

    # v7.16.8 — LA NOTE DE LA MAISON (omise jusqu'ici) : le chemin des
    # fonds, posé là où la confirmation se fait. Elle remplace le vieux
    # caption verbeux — elle se dit partout, dans toutes les maisons.
    st.info("💡 **La note de la maison** — un membre paie directement à la "
            "trésorerie de son équipe ; une équipe paie directement à la "
            "trésorerie de sa paroisse ; une paroisse paie directement à la "
            "trésorerie de son diocèse. Un paiement au-delà de son entité "
            "supérieure nécessite une autorisation de son responsable direct.")
    st.caption("🏠 Et chaque déclaration se confirme DANS SA MAISON : ici celles "
               "de l'équipe ; les déclarations « paroisse » ou « diocèse » se "
               "confirment dans leur caisse à elles.")

    # v7.16.1 — LE FORMULAIRE DU VERSEMENT (déménagé ici en v7.16.4) : le
    # mode de paiement vit à ce geste-là seulement (il a quitté le
    # formulaire d'expédition) ; v7.16.4 — le « Reçu par » l'accompagne.
    # v7.16.5 — LA DÉCLARATION DU MEMBRE VIENT AVEC LUI : si le membre a
    # déjà déclaré son versement depuis son état (« Régler »), le mode et
    # le « Reçu par » arrivent PRÉREMPLIS — la trésorerie vérifie, ajuste
    # si la vérité dit autre chose, et confirme ; le règlement efface la
    # déclaration, le registre ne porte que la vérité de la trésorerie.
    if st.session_state.get('cotis_regl_id'):
        # v7.22.0 — la ligne porte son versement cumulé et son montant
        # déclaré : le formulaire dit la vérité du registre, geste par
        # geste, et note le versement reçu — partiel ou total.
        _l_r = c.execute("""SELECT d.montant, d.type_cotisation, d.date_versement,
                                   d.precision, m.nom, m.prenom,
                                   d.declare_le, d.declare_mode, d.declare_dest,
                                   COALESCE(d.montant_verse, 0),
                                   d.declare_montant
                            FROM cotisations_diverses d
                            JOIN membres m ON d.membre_id=m.id
                            WHERE d.id=? AND d.regle_le IS NULL""",
                         (st.session_state['cotis_regl_id'],)).fetchone()
        if _l_r:
            _nom_r = f"{_l_r[4]} {_l_r[5]}"
            _cote_r = (f"{cotis_div_type_label(_l_r[1]) or _l_r[1]}"
                       + (f" — {_l_r[3]}" if _l_r[3] else ""))
            _verse_r = int(_l_r[9] or 0)
            _restant_r = max(0, int(_l_r[0] or 0) - _verse_r)
            _mont_decl_r = (int(_l_r[10]) if _l_r[10] is not None
                            else int(_l_r[0] or 0))
            _seg_verse_r = (f" · déjà versé {_fr(_verse_r)} sur "
                            f"{_fr(_l_r[0] or 0)} · restant {_fr(_restant_r)} "
                            "FCFA" if _verse_r > 0 else "")
            _modes_r = list(_modes_lbls.values())
            _dests_r = list(_dest_lbls.keys())
            _idx_mode_r = (_modes_r.index(_modes_lbls.get(_l_r[7] or "", _modes_r[0]))
                           if (_l_r[7] or "") in _modes_lbls else 0)
            _idx_dest_r = 0
            if _l_r[8]:
                _lbl_decl_r = cotis_destination_label(_l_r[8])
                if _lbl_decl_r and _lbl_decl_r in _dests_r:
                    _idx_dest_r = _dests_r.index(_lbl_decl_r)
            if _l_r[6]:
                st.info(f"🕊️ {_nom_r} déclare avoir versé — {_cote_r} · "
                        f"{_fr(_mont_decl_r)} FCFA du {_l_r[2] or '?'} "
                        f"({_modes_lbls.get(_l_r[7] or '', _l_r[7] or '—')} · "
                        f"{cotis_destination_label(_l_r[8]) or '—'})"
                        f"{_seg_verse_r}. "
                        "Vérifie et confirme : le formulaire arrive "
                        "prérempli avec sa déclaration.")
            else:
                st.success(f"✅ Le versement de {_nom_r} est reçu — "
                           f"{_cote_r} · {_fr(_restant_r)} FCFA restants du "
                           f"{_l_r[2] or '?'}{_seg_verse_r} : note-le pour "
                           "régler la ligne.")
            with st.form("cotis_regl_form"):
                _mont_form_r = st.number_input(
                    "Montant du versement reçu (FCFA)",
                    min_value=0, max_value=max(1, _restant_r),
                    value=(min(_mont_decl_r, _restant_r)
                           if _mont_decl_r else _restant_r),
                    step=500, key="cotis_regl_mont",
                    help="Le versement reçu du membre — partiel ou total. "
                         "0 ou le restant entier = la ligne se règle tout "
                         "d'un coup ; moins = versement partiel, la ligne "
                         "garde son restant et l'histoire se note.")
                _mode_r = st.selectbox("Mode de paiement", _modes_r,
                                       index=_idx_mode_r,
                                       key="cotis_regl_mode")
                _dest_r = st.selectbox("Reçu par", _dests_r,
                                       index=_idx_dest_r,
                                       key="cotis_regl_dest",
                                       help="Là où le versement a été reçu — "
                                            "l'équipe, la paroisse (avec "
                                            "l'accord du responsable "
                                            "d'équipe) ou le diocèse (avec "
                                            "l'accord du responsable "
                                            "paroissial). Le versement "
                                            "partiel ne concerne que la "
                                            "trésorerie de l'équipe.")
                if st.form_submit_button("💾 Noter le versement",
                                         key="cotis_regl_go",
                                         help="Le versement se note, la "
                                              "dette du membre baisse "
                                              "aussitôt — réglée si le "
                                              "versement complète la ligne."):
                    _mode_code_r = {v: k for k, v in _modes_lbls.items()}[_mode_r]
                    _geste_r = int(_mont_form_r or 0)
                    _dest_code_r = _dest_lbls[_dest_r]
                    if (_dest_code_r != "equipe" and _geste_r
                            and _geste_r < _restant_r):
                        st.error("Le versement partiel ne concerne que la "
                                 "trésorerie de l'équipe — vers la paroisse "
                                 "ou le diocèse, la ligne se règle en totalité.")
                    elif cotis_div_regler(st.session_state['cotis_regl_id'],
                                          _mode_code_r,
                                          regle_par=st.session_state.get('username'),
                                          destination=_dest_code_r,
                                          montant=_geste_r):
                        if _geste_r and _geste_r < _restant_r:
                            st.success("Versement partiel noté — la ligne "
                                       f"garde {_fr(_restant_r - _geste_r)} "
                                       "FCFA à régler ; le membre le voit "
                                       "aussitôt dans son registre.")
                        else:
                            st.success("Ligne réglée — le membre la voit "
                                       "aussitôt ✅ à jour dans son registre.")
                    else:
                        st.error("Le règlement n'a pas pu être posé — réessaie.")
                    del st.session_state['cotis_regl_id']
                    st.rerun()
            if st.button("✖ Ne rien régler pour l'instant",
                         key="cotis_regl_ann"):
                del st.session_state['cotis_regl_id']
                st.rerun()
        else:
            del st.session_state['cotis_regl_id']

    # v7.16.6 — LES DÉCLARATIONS DE LA MENSUELLE ET DE L'ABONNEMENT qui
    # viennent CHEZ CETTE MAISON (le « Reçu par » porte l'équipe — les
    # autres partent à la caisse de la paroisse ou du diocèse) : le
    # membre a touché « Régler » sur sa mensuelle ou son abonnement ; la
    # trésorière vérifie, ajuste si la vérité dit autre chose, et
    # confirme — la mensuelle déclarée vend ses mois un à un, le reçu
    # numéroté de l'abonnement naît à sa confirmation. Le refus se pose
    # en deux temps, comme chaque retrait.
    _decls_ma = cotis_declarations_attente(dest="equipe", annee_debut=annee)
    _mois_lbls_v = {1: "Janv.", 2: "Févr.", 3: "Mars", 4: "Avr.", 5: "Mai",
                    6: "Juin", 7: "Juil.", 8: "Août", 9: "Sept.", 10: "Oct.",
                    11: "Nov.", 12: "Déc."}

    def _lbl_mois_v(_lst):
        return ", ".join(_mois_lbls_v.get(int(_m), str(_m))
                         for _m in (_lst or []))

    if st.session_state.get('cotis_declma_refus_id'):
        _dr_ma = next((_d for _d in _decls_ma
                       if _d[0] == st.session_state['cotis_declma_refus_id']),
                      None)
        if _dr_ma:
            _cote_dr = ("🧮 Mensuelle (" + _lbl_mois_v(_dr_ma[5]) + ")"
                        if _dr_ma[3] == "mensuelle"
                        else "📅 " + ("Abonnement" if _dr_ma[3] == "abonnement"
                                      else _dr_ma[3]))
            st.warning(f"🕊️ Refuser la déclaration de {_dr_ma[9]} {_dr_ma[10]} "
                       f"({_dr_ma[12] or '—'}) — {_cote_dr} · "
                       f"{_fr(_dr_ma[4])} FCFA ? La déclaration s'efface et "
                       "le dû reprend son « ⏳ à régler » paisible — le "
                       "membre peut déclarer à nouveau.")
            _rc_m1, _rc_m2 = st.columns(2)
            with _rc_m1:
                if st.button("✔️ Oui, refuser cette déclaration",
                             key="cotis_declma_refus_ok"):
                    cotis_declaration_retirer(
                        st.session_state['cotis_declma_refus_id'])
                    del st.session_state['cotis_declma_refus_id']
                    st.session_state['cotis_div_flash'] = (
                        "🕊️ Déclaration refusée — le dû attend un nouveau "
                        "versement, le membre le voit « ⏳ à régler ».")
                    st.rerun()
            with _rc_m2:
                if st.button("✖ Annuler", key="cotis_declma_refus_non"):
                    del st.session_state['cotis_declma_refus_id']
                    st.rerun()
        else:
            del st.session_state['cotis_declma_refus_id']
    if st.session_state.get('cotis_declma_id'):
        _dc_ma = next((_d for _d in _decls_ma
                       if _d[0] == st.session_state['cotis_declma_id']), None)
        if _dc_ma:
            (_id_d, _mid_d, _an_d, _cib_d, _mont_d, _mois_d, _decl_le_d,
             _mode_d, _dest_d, _nom_d, _pre_d, _mat_d, _eq_d, _pid_d,
             _par_d) = _dc_ma
            _idx_mode_d = 0
            if _mode_d in _modes_lbls:
                _idx_mode_d = list(_modes_lbls.values()).index(
                    _modes_lbls[_mode_d])
            _dests_d = list(_dest_lbls.keys())
            _idx_dest_d = 0
            if _dest_d:
                _lbl_decl_d = cotis_destination_label(_dest_d)
                if _lbl_decl_d and _lbl_decl_d in _dests_d:
                    _idx_dest_d = _dests_d.index(_lbl_decl_d)
            if _cib_d == "mensuelle":
                _tarif_m_d = cotis_div_montant_suggere("mensuelle")
                # les mois PROPOSÉS : ceux déclarés + ceux encore dus (la
                # trésorière ajuste — les mois déjà réglés se vendent pas
                # deux fois, la confirmation les saute).
                _du_d = cotis_div_total_du(_mid_d, _an_d)
                _etat_d = cotis_div_etat(_mid_d, _an_d)
                _ordre_d = (9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8)
                _dus_d = ([_m for _m in _ordre_d[:int(_du_d["mois_ecoules"])]
                           if int(_etat_d["mois"].get(_m, 0)) <= 0]
                          if _tarif_m_d > 0 else [])
                _options_d = list(dict.fromkeys(
                    list(_mois_d or []) + _dus_d))
                _defaut_d = [_m for _m in (_mois_d or []) if _m in _options_d]
                st.info(f"🕊️ {_nom_d} {_pre_d} ({_mat_d or '—'}) déclare "
                        f"avoir versé sa mensuelle — "
                        f"{_lbl_mois_v(_mois_d)} · {_fr(_mont_d)} FCFA "
                        f"({_modes_lbls.get(_mode_d or '', _mode_d or '—')} · "
                        f"{cotis_destination_label(_dest_d) or '—'}). "
                        "Vérifie les mois et confirme : chacun se vend à "
                        "ta confirmation, la dette baisse aussitôt.")
                with st.form("cotis_declma_mens_form"):
                    _mois_choisis = st.multiselect(
                        "Les mois réglés par ce versement",
                        [f"{_mois_lbls_v.get(_m, str(_m))}" for _m in _options_d],
                        default=[f"{_mois_lbls_v.get(_m, str(_m))}"
                                 for _m in _defaut_d],
                        key="cotis_declma_mens_mois")
                    _mode_md = st.selectbox("Mode de paiement",
                                            list(_modes_lbls.values()),
                                            index=_idx_mode_d,
                                            key="cotis_declma_mens_mode")
                    _dest_md = st.selectbox("Reçu par", _dests_d,
                                            index=_idx_dest_d,
                                            key="cotis_declma_mens_dest")
                    if st.form_submit_button("💾 Confirmer la mensuelle",
                                             key="cotis_declma_mens_go",
                                             help="Chaque mois confirmé "
                                                  "devient une ligne réglée "
                                                  "du registre, datée dans "
                                                  "son mois — la grille et "
                                                  "la dette suivent."):
                        _map_m = {f"{_mois_lbls_v.get(_m, str(_m))}": _m
                                  for _m in _options_d}
                        _codes_m = [_map_m[_l] for _l in _mois_choisis]
                        _mode_code_md = {v: k for k, v in _modes_lbls.items()}[_mode_md]
                        _nb_md = 0
                        if _codes_m:
                            _nb_md = cotis_declaration_confirmer_mensuelle(
                                _id_d, _codes_m, _mode_code_md,
                                destination=_dest_lbls[_dest_md],
                                regle_par=st.session_state.get('username'))
                        del st.session_state['cotis_declma_id']
                        if _nb_md:
                            st.session_state['cotis_div_flash'] = (
                                f"🕊️ {_nb_md} mois de mensuelle vend(s) pour "
                                f"{_nom_d} {_pre_d} — la dette baisse "
                                "aussitôt, le membre le voit dans son état.")
                        else:
                            st.session_state['cotis_div_flash'] = (
                                "La confirmation n'a pas pu être posée — "
                                "réessaie.")
                        st.rerun()
                if st.button("✖ Ne rien confirmer pour l'instant",
                             key="cotis_declma_mens_ann"):
                    del st.session_state['cotis_declma_id']
                    st.rerun()
            else:
                # v7.22.0 — LE VERSEMENT PARTIEL SE DIT : la déclaration du
                # membre porte son montant (partiel ou total) ; le solde de
                # l'abonnement éclaire la confirmation.
                _solde_ab_d = cotis_solde_membre(_mid_d, _an_d)
                _seg_solde_d = ""
                if _solde_ab_d["a_ligne"] and not _solde_ab_d["complet"]:
                    _seg_solde_d = (f" · déjà versé {_fr(_solde_ab_d['verse'])} "
                                    f"sur {_fr(_solde_ab_d['attendu'])} · restant "
                                    f"{_fr(_solde_ab_d['restant'])} FCFA")
                st.info(f"🕊️ {_nom_d} {_pre_d} ({_mat_d or '—'}) déclare "
                        f"avoir versé — 📅 "
                        + ("Abonnement" if _cib_d == "abonnement" else _cib_d)
                        + f" · {_fr(_mont_d)} FCFA "
                        f"({_modes_lbls.get(_mode_d or '', _mode_d or '—')} · "
                        f"{cotis_destination_label(_dest_d) or '—'})"
                        + _seg_solde_d + ". "
                        "Vérifie le montant et confirme : le reçu numéroté "
                        "naît à ta confirmation.")
                with st.form("cotis_declma_abo_form"):
                    _mont_ab_d = st.number_input(
                        "Montant du versement reçu (FCFA)", min_value=0,
                        value=int(_mont_d or 0), step=500,
                        key="cotis_declma_abo_mont",
                        help="Le montant déclaré — ajustable si la vérité "
                             "dit autre chose. Partiel ou total : un "
                             "versement partiel s'accumule, l'abonnement "
                             "reste en course avec son restant.")
                    _mode_ad = st.selectbox("Mode de paiement",
                                            list(_modes_lbls.values()),
                                            index=_idx_mode_d,
                                            key="cotis_declma_abo_mode")
                    _dest_ad = st.selectbox("Reçu par", _dests_d,
                                            index=_idx_dest_d,
                                            key="cotis_declma_abo_dest")
                    if st.form_submit_button("💾 Confirmer l'abonnement",
                                             key="cotis_declma_abo_go",
                                             help="Le paiement se note par "
                                                  "le même chemin que la "
                                                  "caisse — le reçu reçoit "
                                                  "son numéro à ce moment-là."):
                        _mode_code_ad = {v: k for k, v in _modes_lbls.items()}[_mode_ad]
                        _res_ab_d = cotis_declaration_confirmer_abonnement(
                            _id_d, int(_mont_ab_d), _mode_code_ad,
                            destination=_dest_lbls[_dest_ad],
                            regle_par=st.session_state.get('username'))
                        del st.session_state['cotis_declma_id']
                        if _res_ab_d:
                            st.session_state['cotis_div_flash'] = (
                                f"🕊️ Versement d'abonnement de {_nom_d} "
                                f"{_pre_d} noté — reçu {_res_ab_d[1]} posé, "
                                "le membre le voit dans son état (complet "
                                "ou partiel, le restant se suit tout seul).")
                        else:
                            st.session_state['cotis_div_flash'] = (
                                "La confirmation n'a pas pu être posée — "
                                "réessaie.")
                        st.rerun()
                if st.button("✖ Ne rien confirmer pour l'instant",
                             key="cotis_declma_abo_ann"):
                    del st.session_state['cotis_declma_id']
                    st.rerun()
        else:
            del st.session_state['cotis_declma_id']
    if _decls_ma:
        st.markdown(f"#### 🕊️ Déclarations — mensuelle & abonnement "
                    f"({len(_decls_ma):02d})")
        for _d_ma in _decls_ma:
            _cote_d = ("🧮 Mensuelle (" + _lbl_mois_v(_d_ma[5]) + ")"
                       if _d_ma[3] == "mensuelle"
                       else "📅 " + ("Abonnement"
                                     if _d_ma[3] == "abonnement"
                                     else _d_ma[3]))
            _lcol_d, _xcol_d = st.columns([7, 1])
            with _lcol_d:
                st.warning(f"🕊️ {_d_ma[9]} {_d_ma[10]} ({_d_ma[11] or '—'}) "
                           f"déclare avoir versé — {_cote_d} · "
                           f"{_fr(_d_ma[4])} FCFA · "
                           f"{_modes_lbls.get(_d_ma[7] or '', _d_ma[7] or '—')}"
                           f" · {cotis_destination_label(_d_ma[8]) or '—'}")
            with _xcol_d:
                _bx_d1, _bx_d2 = st.columns(2)
                with _bx_d1:
                    if st.button("✅", key=f"cotis_declma_go_{_d_ma[0]}",
                                 help="Confirmer cette déclaration — le "
                                      "formulaire arrive prérempli avec le "
                                      "mode et le « Reçu par » du membre."):
                        st.session_state['cotis_declma_id'] = _d_ma[0]
                        st.rerun()
                with _bx_d2:
                    if st.button("✖", key=f"cotis_declma_ref_{_d_ma[0]}",
                                 help="Refuser cette déclaration (avec "
                                      "confirmation) — le dû reprend son "
                                      "« ⏳ à régler » paisible."):
                        st.session_state['cotis_declma_refus_id'] = _d_ma[0]
                        st.rerun()

    # LES VERSEMENTS EN ATTENTE de toute l'équipe (v7.16.5 — la Note) :
    # les DÉCLARATIONS DU MEMBRE d'abord (il a touché « Régler » dans son
    # état : la trésorerie vérifie et confirme, ou refuse), puis les
    # lignes « ⏳ à régler » classiques. v7.16.6 — LE ROUTAGE DES MAISONS :
    # une déclaration qui porte le « Reçu par » de la paroisse ou du
    # diocèse se confirme CHEZ ELLE — ici, elle s'affiche pour information
    # seule, sans geste (le registre ne dit réglé que par la maison qui
    # porte le versement). Les « à choix » éteintes (minuit après leur
    # échéance passé) ne sont plus attendues : elles quittent la liste
    # seules — elles dorment au registre de l'onglet cotisations.
    _attente_brute = c.execute(f"""SELECT d.id, d.montant, d.type_cotisation,
                                   d.date_versement, d.precision, d.enregistre_par,
                                   m.nom, m.prenom, m.matloc,
                                   d.declare_le, d.declare_mode, d.declare_dest,
                                   d.autorisation_etat, d.autorisation2_etat,
                                   COALESCE(d.montant_verse, 0),
                                   d.declare_montant
                            FROM cotisations_diverses d
                            JOIN membres m ON d.membre_id=m.id
                            WHERE m.equipe_id=? AND m.statut='actif'
                                  AND d.annee_debut=? AND d.regle_le IS NULL
                                  AND {COTIS_DIV_CHOIX_VIVANT_SQL}
                            ORDER BY (d.declare_le IS NOT NULL) DESC,
                                     d.declare_le DESC,
                                     d.date_versement DESC, m.nom, m.prenom""",
                         (eid, annee)).fetchall()
    _attente, _attente_ailleurs = [], []
    for _a in _attente_brute:
        if _a[9] and (str(_a[11] or "").strip().lower()
                      in ("paroisse", "diocese")):
            # v7.18.0 → v7.19.0 — L'AUTORISATION EN GESTE BLOQUANT : une
            # déclaration à la trésorerie de la PAROISSE ou du DIOCÈSE
            # encore en attente de l'accord de l'ÉQUIPE (la première porte
            # de la chaîne) quitte le bloc d'information — elle campe dans
            # le bloc « ✋ Autorisations demandées » du-dessous, où le
            # responsable l'accorde. Les autres (accordées, deuxième porte
            # armée, d'antan) restent là pour information.
            _etat_ail = (str(_a[12] or "").strip().lower()
                         if len(_a) > 12 else "")
            if _etat_ail == "attente":
                continue
            _attente_ailleurs.append(_a)
        else:
            _attente.append(_a)
    _nb_decl_a = sum(1 for _a in _attente if _a[9]) + len(_decls_ma)
    _titre_att = (f"### ⏳ Versements en attente — {len(_attente):02d} ligne(s)"
                  + (f" · {_nb_decl_a:02d} déclaration(s) du membre 🕊️"
                     if _nb_decl_a else ""))
    st.markdown(_titre_att)
    # LE REFUS EN DEUX TEMPS : la déclaration choisie attend sa
    # confirmation — rien ne s'efface sans un deuxième geste.
    if st.session_state.get('cotis_decl_refus_id'):
        _l_ref = c.execute("""SELECT d.montant, d.type_cotisation,
                                     d.precision, m.nom, m.prenom
                              FROM cotisations_diverses d
                              JOIN membres m ON d.membre_id=m.id
                              WHERE d.id=?""",
                            (st.session_state['cotis_decl_refus_id'],)).fetchone()
        if _l_ref:
            st.warning(f"🕊️ Refuser la déclaration de {_l_ref[3]} {_l_ref[4]} "
                       f"({cotis_div_type_label(_l_ref[1]) or _l_ref[1]}"
                       + (f" — {_l_ref[2]}" if _l_ref[2] else "")
                       + f" · {_fr(_l_ref[0])} FCFA) ? La ligne reprend son "
                       "« ⏳ à régler » paisible — le membre peut déclarer "
                       "à nouveau.")
            _rc_r1, _rc_r2 = st.columns(2)
            with _rc_r1:
                if st.button("✔️ Oui, refuser cette déclaration",
                             key="cotis_decl_refus_ok"):
                    cotis_div_declaration_annuler(
                        st.session_state['cotis_decl_refus_id'])
                    del st.session_state['cotis_decl_refus_id']
                    st.session_state['cotis_div_flash'] = (
                        "🕊️ Déclaration refusée — la ligne attend un nouveau "
                        "versement, le membre la voit « ⏳ à régler ».")
                    st.rerun()
            with _rc_r2:
                if st.button("✖ Annuler", key="cotis_decl_refus_non"):
                    del st.session_state['cotis_decl_refus_id']
                    st.rerun()
        else:
            del st.session_state['cotis_decl_refus_id']
    if not _attente and not st.session_state.get('cotis_regl_id'):
        st.success("🎉 Rien en attente — tous les versements du registre "
                   "sont notés. L'abonnement se note dans son onglet, avec "
                   "son reçu.")
    for _a in _attente:
        _d_a = safe_date(_a[3])
        _d_txt_a = _d_a.strftime("%d/%m/%Y") if _d_a else (_a[3] or "—")
        # v7.22.0 — LE RESTANT PARLE : la ligne partiellement versée dit
        # ce qui reste ; la déclaration porte son montant à elle.
        _verse_a = int(_a[14] or 0) if len(_a) > 14 else 0
        _restant_a = max(0, int(_a[1] or 0) - _verse_a)
        _decl_mont_a = ((int(_a[15]) if _a[15] is not None else int(_a[1] or 0))
                        if len(_a) > 15 else int(_a[1] or 0))
        _seg_verse_a = (f" · déjà versé {_fr(_verse_a)} · restant "
                        f"{_fr(_restant_a)} FCFA"
                        if _verse_a > 0 else "")
        _lcol_a, _xcol_a = st.columns([7, 1])
        with _lcol_a:
            if _a[9]:
                # v7.16.5 — LA DÉCLARATION EN TÊTE (ambre) : le membre dit
                # son mode et son « Reçu par » ; la trésorerie confirme au
                # même geste que d'habitude — le formulaire arrive
                # prérempli — ou refuse en deux temps.
                # v7.22.0 — le montant déclaré se dit (le versement
                # partiel de la maison).
                st.warning(f"🕊️ {_a[6]} {_a[7]} ({_a[8] or '—'}) déclare "
                           "avoir versé — "
                           f"{cotis_div_type_label(_a[2]) or _a[2]}"
                           + (f" — {_a[4]}" if _a[4] else "")
                           + f" · {_fr(_decl_mont_a)} FCFA du {_d_txt_a} · "
                           f"{_modes_lbls.get(_a[10] or '', _a[10] or '—')} · "
                           f"{cotis_destination_label(_a[11]) or '—'}"
                           + (f" (sur {_fr(_a[1] or 0)})"
                              if _decl_mont_a < int(_a[1] or 0) else "")
                           + _seg_verse_a)
            else:
                st.success(f"⏳ à régler — {_a[6]} {_a[7]} ({_a[8] or '—'}) · "
                           f"{cotis_div_type_label(_a[2]) or _a[2]}"
                           + (f" — {_a[4]}" if _a[4] else "")
                           + f" · {_fr(_restant_a)} FCFA du {_d_txt_a}"
                           + _seg_verse_a
                           + (f" · noté par {_a[5]}" if _a[5] else ""))
        with _xcol_a:
            _bcol1, _bcol2 = st.columns(2)
            with _bcol1:
                if st.button("✅ Régler", key=f"cotis_regl_{_a[0]}",
                             help="Le versement est reçu : pose le mode de "
                                  "paiement, le « Reçu par », et la ligne "
                                  "passe réglée — si le membre a déclaré, "
                                  "le formulaire arrive prérempli."):
                    st.session_state['cotis_regl_id'] = _a[0]
                    st.rerun()
            with _bcol2:
                if _a[9] and st.button("✖", key=f"cotis_decl_ref_{_a[0]}",
                                       help="Refuser cette déclaration (avec "
                                            "confirmation) — la ligne reprend "
                                            "son « ⏳ à régler »."):
                    st.session_state['cotis_decl_refus_id'] = _a[0]
                    st.rerun()

    # v7.18.0 → v7.19.0 — LES AUTORISATIONS DEMANDÉES (l'autorisation en
    # geste bloquant — la chaîne des additifs) : un équipier qui déclare un
    # versement à la trésorerie de la PAROISSE attend l'accord de son
    # responsable d'équipe (règle 1) ; celui qui déclare à la trésorerie du
    # DIOCÈSE attend SON ✋ d'abord (règle 2, première porte) — le ✋ arme
    # ensuite la porte du responsable paroissial, et la caisse du diocèse
    # ne voit la déclaration qu'après les deux accords. Tant qu'il n'est
    # pas posé, la caisse suivante ne voit RIEN (le blocage est réel, pas
    # une affiche). Les lignes du registre d'abord, puis la mensuelle et
    # l'abonnement déclarés. L'accord se donne en deux temps ; le refus
    # rend le dû au « ⏳ à régler » du membre. Le trésorier lit le bloc
    # sans geste : l'autorisation appartient au responsable de l'équipe.
    _auths_lignes = cotis_div_autorisations_attente(
        "equipe", equipe_id=eid, annee_debut=annee)
    _auths_decls = cotis_declaration_autorisations_attente(
        "equipe", equipe_id=eid, annee_debut=annee)
    if _auths_lignes or _auths_decls:
        st.markdown(f"#### ✋ Autorisations demandées — "
                    f"{len(_auths_lignes) + len(_auths_decls):02d} demande(s)")
        st.caption("Un équipier déclare un versement à la trésorerie de la "
                   "paroisse ou du diocèse : tant que ton autorisation n'est "
                   "pas posée, la caisse suivante ne le voit pas. Vers le "
                   "diocèse, ton ✋ arme ensuite la porte du responsable de "
                   "ta paroisse — la caisse du diocèse ne verra la "
                   "déclaration qu'après les deux accords. L'accord se donne "
                   "en deux temps ; le refus rend le dû au « ⏳ à régler »."
                   + ("" if st.session_state.get('role') == 'equipe' else
                       " — le geste appartient au responsable de l'équipe."))
        # le refus en deux temps (ligne du registre) — rien ne s'efface
        # sans un deuxième geste
        if st.session_state.get('cotis_auth_refus_id'):
            _la_r = next((_x for _x in _auths_lignes
                          if _x[0] == st.session_state['cotis_auth_refus_id']),
                         None)
            if _la_r:
                st.warning(f"🕊️ Refuser l'autorisation pour {_la_r[6]} "
                           f"{_la_r[7]} ({_la_r[8] or '—'}) — "
                           f"{cotis_div_type_label(_la_r[2]) or _la_r[2]}"
                           + (f" — {_la_r[4]}" if _la_r[4] else "")
                           + f" · {_fr(_la_r[1])} FCFA déclarés à "
                             f"{cotis_destination_label(_la_r[11]) or '—'} ? "
                             "La déclaration s'efface et le dû reprend son "
                             "« ⏳ à régler » — le membre peut déclarer à "
                             "nouveau.")
                _ra1, _ra2 = st.columns(2)
                with _ra1:
                    if st.button("✔️ Oui, refuser l'autorisation",
                                 key="cotis_auth_refus_ok"):
                        cotis_div_autorisation_refuser(
                            st.session_state['cotis_auth_refus_id'])
                        del st.session_state['cotis_auth_refus_id']
                        st.session_state['cotis_div_flash'] = (
                            "🕊️ Autorisation refusée — la déclaration "
                            "s'est effacée, la ligne attend un nouveau "
                            "versement (« ⏳ à régler ») et la caisse de la "
                            "paroisse n'a jamais rien vu.")
                        st.rerun()
                with _ra2:
                    if st.button("✖ Annuler", key="cotis_auth_refus_non"):
                        del st.session_state['cotis_auth_refus_id']
                        st.rerun()
            else:
                del st.session_state['cotis_auth_refus_id']
        # l'accord en deux temps (ligne du registre)
        if st.session_state.get('cotis_auth_id'):
            _la_a = next((_x for _x in _auths_lignes
                          if _x[0] == st.session_state['cotis_auth_id']), None)
            if _la_a:
                _dest_la = (str(_la_a[11] or "").strip().lower()
                            if len(_la_a) > 11 else "")
                _suite_la = ("La déclaration remonte aussitôt au responsable "
                             "de ta paroisse : la caisse du diocèse ne la "
                             "verra qu'après son ✋ (la chaîne des additifs)."
                             if _dest_la == "diocese" else
                             "La déclaration parvient aussitôt à la caisse "
                             "de la paroisse, qui confirmera à son geste.")
                st.warning(f"🕊️ Accorder l'autorisation pour {_la_a[6]} "
                           f"{_la_a[7]} ({_la_a[8] or '—'}) — "
                           f"{cotis_div_type_label(_la_a[2]) or _la_a[2]}"
                           + (f" — {_la_a[4]}" if _la_a[4] else "")
                           + f" · {_fr(_la_a[1])} FCFA déclarés à "
                             f"{cotis_destination_label(_la_a[11]) or '—'} ? "
                           + _suite_la)
                _aa1, _aa2 = st.columns(2)
                with _aa1:
                    if st.button("✔️ Oui, autoriser ce versement",
                                 key="cotis_auth_ok"):
                        _dest_acc = (str(next((_x[11] for _x in _auths_lignes
                                               if _x[0] == st.session_state['cotis_auth_id']),
                                              "") or "").strip().lower())
                        cotis_div_autorisation_accorder(
                            st.session_state['cotis_auth_id'],
                            accorde_par=st.session_state.get('username'))
                        del st.session_state['cotis_auth_id']
                        st.session_state['cotis_div_flash'] = (
                            "✋ Autorisation accordée — la demande remonte "
                            "au responsable de la paroisse : la caisse du "
                            "diocèse confirmera après les deux accords."
                            if _dest_acc == "diocese" else
                            "✋ Autorisation accordée — la déclaration est "
                            "arrivée chez la caisse de la paroisse, qui la "
                            "confirmera dans « 💰 Versement ».")
                        st.rerun()
                with _aa2:
                    if st.button("✖ Annuler", key="cotis_auth_non"):
                        del st.session_state['cotis_auth_id']
                        st.rerun()
            else:
                del st.session_state['cotis_auth_id']
        for _x in _auths_lignes:
            _dx = safe_date(_x[3])
            _dx_txt = _dx.strftime("%d/%m/%Y") if _dx else (_x[3] or "—")
            _dlx = safe_date(str(_x[9])[:10] if _x[9] else None)
            _dlx_txt = (_dlx.strftime("%d/%m à %H:%M") if _dlx
                        else str(_x[9] or "—")[:16])
            _c1x, _c2x, _c3x = st.columns([5, 1, 1])
            with _c1x:
                st.info(f"🕊️ {_x[6]} {_x[7]} ({_x[8] or '—'}) déclare avoir "
                        "versé à "
                        f"{cotis_destination_label(_x[11]) or '—'} — "
                        f"{cotis_div_type_label(_x[2]) or _x[2]}"
                        + (f" — {_x[4]}" if _x[4] else "")
                        + f" · {_fr(_x[1])} FCFA du {_dx_txt} · "
                          f"{_modes_lbls.get(_x[10] or '', _x[10] or '—')} · "
                          f"déclaré le {_dlx_txt} — ⏳ ton autorisation "
                          "attend.")
            with _c2x:
                if st.button("✋", key=f"cotis_auth_{_x[0]}",
                             help="Accorder l'autorisation (avec "
                                  "confirmation) — la déclaration continue "
                                  "sa route chez la maison qui reçoit "
                                  "(vers le diocèse, l'accord de la paroisse "
                                  "suivra).",
                             disabled=(st.session_state.get('role')
                                       != 'equipe')):
                    st.session_state['cotis_auth_id'] = _x[0]
                    st.rerun()
            with _c3x:
                if st.button("✖", key=f"cotis_auth_ref_{_x[0]}",
                             help="Refuser l'autorisation (avec "
                                  "confirmation) — la déclaration s'efface "
                                  "et le dû reprend son « ⏳ à régler ».",
                             disabled=(st.session_state.get('role')
                                       != 'equipe')):
                    st.session_state['cotis_auth_refus_id'] = _x[0]
                    st.rerun()
        # les déclarations de la MENSUELLE / ABONNEMENT qui attendent
        # l'accord du responsable — le même deux temps
        if st.session_state.get('cotis_authd_refus_id'):
            _cd_r = next((_d for _d in _auths_decls
                          if _d[0] == st.session_state['cotis_authd_refus_id']),
                         None)
            if _cd_r:
                _cote_cd = ("🧮 Mensuelle (" + _lbl_mois_v(_cd_r[5]) + ")"
                            if _cd_r[3] == "mensuelle"
                            else "📅 " + ("Abonnement" if _cd_r[3] == "abonnement"
                                          else _cd_r[3]))
                st.warning(f"🕊️ Refuser l'autorisation pour {_cd_r[9]} "
                           f"{_cd_r[10]} ({_cd_r[12] or '—'}) — {_cote_cd} · "
                           f"{_fr(_cd_r[4])} FCFA déclarés à "
                           f"{cotis_destination_label(_cd_r[8]) or '—'} ? "
                           "La déclaration s'efface et le "
                           "dû reprend son « ⏳ à régler ».")
                _rd1, _rd2 = st.columns(2)
                with _rd1:
                    if st.button("✔️ Oui, refuser l'autorisation",
                                 key="cotis_authd_refus_ok"):
                        cotis_declaration_autorisation_refuser(
                            st.session_state['cotis_authd_refus_id'])
                        del st.session_state['cotis_authd_refus_id']
                        st.session_state['cotis_div_flash'] = (
                            "🕊️ Autorisation refusée — la déclaration de "
                            "la mensuelle/abonnement s'est effacée et la "
                            "caisse suivante n'a jamais rien vu.")
                        st.rerun()
                with _rd2:
                    if st.button("✖ Annuler", key="cotis_authd_refus_non"):
                        del st.session_state['cotis_authd_refus_id']
                        st.rerun()
            else:
                del st.session_state['cotis_authd_refus_id']
        if st.session_state.get('cotis_authd_id'):
            _cd_a = next((_d for _d in _auths_decls
                          if _d[0] == st.session_state['cotis_authd_id']), None)
            if _cd_a:
                _dest_cda = (str(_cd_a[8] or "").strip().lower()
                             if len(_cd_a) > 8 else "")
                _suite_cda = ("La déclaration remonte aussitôt au responsable "
                              "de ta paroisse : la caisse du diocèse ne la "
                              "verra qu'après son ✋."
                              if _dest_cda == "diocese" else
                              "La déclaration parvient aussitôt à la caisse "
                              "de la paroisse.")
                _cote_cda = ("🧮 Mensuelle (" + _lbl_mois_v(_cd_a[5]) + ")"
                             if _cd_a[3] == "mensuelle"
                             else "📅 " + ("Abonnement" if _cd_a[3] == "abonnement"
                                           else _cd_a[3]))
                st.warning(f"🕊️ Accorder l'autorisation pour {_cd_a[9]} "
                           f"{_cd_a[10]} ({_cd_a[12] or '—'}) — {_cote_cda} · "
                           f"{_fr(_cd_a[4])} FCFA déclarés à "
                           f"{cotis_destination_label(_cd_a[8]) or '—'} ? "
                           + _suite_cda)
                _ad1, _ad2 = st.columns(2)
                with _ad1:
                    if st.button("✔️ Oui, autoriser ce versement",
                                 key="cotis_authd_ok"):
                        _dest_accd = (str(_dest_cda or "").strip().lower())
                        cotis_declaration_autorisation_accorder(
                            st.session_state['cotis_authd_id'],
                            accorde_par=st.session_state.get('username'))
                        del st.session_state['cotis_authd_id']
                        st.session_state['cotis_div_flash'] = (
                            "✋ Autorisation accordée — la demande remonte "
                            "au responsable de la paroisse : la caisse du "
                            "diocèse confirmera après les deux accords."
                            if _dest_accd == "diocese" else
                            "✋ Autorisation accordée — la déclaration est "
                            "arrivée chez la caisse de la paroisse.")
                        st.rerun()
                with _ad2:
                    if st.button("✖ Annuler", key="cotis_authd_non"):
                        del st.session_state['cotis_authd_id']
                        st.rerun()
            else:
                del st.session_state['cotis_authd_id']
        for _d_au in _auths_decls:
            _cote_dau = ("🧮 Mensuelle (" + _lbl_mois_v(_d_au[5]) + ")"
                         if _d_au[3] == "mensuelle"
                         else "📅 " + ("Abonnement" if _d_au[3] == "abonnement"
                                       else _d_au[3]))
            _dcl_au = safe_date(str(_d_au[6])[:10] if _d_au[6] else None)
            _dcl_au_txt = (_dcl_au.strftime("%d/%m à %H:%M") if _dcl_au
                           else str(_d_au[6] or "—")[:16])
            _c1d, _c2d, _c3d = st.columns([5, 1, 1])
            with _c1d:
                st.info(f"🕊️ {_d_au[9]} {_d_au[10]} ({_d_au[12] or '—'}) "
                        f"déclare avoir versé — {_cote_dau} · "
                        f"{_fr(_d_au[4])} FCFA · "
                        f"{_modes_lbls.get(_d_au[7] or '', _d_au[7] or '—')} "
                        f"· déclaré le {_dcl_au_txt} — ⏳ ton autorisation "
                        "attend.")
            with _c2d:
                if st.button("✋", key=f"cotis_authd_{_d_au[0]}",
                             help="Accorder l'autorisation (avec "
                                  "confirmation) — la déclaration part "
                                  "à la caisse de la paroisse.",
                             disabled=(st.session_state.get('role')
                                       != 'equipe')):
                    st.session_state['cotis_authd_id'] = _d_au[0]
                    st.rerun()
            with _c3d:
                if st.button("✖", key=f"cotis_authd_ref_{_d_au[0]}",
                             help="Refuser l'autorisation (avec "
                                  "confirmation) — la déclaration s'efface "
                                  "et le dû reprend son « ⏳ à régler ».",
                             disabled=(st.session_state.get('role')
                                       != 'equipe')):
                    st.session_state['cotis_authd_refus_id'] = _d_au[0]
                    st.rerun()

    # v7.16.6 — LES DÉCLARATIONS ADRESSÉES AILLEURS (information seule) :
    # le membre a déclaré son versement à la trésorerie de la paroisse ou
    # du diocèse — la confirmation se fait CHEZ ELLE, dans sa maison « 💰
    # Versement » (le registre ne dit réglé que par la maison qui porte le
    # versement). Ici, la ligne campe en attente d'ailleurs, sans geste.
    # v7.18.0 → v7.19.0 — l'état de la chaîne le dit : l'attente de
    # l'ÉQUIPE campe dans le bloc ✋ au-dessus ; ici, la porte paroissiale
    # armée (⏳) ou la course autorisée (✋) se disent au mot juste.
    if _attente_ailleurs:
        st.markdown(f"#### 🕊️ Déclarées à une autre maison — "
                    f"{len(_attente_ailleurs):02d} ligne(s)")
        st.caption("Ces déclarations portent le « Reçu par » de la trésorerie "
                   "de la paroisse ou du diocèse : elles se confirment chez "
                   "elle — rien à noter ici. (Une déclaration encore en "
                   "attente de TON autorisation campe dans le bloc ✋ "
                   "au-dessus.)")
        for _a_ail in _attente_ailleurs:
            _d_ail = safe_date(_a_ail[3])
            _d_txt_ail = _d_ail.strftime("%d/%m/%Y") if _d_ail else (_a_ail[3] or "—")
            _etat_ail = (str(_a_ail[12] or "").strip().lower()
                         if len(_a_ail) > 12 else "")
            _etat2_ail = (str(_a_ail[13] or "").strip().lower()
                          if len(_a_ail) > 13 else "")
            _dest_ail2 = str(_a_ail[11] or "").strip().lower()
            _suite_ail = "— confirmation dans sa caisse."
            if (_dest_ail2 == "diocese" and _etat_ail == "accordee"
                    and _etat2_ail == "attente"):
                _suite_ail = ("— ⏳ l'autorisation du responsable paroissial "
                              "est attendue : la caisse du diocèse ne la "
                              "verra qu'après son ✋.")
            elif _etat_ail == "accordee":
                _suite_ail = "— ✋ autorisée, en course chez sa caisse."
            st.info(f"🕊️ {_a_ail[6]} {_a_ail[7]} ({_a_ail[8] or '—'}) déclare "
                    "avoir versé à "
                    f"{cotis_destination_label(_a_ail[11]) or '—'} — "
                    f"{cotis_div_type_label(_a_ail[2]) or _a_ail[2]}"
                    + (f" — {_a_ail[4]}" if _a_ail[4] else "")
                    + f" · {_fr(_a_ail[1])} FCFA du {_d_txt_ail} · "
                    f"{_modes_lbls.get(_a_ail[10] or '', _a_ail[10] or '—')} "
                    + _suite_ail)

    # v7.19.0 — LE VERSEMENT DÉCLARÉ PAR L'ÉQUIPE (l'additif règle 3) : le
    # TRÉSORIER pose la déclaration depuis SA maison (le mode, le montant,
    # la précision, le « Reçu par »). Vers la trésorerie de la PAROISSE, le
    # versement est direct (la note de la maison) ; vers la trésorerie du
    # DIOCÈSE, il attend le ✋ du responsable paroissial — la chaîne se
    # poursuit chez la paroisse, la caisse du diocèse confirme à son geste.
    # Le responsable lit le bloc sans geste : la déclaration appartient au
    # trésorier de l'équipe.
    st.markdown("#### 💼 Le versement de l'équipe")
    st.caption("L'équipe déclare son versement à sa trésorerie supérieure : "
               "direct chez la paroisse ; vers le diocèse, il attend d'abord "
               "le ✋ du responsable de la paroisse. La trésorerie qui reçoit "
               "confirme dans SA maison « 💰 Versement » — le registre ne "
               "dit réglé que par elle."
               + ("" if st.session_state.get('role') == 'tresorier' else
                  " — le geste appartient au trésorier de l'équipe."))
    _vers_eq = cotis_ve_equipe_attente(eid, annee_debut=annee)
    if _vers_eq:
        for _v_eq in _vers_eq:
            (_id_ve, _mont_ve, _prec_ve, _mode_ve, _dest_ve, _decl_ve,
             _decl_par_ve, _aut_ve, _aut_le_ve, _aut_par_ve,
             _regl_ve) = _v_eq
            _d_ve = safe_date(str(_decl_ve)[:10] if _decl_ve else None)
            _d_ve_txt = (_d_ve.strftime("%d/%m à %H:%M") if _d_ve
                         else str(_decl_ve or "—")[:16])
            _suite_ve = "— ⏳ confirmation attendue chez la caisse qui reçoit."
            if _aut_ve == "attente":
                _suite_ve = ("— ⏳ l'autorisation du responsable de ta "
                             "paroisse attend : la caisse du diocèse ne la "
                             "verra qu'après son ✋.")
            elif _aut_ve == "accordee":
                _suite_ve = "— ✋ autorisée, en course chez sa caisse."
            _lcol_ve, _xcol_ve = st.columns([7, 1])
            with _lcol_ve:
                st.warning(f"🕊️ L'équipe déclare avoir versé à "
                           f"{cotis_destination_label(_dest_ve) or _dest_ve}"
                           + (f" — {_prec_ve}" if _prec_ve else "")
                           + f" · {_fr(_mont_ve)} FCFA · "
                             f"{_modes_lbls.get(_mode_ve or '', _mode_ve or '—')} "
                             f"· déclaré le {_d_ve_txt} {_suite_ve}")
            with _xcol_ve:
                if st.button("✖", key=f"cotis_ve_del_{_id_ve}",
                             help="Retirer la déclaration (avec confirmation) "
                                  "— tant qu'elle n'est pas réglée.",
                             disabled=(st.session_state.get('role')
                                       != 'tresorier')):
                    st.session_state['cotis_ve_del_id'] = _id_ve
                    st.rerun()
        # le retrait en deux temps
        if st.session_state.get('cotis_ve_del_id'):
            _vd_r = next((_v for _v in _vers_eq
                          if _v[0] == st.session_state['cotis_ve_del_id']),
                         None)
            if _vd_r:
                st.warning(f"🕊️ Retirer la déclaration de l'équipe — "
                           f"{_fr(_vd_r[1])} FCFA vers "
                           f"{cotis_destination_label(_vd_r[4]) or '—'} ? "
                           "Elle s'efface et tu peux déclarer à nouveau.")
                _vd1, _vd2 = st.columns(2)
                with _vd1:
                    if st.button("✔️ Oui, retirer la déclaration",
                                 key="cotis_ve_del_ok"):
                        cotis_ve_annuler(
                            st.session_state['cotis_ve_del_id'])
                        del st.session_state['cotis_ve_del_id']
                        st.session_state['cotis_div_flash'] = (
                            "🕊️ Déclaration de l'équipe retirée — le registre "
                            "de la caisse ne change pas (rien n'était réglé).")
                        st.rerun()
                with _vd2:
                    if st.button("✖ Annuler", key="cotis_ve_del_non"):
                        del st.session_state['cotis_ve_del_id']
                        st.rerun()
            else:
                del st.session_state['cotis_ve_del_id']
    else:
        st.success("🕊️ Aucune déclaration de versement d'équipe en cours "
                   "— rien d'attente chez les trésoreries supérieures.")
    if st.session_state.get('role') == 'tresorier':
        with st.form("cotis_ve_pose_form"):
            _modes_ve_f = list(_modes_lbls.values())
            _dests_ve_f = ["⛪ Trésorerie de la paroisse",
                           "🏘️ Trésorerie du diocèse"]
            _map_ve_f = {"⛪ Trésorerie de la paroisse": "paroisse",
                         "🏘️ Trésorerie du diocèse": "diocese"}
            _mode_ve_f = st.selectbox("Mode de paiement", _modes_ve_f,
                                      key="cotis_ve_mode_f",
                                      help="Comment le versement de "
                                           "l'équipe est passé — espèces, "
                                           "Wave, Orange Money…")
            _dest_ve_f = st.selectbox(
                "Reçu par", _dests_ve_f, key="cotis_ve_dest_f",
                help="La note de la maison : ⛪ la trésorerie de la "
                     "paroisse (versement direct) ; 🏘️ la trésorerie du "
                     "diocèse (versement qui attend le ✋ du responsable "
                     "de la paroisse).")
            _ec_ve1, _ec_ve2 = st.columns(2)
            with _ec_ve1:
                _mont_ve_f = st.number_input("Montant (FCFA)", min_value=0,
                                             value=0, step=100,
                                             key="cotis_ve_mont_f")
            with _ec_ve2:
                _prec_ve_f = st.text_input(
                    "Précision — nomme le versement (facultatif)", max_chars=80,
                    key="cotis_ve_prec_f",
                    placeholder="ex. Contribution diocésaine, Fête…")
            if st.form_submit_button("📮 Déclarer le versement de l'équipe",
                                     key="cotis_ve_go_f",
                                     help="La déclaration part à la "
                                          "trésorerie choisie — elle "
                                          "confirme dans sa maison « 💰 "
                                          "Versement »."):
                if int(_mont_ve_f) <= 0:
                    st.warning("Pose d'abord le montant du versement.")
                else:
                    _dest_code_ve = _map_ve_f[_dest_ve_f]
                    _ok_ve, _aut_ve_r = cotis_ve_poser(
                        eid, annee, int(_mont_ve_f),
                        {v: k for k, v in _modes_lbls.items()}[_mode_ve_f],
                        _dest_code_ve,
                        precision=(_prec_ve_f or "").strip() or None,
                        declare_par=st.session_state.get('username'))
                    if _ok_ve:
                        if _aut_ve_r == "attente":
                            st.session_state['cotis_div_flash'] = (
                                "🕊️ Le versement de l'équipe est déclaré à "
                                "la caisse du diocèse — il attend d'abord "
                                "l'autorisation du responsable de ta "
                                "paroisse : une fois accordée, la caisse "
                                "du diocèse confirmera.")
                        else:
                            st.session_state['cotis_div_flash'] = (
                                "🕊️ Le versement de l'équipe est déclaré — "
                                "la caisse de la paroisse le confirmera "
                                "dans sa maison « 💰 Versement ».")
                    else:
                        st.session_state['cotis_div_flash'] = (
                            "La déclaration n'a pas pu être posée — réessaie.")
                    st.rerun()


def _section_registre_equipe(eid, annee, membres_eq):
    """v7.16.0 — LE REGISTRE DES COTISATIONS (section de la caisse
    « 💼 Ressources ») : les cotisations MENSUELLE,
    SPÉCIALE, ÉVÈNEMENTIELLE et EXTRAORDINAIRE — quatre CATÉGORIES que la
    responsable peut nommer d'une précision libre (« Cotisation des
    fêtes… ») — expédiées par la responsable d'équipe en UN SEUL GESTE,
    DANS UN SEUL FORM : plus aucune réactualisation à chaque champ
    (demande du diocèse) — la catégorie, le montant (le tarif réglé dans
    « 💼 Caisse du diocèse », 0 = libre, voyage dans le libellé de chaque
    catégorie), la date, le mode, la précision et les destinataires se
    remplissent tranquillement, et rien ne part qu'au « 📮 Expédier » —
    TOUTE l'équipe ou CERTAINS membres seulement. Une ligne par membre
    choisi, signée et datée, vue aussitôt par chacun dans « 💰 État de
    mes cotisations » (en face de « 👤 Mon profil »). Pas de reçu
    numéroté ici : le registre dit l'état, le reçu reste réservé à
    l'abonnement annuel. La mensuelle se lit aussi en GRILLE DES 12 MOIS
    de l'année pastorale (septembre → août), posée par la date du
    versement."""
    _mois_lbls = {1: "Janv.", 2: "Févr.", 3: "Mars", 4: "Avr.", 5: "Mai",
                  6: "Juin", 7: "Juil.", 8: "Août", 9: "Sept.", 10: "Oct.",
                  11: "Nov.", 12: "Déc."}
    _modes_lbls = {"especes": "💵 Espèces", "wave": "🌊 Wave",
                   "orange_money": "📱 Orange Money", "mtn_momo": "🟡 MTN MoMo",
                   "autre": "💳 Autre"}

    def _fr(_n):
        return f"{int(_n):,}".replace(",", " ")

    st.markdown("---")
    st.markdown("### 💰 Le registre des cotisations")
    st.caption("Mensuelle, spéciale, évènementielle, extraordinaire — quatre "
               "catégories : choisis la catégorie, tape le montant (il est "
               "proposé), nomme la cotisation si tu veux, coche ceux qui "
               "reçoivent (toute l'équipe ou certains) et expédie : chacun le "
               "voit aussitôt dans « 💰 État de mes cotisations », à régler "
               "en vert. Pas de reçu numéroté ici : le registre dit l'état — "
               "et dès que tu notes le versement (✅ Régler), la ligne passe "
               "réglée et la dette baisse d'autant.")

    # v7.15.4 — LE MOT DE L'EXPÉDITION : posé en session avant le rerun,
    # relu ici après — la responsable voit combien de membres ont reçu,
    # même une fois l'écran rafraîchi.
    if st.session_state.get('cotis_div_flash'):
        st.success(st.session_state['cotis_div_flash'])
        del st.session_state['cotis_div_flash']

    _reglages_div = cotis_div_parametres_lire()
    _tarif_mens = int(_reglages_div.get("cotis_div_montant_mensuelle", 0))
    # v7.16.5 — les « à choix » éteintes (minuit après leur échéance passé)
    # ne sont plus attendues : le « reste à régler » ne les compte plus.
    _rc1, _rc2, _rc3, _rc4 = st.columns(4)
    _totaux_eq = c.execute(f"""SELECT COUNT(*), COALESCE(SUM(montant), 0),
                                     COALESCE(SUM(CASE WHEN regle_le IS NULL
                                                       AND {COTIS_DIV_CHOIX_VIVANT_SQL}
                                                       THEN montant ELSE 0 END), 0)
                              FROM cotisations_diverses
                              WHERE membre_id IN (SELECT id FROM membres
                                                  WHERE equipe_id=? AND statut='actif')
                              AND annee_debut=?""", (eid, annee)).fetchone()
    # v7.16.5 — LES QUATRE LIGNES ÉCLAIRCIES (demande de la maison) : le
    # « Total du registre » et le « Reste à régler » se lisent ensemble —
    # l'un pèse tout ce qui a été expédié, l'autre ce qui reste à régler
    # parmi les poses ; et le tarif mensuel dit où il vit.
    _rc1.metric("🧾 Lignes notées", f"{int(_totaux_eq[0] or 0):02d}")
    _rc2.metric("💰 Total du registre", f"{_fr(_totaux_eq[1] or 0)} FCFA")
    _rc3.metric("⏳ Reste à régler", f"{_fr(_totaux_eq[2] or 0)} FCFA")
    _rc4.metric("🧮 Tarif mensuel posé en caisse",
                (f"{_fr(_tarif_mens)} FCFA — tarif réglé" if _tarif_mens > 0
                 else "libre — montant au choix"))
    st.caption("🧾 = les lignes expédiées à ton équipe cette année · "
               "💰 = ce qu'elles pèsent ensemble · ⏳ = ce qui reste à "
               "régler parmi elles — dès qu'un versement est noté (✅ "
               "Régler), il descend · 🧮 = le tarif mensuel réglé dans "
               "« 💼 Caisse du diocèse » ; « libre » = à toi de poser le "
               "montant de chaque mensuelle.")

    # LA CORRECTION EN DEUX TEMPS : le 🗑️ d'une ligne ouvre la
    # confirmation ci-dessous — rien ne quitte le registre sans un
    # deuxième geste posé en connaissance de cause.
    if st.session_state.get('cotis_div_del_id'):
        _l_del = c.execute("""SELECT d.montant, d.type_cotisation, d.date_versement,
                                     m.nom, m.prenom
                              FROM cotisations_diverses d
                              JOIN membres m ON d.membre_id=m.id
                              WHERE d.id=?""",
                            (st.session_state['cotis_div_del_id'],)).fetchone()
        if _l_del:
            st.warning(f"🗑️ Retirer la ligne « {_l_del[3]} {_l_del[4]} — "
                       f"{_fr(_l_del[0])} FCFA du {_l_del[2] or '?'} "
                       f"({cotis_div_type_label(_l_del[1]) or _l_del[1]}) » ?")
            _cc1, _cc2 = st.columns(2)
            with _cc1:
                if st.button("✔️ Oui, retirer cette ligne",
                             key="cotis_div_del_ok"):
                    cotis_div_supprimer(st.session_state['cotis_div_del_id'])
                    del st.session_state['cotis_div_del_id']
                    st.success("Ligne retirée du registre.")
                    st.rerun()
            with _cc2:
                if st.button("✖ Annuler", key="cotis_div_del_non"):
                    del st.session_state['cotis_div_del_id']
                    st.rerun()
        else:
            del st.session_state['cotis_div_del_id']

    # v7.16.0 — L'EXPÉDITION, EN UN SEUL FORM : plus aucune
    # réactualisation à chaque champ (demande du diocèse) — la catégorie,
    # le montant, la date, la précision et les destinataires se remplissent
    # tranquillement ; rien ne part qu'au « 📮 Expédier ».
    # v7.16.1 — LE MODE DE PAIEMENT A QUITTÉ LE FORMULAIRE (demande du
    # diocèse) : ce qui part du registre est une RELANCE — « il y a une
    # contribution de 3 000 FCFA pour l'Épiphanie » — qui s'affiche en vert
    # tant que le versement n'est pas noté. Le mode — et, depuis la Note
    # de la maison, le « Reçu par » — se posent au geste « ✅ Régler »,
    # dans l'onglet « 💰 Versement », quand le membre s'acquitte.
    _tarifs_aide = " · ".join(
        (f"{_lbl} {_fr(cotis_div_montant_suggere(_cd))} FCFA"
         if cotis_div_montant_suggere(_cd) > 0 else f"{_lbl} libre")
        for _cd, _lbl in COTIS_DIV_TYPES)
    _lbls_types = [
        (f"{_lbl} — {_fr(cotis_div_montant_suggere(_cd))} FCFA (tarif réglé)"
         if cotis_div_montant_suggere(_cd) > 0 else f"{_lbl} — saisie libre")
        for _cd, _lbl in COTIS_DIV_TYPES]
    _lbls_m = {f"{_m[1]} {_m[2]} ({_m[3] or '—'})": _m[0]
               for _m in (membres_eq or [])}
    with st.form("cotis_div_expedie"):
        _type_lbl = st.selectbox("Catégorie de cotisation", _lbls_types,
                                 key="cotis_div_type_exp")
        _idx_type = (_lbls_types.index(_type_lbl)
                     if _type_lbl in _lbls_types else 0)
        _code = COTIS_DIV_TYPES[_idx_type][0]
        _sug = cotis_div_montant_suggere(_code)
        _ec1, _ec2 = st.columns(2)
        with _ec1:
            _montant = st.number_input(
                "Montant (FCFA)", min_value=0, value=int(_sug), step=100,
                key="cotis_div_mont_exp",
                help=("Tarifs réglés dans « 💼 Caisse du diocèse » : "
                      + _tarifs_aide + " — le champ reste ajustable."))
        with _ec2:
            _dv = st.date_input("Date de la cotisation", value=date.today(),
                                key="cotis_div_date_exp",
                                help="La date de la fête, de l'échéance ou du "
                                     "versement — celle qui la situe dans "
                                     "l'année.")
        # v7.16.5 — LE TYPE D'EXPÉDITION (la Note de la maison, point 2) :
        # « obligatoire » s'affiche chez le membre jusqu'au règlement total
        # ; « à choix » s'affiche jusqu'à minuit APRÈS son échéance — le
        # jour de l'échéance et le lendemain entier — puis disparaît SEULE
        # de son état et des attentes (elle reste au registre d'ici). La
        # cotisation mensuelle comme l'abonnement suivent le mode
        # « obligatoire » ; le type ne se pose qu'ici, geste de trésorerie.
        _ee1, _ee2 = st.columns(2)
        with _ee1:
            _texp_lbl = st.radio(
                "Type d'expédition",
                [lbl for _c, lbl in COTIS_DIV_TYPES_EXP],
                index=0, horizontal=True, key="cotis_div_texp",
                help="Obligatoire : le membre la règle (elle reste visible "
                     "jusqu'au règlement). À choix : une contribution que "
                     "chacun peut prendre ou non — elle quitte son état "
                     "seule, à minuit le lendemain de son échéance.")
        with _ee2:
            _ech_exp = st.date_input(
                "Échéance (utile pour « 🕊️ À choix »)",
                value=date.today() + timedelta(days=30),
                key="cotis_div_ech_exp",
                help="Pour une « À choix » : le membre la voit jusqu'à "
                     "minuit le lendemain de cette date, puis elle "
                     "disparaît seule de son état et des attentes. Pour "
                     "une « Obligatoire », ce champ dort.")
        _precision = st.text_input(
            "Précision — nomme la cotisation (facultatif)",
            max_chars=80, key="cotis_div_precision",
            placeholder="ex. Cotisation des fêtes, Chapelet de l’unité…",
            help=("Les quatre catégories peuvent être précisées d'un mot à "
                  "toi — le membre relit ce nom dans son état."))
        _tous = st.checkbox(
            "👥 Toute l'équipe — chaque membre reçoit",
            key="cotis_div_tous",
            help="Une ligne par membre de l'équipe — chacun la voit "
                 "aussitôt dans « 💰 État de mes cotisations ».")
        _choisis = st.multiselect(
            "👥 Ceux qui reçoivent (laisse vide si « Toute l'équipe » est "
            "cochée)",
            options=list(_lbls_m.keys()),
            key="cotis_div_dest")
        if st.form_submit_button("📮 Expédier", key="cotis_div_exp_go",
                                 help="Une ligne à régler par membre choisi, "
                                      "signée à ton nom — chacun la voit "
                                      "aussitôt en vert dans son registre."):
            _ids_cibles = ([_m[0] for _m in (membres_eq or [])] if _tous
                           else [_lbls_m[_l] for _l in _choisis])
            if not _ids_cibles:
                st.warning("Choisis d'abord ceux qui reçoivent — toute "
                           "l'équipe, ou certains membres seulement.")
            else:
                # v7.16.5 — le type d'expédition voyage avec chaque ligne
                # (la Note) ; l'échéance ne compte que pour une « à choix ».
                _texp_code = {lbl: code
                              for code, lbl in COTIS_DIV_TYPES_EXP}[_texp_lbl]
                _ech_pos = (_ech_exp if _texp_code == "choix" else None)
                _nb = cotis_div_envoyer_groupe(
                    _ids_cibles, annee, _code, int(_montant),
                    date_versement=_dv,
                    enregistre_par=st.session_state.get('username'),
                    origine="caisse_equipe",
                    precision=(_precision or "").strip() or None,
                    type_expedition=_texp_code, echeance=_ech_pos)
                if _nb == -1:
                    # v7.16.5 — LE PAS DE DOUBLON (la Note, point 3) : une
                    # ligne identique vit déjà pour l'un des membres choisis
                    # et n'est pas éteinte — RIEN n'est parti.
                    st.warning("🕊️ Pas de doublon : une expédition "
                               "identique (même catégorie, même montant, "
                               "même date, même précision) est déjà au "
                               "registre d'au moins un des membres choisis "
                               "et n'est pas encore éteinte — rien n'a été "
                               "posé une seconde fois. Si tu veux la "
                               "reposer, retire d'abord la première (« 🗑️ "
                               "Retirer une expédition »).")
                elif _nb:
                    _plur = "s" if _nb > 1 else ""
                    _seg_texp = (" · 🕊️ à choix (jusqu'au "
                                 + _ech_pos.strftime("%d/%m/%Y") + ")"
                                 if _texp_code == "choix" else "")
                    st.session_state['cotis_div_flash'] = (
                        f"✅ {cotis_div_type_label(_code)} de {_fr(_montant)} "
                        f"FCFA du {_dv.strftime('%d/%m/%Y')}{_seg_texp} "
                        f"expédiée à {_nb} membre{_plur} — chacun la voit "
                        "aussitôt « ⏳ à régler » dans « 💰 État de mes "
                        "cotisations ». Dès que le versement arrive, touche "
                        "✅ Régler sur la ligne.")
                    st.rerun()
                else:
                    st.error("L'expédition n'a pas pu être posée — réessaie.")

    # v7.16.4 — RETIRER UNE EXPÉDITION D'UN SEUL GESTE (le mécanisme
    # adéquat demandé) : la ligne posée pour TOUTE l'équipe ne se retire
    # plus membre par membre — on choisit l'expédition dans la liste des
    # poses du registre, elle quitte le registre de tous les membres
    # concernés (confirmation en deux temps, comme la correction d'une
    # ligne ; le 🗑️ membre par membre reste là pour les retouches fines).
    _exps_eq = c.execute("""SELECT type_cotisation, montant, date_versement,
                                   precision, enregistre_par, cree_le,
                                   COUNT(*),
                                   SUM(CASE WHEN regle_le IS NOT NULL
                                            THEN 1 ELSE 0 END),
                                   type_expedition, echeance
                            FROM cotisations_diverses
                            WHERE membre_id IN (SELECT id FROM membres
                                                WHERE equipe_id=? AND statut='actif')
                            AND annee_debut=?
                            GROUP BY type_cotisation, montant, date_versement,
                                     precision, enregistre_par, cree_le,
                                     type_expedition, echeance
                            ORDER BY cree_le DESC""", (eid, annee)).fetchall()
    if _exps_eq:
        st.markdown("#### 🗑️ Retirer une expédition")
        st.caption("La ligne expédiée à plusieurs membres se retire d'un seul "
                   "geste — plus besoin de la retirer membre par membre. "
                   "Le 🗑️ sur une ligne, lui, ne retire que cette ligne-là.")
        _lbls_exp = []
        for _e in _exps_eq:
            _d_e = safe_date(_e[2])
            _d_txt_e = _d_e.strftime("%d/%m/%Y") if _d_e else (_e[2] or "—")
            # v7.16.5 — le type d'expédition voyage dans le libellé (la Note)
            _seg_texp_e = ""
            if str(_e[8] or "").strip().lower() == "choix":
                _ech_e = safe_date(_e[9])
                _seg_texp_e = (" · 🕊️ À choix (échéance le "
                               + (_ech_e.strftime("%d/%m/%Y") if _ech_e
                                  else str(_e[9] or "?")) + ")")
            _lbls_exp.append(
                f"{cotis_div_type_label(_e[0]) or _e[0]}"
                + (f" — {_e[3]}" if _e[3] else "")
                + f" · {_fr(_e[1])} FCFA du {_d_txt_e}"
                + _seg_texp_e
                + f" · {int(_e[6]):02d} ligne(s) ({int(_e[7] or 0):02d} réglée(s))"
                + (f" · par {_e[4]}" if _e[4] else ""))
        _sel_exp = st.selectbox("L'expédition à retirer", _lbls_exp,
                                key="cotis_div_batch_sel")
        if st.button("🗑️ Retirer cette expédition", key="cotis_div_batch_go",
                     help="Ouvre la confirmation — rien ne quitte le registre "
                          "sans un deuxième geste."):
            st.session_state['cotis_div_batch'] = _exps_eq[_lbls_exp.index(_sel_exp)]
            st.rerun()
    if st.session_state.get('cotis_div_batch'):
        _b = st.session_state['cotis_div_batch']
        _d_b = safe_date(_b[2])
        _d_txt_b = _d_b.strftime("%d/%m/%Y") if _d_b else (_b[2] or "—")
        st.warning(f"🗑️ Retirer « {cotis_div_type_label(_b[0]) or _b[0]}"
                   + (f" — {_b[3]}" if _b[3] else "")
                   + f" · {_fr(_b[1])} FCFA du {_d_txt_b} » pour les "
                   f"{int(_b[6])} membre(s) concerné(s) — dont "
                   f"{int(_b[7] or 0)} versement(s) déjà réglé(s) ?")
        _bb1, _bb2 = st.columns(2)
        with _bb1:
            if st.button("✔️ Oui, tout retirer", key="cotis_div_batch_ok"):
                _n_b = cotis_div_supprimer_groupe(
                    eid, annee, _b[0], int(_b[1]), _b[2], precision=_b[3],
                    enregistre_par=_b[4], cree_le=_b[5],
                    type_expedition=_b[8], echeance=_b[9])
                del st.session_state['cotis_div_batch']
                if _n_b:
                    st.session_state['cotis_div_flash'] = (
                        f"🗑️ L'expédition a quitté le registre de {_n_b} "
                        "membre(s) — tous les concernés la voient partir.")
                else:
                    st.session_state['cotis_div_flash'] = (
                        "Rien à retirer — l'expédition n'était déjà plus là.")
                st.rerun()
        with _bb2:
            if st.button("✖ Annuler", key="cotis_div_batch_non"):
                del st.session_state['cotis_div_batch']
                st.rerun()

    for m in (membres_eq or []):
        _etat_m = cotis_div_etat(m[0], annee)
        _nb_l = len(_etat_m["lignes"])
        _total_m = int(_etat_m["total"])
        with st.expander(f"{m[1]} {m[2]} ({m[3] or '—'}) — "
                         f"{_nb_l:02d} ligne(s) · {_fr(_total_m)} FCFA"):
            if _nb_l:
                for _l in _etat_m["lignes"]:
                    _lcol, _xcol = st.columns([7, 1])
                    with _lcol:
                        _d_l = safe_date(_l[3])
                        _d_txt = _d_l.strftime("%d/%m/%Y") if _d_l else (_l[3] or "—")
                        _prec = str(_l[7] or "").strip() if len(_l) > 7 else ""
                        _a_regler = not (_l[8] if len(_l) > 8 else False)
                        # v7.16.5 — LE TYPE D'EXPÉDITION DIT SON NOM (la Note) :
                        # une « à choix » porte son échéance — elle quitte
                        # l'état du membre à minuit le lendemain de sa date.
                        _seg_texp_l = ""
                        if (len(_l) > 10 and str(_l[10] or "").strip().lower()
                                == "choix"):
                            _ech_l = safe_date(_l[11] if len(_l) > 11 else None)
                            _seg_texp_l = (" · 🕊️ À choix (échéance le "
                                           + (_ech_l.strftime("%d/%m/%Y")
                                              if _ech_l
                                              else str(_l[11] or "?")) + ")")
                        if _a_regler:
                            # v7.16.1 — LA RELANCE EN VERT tant que le
                            # versement n'est pas noté (demande du diocèse).
                            st.success(f"⏳ à régler — {_d_txt} · "
                                       f"{cotis_div_type_label(_l[1]) or _l[1]}"
                                       + (f" — {_prec}" if _prec else "")
                                       + _seg_texp_l
                                       + f" · {_fr(_l[2])} FCFA"
                                       + (f" · noté par {_l[5]}" if _l[5] else ""))
                            if st.button("✅ Régler", key=f"cotis_regl_{_l[0]}",
                                         help="Le versement est reçu : pose le "
                                              "mode de paiement, le « Reçu "
                                              "par », et la ligne passe "
                                              "réglée (onglet Versement)."):
                                st.session_state['cotis_regl_id'] = _l[0]
                                st.rerun()
                        else:
                            _dest_l = (cotis_destination_label(_l[9])
                                       if len(_l) > 9 else None)
                            st.info(f"{_d_txt} · {cotis_div_type_label(_l[1]) or _l[1]}"
                                    + (f" — {_prec}" if _prec else "")
                                    + _seg_texp_l
                                    + f" · {_fr(_l[2])} FCFA · "
                                    f"{_modes_lbls.get(_l[4] or '', _l[4] or '—')}"
                                    + (f" · {_dest_l}" if _dest_l else "")
                                    + " ✅"
                                    + (f" · noté par {_l[5]}" if _l[5] else ""))
                    with _xcol:
                        if st.button("🗑️", key=f"cotis_div_del_{_l[0]}",
                                     help="Retirer cette ligne (avec confirmation)"):
                            st.session_state['cotis_div_del_id'] = _l[0]
                            st.rerun()
            else:
                st.caption("Rien de noté pour l'instant — le premier versement ouvrira le registre.")

            # LA GRILLE DES 12 MOIS (mensuelle) : chaque mois de l'année
            # pastorale, de septembre à août, avec le total versé ce mois.
            st.markdown("**🧮 Mensuelle — l'année mois par mois**")
            _grille = st.columns(6)
            for _i, _mois in enumerate((9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8)):
                _val = int(_etat_m["mois"].get(_mois, 0))
                with _grille[_i % 6]:
                    st.markdown(
                        '<div style="border:1px solid {} ; border-radius:9px;'
                        ' padding:4px 6px; margin:2px 0; font-size:0.78rem;'
                        ' text-align:center; background:{};">{}<br><b>{}</b></div>'.format(
                            "#66bb6a" if _val > 0 else "#b0a8c8",
                            "#e8f5e9" if _val > 0 else "#f5f2fa",
                            _mois_lbls[_mois],
                            (_fr(_val) + " FCFA") if _val > 0 else "—"),
                        unsafe_allow_html=True)

            # v7.15.4 — la saisie membre par membre a quitté les
            # expanders : l'expédition au-dessus note pour tout le monde
            # d'un seul geste ; ici, le membre relit ses lignes.
