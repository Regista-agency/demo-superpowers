"""Aides d'affichage du planning (Task 4) : semaine, météo, grille. Fonctions pures."""
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Iterable, Optional

from pirson.commandes import Chantier
from pirson.meteo import SEUIL_PLUIE, jours_du_bloc

SEUIL_NUAGE = 0.3  # affichage : ☀ sous 30 %, ☁ de 30 % à 59 %
JOURS_COURTS = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]


@dataclass(frozen=True)
class Case:
    chantier_id: str
    suite: bool


def lundi_de(d: date) -> date:
    return d - timedelta(days=d.weekday())


def jours_semaine(lundi: date) -> list[date]:
    return [lundi + timedelta(days=i) for i in range(5)]


def icone_meteo(p: Optional[float]) -> str:
    if p is None:
        return "–"
    if p < SEUIL_NUAGE:
        return "☀"
    if p < SEUIL_PLUIE:
        return "☁"
    return "🌧"


def jour_court(d: date) -> str:
    return f"{JOURS_COURTS[d.weekday()]} {d.day:02d}/{d.month:02d}"


def grille(chantiers: Iterable[Chantier], lundi: date) -> dict[str, dict[date, Case]]:
    semaine = jours_semaine(lundi)
    cases: dict[str, dict[date, Case]] = {}
    for c in chantiers:
        affiches = [j for j in jours_du_bloc(c.debut, c.duree_jours) if j in semaine]
        for j in affiches:
            suite = j == affiches[0] and c.debut < lundi
            cases.setdefault(c.equipe, {})[j] = Case(c.id, suite)
    return cases
