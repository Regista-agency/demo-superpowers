from datetime import date
from pirson.commandes import alertes_commande
from pirson.meteo import proposer_decalages
from pirson.demo import AUJOURDHUI, CHANTIERS, EQUIPES, FICHES, PLUIE

def d(j): return date(2026, 12, j)

def test_cinq_equipes_et_fiches_completes():
    assert [e.id for e in EQUIPES] == ["E1", "E2", "E3", "E4", "E5"]
    assert set(FICHES) == {c.id for c in CHANTIERS}

def test_scenarios_de_decalage():
    res = {x.chantier_id: (x.nouveau_debut, x.confiance, x.statut)
           for x in proposer_decalages(CHANTIERS, PLUIE, "automatique", 0.8)}
    assert res == {"C1": (d(18), 0.65, "propose"),   # conflit évité : jeudi pris par C2
                   "C3": (d(17), 0.8, "applique"),
                   "C7": (d(17), 0.8, "applique"),
                   "C10": (d(17), 0.8, "applique")}

def test_trois_niveaux_d_alerte():
    a_suivre = [c for c in CHANTIERS if not FICHES[c.id].commande_passee]
    niveaux = {a.chantier_id: a.niveau for a in alertes_commande(a_suivre, AUJOURDHUI)}
    assert niveaux == {"C1": "en_retard", "C9": "aujourdhui", "C8": "bientot"}
