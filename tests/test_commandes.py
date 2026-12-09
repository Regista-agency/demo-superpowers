from datetime import date
from pirson.commandes import Chantier, alertes_commande, date_limite_commande, jours_ouvres_avant

def ch(debut, delai, id="C1"):
    return Chantier(id=id, equipe="E1", debut=debut, duree_jours=3, delai_fournisseur_jours=delai)

def test_jours_ouvres_saute_le_week_end():
    # lundi 14/12/2026 - 1 jour ouvré = vendredi 11/12
    assert jours_ouvres_avant(date(2026, 12, 14), 1) == date(2026, 12, 11)

def test_date_limite_nominale():
    # début jeudi 17/12, délai 7 j calendaires -> 10/12 (jeudi), - 2 j ouvrés marge -> mardi 08/12
    assert date_limite_commande(ch(date(2026, 12, 17), 7)) == date(2026, 12, 8)

def test_date_limite_week_end_recule_au_vendredi():
    # début lundi 21/12, délai 2 -> samedi 19/12 -> vendredi 18/12, -2 ouvrés -> mercredi 16/12
    assert date_limite_commande(ch(date(2026, 12, 21), 2)) == date(2026, 12, 16)

def test_delai_nul():
    # début mercredi 16/12, délai 0, -2 ouvrés -> lundi 14/12
    assert date_limite_commande(ch(date(2026, 12, 16), 0)) == date(2026, 12, 14)

def test_niveaux_alerte():
    auj = date(2026, 12, 9)
    chantiers = [
        ch(date(2026, 12, 10), 0, "retard"),       # limite 08/12
        ch(date(2026, 12, 11), 0, "jour"),         # limite 09/12
        ch(date(2026, 12, 16), 0, "bientot"),      # limite 14/12 (J+5)
        ch(date(2027, 1, 20), 0, "loin"),          # hors horizon
    ]
    niveaux = {a.chantier_id: a.niveau for a in alertes_commande(chantiers, auj)}
    assert niveaux == {"retard": "en_retard", "jour": "aujourdhui", "bientot": "bientot"}
