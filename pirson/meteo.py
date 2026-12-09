"""Propositions de décalage météo (Task 2). Hypothèses H2 à H5 de la spec."""
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Literal

from pirson.commandes import Chantier, est_ouvre

SEUIL_PLUIE = 0.6  # H2
RECHERCHE_MAX_JOURS = 30

Mode = Literal["controle", "automatique"]


@dataclass(frozen=True)
class Decalage:
    chantier_id: str
    ancien_debut: date
    nouveau_debut: date
    confiance: float
    statut: Literal["propose", "applique"]


def jours_du_bloc(debut: date, duree: int) -> list[date]:
    jours, d = [], debut
    while len(jours) < duree:
        if est_ouvre(d):
            jours.append(d)
        d += timedelta(days=1)
    return jours


def jours_occupes(chantiers: list[Chantier]) -> dict[str, set[date]]:
    occupes: dict[str, set[date]] = {}
    for c in chantiers:
        occupes.setdefault(c.equipe, set()).update(jours_du_bloc(c.debut, c.duree_jours))
    return occupes


def _pluvieux(jour: date, pluie: dict[date, float]) -> bool:
    return pluie.get(jour, 0.0) >= SEUIL_PLUIE  # prévision absente = sec


def proposer_decalages(chantiers: list[Chantier], pluie: dict[date, float],
                       mode: Mode, seuil_confiance: float,
                       figes: frozenset = frozenset()) -> list[Decalage]:
    decalages = []
    blocs = {id(c): jours_du_bloc(c.debut, c.duree_jours) for c in chantiers}
    reserves: dict[str, set[date]] = {}  # H7 ; anciens jours conservés (H8)
    for c in sorted(chantiers, key=lambda ch: ch.debut):  # H6 : tri stable
        if c.id in figes:  # figé : jamais proposé ni déplacé, reste un obstacle
            continue
        if not any(_pluvieux(j, pluie) for j in blocs[id(c)]):
            continue
        interdits = set(reserves.get(c.equipe, set()))
        for autre in chantiers:
            if autre is not c and autre.equipe == c.equipe:
                interdits.update(blocs[id(autre)])
        candidat = c.debut
        for _ in range(RECHERCHE_MAX_JOURS):
            candidat += timedelta(days=1)
            if not est_ouvre(candidat):
                continue
            bloc = jours_du_bloc(candidat, c.duree_jours)
            if not any(_pluvieux(j, pluie) for j in bloc) and interdits.isdisjoint(bloc):
                confiance = round(1 - max(pluie.get(j, 0.0) for j in bloc), 2)
                auto = mode == "automatique" and confiance >= seuil_confiance
                decalages.append(Decalage(c.id, c.debut, candidat, confiance,
                                          "applique" if auto else "propose"))
                reserves.setdefault(c.equipe, set()).update(bloc)
                break
    return decalages
