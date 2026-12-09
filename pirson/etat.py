"""État de la démo : mode, seuil, planning, journal des décisions (Task 3)."""
from dataclasses import dataclass, replace
from datetime import date
from typing import Literal, Optional

from pirson.commandes import Alerte, Chantier, alertes_commande
from pirson.demo import AUJOURDHUI, CHANTIERS, FICHES, PLUIE
from pirson.meteo import (SEUIL_PLUIE, Decalage, Mode, jours_du_bloc,
                          proposer_decalages)

Decision = Literal["valide", "applique", "refuse", "annule"]
TOURS_AUTOMATISME_MAX = 10


@dataclass(frozen=True)
class Entree:
    chantier_id: str
    equipe: str
    ancien_debut: date
    nouveau_debut: date
    confiance: float
    decision: Decision


class EtatDemo:
    def __init__(self) -> None:
        self.reinitialiser()

    def reinitialiser(self) -> None:
        self.mode: Mode = "controle"
        self.seuil: float = 0.8
        self.planning: dict[str, Chantier] = {c.id: c for c in CHANTIERS}
        self.journal: list[Entree] = []
        self.figes: set[str] = set()
        self._automatisme()

    def _decalages(self) -> list[Decalage]:
        return proposer_decalages(list(self.planning.values()), PLUIE, self.mode,
                                  self.seuil, frozenset(self.figes))

    def propositions(self) -> list[Decalage]:
        return [d for d in self._decalages() if d.statut == "propose"]

    def _proposition(self, chantier_id: str) -> Decalage:
        for d in self.propositions():
            if d.chantier_id == chantier_id:
                return d
        raise ValueError(f"aucune proposition pour le chantier {chantier_id}")

    def _deplacer(self, d: Decalage, decision: Decision) -> None:
        c = self.planning[d.chantier_id]
        self.planning[c.id] = replace(c, debut=d.nouveau_debut)
        self.journal.append(Entree(c.id, c.equipe, d.ancien_debut, d.nouveau_debut,
                                   d.confiance, decision))

    def _automatisme(self) -> None:
        if self.mode != "automatique":
            return
        for _ in range(TOURS_AUTOMATISME_MAX):
            appliques = [d for d in self._decalages() if d.statut == "applique"]
            if not appliques:
                return
            for d in appliques:
                self._deplacer(d, "applique")

    def valider(self, chantier_id: str) -> None:
        self._deplacer(self._proposition(chantier_id), "valide")
        self._automatisme()

    def refuser(self, chantier_id: str) -> None:
        d = self._proposition(chantier_id)
        c = self.planning[chantier_id]
        self.figes.add(chantier_id)
        self.journal.append(Entree(c.id, c.equipe, d.ancien_debut, d.nouveau_debut,
                                   d.confiance, "refuse"))
        self._automatisme()

    def _derniere(self, chantier_id: str) -> Optional[Entree]:
        for e in reversed(self.journal):
            if e.chantier_id == chantier_id:
                return e
        return None

    def annuler(self, chantier_id: str) -> None:
        e = self._derniere(chantier_id)
        if e is None or e.decision != "applique":
            raise ValueError(f"rien à annuler pour le chantier {chantier_id}")
        c = self.planning[chantier_id]
        self.planning[chantier_id] = replace(c, debut=e.ancien_debut)
        self.figes.add(chantier_id)
        self.journal.append(Entree(c.id, c.equipe, e.nouveau_debut, e.ancien_debut,
                                   e.confiance, "annule"))
        self._automatisme()

    def changer_mode(self, mode: Mode, seuil: float) -> None:
        if mode not in ("controle", "automatique"):
            raise ValueError(f"mode inconnu : {mode}")
        if not 0.5 <= seuil <= 1.0:
            raise ValueError(f"seuil hors de 50 à 100 % : {seuil}")
        self.mode, self.seuil = mode, seuil
        self._automatisme()

    def alertes(self) -> list[Alerte]:
        a_commander = [c for c in self.planning.values()
                       if not FICHES[c.id].commande_passee]
        return alertes_commande(a_commander, AUJOURDHUI)

    def sans_creneau(self) -> list[str]:
        avec_decalage = {d.chantier_id for d in self._decalages()}
        return [c.id for c in self.planning.values()
                if c.id not in self.figes and c.id not in avec_decalage
                and any(PLUIE.get(j, 0.0) >= SEUIL_PLUIE
                        for j in jours_du_bloc(c.debut, c.duree_jours))]

    def changements(self, equipe: str) -> list[Entree]:
        return [e for e in reversed(self.journal)
                if e.equipe == equipe and e.decision in ("valide", "applique", "annule")]

    def annulables(self) -> list[Entree]:
        derniere = {e.chantier_id: e for e in self.journal}
        return [e for e in derniere.values() if e.decision == "applique"]
