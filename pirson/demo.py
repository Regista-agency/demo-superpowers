"""Jeu de démonstration (équipes, chantiers, fiches, météo) utilisé par l'appli et la copie statique. Données fictives, dates de décembre 2026."""
from dataclasses import dataclass
from datetime import date

from pirson.commandes import Chantier


@dataclass(frozen=True)
class Equipe:
    id: str
    nom: str
    chef: str
    couleur: str


@dataclass(frozen=True)
class Fiche:
    client: str
    commune: str
    nature: str
    commande_passee: bool


AUJOURDHUI = date(2026, 12, 14)

EQUIPES = [
    Equipe("E1", "Équipe Kévin", "Kévin Lemaire", "#2563eb"),
    Equipe("E2", "Équipe Julien", "Julien Delattre", "#16a34a"),
    Equipe("E3", "Équipe Mickaël", "Mickaël Dufour", "#d97706"),
    Equipe("E4", "Équipe Romain", "Romain Lefèvre", "#9333ea"),
    Equipe("E5", "Équipe Thierry", "Thierry Carpentier", "#dc2626"),
]

CHANTIERS = [
    Chantier("C1", "E1", date(2026, 12, 14), 2, 10),
    Chantier("C2", "E1", date(2026, 12, 17), 1, 0),
    Chantier("C3", "E2", date(2026, 12, 15), 1, 0),
    Chantier("C4", "E2", date(2026, 12, 21), 2, 0),
    Chantier("C5", "E3", date(2026, 12, 14), 1, 0),
    Chantier("C6", "E3", date(2026, 12, 17), 3, 0),
    Chantier("C7", "E4", date(2026, 12, 16), 2, 0),
    Chantier("C8", "E4", date(2026, 12, 21), 1, 3),
    Chantier("C9", "E5", date(2026, 12, 21), 3, 5),
    Chantier("C10", "E5", date(2026, 12, 15), 1, 0),
]

FICHES = {
    "C1": Fiche("Dupont", "Saulzoir", "Réfection de toiture", False),
    "C2": Fiche("Lemoine", "Haussy", "Remplacement de tuiles", True),
    "C3": Fiche("Martin", "Vendegies-sur-Écaillon", "Recherche de fuite", True),
    "C4": Fiche("Fontaine", "Bermerain", "Pose de fenêtres de toit", True),
    "C5": Fiche("Leroy", "Sommaing", "Réparation de faîtage", True),
    "C6": Fiche("Caron", "Bermerain", "Réfection de toiture", True),
    "C7": Fiche("Petit", "Haussy", "Zinguerie, gouttières", True),
    "C8": Fiche("Moreau", "Verchain-Maugré", "Démoussage et traitement", False),
    "C9": Fiche("Dubois", "Solesmes", "Réfection de toiture", False),
    "C10": Fiche("Gosselin", "Capelle", "Remplacement d'ardoises", True),
}

PLUIE = {
    date(2026, 12, 14): 0.10,
    date(2026, 12, 15): 0.80,
    date(2026, 12, 16): 0.70,
    date(2026, 12, 17): 0.20,
    date(2026, 12, 18): 0.10,
    date(2026, 12, 21): 0.35,
    date(2026, 12, 22): 0.15,
    date(2026, 12, 23): 0.05,
}
