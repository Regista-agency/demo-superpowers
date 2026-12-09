from datetime import date
from pirson.commandes import Chantier
from pirson.vue import Case, grille, icone_meteo, jour_court, jours_semaine, lundi_de

def d(j): return date(2026, 12, j)

def test_semaine():
    assert lundi_de(d(17)) == d(14) and lundi_de(d(20)) == d(14)
    assert jours_semaine(d(14)) == [d(14), d(15), d(16), d(17), d(18)]

def test_icones():
    assert [icone_meteo(p) for p in (None, 0.29, 0.3, 0.59, 0.6)] == ["–", "☀", "☁", "☁", "🌧"]

def test_jour_court():
    assert jour_court(d(15)) == "mar. 15/12"

def test_grille_suite():
    c6 = Chantier("C6", "E3", d(17), 3, 0)            # jeu., ven., lun.
    assert grille([c6], d(14)) == {"E3": {d(17): Case("C6", False), d(18): Case("C6", False)}}
    assert grille([c6], d(21)) == {"E3": {d(21): Case("C6", True)}}
