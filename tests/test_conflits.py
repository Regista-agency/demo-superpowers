from datetime import date
from pirson.commandes import Chantier
from pirson.meteo import jours_occupes

def ch(id, equipe, debut, duree):
    return Chantier(id=id, equipe=equipe, debut=debut, duree_jours=duree, delai_fournisseur_jours=0)

def test_jours_occupes_par_equipe():
    chantiers = [ch("C1", "E1", date(2026, 12, 14), 2),
                 ch("C2", "E2", date(2026, 12, 14), 1),
                 ch("C3", "E1", date(2026, 12, 18), 2)]  # ven + lun (week-end sauté)
    assert jours_occupes(chantiers) == {
        "E1": {date(2026, 12, 14), date(2026, 12, 15), date(2026, 12, 18), date(2026, 12, 21)},
        "E2": {date(2026, 12, 14)},
    }
