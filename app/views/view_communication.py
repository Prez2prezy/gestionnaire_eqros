# ====================================================================
# views/view_communication.py — VERSION 2.0 (soumission pure)
# La cellule prépare et SOUMET ; le diocèse valide au SAS et publie.
# 7 onglets : 🙏 Prière/Méditation · 📺 Bandes défilantes · 🖼️ Affiches & B-A
# (publication simple : actualités) · 🕯️ Thème pastoral · 🖼️ Galerie +
# (Souvenirs 🏞️ / Témoignages 💬 — v7.27.0) · 🎵 Musique · 📔 Journal
# v2.1 (v7.8.5) : l'onglet 🕯️ Thème pastoral accueille aussi la zone
# « Le feuillet mensuel en Équipe » (déplacée du SAS diocèse ; numérotée
# « 1. » depuis la v7.10.2, avec « 1 Bis. » pour le questionnaire).
# Les évènements avec Réponse de Communion relèvent EXCLUSIVEMENT de l'agenda
# (canal des responsables d'équipe) — jamais de ce canal.
# v7.27.0 : DEUX AVANCÉES — ① l'onglet « 🖼️ Galerie + » rejoint ce canal
# (avant « 🎵 Musique ») : la cellule pose les Souvenirs et Témoignages,
# le diocèse valide au SAS, la communauté lit dans l'Espace de Prière.
# ② l'✨ Évangile (AELF) se prépare EN AVANCE : un curseur de date
# (« ⬅️ Hier / Demain ➡️ », comme sur aelf.org) choisit le jour, et après
# chaque soumission d'Évangile la date avance d'elle-même au lendemain —
# le lendemain, le surlendemain, les jours suivants s'enchaînent, la date
# ne revient JAMAIS en arrière ni à aujourd'hui tant qu'on programme.
# Marqueurs : Ctrl+F → "VERSION 2.0", "_onglet_actualites".
# ====================================================================
import streamlit as st
import html
from datetime import date, timedelta
from database import c, commit_and_sync
from services import (sauvegarder_illustration, sauvegarder_photo_locale, urls_galerie,
                      sauvegarder_audio, sauvegarder_video,
                      envoyer_notification_telegram, get_periode_pastorale,
                      afficher_messages_flash)
from components import gerer_feuillet_mensuel, gerer_questionnaire_feuillet
import aelf  # v7.18.4 — l'Évangile du jour (source AELF, aelf.org)


def _liste_paroisses():
    """Liste des paroisses pour le choix de cible (id, nom)."""
    return c.execute("SELECT id, nom FROM paroisses ORDER BY nom").fetchall()


def _assurer_table():
    """Crée la table des soumissions si absente (idempotent, sans risque)."""
    c.execute("""CREATE TABLE IF NOT EXISTS soumissions_comm (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    auteur_id INTEGER, type_contenu TEXT, titre TEXT,
                    contenu_texte TEXT, image_url TEXT, fichier_url TEXT,
                    video_url TEXT, date_evenement TEXT, lieu TEXT,
                    statut TEXT DEFAULT 'attente', motif_refus TEXT,
                    date_soumission TEXT, paroisse_cible INTEGER,
                    date_publication_prevue TEXT)""")
    try:
        c.execute("SELECT paroisse_cible FROM soumissions_comm LIMIT 1")
    except Exception:
        try:
            c.execute("ALTER TABLE soumissions_comm ADD COLUMN paroisse_cible INTEGER")
        except Exception:
            pass
    try:
        c.execute("SELECT date_publication_prevue FROM soumissions_comm LIMIT 1")
    except Exception:
        try:
            c.execute("ALTER TABLE soumissions_comm ADD COLUMN date_publication_prevue TEXT")
        except Exception:
            pass
    commit_and_sync()


LIBELLES = {"priere": "🙏 Prière", "meditation": "📖 Méditation",
            "audio": "🎵 Musique", "annonce_defilante": "📺 Bande défilante",
            "actualite": "📰 Actualité (affiche/BA)",
            "theme_pastoral": "🕯️ Thème pastoral",
            "evenement": "📅 Évènement (historique)",
            "feuillet": "📖 Feuillet mensuel de prière",
            # v7.27.0 — la Galerie + passe par le SAS, comme le reste :
            # les types portent les valeurs EXACTES de galerie_plus.rubrique
            "souvenirs": "🖼️ Souvenir (Galerie +)",
            "temoignages": "💬 Témoignage (Galerie +)"}

STATUTS = {"attente": "🟡 En attente de validation du diocèse",
           "programme": "🗓️ Programmée par le diocèse (publication auto à l'échéance)",
           "publie": "✅ Publiée par le diocèse",
           "refuse": "❌ Refusée par le diocèse"}


def _soumettre(d):
    """RÈGLE MÉTIER DÉFINITIVE : la cellule ne publie JAMAIS d'elle-même.
    L'accord du diocèse est obligatoire (sas de validation)."""
    c.execute("""INSERT INTO soumissions_comm
                 (auteur_id, type_contenu, titre, contenu_texte, image_url,
                  fichier_url, video_url, date_evenement, lieu, statut,
                  date_soumission, paroisse_cible)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'attente', ?, ?)""",
              (st.session_state.get('user_id'), d.get("type_contenu"),
               d.get("titre"), d.get("contenu_texte"), d.get("image_url"),
               d.get("fichier_url"), d.get("video_url"),
               d.get("date_evenement"), d.get("lieu"),
               date.today().isoformat(), d.get("paroisse_cible")))
    commit_and_sync()
    try:
        envoyer_notification_telegram(
            "📡 <b>Service Communication</b> — nouvelle soumission À VALIDER : "
            + html.escape(d.get("titre") or "(sans titre)"))
    except Exception:
        pass
    st.success("📨 Soumission transmise au diocèse. Rien ne sera publié sans sa validation.")


def _choisir_cible():
    """Selectbox commun « 🎯 Cible de publication » → id paroisse ou None."""
    _paroisses = _liste_paroisses()
    _opts = ["🌍 Diocèse (tous)"] + [f"🏘️ Paroisse : {p[1]}" for p in _paroisses]
    _cible_lbl = st.selectbox("🎯 Cible de publication", _opts)
    _cible = None if _cible_lbl.startswith("🌍") else _paroisses[[i for i, o in enumerate(_opts) if o == _cible_lbl][0] - 1][0]
    return _cible


def _bandeau():
    st.markdown('<div style="background:linear-gradient(135deg,#1A237E 0%,#283593 100%);'
                ' padding:18px; border-radius:15px; text-align:center; margin-bottom:15px;">'
                '<div style="color:#FFD700; font-size:1.15rem; font-weight:bold;">'
                '📡 Service Communication — Diocèse de Grand-Bassam</div>'
                '<div style="color:#e8eaf6; font-size:0.85rem; margin-top:4px;">'
                'Je prépare, le diocèse publie — chaque contenu passe par sa validation</div></div>',
                unsafe_allow_html=True)


# ---------------- 🙏 PRIÈRE / MÉDITATION ----------------
def _onglet_priere_meditation():
    # v7.18.4 — ✨ ÉVANGILE (AELF) : un clic pré-remplit Type, Titre et
    # Contenu avec la messe du jour choisi (aelf.org — sous-titre, référence
    # convertie « Lc 21, 20-28 » → « Luc 21, 20-28 », texte, © AELF).
    # La saisie manuelle reste la porte de secours ; le SAS diocèse est
    # inchangé : rien n'est publié automatiquement.
    # v7.27.0 — L'ÉVANGILE EN AVANCE : la cellule programme les textes sur
    # de longues périodes. Un curseur de date (« ⬅️ Hier / Demain ➡️ »,
    # comme sur aelf.org) choisit le jour ; le bouton récupère CE jour-là.
    # Après chaque soumission d'Évangile, la date avance d'elle-même au
    # lendemain : on enchaîne lendemain, surlendemain, jours suivants —
    # elle ne revient JAMAIS en arrière ni à aujourd'hui sans le demander.
    _auj = date.today()
    if "aelf_date_sel" not in st.session_state:
        st.session_state["aelf_date_sel"] = _auj
    # v7.27.0 — L'AVANCE DIFFÉRÉE : la soumission d'Évangile du run d'avant
    # a laissé la demande « avance au lendemain » ; on l'applique ICI, avant
    # que le moindre widget ne naisse — Streamlit interdit d'écrire la valeur
    # d'un widget après sa naissance dans le même run.
    _avance_req = st.session_state.pop("aelf_avance_demandee", None)
    _suiv_aff = None
    if _avance_req:
        _suiv_aff = (st.session_state.get("aelf_date_sel") or _auj) + timedelta(days=1)
        st.session_state["aelf_date_sel"] = _suiv_aff

    def _aelf_reculer():
        st.session_state["aelf_date_sel"] = (st.session_state.get("aelf_date_sel")
                                             or date.today()) - timedelta(days=1)

    def _aelf_avancer():
        st.session_state["aelf_date_sel"] = (st.session_state.get("aelf_date_sel")
                                             or date.today()) + timedelta(days=1)

    def _aelf_aujourdhui():
        st.session_state["aelf_date_sel"] = date.today()

    _c_nav1, _c_nav2, _c_nav3, _c_nav4 = st.columns([1, 1.2, 1.8, 1.6])
    with _c_nav1:
        st.button("⬅️ Hier", key="btn_aelf_hier", use_container_width=True,
                  on_click=_aelf_reculer,
                  help="Reculer le curseur d'un jour (comme « Hier » sur aelf.org)")
    with _c_nav2:
        st.button("Demain ➡️", key="btn_aelf_demain", use_container_width=True,
                  on_click=_aelf_avancer,
                  help="Avancer le curseur d'un jour (comme « Demain » sur aelf.org)")
    with _c_nav3:
        st.button("🏠 Revenir à aujourd'hui", key="btn_aelf_auj",
                  use_container_width=True, on_click=_aelf_aujourdhui)
    with _c_nav4:
        st.date_input("Date de l'Évangile à récupérer", key="aelf_date_sel",
                      format="DD/MM/YYYY")
    _date_sel = st.session_state.get("aelf_date_sel") or _auj
    if _suiv_aff:
        st.info("🗓️ La date avance au **" + aelf.date_en_francais(_suiv_aff)
                + "** : le bouton ✨ y ramènera l'Évangile d'un clic — "
                  "la programmation continue, la date ne revient jamais "
                  "en arrière.")
    if _date_sel == _auj:
        _lbl_aelf = "✨ Évangile du jour (AELF)"
    else:
        _lbl_aelf = "✨ Évangile du " + aelf.date_en_francais(_date_sel) + " (AELF)"
    _col_aelf, _col_astuce = st.columns([1, 2])
    with _col_aelf:
        _clic_aelf = st.button(_lbl_aelf, key="btn_aelf_pm",
                               use_container_width=True)
    with _col_astuce:
        st.caption("Un clic : le texte de la messe de la date choisie ci-dessus "
                   "(sous-titre, référence convertie « Lc 21, 20-28 » → "
                   "« Luc 21, 20-28 », © AELF) remplit le formulaire ci-dessous — "
                   "relisez, ajustez image/PDF/cible, puis soumettez. Après chaque "
                   "soumission d'Évangile, la date avance d'elle-même au lendemain : "
                   "programmez le lendemain, le surlendemain… de longues périodes "
                   "d'avance, sans jamais revenir en arrière.")
    if _clic_aelf:
        with st.spinner("Consultation d'AELF (aelf.org)…"):
            try:
                _ev = aelf.evangile_du_jour(_date_sel)
                st.session_state["type_pm_sel"] = "Méditation"
                st.session_state["titre_pm"] = _ev["titre"]
                st.session_state["contenu_pm"] = _ev["contenu"]
                # v7.27.0 — la date de l'Évangile voyage avec la soumission :
                # le SAS la relira pour proposer la programmation du bon jour.
                st.session_state["aelf_en_attente"] = True
                st.session_state["aelf_date_derniere"] = _date_sel.isoformat()
                st.success("✨ Évangile du " + _ev["date_longue"] + " récupéré "
                           "— vérifiez puis soumettez.")
            except aelf.AelfError as _err:
                st.warning(str(_err))
    with st.form("form_pm", clear_on_submit=False):
        type_pm = st.selectbox("Type de contenu", ["Prière", "Méditation"],
                               key="type_pm_sel")
        titre = st.text_input("Titre", key="titre_pm")
        contenu = st.text_area("Contenu du texte", key="contenu_pm")
        img = st.file_uploader("Illustration (photo — facultatif, hébergement diocèse)",
                               type=["jpg", "jpeg", "png", "webp"])
        img_lien = st.text_input("…ou lien d'image (https://... — ex. imgbb : i.ibb.co/…)")
        # v7.8.11 — POSITION DE LA PHOTO : optionnel, l'image flotte alors
        # DANS la carte « Prière/Méditation du jour » du fil (texte habillé) ;
        # sans choix, elle reste centrée au-dessus (comportement initial).
        _pos_pm = st.selectbox(
            "Position de la photo (affichage dans le fil du jour)",
            ["centree", "droite", "gauche"],
            format_func=lambda x: {"centree": "Centrée au-dessus du texte (par défaut)",
                                   "droite": "À droite du texte",
                                   "gauche": "À gauche du texte"}[x])
        pdf_url = st.text_input("Lien PDF (facultatif — https://...)")
        _cible = _choisir_cible()
        if st.form_submit_button("📨 Soumettre au diocèse", type="primary"):
            if not titre.strip() or not contenu.strip():
                st.error("Le titre et le contenu sont obligatoires.")
            elif img_lien.strip() and not img_lien.strip().startswith("http"):
                st.error("Le lien d'image doit commencer par https://")
            elif pdf_url.strip() and not pdf_url.strip().startswith("http"):
                st.error("Le lien PDF doit commencer par https://")
            else:
                if img_lien.strip():
                    img_url = img_lien.strip()
                else:
                    img_url = sauvegarder_illustration(img) if img else None
                    if img and not img_url:
                        st.warning("⚠️ L'envoi du fichier a échoué (service d'hébergement momentanément indisponible). "
                                   "La soumission partira SANS image ; utilisez un lien imgbb pour en inclure une.")
                # v7.8.11 — préfixe de position, lu à l'affichage par
                # _parser_pos_photo (voir view_espace_membre.py)
                if img_url and _pos_pm in ("droite", "gauche"):
                    img_url = f"[{_pos_pm}] {img_url}"
                _soumettre({
                    "type_contenu": "priere" if type_pm == "Prière" else "meditation",
                    "titre": titre.strip(), "contenu_texte": contenu.strip(),
                    "image_url": img_url, "fichier_url": pdf_url.strip() or None,
                    # v7.27.0 — l'Évangile préparé en avance porte SA date :
                    # le SAS proposera de programmer la publication ce jour-là.
                    "date_evenement": (st.session_state.get("aelf_date_derniere")
                                       if st.session_state.get("aelf_en_attente") else None),
                    "paroisse_cible": _cible})
                # v7.27.0 — L'ENCHAÎNEMENT : une méditation Évangile partie au
                # diocèse, la DEMANDE d'avance est posée (jamais la mutation
                # directe : le curseur avance au PROCHAIN run, avant que les
                # widgets ne naissent). La programmation continue jour après
                # jour — jamais en arrière, jamais à aujourd'hui sans le
                # demander.
                _etait_evangile = (st.session_state.get("aelf_en_attente")
                                   and st.session_state.get("aelf_date_derniere")
                                   and ("Textes liturgiques © AELF" in contenu
                                        or titre.strip().startswith("Évangile du Jour")))
                st.session_state.pop("aelf_en_attente", None)
                if _etait_evangile:
                    st.session_state["aelf_avance_demandee"] = True


# ---------------- 📺 BANDES DÉFILANTES ----------------
def _onglet_bandes():
    with st.form("form_bd", clear_on_submit=False):
        st.caption("📻 Après validation, la bande défilera dans l'entête des espaces (3 dernières actives).")
        texte_bd = st.text_area("Texte de l'annonce défilante (court et percutant)", max_chars=250)
        _portee = st.selectbox("Portée", ["🌍 Public (tous)", "👤 Membres uniquement"])
        _cible = _choisir_cible()
        if st.form_submit_button("📨 Soumettre au diocèse", type="primary"):
            if not texte_bd.strip():
                st.error("Le texte est obligatoire.")
            else:
                _soumettre({"type_contenu": "annonce_defilante",
                            "titre": "Bande défilante",
                            "contenu_texte": texte_bd.strip(),
                            "fichier_url": ("membre" if _portee.startswith("👤") else "defaut"),
                            "paroisse_cible": _cible})


# ---------------- 🖼️ AFFICHES & BANDES-ANNONCES (publication simple) ----------------
def _onglet_actualites():
    st.caption("📰 Préparez une actualité pour informer la communauté : jubilé, ordination, grande fête de paroisse… "
               "Après validation, elle rejoindra la zone « 📰 Actualités » de l'Espace de Prière. "
               "ℹ️ Si l'évènement nécessite une Réponse de Communion, il relève de l'agenda du responsable d'équipe — pas de ce canal.")
    with st.form("form_act_soum", clear_on_submit=False):
        titre_a = st.text_input("Titre (ex. : 25 ans de sacerdoce du Père X)")
        texte_a = st.text_area("Texte / informations", height=120)
        affiche_a = st.file_uploader("Affiche (photo — facultatif, hébergement diocèse)",
                                     type=["jpg", "jpeg", "png", "webp"])
        img_a_lien = st.text_input("…ou lien d'affiche (https://... — ex. imgbb : i.ibb.co/…)")
        lien_v = st.text_input("Bande-annonce — lien vidéo (https://..., facultatif)")
        fichier_v = st.file_uploader("…ou fichier vidéo (MP4 — facultatif, max ~150 Mo)", type=["mp4", "mov"])
        c1, c2 = st.columns(2)
        with c1:
            date_a = st.date_input("Date de l'évènement (facultative)", value=None)
        with c2:
            lieu_a = st.text_input("Lieu (facultatif)")
        _cible = _choisir_cible()
        if st.form_submit_button("📨 Soumettre au diocèse", type="primary"):
            if not titre_a.strip():
                st.error("Le titre est obligatoire.")
            elif not affiche_a and not img_a_lien.strip() and not lien_v.strip() and not fichier_v:
                st.error("Chargez une affiche (fichier ou lien) OU une vidéo (au moins un visuel).")
            elif img_a_lien.strip() and not img_a_lien.strip().startswith("http"):
                st.error("Le lien d'image doit commencer par https://")
            elif lien_v.strip() and not lien_v.strip().startswith("http"):
                st.error("Le lien vidéo doit commencer par https://")
            else:
                _vid = lien_v.strip() or (sauvegarder_video(fichier_v) if fichier_v else None)
                if fichier_v and not _vid:
                    st.error("L'envoi du fichier vidéo a échoué. Réessayez ou utilisez un lien.")
                else:
                    _img = img_a_lien.strip() if img_a_lien.strip() else (sauvegarder_illustration(affiche_a) if affiche_a else None)
                    _soumettre({"type_contenu": "actualite",
                                "titre": titre_a.strip(),
                                "contenu_texte": texte_a.strip() or None,
                                "image_url": _img, "video_url": _vid,
                                "date_evenement": date_a.isoformat() if date_a else None,
                                "lieu": lieu_a.strip() or None,
                                "paroisse_cible": _cible})


# ---------------- 🕯️ THÈME PASTORAL ----------------
def _onglet_theme():
    st.caption("🕯️ Préparez le thème pastoral de l'année (texte + mystère porteur + affiche facultative). Après validation, le diocèse "
               "l'activera : il s'affichera dans l'Espace de Prière (🕯️ Thème → Vue d'ensemble). "
               "v7.8.5 : le FEUILLET MENSUEL en Équipe est saisi et publié ICI (ci-dessous).")
    with st.form("form_theme_soum", clear_on_submit=False):
        annee_t = st.number_input("Année de début de la période pastorale", 2020, 2060,
                                  get_periode_pastorale()[0], step=1)
        texte_t = st.text_area("Texte du thème", placeholder="Ex. : IL POSAIT DES QUESTIONS. FORCE DE LA FOI !")
        myst_t = st.number_input("Mystère porteur (1-20)", 1, 20, 5, step=1)
        affiche_t = st.file_uploader("Affiche du thème (photo — facultatif, hébergement diocèse)",
                                     type=["jpg", "jpeg", "png", "webp"])
        affiche_t_lien = st.text_input("…ou lien d'affiche (https://... — ex. imgbb : i.ibb.co/…)")
        if st.form_submit_button("📨 Soumettre le thème au diocèse", type="primary"):
            if not texte_t.strip():
                st.error("Le texte du thème est obligatoire.")
            elif affiche_t_lien.strip() and not affiche_t_lien.strip().startswith("http"):
                st.error("Le lien d'image doit commencer par https://")
            else:
                if affiche_t_lien.strip():
                    img_url = affiche_t_lien.strip()
                else:
                    img_url = sauvegarder_illustration(affiche_t) if affiche_t else None
                _soumettre({"type_contenu": "theme_pastoral",
                            "titre": f"Thème {int(annee_t)} - {int(annee_t) + 1}",
                            "contenu_texte": texte_t.strip(),
                            "image_url": img_url,
                            # Convention : date_evenement = année, lieu = mystère porteur
                            "date_evenement": str(int(annee_t)),
                            "lieu": str(int(myst_t))})

    # ---------- v7.8.5 : zone « 1. Le feuillet mensuel en Équipe » ----------
    # (déplacée du SAS diocèse : tout le contenu du mois est porté par le
    # feuillet ; les zones 1️⃣/2️⃣/3️⃣ sont retirées. v7.10.2 : elle porte
    # le n° « 1. » — l'ancien préfixe évoquait une zone disparue.)
    st.markdown("---")
    gerer_feuillet_mensuel()

    # ---------- v7.10.0 : zone « 1 Bis. Le questionnaire du feuillet » ----------
    # Les questions et exercices du feuillet deviennent un questionnaire
    # répondu par les membres et les visiteurs (Espace de Prière).
    # v7.10.2 : n° « 1 Bis. » (au lieu de l'ancien préfixe) + soumission au diocèse.
    st.markdown("---")
    gerer_questionnaire_feuillet()


# ---------------- 🖼️ GALERIE + (Souvenirs & Témoignages) ----------------
def _onglet_galerie():
    # v7.27.0 — LA GALERIE + REJOINT LE SERVICE COMMUNICATION (avant
    # « 🎵 Musique ») : la cellule pose les Souvenirs 🏞️ (photos des
    # évènements) et les Témoignages 💬 (grâces reçues, avec l'accord de
    # ceux qui les vivent) ; le diocèse valide au SAS, puis la rubrique
    # « 🖼️ Galerie + » de l'Espace de Prière les montre à toute la
    # communauté. Convention de soumission : image_url porte les photos
    # jointes par « | » ; fichier_url porte la signature (« Signé par »).
    st.caption("🖼️ La rubrique « Galerie + » de l'Espace de Prière accueille 2 sous-rubriques : "
               "**🏞️ Souvenirs** (les photos de notre marche ensemble — pèlerinages, prières "
               "mensuelles, moments d'équipe) et **💬 Témoignages** (les grâces reçues, avec "
               "l'accord de ceux qui les vivent). Vous préparez ici, le diocèse valide au SAS, "
               "la communauté lit là.")
    _vue_gal = st.radio("Sous-rubrique", ["🏞️ Souvenirs", "💬 Témoignages"],
                        key="com_gal_vue", horizontal=True, label_visibility="collapsed")
    _rub_gal = "souvenirs" if _vue_gal.startswith("🏞") else "temoignages"
    with st.form("form_gal_comm", clear_on_submit=False):
        _g_gen = st.session_state.get("com_gal_gen", 0)
        _t_gal = st.text_input("Titre *", key=f"com_gal_t_{_g_gen}",
                               placeholder="Ex : Pèlerinage diocésain à Assinie"
                               if _rub_gal == "souvenirs" else
                               "Ex : Guérison de mon fils après 3 ans de prière")
        _c_gal1, _c_gal2 = st.columns(2)
        with _c_gal1:
            _d_gal = st.date_input("Date de l'évènement (optionnelle)", value=None,
                                   min_value=date(2015, 1, 1), max_value=date.today(),
                                   key=f"com_gal_d_{_g_gen}")
            _l_gal = st.text_input("Lieu (optionnel)", placeholder="Ex : Assinie-Mafia",
                                   key=f"com_gal_l_{_g_gen}")
        with _c_gal2:
            _a_gal = st.text_input("Signé par (optionnel)",
                                   placeholder="Ex : Équipe Sainte Marie" if _rub_gal == "souvenirs"
                                   else "Ex : Marie, paroisse Saint-Joseph",
                                   key=f"com_gal_a_{_g_gen}")
            _i_gal = st.text_input("…ou collez un LIEN de photo (imgbb…)",
                                   placeholder="https://i.ibb.co/…",
                                   key=f"com_gal_i_{_g_gen}")
            # le « + » à côté du champ lien : chaque clic ajoute un champ
            # de lien supplémentaire, pour joindre d'autres photos déjà en
            # ligne à la même carte (même mécanique que la saisie diocèse).
            _n_liens = int(st.session_state.get("com_gal_nb_liens", 0) or 0)
            _liens_sup = []
            for _k_l in range(1, _n_liens + 1):
                _liens_sup.append(st.text_input(
                    "LIEN de photo " + str(_k_l + 1),
                    placeholder="https://i.ibb.co/…",
                    key=f"com_gal_lien_sup_{_k_l}"))
            _bplus_gal, _bmoins_gal = st.columns(2)
            with _bplus_gal:
                _plus_gal = st.form_submit_button("➕ Ajouter un champ photo",
                                                  width="stretch")
            with _bmoins_gal:
                _moins_gal = (st.form_submit_button("➖ Un champ de moins",
                                                    width="stretch")
                              if _n_liens else False)
        # téléversement direct de plusieurs photos en un seul envoi ; si
        # l'hébergement d'images (Cloudinary) est absent ou indisponible,
        # chaque photo est rangée DANS L'APPLICATION (static/galerie/…)
        # et s'affiche exactement pareil — le lien collé reste accepté.
        _f_gal = st.file_uploader(
            "📷 Téléverser une ou plusieurs photos (facultatif — JPG/PNG/WebP)",
            accept_multiple_files=True, type=["jpg", "jpeg", "png", "webp"],
            key=f"com_gal_upload_multi_{_g_gen}")
        if _f_gal:
            st.caption("📷 " + str(len(_f_gal)) + " photo(s) prête(s) : "
                       + ", ".join(f.name for f in _f_gal[:6])
                       + (" …" if len(_f_gal) > 6 else ""))
        _x_gal = st.text_area("Texte" + (" *" if _rub_gal == "temoignages" else " (optionnel)"),
                              height=110, key=f"com_gal_x_{_g_gen}",
                              placeholder="Un mot qui raconte le moment…" if _rub_gal == "souvenirs"
                              else "Racontez la grâce reçue, avec sobriété et reconnaissance…")
        if _plus_gal:
            st.session_state["com_gal_nb_liens"] = min(_n_liens + 1, 9)
            st.rerun()
        if _moins_gal:
            st.session_state["com_gal_nb_liens"] = max(_n_liens - 1, 0)
            st.rerun()
        if st.form_submit_button("📨 Soumettre au diocèse (SAS)", type="primary", width="stretch"):
            if not _t_gal.strip() or (_rub_gal == "temoignages" and not _x_gal.strip()):
                st.error("Titre requis (et, pour un témoignage, le texte aussi).")
            elif _i_gal.strip() and not _i_gal.strip().startswith("http"):
                st.error("Le lien de la photo doit commencer par https://")
            else:
                # rassembler les photos : téléversées D'ABORD (l'ordre de
                # l'album suit l'ordre des fichiers choisis), puis le(s)
                # lien(s) collé(s) éventuel(s).
                _urls_gal = []
                if _f_gal:
                    for _f in _f_gal:
                        try:
                            _u_env = sauvegarder_illustration(_f)
                        except Exception:
                            _u_env = None
                        if not _u_env:
                            try:
                                _u_env = sauvegarder_photo_locale(_f)
                            except Exception:
                                _u_env = None
                        if _u_env:
                            _urls_gal.append(_u_env)
                    if not _urls_gal:
                        st.error("Aucune photo n'a pu être enregistrée (ni hébergement "
                                 "d'images, ni rangement local). Vérifiez la connexion "
                                 "et les droits du dossier « static » ; sinon utilisez "
                                 "un lien imgbb dans le champ « LIEN de photo ».")
                        st.stop()
                    elif len(_urls_gal) < len(_f_gal):
                        st.warning(str(len(_f_gal) - len(_urls_gal))
                                   + " photo(s) n'ont pas pu être enregistrées ; "
                                     "les autres partent avec la soumission.")
                if _i_gal.strip().startswith("http"):
                    _urls_gal.append(_i_gal.strip())
                for _ls in _liens_sup:
                    if _ls and str(_ls).strip().startswith("http"):
                        _urls_gal.append(str(_ls).strip())
                _stock_gal = " | ".join(_urls_gal) if _urls_gal else None
                _soumettre({
                    "type_contenu": _rub_gal,
                    "titre": _t_gal.strip(),
                    "contenu_texte": _x_gal.strip() or None,
                    "image_url": _stock_gal,
                    # convention v7.27.0 : fichier_url porte la signature
                    "fichier_url": _a_gal.strip() or None,
                    "date_evenement": _d_gal.isoformat() if _d_gal else None,
                    "lieu": _l_gal.strip() or None})
                # les champs renaissent propres (génération suivante), y
                # compris les champs de lien ajoutés par le +
                st.session_state["com_gal_gen"] = _g_gen + 1
                st.session_state.pop("com_gal_nb_liens", None)


# ---------------- 🎵 MUSIQUE ----------------
def _onglet_musique():
    st.caption("🎵 Deux façons de soumettre un morceau : fichier MP3 (hébergement diocèse) OU lien "
               "(MP3 direct https://… ou vidéo YouTube https://youtu.be/…). Le lien est recommandé : "
               "aucune limite d'usage. Rappel YouTube : vidéo « non répertoriée ».")
    with st.form("form_mu", clear_on_submit=False):
        titre_mu = st.text_input("Titre du morceau")
        audio = st.file_uploader("Fichier audio (MP3 — facultatif si un lien est fourni)",
                                 type=["mp3", "wav", "m4a"])
        lien_mu = st.text_input("…ou lien audio / YouTube (https://...)")
        _cible = _choisir_cible()
        if st.form_submit_button("📨 Soumettre au diocèse", type="primary"):
            _url = None
            if not titre_mu.strip():
                st.error("Le titre est obligatoire.")
            elif audio is None and not lien_mu.strip():
                st.error("Chargez un fichier audio OU collez un lien (au moins un des deux).")
            elif lien_mu.strip() and not lien_mu.strip().startswith("http"):
                st.error("Le lien doit commencer par https://")
            else:
                if lien_mu.strip():
                    _url = lien_mu.strip()
                else:
                    _url = sauvegarder_audio(audio)
                    if not _url:
                        st.error("L'envoi du fichier a échoué (service d'hébergement momentanément indisponible). "
                                 "Collez un lien audio ou YouTube à la place.")
                if _url:
                    _soumettre({"type_contenu": "audio", "titre": titre_mu.strip(),
                                "fichier_url": _url, "paroisse_cible": _cible})


# ---------------- 📔 JOURNAL ----------------
def _onglet_journal():
    _paroisses_map = {p[0]: p[1] for p in c.execute("SELECT id, nom FROM paroisses").fetchall()}
    lignes = c.execute("""SELECT id, type_contenu, titre, statut, motif_refus,
                                 date_soumission, paroisse_cible, date_publication_prevue
                          FROM soumissions_comm
                          ORDER BY id DESC LIMIT 30""").fetchall()
    if not lignes:
        st.info("Aucune soumission pour le moment.")
    for s in lignes:
        libelle = LIBELLES.get(s[1], s[1])
        _cible_lbl = f" 🏘️ {_paroisses_map[s[6]]}" if s[6] and s[6] in _paroisses_map else ""
        entete = f"{libelle} — {s[2] or '(sans titre)'} ({s[5]}){_cible_lbl}"
        with st.expander(entete):
            st.write(STATUTS.get(s[3], s[3]))
            if s[3] == "programme" and s[7]:
                st.info("⏰ Publication automatique prévue le **" + s[7] + "** (dès qu'une page "
                        "de l'application est ouverte après cette heure).")
            if s[3] == "refuse" and s[4]:
                st.error("Motif du refus : " + s[4])


# ====================================================================
# PAGE PRINCIPALE
# ====================================================================
def show_communication():
    _assurer_table()
    _bandeau()
    afficher_messages_flash()  # v7.8.7 : le flash « soumis au diocèse » s'affiche enfin ici
    st.caption("📡 Tout contenu de ce canal est SOUMIS puis validé par le responsable diocésain avant publication. "
               "Les évènements avec Réponse de Communion passent exclusivement par l'agenda (canal des responsables d'équipe).")
    # v7.8.14 — SÉLECTEUR PERSISTANT (remplace st.tabs : les onglets Streamlit
    # n'ont AUCUNE mémoire entre rafraîchissements — chaque coche ou bouton,
    # « 💾 Enregistrer la couverture », « 📨 Soumettre »… ramenait à l'onglet
    # primaire. Le sélecteur, lui, retient la section active toute la session).
    # v7.27.0 — 7 onglets : « 🖼️ Galerie + » s'insère AVANT « 🎵 Musique ».
    _onglets_com = ["🙏 Prière / Méditation", "📺 Bandes défilantes", "🖼️ Affiches & Bandes-annonces",
                    "🕯️ Thème pastoral", "🖼️ Galerie +", "🎵 Musique", "📔 Journal des publications"]
    _com_actif = st.radio("Section", _onglets_com, key="com_onglet",
                          horizontal=True, label_visibility="collapsed")
    st.markdown("---")
    if _com_actif == _onglets_com[0]:
        _onglet_priere_meditation()
    elif _com_actif == _onglets_com[1]:
        _onglet_bandes()
    elif _com_actif == _onglets_com[2]:
        _onglet_actualites()
    elif _com_actif == _onglets_com[3]:
        _onglet_theme()
    elif _com_actif == _onglets_com[4]:
        _onglet_galerie()
    elif _com_actif == _onglets_com[5]:
        _onglet_musique()
    else:
        _onglet_journal()
