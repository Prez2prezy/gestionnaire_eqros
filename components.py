import streamlit as st
import os
import re
import pandas as pd
import io
import html
import urllib.parse
from datetime import date, timedelta
from database import (c, commit_and_sync, enregistrer_chaine_seance,
                      derniere_chaine_seance, historique_chaines_seance,
                      _assurer_dizaines_journal,
                      # v7.15.0 — la relance mue en onglet (lecture seule)
                      cotis_relances_lignes, cotis_parametres_lire,
                      # v7.18.2 — le panneau bleu de maintenance
                      maintenance_site_lire, maintenance_site_definir,
                      intentions_reserve_du_numero,
                      ajouter_intention_reserve, remplacer_intention_reserve,
                      reserve_lignes,
                      # v7.12.0 — la liste des dizaines en attente (membres
                      # ET visiteurs dénombrés) + les rondes du jour
                      dizaines_du_jour_attente, dizaines_ronde_derniere,
                      dizaines_ronde_equipe_derniere,
                      HEURES_RONDES,
                      feuillet_questions_lister, feuillet_questionnaire_existe,
                      feuillet_question_ajouter, feuillet_question_modifier,
                      feuillet_question_supprimer, feuillet_question_deplacer,
                      feuillet_questions_detecter, feuillet_reponses_resume,
                      # v7.10.2 — le questionnaire SOUMIS au diocèse
                      feuillet_questionnaire_soumission,
                      feuillet_questionnaire_soumettre,
                      TYPES_REPONSE)
import qrcode
from io import BytesIO
from services import (safe_date, envoyer_notification_telegram, lien_whatsapp,
                      verifier_abonnement, periode_affichage, get_periode_pastorale,
                      est_cloture, cloturer_periode, TYPES_EVENEMENTS,
                      URL_ESPACE_SPIRITUEL, sauvegarder_illustration, supprimer_photo,
                      sauvegarder_video, sauvegarder_pdf, afficher_messages_flash)
from mysteres import get_theme_actif, get_sous_theme_du_mois, get_lien_mystere


def widget_type_abonnement(prefix, m_id, annee):
    type_abo = st.radio("Type", ["📝 Abonnement", "🔄 Réabonnement"], key=f"type_{prefix}_{m_id}_{annee}", horizontal=True)
    montant = st.number_input("Montant (FCFA)", min_value=0, value=5000, step=500, key=f"mont_{prefix}_{m_id}_{annee}")
    return ("abonnement" if "Abonnement" in type_abo else "reabonnement"), montant

def _qrcode_st(url, taille_px=260):
    """Génère et affiche un QR code scannable (image locale, aucun service tiers)."""
    qr = qrcode.QRCode(box_size=8, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    st.image(buffer.getvalue(), width=taille_px)


def _qrcode_png_bytes(url):
    """Retourne les octets PNG d'un QR code (pour téléchargement sur affiche)."""
    qr = qrcode.QRCode(box_size=8, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def gerer_qr_paroissiaux():
    """🔳 QR paroissiaux (diocèse) : chaque paroisse reçoit un QR SIGNÉ vers
    l'Espace communautaire (?espace=1&p=ID). L'app enregistre l'ORIGINE
    paroissiale de chaque visite — fidèle anonyme, aucune donnée personnelle
    (conforme aux mentions légales)."""
    st.markdown('<h3 style="color:#1A237E;">🔳 QR paroissiaux (traçabilité missionnaire)</h3>', unsafe_allow_html=True)
    st.caption("Chaque QR mène au même Espace communautaire, mais SIGNÉ : l'app sait "
               "quelle paroisse a émis l'affiche et compte les visites d'origine. "
               "Imprimez le QR de chaque paroisse sur SES affiches, missions et annonces.")

    paroisses = c.execute("SELECT id, nom, commune, ville FROM paroisses ORDER BY nom").fetchall()
    if not paroisses:
        st.info("Aucune paroisse enregistrée.")
        return

    options = [f"{p[1]} ({p[2] or '—'} – {p[3] or '—'})" for p in paroisses]
    if st.session_state.get("qr_par_sel") not in options:
        st.session_state.pop("qr_par_sel", None)
    choix = st.selectbox("Paroisse", options, key="qr_par_sel")
    p = paroisses[options.index(choix)]

    url_signee = f"{URL_ESPACE_SPIRITUEL}/?espace=1&p={p[0]}"
    st.code(url_signee)

    c_qr, c_info = st.columns([1, 2])
    with c_qr:
        png = _qrcode_png_bytes(url_signee)
        st.image(png, width=220)
    with c_info:
        st.download_button("📥 Télécharger le QR (PNG pour affiche)", data=png,
                           file_name=f"qr_paroisse_{p[0]}.png", key=f"qr_dl_{p[0]}",
                           width="stretch")
        message = (f"Frères et sœurs, voici l'Espace de Prière et Méditation "
                   f"de la paroisse {p[1]} (Diocèse de Grand-Bassam) :\n{url_signee}\n\n"
                   f"Bon temps de ressourcement ! 🙏")
        wa = f"https://wa.me/?text={urllib.parse.quote(message, safe=':/?=')}"
        st.markdown(f'<a href="{wa}" target="_blank" class="whatsapp-link">📱 Partager sur WhatsApp</a>', unsafe_allow_html=True)
        st.caption("💡 Ce QR se décline sur toutes les affiches de la paroisse. Les visites "
                   "scannées apparaissent dans les statistiques diocésaines (origine "
                   "paroissiale, fidèles anonymes).")


def afficher_stats_qr_paroissiaux():
    """📈 Visites par origine paroissiale (QR signés — 30 derniers jours)."""
    st.markdown("### 📈 Visites par origine paroissiale (30 jours)")
    try:
        lignes = c.execute("""SELECT pa.nom, COUNT(*) FROM visites_paroisse vp
                              JOIN paroisses pa ON vp.paroisse_id = pa.id
                              WHERE vp.date_visite >= ?
                              GROUP BY vp.paroisse_id ORDER BY COUNT(*) DESC""",
                           ((date.today() - timedelta(days=30)).isoformat(),)).fetchall()
    except Exception:
        st.caption("Aucune visite signée enregistrée pour l'instant.")
        return
    if not lignes:
        st.caption("Aucune visite signée enregistrée pour l'instant.")
        return
    total = sum(l[1] for l in lignes)
    st.write(f"**{total} visite(s) signée(s)** ces 30 derniers jours :")
    for nom, nb in lignes:
        st.write(f"• **{nom}** : {nb}")
    st.bar_chart(pd.DataFrame(lignes, columns=["Paroisse", "Visites"]).set_index("Paroisse"))

def ajouter_evenement_agenda(equipe_id=None, paroisse_id=None, diocese_id=None, auteur_nom="Système"):
    st.markdown('<h3 style="color:#1A237E;">📅 Vos évènements à venir</h3>', unsafe_allow_html=True)
    prefix = f"ag_{equipe_id}_{paroisse_id}_{diocese_id}"

    # Nettoyage DIFFÉRÉ (un del immédiat sur un widget instancié dans le même
    # run lèverait une StreamlitAPIException)
    cles_nettoyage = st.session_state.pop("nettoyage_agenda", None)
    if cles_nettoyage:
        for cle in cles_nettoyage:
            st.session_state.pop(cle, None)

    with st.expander("➕ Ajouter / Enregistrer un évènement à l'agenda"):
        with st.form(f"ajout_agenda_{prefix}"):
            c1, c2 = st.columns(2)
            with c1:
                date_ag = st.date_input("📅 Date", value=date.today() + timedelta(days=7), key=f"d_ag_{prefix}")
            with c2:
                type_ag = st.selectbox("⛪ Type", TYPES_EVENEMENTS, key=f"t_ag_{prefix}")

            lieu_ag = st.text_input("📍 Lieu", key=f"l_ag_{prefix}")
            desc_ag = st.text_area("📝 Description", key=f"desc_ag_{prefix}")
            affiche = st.file_uploader("🖼️ Affiche de l'évènement (optionnel — visible dans l'Espace de Prière)",
                                       type=["jpg", "jpeg", "png", "webp"], key=f"affiche_{prefix}")
            # v7.6.3 — COHABITATION : saisie d'un LIEN d'affiche (imgbb…) en
            # complément de l'upload. Le lien, s'il est fourni, est prioritaire.
            lien_affiche_ag = st.text_input("🔗 …ou collez un LIEN d'affiche (imgbb, etc.)",
                                            key=f"lien_aff_{prefix}",
                                            placeholder="https://i.ibb.co/...")

            equipes_invitees_ids = []
            faire_suivre_check = False

            if paroisse_id and not equipe_id and not diocese_id:
                st.markdown("**👥 Sélectionnez les équipes concernées :**")
                equipes_paroisse = c.execute("SELECT id, nom_equipe FROM equipes WHERE paroisse_id=?", (paroisse_id,)).fetchall()
                if equipes_paroisse:
                    options_equipes = ["🤝 Toutes les équipes"] + [e[1] for e in equipes_paroisse]
                    eq_dict = {"🤝 Toutes les équipes": "ALL", **{e[1]: e[0] for e in equipes_paroisse}}
                    cle_selection = f"sel_eq_par_{prefix}"
                    if type_ag == "Prière commune" and cle_selection not in st.session_state:
                        st.session_state[cle_selection] = ["🤝 Toutes les équipes"]
                    equipes_selectionnees = st.multiselect("Équipes", options_equipes, key=cle_selection)
                    if "🤝 Toutes les équipes" in equipes_selectionnees:
                        equipes_invitees_ids = [e[0] for e in equipes_paroisse]
                    else:
                        equipes_invitees_ids = [eq_dict[nom] for nom in equipes_selectionnees]
                else:
                    st.warning("Aucune équipe créée dans cette paroisse.")

            elif equipe_id and not paroisse_id and not diocese_id:
                eq_info = c.execute("SELECT nom_equipe, paroisse_id FROM equipes WHERE id=?", (equipe_id,)).fetchone()
                if eq_info:
                    autres_equipes = c.execute("SELECT id, nom_equipe FROM equipes WHERE paroisse_id=? AND id != ?", (eq_info[1], equipe_id)).fetchall()
                    if autres_equipes:
                        st.markdown("**🔗 Co-organiser avec une autre équipe ? (Optionnel)**")
                        eq_dict_autres = {f"{e[1]}": e[0] for e in autres_equipes}
                        eq_conjointe = st.multiselect("Autre équipe", list(eq_dict_autres.keys()), key=f"sel_eq_conj_{prefix}")
                        equipes_invitees_ids = [eq_dict_autres[nom] for nom in eq_conjointe]
                    faire_suivre_check = st.checkbox("📤 Demander à la Paroisse de faire suivre au Diocèse", value=False, key=f"faire_suivre_{prefix}")

            if st.form_submit_button("📅 Enregistrer", width="stretch"):
                # COHABITATION : lien imgbb prioritaire, sinon upload Cloudinary
                url_affiche = None
                _lien = (lien_affiche_ag or "").strip()
                if _lien:
                    if _lien.startswith("http"):
                        url_affiche = _lien
                    else:
                        st.session_state["flash_warning"] = "Lien d'affiche ignoré : il doit commencer par https://"
                if not url_affiche and affiche:
                    url_affiche = sauvegarder_illustration(affiche)

                c.execute('''INSERT INTO evenements (equipe_id, paroisse_id, diocese_id, date_evenement, type_evenement, lieu, auteur_nom, affiche_url)
                             VALUES (?,?,?,?,?,?,?,?)''',
                          (equipe_id, paroisse_id, diocese_id, date_ag.isoformat(), type_ag, lieu_ag, auteur_nom, url_affiche))
                new_event_id = c.lastrowid

                if equipe_id:
                    c.execute("INSERT OR IGNORE INTO evenement_equipes (evenement_id, equipe_id) VALUES (?, ?)", (new_event_id, equipe_id))
                for eid_inv in equipes_invitees_ids:
                    c.execute("INSERT OR IGNORE INTO evenement_equipes (evenement_id, equipe_id) VALUES (?, ?)", (new_event_id, eid_inv))

                faire_suivre = 1 if (equipe_id and not paroisse_id and faire_suivre_check) else 0
                c.execute('''INSERT INTO agenda (equipe_id, paroisse_id, diocese_id, date_event, type_event, lieu, description, auteur_nom, a_faire_suivre, evenement_id)
                             VALUES (?,?,?,?,?,?,?,?,?,?)''',
                          (equipe_id, paroisse_id, diocese_id, date_ag.isoformat(), type_ag, lieu_ag, desc_ag, auteur_nom, faire_suivre, new_event_id))
                commit_and_sync()

                source = "Diocèse"
                if equipe_id:
                    eq_res = c.execute("SELECT nom_equipe FROM equipes WHERE id=?", (equipe_id,)).fetchone()
                    source = eq_res[0] if eq_res and eq_res[0] else "Équipe"
                elif paroisse_id:
                    par_res = c.execute('SELECT nom FROM paroisses WHERE id=?', (paroisse_id,)).fetchone()
                    source = f"Paroisse {par_res[0]}" if par_res and par_res[0] else "Paroisse"

                nb_invites = f" ({len(equipes_invitees_ids)} équipe(s) invitée(s))" if equipes_invitees_ids else ""
                envoyer_notification_telegram(
                    f"📅 <b>Nouvel évènement !</b>\n🏢 {html.escape(source)}{nb_invites}\n⛪ {html.escape(type_ag)}\n"
                    f"🗓 {date_ag.strftime('%d/%m/%Y')}\n📍 {html.escape(lieu_ag or '')}\n👤 {html.escape(auteur_nom)}")

                st.session_state["nettoyage_agenda"] = [f"l_ag_{prefix}", f"desc_ag_{prefix}", f"affiche_{prefix}", f"lien_aff_{prefix}"]
                st.session_state["flash_success"] = f"Évènement enregistré ! {nb_invites} ✅"
                st.rerun()

    _gerer_affiches_evenements(equipe_id, paroisse_id, diocese_id)


def _gerer_affiches_evenements(equipe_id, paroisse_id, diocese_id):
    """Interface équipe/paroisse pour les affiches des évènements DÉJÀ créés.
    Aucun échec d'upload n'est silencieux."""
    with st.expander("🖼️ Affiches des évènements à venir (Coin Affiche)"):
        cle = f"aff_{equipe_id}_{paroisse_id}_{diocese_id}"
        if equipe_id:
            evts = c.execute('''SELECT DISTINCT e.id, e.date_evenement, e.type_evenement, e.lieu, e.affiche_url
                                FROM evenements e JOIN evenement_equipes ee ON e.id=ee.evenement_id
                                WHERE ee.equipe_id=? AND e.date_evenement >= ? ORDER BY e.date_evenement ASC''',
                             (equipe_id, date.today().isoformat())).fetchall()
        elif paroisse_id:
            evts = c.execute('''SELECT DISTINCT e.id, e.date_evenement, e.type_evenement, e.lieu, e.affiche_url
                                FROM evenements e LEFT JOIN evenement_equipes ee ON e.id=ee.evenement_id
                                LEFT JOIN equipes eq ON ee.equipe_id=eq.id
                                WHERE (e.paroisse_id=? OR eq.paroisse_id=?) AND e.date_evenement >= ? ORDER BY e.date_evenement ASC''',
                             (paroisse_id, paroisse_id, date.today().isoformat())).fetchall()
        else:
            evts = c.execute('''SELECT id, date_evenement, type_evenement, lieu, affiche_url FROM evenements
                                WHERE date_evenement >= ? ORDER BY date_evenement ASC''',
                             (date.today().isoformat(),)).fetchall()

        if not evts:
            st.info("Aucun évènement à venir.")
            return

        options = {}
        for e in evts:
            if len(e) < 2:
                continue
            d = safe_date(e[1])
            label = f"{d.strftime('%d/%m/%Y') if d else '??/??/????'} - {e[2]} - {e[3] or 'lieu à définir'}" + (" 🖼️" if e[4] else " (sans affiche)")
            options[label] = e
        choix = st.selectbox("Évènement", list(options.keys()), key=f"{cle}_sel")
        evt = options[choix]

        if evt[4]:
            st.image(evt[4], width=260)
        else:
            st.caption("❌ Aucune affiche enregistrée pour cet évènement.")

        fichier = st.file_uploader("Nouvelle affiche (visible dans l'Espace de Prière)",
                                   type=["jpg", "jpeg", "png", "webp"], key=f"{cle}_up_{evt[0]}")
        # COHABITATION : lien imgbb prioritaire, sinon upload Cloudinary
        lien_affiche = st.text_input("🔗 …ou collez un LIEN d'affiche (imgbb, etc.)",
                                     key=f"{cle}_lien_{evt[0]}",
                                     placeholder="https://i.ibb.co/...")
        c1, c2, _ = st.columns([1, 1, 2])
        with c1:
            if st.button("📤 Publier l'affiche", key=f"{cle}_pub_{evt[0]}", type="primary", width="stretch"):
                url = None
                _lien = (lien_affiche or "").strip()
                if _lien:
                    if _lien.startswith("http"):
                        url = _lien
                    else:
                        st.error("❌ Le lien doit commencer par https:// (ex. https://i.ibb.co/…)")
                if not url and fichier:
                    url = sauvegarder_illustration(fichier)
                if url:
                    if evt[4] and "cloudinary" in str(evt[4]): supprimer_photo(evt[4])
                    c.execute("UPDATE evenements SET affiche_url=? WHERE id=?", (url, evt[0]))
                    commit_and_sync()
                    st.session_state["flash_success"] = "Affiche publiée ! ✅"
                    st.rerun()
                elif not _lien and not fichier:
                    st.error("⚠️ Collez un lien d'image OU sélectionnez un fichier ci-dessus.")
        with c2:
            if evt[4] and st.button("🗑️ Retirer l'affiche", key=f"{cle}_del_{evt[0]}", width="stretch"):
                supprimer_photo(evt[4])
                c.execute("UPDATE evenements SET affiche_url=NULL WHERE id=?", (evt[0],))
                commit_and_sync()
                st.session_state["flash_warning"] = "Affiche retirée."
                st.rerun()


def gerer_affiches_bande_annonces():
    """Onglet DIOCÈSE : affiches (images) et bandes-annonces (YouTube / vidéo)
    des évènements à venir -> Coin Affiche de l'Espace de Prière.
    Priorité d'affichage : bande-annonce > affiche > texte."""
    st.caption("Le visuel du prochain évènement à venir apparaît dans le Coin Affiche de l'Espace de Prière (public et membres). Priorité : bande-annonce > affiche > texte.")
    evts = c.execute('''SELECT id, date_evenement, type_evenement, lieu, affiche_url, video_url
                        FROM evenements WHERE date_evenement >= ? ORDER BY date_evenement ASC''',
                     (date.today().isoformat(),)).fetchall()
    if not evts:
        st.info("Aucun évènement à venir.")
        return

    options = {}
    for e in evts:
        d = safe_date(e[1])
        badges = (" 🖼️" if e[4] else "") + (" 🎬" if e[5] else "")
        label = f"{d.strftime('%d/%m/%Y') if d else '??/??'} - {e[2]} - {e[3] or 'lieu à définir'}{badges}"
        options[label] = e

    labels = list(options.keys())
    # FIX CRITIQUE : les labels sont DYNAMIQUES (badges 🖼️/🎬 qui apparaissent
    # après chaque publication). L'ancien label mémorisé par Streamlit dans le
    # session_state n'est alors plus une option valide → StreamlitAPIException
    # à chaque affichage de l'onglet. On purge la clé si sa valeur est périmée.
    if st.session_state.get("dio_visuel_sel") not in labels:
        st.session_state.pop("dio_visuel_sel", None)
    choix = st.selectbox("Évènement", labels, key="dio_visuel_sel")
    evt = options[choix]

    etat_img, etat_vid = st.columns(2)
    if evt[4]:
        with etat_img:
            st.caption("Affiche actuelle :")
            st.image(evt[4], width=260)
    else:
        with etat_img: st.caption("Affiche actuelle : ❌ aucune")
    if evt[5]:
        with etat_vid:
            st.caption("Bande-annonce actuelle :")
    if evt[5]:
        if str(evt[5]).startswith("http"):
            st.video(evt[5])
        else:
            st.caption("🎬 Vidéo enregistrée en local — retéléversez-la depuis votre ordinateur pour l'afficher ici.")
    else:
        with etat_vid: st.caption("Bande-annonce actuelle : ❌ aucune")

    st.markdown("---")
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**🖼️ Affiche (image)**")
        fichier = st.file_uploader("Nouvelle affiche", type=["jpg", "jpeg", "png", "webp"], key="dio_affiche_up")
        # COHABITATION : lien imgbb prioritaire, sinon upload Cloudinary
        lien_affiche_dio = st.text_input("🔗 …ou collez un LIEN d'affiche (imgbb, etc.)",
                                         key="dio_affiche_lien", placeholder="https://i.ibb.co/...")
        b1, b2 = st.columns(2)
        with b1:
            if st.button("📤 Publier l'affiche", key="dio_affiche_pub", type="primary", width="stretch"):
                url = None
                _lien = (lien_affiche_dio or "").strip()
                if _lien:
                    if _lien.startswith("http"):
                        url = _lien
                    else:
                        st.error("❌ Le lien doit commencer par https:// (ex. https://i.ibb.co/…)")
                if not url and fichier:
                    url = sauvegarder_illustration(fichier)
                if url:
                    if evt[4] and "cloudinary" in str(evt[4]): supprimer_photo(evt[4])
                    c.execute("UPDATE evenements SET affiche_url=? WHERE id=?", (url, evt[0]))
                    commit_and_sync()
                    st.session_state["flash_success"] = "Affiche publiée ! ✅"
                    st.rerun()
                elif not _lien and not fichier:
                    st.error("⚠️ Collez un lien d'image OU sélectionnez un fichier ci-dessus.")
        with b2:
            if evt[4] and st.button("🗑️ Retirer", key="dio_affiche_del", width="stretch"):
                supprimer_photo(evt[4])
                c.execute("UPDATE evenements SET affiche_url=NULL WHERE id=?", (evt[0],))
                commit_and_sync()
                st.session_state["flash_warning"] = "Affiche retirée."
                st.rerun()
    with col_b:
        st.markdown("**🎬 Bande-annonce**")
        url_yt = st.text_input("URL YouTube ou lien vidéo direct (optionnel)", key="dio_ba_url",
                               placeholder="https://youtu.be/… ou https://…/video.mp4")
        fichier_video = st.file_uploader("…ou fichier vidéo (MP4)", type=["mp4", "mov"], key="dio_ba_up")
        b3, b4 = st.columns(2)
        with b3:
            if st.button("📤 Publier la bande-annonce", key="dio_ba_pub", type="primary", width="stretch"):
                _cand = (url_yt or "").strip()
                video = _cand if _cand.startswith("http") else (sauvegarder_video(fichier_video) if fichier_video else None)
                if video:
                    if evt[5] and "cloudinary" in evt[5]: supprimer_photo(evt[5])
                    c.execute("UPDATE evenements SET video_url=? WHERE id=?", (video, evt[0]))
                    commit_and_sync()
                    st.session_state["flash_success"] = "Bande-annonce publiée ! ✅"
                    st.rerun()
                else:
                    st.error("Collez une URL YouTube ou chargez un fichier vidéo.")
        with b4:
            if evt[5] and st.button("🗑️ Retirer", key="dio_ba_del", width="stretch"):
                if "cloudinary" in evt[5]: supprimer_photo(evt[5])
                c.execute("UPDATE evenements SET video_url=NULL WHERE id=?", (evt[0],))
                commit_and_sync()
                st.session_state["flash_warning"] = "Bande-annonce retirée."
                st.rerun()


def afficher_agenda_complet_universel(equipe_id=None, paroisse_id=None, diocese_id=None):
    st.markdown('<h3 style="color:#1A237E;">📋 Planification des agendas</h3>', unsafe_allow_html=True)
    query = '''SELECT id, date_event, type_event, lieu, description, auteur_nom, equipe_id, paroisse_id, diocese_id, a_faire_suivre, evenement_id FROM agenda WHERE date_event >= ? '''
    params, conditions = [date.today().isoformat()], []

    if equipe_id:
        conditions.extend([
            "equipe_id = ?",
            "(paroisse_id = ? AND equipe_id IS NULL AND (a_faire_suivre IS NULL OR a_faire_suivre != 2))",
            "(diocese_id = 1 AND paroisse_id IS NULL AND equipe_id IS NULL)"
        ])
        pid = c.execute("SELECT paroisse_id FROM equipes WHERE id=?", (equipe_id,)).fetchone()
        params.extend([equipe_id, pid[0] if pid and pid[0] else -1])
    elif paroisse_id:
        conditions.extend(["(paroisse_id = ? AND equipe_id IS NULL)", "equipe_id IN (SELECT id FROM equipes WHERE paroisse_id = ?)", "(diocese_id = 1 AND paroisse_id IS NULL AND equipe_id IS NULL)"])
        params.extend([paroisse_id, paroisse_id])
    elif diocese_id:
        conditions.extend([
            "(diocese_id = ? AND paroisse_id IS NULL AND equipe_id IS NULL)",
            "paroisse_id IN (SELECT id FROM paroisses WHERE diocese_id = ?)"
        ])
        params.extend([diocese_id, diocese_id])

    if conditions: query += " AND (" + " OR ".join(conditions) + ")"
    query += " ORDER BY date_event ASC"

    items = c.execute(query, params).fetchall()
    if not items: return st.info("Aucun évènement à venir.")

    role = st.session_state.get('role')
    mon_eq = st.session_state.get('equipe_id')
    ma_par = st.session_state.get('paroisse_id')

    for item in items:
        i_date = safe_date(item[1])
        if not i_date: continue

        source_icon, source_nom = "🏛️", "Diocèse"
        if item[6]:
            eq_info = c.execute("SELECT nom_equipe FROM equipes WHERE id=?", (item[6],)).fetchone()
            if eq_info: source_nom, source_icon = f"{eq_info[0]}", "👥"
        elif item[7]:
            par_info = c.execute("SELECT nom FROM paroisses WHERE id=?", (item[7],)).fetchone()
            if par_info: source_nom, source_icon = f"Paroisse {par_info[0]}", "🏘️"

        delta = (i_date - date.today()).days
        delai = "🔴 Aujourd'hui !" if delta == 0 else "🟠 Demain" if delta == 1 else f"🟡 Dans {delta} jours" if delta <= 7 else f"🟢 Dans {delta} jours"
        icone = {"Prière mensuelle": "🧎", "Prière commune": "🙏", "Prière spéciale": "✨", "Pèlerinage": "🚶‍♂️", "Réunion": "🤝"}.get(item[2], "📅")

        titre = f"{icone} {i_date.strftime('%d/%m/%Y')} - {item[2]} - {source_icon} {source_nom} ({delai})"
        if item[9] == 1: titre = f"🚨 {titre}"
        elif item[9] == 2: titre = f"📬 {titre}"

        with st.expander(titre):
            if item[9] == 1:
                st.markdown('''<div style="background-color: #ffebee; margin: -10px -20px 20px -20px; padding: 15px 20px; border-left: 5px solid #d32f2f; border-radius: 0 8px 8px 0;"><span style="color: #b71c1c; font-weight: bold; font-size: 1.1rem;">🚩 Demande de transmission au Diocèse</span><br><span style="color: #c62828;">L\'équipe émettrice souhaite que cette information soit validée et transmise.</span></div>''', unsafe_allow_html=True)
            elif item[9] == 2:
                st.markdown('''<div style="background-color: #e8f5e9; margin: -10px -20px 20px -20px; padding: 15px 20px; border-left: 5px solid #2e7d32; border-radius: 0 8px 8px 0;"><span style="color: #1b5e20; font-weight: bold; font-size: 1.1rem;">📬 Information validée et transmise</span><br><span style="color: #2e7d32;">Cette annonce a été jugée pertinente et remontée par le niveau paroissial.</span></div>''', unsafe_allow_html=True)

            st.write(f"**🏢 Source :** {source_icon} {source_nom}")
            st.write(f"**👤 Ajouté par :** {item[5]}")
            if item[3]: st.write(f"**📍 Lieu :** {item[3]}")
            if item[4]: st.write(f"**📝 Détails :** {item[4]}")

            # Suppression : droits propriétaire/diocèse + CASCADE complète
            peut_supprimer = (
                role == 'diocese'
                or (item[6] is not None and item[6] == mon_eq)
                or (item[6] is None and item[7] is not None and item[7] == ma_par)
            )
            if peut_supprimer:
                if st.button("🗑️ Supprimer de mon agenda", key=f"del_ag_{item[0]}"):
                    if item[10]:
                        evt_id = item[10]
                        affiche_row = c.execute("SELECT affiche_url FROM evenements WHERE id=?", (evt_id,)).fetchone()
                        if affiche_row and affiche_row[0] and "cloudinary" in str(affiche_row[0]):
                            supprimer_photo(affiche_row[0])
                        c.execute("DELETE FROM suivi_presences WHERE evenement_id=?", (evt_id,))
                        c.execute("DELETE FROM evenement_equipes WHERE evenement_id=?", (evt_id,))
                        c.execute("DELETE FROM evenements WHERE id=?", (evt_id,))
                        c.execute("DELETE FROM agenda WHERE evenement_id=?", (evt_id,))
                    else:
                        c.execute("DELETE FROM agenda WHERE id=?", (item[0],))
                    commit_and_sync()
                    st.session_state["flash_warning"] = "Annonce supprimée."
                    st.rerun()

            # WhatsApp : lien GROUPE (écran de choix, voulu) + envoi DIRECT par membre
            if item[10]:
                base_url = URL_ESPACE_SPIRITUEL
                magic_link = f"{base_url}/?e={item[10]}"
                st.markdown("---")

                message = (f"Équipier, confirme ta présence pour la {item[2]} du {i_date.strftime('%d/%m/%Y')},\n\n"
                           f"Cliquez ici pour répondre :\n{magic_link}")
                wa_link = f"https://wa.me/?text={urllib.parse.quote(message, safe=':/?=')}"
                st.markdown(f'<a href="{wa_link}" target="_blank" class="whatsapp-link">📱 Partager le lien de réponse (groupe / diffusion)</a>', unsafe_allow_html=True)

                if equipe_id:
                    with st.expander("👤 Envoyer directement à un membre (conversation ouverte)"):
                        membres_evt = c.execute("""SELECT nom, prenom, whatsapp, matloc FROM membres
                                                   WHERE equipe_id=? AND statut='actif' ORDER BY nom""",
                                                (equipe_id,)).fetchall()
                        if not membres_evt:
                            st.caption("Aucun membre actif dans l'équipe.")
                        else:
                            st.caption("Chaque membre reçoit SON lien personnel : il arrive sur sa page, l'évènement y figure, un clic suffit pour répondre.")
                            for m in membres_evt:
                                if not m[2]:
                                    continue
                                matloc_propre = str(m[3]).upper().strip()
                                lien_perso = f"{base_url}/?espace=1&matloc={matloc_propre}"
                                msg_perso = (f"Bonjour {m[0]} {m[1]},\n\n"
                                             f"Confirme ta présence pour la {item[2]} du {i_date.strftime('%d/%m/%Y')}"
                                             f"{f' à {item[3]}' if item[3] else ''}.\n\n"
                                             f"Ta page personnelle t'attend ici (2 clics suffit pour répondre) :\n{lien_perso}\n"
                                             f"puis sur la rubrique '📅 Mes évènements'\n\n"
                                             f"Si le lien ne s'ouvre pas, saisis ce code sur la page de l'évènement : {matloc_propre}")
                                wa_perso = lien_whatsapp(m[2], msg_perso)
                                c_nom, c_btn = st.columns([3, 1])
                                with c_nom:
                                    st.write(f"**{m[0]} {m[1]}**")
                                with c_btn:
                                    st.markdown(f'<a href="{wa_perso}" target="_blank" class="whatsapp-link">📱 Envoyer</a>', unsafe_allow_html=True)


            # ===== SÉPARATION : information responsable VS invitation des membres =====
            # RÈGLE 4 AFFINÉE : un évènement transmis (ou accusé de réception) est une
            # information pour le RESPONSABLE. Ce n'est qu'à son initiative (bouton
            # ci-dessous) que l'évènement devient visible des membres dans
            # "📅 Mes prochains évènements" avec Réponse de Communion.
            if role == 'equipe' and item[6] == mon_eq and item[10]:
                deja_lie = c.execute("SELECT id FROM evenement_equipes WHERE evenement_id=? AND equipe_id=?",
                                     (item[10], mon_eq)).fetchone()
                st.markdown("---")
                if deja_lie:
                    st.success("✅ Vos membres sont invités à cet évènement (visible dans leur espace, Réponse de Communion active).")
                    if st.button("↩️ Retirer l'invitation des membres", key=f"uninvite_evt_{item[0]}"):
                        c.execute("DELETE FROM evenement_equipes WHERE evenement_id=? AND equipe_id=?",
                                  (item[10], mon_eq))
                        commit_and_sync()
                        st.session_state["flash_warning"] = "Invitation retirée : l'évènement disparaît de l'espace de vos membres."
                        st.rerun()
                else:
                    st.info("ℹ️ Information réservée à votre responsabilité — vos membres ne voient pas cet évènement.")
                    if st.button("📣 Inviter mes membres à cet évènement", key=f"invite_evt_{item[0]}", type="primary"):
                        c.execute("INSERT OR IGNORE INTO evenement_equipes (evenement_id, equipe_id) VALUES (?, ?)",
                                  (item[10], mon_eq))
                        commit_and_sync()
                        st.session_state["flash_success"] = "Membres invités ! L'évènement apparaît dans leur espace avec la Réponse de Communion, et dans votre formulaire de saisie des présences."
                        st.rerun()



            if role == 'paroisse':
                if item[6] and not item[7] and item[9] == 1:
                    eq_nom_res = c.execute("SELECT nom_equipe FROM equipes WHERE id=?", (item[6],)).fetchone()
                    eq_nom = eq_nom_res[0] if eq_nom_res else "Équipe inconnue"

                    c_val, c_ign = st.columns(2)
                    with c_val:
                        if st.button("⬆️ Valider et faire suivre", key=f"val_fwd_{item[0]}", type="primary"):
                            desc_dio = f"📢 **Transmis par la Paroisse**\nOrigine : {eq_nom}\n\n{item[4] or ''}"
                            c.execute('''INSERT INTO agenda (diocese_id, paroisse_id, date_event, type_event, lieu, description, auteur_nom, a_faire_suivre) VALUES (1, ?, ?, ?, ?, ?, ?, 2)''',
                                      (ma_par, item[1], item[2], item[3], desc_dio, f"{st.session_state.get('username')} (Transmis)"))
                            desc_accuse = f"✅ **Accusé de réception**\nVotre demande a été validée et transmise au Diocèse par la Paroisse."
                            c.execute('''INSERT INTO agenda (equipe_id, date_event, type_event, lieu, description, auteur_nom, a_faire_suivre) VALUES (?, ?, ?, ?, ?, ?, 2)''',
                                      (item[6], item[1], item[2], item[3], desc_accuse, f"{st.session_state.get('username')} (Accusé)"))
                            c.execute("DELETE FROM agenda WHERE id=?", (item[0],))
                            commit_and_sync()
                            st.session_state["flash_success"] = "Validé ! L'équipe est notifiée et le Diocèse a reçu l'information."
                            st.rerun()

                    with c_ign:
                        st.write("")
                        if st.button("❌ Ignorer la demande", key=f"ign_fwd_{item[0]}"):
                            c.execute("DELETE FROM agenda WHERE id=?", (item[0],))
                            commit_and_sync()
                            st.session_state["flash_warning"] = "Demande ignorée."
                            st.rerun()

                elif item[8] and not item[6]:
                    st.markdown("---")
                    equipes_paroisse = c.execute("SELECT id, nom_equipe FROM equipes WHERE paroisse_id=?", (ma_par,)).fetchall()
                    if equipes_paroisse:
                        eq_dict = {e[1]: e[0] for e in equipes_paroisse}
                        c_sel, c_btn = st.columns([2, 1])
                        with c_sel:
                            choix_eq = st.selectbox("Transmettre à l'équipe :", list(eq_dict.keys()), key=f"fwd_sel_eq_{item[0]}")
                        with c_btn:
                            st.write("")
                            if st.button("⬇️ Faire suivre", key=f"fwd_eq_{item[0]}"):
                                new_desc = f"📢 **Transmis par la Paroisse**\nOrigine : Diocèse\n\n{item[4] or ''}"
                                # RÈGLE 4 AFFINÉE : la transmission est une INFORMATION
                                # au responsable d'équipe. On copie la référence de
                                # l'évènement (item[10]) mais on ne lie PAS l'équipe
                                # (pas d'evenement_equipes) : c'est le responsable qui
                                # décidera d'inviter ses membres ou non.
                                c.execute('''INSERT INTO agenda (equipe_id, date_event, type_event, lieu, description, auteur_nom, a_faire_suivre, evenement_id) VALUES (?,?,?,?,?,?,0,?)''',
                                          (eq_dict[choix_eq], item[1], item[2], item[3], new_desc, f"{st.session_state.get('username')} (Transmis)", item[10]))
                                commit_and_sync()
                                st.session_state["flash_success"] = f"Transmis à {choix_eq} ! Le responsable décidera d'inviter ses membres."
                                st.rerun()


def afficher_historique_suivi(equipe_id, filtre_type="Tous"):
    # BASCULE : strictement passé (< aujourd'hui). Le jour même, l'évènement
    # est encore côté formulaire de saisie. Filtrage présences sur CETTE équipe.
    query = '''SELECT e.id, e.date_evenement, e.type_evenement, e.lieu,
               SUM(CASE WHEN sp.statut='physique' THEN 1 ELSE 0 END),
               SUM(CASE WHEN sp.statut='spirituel' THEN 1 ELSE 0 END),
               SUM(CASE WHEN sp.statut='a_contacter' THEN 1 ELSE 0 END)
               FROM evenements e
               JOIN evenement_equipes ee ON e.id = ee.evenement_id
               LEFT JOIN suivi_presences sp ON e.id = sp.evenement_id
                    AND sp.membre_id IN (SELECT id FROM membres WHERE equipe_id = ?)
               WHERE ee.equipe_id = ? AND e.date_evenement < ? '''
    params = [equipe_id, equipe_id, date.today().isoformat()]
    if filtre_type != "Tous":
        query += " AND e.type_evenement = ?"
        params.append(filtre_type)
    query += " GROUP BY e.id ORDER BY e.date_evenement DESC LIMIT 20"

    annee_pasto, _, _ = get_periode_pastorale()
    annee_cloturee = est_cloture('equipe', equipe_id, annee_pasto)

    for ev in c.execute(query, params).fetchall():
        d_ev = safe_date(ev[1])
        if not d_ev: continue
        nb_p, nb_e, nb_a = ev[4] or 0, ev[5] or 0, ev[6] or 0
        taux = (nb_p / (nb_p+nb_e+nb_a) * 100) if (nb_p+nb_e+nb_a) > 0 else 0
        couleur = "green" if taux >= 75 else "orange" if taux >= 50 else "red"
        icone = {"Prière mensuelle": "🧎", "Prière commune": "🙏", "Prière spéciale": "✨", "Pèlerinage": "🚶‍♂️", "Réunion": "🤝", "Autre": "📌"}.get(ev[2], "📅")

        with st.expander(f"{icone} {d_ev.strftime('%d/%m/%Y')} - {ev[2]} | ✅ {nb_p} ⚠️ {nb_e} ❌ {nb_a}"):
            st.markdown(f"**Taux de présence :** :{couleur}[{taux:.0f}%]")
            for statut, label in [('physique', '✅ Présents physiques'), ('spirituel', '🟡 Présents spirituels'), ('a_contacter', '⚪ Sans nouvelles')]:
                rows = c.execute('''SELECT m.nom, m.prenom FROM membres m
                                    JOIN suivi_presences sp ON m.id=sp.membre_id
                                    WHERE sp.evenement_id=? AND sp.statut=? AND m.equipe_id=?''',
                                 (ev[0], statut, equipe_id)).fetchall()
                if rows:
                    st.write(f"{label} : " + ", ".join([f"{r[0]} {r[1]}" for r in rows]))

            if not annee_cloturee:
                if st.button("✏️ Rouvrir la saisie des présences", key=f"reopen_evt_{ev[0]}"):
                    st.session_state['rouvrir_evt_id'] = ev[0]
                    st.rerun()


def _message_rappel_dizaine(nom, prenom, matloc=""):
    """v7.12.1 — LA VOIX DU RAPPEL (une seule pour toute la chaîne), comme
    tu l'as écrite : le membre salué en entier, la rose de la dizaine, et
    LE LIEN QUI OUVRE SON ESPACE TOUT PRÊT — son MatLoc dans l'adresse,
    plus besoin de taper le code. Sans MatLoc, le lien reste public."""
    _matloc = str(matloc).upper().strip() if matloc else ""
    _lien = (f"{URL_ESPACE_SPIRITUEL}/?espace=1&matloc={_matloc}"
             if _matloc else f"{URL_ESPACE_SPIRITUEL}/?espace=1")
    return (f"Bonjour {nom} {prenom} 🙏\n"
            "Un petit rappel fraternel : ta dizaine du jour t'attend. Va sur ta page perso en cliquant sur ce lien 🌹\n\n"
            f"{_lien}\n\n"
            "Que la Vierge Marie veille sur toi! 🙏")


def _message_rappel_dizaine_visiteur(libelle):
    """v7.12.1 — la même voix pour les visiteurs de la chaîne (« Anonyme 1 »
    ou son nom signé) ; le lien reste public : le visiteur n'a pas de
    MatLoc."""
    return (f"Bonjour {libelle} 🙏\n"
            "Un petit rappel fraternel : ta dizaine du jour t'attend. Clique sur ce lien 🌹\n\n"
            f"{URL_ESPACE_SPIRITUEL}/?espace=1\n\n"
            "Que la Vierge Marie veille sur toi! 🙏")


def _relance_groupe_aff(equipe_id, equipe_nom, lignes, annee_debut, reglages,
                        replier=True):
    """v7.15.0 — LE GROUPE D'UNE ÉQUIPE dans l'onglet « 📣 Relances » : la
    liste des en attente (nature/montant/échéance posée par « 👤 Mon
    profil »), le lien WhatsApp « 📱 Rappeler » de chacun quand son numéro
    est connu (la force de l'ancienne section, accueillie dans la nouvelle),
    puis le message collectif prêt à copier, signé du responsable de
    L'ÉQUIPE (colonne « responsable », sinon le compte connecté côté
    responsable d'équipe). Lecture seule — on ne fait que relire la base.
    replier=True (paroisse/diocèse, plusieurs équipes) encadre le groupe
    d'un expander ; False (responsable d'équipe, une seule équipe) l'affiche
    à plat, comme la section déplacée de la caisse."""
    _resp = ""
    try:
        _row_r = c.execute("SELECT responsable FROM equipes WHERE id=?",
                           (int(equipe_id),)).fetchone()
        _resp = str(_row_r[0] or "").strip() if _row_r else ""
    except Exception:
        _resp = ""
    if not _resp:
        _resp = str(st.session_state.get('username', "") or "")
    _titre = f"📌 {equipe_nom} — {len(lignes)} en attente"
    _ctx = (replier if replier is not None else True)
    if _ctx:
        _boite = st.expander(_titre)
    else:
        _boite = st.container()
    with _boite:
        for _l in lignes:
            _lbl_rel = ("📝 Abonnement (mention NOUVEAU)"
                        if _l["nature"] == "abonnement"
                        else "🔄 Réabonnement")
            _suffixe = (" délai de rigueur"
                        if _l["nature"] == "reabonnement" else "")
            # v7.21.6 — LE VERSEMENT PARTIEL SE DIT : ce qui est déjà versé
            # est honoré, le restant seul se demande.
            _morceau_verse = ""
            if int(_l.get("verse") or 0) > 0:
                _morceau_verse = (f" · reste {cotis_relance_fcfa(_l['restant'])} FCFA "
                                  f"(déjà versé {cotis_relance_fcfa(_l['verse'])} "
                                  f"sur {cotis_relance_fcfa(_l['montant'])})")
            st.write(f"- **{_l['nom']} {_l['prenom']}** "
                     f"({_l['matloc'] or '—'}) — {_lbl_rel} · "
                     f"{cotis_relance_fcfa(_l['montant'])} FCFA{_morceau_verse} · "
                     f"au plus tard le {_l['echeance_aff']}{_suffixe}"
                     + cotis_relance_ligne_urgence(_l["jours"]))
            if str(_l.get("whatsapp") or "").strip():
                _msg_m = cotis_relance_message_membre(
                    _l, annee_debut, reglages, responsable_nom=_resp)
                _lien_m = lien_whatsapp(str(_l["whatsapp"]).strip(), _msg_m)
                if _lien_m:
                    st.markdown(f'<a href="{_lien_m}" target="_blank" '
                                f'class="whatsapp-link">📱 Rappeler '
                                f'{html.escape(str(_l["prenom"] or ""))}</a>',
                                unsafe_allow_html=True)
        st.markdown("##### 📋 Message collectif prêt à copier (WhatsApp)")
        st.caption("Le bouton de copie est en haut à droite du cadre.")
        st.code(cotis_relance_message_collectif(
            equipe_nom, annee_debut, lignes, reglages,
            responsable_nom=_resp), language=None)


def _lien_espace_public(paroisse_id=None):
    """v7.21.2 — L'ADRESSE PUBLIQUE DE L'ESPACE DE PRIÈRE (la demande) :
    avec une paroisse, l'adresse ouvre l'espace communautaire SUR cette
    paroisse (?espace=1&p=…) — le même chemin que le « Lien signé de
    votre Espace communautaire » que le diocèse expédie à la création
    d'une paroisse ; sans paroisse (le diocèse), l'espace du diocèse
    entier (?espace=1). L'espace public lit déjà ce ?p= : bienvenue
    nominative, actualités, intentions et équipes de la communauté."""
    if paroisse_id:
        return URL_ESPACE_SPIRITUEL + "/?espace=1&p=" + str(int(paroisse_id))
    return URL_ESPACE_SPIRITUEL + "/?espace=1"


def afficher_whatsapp_tabs(equipe_id=None, paroisse_id=None):
    # v7.8.14 — SÉLECTEUR PERSISTANT : les onglets simples perdaient la main à
    # chaque widget modifié (p.ex. l'année des rappels ramenait aux
    # Anniversaires). Le radio retient la section active toute la session.
    # v7.15.0 — LA RELANCE MUE EN ONGLET (préconisation du diocèse) : la
    # section « 📢 Rappels réabonnement » — l'ancêtre grossier, une liste et
    # un lien — cède la place à « 📣 Relances », la relance née en v7.14.4
    # déplacée de la caisse d'équipe : les en attente avec la nature posée
    # par « 👤 Mon profil », SON échéance, le message prêt à copier signé du
    # responsable — et le lien WhatsApp de chacun. Le libellé du radio reste
    # STABLE (le compte changeant se dit dans la section, pas dans le
    # libellé : un radio persistant ne survivrait pas à un libellé vivant).
    _lbl_wa = ["🎂 Anniversaires", "📣 Relances",
               "📿 Dizaines du jour", "📿 Espace de prière"]
    _wa_actif = st.radio("Section", _lbl_wa, key="wa_onglet", horizontal=True,
                         label_visibility="collapsed")
    st.markdown("---")
    if _wa_actif == _lbl_wa[0]:
        # Confidentialité : filtrage par équipe OU paroisse
        query = '''SELECT m.nom, m.prenom, m.whatsapp, e.nom_equipe, p.nom, m.date_naissance
                   FROM membres m JOIN equipes e ON m.equipe_id=e.id JOIN paroisses p ON m.paroisse_id=p.id
                   WHERE m.statut='actif' AND strftime('%m-%d', m.date_naissance) = ?'''
        params = [date.today().strftime('%m-%d')]
        if equipe_id:
            query += " AND m.equipe_id = ?"; params.append(equipe_id)
        elif paroisse_id:
            query += " AND m.paroisse_id = ?"; params.append(paroisse_id)
        ans = c.execute(query, params).fetchall()
        if ans:
            for a in ans:
                st.markdown(f"**🎂 {a[0]} {a[1]}** - 📍 {a[4]} / {a[3]}")
                if a[2]:
                    lien = lien_whatsapp(a[2], f"Joyeux anniversaire {a[0]} {a[1]} ! 🎉\\n\\nToute l'équipe du Rosaire vous souhaite une journée bénie.")
                    if lien: st.markdown(f'<a href="{lien}" target="_blank" class="whatsapp-link">📱 Souhaiter</a>', unsafe_allow_html=True)
                st.markdown("---")
        else: st.info("🎉 Aucun anniversaire aujourd'hui")

    elif _wa_actif == _lbl_wa[1]:
        # v7.15.0 — LE CONTENU DE L'ONGLET (déplacé de la caisse d'équipe,
        # v7.14.4) : l'année pastorale en cours porte la relance — pas de
        # sélecteur, l'échéance qui concerne chacun est lue dans les
        # réglages du diocèse. Le nombre d'en attente se dit dans le titre,
        # pas dans le libellé du radio.
        _annee_rel = get_periode_pastorale()[0]
        _reglages_rel = cotis_reglages_aff(cotis_parametres_lire())
        _rel = cotis_relances_lignes(equipe_id=equipe_id,
                                     paroisse_id=paroisse_id,
                                     annee_debut=_annee_rel)
        st.markdown(f"### 📣 Relances — {len(_rel):02d} en attente")
        st.caption("On ne fait que relire la base — rien n'est écrit ici : "
                   "la relance dit la même chose que la carte du membre.")
        if not _rel:
            st.success("✅ Tous à jour ! Aucune relance à porter.")
        else:
            _groupes = {}
            for _l in _rel:
                _groupes.setdefault(
                    (_l["equipe_id"], _l["equipe"], _l["paroisse"]),
                    []).append(_l)
            if len(_groupes) == 1 and equipe_id:
                (_eid_g, _eq_g, _par_g), _lignes_g = next(iter(_groupes.items()))
                _relance_groupe_aff(_eid_g, _eq_g, _lignes_g, _annee_rel,
                                    _reglages_rel, replier=False)
            else:
                for (_eid_g, _eq_g, _par_g), _lignes_g in _groupes.items():
                    _relance_groupe_aff(_eid_g, _eq_g, _lignes_g, _annee_rel,
                                        _reglages_rel, replier=True)

    elif _wa_actif == _lbl_wa[2]:
        # v7.11.1 — LES DIZAINES DU JOUR : « Peut-on alerter directement une
        # personne sur son téléphone pour faire sa dizaine ? » — voilà le
        # canal qui marche partout, aujourd'hui, sans rien installer : la
        # liste de ceux qui n'ont pas encore pointé leur dizaine du jour,
        # chacun avec son message WhatsApp prêt à partir (un tap du
        # responsable, le message s'ouvre déjà écrit chez le membre).
        # v7.12.0 — LA LISTE S'ÉLARGIT ET VIT SA VIE : ① les VISITEURS de la
        # chaîne (ceux qui ont confié une intention) rejoignent la liste,
        # identifiés comme les membres — les anonymes s'appellent
        # « Anonyme 1, Anonyme 2, … » selon l'index du dénombrement, avec
        # le contact laissé à l'envoi pour le message WhatsApp ; ② la
        # bannière des RONDES (06h00 · 12h00 · 18h00 · 21h00) dit quand la
        # liste a été mise à jour et combien de rappels sont partis.
        if not equipe_id and not paroisse_id:
            # v7.13.3 — le message dit enfin CE QUE CONTIENT la section :
            # la liste tenue équipe par équipe, le message prêt à partir,
            # la bannière des rondes — valable depuis une équipe, une
            # paroisse ou le diocèse.
            st.info("📿 **La liste des dizaines du jour** se tient ÉQUIPE "
                    "PAR ÉQUIPE, dès qu'on l'ouvre depuis une équipe, une "
                    "paroisse ou le diocèse. Tu y retrouves : ⏳ les membres "
                    "et les visiteurs de la chaîne qui n'ont pas encore "
                    "médité leur dizaine du jour, chacun avec son message "
                    "WhatsApp prêt à partir (un tap, et le message s'ouvre "
                    "déjà écrit chez lui) ; ⏰ la bannière des rondes "
                    "(06h00 · 12h00 · 18h00 · 21h00), qui dit quand la "
                    "liste a été mise à jour et combien de rappels sont "
                    "déjà partis ; 🕊️ et le vert « tout le monde a fait "
                    "sa dizaine » quand la chaîne est au complet.",
                    icon="📿")
        else:
            _assurer_dizaines_journal()
            _membres, _visiteurs = dizaines_du_jour_attente(equipe_id,
                                                            paroisse_id)
            # ── la bannière des rondes (v7.12.0) ─────────────────────
            # v7.13.2 — LA BANNIÈRE RESPECTE LA PORTÉE : au niveau d une
            # équipe elle parle de l équipe (sa liste, ses rappels 🔔),
            # au niveau paroisse des comptages de ses équipes ; le diocèse
            # garde la ronde globale. Tant que la première ronde du jour
            # n a pas noté l équipe, mention horaire simple.
            if equipe_id:
                _dernieres = dizaines_ronde_equipe_derniere(
                    equipe_id=equipe_id)
            elif paroisse_id:
                _dernieres = dizaines_ronde_equipe_derniere(
                    paroisse_id=paroisse_id)
            else:
                _dernieres = dizaines_ronde_derniere()
            _mention_ronde = " · ".join(_h.replace(":", "h")
                                        for _h in HEURES_RONDES)
            if _dernieres and _dernieres[0][0] == date.today().isoformat():
                _d0 = _dernieres[0]
                # v7.13.3 — LE FOND BLEU CLAIR REVIENT POUR DE BON : il est
                # porté par le bloc lui-même (inline), plus par un st.info
                # dont l'habillage dépendait du thème de l'écran. La portée
                # de la v7.13.2 est intacte : équipe / paroisse / diocèse.
                st.markdown(
                    '<div style="background:#E8EAF6; border:1px solid #9FA8DA;'
                    ' border-radius:10px; padding:12px 16px; color:#1A237E;'
                    ' line-height:1.55; margin:2px 0 8px 0;">'
                    '⏰ <b>Ronde des dizaines — ' + _mention_ronde + '</b> — '
                    'dernière mise à jour : <b>' + str(_d0[1]) + '</b> (servie à '
                    + str(_d0[2] or "?") + " · " + str(_d0[3] or 0)
                    + " membre(s), " + str(_d0[4] or 0) + " visiteur(s) en "
                    "attente · " + str(_d0[5] or 0) + " rappel(s) 🔔 partis"
                    " — push et Telegram).</div>",
                    unsafe_allow_html=True)
            else:
                # v7.13.3 — la mention horaire porte AUSSI le fond bleu
                # clair en dur : c'est elle qu'une équipe voyait (sans
                # fond) en attendant sa première ronde notée.
                st.markdown(
                    '<div style="background:#E8EAF6; border:1px solid #9FA8DA;'
                    ' border-radius:10px; padding:12px 16px; color:#1A237E;'
                    ' line-height:1.55; margin:2px 0 8px 0;">'
                    '⏰ <b>Ronde des dizaines — ' + _mention_ronde
                    + '</b> — la liste se met à jour et le rappel part à '
                      "chaque ronde.</div>",
                    unsafe_allow_html=True)
            st.caption("📿 Ici, la tenue ÉQUIPE PAR ÉQUIPE de ceux qui "
                       "n'ont pas encore médité leur dizaine du jour — "
                       "membres et visiteurs de la chaîne : un tap, et le "
                       "message s'ouvre déjà écrit chez lui.")
            if not _membres and not _visiteurs:
                st.success("📿 Tout le monde a fait sa dizaine aujourd'hui — "
                           "merci pour la chaîne ! 🕊️")
            for _m in _membres:
                st.markdown(f"**⏳ {_m[0]} {_m[1]}** - 📍 {_m[4]} / {_m[3]}")
                if _m[2]:
                    _msg = _message_rappel_dizaine(_m[0], _m[1], _m[5])
                    _lien_diz = lien_whatsapp(_m[2], _msg)
                    if _lien_diz:
                        st.markdown(
                            f'<a href="{_lien_diz}" target="_blank" '
                            'class="whatsapp-link">📱 Rappeler sa dizaine</a>',
                            unsafe_allow_html=True)
                else:
                    st.caption("*(pas de numéro WhatsApp enregistré — "
                               "complète-le dans 👤 Mes membres)*")
                st.markdown("---")
            # ── les visiteurs de la chaîne (v7.12.0) ─────────────────
            if _visiteurs:
                st.markdown("#### 🕯️ Les visiteurs de la chaîne")
                st.caption("Ils ont confié une intention : en retour, ils "
                           "font leur dizaine chaque jour — les anonymes "
                           "portent leur numéro du dénombrement.")
                for (_n, _lib, _ctc, _jn) in _visiteurs:
                    st.markdown(f"**⏳ {_lib}** — clé de chaîne : jour "
                                f"{_jn:02d}")
                    _ctc_tel = _ctc.replace(" ", "").replace("-", "") \
                        .replace(".", "").replace("(", "").replace(")", "")
                    if _ctc and _ctc_tel.lstrip("+").isdigit():
                        _msg_v = _message_rappel_dizaine_visiteur(_lib)
                        _lien_v = lien_whatsapp(_ctc, _msg_v)
                        if _lien_v:
                            st.markdown(
                                f'<a href="{_lien_v}" target="_blank" '
                                'class="whatsapp-link">📱 Rappeler sa dizaine'
                                '</a>', unsafe_allow_html=True)
                    elif _ctc:
                        st.caption(f"✉️ contact noté : {_ctc} — par e-mail, "
                                   "pas par WhatsApp.")
                    else:
                        st.caption("*(aucun contact laissé avec l'intention — "
                                   "le rappel 🔔 de l'appli le touchera s'il "
                                   "a dit oui)*")
                    st.markdown("---")

    else:
        base_url = URL_ESPACE_SPIRITUEL

        # v7.21.2 — LE LIEN PUBLIC CONNAÎT SA MAISON (la demande) : depuis
        # une équipe, le lien public, le message WhatsApp et le QR de
        # l'Espace communautaire mènent à la PAROISSE de l'équipe ; depuis
        # une paroisse, à la paroisse ; depuis le diocèse, à l'espace du
        # diocèse entier. Le contexte voyage par ?p= — la porte que
        # l'espace public lit déjà (bienvenue nominative, actualités,
        # intentions et équipes de la communauté). (Le QR « page
        # d'accueil », lui, reste la porte du gestionnaire pour les
        # responsables : il ne bouge pas.)
        _pid_public = paroisse_id
        if not _pid_public and equipe_id:
            try:
                _row_pid = c.execute("SELECT paroisse_id FROM equipes WHERE id=?",
                                     (equipe_id,)).fetchone()
                _pid_public = _row_pid[0] if _row_pid else None
            except Exception:
                _pid_public = None
        _nom_public = None
        if _pid_public:
            try:
                _row_nom = c.execute("SELECT nom FROM paroisses WHERE id=?",
                                     (_pid_public,)).fetchone()
                _nom_public = _row_nom[0] if _row_nom else None
            except Exception:
                _nom_public = None
        lien_public = _lien_espace_public(_pid_public)

        st.markdown("#### 🌐 Lien Public (Pour tout le monde)")
        if _nom_public:
            st.caption("Ce lien ouvre l'espace communautaire de la paroisse "
                       + str(_nom_public) + " — partagez-le dans vos groupes "
                       "familiaux ou avec des personnes intéressées par la "
                       "prière.")
        else:
            st.caption("Partagez ce lien dans vos groupes familiaux ou avec "
                       "des personnes intéressées par la prière.")
        if _nom_public:
            message_public = ("Frères et sœurs, voici l'Espace de Prière et "
                              "Méditation de la communauté " + str(_nom_public)
                              + " (Diocèse de Grand-Bassam) :\n" + lien_public
                              + "\n\nBon temps de ressourcement ! 🙏")
        else:
            message_public = ("Frères et sœurs, voici l'Espace de Prière et "
                              "Méditation du Diocèse de Grand-Bassam :\n"
                              + lien_public
                              + "\n\nBon temps de ressourcement ! 🙏")
        wa_public = f"https://wa.me/?text={urllib.parse.quote(message_public, safe=':/?=')}"
        st.markdown(f"""<a href="{wa_public}" target="_blank" class="whatsapp-link">📱 Partager l'espace public sur WhatsApp</a>""", unsafe_allow_html=True)
        st.code(lien_public)
        st.markdown("**🔳 QR code de la page d'accueil** *(pour les responsables : connexion au gestionnaire)*")
        _qrcode_st(URL_ESPACE_SPIRITUEL + "/", 180)
        st.markdown("**📱 QR code de l'Espace communautaire** *(à projeter ou imprimer)*")
        _qrcode_st(lien_public, 220)

        if equipe_id:
            st.markdown("---")
            st.markdown("#### 👤 Liens Personnalisés (Mon équipe)")
            st.caption("Envoyez à chaque membre son lien d'accès privé — la conversation s'ouvre directement chez lui.")
            membres = c.execute("SELECT nom, prenom, whatsapp, matloc FROM membres WHERE equipe_id=? AND statut='actif' ORDER BY nom", (equipe_id,)).fetchall()
            if not membres:
                st.info("Aucun membre actif dans l'équipe.")
            else:
                for m in membres:
                    matloc_propre = str(m[3]).upper().strip()
                    lien_perso = f"{base_url}/?espace=1&matloc={matloc_propre}"
                    msg_perso = f"Bonjour {m[0]} {m[1]},\n\nVoici votre espace spirituel personnel avec les prières et le programme de votre équipe :\n{lien_perso}\n\nBon temps de prière ! 📿"
                    col_nom, col_btn = st.columns([3, 1])
                    with col_nom:
                        st.write(f"**{m[0]} {m[1]}** (`{matloc_propre}`)")
                    with col_btn:
                        if m[2]:
                            # lien_whatsapp(num, msg) inclut le numéro -> conversation
                            # directe (l'écran de choix n'était pas voulu ici)
                            wa_perso = lien_whatsapp(m[2], msg_perso)
                            st.markdown(f"""<a href="{wa_perso}" target="_blank" class="whatsapp-link">📱 Envoyer</a>""", unsafe_allow_html=True)
                        else:
                            st.caption("_Pas de numéro_")
                        with st.expander("🔳 QR code personnel"):
                            _qrcode_st(lien_perso, 170)
                            st.caption(f"À imprimer avec le MatLoc `{matloc_propre}`")


def enregistrer_presence_equipe(equipe_id):
    annee_pasto, debut_pasto, fin_pasto = get_periode_pastorale()
    if est_cloture('equipe', equipe_id, annee_pasto):
        st.error(f"⛔ L'année pastorale {annee_pasto} - {annee_pasto+1} est clôturée. Impossible d'ajouter ou modifier des séances.")
        return

    membres_actifs = c.execute("SELECT id, nom, prenom FROM membres WHERE equipe_id=? AND statut='actif' ORDER BY nom", (equipe_id,)).fetchall()
    if not membres_actifs:
        st.warning("Aucun membre actif dans l'équipe pour le moment.")
        return

    # Mode correction : rouverture d'une séance passée demandée depuis l'historique
    rouvrir_id = st.session_state.get('rouvrir_evt_id')

    with st.expander("📝 Enregistrer / Modifier une séance", expanded=bool(rouvrir_id)):
        # RÈGLE DE BASCULE : seuls les évènements À VENIR sont listés
        # (>= aujourd'hui : le jour même compte encore). Exception : un évènement
        # rouvert manuellement depuis l'historique (mode correction).
        evenements_lies = c.execute('''SELECT DISTINCT e.id, e.date_evenement, e.type_evenement, e.lieu, e.auteur_nom
                                       FROM evenements e JOIN evenement_equipes ee ON e.id = ee.evenement_id
                                       WHERE ee.equipe_id = ? AND (e.date_evenement >= ? OR e.id = ?)
                                       ORDER BY e.date_evenement ASC''',
                                    (equipe_id, date.today().isoformat(), rouvrir_id if rouvrir_id else -1)).fetchall()

        options_evts = {}
        for ev in evenements_lies:
            d_ev = safe_date(ev[1])
            if d_ev:
                if rouvrir_id and ev[0] == rouvrir_id:
                    label = f"✏️ [CORRECTION] {d_ev.strftime('%d/%m/%Y')} - {ev[2]}"
                else:
                    label = f"{d_ev.strftime('%d/%m/%Y')} - {ev[2]} (Par {ev[4] or 'Mon équipe'})"
                options_evts[label] = ev[0]

        labels_evts = ["-- Créer un nouvel évènement --"] + list(options_evts.keys())
        # FIX PRÉVENTIF : avec la bascule J+1, un évènement précédemment
        # sélectionné peut disparaître des options (il passe dans l'historique)
        # → purge de la sélection périmée pour éviter la StreamlitAPIException
        if st.session_state.get("sel_evt_exist") not in labels_evts:
            st.session_state.pop("sel_evt_exist", None)
        choix_evt = st.selectbox("📋 Sélectionner un évènement à venir", labels_evts, key="sel_evt_exist")

        event_id = None
        lieu_event = ""
        date_event = date.today()
        type_event = TYPES_EVENEMENTS[0]

        if choix_evt != "-- Créer un nouvel évènement --":
            event_id = options_evts[choix_evt]
            ev_details = c.execute("SELECT date_evenement, type_evenement, lieu FROM evenements WHERE id=?", (event_id,)).fetchone()
            date_event = safe_date(ev_details[0])
            type_event = ev_details[1]
            lieu_event = ev_details[2]
            date_affichee = date_event.strftime('%d/%m/%Y') if date_event else "⚠️ illisible"
            st.info(f"📅 Date : {date_affichee} | ⛪ Type : {type_event} | 📍 Lieu : {lieu_event or 'Non défini'}")
            if rouvrir_id and event_id == rouvrir_id:
                st.warning("✏️ Mode correction : cette séance est déjà passée. Vos modifications seront enregistrées dans l'historique.")
        else:
            c1, c2, c3 = st.columns(3)
            with c1: date_event = st.date_input("📅 Date", value=date.today(), key="date_suivi_eq")
            with c2: type_event = st.selectbox("⛪ Type", TYPES_EVENEMENTS, key="type_suivi_eq")
            with c3: lieu_event = st.text_input("📍 Lieu", key="lieu_suivi_eq")

        dernier_event_en_memoire = st.session_state.get("dernier_event_vu")
        if event_id != dernier_event_en_memoire:
            cles_a_supprimer = [k for k in st.session_state.keys() if k.startswith("radio_membre_")]
            for k in cles_a_supprimer:
                del st.session_state[k]
            st.session_state["dernier_event_vu"] = event_id

        with st.form("form_suivi_presences"):
            date_affichee = date_event.strftime('%d/%m/%Y') if date_event else "⚠️ date non définie"
            st.markdown(f"**Participation de l'équipe pour le {date_affichee} ({type_event}) :**")
            st.caption("💡 Cochez 'Présent spirituel' pour ceux qui participent à l'évènement depuis chez eux. Les réponses arrivées via les liens des membres sont déjà pré-cochées.")

            # Une seule requête au lieu d'une par membre (N+1)
            existants = {}
            if event_id:
                existants = dict(c.execute("SELECT membre_id, statut FROM suivi_presences WHERE evenement_id=?", (event_id,)).fetchall())

            statuts = {}
            for m in membres_actifs:
                db_statut = existants.get(m[0])
                if db_statut not in ("physique", "spirituel", "a_contacter"):
                    db_statut = "a_contacter"
                widget_key = f"radio_membre_{m[0]}"
                if widget_key not in st.session_state:
                    st.session_state[widget_key] = db_statut

                statuts[m[0]] = st.radio(
                    f"{m[1]} {m[2]}",
                    ["physique", "spirituel", "a_contacter"],
                    format_func=lambda x: {"physique": "🟢 Présent physiquement", "spirituel": "🟡 Présent spirituellement (à distance)", "a_contacter": "⚪ Sans nouvelles"}[x],
                    key=widget_key,
                    horizontal=True
                )

            col_btn1, col_btn2 = st.columns(2)
            with col_btn1:
                submitted = st.form_submit_button("💾 Enregistrer la communion", width="stretch")
            with col_btn2:
                clear = st.form_submit_button("🗑️ Effacer cette séance", width="stretch")

            if submitted:
                if event_id:
                    c.execute("UPDATE evenements SET lieu=? WHERE id=?", (lieu_event, event_id))
                else:
                    if not date_event:
                        st.session_state["flash_warning"] = "Impossible de créer l'évènement : aucune date valide."
                        st.rerun()
                    c.execute("INSERT INTO evenements (equipe_id, type_evenement, date_evenement, lieu, auteur_nom) VALUES (?, ?, ?, ?, ?)",
                              (equipe_id, type_event, date_event.isoformat(), lieu_event, st.session_state.get('username')))
                    event_id = c.lastrowid
                    c.execute("INSERT OR IGNORE INTO evenement_equipes (evenement_id, equipe_id) VALUES (?, ?)", (event_id, equipe_id))

                # Ne supprimer que les présences des membres de CETTE équipe
                c.execute('''DELETE FROM suivi_presences
                             WHERE evenement_id=?
                               AND membre_id IN (SELECT id FROM membres WHERE equipe_id=?)''',
                          (event_id, equipe_id))
                for m_id, statut in statuts.items():
                    c.execute("INSERT INTO suivi_presences (membre_id, evenement_id, statut) VALUES (?, ?, ?)", (m_id, event_id, statut))
                commit_and_sync()
                st.session_state.pop('rouvrir_evt_id', None)
                st.session_state["flash_success"] = "Communion de l'équipe enregistrée avec succès ! ✅"
                st.rerun()

            if clear:
                if not event_id:
                    st.warning("Aucune séance enregistrée à effacer pour le moment.")
                else:
                    c.execute('''DELETE FROM suivi_presences
                                 WHERE evenement_id=? AND membre_id IN (SELECT id FROM membres WHERE equipe_id=?)''',
                              (event_id, equipe_id))
                    c.execute("DELETE FROM evenement_equipes WHERE evenement_id=? AND equipe_id=?", (event_id, equipe_id))
                    restantes = c.execute("SELECT COUNT(*) FROM evenement_equipes WHERE evenement_id=?", (event_id,)).fetchone()[0]
                    if restantes == 0:
                        c.execute("DELETE FROM evenements WHERE id=?", (event_id,))
                    commit_and_sync()
                    st.session_state.pop('rouvrir_evt_id', None)
                    st.session_state["flash_warning"] = "Séance effacée."
                    st.rerun()

    st.markdown("---")
    st.subheader("📊 Historique et Engagement")
    filtre_type = st.selectbox("Filtrer par type d'évènement", ["Tous"] + TYPES_EVENEMENTS, key="filtre_hist_eq")
    afficher_historique_suivi(equipe_id, filtre_type)


def afficher_etat_presences_globales(equipe_id):
    st.markdown('<h3 style="color:#1A237E;">📊 État de l\'engagement spirituel (Croisement par évènement)</h3>', unsafe_allow_html=True)

    annee_actuelle, _, _ = get_periode_pastorale()
    choix_annee = st.selectbox("Année pastorale", [annee_actuelle, annee_actuelle - 1, annee_actuelle - 2],
                               format_func=lambda x: f"Sept {x} - Août {x+1}", key="sel_annee_eq_globale")

    debut_periode = date(choix_annee, 9, 1)
    fin_periode = date(choix_annee + 1, 8, 31)

    if est_cloture('equipe', equipe_id, choix_annee):
        st.success("✅ Cette année pastorale est clôturée et archivée.")
    elif choix_annee == annee_actuelle and date.today().month in [6, 7, 8]:
        if st.button("🔒 Clôturer et archiver cette année", key="cloturer_eq"):
            cloturer_periode('equipe', equipe_id, choix_annee, st.session_state.get('username'))
            st.session_state["flash_success"] = "Année clôturée ! Les données sont figées."
            st.rerun()

    membres = c.execute("SELECT nom, prenom FROM membres WHERE equipe_id=? AND statut='actif' ORDER BY nom", (equipe_id,)).fetchall()
    if not membres:
        return st.info("Aucun membre actif dans l'équipe.")

    # Filtre sur l'équipe du MEMBRE (les réponses des autres équipes invitées
    # polluaient les statistiques sur les évènements partagés)
    presences = c.execute('''
        SELECT m.nom, m.prenom, e.type_evenement, sp.statut
        FROM suivi_presences sp
        JOIN evenements e ON sp.evenement_id = e.id
        JOIN membres m ON sp.membre_id = m.id
        WHERE m.equipe_id = ? AND e.date_evenement >= ? AND e.date_evenement <= ?
    ''', (equipe_id, debut_periode.isoformat(), fin_periode.isoformat())).fetchall()

    if not presences:
        return st.info(f"Aucune présence enregistrée pour la période de Sept {choix_annee} à Août {choix_annee+1}.")

    df = pd.DataFrame(presences, columns=["Nom", "Prenom", "Type", "Statut"])
    df['Est_Engage'] = df['Statut'].isin(['physique', 'spirituel']).astype(int)

    stats = df.groupby(['Nom', 'Prenom', 'Type'])['Est_Engage'].agg(['sum', 'count']).reset_index()
    stats.columns = ['Nom', 'Prenom', 'Type', 'Engage', 'Total']
    stats['Taux'] = (stats['Engage'] / stats['Total'] * 100).round(1)

    pivot = stats.pivot_table(index=['Nom', 'Prenom'], columns='Type', values='Taux', aggfunc='first')
    for t in TYPES_EVENEMENTS:
        if t not in pivot.columns: pivot[t] = 0.0
    pivot = pivot[TYPES_EVENEMENTS].fillna(0)

    pivot['Taux global'] = df.groupby(['Nom', 'Prenom'])['Est_Engage'].mean() * 100
    pivot = pivot.reset_index()

    # Membres actifs sans présence inclus (affichés à 0 %)
    membres_affiches = set(zip(pivot['Nom'], pivot['Prenom']))
    lignes_manquantes = [
        {'Nom': nom, 'Prenom': prenom, **{t: 0.0 for t in TYPES_EVENEMENTS}, 'Taux global': 0.0}
        for nom, prenom in membres if (nom, prenom) not in membres_affiches
    ]
    if lignes_manquantes:
        pivot = pd.concat([pivot, pd.DataFrame(lignes_manquantes)], ignore_index=True)

    pivot['Membres'] = pivot['Nom'] + ' ' + pivot['Prenom']
    pivot = pivot.drop(columns=['Nom', 'Prenom'])
    pivot.insert(0, 'N°', range(1, len(pivot) + 1))

    colonnes_finales = ['N°', 'Membres'] + TYPES_EVENEMENTS + ['Taux global']
    pivot = pivot[colonnes_finales].round(1)

    # Taux d'équipe calculés depuis les données brutes (pas de moyenne des moyennes)
    taux_equipe = {'N°': '', 'Membres': "📊 Taux d'engagement équipe"}
    for t in TYPES_EVENEMENTS:
        sous_df = df[df['Type'] == t]
        taux_equipe[t] = round(sous_df['Est_Engage'].mean() * 100, 1) if len(sous_df) else 0.0
    taux_equipe['Taux global'] = round(df['Est_Engage'].mean() * 100, 1)

    df_affichage = pivot.copy()
    df_affichage['N°'] = df_affichage['N°'].astype(str)   # v7.18.3 — « N° » uniforme : les entiers et le '' du bilan ne cohabitent plus (fin de l'alerte Arrow)
    for col in TYPES_EVENEMENTS + ['Taux global']: df_affichage[col] = df_affichage[col].apply(lambda x: f"{x:.1f}%")

    df_ligne_equipe = pd.DataFrame([taux_equipe])
    for col in TYPES_EVENEMENTS + ['Taux global']: df_ligne_equipe[col] = df_ligne_equipe[col].apply(lambda x: f"{x:.1f}%")

    df_final = pd.concat([df_affichage, df_ligne_equipe], ignore_index=True)
    st.dataframe(df_final, hide_index=True, width="stretch")

    st.markdown("---")
    st.markdown("### 📥 Générer les rapports d'activité")
    df_excel_complet = pd.concat([pivot, pd.DataFrame([taux_equipe])], ignore_index=True)

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        st.markdown("**🏢 Rapport de l'équipe**")
        out_team = io.BytesIO()
        with pd.ExcelWriter(out_team, engine='openpyxl') as w: df_excel_complet.to_excel(w, index=False, sheet_name="Bilan Equipe")
        out_team.seek(0)
        st.download_button(label="📥 Télécharger le bilan de l'équipe", data=out_team, file_name=f"bilan_equipe_Sept{choix_annee}.xlsx", key="dl_team_report", width="stretch")

    with col_btn2:
        st.markdown("**👤 Rapport individuel**")
        noms_membres = ["-- Sélectionner --"] + [f"{m[0]} {m[1]}" for m in membres]
        choix_membre = st.selectbox("Choisir un membre", noms_membres, key="select_indiv_report")
        if choix_membre != noms_membres[0]:
            df_indiv = pivot[pivot['Membres'] == choix_membre].copy()
            out_indiv = io.BytesIO()
            with pd.ExcelWriter(out_indiv, engine='openpyxl') as w: df_indiv.to_excel(w, index=False, sheet_name=f"Bilan {choix_membre.split()[0]}")
            out_indiv.seek(0)
            st.download_button(label=f"📥 Télécharger le bilan de {choix_membre.split()[0]}", data=out_indiv,
                               file_name=f"bilan_{choix_membre.replace(' ', '_')}_Sept{choix_annee}.xlsx", key="dl_indiv_report", width="stretch")


def afficher_etat_presences_paroisse(paroisse_id):
    st.markdown('<h3 style="color:#1A237E;">📊 État de l\'engagement spirituel (Vue Paroisse)</h3>', unsafe_allow_html=True)

    annee_actuelle, _, _ = get_periode_pastorale()
    choix_annee = st.selectbox("Année pastorale", [annee_actuelle, annee_actuelle - 1, annee_actuelle - 2],
                               format_func=lambda x: f"Sept {x} - Août {x+1}", key="sel_annee_par_globale")

    debut_periode = date(choix_annee, 9, 1)
    fin_periode = date(choix_annee + 1, 8, 31)

    if est_cloture('paroisse', paroisse_id, choix_annee):
        st.success("✅ Cette année pastorale est clôturée et archivée pour la paroisse.")
    elif choix_annee == annee_actuelle and date.today().month in [6, 7, 8]:
        if st.button("🔒 Clôturer et archiver cette année (Paroisse)", key="cloturer_par"):
            cloturer_periode('paroisse', paroisse_id, choix_annee, st.session_state.get('username'))
            st.session_state["flash_success"] = "Année clôturée !"
            st.rerun()

    presences = c.execute('''
        SELECT COALESCE(eq.nom_equipe, 'Événement Paroisse') as Equipe, e.type_evenement, sp.statut
        FROM suivi_presences sp
        JOIN membres m ON sp.membre_id = m.id
        JOIN evenements e ON sp.evenement_id = e.id
        LEFT JOIN evenement_equipes ee ON e.id = ee.evenement_id AND ee.equipe_id = m.equipe_id
        LEFT JOIN equipes eq ON ee.equipe_id = eq.id
        WHERE (e.paroisse_id = ? OR eq.paroisse_id = ?) AND e.date_evenement >= ? AND e.date_evenement <= ?
    ''', (paroisse_id, paroisse_id, debut_periode.isoformat(), fin_periode.isoformat())).fetchall()

    if not presences:
        return st.info(f"Aucune présence enregistrée pour la période de Sept {choix_annee} à Août {choix_annee+1}.")

    df = pd.DataFrame([p[:3] for p in presences], columns=["Equipe", "Type", "Statut"])
    df['Est_Engage'] = df['Statut'].isin(['physique', 'spirituel']).astype(int)

    stats = df.groupby(['Equipe', 'Type'])['Est_Engage'].agg(['sum', 'count']).reset_index()
    stats.columns = ['Equipe', 'Type', 'Engage', 'Total']
    stats['Taux'] = (stats['Engage'] / stats['Total'] * 100).round(1)

    pivot = stats.pivot_table(index='Equipe', columns='Type', values='Taux', aggfunc='first')
    for t in TYPES_EVENEMENTS:
        if t not in pivot.columns: pivot[t] = 0.0
    pivot = pivot[TYPES_EVENEMENTS].fillna(0)

    pivot['Taux global'] = df.groupby('Equipe')['Est_Engage'].mean().mul(100)
    pivot = pivot.reset_index()

    # Équipes sans présence incluses (affichées à 0 %)
    equipes_paroisse = [r[0] for r in c.execute(
        "SELECT nom_equipe FROM equipes WHERE paroisse_id=? ORDER BY nom_equipe", (paroisse_id,)).fetchall()]
    equipes_affichees = set(pivot['Equipe'])
    lignes_manquantes = [
        {'Equipe': eq, **{t: 0.0 for t in TYPES_EVENEMENTS}, 'Taux global': 0.0}
        for eq in equipes_paroisse if eq not in equipes_affichees
    ]
    if lignes_manquantes:
        pivot = pd.concat([pivot, pd.DataFrame(lignes_manquantes)], ignore_index=True)

    pivot.insert(0, 'N°', range(1, len(pivot) + 1))
    colonnes_finales = ['N°', 'Equipe'] + TYPES_EVENEMENTS + ['Taux global']
    pivot = pivot[colonnes_finales].round(1)

    taux_paroisse = {'N°': '', 'Equipe': "📊 Taux d'engagement Paroisse"}
    for t in TYPES_EVENEMENTS:
        sous_df = df[df['Type'] == t]
        taux_paroisse[t] = round(sous_df['Est_Engage'].mean() * 100, 1) if len(sous_df) else 0.0
    taux_paroisse['Taux global'] = round(df['Est_Engage'].mean() * 100, 1)

    df_affichage = pivot.copy()
    df_affichage['N°'] = df_affichage['N°'].astype(str)   # v7.18.3 — « N° » uniforme : les entiers et le '' du bilan ne cohabitent plus (fin de l'alerte Arrow)
    for col in TYPES_EVENEMENTS + ['Taux global']: df_affichage[col] = df_affichage[col].apply(lambda x: f"{x:.1f}%")

    df_ligne_paroisse = pd.DataFrame([taux_paroisse])
    for col in TYPES_EVENEMENTS + ['Taux global']: df_ligne_paroisse[col] = df_ligne_paroisse[col].apply(lambda x: f"{x:.1f}%")

    df_final = pd.concat([df_affichage, df_ligne_paroisse], ignore_index=True)
    st.dataframe(df_final, hide_index=True, width="stretch")

    out = io.BytesIO()
    with pd.ExcelWriter(out, engine='openpyxl') as w:
        pd.concat([pivot, pd.DataFrame([taux_paroisse])], ignore_index=True).to_excel(w, index=False, sheet_name="Bilan Paroisse")
    out.seek(0)
    st.download_button("📥 Télécharger le bilan de la paroisse", data=out,
                       file_name=f"bilan_paroisse_Sept{choix_annee}.xlsx", key="dl_par_report", width="stretch")


def afficher_historique_paroisse(paroisse_id, filtre_type="Tous"):
    # BASCULE : strictement passé (< aujourd'hui), cohérent avec l'historique équipe
    query = '''SELECT e.id, e.date_evenement, e.type_evenement, e.lieu, GROUP_CONCAT(DISTINCT eq.nom_equipe) as noms_equipes,
               COUNT(DISTINCT CASE WHEN sp.statut='physique' THEN sp.membre_id END),
               COUNT(DISTINCT CASE WHEN sp.statut='spirituel' THEN sp.membre_id END),
               COUNT(DISTINCT CASE WHEN sp.statut='a_contacter' THEN sp.membre_id END)
               FROM evenements e
               JOIN evenement_equipes ee ON e.id = ee.evenement_id
               JOIN equipes eq ON ee.equipe_id = eq.id
               LEFT JOIN suivi_presences sp ON e.id = sp.evenement_id
               WHERE eq.paroisse_id = ? AND e.date_evenement < ? '''
    params = [paroisse_id, date.today().isoformat()]
    if filtre_type != "Tous":
        query += " AND e.type_evenement = ?"
        params.append(filtre_type)
    query += " GROUP BY e.id ORDER BY e.date_evenement DESC LIMIT 20"

    for ev in c.execute(query, params).fetchall():
        d_ev = safe_date(ev[1])
        if not d_ev: continue
        nb_p, nb_e, nb_a = ev[5] or 0, ev[6] or 0, ev[7] or 0
        total = nb_p + nb_e + nb_a
        taux = (nb_p / total * 100) if total > 0 else 0
        couleur = "green" if taux >= 75 else "orange" if taux >= 50 else "red"
        icone = {"Prière mensuelle": "🧎", "Prière commune": "🙏", "Prière spéciale": "✨", "Pèlerinage": "🚶‍♂️", "Réunion": "🤝", "Autre": "📌"}.get(ev[2], "📅")

        with st.expander(f"{icone} {d_ev.strftime('%d/%m/%Y')} - {ev[2]} ({ev[4] or '—'}) | ✅ {nb_p} ⚠️ {nb_e} ❌ {nb_a}"):
            st.markdown(f"**Taux de présence :** :{couleur}[{taux:.0f}%]")
            for statut, label in [('physique', '✅ Présents physiques'), ('spirituel', '🟡 Présents spirituels'), ('a_contacter', '⚪ Sans nouvelles')]:
                rows = c.execute('''SELECT m.nom, m.prenom, eq.nom_equipe FROM membres m
                                    JOIN suivi_presences sp ON m.id=sp.membre_id
                                    JOIN equipes eq ON m.equipe_id=eq.id
                                    WHERE sp.evenement_id=? AND sp.statut=?''', (ev[0], statut)).fetchall()
                if rows:
                    st.write(f"{label} : " + ", ".join([f"{r[0]} {r[1]} ({r[2]})" for r in rows]))


def afficher_page_reponse_membre(event_id):
    st.caption("🔒 En saisissant votre identifiant, vous acceptez que vos données de présence soient enregistrées par les responsables de votre équipe.")
    st.markdown("<h2 style='text-align:center; color:#1A237E; font-size: 1.5rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;'>📿 Réponse de Communion</h2>", unsafe_allow_html=True)

    try:
        event_id = int(event_id)
    except (ValueError, TypeError):
        st.error("Lien invalide.")
        return

    evt = c.execute("SELECT type_evenement, date_evenement, lieu FROM evenements WHERE id=?", (event_id,)).fetchone()
    if not evt:
        st.error("Cet événement n'existe pas.")
        return

    date_evt = safe_date(evt[1])
    st.markdown(f"""
    <div style="background-color:#f3e5f5; padding:20px; border-radius:10px; text-align:center; margin-bottom:30px;">
        <h3 style="color:#4A148C; margin-bottom:10px;">{evt[0]}</h3>
        <p style="font-size:1.1rem; color:#1A237E; margin:5px 0;">📅 {date_evt.strftime('%d/%m/%Y') if date_evt else 'Date inconnue'}</p>
        <p style="font-size:1.1rem; color:#1A237E; margin:5px 0;">📍 {evt[2] or 'Lieu non défini'}</p>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.get('event_id_verifie') != event_id:
        st.session_state['membre_verifie'] = False
        st.session_state['membre_info'] = None
        st.session_state['membre_a_repondu'] = False
        st.session_state['event_id_verifie'] = event_id

    # --- ÉTAPE 1 : VÉRIFICATION ---
    if not st.session_state.get('membre_verifie', False):
        st.markdown("**Entrez votre numéro de membre (MatLoc) :**")
        col1, col2 = st.columns([2, 1])
        with col1:
            matloc_saisi = st.text_input("MatLoc", placeholder="Ex: GBA-A1B2C", label_visibility="collapsed").upper().strip()
        with col2:
            st.write("")
            bouton_verifier = st.button("Vérifier", width="stretch")

        if bouton_verifier and matloc_saisi:
            membre = c.execute("""
                SELECT m.id, m.nom, m.prenom
                FROM membres m
                JOIN evenement_equipes ee ON m.equipe_id = ee.equipe_id
                WHERE m.matloc = ? AND ee.evenement_id = ? AND m.statut = 'actif'
            """, (matloc_saisi, event_id)).fetchone()

            if not membre:
                st.error("❌ MatLoc inconnu ou vous ne faites pas partie d'une équipe invitée à cet événement.")
            else:
                st.session_state['membre_verifie'] = True
                st.session_state['membre_info'] = membre
                st.session_state['membre_matloc'] = matloc_saisi
                st.rerun()

    # --- ÉTAPE 2 : LE CHOIX ---
    else:
        membre = st.session_state.get('membre_info')
        if not membre:
            st.session_state['membre_verifie'] = False
            st.rerun()
            return

        st.success(f"Bonjour **{membre[1]} {membre[2]}** ! Comment vous joignez-vous à nous ?")

        deja_repondu = c.execute("SELECT statut FROM suivi_presences WHERE membre_id=? AND evenement_id=?",
                                 (membre[0], event_id)).fetchone()
        index_defaut = 1 if (deja_repondu and deja_repondu[0] == 'spirituel') else 0

        choix = st.radio(
            "Votre engagement :",
            ["physique", "spirituel"],
            format_func=lambda x: {"physique": "🟢 Je serai présent physiquement", "spirituel": "🟡 Je prierai de chez moi (Spirituel)"}[x],
            index=index_defaut,
            horizontal=False
        )

        if st.button("✅ Confirmer ma réponse", width="stretch", type="primary"):
            if deja_repondu:
                c.execute("UPDATE suivi_presences SET statut=? WHERE membre_id=? AND evenement_id=?", (choix, membre[0], event_id))
            else:
                c.execute("INSERT INTO suivi_presences (membre_id, evenement_id, statut) VALUES (?, ?, ?)", (membre[0], event_id, choix))
            commit_and_sync()
            st.session_state['membre_a_repondu'] = True

        if st.session_state.get('membre_a_repondu'):
            if choix == "physique":
                st.balloons()
                st.success("À bientôt en communion physique ! 🙏")
            else:
                st.snow()
                st.success("Merci pour votre communion spirituelle, nous nous unirons à vous ! 🙏")

            # Pont vers l'Espace de Prière (avec matloc du membre)
            st.markdown("---")
            lien_espace = f"{URL_ESPACE_SPIRITUEL}/?espace=1&matloc={st.session_state.get('membre_matloc', '')}"
            st.markdown(f"""
            <div style="text-align: center; margin-top: 30px; padding: 20px; background: #f3e5f5; border-radius: 15px;">
                <p style="font-size: 1.1rem; color: #4527a0; font-weight: bold;">Découvrez les ressources de la semaine</p>
                <a href="{lien_espace}" target="_blank"
                   style="background-color: #4527a0; color: white; padding: 12px 30px; text-decoration: none; border-radius: 30px; font-weight: bold; display: inline-block; font-size: 1.1rem; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    🕊️ Accéder à l'Espace de Prière
                </a>
            </div>
            """, unsafe_allow_html=True)

# --- v7.7.9 : le bloc feuillet est un FRAGMENT. Les interactions
# (changement de section, enregistrement) ne redessinent QUE ce bloc :
# la page ne remonte plus en haut à chaque cochage. ---
try:
    _dec_frag = st.fragment
except AttributeError:
    def _dec_frag(f):
        return f

# Sections du feuillet mensuel (ordre, titre par défaut) — CONSTANTE module
SECTIONS_FEUILLET = [
    (2, "Éditorial"), (3, "Vivre en mouvement"), (4, "Célébrons en équipe"),
    (5, "Prière à l'Esprit-Saint"), (6, "Invocation à Marie"),
    (7, "À l'écoute de la Parole de Dieu"), (8, "Réflexion sur la Parole"),
    (9, "Réflexion pour notre vie"), (10, "Prière de Louange et d'Intercession"),
    (11, "Salve Regina"), (12, "Envoi en mission"),
]


@_dec_frag
def _bloc_feuillet_diocese(themes, MOIS_NOMS):
    """FRAGMENT du feuillet mensuel (saisie diocèse, zone « 1. »).
    Une section peut impliquer PLUSIEURS lecteurs (multiselect) : la valeur
    stockée est une chaîne « R,1,T ». L'ancienne valeur « tous » reste lue.
    Les marqueurs R. / T. / 1. / 2. / 3. DU TEXTE restent la référence
    ligne par ligne pour le futur pupitre."""
    LIBELLES_LECTEURS = {"T": "Tous ensemble", "R": "Responsable",
                         "1": "1er lecteur", "2": "2e lecteur", "3": "Chantre"}
    _ordre_canonique = ["R", "1", "2", "3", "T"]

    _annees_fe = [t[1] for t in themes] or [get_periode_pastorale()[0]]
    _annee_fe = st.selectbox("Année pastorale du feuillet", _annees_fe, key="fe_annee")
    _mois_fe_lbl = st.selectbox("Mois pastoral du feuillet", MOIS_NOMS, key="fe_mois")
    _mois_fe = MOIS_NOMS.index(_mois_fe_lbl) + 1

    # v7.8.14 — MIGRATION PHOTOS (une fois par session) : 3 colonnes ajoutées à
    # feuillet_sections — image_titre (photo de la BANDE du titre) + image_url2
    # et pos_image2 (2e photo du corps). L'ancien schéma reste lisible.
    if "fe_mig_7814" not in st.session_state:
        st.session_state["fe_mig_7814"] = True
        for _alt in ("ALTER TABLE feuillet_sections ADD COLUMN image_titre TEXT",
                     "ALTER TABLE feuillet_sections ADD COLUMN image_url2 TEXT",
                     "ALTER TABLE feuillet_sections ADD COLUMN pos_image2 TEXT"):
            try:
                c.execute(_alt)
                commit_and_sync()
            except Exception:
                pass

    # v7.8.14 — positions des photos du CORPS (la position « centrée » de
    # v7.8.11 disparaît) + correspondance des anciennes valeurs stockées.
    _POS_COINS = ("haut_droite", "haut_gauche", "bas_droite", "bas_gauche")
    _POS_LEGACY = {"haut": "haut_gauche", "droite": "haut_droite", "gauche": "haut_gauche"}

    def _pos_img_stockee(v):
        _v = (str(v).strip() if v else "")
        if _v in _POS_COINS:
            return _v
        return _POS_LEGACY.get(_v)

    try:
        _secs_fe = {r[0]: r for r in c.execute(
            """SELECT ordre, titre, contenu, lecteur, image_url, pos_image,
                      image_titre, image_url2, pos_image2 FROM feuillet_sections
               WHERE annee_debut=? AND mois=?""", (_annee_fe, _mois_fe)).fetchall()}
    except Exception:
        # replis : ancien schéma avec/sans pos_image (lignes complétées à 9 cases)
        try:
            _secs_fe = {r[0]: r + (None, None, None) for r in c.execute(
                """SELECT ordre, titre, contenu, lecteur, image_url, pos_image FROM feuillet_sections
                   WHERE annee_debut=? AND mois=?""", (_annee_fe, _mois_fe)).fetchall()}
        except Exception:
            try:
                _secs_fe = {r[0]: r + (None, None, None, None) for r in c.execute(
                    """SELECT ordre, titre, contenu, lecteur, image_url FROM feuillet_sections
                       WHERE annee_debut=? AND mois=?""", (_annee_fe, _mois_fe)).fetchall()}
            except Exception:
                _secs_fe = {}

    # Selectbox sur la VALEUR STABLE (l'ordre, un entier). Le badge ✅/⬜ est
    # de l'affichage pur (format_func) : aucune extraction depuis un libellé.
    _titres_fe = dict(SECTIONS_FEUILLET)
    _ord_fe = st.selectbox(
        "Section à saisir",
        [o for o, _t in SECTIONS_FEUILLET],
        key="fe_section",
        format_func=lambda o: f"{'✅' if o in _secs_fe else '⬜'} {o}. {_titres_fe[o]}")

    # v7.8.10 — CORRECTION FACILITÉE : chaque triplet (année, mois, section)
    # possède SES PROPRES clés de widget. Le texte déjà enregistré est donc
    # TOUJOURS rechargé depuis la base à l'affichage : sélectionner une
    # section au vert ✅ montre immédiatement son titre ET son texte — fini
    # les champs vides qui obligeaient à reprendre toute la procédure
    # (l'ancien purge systématique « fe_ordre_vu » est retiré : les clés
    # contextuelles rendent impossible le mélange de valeurs).
    _ctx_fe = f"{_annee_fe}_{_mois_fe}_{_ord_fe}"

    _titre_def_fe = _titres_fe[_ord_fe]
    _ex_fe = _secs_fe.get(_ord_fe)

    def _parser_lecteurs(v):
        if not v:
            return []
        _codes = [x.strip() for x in str(v).split(",") if x.strip()]
        _codes = ["T" if x == "tous" else x for x in _codes]
        return [x for x in _codes if x in LIBELLES_LECTEURS]

    with st.form("form_feuillet_section"):
        _titre_fe = st.text_input("Titre de la section",
                                  value=(_ex_fe[1] if _ex_fe and _ex_fe[1] else _titre_def_fe),
                                  key=f"fe_titre_{_ctx_fe}")
        _contenu_fe = st.text_area("Contenu (texte du feuillet)", height=160,
                                   value=(_ex_fe[2] or "") if _ex_fe else "",
                                   key=f"fe_contenu_{_ctx_fe}")
        st.caption("🗣️ Cochez TOUS les lecteurs impliqués dans cette section "
                   "(les marqueurs R. / T. / 1. / 2. / 3. du texte font foi ligne par ligne).")
        _lecteurs_sel = st.multiselect(
            "Lecteurs impliqués (marge du feuillet)",
            _ordre_canonique,
            default=_parser_lecteurs(_ex_fe[3]) if _ex_fe else [],
            format_func=lambda x: LIBELLES_LECTEURS.get(x, x),
            key=f"fe_lecteurs_{_ctx_fe}")
        # v7.8.14 — PHOTOS SELON LA NOUVELLE SPÉCIFICATION (remplace le choix
        # « centrée / droite / gauche » de v7.8.11, jugé problématique) :
        #  a. photo du TITRE — la page ouvre sur une BANDE : le titre occupe les
        #     ¾ à gauche, la photo le quart restant à l'extrême droite ;
        #  b. photos du CORPS — 2 maximum, chacune en haut gauche/droite ou bas
        #     gauche/droite (~¼ de page), texte habillé, proportions d'origine.
        st.caption("🖼️ **a. Photo du titre** : bande du titre — titre sur les ¾ à gauche, "
                   "photo sur le quart droit (sans photo : emplacement pointillé 📷). "
                   "**b. Photos du corps** : 2 maximum, en haut/bas à gauche/droite "
                   "(~¼ de page, texte habillé, proportions conservées).")
        _img_titre_fe = st.text_input(
            "🖼️ Photo du TITRE — bande du titre (imgbb — facultatif)",
            value=(_ex_fe[6] or "") if _ex_fe and len(_ex_fe) > 6 and _ex_fe[6] else "",
            key=f"fe_imgtitre_{_ctx_fe}")
        _img_fe = st.text_input("🔗 Photo du CORPS n°1 (imgbb — facultatif)",
                                value=(_ex_fe[4] or "") if _ex_fe else "",
                                key=f"fe_img_{_ctx_fe}")
        _pos_lbl_fe = {"haut_droite": "🡕 Haut droite",
                       "haut_gauche": "🡖 Haut gauche",
                       "bas_droite": "🡘 Bas droite",
                       "bas_gauche": "🡗 Bas gauche"}
        _pos_def_fe = _pos_img_stockee(_ex_fe[5]) if _ex_fe and len(_ex_fe) > 5 else None
        _pos_img_fe = st.selectbox(
            "↗️ Position de la photo du corps n°1",
            list(_pos_lbl_fe),
            index=(list(_pos_lbl_fe).index(_pos_def_fe) if _pos_def_fe in _POS_COINS else 0),
            format_func=lambda x: _pos_lbl_fe[x], key=f"fe_pos_{_ctx_fe}")
        _img2_fe = st.text_input(
            "🔗 Photo du CORPS n°2 (facultatif — 2 maximum dans le texte)",
            value=(_ex_fe[7] or "") if _ex_fe and len(_ex_fe) > 7 and _ex_fe[7] else "",
            key=f"fe_img2_{_ctx_fe}")
        _pos2_def_fe = _pos_img_stockee(_ex_fe[8]) if _ex_fe and len(_ex_fe) > 8 else None
        _pos2_img_fe = st.selectbox(
            "↘️ Position de la photo du corps n°2",
            list(_pos_lbl_fe),
            index=(list(_pos_lbl_fe).index(_pos2_def_fe) if _pos2_def_fe in _POS_COINS else 3),
            format_func=lambda x: _pos_lbl_fe[x], key=f"fe_pos2_{_ctx_fe}")
        if st.form_submit_button("💾 Enregistrer cette section", width="stretch"):
            _lecteur_st = (",".join(sorted(set(_lecteurs_sel), key=_ordre_canonique.index))
                           if _lecteurs_sel else None)
            if _ex_fe:
                c.execute("""UPDATE feuillet_sections SET titre=?, contenu=?, lecteur=?, image_url=?, pos_image=?,
                             image_titre=?, image_url2=?, pos_image2=?
                             WHERE annee_debut=? AND mois=? AND ordre=?""",
                          (_titre_fe.strip(), _contenu_fe.strip(), _lecteur_st,
                           _img_fe.strip() or None, _pos_img_fe,
                           _img_titre_fe.strip() or None,
                           _img2_fe.strip() or None, _pos2_img_fe,
                           _annee_fe, _mois_fe, _ord_fe))
            else:
                c.execute("""INSERT INTO feuillet_sections (annee_debut, mois, ordre, titre, contenu, lecteur, image_url, pos_image, image_titre, image_url2, pos_image2)
                             VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                          (_annee_fe, _mois_fe, _ord_fe, _titre_fe.strip(), _contenu_fe.strip(),
                           _lecteur_st, _img_fe.strip() or None, _pos_img_fe,
                           _img_titre_fe.strip() or None,
                           _img2_fe.strip() or None, _pos2_img_fe))
            commit_and_sync()
            st.success(f"Section « {_titre_fe.strip()} » enregistrée ! ✅")

    # ---------- ♻️ SAISIE UNIQUE (v7.8.7) ----------
    # Certaines rubriques ne changent PAS d'un mois à l'autre : le « Salve
    # Regina » d'octobre est identique à celui de septembre (idem Prière à
    # l'Esprit-Saint, Invocation à Marie…). Ce bouton reprend la DERNIÈRE
    # saisie connue de cette section (mois précédents, années antérieures) :
    # ces textes se saisissent UNE fois, puis se recopient d'un clic.
    if st.session_state.pop("fe_reprise_ok", None):
        st.success("Texte du mois précédent repris : vérifiez-le, ajustez si "
                   "besoin, puis enregistrez la section. ✅")
    if not _ex_fe:
        _prev_fe = None
        # v7.8.14 — ordre de lecture stabilisé :
        # 0 titre · 1 contenu · 2 lecteur · 3 image_url · 4 pos_image ·
        # 5 image_titre · 6 image_url2 · 7 pos_image2 · 8 annee_debut · 9 mois
        try:
            _prev_fe = c.execute(
                """SELECT titre, contenu, lecteur, image_url, pos_image,
                          image_titre, image_url2, pos_image2, annee_debut, mois
                   FROM feuillet_sections
                   WHERE ordre=?
                     AND (annee_debut < ? OR (annee_debut = ? AND mois < ?))
                     AND TRIM(COALESCE(contenu, '')) != ''
                   ORDER BY annee_debut DESC, mois DESC LIMIT 1""",
                (_ord_fe, _annee_fe, _annee_fe, _mois_fe)).fetchone()
        except Exception:
            _prev_fe = None
        if _prev_fe is None:
            try:
                _r7 = c.execute(
                    """SELECT titre, contenu, lecteur, image_url, pos_image, annee_debut, mois
                       FROM feuillet_sections
                       WHERE ordre=?
                         AND (annee_debut < ? OR (annee_debut = ? AND mois < ?))
                         AND TRIM(COALESCE(contenu, '')) != ''
                       ORDER BY annee_debut DESC, mois DESC LIMIT 1""",
                    (_ord_fe, _annee_fe, _annee_fe, _mois_fe)).fetchone()
            except Exception:
                _r7 = None
            if _r7:
                _prev_fe = (_r7[0], _r7[1], _r7[2], _r7[3], _r7[4],
                            None, None, None, _r7[5], _r7[6])
        if _prev_fe:
            # Année civile d'un mois pastoral : sept.-déc. (1-4) = année de
            # début ; janv.-août (5-12) = année de début + 1.
            # v7.8.14 — CORRECTION : l'année était lue à l'index de pos_image
            # (4) au lieu de annee_debut — le rappel affichait n'importe quoi.
            _an_civ = _prev_fe[8] if _prev_fe[9] <= 4 else _prev_fe[8] + 1
            st.info(f"♻️ « {_titres_fe[_ord_fe]} » a déjà été saisi pour "
                    f"{MOIS_NOMS[_prev_fe[9]-1]} {_an_civ} — les rubriques "
                    "invariables ne se saisissent qu'UNE fois.")
            if st.button("♻️ Reprendre le texte du mois précédent",
                         key=f"reprendre_fe_{_annee_fe}_{_mois_fe}_{_ord_fe}",
                         width="stretch"):
                _ex2 = c.execute("""SELECT id FROM feuillet_sections
                                    WHERE annee_debut=? AND mois=? AND ordre=?""",
                                 (_annee_fe, _mois_fe, _ord_fe)).fetchone()
                if _ex2:
                    c.execute("""UPDATE feuillet_sections
                                 SET titre=?, contenu=?, lecteur=?, image_url=?, pos_image=?,
                                     image_titre=?, image_url2=?, pos_image2=?
                                 WHERE annee_debut=? AND mois=? AND ordre=?""",
                              (_prev_fe[0], _prev_fe[1], _prev_fe[2], _prev_fe[3], _prev_fe[4],
                               _prev_fe[5], _prev_fe[6], _prev_fe[7],
                               _annee_fe, _mois_fe, _ord_fe))
                else:
                    c.execute("""INSERT INTO feuillet_sections
                                 (annee_debut, mois, ordre, titre, contenu,
                                  lecteur, image_url, pos_image,
                                  image_titre, image_url2, pos_image2) VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                              (_annee_fe, _mois_fe, _ord_fe, _prev_fe[0],
                               _prev_fe[1], _prev_fe[2], _prev_fe[3], _prev_fe[4],
                               _prev_fe[5], _prev_fe[6], _prev_fe[7]))
                commit_and_sync()
                # v7.8.10 — purge des clés CONTEXTUELLES du triplet courant :
                # le rerun recrée les champs depuis la base (texte repris).
                # v7.8.14 — les clés des nouvelles photos sont purgées aussi.
                for _k in ("fe_titre", "fe_contenu", "fe_lecteurs", "fe_img",
                           "fe_pos", "fe_imgtitre", "fe_img2", "fe_pos2"):
                    st.session_state.pop(f"{_k}_{_ctx_fe}", None)
                st.session_state["fe_reprise_ok"] = True
                st.rerun()

    # ---------- 🎨 COUVERTURE DU LIVRET (v7.8.10) ----------
    # La couverture accompagne désormais l'alerte « 📖 Nouveau feuillet » du
    # fil d'actualité ET le livret lui-même (au-dessus du sommaire). Une
    # couverture élégante est générée automatiquement (style de l'app) ; la
    # cellule peut y insérer sa PROPRE image (lien imgbb, comme les sections).
    try:
        c.execute("""CREATE TABLE IF NOT EXISTS feuillets_couvertures (
                        annee_debut INTEGER, mois INTEGER, image_url TEXT,
                        UNIQUE(annee_debut, mois))""")
        commit_and_sync()
        _cov_fe = c.execute("""SELECT image_url FROM feuillets_couvertures
                               WHERE annee_debut=? AND mois=?""",
                            (_annee_fe, _mois_fe)).fetchone()
    except Exception:
        _cov_fe = None
    _cov_url = (_cov_fe[0] or "") if _cov_fe else ""
    with st.expander("🎨 Couverture du livret (accompagne l'alerte et le livret)"):
        st.caption("Sans image, une couverture élégante est générée automatiquement "
                   "(N° du feuillet, mois, thème de l'année). Pour personnaliser : "
                   "collez ici le lien de l'image de couverture du feuillet (imgbb).")
        # v7.8.12 — le MOIS ciblé et son état de publication sont explicites :
        # la couverture s'enregistre sur le mois resté dans le sélecteur
        # (souvent le dernier PUBLIÉ) et la cellule la cherchait ensuite à
        # l'alerte du mois suivant, non publié — d'où « l'alerte reste
        # bloquée ». Rappel : l'alerte 🔔 annonce toujours le dernier mois
        # PUBLIÉ par le diocèse (principe SAS).
        st.caption("🖼️ Mois ciblé par cette couverture : **N° " + str(_mois_fe)
                   + " · " + _mois_fe_lbl + " " + str(_annee_fe) + "**")
        try:
            _pub_cov = c.execute("""SELECT 1 FROM feuillets_publications
                                    WHERE annee_debut=? AND mois=?""",
                                 (_annee_fe, _mois_fe)).fetchone()
        except Exception:
            _pub_cov = None
        if not _pub_cov:
            _dern_cov = None
            try:
                _dern_cov = c.execute("""SELECT annee_debut, mois FROM feuillets_publications
                                         ORDER BY annee_debut DESC, mois DESC LIMIT 1""").fetchone()
            except Exception:
                _dern_cov = None
            _txt_dern_cov = ""
            if _dern_cov:
                _an_civ_d = _dern_cov[0] if _dern_cov[1] <= 4 else _dern_cov[0] + 1
                _txt_dern_cov = (" — actuellement : N° " + str(_dern_cov[1]) + " · "
                                 + MOIS_NOMS[_dern_cov[1] - 1] + " " + str(_an_civ_d))
            st.warning("⚠️ Ce feuillet n'est **pas encore publié** : l'alerte 🔔 du fil "
                       "d'actualité annonce toujours le dernier feuillet PUBLIÉ par le "
                       "diocèse" + _txt_dern_cov + ". Après « 📨 Soumettre le feuillet au "
                       "diocèse » puis validation, l'alerte passera automatiquement à ce "
                       "mois — avec sa couverture.")
        st.text_input("🔗 Lien de la couverture (imgbb — facultatif)",
                      value=_cov_url, key=f"fe_cov_{_annee_fe}_{_mois_fe}")
        if st.button("💾 Enregistrer la couverture",
                     key=f"fe_cov_btn_{_annee_fe}_{_mois_fe}"):
            c.execute("""INSERT INTO feuillets_couvertures (annee_debut, mois, image_url)
                         VALUES (?,?,?)
                         ON CONFLICT(annee_debut, mois)
                         DO UPDATE SET image_url=excluded.image_url""",
                      (_annee_fe, _mois_fe,
                       (st.session_state.get(f"fe_cov_{_annee_fe}_{_mois_fe}") or "").strip() or None))
            commit_and_sync()
            st.session_state["flash_success"] = ("🎨 Couverture enregistrée ! Elle "
                                                 "accompagne l'alerte du fil d'actualité "
                                                 "et le sommaire du livret.")
            st.rerun()

    if _secs_fe:
        st.caption(f"📋 {len(_secs_fe)} section(s) saisie(s) pour {_mois_fe_lbl} {_annee_fe} : "
                   + ", ".join(str(_o) for _o in sorted(_secs_fe)))

    # ---------- 📨 SOUMISSION DU FEUILLET AU DIOCÈSE (v7.8.6) ----------
    # RAPPEL DU FLUX : le Service Communication ne publie JAMAIS d'elle-même.
    # Soumettre = envoyer le feuillet au SAS diocèse (« 🕊️ Soumissions du
    # Service Communication » → « 🟡 En attente de validation »). Le diocèse
    # SEUL publie : c'est alors qu'une alerte « 📖 Nouveau feuillet » apparaît
    # en tête du fil d'actualité de l'Espace de Prière, et le feuillet est
    # archivé dans 🕯️ Thème → 🔭 Vue d'ensemble.
    st.markdown("---")
    _soum_fe = None
    try:
        _soum_fe = c.execute("""SELECT statut, date_soumission, date_publication_prevue FROM soumissions_comm
                                WHERE type_contenu='feuillet' AND date_evenement=? AND lieu=?
                                ORDER BY id DESC LIMIT 1""",
                             (str(_annee_fe), str(_mois_fe))).fetchone()
    except Exception:
        _soum_fe = None
    _pub_fe = None
    try:
        _pub_fe = c.execute("""SELECT date_publication FROM feuillets_publications
                               WHERE annee_debut=? AND mois=?""",
                            (_annee_fe, _mois_fe)).fetchone()
    except Exception:
        _pub_fe = None

    # v7.8.10 — REPUBLIATION D'UNE VERSION CORRIGÉE : un feuillet DÉJÀ PUBLIÉ
    # peut être corrigé section par section (leur texte s'affiche à la
    # sélection) puis RESOUMIS ; la validation du diocèse met à jour la
    # publication et l'alerte du fil. L'ancien bloc stoppait tout après la
    # première publication (les elif court-circuités faisaient disparaître le
    # bouton) : les corrections n'atteignaient jamais la communauté.
    def _soumettre_feuillet(version_corrigee=False):
        _titre_soum = (f"Feuillet mensuel de prière N°{_mois_fe} — "
                       f"{_mois_fe_lbl} {_annee_fe}")
        if version_corrigee:
            _titre_soum += " (version corrigée)"
        c.execute("""INSERT INTO soumissions_comm
                     (auteur_id, type_contenu, titre, contenu_texte,
                      image_url, fichier_url, video_url, date_evenement,
                      lieu, statut, date_soumission, paroisse_cible)
                     VALUES (?, 'feuillet', ?, NULL, NULL, NULL, NULL,
                             ?, ?, 'attente', ?, NULL)""",
                  (st.session_state.get('user_id'), _titre_soum,
                   str(_annee_fe), str(_mois_fe), date.today().isoformat()))
        commit_and_sync()
        try:
            envoyer_notification_telegram(
                "📡 <b>Service Communication</b> — feuillet N°" + str(_mois_fe)
                + " (" + html.escape(_mois_fe_lbl) + " " + str(_annee_fe)
                + ") soumis À VALIDER par le diocèse"
                + (" (version corrigée)" if version_corrigee else ""))
        except Exception:
            pass
        st.session_state["flash_success"] = (
            f"Feuillet N°{_mois_fe} ({_mois_fe_lbl}) soumis au diocèse. ✅ "
            "Rien ne sera publié sans sa validation — la soumission apparaît "
            "dans « 🟡 En attente de validation » côté diocèse.")
        st.rerun()

    _att_fe = bool(_soum_fe) and _soum_fe[0] == "attente"
    _prog_fe = bool(_soum_fe) and _soum_fe[0] == "programme"

    if _pub_fe:
        _dpub = safe_date(_pub_fe[0])
        st.caption(f"✅ Feuillet N°{_mois_fe} publié par le diocèse le "
                   f"{_dpub.strftime('%d/%m/%Y') if _dpub else _pub_fe[0]} — "
                   "alerte affichée dans le fil d'actualité · archivé pour la communauté.")
        if _att_fe:
            st.info("🟡 Version corrigée soumise au diocèse — en attente de sa "
                    "validation pour republier le livret mis à jour.")
            st.button("⏳ Correction en attente du diocèse",
                      key=f"corr_att_fe_{_annee_fe}_{_mois_fe}",
                      disabled=True, width="stretch")
        elif _prog_fe:
            st.info(f"🗓️ Republiation du livret corrigé programmée pour le "
                    f"**{_soum_fe[2] or '?'}** : il rejoindra automatiquement "
                    "l'Espace de Prière à cette date/heure.")
            st.button("🗓️ Correction programmée",
                      key=f"corr_prog_fe_{_annee_fe}_{_mois_fe}",
                      disabled=True, width="stretch")
        else:
            st.caption("✏️ Une correction à apporter ? Modifiez les sections "
                       "ci-dessus (leur texte s'affiche à la sélection), puis "
                       "soumettez la version corrigée : le diocèse la valide "
                       "et republie le livret.")
            if st.button("📨 Soumettre une version corrigée au diocèse",
                         key=f"publier_corr_fe_{_annee_fe}_{_mois_fe}",
                         type="primary", width="stretch"):
                _soumettre_feuillet(version_corrigee=True)
    elif _att_fe:
        _dsoum = safe_date(_soum_fe[1])
        st.info(f"🟡 Feuillet N°{_mois_fe} soumis au diocèse le "
                f"{_dsoum.strftime('%d/%m/%Y') if _dsoum else _soum_fe[1]} — "
                "en attente de sa validation. C'est le diocèse qui publie.")
        st.button("⏳ Soumission en attente du diocèse",
                  key=f"attente_fe_{_annee_fe}_{_mois_fe}",
                  disabled=True, width="stretch")
    elif _prog_fe:
        st.info(f"🗓️ Le diocèse a programmé la publication de ce feuillet pour le "
                f"**{_soum_fe[2] or '?'}** : il rejoindra automatiquement l'Espace de "
                "Prière à cette date/heure — aucune autre action nécessaire.")
        st.button("🗓️ Programmée — publication automatique à l'échéance",
                  key=f"prog_fe_{_annee_fe}_{_mois_fe}",
                  disabled=True, width="stretch")
    elif _soum_fe and _soum_fe[0] == "refuse":
        st.warning("❌ Le diocèse a refusé la dernière soumission de ce feuillet "
                   "(voir 📔 Journal). Corrigez les sections ci-dessus si besoin, "
                   "puis soumettez à nouveau.")
        if st.button("📨 Soumettre le feuillet au diocèse",
                     key=f"publier_fe_{_annee_fe}_{_mois_fe}",
                     type="primary", width="stretch",
                     disabled=(len(_secs_fe) == 0)):
            _soumettre_feuillet()
    else:
        st.caption("📨 Feuillet non soumis : une fois les sections saisies, "
                   "soumettez-le au diocèse — seul le diocèse publie.")
        if st.button("📨 Soumettre le feuillet au diocèse",
                     key=f"publier_fe_{_annee_fe}_{_mois_fe}",
                     type="primary", width="stretch",
                     disabled=(len(_secs_fe) == 0)):
            if len(_secs_fe) == 0:
                st.error("Aucune section saisie : le feuillet ne peut pas être soumis.")
            else:
                _soumettre_feuillet()

def gerer_feuillet_mensuel():
    """1. LE FEUILLET MENSUEL EN ÉQUIPE (v7.8.5 : déplacé du SAS diocèse
    vers Service Communication → 🕯️ Thème pastoral ; les zones 1️⃣ thème de
    l'année, 2️⃣ sous-thèmes mensuels et 3️⃣ liens des 20 mystères sont
    retirées : tout le contenu du mois est désormais porté par le feuillet.
    v7.10.2 — la numérotation redevient la nôtre : « 1. » ici et
    « 1 Bis. » pour le questionnaire — l'ancien préfixe portait le
    souvenir d'une zone disparue après l'import)."""
    st.markdown("### 1. Le feuillet mensuel en Équipe")
    st.caption("Saisie section par section du feuillet reçu (10-15 du mois). "
               "Process conseillé : photographier les pages → transcription → collage ici. "
               "Chaque section porte le lecteur attendu (R / 1 / 2 / 3 / tous) selon les "
               "marges du feuillet. Ces contenus alimentent l'affichage aux équipes et "
               "le futur mode rencontre.")
    c.execute("""CREATE TABLE IF NOT EXISTS feuillet_sections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    annee_debut INTEGER, mois INTEGER,
                    ordre INTEGER, titre TEXT, contenu TEXT,
                    lecteur TEXT, image_url TEXT,
                    pos_image TEXT, image_titre TEXT,
                    image_url2 TEXT, pos_image2 TEXT)""")
    commit_and_sync()
    themes = c.execute("SELECT id, annee_debut, texte_theme, mystere_principal, "
                       "actif, affiche_url FROM themes_pastoraux ORDER BY annee_debut DESC").fetchall()
    MOIS_NOMS = ["Septembre", "Octobre", "Novembre", "Décembre", "Janvier", "Février",
                 "Mars", "Avril", "Mai", "Juin", "Juillet", "Août"]
    _bloc_feuillet_diocese(themes, MOIS_NOMS)


def injecter_icone_pwa(espace=False, matloc=None):
    """v7.8.14 — FAVICON DYNAMIQUE : 📿 pour les Espaces de Prière
    (?espace=… et page réponse membre ?e=…), 🔑 pour l'Administration.
    L'icône Streamlit disparaît de l'onglet, à chaque chargement.
    v7.9.8 — le titre de l'onglet porte un nom court et distinct :
    « Rosaire » côté Espace, « Rosaire Admin » côté Administration.
    v7.13.11 — LE RACCOURCI PREND SA RETRAITE (demande du fidèle :
    « retire tout ce qui est en lien avec le raccourci »). La plateforme
    ne propose plus rien à poser : plus aucun manifeste d'installation,
    plus aucune méta plein écran, plus aucune écoute d'annonce
    d'installation. Reste ce qui sert TOUS LES JOURS :
    • le visage de l'onglet (favicon 📿 / 🔑 incorporé — v7.9.10) ;
    • le titre court remis à chaque run par le guetteur (v7.13.10) ;
    • la couleur du bandeau du navigateur (theme-color) ;
    • le PASSEUR DES RAPPELS 🔔 (v7.12.0, côté Espace seulement) : il vit
      silencieux et porte les rondes, sans jamais rien proposer.
    v7.16.1 — LA MÉMOIRE DU FIDÈLE EST RETIRÉE : elle réécrivait toute
    adresse d'Espace sans matloc vers le dernier lien personnel retenu
    (?espace=1, ?espace=1&p=1, icônes d'antan… ne menaient plus là où
    ils portent). Chaque lien mène à sa destination — la navigation ne
    lit plus rien dans le localStorage.
    (Le paramètre matloc reste accepté pour la compatibilité des appels ;
     il n'est plus nécessaire à rien.)"""
    # v7.23.0 — la version PWA suit : le service worker porte désormais le
    # livret hors-ligne (réseau d'abord, cache en repli) — les téléphones
    # doivent re-télécharger la nouvelle feuille, pas garder l'ancienne.
    # v7.24.0 — le livret vit aussi embarqué dans l'Espace de Prière : la
    # feuille se re-télécharge, la mémoire du téléphone reste la même.
    _ver_pwa = "72400"

    def _icon_data(nom_fichier):
        """v7.9.10 — l'icône lue sur le disque et INCORPORÉE en base64 :
        une image embarquée n'a ni adresse, ni cache, ni 404 possible."""
        try:
            import base64 as _b64
            with open(os.path.join("static", nom_fichier), "rb") as _f:
                return "data:image/png;base64," + _b64.b64encode(_f.read()).decode("ascii")
        except Exception:
            return None

    if espace:
        _ico32 = _icon_data("icon_espace_32.png") \
            or "/app/static/icon_espace_32.png?v=" + _ver_pwa
        _lib = "Rosaire"
    else:
        _ico32 = _icon_data("icon_admin_32.png") \
            or "/app/static/icon_admin_32.png?v=" + _ver_pwa
        _lib = "Rosaire Admin"
    _js = """
    <script>
    (function(){
      var d = null;
      try { d = window.parent.document; } catch(e) { d = document; }
      if (!d || !d.head) { return; }
      var ICO32 = '%ICO32%', LIB = '%LIB%';
      function lien(rel, href, sizes){
        var l = d.querySelector('link[rel="' + rel + '"]');
        if (!l) { l = d.createElement('link'); l.rel = rel; d.head.appendChild(l); }
        if (sizes) { l.setAttribute('sizes', sizes); } else { l.removeAttribute('sizes'); }
        l.href = href;
      }
      /* v7.13.11 — le visage de l'onglet, rien d'autre : le favicon
         📿/🔑 reste ; le manifeste d'installation est parti avec le
         raccourci, et avec lui la promesse d'une app à poser. */
      lien('icon', ICO32, '32x32');
      lien('shortcut icon', ICO32, '32x32');
      var t = d.querySelector('meta[name="theme-color"]');
      if (!t) { t = d.createElement('meta'); t.name = 'theme-color'; d.head.appendChild(t); }
      t.content = '#1A237E';
      /* v7.13.10 — LE TITRE QUI RESTE : Streamlit ré-écrit le titre de
         l'onglet après chaque run (le long titre de set_page_config)
         écrasait le « Rosaire » posé ici. Un petit guetteur le remet
         aussitôt : l'onglet porte le bon nom, en permanence. */
      var _remets = function(){ try { if (d.title !== LIB) { d.title = LIB; } } catch(e) {} };
      try {
        /* le guetteur regarde TOUT le document : Streamlit remplace
           parfois le nœud <title> entier (React), un guetteur accroché
           au seul élément mourrait avec lui. */
        new MutationObserver(_remets).observe(d.documentElement,
          { subtree: true, childList: true, characterData: true });
      } catch(e) { }
      _remets();
    })();
    </script>
    """.replace("%ICO32%", _ico32).replace("%LIB%", _lib)
    # v7.9.7 — MÉMOIRE DU FIDÈLE, RETIRÉE EN v7.16.1 (demande du diocèse).
    # Elle réécrivait TOUTE adresse d'Espace ouverte sans matloc
    # (?espace=1, ?espace=1&p=1, icônes d'antan…) vers le dernier lien
    # personnel retenu par le navigateur — les liens ne menaient plus là
    # où ils portent (observé sur PC comme sur téléphone, et sur deux
    # autres téléphones). Désormais CHAQUE lien mène à sa destination :
    # ?espace=1 ouvre l'Espace communautaire, ?espace=1&p=1 l'espace de la
    # paroisse, le lien personnel (avec son matloc) reste lui-même. Rien
    # n'est écrit ni lu dans le localStorage pour la navigation.
    if espace:
        # v7.12.0 — LE PASSEUR DES RAPPELS s'installe dès l'arrivée (côté
        # espace seul) : les rondes 🔔 peuvent frapper même quand l'app est
        # fermée. Silencieux : une demande de rien, jamais de permission,
        # jamais d'erreur visible. v7.13.11 — il ne sert plus QUE aux
        # rappels : plus rien à installer, plus rien à proposer.
        _js += """
    <script>
    (function(){
      try {
        var f = null;
        try { f = window.parent; } catch(e) { return; }
        if (!f || !f.navigator || !('serviceWorker' in f.navigator)) { return; }
        f.navigator.serviceWorker
          .register('/app/static/sw.js?v=72400').catch(function(){ });
      } catch(e) { }
    })();
    </script>
    """
    try:
        # v7.8.16 — stcompat : st.iframe (fin de la dépréciation
        # components.v1.html) ; repli automatique sur anciennes versions.
        from stcompat import comp_html as _chtml
        _chtml(_js, height=0)
    except Exception:
        pass


# ─────────────────────────────────────────────────────────────────────────────
# v7.9.18 — CHAÎNE DE LA DERNIÈRE SÉANCE
# « Au cours d'une prière mensuelle, les membres présents physiquement
# constituent une chaîne : le voisin de droite est le prochain de l'autre,
# et la prochaine séance ne garantit pas les positions précédentes. »
# Le responsable note l'ordre des présents (N° méd.) après chaque séance ;
# l'application en tire la traduction, maillon par maillon (phrase v7.9.19) :
# « N° 10 — X prie pour Y — N° méd. Z. » La chaîne se referme toute seule
# sur le premier membre (le dernier maillon reprend le premier).
# ─────────────────────────────────────────────────────────────────────────────
def _nom_deja_dit(qui, texte):
    """v7.13.0 — 1 si le texte de l'intention confie DÉJÀ nommément sa
    bénéficiaire : il commence par « pour » ou porte un des mots du nom.
    La ligne d'intercession ne répète alors pas « pour {qui} : » — la
    redondance (« pour AKA Jeanne : pour Jeanne A. … ») disparaît, quel que
    soit le texte confié par le fidèle."""
    _t = " ".join(str(texte or "").lower().split())
    if not _t:
        return True
    if _t.startswith("pour "):
        return True
    _mots = [m for m in str(qui or "").lower().split() if len(m) >= 4]
    return any(m in _t for m in _mots)


def ligne_intercession(qui, texte, aussi=False):
    """v7.13.0 — la ligne d'intercession SANS REDONDANCE, au modèle :
    « 🕯️ Vierge Marie, mère de Dieu, intercède pour {qui} : {intention} »,
    « … intercède pour cet anonyme : … », « … intercède : {intention} ».
    Quand l'intention nomme déjà sa bénéficiaire, la répétition du nom est
    retirée. aussi=True donne la variante du surplus : « 🕯️ Et elle
    intercède aussi [pour {qui}] : {intention} »."""
    _t = str(texte or "").strip()
    _q = str(qui or "").strip()
    if _q and not _nom_deja_dit(_q, _t):
        if aussi:
            return "🕯️ Et elle intercède aussi pour " + _q + " : " + _t
        return "🕯️ Vierge Marie, mère de Dieu, intercède pour " + _q + " : " + _t
    if aussi:
        return "🕯️ Et elle intercède aussi : " + _t
    return "🕯️ Vierge Marie, mère de Dieu, intercède : " + _t


def _parser_ordre_chaine(txt):
    """Découpe l'ordre de la chaîne (« 10, 17, 09, … » ou avec des flèches
    « 10 ---> 17 ») en liste de N° méd. Retourne (liste, message_erreur).
    Si la saisie se referme sur le premier N° (10 … 10), la répétition
    finale est retirée — la boucle est dessinée automatiquement à
    l'affichage."""
    _nums = [int(x) for x in re.findall(r"\d+", str(txt or ""))]
    if not _nums:
        return [], ""
    if len(_nums) >= 2 and _nums[-1] == _nums[0]:
        _nums = _nums[:-1]
    if len(_nums) < 2:
        return [], ("Une chaîne relie au moins deux membres présents : écrivez "
                    "les N° méd. dans l'ordre (ex. 10, 17, 09, 14).")
    if len(set(_nums)) != len(_nums):
        return [], ("Un même N° méd. apparaît plusieurs fois dans la chaîne : "
                    "chaque membre n'y figure qu'une fois.")
    return _nums, ""


def _parser_nombres_seul(txt):
    """Découpe une liste simple de N° méd. (présents spirituellement) sans
    la logique de boucle. Retourne (liste sans doublon, message_erreur)."""
    _nums = [int(x) for x in re.findall(r"\d+", str(txt or ""))]
    _dans_ordre = []
    for _n in _nums:
        if _n not in _dans_ordre:
            _dans_ordre.append(_n)
    return _dans_ordre, ""


def _membres_par_numero(eid):
    """{N° méd. : « Nom Prénom »} des membres ACTIFS de l'équipe qui ont un
    N° méditation valide (1-20). En cas de doublon de N°, le premier gardé
    (l'app suppose un N° unique par équipe — même règle que la réserve)."""
    _num2nom = {}
    for (_n, _p, _num) in c.execute(
            """SELECT nom, prenom, numero_meditation FROM membres
               WHERE equipe_id=? AND statut='actif' ORDER BY nom, prenom""",
            (eid,)).fetchall():
        try:
            _k = int(str(_num).strip())
        except (TypeError, ValueError):
            continue
        if not (1 <= _k <= 20) or _k in _num2nom:
            continue
        _num2nom[_k] = (str(_n or "") + " " + str(_p or "")).strip() or ("N° " + str(_k))
    return _num2nom


def bloc_chaine_seance(equipes, prefixe_cle="cs"):
    """⛓️ CHAÎNE DE LA DERNIÈRE SÉANCE (v7.9.18) — appelé dans l'onglet
    intentions de « 📌 Suivi et Agenda » (équipe et paroisse) :
    1. la chaîne EN VIGUEUR (dernière séance enregistrée) avec sa
       traduction maillon par maillon, au mot près demandé (v7.9.19) :
       « X prie pour Y — N° méd. Z. » ; sous chaque maillon, LES intentions
       du prochain (prises dans la 📚 réserve — un N° méd. peut en porter
       plusieurs : la principale + le surplus —, ou avertissement si
       l'emplacement est vide) ; les « présents spirituellement » (absents)
       sont notés à part, hors chaîne ;
    2. l'enregistrement d'une NOUVELLE séance : date, l'ordre de la chaîne
       SAISI en sélectionnant les présents DANS L'ORDRE (v7.21.6 — plus de
       liste de N° tapée à la main), les présents spirituellement DÉDUITS
       tout seuls par N° croissant — puis, MAILLON PAR
       MAILLON, la zone de saisie de l'intention de CELUI/CHELLE QUI EST
       PRIÉ(E) (elle rejoint directement la 📚 réserve à SON N° méd. — les
       intentions des membres ne passent jamais par la 🕯️ Zone du jour),
       et les intentions des présents spirituellement, accueillies comme
       celles des visiteurs — avec aperçu en direct et vérification que
       chaque N° appartient bien à l'équipe ;
    3. l'historique des séances précédentes (consultable)."""
    afficher_messages_flash()
    st.markdown("---")
    st.markdown("### ⛓️ Chaîne de la dernière séance")
    # v7.12.4 — la note au mot près demandé : trois paragraphes — la chaîne,
    # le remplacement de l'intention (visible dès son enregistrement chez le
    # N° méd. qui la porte), et le secret des intentions.
    st.caption("À la prière mensuelle, les membres PRÉSENTS PHYSIQUEMENT forment "
               "une chaîne : le voisin de droite devient le « prochain » de celui "
               "de la gauche, qui prie pour lui jusqu'à la prochaine séance. "
               "L'ordre peut varier d'une séance à l'autre.\n\n"
               "**Note**\n\n"
               "• Une intention de la ⛓️ Chaîne de la dernière séance est d'office "
               "prise en charge : elle remplace l'ancienne et reste visible dès son "
               "enregistrement chez le N° méd. qui la porte — c'est elle qui pourvoit "
               "la 📚 réserve d'intentions.\n\n"
               "• Une intention de la ⛓️ Chaîne d'une équipe ne peut être portée par "
               "un membre d'une autre équipe, quand bien même ils auraient les N° "
               "méd. identiques.\n\n"
               "• La 📚 réserve est pourvue par les intentions de la ⛓️ Chaîne de la "
               "dernière séance de l'équipe et de celles des visiteurs. Elle nourrit : "
               "l'intention du prochain du visiteur (en premier) ; les présents "
               "spirituellement de l'équipe, en plus de leur héritage issu de leur "
               "dernière présence physique à la prière mensuelle ; le surplus chez "
               "les membres présents physiquement, tant que cette intention provient "
               "d'un visiteur.\n\n"
               "• L'équipier absent garde l'intention qu'il portait à sa dernière "
               "séance — son héritage — jusqu'à ce qu'il soit de nouveau présent "
               "physiquement à une prière mensuelle.\n\n"
               "🤫 Les intentions se portent, elles ne se commentent pas.")
    if not equipes:
        st.info("Aucune équipe : la chaîne de séance attend au moins une équipe.")
        return

    # ── sélection de l'équipe (une seule → pas de choix) ─────────────────────
    if len(equipes) == 1:
        _eid, _nom_eq = equipes[0][0], equipes[0][1]
    else:
        _idx_eq = st.selectbox("Équipe", list(range(len(equipes))),
                               format_func=lambda i: equipes[i][1],
                               key=f"{prefixe_cle}_ch_eq")
        _eid, _nom_eq = equipes[_idx_eq][0], equipes[_idx_eq][1]

    _num2nom = _membres_par_numero(_eid)

    # ── 1. la chaîne en vigueur ─────────────────────────────────────────────
    _ch = derniere_chaine_seance(_eid)
    if not _ch:
        st.info("Aucune chaîne enregistrée pour cette équipe : après la prochaine "
                "prière mensuelle, notez ci-dessous l'ordre des membres présents "
                "physiquement.")
    else:
        _cid, _d_seq, _ordre_txt, _abs_txt, _d_enr = _ch
        try:
            _nums = [int(x) for x in str(_ordre_txt or "").split(",") if x.strip()]
        except ValueError:
            _nums = []
        _d_fr = ""
        try:
            from datetime import datetime as _dt
            _d_fr = _dt.strptime(str(_d_seq), "%Y-%m-%d").strftime("%d/%m/%Y")
        except Exception:
            _d_fr = str(_d_seq or "?")
        if _nums and all(n in _num2nom for n in _nums):
            _lignes = ""
            for _i, _n in enumerate(_nums):
                _ns = _nums[(_i + 1) % len(_nums)]
                # v7.9.19 — la phrase demandée, au mot près :
                # « N° 10 — MOTIAN TOFFÉ Ahua Innocent prie pour
                #   ONIBONKOU Odette — N° méd. 17. »
                # v7.11.0 — « prie pour » et « — N° méd. X. » portent LEUR
                # couleur claire : posés sur la carte bleu nuit, ils ne
                # devaient plus rien hériter de l'encre foncée de la page.
                _lignes += ('<div style="margin:7px 0 2px 0; line-height:1.55;">'
                            '<span style="color:#FFD000; font-weight:600;">N° '
                            + str(_n).zfill(2) + '</span> — <b style="color:#ffffff;">'
                            + html.escape(_num2nom[_n]) + '</b> <span style="color:#c9d1f2;">'
                            'prie pour</span> <b style="color:#ffffff;">'
                            + html.escape(_num2nom[_ns])
                            + '</b> <span style="color:#c9d1f2;">— N° méd. '
                            + str(_ns) + '.</span></div>')
                # v7.9.19 — LES intentions du prochain : le N° méd. peut en
                # porter plusieurs (le surplus de la réserve) ; elles
                # s'affichent toutes, l'une sous l'autre.
                try:
                    # v7.13.0 — portée d'équipe : la carte montre les intentions
                    # de CETTE équipe (et celles sans équipe), jamais celles
                    # d'une autre équipe au même N° méd.
                    _toutes = intentions_reserve_du_numero(_ns, equipe_id=_eid)
                except Exception:
                    _toutes = []
                if _toutes:
                    if len(_toutes) == 1:
                        _lignes += ('<div style="margin:0 0 9px 16px; color:#c9d1f2; '
                                    'font-size:0.86rem;">🕯️ Son intention (N° '
                                    + str(_ns).zfill(2) + ') : <i style="color:#e8eaf6;">'
                                    + html.escape(str(_toutes[0][0])) + '</i></div>')
                    else:
                        _lignes += ('<div style="margin:0 0 3px 16px; color:#c9d1f2; '
                                    'font-size:0.86rem;">🕯️ Ses intentions (N° '
                                    + str(_ns).zfill(2) + ' — ' + str(len(_toutes))
                                    + ') :</div>')
                        for _ti in _toutes:
                            _lignes += ('<div style="margin:0 0 3px 30px; color:#c9d1f2; '
                                        'font-size:0.86rem;">• <i style="color:#e8eaf6;">'
                                        + html.escape(str(_ti[0])) + '</i></div>')
                        _lignes += '<div style="margin:0 0 6px 0;"></div>'
                else:
                    # v7.11.0 — l'avertissement parle au membre, avec son nom :
                    # c'est LUI qui est prié de communiquer son intention.
                    _lignes += ('<div style="margin:0 0 9px 16px; color:#ffb3a7; '
                                'font-size:0.86rem;">⚠️ '
                                + html.escape(_num2nom[_ns]) + ' — N° méd. '
                                + str(_ns) + ' est prié(e) de communiquer son '
                                  'intention au responsable.</div>')
            _absents_html = ""
            if (str(_abs_txt or "").strip()):
                _abs_noms = []
                for _a in str(_abs_txt).split(","):
                    try:
                        _an = int(_a.strip())
                    except ValueError:
                        continue
                    _abs_noms.append("N° " + str(_an) + " — "
                                     + html.escape(_num2nom.get(_an, "inconnu")))
                if _abs_noms:
                    _absents_html = ('<div style="color:#9fa8da; font-size:0.86rem; '
                                     'margin-top:9px; border-top:1px solid #27306b; '
                                     'padding-top:8px;">🪶 Présents spirituellement '
                                     '(hors chaîne) : ' + " · ".join(_abs_noms)
                                     + '</div>')
            st.markdown(
                '<div style="background:linear-gradient(135deg,#121a45 0%,#1A237E 100%);'
                ' border:1.5px solid #C9A227; border-radius:12px; padding:14px 18px;'
                ' margin:10px 0;">'
                '<div style="color:#FFD000; font-weight:bold; font-size:0.98rem;'
                ' margin-bottom:6px;">⛓️ Séance du ' + html.escape(_d_fr) + ' — '
                + str(len(_nums)) + ' membres présents physiquement</div>'
                + _lignes + _absents_html
                + '<div style="color:#7986cb; font-size:0.78rem; margin-top:10px;">'
                  'Enregistrée le ' + html.escape(str(_d_enr or "?")) + ' — la chaîne se '
                  'referme sur le premier membre.</div></div>',
                unsafe_allow_html=True)
            # v7.12.4 — METTRE À JOUR LES INTENTIONS DE LA DERNIÈRE SÉANCE :
            # « une intention de la chaîne de la dernière séance remplace
            # l'ancienne et reste visible dès son enregistrement chez le
            # N° méd. qui la porte ». Maillon par maillon, prérempli avec ce
            # que le N° porte déjà : ce qui change est remplacé, le surplus
            # du N° reste intact, et la carte relit la réserve aussitôt.
            with st.expander("✏️ Mettre à jour les intentions de la dernière séance"):
                st.caption("Pour chaque maillon, l'intention du prochain : l'ancienne "
                           "s'efface, la nouvelle la remplace et devient visible "
                           "aussitôt sous le maillon. Laissez tel quel ce qui ne "
                           "change pas — le surplus du N° méd. reste intact.")
                _int_maj = {}
                for _i, _n in enumerate(_nums):
                    _ns = _nums[(_i + 1) % len(_nums)]
                    try:
                        _int_maj[_ns] = intentions_reserve_du_numero(_ns,
                                                                     equipe_id=_eid)
                    except Exception:
                        _int_maj[_ns] = []
                    _intention_en_place = (str(_int_maj[_ns][0][0])
                                           if _int_maj[_ns] else "")
                    st.markdown('<div style="font-size:0.9rem; margin:12px 0 2px 0;">'
                                'Maillon ' + str(_i + 1) + ' · N° ' + str(_n).zfill(2)
                                + ' — <b>' + html.escape(_num2nom[_n]) + '</b> prie '
                                  'pour <b>' + html.escape(_num2nom[_ns]) + '</b> — '
                                  'N° méd. ' + str(_ns) + '.</div>',
                                unsafe_allow_html=True)
                    st.text_input(
                        "🕯️ L'intention de " + _num2nom[_ns] + " (N° méd. " + str(_ns) + ")",
                        value=_intention_en_place, key=f"{prefixe_cle}_maj_{_ns}",
                        max_chars=500)
                if st.button("✏️ Enregistrer les mises à jour", type="primary",
                             key=f"{prefixe_cle}_maj_save"):
                    _n_maj = 0
                    for _i, _n in enumerate(_nums):
                        _ns = _nums[(_i + 1) % len(_nums)]
                        _nouveau = str(st.session_state.get(
                            f"{prefixe_cle}_maj_{_ns}", "") or "").strip()
                        _ancien = (str(_int_maj[_ns][0][0])
                                   if _int_maj.get(_ns) else "")
                        if _nouveau and _nouveau != _ancien:
                            _ok_m, _msg_m = remplacer_intention_reserve(
                                _ns, _nouveau, auteur_nom=_num2nom.get(_ns),
                                equipe_id=_eid)
                            if _ok_m:
                                _n_maj += 1
                            else:
                                st.warning(_msg_m)
                    for _n_m in _int_maj:
                        st.session_state.pop(f"{prefixe_cle}_maj_{_n_m}", None)
                    st.session_state["flash_success"] = (
                        "✏️ " + str(_n_maj) + " intention(s) mise(s) à jour — la carte "
                        "de la chaîne les relit aussitôt sous le maillon."
                        if _n_maj else
                        "Rien à mettre à jour : les intentions du prochain étaient "
                        "déjà à jour.")
                    st.rerun()
        else:
            st.warning("⚠️ La dernière chaîne enregistrée contient des N° méd. qui ne "
                       "correspondent plus aux membres actifs de l'équipe (membres "
                       "partis ou N° modifiés). Enregistrez la chaîne de la prochaine "
                       "séance pour la remplacer.")

    # ── 2. enregistrement d'une nouvelle séance ────────────────────────────
    with st.expander("⛓️ Enregistrer la chaîne d'une séance"):
        _d_nouvelle = st.date_input("Date de la séance", value=date.today(),
                                    min_value=date(2015, 1, 1), max_value=date.today(),
                                    key=f"{prefixe_cle}_ch_date")
        # v7.21.6 — LA SÉANCE SE SAIT À LA MAIN LEVÉE (la demande) : plus de
        # liste de N° tapée à la main — les présents physiques se
        # SÉLECTIONNENT dans l'ordre de la chaîne (l'ordre de la sélection
        # est l'ordre de la chaîne), et les « présents spirituellement » se
        # DÉDUISENT tout seuls : tous les membres actifs qui ne sont pas
        # dans la chaîne, rangés par N° méd. croissant.
        _lbl2num = {f"{n} — {_num2nom[n]}": n for n in sorted(_num2nom)}
        _sel_lbls = st.multiselect(
            "Ordre de la chaîne — sélectionnez les membres présents physiquement, DANS L'ORDRE",
            options=list(_lbl2num.keys()), key=f"{prefixe_cle}_ch_membres")
        _nums_aper = [_lbl2num[_l] for _l in _sel_lbls if _l in _lbl2num]
        st.caption("💡 L'ordre de votre sélection est l'ordre de la chaîne. "
                   "Pour replacer un maillon : retirez-le, puis re-sélectionnez-le "
                   "à sa place — ou effacez tout et recommencez.")
        _chaine_valide = False
        if _nums_aper:
            if len(_nums_aper) < 2:
                st.warning("⚠️ Une chaîne relie au moins deux membres présents : "
                           "sélectionnez encore un présent physique.")
            else:
                _chaine_valide = True
                _aper = "  →  ".join(
                    f"{n} — {_num2nom.get(n, 'N° INCONNU')}" for n in _nums_aper)
                st.info("👁️ Aperçu : " + _aper + "  →  (retour à "
                        + str(_nums_aper[0]) + " — "
                        + _num2nom.get(_nums_aper[0], "?")
                        + " : la chaîne se referme toute seule).")
        # v7.21.6 — LES PRÉSENTS SPIRITUELLEMENT SE DÉDUISENT : les membres
        # actifs de l'équipe qui ne sont pas dans la chaîne, par N° croissant.
        _abs_final = sorted(_n for _n in _num2nom if _n not in _nums_aper)
        if _nums_aper:
            if _abs_final:
                st.markdown("🪶 **Présents spirituellement (déduits automatiquement, "
                            "par N° croissant)** : "
                            + ", ".join(f"{n} — {_num2nom[n]}" for n in _abs_final))
            else:
                st.caption("🪶 Tous les membres actifs sont dans la chaîne — "
                           "personne hors chaîne aujourd'hui.")
        # v7.11.0 — LES INTENTIONS SE POSENT MAILLON PAR MAILLON : sous chaque
        # maillon « X prie pour Y », la zone porte le NOM DE Y — c'est SON
        # intention qui rejoint la 📚 réserve à SON N° méd. (l'ancienne liste
        # « une zone par membre » faisait écrire l'intention du prochain en
        # face du mauvais nom : la réserve s'en trouvait attribuée à tort).
        # Les « présents spirituellement » (hors chaîne) ont aussi leur zone :
        # leurs intentions sont accueillies comme celles des visiteurs — une
        # pastorale ouverte à tous.
        _cles_intentions = {}
        if _chaine_valide and _nums_aper:
            _cpt_res_eq = {}
            try:
                for (_rid, _rnum, _rtxt, _raut, _reqi, _rdaj) in reserve_lignes(equipe_id=_eid):
                    _cpt_res_eq[int(_rnum)] = _cpt_res_eq.get(int(_rnum), 0) + 1
            except Exception:
                _cpt_res_eq = {}
            st.markdown("🕯️ **Les intentions portées dans la chaîne** — pour chaque "
                        "maillon, l'intention de celui/celle qui est PRIÉ(E) :")
            st.caption("Ce que vous écrivez rejoint la 📚 Réserve d'intentions à la "
                       "hauteur du N° méd. de la personne priée — celle-là même que "
                       "la carte relit sous le maillon. Laissez vide si elle n'a pas "
                       "d'intention à confier : la carte la priera de la communiquer "
                       "au responsable. Il peut y avoir plusieurs intentions au même "
                       "N° méd. (le surplus est le bienvenu). 🤫 Être une tombe.")
            for _i, _n in enumerate(_nums_aper):
                _ns = _nums_aper[(_i + 1) % len(_nums_aper)]
                _cle_i = f"{prefixe_cle}_int_{_ns}"
                _cles_intentions[_ns] = _cle_i
                _deja = _cpt_res_eq.get(_ns, 0)
                st.markdown('<div style="font-size:0.9rem; margin:12px 0 2px 0;">Maillon '
                            + str(_i + 1) + ' · N° ' + str(_n).zfill(2) + ' — <b>'
                            + html.escape(_num2nom[_n]) + '</b> prie pour <b>'
                            + html.escape(_num2nom[_ns]) + '</b> — N° méd. '
                            + str(_ns) + '.</div>', unsafe_allow_html=True)
                st.text_input(
                    "🕯️ L'intention de " + _num2nom[_ns] + " (N° méd. " + str(_ns) + ")",
                    key=_cle_i, max_chars=500,
                    placeholder=("(" + str(_deja) + " déjà en réserve) ce qu'il/elle "
                                 "confie à la prière — laissez vide si rien"))
            # les membres actifs sans N° méd. valide ne peuvent pas figurer
            _sans_num = c.execute("""SELECT COUNT(*) FROM membres
                                     WHERE equipe_id=? AND statut='actif'""",
                                  (_eid,)).fetchone()[0] - len(_num2nom)
            if _sans_num > 0:
                st.caption("⚠️ " + str(_sans_num) + " membre(s) actif(s) n'apparai(ssen)t "
                           "pas ci-dessus : leur N° méd. (1-20) n'est pas renseigné — "
                           "à compléter dans « 👤 Mes membres ».")
            _abs_ap = list(_abs_final)
            if _abs_ap:
                st.markdown("🪶 **Les intentions des présents spirituellement** (hors "
                            "chaîne) — accueillies comme celles des visiteurs :")
                for _an_abs in _abs_ap:
                    _cle_a = f"{prefixe_cle}_abs_{_an_abs}"
                    _cles_intentions[_an_abs] = _cle_a
                    _deja_a = _cpt_res_eq.get(_an_abs, 0)
                    st.text_input(
                        "N° " + str(_an_abs).zfill(2) + " — " + _num2nom[_an_abs]
                        + " (présent(e) spirituellement)",
                        key=_cle_a, max_chars=500,
                        placeholder=("(" + str(_deja_a) + " déjà en réserve) son "
                                     "intention — laissez vide si rien"))
        if st.button("⛓️ Enregistrer cette chaîne", type="primary",
                     key=f"{prefixe_cle}_ch_save"):
            if len(_nums_aper) < 2:
                st.error("Sélectionnez d'abord les membres présents physiquement "
                         "dans l'ordre — au moins deux pour former la chaîne.")
            else:
                _ok, _msg = enregistrer_chaine_seance(
                    _eid, _d_nouvelle.isoformat(), _nums_aper, _abs_final)
                if _ok:
                    # v7.11.0 — chaque intention rejoint la réserve à la
                    # hauteur du N° méd. de la personne PRIÉE (le prochain
                    # du maillon), et celles des présents spirituellement
                    # à la leur. JAMAIS par la 🕯️ Zone du jour.
                    _nb_int = 0
                    for _num_i, _cle_i in _cles_intentions.items():
                        _txt_i = str(st.session_state.get(_cle_i, "") or "").strip()
                        if not _txt_i:
                            continue
                        _ok_i, _msg_i = ajouter_intention_reserve(
                            _num_i, _txt_i, auteur_nom=_num2nom.get(_num_i),
                            equipe_id=_eid, source="chaine")
                        if _ok_i:
                            _nb_int += 1
                        else:
                            st.warning(_msg_i)
                    for _k in (f"{prefixe_cle}_ch_membres",
                               *_cles_intentions.values()):
                        st.session_state.pop(_k, None)
                    st.session_state["flash_success"] = (
                        _msg + (" 📚 " + str(_nb_int)
                                + " intention(s) ajoutée(s) à la réserve, "
                                  "chacune sous le N° méd. de la personne priée."
                                if _nb_int else ""))
                    st.rerun()
                st.error(_msg)

    # ── 3. les séances précédentes ─────────────────────────────────────────
    _hist = historique_chaines_seance(_eid, limite=12)
    _hist = _hist[1:] if (_ch and _hist and _hist[0][0] == _ch[0]) else _hist
    if _hist:
        with st.expander(f"🗄️ Séances précédentes ({len(_hist)})"):
            for (_hid, _hd, _ho, _ha, _henr) in _hist:
                _ligne_h = " → ".join(x.strip().zfill(2) for x in str(_ho or "").split(",") if x.strip())
                st.markdown(f"**{str(_hd or '?')}** : {_ligne_h}"
                            + (f"  ·  🪶 hors chaîne : {str(_ha)}" if _ha else "")
                            + (f"  ·  _enregistrée le {str(_henr)}_" if _henr else ""))


# ====================================================================
# v7.10.0 — LE QUESTIONNAIRE DU FEUILLET MENSUEL (composition)
# La cellule Communication reprend, mois par mois, les questions et les
# exercices du feuillet reçu (saisi juste au-dessus) et les propose en
# questionnaire dans l'Espace de Prière — aux MEMBRES comme aux
# VISITEURS. Les questions repérées d'un clic dans le texte du feuillet
# et celles tapées à la main vivent côte à côte ; les réponses reçues se
# lisent ici, question par question, et repartent en carnet Excel.
# ====================================================================
def afficher_reponses_questionnaire_feuillet(annee_debut, mois,
                                             prefixe_cle="qf"):
    """v7.10.4 — LECTURE DES RÉPONSES REÇUES (partagée) : question par
    question, avec le carnet Excel du mois. Servie dans la zone « 1 Bis. »
    (composition) et dans le nouvel onglet « 🕯️ Thème » de « 📋 Contenu
    existant » (gestion après publication)."""
    _resume = feuillet_reponses_resume(annee_debut, mois)
    _n_rep_total = sum(len(q[5]) for q in _resume)
    with st.expander("👀 Réponses reçues (" + str(_n_rep_total)
                     + ") — lecture et carnet"):
        if not _n_rep_total:
            st.info("Aucune réponse pour ce mois pour le moment.")
        else:
            for (_qid, _ord, _q_txt, _t, _ch, _reps) in _resume:
                if not _reps:
                    continue
                _compte = {}
                for _r in _reps:
                    _compte[_r[2]] = _compte.get(_r[2], 0) + 1
                _entete_r = (f"Q{_ord}. "
                             + (_q_txt[:80] + ("…" if len(_q_txt) > 80 else ""))
                             + " — " + str(len(_reps)) + " réponse(s)")
                with st.expander(_entete_r):
                    if _t in ("oui_non", "choix"):
                        for _v, _n in sorted(_compte.items(),
                                             key=lambda x: -x[1]):
                            _pct = round(100 * _n / max(1, len(_reps)))
                            st.markdown("• **" + html.escape(_v or "—")
                                        + "** — " + str(_n) + " (" + str(_pct)
                                        + " %)")
                    for (_nom, _typ, _rep, _d) in _reps:
                        _qui = _nom or "Anonyme"
                        _icone = "👤" if _typ == "membre" else "🕊️"
                        st.markdown(
                            '<div style="opacity:.85; margin:2px 0;">' + _icone
                            + " <b>" + html.escape(_qui) + "</b> · "
                            + html.escape(str(_d or ""))
                            + " — « " + html.escape(_rep or "")
                            + " »</div>", unsafe_allow_html=True)
            # le carnet Excel de tout le mois
            _lignes = []
            for (_qid, _ord, _q_txt, _t, _ch, _reps) in _resume:
                for (_nom, _typ, _rep, _d) in _reps:
                    _lignes.append({"Question": f"Q{_ord}",
                                    "Énoncé": _q_txt,
                                    "Qui": _nom or "Anonyme",
                                    "Profil": ("Membre" if _typ == "membre"
                                               else "Visiteur"),
                                    "Réponse": _rep,
                                    "Date": _d})
            _df_q = pd.DataFrame(_lignes)
            _buf_q = io.BytesIO()
            with pd.ExcelWriter(_buf_q, engine="openpyxl") as w:
                _df_q.to_excel(w, index=False)
            _buf_q.seek(0)
            st.download_button(
                "📥 Télécharger le carnet des réponses (Excel)",
                data=_buf_q,
                file_name=f"questionnaire_feuillet_{annee_debut}_{int(mois):02d}.xlsx",
                key=prefixe_cle + "_export", width="stretch")


def gerer_questionnaire_feuillet():
    st.markdown("### 1 Bis. Le questionnaire du feuillet")
    st.caption("Reprends les questions et les exercices du feuillet du mois : "
               "elles deviennent un questionnaire que les membres ET les "
               "visiteurs répondent dans l'Espace de Prière (🕯️ Thème → Vue "
               "d'ensemble, juste sous le feuillet). Chaque question reprise "
               "ou tapée ici peut recevoir une réponse libre, un Oui/Non ou "
               "des choix proposés. Comme le feuillet, le questionnaire ne "
               "parvient aux fidèles qu'APRÈS la validation du diocèse.")

    _themes_q = c.execute("SELECT annee_debut FROM themes_pastoraux "
                          "ORDER BY annee_debut DESC").fetchall()
    _annees_q = sorted({t[0] for t in _themes_q} | {get_periode_pastorale()[0]},
                       reverse=True)
    _an_q = st.selectbox("Année pastorale du questionnaire", _annees_q,
                         key="qf_annee")
    _mois_q_lbl = st.selectbox(
        "Mois pastoral du questionnaire",
        ["Septembre", "Octobre", "Novembre", "Décembre", "Janvier", "Février",
         "Mars", "Avril", "Mai", "Juin", "Juillet", "Août"], key="qf_mois")
    _mois_q = ["Septembre", "Octobre", "Novembre", "Décembre", "Janvier",
               "Février", "Mars", "Avril", "Mai", "Juin", "Juillet",
               "Août"].index(_mois_q_lbl) + 1

    # ── 1. les questions repérées DANS le feuillet (reprise d'un clic) ──
    _detectees = feuillet_questions_detecter(_an_q, _mois_q)
    if _detectees:
        with st.expander("🔎 Questions repérées dans le feuillet de ce mois ("
                         + str(len(_detectees)) + ") — reprends d'un clic"):
            st.caption("Lignes en forme de question trouvées dans le texte des "
                       "sections saisies au-dessus. Reprends celles que tu veux "
                       "proposer, telles quelles ou retouchées.")
            for _i, (_q_txt, _q_sec) in enumerate(_detectees):
                _c1, _c2 = st.columns([4.4, 1])
                with _c1:
                    st.markdown("🗨️ « " + html.escape(_q_txt) + " »"
                                + ('<span style="opacity:.65;"> — '
                                   + html.escape(_q_sec) + "</span>"
                                   if _q_sec else ""),
                                unsafe_allow_html=True)
                with _c2:
                    # v7.10.2 — REPRISE D'UN CLIC RÉPARÉE : la question rejoint
                    # le champ par SA CLÉ (posée AVANT le dessin du champ) —
                    # avant, la valeur passée en `value` était ignorée quand
                    # le champ avait déjà vécu : « Écris d'abord la question. »
                    # au moment d'ajouter, et il fallait copier-coller.
                    if st.button("➕ Reprendre", key=f"qf_rep_{_i}",
                                 width="stretch"):
                        st.session_state["qf_new_txt"] = _q_txt
                        st.rerun()
    else:
        st.info("🔎 Aucune ligne en forme de question repérée dans le feuillet "
                "de ce mois — tape tes questions à la main ci-dessous, ou "
                "saisis d'abord les sections du feuillet.")

    # ── 2. ajouter une question ──────────────────────────────────────────
    with st.form("form_qf_ajout", clear_on_submit=True):
        # v7.10.2 — le champ porte SA CLÉ : la question reprise d'un clic
        # (posée dans la session AVANT le dessin du champ) s'y installe
        # vraiment — fini le « Écris d'abord la question. » au moment
        # d'ajouter, fini le copier-coller obligatoire.
        _q_new = st.text_area("➕ Nouvelle question (ou exercice proposé)",
                              key="qf_new_txt", height=80)
        _c1, _c2 = st.columns(2)
        with _c1:
            _t_new = st.selectbox("Type de réponse", list(TYPES_REPONSE.values()),
                                  key="qf_type")
            _t_code = [k for k, v in TYPES_REPONSE.items()
                       if v == _t_new][0]
        with _c2:
            _ch_new = st.text_input(
                "Choix proposés (séparés par une virgule)",
                key="qf_choix",
                help="Uniquement pour « 🔠 Choix proposés » — ex. : "
                     "Souvent, Parfois, Rarement")
        _ob_new = st.checkbox("Réponse obligatoire", key="qf_obl")
        if st.form_submit_button("💾 Ajouter cette question", width="stretch"):
            if not _q_new.strip():
                st.error("Écris d'abord la question.")
            elif _t_code == "choix" and not _ch_new.strip():
                st.error("Pour des choix proposés, liste-les séparés par une "
                         "virgule (ex. : Souvent, Parfois, Rarement).")
            else:
                if feuillet_question_ajouter(_an_q, _mois_q, _q_new.strip(),
                                             _t_code, _ch_new.strip() or None,
                                             _ob_new):
                    st.session_state["flash_success"] = (
                        "✅ Question ajoutée au questionnaire de ce mois.")
                    st.rerun()
                else:
                    st.error("L'ajout n'a pas pu être noté — réessaie.")

    # ── 3. les questions du mois : modifier, ordonner, activer, retirer ──
    _qs_q = feuillet_questions_lister(_an_q, _mois_q, actives_seules=False)
    if not _qs_q:
        st.info("Le questionnaire de ce mois est encore vide.")
    else:
        st.markdown("#### 📝 Les questions de ce mois (" + str(len(_qs_q)) + ")")
        for (_qid, _ord, _q_txt, _t, _ch, _ob, _ac) in _qs_q:
            _badge = ("✍️ Texte" if _t == "texte"
                      else "🔘 Oui/Non" if _t == "oui_non" else "🔠 Choix")
            _entete = (f"{'🟢' if _ac else '⚪️'} Q{_ord}. "
                       + (_q_txt[:90] + ("…" if len(_q_txt) > 90 else ""))
                       + f"  ·  {_badge}"
                       + ("  ·  obligatoire" if _ob else ""))
            with st.expander(_entete):
                with st.form(f"form_qf_mod_{_qid}"):
                    _q_m = st.text_area("Question", value=_q_txt, height=70,
                                        key=f"qf_m_txt_{_qid}")
                    _c1, _c2 = st.columns(2)
                    with _c1:
                        _t_m_lbl = st.selectbox(
                            "Type de réponse", list(TYPES_REPONSE.values()),
                            index=(list(TYPES_REPONSE).index(_t)),
                            key=f"qf_m_type_{_qid}")
                        _t_m = [k for k, v in TYPES_REPONSE.items()
                                if v == _t_m_lbl][0]
                    with _c2:
                        _ch_m = st.text_input(
                            "Choix (virgules)", value=(_ch or ""),
                            key=f"qf_m_choix_{_qid}")
                    _ob_m = st.checkbox("Réponse obligatoire", value=bool(_ob),
                                        key=f"qf_m_obl_{_qid}")
                    _ac_m = st.checkbox(
                        "Proposée aux fidèles (question active)",
                        value=bool(_ac), key=f"qf_m_act_{_qid}")
                    if st.form_submit_button("💾 Enregistrer la modification",
                                             width="stretch"):
                        if feuillet_question_modifier(
                                _qid, question=_q_m, type_reponse=_t_m,
                                choix=(_ch_m.strip() or None),
                                obligatoire=_ob_m, active=_ac_m):
                            st.session_state["flash_success"] = (
                                "✅ Question mise à jour.")
                            st.rerun()
                        else:
                            st.error("La modification n'a pas pu être notée.")
                _c1, _c2, _c3 = st.columns(3)
                with _c1:
                    if st.button("⬆️ Monter", key=f"qf_up_{_qid}",
                                 width="stretch"):
                        feuillet_question_deplacer(_qid, "haut")
                        st.rerun()
                with _c2:
                    if st.button("⬇️ Descendre", key=f"qf_dn_{_qid}",
                                 width="stretch"):
                        feuillet_question_deplacer(_qid, "bas")
                        st.rerun()
                with _c3:
                    if st.button("🗑️ Retirer", key=f"qf_del_{_qid}",
                                 width="stretch",
                                 help="La question et les réponses qu'elle "
                                      "avait recueillies quittent le mois."):
                        feuillet_question_supprimer(_qid)
                        st.session_state["flash_success"] = (
                            "🗑️ Question retirée du mois.")
                        st.rerun()

    # ── 3 bis. la soumission au diocèse (v7.10.2) ─────────────────────────
    # Comme le feuillet lui-même : le Service Communication prépare, le
    # diocèse SEUL fait paraître (Rappel du flux v7.8.6). Tant que le
    # diocèse n'a pas validé le mois, le questionnaire ne paraît pas dans
    # l'Espace de Prière — côté fidèles, le voile reste posé.
    _soum_q = feuillet_questionnaire_soumission(_an_q, _mois_q)
    _statut_q = _soum_q[1] if _soum_q else None
    _actives_q = feuillet_questions_lister(_an_q, _mois_q, True)
    if _statut_q == "publie":
        _dpub_q = safe_date(_soum_q[4]) if _soum_q[4] else None
        st.success("✅ Questionnaire validé par le diocèse"
                   + (f" le {_dpub_q.strftime('%d/%m/%Y')}" if _dpub_q else "")
                   + " — les fidèles y répondent dans l'Espace de Prière.")
    elif _statut_q == "refuse":
        st.error("❌ Le diocèse n'a pas retenu ce questionnaire"
                 + (f" — Motif : {_soum_q[2]}" if _soum_q[2] else "")
                 + ". Retouche les questions puis soumets à nouveau.")
    elif _statut_q == "attente":
        st.info("🟡 Questionnaire soumis au diocèse — en attente de sa "
                "validation. Les fidèles ne le voient pas encore.")
        st.button("⏳ Validation en attente du diocèse", key="qf_att_dio",
                  disabled=True, width="stretch")
    elif _statut_q == "programme":
        st.info("🗓️ Validation du questionnaire programmée pour le "
                f"**{_soum_q[5] or '?'}** : il paraîtra aux fidèles à cette "
                "date, sans nouveau clic.")
    if _statut_q != "attente" and _statut_q != "programme" and _actives_q:
        _resume_q = "\n".join(
            f"Q{q[1]}. {q[2]} ({TYPES_REPONSE.get(q[3], q[3])}"
            + (", choix : " + q[4] if q[4] else "")
            + (", obligatoire" if q[5] else "") + ")"
            for q in _actives_q)
        with st.expander("📨 Soumettre le questionnaire au diocèse"):
            st.caption("Comme le feuillet : rien ne paraît aux fidèles sans la "
                       "validation du diocèse. La soumission emporte les "
                       + str(len(_actives_q)) + " question(s) active(s) du mois "
                       "(elles se relisent dans la soumission côté diocèse). Une "
                       "correction après coup se resoumet — elle repart en "
                       "attente, comme une version corrigée.")
            if st.button("📨 Soumettre le questionnaire au diocèse",
                         key="qf_soum_dio", type="primary", width="stretch"):
                _ok_q, _msg_q = feuillet_questionnaire_soumettre(
                    _an_q, _mois_q, _resume_q,
                    auteur_id=st.session_state.get("user_id"),
                    version_corrigee=(_statut_q == "publie"))
                if _ok_q:
                    try:
                        envoyer_notification_telegram(
                            "📡 <b>Service Communication</b> — questionnaire du "
                            "feuillet N°" + str(_mois_q) + " soumis À VALIDER "
                            "par le diocèse")
                    except Exception:
                        pass
                    st.session_state["flash_success"] = _msg_q
                    st.rerun()
                else:
                    st.error(_msg_q)

    # ── 4. les réponses reçues : lecture + carnet Excel ──────────────────
    # v7.10.4 — la lecture vit DÉSORMAIS dans une fonction partagée : la
    # zone « 1 Bis. » et l'onglet « 🕯️ Thème » (Contenu existant) servent
    # la même lecture, question par question, avec le carnet du mois.
    afficher_reponses_questionnaire_feuillet(_an_q, _mois_q, prefixe_cle="qf")


# ────────────────────────────────────────────────────────────────────────
# v7.14.0 — LE REÇU NUMÉROTÉ DE COTISATION (Phase 1 du paiement)
# Un reçu = une page PDF sobre, imprimable, numérotée (COT-<année>-NNNNN),
# porteuse d'un QR de vérification PUBLIC (?recu=NUMÉRO). Le QR est
# fabriqué ici (image locale, aucun service tiers) ; le PDF est rendu
# avec reportlab, comme la fiche de mission (v7.12.0).
# ────────────────────────────────────────────────────────────────────────

COTIS_MODES = {
    "especes": "Espèces",
    "wave": "Wave",
    "orange_money": "Orange Money",
    "mtn_momo": "MTN MoMo",
    "autre": "Autre",
}


def cotis_lien_verification(numero_recu):
    """Le lien public de vérification (celui que porte le QR)."""
    return f"{URL_ESPACE_SPIRITUEL}/?recu={urllib.parse.quote(str(numero_recu))}"


# v7.14.4 — LES MESSAGES DE RELANCE (textes prêts à copier pour WhatsApp).
# Ils reprennent au mot près le vocabulaire de la carte du membre
# (« À régler au plus tard le … délai de rigueur », « Paie auprès de ton
# responsable d'équipe », « reçu numéroté immédiatement ») — la relance
# dit la même chose que l'Espace. Lecture seule : aucun écrit en base.


def cotis_reglages_aff(reglages=None):
    """Les réglages du diocèse enrichis des échéances déjà formatées en
    jour/mois/année (15/12/2026, 31/12/2026) — prêtes pour les messages
    de relance qui parlent comme la carte du membre."""
    _r = dict(reglages or {})
    for _cle, _defaut in (("cotis_echeance", "15/12/2026"),
                          ("cotis_echeance_abo", "31/12/2026")):
        try:
            _r[_cle + "_aff"] = date.fromisoformat(str(_r.get(_cle))).strftime("%d/%m/%Y")
        except Exception:
            _r[_cle + "_aff"] = str(_r.get(_cle) or _defaut)
    return _r


def cotis_relance_fcfa(n):
    """Le montant à la française : 5000 → « 5 000 » — le séparateur de
    la maison dans les montants affichés."""
    try:
        return f"{int(n):,}".replace(",", " ")
    except Exception:
        return str(n)


def cotis_relance_ligne_urgence(jours):
    """Le petit drapeau d'urgence d'une ligne de relance : « dans N jours »,
    « aujourd'hui même », ou « dépassée depuis N jours »."""
    if jours is None:
        return ""
    if jours < 0:
        return f" ⚠️ dépassée depuis {-jours} jour(s)"
    if jours == 0:
        return " ⚠️ aujourd'hui même"
    return f" (dans {jours} jour(s))"


def cotis_relance_message_collectif(equipe_nom, annee_debut, lignes,
                                    reglages=None, responsable_nom=None):
    """Le message WhatsApp prêt à copier pour relancer TOUTE l'équipe :
    les échéances au mot, les montants par profil, le chemin du paiement
    (les mots de la carte du membre) — signé du responsable : son NOM,
    puis « Votre responsable — {équipe} ». L'équipe n'est dite qu'UNE
    fois, dans la signature (v7.14.5, plus de redondance dans la
    salutation). `lignes` est la liste renvoyée par
    database.cotis_relances_lignes — elle sert seulement à savoir s'il
    reste des réabonnements et des abonnements à relancer."""
    _r = reglages or {}
    _ma_r = cotis_relance_fcfa(_r.get("cotis_montant_adulte_reab", 5000))
    _ma_a = cotis_relance_fcfa(_r.get("cotis_montant_adulte_abo", 5000))
    _mj_r = cotis_relance_fcfa(_r.get("cotis_montant_jeune_reab", 2000))
    _mj_a = cotis_relance_fcfa(_r.get("cotis_montant_jeune_abo", 3500))
    _ech_r = _r.get("cotis_echeance_aff", "15/12/2026")
    _ech_a = _r.get("cotis_echeance_abo_aff", "31/12/2026")
    _a, _b = int(annee_debut), int(annee_debut) + 1
    # v7.14.5 — LA SIGNATURE DU RESPONSABLE : son nom (s'il est connu de
    # l'équipe), puis le rôle. L'équipe est déjà dite dans le rôle —
    # la salutation, elle, ne la répète plus.
    _resp = str(responsable_nom or "").strip()
    _sig = (f"{_resp}\n" if _resp else "") + f"Votre responsable — {equipe_nom}"
    _reste = {"reab": any(l["nature"] == "reabonnement" for l in lignes),
              "abo": any(l["nature"] == "abonnement" for l in lignes)}
    _lignes_ech = []
    if _reste["reab"]:
        _lignes_ech.append(f"• Réabonnement — au plus tard le {_ech_r} (délai de rigueur)")
    if _reste["abo"]:
        _lignes_ech.append(f"• Abonnement (nouveaux) — au plus tard le {_ech_a}")
    _txt = (
        "🙏 Chers équipiers,\n\n"
        f"L'année pastorale {_a} - {_b} avance : merci de régler ton "
        "abonnement si ce n'est pas encore fait.\n\n"
        "🗓️ Échéances :\n" + "\n".join(_lignes_ech) + "\n\n"
        "💼 Montants :\n"
        f"• Adulte — {_ma_r} FCFA (réabonnement) · {_ma_a} FCFA (nouveau)\n"
        f"• Jeune — {_mj_r} FCFA (réabonnement) · {_mj_a} FCFA (nouveau Jeune)\n\n"
        "💬 Un versement partiel compte déjà : le restant se règle à ta "
        "prochaine rencontre avec ton responsable.\n\n"
        "💵 Paie auprès de ton responsable d'équipe — en espèces ou en "
        "mobile money (Wave, Orange Money) : il note ton paiement et "
        "t'édite ton reçu numéroté immédiatement.\n\n"
        "Ta carte « 👤 Mon profil » dans ton Espace personnel te dit ta "
        "situation exacte.\n\n"
        "Que le Seigneur te garde, sous le regard de Marie 🙏\n\n"
        + _sig)
    return _txt


def cotis_relance_message_membre(ligne, annee_debut, reglages=None,
                                 responsable_nom=None):
    """Le message WhatsApp prêt à copier pour relancer UN membre :
    sa nature (posée par « 👤 Mon profil »), son montant, SON échéance —
    et les mots du chemin de paiement de la carte, signés comme le
    message collectif (le nom du responsable, puis « Votre responsable
    — {équipe} », v7.14.5)."""
    _r = reglages or {}
    _a, _b = int(annee_debut), int(annee_debut) + 1
    _qui = f"{ligne.get('prenom', '')} {ligne.get('nom', '')}".strip() or "Cher équipier"
    _montant = cotis_relance_fcfa(ligne.get("montant", 0))
    # v7.21.6 — LE VERSEMENT PARTIEL DANS LA RELANCE : ce qui est déjà
    # versé est honoré, le restant seul se demande.
    _verse_l = int(ligne.get("verse") or 0)
    _restant_l = int(ligne.get("restant") or 0)
    if _verse_l > 0 and _restant_l > 0:
        _montant_ligne = (f"{cotis_relance_fcfa(_restant_l)} FCFA restants "
                          f"(déjà versé {cotis_relance_fcfa(_verse_l)} sur "
                          f"{cotis_relance_fcfa(ligne.get('montant', 0))})")
    else:
        _montant_ligne = f"{_montant} FCFA"
    _ech = ligne.get("echeance_aff", "")
    _jours = ligne.get("jours")
    # v7.16.9 — LE REPORT D'ÉCHÉANCE DANS LA RELANCE : quand un report a
    # été accordé au membre, la date qui répond est la SIENNE — la relance
    # le dit (« Report accordé ») au lieu du délai de rigueur.
    _rep = bool(ligne.get("report"))
    if ligne.get("nature") == "abonnement":
        _l_nature = f"📝 Abonnement (mention « Nouveau ») — {_montant_ligne}"
        _l_ech = ((f"🗓️ Report accordé — à régler au plus tard le {_ech}")
                  if (_rep and not (_jours is not None and _jours < 0)) else
                  (f"⏰ Le {_ech} est passé — va voir ton responsable dès "
                   "aujourd'hui." if (_jours is not None and _jours < 0) else
                   f"🗓️ À régler au plus tard le {_ech}"))
    else:
        _l_nature = f"🔄 Réabonnement — {_montant_ligne}"
        _l_ech = ((f"🗓️ Report accordé — à régler au plus tard le {_ech}")
                  if (_rep and not (_jours is not None and _jours < 0)) else
                  (f"⏰ Le délai de rigueur du {_ech} est passé — va voir ton "
                   "responsable dès aujourd'hui."
                   if (_jours is not None and _jours < 0) else
                   f"🗓️ À régler au plus tard le {_ech} délai de rigueur"))
    _resp = str(responsable_nom or "").strip()
    _sig = ((f"{_resp}\n" if _resp else "")
            + f"Votre responsable — {ligne.get('equipe', '')}")
    _txt = (
        f"🙏 Bonjour {_qui},\n\n"
        f"Ta situation d'abonnement, année pastorale {_a} - {_b} :\n"
        f"{_l_nature}\n{_l_ech}\n\n"
        "💼 Paie auprès de ton responsable d'équipe — en espèces ou en "
        "mobile money (Wave, Orange Money) : il note ton paiement et "
        "t'édite ton reçu numéroté immédiatement.\n\n"
        "Merci de ne pas laisser passer le délai. Que Marie t'accompagne 🙏\n\n"
        + _sig)
    return _txt


def _cotis_cp1252(t):
    """Le texte prêt pour les polices de base du PDF : les caractères que
    Helvetica ne connaît pas (emoji…) sont retirés — le papier garde le
    français entier (accents, œ, guillemets, tirets)."""
    _out = []
    for _ch in str(t or ""):
        try:
            _ch.encode("cp1252")
            _out.append(_ch)
        except Exception:
            pass
    return "".join(_out)


def recu_cotisation_pdf(recu, porteur="Diocèse de Grand-Bassam",
                        echeance_iso="2026-12-15"):
    """LE REÇU PDF (v7.14.0) : une page A4 autonome — en-tête du porteur,
    numéro du reçu, QR de vérification, identité du fidèle, nature et
    montant, date et mode de paiement, situation à l'échéance, signature
    du responsable. `recu` porte les champs du reçu (dict) :
    numero, montant, type_abonnement, date_paiement, annee_debut,
    mode_paiement, nom, prenom, matricule, equipe, paroisse,
    enregistre_par, origine. Retourne les octets du PDF, ou None si
    reportlab manque."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm
        from reportlab.lib import colors
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                        Table, TableStyle, HRFlowable,
                                        Image as RLImage)
    except Exception:
        return None

    _bleu = colors.HexColor("#1A237E")
    _liseret = colors.HexColor("#C5CAE9")
    _or = colors.HexColor("#C9A227")

    def _sty(nom, taille=9.5, gras=False, ital=False, coul="#1a1a2e",
             centre=False, dessus=0, dessous=3):
        return ParagraphStyle(
            nom, fontName="Helvetica-Bold" if gras else
            ("Helvetica-Oblique" if ital else "Helvetica"), fontSize=taille,
            leading=taille * 1.45, textColor=colors.HexColor(coul),
            alignment=TA_CENTER if centre else 0, spaceBefore=dessus,
            spaceAfter=dessous)

    _s_mvt = _sty("mvt", 11, gras=True, coul="#1A237E", centre=True, dessous=1)
    _s_port = _sty("port", 9.2, ital=True, coul="#4527a0", centre=True, dessous=2)
    _s_titre = _sty("titre", 14.5, gras=True, coul="#1A237E", centre=True,
                    dessus=6, dessous=1)
    _s_soustitre = _sty("soustitre", 9, ital=True, coul="#555555", centre=True,
                        dessous=8)
    _s_num = _sty("num", 12.5, gras=True, coul="#1A237E", centre=True, dessous=0)
    _s_etiq = _sty("etiq", 7.8, gras=True, coul="#1A237E", dessous=2)
    _s_txt = _sty("txt", 9.5, dessous=6)
    _s_pied = _sty("pied", 7.6, coul="#888888", centre=True, dessus=10, dessous=0)
    _s_role = _sty("role", 8.6, gras=True, coul="#1A237E", centre=True, dessous=0)
    _s_nom_sig = _sty("nomsig", 8.2, coul="#444444", centre=True, dessous=0)

    _histoire = []
    _logo = None
    for _chemin in (os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "..", "images", "logo.png"),
                    os.path.join("images", "logo.png"),
                    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "..", "static", "logo_equipes_rosaire.png")):
        if os.path.exists(_chemin):
            _logo = _chemin
            break

    # ── l'en-tête du porteur ─────────────────────────────────────────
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
    _histoire.append(Paragraph(_cotis_cp1252("LES ÉQUIPES DU ROSAIRE"), _s_mvt))
    _histoire.append(Paragraph(_cotis_cp1252(str(porteur)), _s_port))
    _histoire.append(HRFlowable(width="100%", thickness=1.1, color=_or,
                                spaceBefore=2, spaceAfter=1.5))
    _histoire.append(HRFlowable(width="100%", thickness=1.1, color=_or,
                                spaceBefore=0, spaceAfter=4))

    _annee = int(recu.get("annee_debut") or get_periode_pastorale()[0])
    _titre_nature = ("ABONNEMENT" if recu.get("type_abonnement") == "abonnement"
                     else "RÉABONNEMENT")

    _histoire.append(Paragraph(_cotis_cp1252("REÇU D'ABONNEMENT"), _s_titre))
    _histoire.append(Paragraph(_cotis_cp1252(
        f"{_titre_nature} — Année pastorale {periode_affichage(_annee)}"),
        _s_soustitre))

    # ── le numéro du reçu, en tête de page ───────────────────────────
    _numbox = Table([[Paragraph(_cotis_cp1252(
        f"N° {recu.get('numero_recu', '')}"), _s_num)]], colWidths=[80 * mm])
    _numbox.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1.1, _bleu),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#E8EAF6")),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    _numbox.hAlign = "CENTER"

    # ── le QR de vérification ────────────────────────────────────────
    _qr_png = None
    try:
        _qr = qrcode.QRCode(box_size=6, border=2)
        _qr.add_data(cotis_lien_verification(recu.get("numero_recu", "")))
        _qr.make(fit=True)
        _buf = BytesIO()
        _qr.make_image(fill_color="black", back_color="white").save(_buf, format="PNG")
        _qr_png = _buf.getvalue()
    except Exception:
        _qr_png = None

    _s_legende_qr = _sty("legqr", 7.4, coul="#666666", centre=True, dessous=0)
    _ligne_top = []
    if _qr_png:
        try:
            _img_qr = RLImage(BytesIO(_qr_png), width=26 * mm, height=26 * mm)
            _ligne_top = [_numbox, _img_qr]
        except Exception:
            _ligne_top = [_numbox, Paragraph("", _s_num)]
    else:
        _ligne_top = [_numbox, Paragraph("", _s_num)]
    _rang = Table([_ligne_top], colWidths=[95 * mm, 85 * mm])
    _rang.setStyle(TableStyle([
        ("ALIGN", (0, 0), (0, 0), "CENTER"), ("ALIGN", (1, 0), (1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    _histoire.append(_rang)
    if _qr_png:
        _histoire.append(Paragraph(_cotis_cp1252(
            "Scannez ce QR pour vérifier l'authenticité du reçu (écran public)."),
            _s_legende_qr))
    _histoire.append(Spacer(1, 6 * mm))

    def _bloc(etiquette, texte):
        _histoire.append(Paragraph(_cotis_cp1252(etiquette), _s_etiq))
        _cellule = Table([[Paragraph(_cotis_cp1252(texte or "—"), _s_txt)]],
                         colWidths=[176 * mm])
        _cellule.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.7, _liseret),
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FAFAFF")),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        _histoire.append(_cellule)
        _histoire.append(Spacer(1, 4.5 * mm))

    def _date_fr(_d):
        """La date au papier français (14/11/2026) quand elle se lit, l'ISO sinon."""
        try:
            from datetime import date as _dd
            return _dd.fromisoformat(str(_d)[:10]).strftime("%d/%m/%Y")
        except Exception:
            return _d or "—"

    _fid = ((str(recu.get("prenom") or "") + " " + str(recu.get("nom") or "")).strip()
            or (recu.get("nom") or "—"))
    _montant = int(recu.get("montant") or 0)
    _mode = COTIS_MODES.get(recu.get("mode_paiement") or "", "Espèces")
    _d_paiement = _date_fr(recu.get("date_paiement"))
    # v7.14.3 — l'identifiant de la maison sur le papier : le MatLoc
    # (l'ancien champ « matricule » reste la roue de secours).
    _matloc = recu.get("matloc") or recu.get("matricule") or "—"
    _enregistré_par = recu.get("enregistre_par") or "Le responsable d'équipe"

    _bloc("Membre", f"{_fid}   ·   MatLoc : {_matloc}")
    _bloc("Équipe", recu.get("equipe") or "—")
    _bloc("Paroisse", recu.get("paroisse") or "—")
    # v7.14.3 — la nature se dit seule : « Réabonnement » / « Abonnement »
    # (la période est déjà portée par le titre du reçu).
    _bloc("Nature de l'abonnement", _titre_nature.capitalize())
    _bloc("Montant reçu", f"{_montant:,}".replace(",", " ") + " FCFA")
    _bloc("Mode de paiement", f"{_mode}  —  payé le {_d_paiement}")
    # v7.14.3 — la situation se dit sobrement : « À jour » (l'échéance et
    # la règle des montants ne voyagent plus sur le papier).
    # v7.21.6 — LE VERSEMENT PARTIEL SE DIT AU PAPIER : le total versé à
    # ce jour, l'attendu gelé au premier geste, le restant — le reçu reste
    # authentique, la situation se lit sans détour.
    _att_recu = recu.get("montant_attendu")
    if (_att_recu is not None and _montant < int(_att_recu)):
        _sit_txt = (f"Versement partiel — total versé à ce jour : {_montant:,} FCFA "
                    f"(attendu : {int(_att_recu):,} FCFA — le restant se règle "
                    "au prochain versement)").replace(",", " ")
        _bloc("Situation d'abonnement", _sit_txt)
    else:
        _bloc("Situation d'abonnement", "À jour")
    _bloc("Reçu noté par", f"{_enregistré_par}"
          + ("  —  paiement en main propre noté par le responsable"
             if (recu.get("origine") or "caisse") == "caisse" else ""))

    _histoire.append(Spacer(1, 7 * mm))
    _histoire.append(HRFlowable(width="40%", thickness=0.8, color=_liseret,
                                spaceBefore=6, spaceAfter=2))
    _histoire.append(Paragraph(_cotis_cp1252("Signature / cachet"), _s_role))
    _histoire.append(Paragraph(_cotis_cp1252(str(_enregistré_par)), _s_nom_sig))

    _histoire.append(Paragraph(_cotis_cp1252(
        f"Reçu authentifiable en ligne : {cotis_lien_verification(recu.get('numero_recu', ''))}"
        " — un reçu inventé ne vérifie rien."), _s_pied))

    try:
        _buf_pdf = BytesIO()
        _doc = SimpleDocTemplate(_buf_pdf, pagesize=A4,
                                 topMargin=14 * mm, bottomMargin=14 * mm,
                                 leftMargin=17 * mm, rightMargin=17 * mm)
        _doc.build(_histoire)
        return _buf_pdf.getvalue()
    except Exception:
        return None


def recu_pdf_de_numero(numero_recu, porteur=None, echeance=None):
    """Le PDF du reçu retrouvé par son numéro (bouton 🧾 des caisses et
    carte du membre) : les données du reçu relues en base, le PDF rendu
    comme à l'édition. None si le numéro ne renvoie à rien.
    v7.14.2 — l'échéance suit la NATURE du reçu quand on ne l'impose pas :
    les nouveaux (abonnement) jusqu'au 31 décembre, les anciens
    (réabonnement) au délai de rigueur du 15 décembre."""
    from database import cotis_recu_info, cotis_parametres_lire
    _info = cotis_recu_info(str(numero_recu))
    if not _info:
        return None
    _reglages = cotis_parametres_lire()
    if not echeance:
        echeance = str(_reglages.get(
            "cotis_echeance_abo" if (_info[2] or "") == "abonnement"
            else "cotis_echeance"))
    return recu_cotisation_pdf(
        {"numero_recu": _info[0], "montant": _info[1],
         "type_abonnement": _info[2], "date_paiement": _info[3],
         "annee_debut": _info[4], "mode_paiement": _info[5],
         "nom": _info[6], "prenom": _info[7], "matloc": _info[8],
         "equipe": _info[9], "paroisse": _info[10],
         "enregistre_par": _info[11], "origine": _info[12],
         "montant_attendu": (_info[13] if len(_info) > 13 else None)},
        porteur=porteur or _reglages.get("cotis_porteur"),
        echeance_iso=echeance)


# ======================================================================
# v7.16.6 — LES MAISONS DE LA TRÉSORERIE (la paroisse et le diocèse)
# Le constat de la maison : « la paroisse et le diocèse n'ont pas de
# trésorerie — sinon où sont-elles générées ? » — leurs caisses naissent
# ici : chaque maison porte les déclarations adressées à SON « Reçu par »
# et expédie ses propres cotisations, dues comme les autres.
# ======================================================================

def maison_versement(dest_code, titre, annee, paroisse_id=None,
                     key_prefix="mv"):
    """v7.16.6 — LA MAISON « 💰 VERSEMENT » d'une trésorerie (la caisse de
    la paroisse ou celle du diocèse). Le choix de la maison, validé par la
    maison elle-même — « le « Régler » du membre pose une déclaration
    (mode + « Reçu par ») que la trésorerie confirme dans sa maison « 💰
    Versement » — le registre ne dit réglé que par elle. Cette maison ne
    porte QUE les déclarations adressées à sa trésorerie (`dest_code`) :
    les lignes du registre déclarées ici, la mensuelle et l'abonnement
    déclarés ici. La confirmation suit le chemin de la caisse d'équipe —
    le formulaire arrive prérempli avec le mode et le « Reçu par » du
    membre, le refus se pose en deux temps — et les versements réglés ici
    s'affichent en bas, preuve de ce qui est passé chez elle. La base
    n'est écrite que par les gestes de confirmation de CETTE maison."""
    from database import (c, cotis_div_declarations_maison,
                          cotis_declarations_attente, cotis_div_regler,
                          cotis_div_type_label, cotis_div_etat,
                          cotis_div_total_du, cotis_div_montant_suggere,
                          cotis_div_declaration_annuler,
                          cotis_declaration_confirmer_mensuelle,
                          cotis_declaration_confirmer_abonnement,
                          cotis_declaration_retirer,
                          cotis_destination_label, COTIS_DESTINATIONS,
                          cotis_ve_declarations_attente, cotis_ve_confirmer,
                          cotis_ve_annuler, cotis_ve_reglees_recentes)
    _lbl_maison = cotis_destination_label(dest_code) or "Trésorerie"
    _modes_lbls = {"especes": "💵 Espèces", "wave": "🌊 Wave",
                   "orange_money": "📱 Orange Money", "mtn_momo": "🟡 MTN MoMo",
                   "autre": "💳 Autre"}
    _dest_lbls = {lbl: code for code, lbl in COTIS_DESTINATIONS}
    _mois_lbls = {1: "Janv.", 2: "Févr.", 3: "Mars", 4: "Avr.", 5: "Mai",
                  6: "Juin", 7: "Juil.", 8: "Août", 9: "Sept.", 10: "Oct.",
                  11: "Nov.", 12: "Déc."}

    def _fr(_n):
        return f"{int(_n):,}".replace(",", " ")

    def _lbl_mois_v(_lst):
        return ", ".join(_mois_lbls.get(int(_m), str(_m)) for _m in (_lst or []))

    st.markdown(f"### {titre}")
    st.caption(f"Cette maison ne porte que les versements déclarés à « {_lbl_maison} » : "
               "une déclaration confirmée ici marque la ligne réglée — le registre "
               "ne dit réglé que par elle. Les déclarations adressées à l'équipe ou "
               "à l'autre maison se confirment dans leur caisse à elles.")
    # v7.16.8 — LA NOTE DE LA MAISON (omise jusqu'ici) : le chemin des fonds,
    # posé là où la confirmation se fait — chez le trésorier qui confirme.
    # v7.19.0 — LES ADDITIFS DES TRÉSORERIES : la règle se déplie en trois
    # gestes, celle des membres qui s'enchaîne (équipe → paroisse) et celle
    # des équipes (le ✋ du responsable paroissial).
    st.info("💡 **La note de la maison** — un membre paie directement à la "
            "trésorerie de son équipe ; une équipe paie directement à la "
            "trésorerie de sa paroisse ; une paroisse paie directement à la "
            "trésorerie de son diocèse. Un paiement au-delà de son supérieur "
            "hiérarchique nécessite l'autorisation de ce dernier : "
            "un membre qui verse à sa paroisse attend le ✋ de son "
            "responsable d'équipe ; un membre qui verse à son diocèse attend "
            "le ✋ de son responsable d'équipe puis celui du responsable de "
            "sa paroisse ; une équipe qui verse à son diocèse attend le ✋ du "
            "responsable de sa paroisse.")

    _lignes_decl = cotis_div_declarations_maison(dest_code,
                                                 paroisse_id=paroisse_id,
                                                 annee_debut=annee)
    _decls_ma = cotis_declarations_attente(dest=dest_code,
                                           paroisse_id=paroisse_id,
                                           annee_debut=annee)
    # v7.19.0 — LES VERSEMENTS D'ÉQUIPES ADRESSÉS ICI (la règle 3 et le
    # direct paroissial) : la maison qui reçoit ne les voit qu'après la
    # chaîne d'autorisation complète.
    _vers_eq = cotis_ve_declarations_attente(
        dest=dest_code,
        paroisse_id=(paroisse_id if dest_code == "paroisse" else None),
        annee_debut=annee)
    _vers_eq_regles = cotis_ve_reglees_recentes(dest_code)

    # ── LE REFUS EN DEUX TEMPS (ligne ou cible) ──────────────────────────
    if st.session_state.get(f'{key_prefix}_refus_id'):
        _dr = next((_l for _l in _lignes_decl
                    if _l[0] == st.session_state[f'{key_prefix}_refus_id']),
                   None)
        if _dr:
            # v7.22.0 — le montant déclaré voyage avec la ligne.
            _decl_m_dr = ((int(_dr[13]) if (_dr[13] is not None)
                           else int(_dr[1] or 0))
                          if len(_dr) > 13 else int(_dr[1] or 0))
            st.warning(f"🕊️ Refuser la déclaration de {_dr[8]} {_dr[9]} "
                       f"({_dr[12] or '—'}) — "
                       f"{cotis_div_type_label(_dr[2]) or _dr[2]}"
                       + (f" — {_dr[4]}" if _dr[4] else "")
                       + f" · {_fr(_decl_m_dr)} FCFA) ? La ligne reprend son "
                       "« ⏳ à régler » paisible — le membre peut déclarer "
                       "à nouveau.")
            _rc1, _rc2 = st.columns(2)
            with _rc1:
                if st.button("✔️ Oui, refuser cette déclaration",
                             key=f"{key_prefix}_refus_ok"):
                    cotis_div_declaration_annuler(
                        st.session_state[f'{key_prefix}_refus_id'])
                    del st.session_state[f'{key_prefix}_refus_id']
                    st.session_state[f'{key_prefix}_flash'] = (
                        "🕊️ Déclaration refusée — la ligne attend un nouveau "
                        "versement, le membre la voit « ⏳ à régler ».")
                    st.rerun()
            with _rc2:
                if st.button("✖ Annuler", key=f"{key_prefix}_refus_non"):
                    del st.session_state[f'{key_prefix}_refus_id']
                    st.rerun()
        else:
            del st.session_state[f'{key_prefix}_refus_id']
    if st.session_state.get(f'{key_prefix}_declma_refus_id'):
        _dr_ma = next((_d for _d in _decls_ma
                       if _d[0] == st.session_state[f'{key_prefix}_declma_refus_id']),
                      None)
        if _dr_ma:
            _cote_dr = ("🧮 Mensuelle (" + _lbl_mois_v(_dr_ma[5]) + ")"
                        if _dr_ma[3] == "mensuelle" else "📅 " + _dr_ma[3])
            st.warning(f"🕊️ Refuser la déclaration de {_dr_ma[9]} {_dr_ma[10]} "
                       f"({_dr_ma[12] or '—'}) — {_cote_dr} · "
                       f"{_fr(_dr_ma[4])} FCFA ? La déclaration s'efface et "
                       "le dû reprend son « ⏳ à régler » paisible.")
            _rc_m1, _rc_m2 = st.columns(2)
            with _rc_m1:
                if st.button("✔️ Oui, refuser cette déclaration",
                             key=f"{key_prefix}_declma_refus_ok"):
                    cotis_declaration_retirer(
                        st.session_state[f'{key_prefix}_declma_refus_id'])
                    del st.session_state[f'{key_prefix}_declma_refus_id']
                    st.session_state[f'{key_prefix}_flash'] = (
                        "🕊️ Déclaration refusée — le dû attend un nouveau "
                        "versement, le membre le voit « ⏳ à régler ».")
                    st.rerun()
            with _rc_m2:
                if st.button("✖ Annuler", key=f"{key_prefix}_declma_refus_non"):
                    del st.session_state[f'{key_prefix}_declma_refus_id']
                    st.rerun()
        else:
            del st.session_state[f'{key_prefix}_declma_refus_id']

    # ── LA CONFIRMATION OUVERTE (formulaire prérempli) ───────────────────
    if st.session_state.get(f'{key_prefix}_regl_id'):
        _l_r = next((_l for _l in _lignes_decl
                     if _l[0] == st.session_state[f'{key_prefix}_regl_id']),
                    None)
        if _l_r:
            _nom_r = f"{_l_r[8]} {_l_r[9]}"
            _cote_r = (f"{cotis_div_type_label(_l_r[2]) or _l_r[2]}"
                       + (f" — {_l_r[4]}" if _l_r[4] else ""))
            # v7.22.0 — le montant déclaré se dit au mot juste (les
            # déclarations vers cette maison restent TOTALES : le
            # versement partiel ne concerne que la trésorerie de l'équipe).
            _decl_m_r = ((int(_l_r[13]) if (_l_r[13] is not None)
                          else int(_l_r[1] or 0))
                         if len(_l_r) > 13 else int(_l_r[1] or 0))
            _modes_r = list(_modes_lbls.values())
            _dests_r = list(_dest_lbls.keys())
            _idx_mode_r = (list(_modes_lbls.values()).index(
                _modes_lbls[_l_r[6]]) if _l_r[6] in _modes_lbls else 0)
            _lbl_maison_r = cotis_destination_label(dest_code)
            _idx_dest_r = (list(_dest_lbls.keys()).index(_lbl_maison_r)
                           if _lbl_maison_r in _dest_lbls else 0)
            st.info(f"🕊️ {_nom_r} ({_l_r[10] or '—'}) déclare avoir versé — "
                    f"{_cote_r} · {_fr(_decl_m_r)} FCFA du {_l_r[3] or '?'} "
                    f"({_modes_lbls.get(_l_r[6] or '', _l_r[6] or '—')}). "
                    "Vérifie et confirme : le formulaire arrive prérempli "
                    "avec sa déclaration.")
            with st.form(f"{key_prefix}_regl_form"):
                _mode_r = st.selectbox("Mode de paiement", _modes_r,
                                       index=_idx_mode_r,
                                       key=f"{key_prefix}_regl_mode")
                _dest_r = st.selectbox("Reçu par", _dests_r,
                                       index=_idx_dest_r,
                                       key=f"{key_prefix}_regl_dest",
                                       help="Là où le versement a été reçu.")
                if st.form_submit_button("💾 Noter le versement",
                                         key=f"{key_prefix}_regl_go",
                                         help="La ligne passe réglée, la "
                                              "dette du membre baisse "
                                              "aussitôt."):
                    _mode_code_r = {v: k for k, v in _modes_lbls.items()}[_mode_r]
                    if cotis_div_regler(
                            st.session_state[f'{key_prefix}_regl_id'],
                            _mode_code_r,
                            regle_par=st.session_state.get('username'),
                            destination=_dest_lbls[_dest_r]):
                        st.session_state[f'{key_prefix}_flash'] = (
                            "Ligne réglée — le membre la voit aussitôt ✅ à "
                            "jour dans son registre.")
                    else:
                        st.session_state[f'{key_prefix}_flash'] = (
                            "Le règlement n'a pas pu être posé — réessaie.")
                    del st.session_state[f'{key_prefix}_regl_id']
                    st.rerun()
            if st.button("✖ Ne rien régler pour l'instant",
                         key=f"{key_prefix}_regl_ann"):
                del st.session_state[f'{key_prefix}_regl_id']
                st.rerun()
        else:
            del st.session_state[f'{key_prefix}_regl_id']
    if st.session_state.get(f'{key_prefix}_declma_id'):
        _dc_ma = next((_d for _d in _decls_ma
                       if _d[0] == st.session_state[f'{key_prefix}_declma_id']),
                      None)
        if _dc_ma:
            (_id_d, _mid_d, _an_d, _cib_d, _mont_d, _mois_d, _decl_le_d,
             _mode_d, _dest_d, _nom_d, _pre_d, _mat_d, _eq_d, _pid_d,
             _par_d) = _dc_ma
            _modes_d = list(_modes_lbls.values())
            _dests_d = list(_dest_lbls.keys())
            _idx_mode_d = (list(_modes_d).index(_modes_lbls[_mode_d])
                           if _mode_d in _modes_lbls else 0)
            _lbl_maison_d = cotis_destination_label(dest_code)
            _idx_dest_d = (list(_dests_d).index(_lbl_maison_d)
                           if _lbl_maison_d in _dests_d else 0)
            if _cib_d == "mensuelle":
                _tarif_m_d = cotis_div_montant_suggere("mensuelle")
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
                        f"avoir versé sa mensuelle — {_lbl_mois_v(_mois_d)} · "
                        f"{_fr(_mont_d)} FCFA "
                        f"({_modes_lbls.get(_mode_d or '', _mode_d or '—')}). "
                        "Vérifie les mois et confirme : chacun se vend à ta "
                        "confirmation, la dette baisse aussitôt.")
                with st.form(f"{key_prefix}_declma_mens_form"):
                    _mois_choisis = st.multiselect(
                        "Les mois réglés par ce versement",
                        [f"{_mois_lbls.get(_m, str(_m))}" for _m in _options_d],
                        default=[f"{_mois_lbls.get(_m, str(_m))}"
                                 for _m in _defaut_d],
                        key=f"{key_prefix}_declma_mens_mois")
                    _mode_md = st.selectbox("Mode de paiement", _modes_d,
                                            index=_idx_mode_d,
                                            key=f"{key_prefix}_declma_mens_mode")
                    _dest_md = st.selectbox("Reçu par", _dests_d,
                                            index=_idx_dest_d,
                                            key=f"{key_prefix}_declma_mens_dest")
                    if st.form_submit_button("💾 Confirmer la mensuelle",
                                             key=f"{key_prefix}_declma_mens_go"):
                        _map_m = {f"{_mois_lbls.get(_m, str(_m))}": _m
                                  for _m in _options_d}
                        _codes_m = [_map_m[_l] for _l in _mois_choisis]
                        _mode_code_md = {v: k for k, v in _modes_lbls.items()}[_mode_md]
                        _nb_md = 0
                        if _codes_m:
                            _nb_md = cotis_declaration_confirmer_mensuelle(
                                _id_d, _codes_m, _mode_code_md,
                                destination=_dest_lbls[_dest_md],
                                regle_par=st.session_state.get('username'))
                        del st.session_state[f'{key_prefix}_declma_id']
                        st.session_state[f'{key_prefix}_flash'] = (
                            f"🕊️ {_nb_md} mois de mensuelle vend(s) pour "
                            f"{_nom_d} {_pre_d} — la dette baisse aussitôt."
                            if _nb_md else
                            "La confirmation n'a pas pu être posée — réessaie.")
                        st.rerun()
                if st.button("✖ Ne rien confirmer pour l'instant",
                             key=f"{key_prefix}_declma_mens_ann"):
                    del st.session_state[f'{key_prefix}_declma_id']
                    st.rerun()
            else:
                st.info(f"🕊️ {_nom_d} {_pre_d} ({_mat_d or '—'}) déclare "
                        f"avoir versé — 📅 {_cib_d} · {_fr(_mont_d)} FCFA "
                        f"({_modes_lbls.get(_mode_d or '', _mode_d or '—')}). "
                        "Vérifie le montant et confirme : le reçu numéroté "
                        "naît à ta confirmation.")
                with st.form(f"{key_prefix}_declma_abo_form"):
                    _mont_ab_d = st.number_input(
                        "Montant (FCFA)", min_value=0, value=int(_mont_d or 0),
                        step=500, key=f"{key_prefix}_declma_abo_mont",
                        help="Le montant déclaré — ajustable si la vérité "
                             "dit autre chose.")
                    _mode_ad = st.selectbox("Mode de paiement", _modes_d,
                                            index=_idx_mode_d,
                                            key=f"{key_prefix}_declma_abo_mode")
                    _dest_ad = st.selectbox("Reçu par", _dests_d,
                                            index=_idx_dest_d,
                                            key=f"{key_prefix}_declma_abo_dest")
                    if st.form_submit_button("💾 Confirmer l'abonnement",
                                             key=f"{key_prefix}_declma_abo_go"):
                        _mode_code_ad = {v: k for k, v in _modes_lbls.items()}[_mode_ad]
                        _res_ab_d = cotis_declaration_confirmer_abonnement(
                            _id_d, int(_mont_ab_d), _mode_code_ad,
                            destination=_dest_lbls[_dest_ad],
                            regle_par=st.session_state.get('username'))
                        del st.session_state[f'{key_prefix}_declma_id']
                        st.session_state[f'{key_prefix}_flash'] = (
                            f"🕊️ Abonnement de {_nom_d} {_pre_d} réglé — "
                            f"reçu {_res_ab_d[1]} posé, le membre le voit "
                            "dans son état." if _res_ab_d else
                            "La confirmation n'a pas pu être posée — réessaie.")
                        st.rerun()
                if st.button("✖ Ne rien confirmer pour l'instant",
                             key=f"{key_prefix}_declma_abo_ann"):
                    del st.session_state[f'{key_prefix}_declma_id']
                    st.rerun()
        else:
            del st.session_state[f'{key_prefix}_declma_id']

    # ── v7.19.0 — LE REFUS D'UN VERSEMENT D'ÉQUIPE (en deux temps) ───────
    if st.session_state.get(f'{key_prefix}_ve_refus_id'):
        _ve_r = next((_v for _v in _vers_eq
                      if _v[0] == st.session_state[f'{key_prefix}_ve_refus_id']),
                     None)
        if _ve_r:
            _lbl_ve_r = (f"{cotis_destination_label(_ve_r[6]) or _ve_r[6]}"
                         if dest_code != (_ve_r[6] or "") else _lbl_maison)
            st.warning(f"🕊️ Refuser le versement déclaré par l'équipe "
                       f"**{_ve_r[9]}** — {_lbl_ve_r}"
                       + (f" — {_ve_r[4]}" if _ve_r[4] else "")
                       + f" · {_fr(_ve_r[3])} FCFA du {_ve_r[7] or '?'} ? "
                       "La déclaration s'efface et l'équipe peut déclarer "
                       "à nouveau.")
            _rv1, _rv2 = st.columns(2)
            with _rv1:
                if st.button("✔️ Oui, refuser ce versement",
                             key=f"{key_prefix}_ve_refus_ok"):
                    cotis_ve_annuler(
                        st.session_state[f'{key_prefix}_ve_refus_id'])
                    del st.session_state[f'{key_prefix}_ve_refus_id']
                    st.session_state[f'{key_prefix}_flash'] = (
                        "🕊️ Versement d'équipe refusé — la déclaration "
                        "s'efface, le trésorier peut déclarer à nouveau.")
                    st.rerun()
            with _rv2:
                if st.button("✖ Annuler",
                             key=f"{key_prefix}_ve_refus_non"):
                    del st.session_state[f'{key_prefix}_ve_refus_id']
                    st.rerun()
        else:
            del st.session_state[f'{key_prefix}_ve_refus_id']

    # ── v7.19.0 — LA CONFIRMATION OUVERTE D'UN VERSEMENT D'ÉQUIPE ────────
    if st.session_state.get(f'{key_prefix}_ve_id'):
        _ve_c = next((_v for _v in _vers_eq
                      if _v[0] == st.session_state[f'{key_prefix}_ve_id']),
                     None)
        if _ve_c:
            _lbl_ve_c = cotis_destination_label(dest_code) or _lbl_maison
            st.info(f"🕊️ L'équipe **{_ve_c[9]}** déclare avoir versé à "
                    f"{_lbl_ve_c}"
                    + (f" — {_ve_c[4]}" if _ve_c[4] else "")
                    + f" · {_fr(_ve_c[3])} FCFA du {_ve_c[7] or '?'} "
                    f"({_modes_lbls.get(_ve_c[5] or '', _ve_c[5] or '—')}). "
                    "Vérifie et confirme : le formulaire arrive prérempli "
                    "avec sa déclaration.")
            with st.form(f"{key_prefix}_ve_form"):
                _modes_ve = list(_modes_lbls.values())
                _idx_mode_ve = (list(_modes_ve).index(
                    _modes_lbls[_ve_c[5]]) if _ve_c[5] in _modes_lbls else 0)
                _mode_ve = st.selectbox("Mode de paiement", _modes_ve,
                                        index=_idx_mode_ve,
                                        key=f"{key_prefix}_ve_mode")
                _dests_ve = list(_dest_lbls.keys())
                _lbl_maison_ve = (cotis_destination_label(dest_code)
                                  or _lbl_maison)
                _idx_dest_ve = (list(_dests_ve).index(_lbl_maison_ve)
                                if _lbl_maison_ve in _dests_ve else 0)
                _dest_ve = st.selectbox("Reçu par", _dests_ve,
                                        index=_idx_dest_ve,
                                        key=f"{key_prefix}_ve_dest",
                                        help="Là où le versement a été reçu.")
                if st.form_submit_button("💾 Noter le versement",
                                         key=f"{key_prefix}_ve_go",
                                         help="La déclaration de l'équipe "
                                              "passe réglée — le trésorier "
                                              "la voit aussitôt ✅."):
                    _mode_code_ve = ({v: k for k, v in _modes_lbls.items()}
                                     [_mode_ve])
                    if cotis_ve_confirmer(
                            st.session_state[f'{key_prefix}_ve_id'],
                            _mode_code_ve,
                            regle_par=st.session_state.get('username'),
                            destination=_dest_lbls[_dest_ve]):
                        st.session_state[f'{key_prefix}_flash'] = (
                            f"Versement de l'équipe {_ve_c[9]} réglé — le "
                            "trésorier la voit aussitôt ✅ à jour.")
                    else:
                        st.session_state[f'{key_prefix}_flash'] = (
                            "Le règlement n'a pas pu être posé — réessaie.")
                    del st.session_state[f'{key_prefix}_ve_id']
                    st.rerun()
            if st.button("✖ Ne rien régler pour l'instant",
                         key=f"{key_prefix}_ve_ann"):
                del st.session_state[f'{key_prefix}_ve_id']
                st.rerun()
        else:
            del st.session_state[f'{key_prefix}_ve_id']

    # ── LE MOT DE LA MAISON (flash) ──────────────────────────────────────
    if st.session_state.get(f'{key_prefix}_flash'):
        st.success(st.session_state[f'{key_prefix}_flash'])
        del st.session_state[f'{key_prefix}_flash']

    # ── LES DÉCLARATIONS DE LIGNES ADRESSÉES ICI ─────────────────────────
    st.markdown(f"#### ⏳ Versements déclarés ici — {len(_lignes_decl):02d} "
                "ligne(s)")
    if not _lignes_decl:
        st.success("🎉 Rien en attente ici — aucune déclaration adressée à "
                   f"« {_lbl_maison} » pour cette année.")
    for _l in _lignes_decl:
        _lcol, _xcol = st.columns([7, 1])
        with _lcol:
            st.warning(f"🕊️ {_l[8]} {_l[9]} ({_l[10] or '—'}) déclare avoir "
                       f"versé — {cotis_div_type_label(_l[2]) or _l[2]}"
                       + (f" — {_l[4]}" if _l[4] else "")
                       + f" · {_fr(_l[1])} FCFA du {_l[3] or '?'} · "
                       f"{_modes_lbls.get(_l[6] or '', _l[6] or '—')}"
                       + (f" · {(_l[11] or '')}" if _l[11] else ""))
        with _xcol:
            _b1, _b2 = st.columns(2)
            with _b1:
                if st.button("✅", key=f"{key_prefix}_regl_{_l[0]}",
                             help="Confirmer cette déclaration — le "
                                  "formulaire arrive prérempli avec le mode "
                                  "et le « Reçu par » du membre."):
                    st.session_state[f'{key_prefix}_regl_id'] = _l[0]
                    st.rerun()
            with _b2:
                if st.button("✖", key=f"{key_prefix}_ref_{_l[0]}",
                             help="Refuser cette déclaration (avec "
                                  "confirmation) — la ligne reprend son "
                                  "« ⏳ à régler »."):
                    st.session_state[f'{key_prefix}_refus_id'] = _l[0]
                    st.rerun()

    # ── LES DÉCLARATIONS DE LA MENSUELLE ET DE L'ABONNEMENT ADRESSÉES ICI ─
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
                st.warning(f"🕊️ {_d_ma[9]} {_d_ma[10]} ({_d_ma[12] or '—'}) "
                           f"déclare avoir versé — {_cote_d} · "
                           f"{_fr(_d_ma[4])} FCFA · "
                           f"{_modes_lbls.get(_d_ma[7] or '', _d_ma[7] or '—')}")
            with _xcol_d:
                _bx1, _bx2 = st.columns(2)
                with _bx1:
                    if st.button("✅", key=f"{key_prefix}_declma_go_{_d_ma[0]}",
                                 help="Confirmer cette déclaration — le "
                                      "formulaire arrive prérempli."):
                        st.session_state[f'{key_prefix}_declma_id'] = _d_ma[0]
                        st.rerun()
                with _bx2:
                    if st.button("✖", key=f"{key_prefix}_declma_ref_{_d_ma[0]}",
                                 help="Refuser cette déclaration (avec "
                                      "confirmation) — le dû reprend son "
                                      "« ⏳ à régler » paisible."):
                        st.session_state[f'{key_prefix}_declma_refus_id'] = _d_ma[0]
                        st.rerun()

    # ── v7.19.0 — LES VERSEMENTS DES ÉQUIPES ADRESSÉS ICI (la règle 3 et
    #    le direct paroissial) : la déclaration du trésorier d'équipe
    #    parvenue chez SA maison — confirmée ou refusée à son geste. ─────
    st.markdown(f"#### 💼 Versements des équipes — {len(_vers_eq):02d} "
                "déclaration(s)")
    if not _vers_eq:
        st.success("🎉 Rien en attente ici — aucun versement d'équipe "
                   f"adressé à « {_lbl_maison} » pour cette année.")
    for _v_eq in _vers_eq:
        (_id_ve, _eqid_ve, _an_ve, _mont_ve, _prec_ve, _mode_ve, _dest_ve,
         _decl_ve, _decl_par_ve, _nom_eq_ve, _pid_ve) = _v_eq
        _seg_par_ve = ""
        if dest_code == "diocese":
            _par_ve_nom = c.execute("SELECT nom FROM paroisses WHERE id=?",
                                    (_pid_ve,)).fetchone()
            if _pid_ve:
                _nom_par_ve = (_par_ve_nom[0] if (_par_ve_nom and _par_ve_nom[0])
                               else "—")
                _seg_par_ve = f" · paroisse {_nom_par_ve}"
        _lcol_ve, _xcol_ve = st.columns([7, 1])
        with _lcol_ve:
            st.warning(f"🕊️ L'équipe **{_nom_eq_ve}** déclare avoir versé à "
                       f"{cotis_destination_label(_dest_ve) or _dest_ve}"
                       + (f" — {_prec_ve}" if _prec_ve else "")
                       + f" · {_fr(_mont_ve)} FCFA du {_decl_ve or '?'} · "
                       f"{_modes_lbls.get(_mode_ve or '', _mode_ve or '—')}"
                       + _seg_par_ve)
        with _xcol_ve:
            _bv1, _bv2 = st.columns(2)
            with _bv1:
                if st.button("✅", key=f"{key_prefix}_ve_go_{_id_ve}",
                             help="Confirmer ce versement — le formulaire "
                                  "arrive prérempli avec la déclaration de "
                                  "l'équipe."):
                    st.session_state[f'{key_prefix}_ve_id'] = _id_ve
                    st.rerun()
            with _bv2:
                if st.button("✖", key=f"{key_prefix}_ve_ref_{_id_ve}",
                             help="Refuser ce versement (avec confirmation) "
                                  "— la déclaration s'efface et l'équipe "
                                  "peut déclarer à nouveau."):
                    st.session_state[f'{key_prefix}_ve_refus_id'] = _id_ve
                    st.rerun()
    if _vers_eq_regles:
        st.caption("🕊️ Versements d'équipes réglés ici ces dernières "
                   "72 heures :")
        for _vr_eq in _vers_eq_regles:
            st.markdown(
                f"<span style='font-size:0.8rem; color:#1b5e20;'>"
                f"{str(_vr_eq[5] or '')[:16].replace('T', ' à ')} · équipe "
                f"{_vr_eq[9]}"
                + (f" — {_vr_eq[2]}" if _vr_eq[2] else "")
                + f" · {_fr(_vr_eq[1])} FCFA · "
                f"{_modes_lbls.get(_vr_eq[3] or '', _vr_eq[3] or '—')} ✅"
                "</span>", unsafe_allow_html=True)

    # ── LES VERSEMENTS RÉGLÉS ICI (les dernières 24 heures — trois jours
    #    sous les yeux, la fenêtre reste de trois jours) ─────────────────
    _clause_par = ("AND m.paroisse_id=?" if paroisse_id else "")
    _args_rec = ([dest_code, paroisse_id] if paroisse_id else [dest_code])
    _recus = c.execute(f"""SELECT d.montant, d.type_cotisation, d.date_versement,
                                  d.precision, d.mode_paiement, d.regle_le,
                                  m.nom, m.prenom, e.nom_equipe
                           FROM cotisations_diverses d
                           JOIN membres m ON d.membre_id=m.id
                           LEFT JOIN equipes e ON m.equipe_id=e.id
                           WHERE m.statut='actif' AND d.destination=?
                                 AND d.regle_le IS NOT NULL
                                 AND d.regle_le >= datetime('now', '-3 days')
                                 {_clause_par}
                           ORDER BY d.regle_le DESC LIMIT 12""",
                       _args_rec).fetchall()
    _recus_abo = c.execute(f"""SELECT a.numero_recu, a.montant, a.type_abonnement,
                                      a.date_paiement, a.mode_paiement, a.cree_le,
                                      m.nom, m.prenom
                               FROM abonnements a
                               JOIN membres m ON a.membre_id=m.id
                               WHERE m.statut='actif' AND a.statut='paye'
                                     AND a.destination=?
                                     AND COALESCE(a.cree_le, a.date_paiement)
                                         >= date('now', '-3 days')
                                     {_clause_par}
                               ORDER BY a.id DESC LIMIT 12""",
                           _args_rec).fetchall()
    if _recus or _recus_abo:
        st.markdown("#### ✅ Reçus ici — les dernières 24 heures")
        for _r in _recus:
            st.markdown(
                f"<span style='font-size:0.8rem; color:#1b5e20;'>"
                f"{str(_r[5] or '')[:16].replace('T', ' à ')} · {_r[6]} {_r[7]}"
                + (f" ({_r[8] or '—'})" if _r[8] else "")
                + f" — {cotis_div_type_label(_r[1]) or _r[1]}"
                + (f" — {_r[3]}" if _r[3] else "")
                + f" · {_fr(_r[0])} FCFA · "
                f"{_modes_lbls.get(_r[4] or '', _r[4] or '—')} ✅</span>",
                unsafe_allow_html=True)
        for _ra in _recus_abo:
            _nat_ra = ("Abonnement" if _ra[2] == "abonnement"
                       else "Réabonnement")
            st.markdown(
                f"<span style='font-size:0.8rem; color:#1b5e20;'>"
                f"{str(_ra[5] or _ra[3] or '')[:16].replace('T', ' à ')} · "
                f"{_ra[6]} {_ra[7]} — 📅 {_nat_ra} · {_fr(_ra[1])} FCFA · "
                f"{_modes_lbls.get(_ra[4] or '', _ra[4] or '—')} · "
                f"reçu {_ra[0]} ✅</span>", unsafe_allow_html=True)
        st.caption("🕊️ Ce qui vient d'être confirmé reste trois jours sous les "
                   "yeux, le temps de vérifier tranquillement, puis dort au "
                   "registre de l'année.")


def formulaire_expedition_zone(zone, annee, key_prefix, paroisse_id=None,
                               origine="caisse_paroisse"):
    """v7.16.6 — L'EXPÉDITION DES CAISSES DE LA PAROISSE ET DU DIOCÈSE (la
    maison : « toutes les expéditions sorties d'une trésorerie sont dues —
    à l'exception de celle à choix ; à ce titre, elles subissent le même
    mode opératoire que les autres cotisations »). Le même form que la
    caisse d'équipe — la catégorie, le montant (le tarif réglé dans « 💼
    Caisse du diocèse », 0 = libre), la date, la précision, « ⛓️
    Obligatoire / 🕊️ À choix » avec son échéance — mais les destinataires
    se choisissent à l'échelle de la maison : toutes les équipes de la
    paroisse ou certaines (zone='paroisse'), toutes les paroisses du
    diocèse ou certaines (zone='diocese'). Le pas de doublon de la Note
    veille sur la pose entière, et le retrait d'une expédition entière
    suit, borné aux membres de la maison. La base n'est écrite que par
    cotis_div_envoyer_groupe et cotis_div_supprimer_groupe_membres."""
    from database import (c, cotis_div_envoyer_groupe,
                          cotis_div_montant_suggere, cotis_div_type_label,
                          cotis_div_parametres_lire,
                          cotis_div_supprimer_groupe_membres,
                          COTIS_DIV_TYPES, COTIS_DIV_TYPES_EXP)
    _modes_lbls = {"especes": "💵 Espèces", "wave": "🌊 Wave",
                   "orange_money": "📱 Orange Money", "mtn_momo": "🟡 MTN MoMo",
                   "autre": "💳 Autre"}

    def _fr(_n):
        return f"{int(_n):,}".replace(",", " ")

    if zone == "paroisse":
        st.markdown("### ✨ Cotisations diverses — l'expédition de la paroisse")
        st.caption("La paroisse expédie une cotisation à ses équipes — chaque "
                   "membre la voit aussitôt « ⏳ à régler » dans « 💰 État de mes "
                   "cotisations », avec son bouton « Régler » (déclaration mode + "
                   "« Reçu par »), comme toute expédition d'une trésorerie.")
    else:
        st.markdown("### ✨ Cotisations diverses — l'expédition du diocèse")
        st.caption("Le diocèse expédie une cotisation à ses paroisses — chaque "
                   "membre concerné la voit aussitôt « ⏳ à régler » dans « 💰 "
                   "État de mes cotisations », avec son bouton « Régler », comme "
                   "toute expédition d'une trésorerie.")

    if st.session_state.get(f'{key_prefix}_flash'):
        st.success(st.session_state[f'{key_prefix}_flash'])
        del st.session_state[f'{key_prefix}_flash']

    _tarifs_aide = " · ".join(
        (f"{_lbl} {_fr(cotis_div_montant_suggere(_cd))} FCFA"
         if cotis_div_montant_suggere(_cd) > 0 else f"{_lbl} libre")
        for _cd, _lbl in COTIS_DIV_TYPES)
    _lbls_types = [
        (f"{_lbl} — {_fr(cotis_div_montant_suggere(_cd))} FCFA (tarif réglé)"
         if cotis_div_montant_suggere(_cd) > 0 else f"{_lbl} — saisie libre")
        for _cd, _lbl in COTIS_DIV_TYPES]

    if zone == "paroisse":
        _equipes = c.execute("SELECT id, nom_equipe FROM equipes "
                             "WHERE paroisse_id=? ORDER BY nom_equipe",
                             (paroisse_id,)).fetchall()
        _choix_lbls = [e[1] for e in _equipes]
        _cible_toutes = "⛪ Toutes mes équipes — chaque membre reçoit"
        _cible_lbl = "Les équipes qui reçoivent (laisse vide si « Toutes » est cochée)"
    else:
        _paroisses = c.execute("SELECT id, nom FROM paroisses ORDER BY nom").fetchall()
        _choix_lbls = [p[1] for p in _paroisses]
        _cible_toutes = "🏘️ Toutes les paroisses — chaque membre reçoit"
        _cible_lbl = "Les paroisses qui reçoivent (laisse vide si « Toutes » est cochée)"

    with st.form(f"{key_prefix}_expedie"):
        _type_lbl = st.selectbox("Catégorie de cotisation", _lbls_types,
                                 key=f"{key_prefix}_type_exp")
        _idx_type = (_lbls_types.index(_type_lbl)
                     if _type_lbl in _lbls_types else 0)
        _code = COTIS_DIV_TYPES[_idx_type][0]
        _sug = cotis_div_montant_suggere(_code)
        _ec1, _ec2 = st.columns(2)
        with _ec1:
            _montant = st.number_input(
                "Montant (FCFA)", min_value=0, value=int(_sug), step=100,
                key=f"{key_prefix}_mont_exp",
                help=("Tarifs réglés dans « 💼 Caisse du diocèse » : "
                      + _tarifs_aide + " — le champ reste ajustable."))
        with _ec2:
            _dv = st.date_input("Date de la cotisation", value=date.today(),
                                key=f"{key_prefix}_date_exp",
                                help="La date de la fête, de l'échéance ou du "
                                     "versement — celle qui la situe dans "
                                     "l'année.")
        _ee1, _ee2 = st.columns(2)
        with _ee1:
            _texp_lbl = st.radio(
                "Type d'expédition",
                [lbl for _c, lbl in COTIS_DIV_TYPES_EXP],
                index=0, horizontal=True, key=f"{key_prefix}_texp",
                help="Obligatoire : le membre la règle (elle reste visible "
                     "jusqu'au règlement). À choix : une contribution que "
                     "chacun peut prendre ou non — elle quitte son état "
                     "seule, à minuit le lendemain de son échéance.")
        with _ee2:
            _ech_exp = st.date_input(
                "Échéance (utile pour « 🕊️ À choix »)",
                value=date.today() + timedelta(days=30),
                key=f"{key_prefix}_ech_exp",
                help="Pour une « À choix » : le membre la voit jusqu'à "
                     "minuit le lendemain de cette date, puis elle "
                     "disparaît seule de son état et des attentes. Pour "
                     "une « Obligatoire », ce champ dort.")
        _precision = st.text_input(
            "Précision — nomme la cotisation (facultatif)",
            max_chars=80, key=f"{key_prefix}_precision",
            placeholder="ex. Contribution diocésaine, Fête paroissiale…",
            help=("Les quatre catégories peuvent être précisées d'un mot à "
                  "toi — le membre relit ce nom dans son état."))
        _toutes = st.checkbox(_cible_toutes, key=f"{key_prefix}_toutes",
                              help="Une ligne par membre de la maison — "
                                   "chacun la voit aussitôt dans « 💰 État "
                                   "de mes cotisations ».")
        _choisis = st.multiselect(_cible_lbl, options=_choix_lbls,
                                  key=f"{key_prefix}_dest")
        if st.form_submit_button("📮 Expédier", key=f"{key_prefix}_exp_go",
                                 help="Une ligne à régler par membre choisi, "
                                      "signée à ton nom — chacun la voit "
                                      "aussitôt en vert dans son registre."):
            _ids_cibles = []
            if zone == "paroisse":
                if _toutes:
                    _ids_cibles = [r[0] for r in c.execute(
                        """SELECT m.id FROM membres m
                           JOIN equipes e ON m.equipe_id=e.id
                           WHERE e.paroisse_id=? AND m.statut='actif'""",
                        (paroisse_id,)).fetchall()]
                else:
                    _sel_ids = [e[0] for e in _equipes if e[1] in _choisis]
                    if _sel_ids:
                        _ph = ",".join("?" * len(_sel_ids))
                        _ids_cibles = [r[0] for r in c.execute(
                            f"""SELECT id FROM membres
                                WHERE equipe_id IN ({_ph}) AND statut='actif'""",
                            _sel_ids).fetchall()]
            else:
                if _toutes:
                    _ids_cibles = [r[0] for r in c.execute(
                        "SELECT id FROM membres WHERE statut='actif'").fetchall()]
                else:
                    _sel_ids = [p[0] for p in _paroisses if p[1] in _choisis]
                    if _sel_ids:
                        _ph = ",".join("?" * len(_sel_ids))
                        _ids_cibles = [r[0] for r in c.execute(
                            f"""SELECT id FROM membres
                                WHERE paroisse_id IN ({_ph}) AND statut='actif'""",
                            _sel_ids).fetchall()]
            if not _ids_cibles:
                st.warning("Choisis d'abord qui reçoit — toute la maison, ou "
                           "des équipes / paroisses seulement.")
            else:
                _texp_code = {lbl: code
                              for code, lbl in COTIS_DIV_TYPES_EXP}[_texp_lbl]
                _ech_pos = (_ech_exp if _texp_code == "choix" else None)
                _nb = cotis_div_envoyer_groupe(
                    _ids_cibles, annee, _code, int(_montant),
                    date_versement=_dv,
                    enregistre_par=st.session_state.get('username'),
                    origine=origine,
                    precision=(_precision or "").strip() or None,
                    type_expedition=_texp_code, echeance=_ech_pos)
                if _nb == -1:
                    st.session_state[f'{key_prefix}_flash'] = (
                        "🕊️ Pas de doublon : une expédition identique (même "
                        "catégorie, même montant, même date, même précision) "
                        "est déjà au registre d'au moins un des membres "
                        "choisis et n'est pas encore éteinte — rien n'a été "
                        "posé une seconde fois.")
                elif _nb:
                    _plur = "s" if _nb > 1 else ""
                    _seg_texp = (" · 🕊️ à choix (jusqu'au "
                                 + _ech_exp.strftime("%d/%m/%Y") + ")"
                                 if _texp_code == "choix" else "")
                    st.session_state[f'{key_prefix}_flash'] = (
                        f"✅ {cotis_div_type_label(_code)} de {_fr(_montant)} "
                        f"FCFA du {_dv.strftime('%d/%m/%Y')}{_seg_texp} "
                        f"expédiée à {_nb} membre{_plur} — chacun la voit "
                        "aussitôt « ⏳ à régler » dans « 💰 État de mes "
                        "cotisations ».")
                else:
                    st.session_state[f'{key_prefix}_flash'] = (
                        "L'expédition n'a pas pu être posée — réessaie.")
                st.rerun()

    # ── RETIRER UNE EXPÉDITION (bornée aux membres de la maison) ────────
    if zone == "paroisse":
        _membres_zone = [r[0] for r in c.execute(
            """SELECT m.id FROM membres m
               JOIN equipes e ON m.equipe_id=e.id
               WHERE e.paroisse_id=? AND m.statut='actif'""",
            (paroisse_id,)).fetchall()]
    else:
        _membres_zone = [r[0] for r in c.execute(
            "SELECT id FROM membres WHERE statut='actif'").fetchall()]
    _exps_zone = []
    if _membres_zone:
        _ph_z = ",".join("?" * len(_membres_zone)) if len(_membres_zone) <= 400 else None
        if _ph_z:
            _exps_zone = c.execute(f"""SELECT type_cotisation, montant,
                                              date_versement, precision,
                                              enregistre_par, cree_le,
                                              COUNT(*),
                                              SUM(CASE WHEN regle_le IS NOT NULL
                                                       THEN 1 ELSE 0 END),
                                              type_expedition, echeance
                                       FROM cotisations_diverses
                                       WHERE membre_id IN ({_ph_z})
                                       AND annee_debut=?
                                       GROUP BY type_cotisation, montant,
                                                date_versement, precision,
                                                enregistre_par, cree_le,
                                                type_expedition, echeance
                                       ORDER BY cree_le DESC""",
                                   _membres_zone + [annee]).fetchall()
        else:
            # maison très peuplée : la lecture passe par les équipes / paroisses
            if zone == "paroisse":
                _exps_zone = c.execute(f"""SELECT type_cotisation, montant,
                                                  date_versement, precision,
                                                  enregistre_par, cree_le,
                                                  COUNT(*),
                                                  SUM(CASE WHEN regle_le IS NOT NULL
                                                           THEN 1 ELSE 0 END),
                                                  type_expedition, echeance
                                           FROM cotisations_diverses
                                           WHERE membre_id IN (SELECT m.id FROM membres m
                                                               JOIN equipes e ON m.equipe_id=e.id
                                                               WHERE e.paroisse_id=? AND m.statut='actif')
                                           AND annee_debut=?
                                           GROUP BY type_cotisation, montant,
                                                    date_versement, precision,
                                                    enregistre_par, cree_le,
                                                    type_expedition, echeance
                                           ORDER BY cree_le DESC""",
                                       (paroisse_id, annee)).fetchall()
            else:
                _exps_zone = c.execute(f"""SELECT type_cotisation, montant,
                                                  date_versement, precision,
                                                  enregistre_par, cree_le,
                                                  COUNT(*),
                                                  SUM(CASE WHEN regle_le IS NOT NULL
                                                           THEN 1 ELSE 0 END),
                                                  type_expedition, echeance
                                           FROM cotisations_diverses
                                           WHERE membre_id IN (SELECT id FROM membres
                                                               WHERE statut='actif')
                                           AND annee_debut=?
                                           GROUP BY type_cotisation, montant,
                                                    date_versement, precision,
                                                    enregistre_par, cree_le,
                                                    type_expedition, echeance
                                           ORDER BY cree_le DESC""",
                                       (annee,)).fetchall()
    if _exps_zone:
        st.markdown("#### 🗑️ Retirer une expédition")
        st.caption("La ligne expédiée par cette maison se retire d'un seul "
                   "geste, pour tous les membres concernés — confirmation en "
                   "deux temps, comme chaque retrait.")
        _lbls_exp = []
        for _e in _exps_zone:
            _d_e = safe_date(_e[2])
            _d_txt_e = _d_e.strftime("%d/%m/%Y") if _d_e else (_e[2] or "—")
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
                                key=f"{key_prefix}_batch_sel")
        if st.button("🗑️ Retirer cette expédition",
                     key=f"{key_prefix}_batch_go",
                     help="Ouvre la confirmation — rien ne quitte le registre "
                          "sans un deuxième geste."):
            st.session_state[f'{key_prefix}_batch'] = _exps_zone[_lbls_exp.index(_sel_exp)]
            st.rerun()
    if st.session_state.get(f'{key_prefix}_batch'):
        _b = st.session_state[f'{key_prefix}_batch']
        _d_b = safe_date(_b[2])
        _d_txt_b = _d_b.strftime("%d/%m/%Y") if _d_b else (_b[2] or "—")
        st.warning(f"🗑️ Retirer « {cotis_div_type_label(_b[0]) or _b[0]}"
                   + (f" — {_b[3]}" if _b[3] else "")
                   + f" · {_fr(_b[1])} FCFA du {_d_txt_b} » pour les "
                   f"{int(_b[6])} membre(s) concerné(s) — dont "
                   f"{int(_b[7] or 0)} versement(s) déjà réglé(s) ?")
        _bb1, _bb2 = st.columns(2)
        with _bb1:
            if st.button("✔️ Oui, tout retirer", key=f"{key_prefix}_batch_ok"):
                _n_b = cotis_div_supprimer_groupe_membres(
                    _membres_zone, annee, _b[0], int(_b[1]), _b[2],
                    precision=_b[3], enregistre_par=_b[4], cree_le=_b[5],
                    type_expedition=_b[8], echeance=_b[9])
                del st.session_state[f'{key_prefix}_batch']
                if _n_b:
                    st.session_state[f'{key_prefix}_flash'] = (
                        f"🗑️ L'expédition a quitté le registre de {_n_b} "
                        "membre(s) — tous les concernés la voient partir.")
                else:
                    st.session_state[f'{key_prefix}_flash'] = (
                        "Rien à retirer — l'expédition n'était déjà plus là.")
                st.rerun()
        with _bb2:
            if st.button("✖ Annuler", key=f"{key_prefix}_batch_non"):
                del st.session_state[f'{key_prefix}_batch']
                st.rerun()


def gestion_maintenance_site():
    """v7.18.2 — LE PANNEAU BLEU DE MAINTENANCE (la gestion). La maison
    écrit son annonce une fois depuis son panneau de bord (paroisse ou
    diocèse) : le mot s'affiche AUSSITÔT à tous — visiteurs sur la page
    d'accueil comme membres dans chaque vue — sans redéploiement, et un
    geste « 🧹 » l'éteint quand la maintenance est rentrée. Aucune annonce
    en réserve : le panneau dort, la lecture ne coûte rien."""
    try:
        _actuel = maintenance_site_lire()
    except Exception:
        return
    st.markdown("---")
    st.markdown("### 🛠️ Maintenance du site")
    st.caption("L'annonce s'affiche aussitôt en panneau bleu à tous — visiteurs "
               "et membres — sans redéploiement. Exemple : « Maintenance prévue "
               "cette nuit de 23 h à 23 h 40 — le site sera momentanément "
               "indisponible ; les Espaces de prière hors ligne restent ouverts. »")
    if _actuel:
        st.info("🛠️ Annonce affichée actuellement : " + _actuel)
    _nouveau = st.text_area(
        "L'annonce du panneau bleu (laisser vide pour éteindre le panneau)",
        value=_actuel or "", height=90, key="maintenance_site_annonce")
    _g1, _g2 = st.columns(2)
    with _g1:
        if st.button("📢 Poser l'annonce", key="maintenance_site_poser",
                     disabled=not _nouveau.strip()):
            if maintenance_site_definir(_nouveau):
                st.success("L'annonce s'affiche à tous.")
                st.rerun()
    with _g2:
        if st.button("🧹 Éteindre le panneau", key="maintenance_site_eteindre",
                     disabled=not _actuel):
            if maintenance_site_definir(""):
                st.success("Le panneau est éteint — la maison est rentrée.")
                st.rerun()
