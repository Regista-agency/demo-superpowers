"""Alertes de commande (Task 1). Hypothèses H1 et H3 de la spec."""
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Literal

MARGE_JOURS_OUVRES = 2   # H1
HORIZON_ALERTE = 5       # H1, en jours calendaires


@dataclass(frozen=True)
class Chantier:
    id: str
    equipe: str
    debut: date
    duree_jours: int
    delai_fournisseur_jours: int


@dataclass(frozen=True)
class Alerte:
    chantier_id: str
    date_limite: date
    niveau: Literal["en_retard", "aujourdhui", "bientot"]


def est_ouvre(d: date) -> bool:
    return d.weekday() < 5  # H3


def recule_au_jour_ouvre(d: date) -> date:
    while not est_ouvre(d):
        d -= timedelta(days=1)
    return d


def jours_ouvres_avant(d: date, n: int) -> date:
    while n > 0:
        d -= timedelta(days=1)
        if est_ouvre(d):
            n -= 1
    return d


def date_limite_commande(chantier: Chantier) -> date:
    livraison = recule_au_jour_ouvre(chantier.debut - timedelta(days=chantier.delai_fournisseur_jours))
    return jours_ouvres_avant(livraison, MARGE_JOURS_OUVRES)


def alertes_commande(chantiers: list[Chantier], aujourdhui: date) -> list[Alerte]:
    alertes = []
    for c in chantiers:
        limite = date_limite_commande(c)
        if limite < aujourdhui:
            niveau = "en_retard"
        elif limite == aujourdhui:
            niveau = "aujourdhui"
        elif limite <= aujourdhui + timedelta(days=HORIZON_ALERTE):
            niveau = "bientot"
        else:
            continue
        alertes.append(Alerte(c.id, limite, niveau))
    return alertes
