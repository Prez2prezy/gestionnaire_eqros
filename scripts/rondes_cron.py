#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ====================================================================
# scripts/rondes_cron.py — LE GRELON DE LA CHAÎNE (v7.26.4)
# Les Équipes du Rosaire — Diocèse de Grand-Bassam.
#
# Streamlit n'a pas de tâche de fond : sans visite, les rondes des
# dizaines (06h00 · 12h00 · 18h00 · 21h00), le réveil des publications
# programmées et l'oreille Telegram (les « /start <MatLoc> » qui
# appairent les comptes) dorment. Ce script les fait frapper à l'heure
# SANS navigateur, en tête à tête avec la base — c'est lui qui rend le
# rappel « 🔔 Me rappeler ma dizaine » vraiment automatique.
#
# IL NE DÉCLANCHE JAMAIS DE DOUBLE ENVOI : chaque ronde n'est servie
# qu'une fois (réclamation en base, la même charpente que dans l'app).
# On peut donc le faire tourner toutes les 5 à 10 minutes sans crainte.
#
# ── LA POSE DU GRELON (sur le serveur qui héberge l'application) ──
#   1. crontab -e
#   2. une ligne (adapter le chemin et l'interpréteur) :
#      */10 * * * * cd /chemin/vers/app && /usr/bin/python3 scripts/rondes_cron.py >> rondes.log 2>&1
#   (Streamlit Cloud n'offre pas de crontab : un pinger externe gratuit
#    — cron-job.org par exemple — peut appeler l'URL de l'app toutes
#    les 10 minutes ; les réveils « lazy » de app.py font alors le
#    même travail au chargement de page.)
#
# Lance : python3 scripts/rondes_cron.py            (tout)
#         python3 scripts/rondes_cron.py --sans-telegram
#         python3 scripts/rondes_cron.py --rondes-seules
# ====================================================================
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def servir(rondes=True, publications=True, telegram=True):
    """Une passe du grelon : les trois maisons sont visitées, chacune
    dans son ordre (les publications d'abord : le fil est à jour quand
    les rappels frappent), aucune exception ne remonte au crontab.
    Retourne la liste des mots notés (pour le journal)."""
    _faits = []
    if publications:
        try:
            from services import executer_publications_programmees
            _n = executer_publications_programmees()
            _faits.append(f"publications programmées : {_n} publiée(s)")
        except Exception as e:
            _faits.append(f"publications programmées : erreur {e!r}")
    if rondes:
        try:
            from services import executer_rondes_dizaines
            executer_rondes_dizaines()
            _faits.append("rondes des dizaines : servie(s) si un créneau "
                          "est atteint (réclamation en base, jamais deux fois)")
        except Exception as e:
            _faits.append(f"rondes des dizaines : erreur {e!r}")
    if telegram:
        try:
            from services import telegram_recolter_liaisons
            telegram_recolter_liaisons()
            _faits.append("oreille Telegram : /start récoltés (liaisons "
                          "appariées, accueil et /stop servis)")
        except Exception as e:
            _faits.append(f"oreille Telegram : erreur {e!r}")
    return _faits


if __name__ == "__main__":
    from datetime import datetime
    _rondes = _publi = _tg = True
    _args = [a.lower() for a in sys.argv[1:]]
    if "--rondes-seules" in _args:
        _publi = _tg = False
    if "--sans-telegram" in _args:
        _tg = False
    _stamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    _faits = servir(rondes=_rondes, publications=_publi, telegram=_tg)
    print(f"[{_stamp}] " + (" · ".join(_faits) if _faits
                             else "rien à faire (toutes maisons fermées)"))
