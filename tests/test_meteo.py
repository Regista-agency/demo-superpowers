from datetime import date
from pirson.commandes import Chantier
from pirson.meteo import proposer_decalages

LUN = date(2026, 12, 14)

def ch(debut=LUN, duree=2, id="C1"):
    return Chantier(id=id, equipe="E1", debut=debut, duree_jours=duree, delai_fournisseur_jours=0)

def test_pas_de_pluie_pas_de_decalage():
    assert proposer_decalages([ch()], {}, "controle", 0.8) == []

def test_pluie_un_jour_decale_au_premier_creneau_sec():
    pluie = {date(2026, 12, 15): 0.9}  # mardi pluvieux, chantier lun-mar
    [d] = proposer_decalages([ch()], pluie, "controle", 0.8)
    assert d.nouveau_debut == date(2026, 12, 16)  # mer-jeu
    assert d.statut == "propose"

def test_pluie_trois_jours_et_week_end():
    pluie = {date(2026, 12, 14): 0.7, date(2026, 12, 15): 0.8, date(2026, 12, 16): 0.9,
             date(2026, 12, 17): 0.1, date(2026, 12, 18): 0.65}
    [d] = proposer_decalages([ch()], pluie, "controle", 0.8)
    # jeu sec mais ven pluvieux -> bloc jeu-ven refusé ; ven pluvieux ; lun 21 + mar 22 secs
    assert d.nouveau_debut == date(2026, 12, 21)

def test_sous_le_seuil_de_pluie_rien():
    assert proposer_decalages([ch()], {LUN: 0.59}, "automatique", 0.5) == []

def test_automatique_au_dessus_du_seuil_applique():
    pluie = {LUN: 0.9, date(2026, 12, 16): 0.1}
    [d] = proposer_decalages([ch(duree=1)], pluie, "automatique", 0.8)
    assert d.nouveau_debut == date(2026, 12, 15) and d.confiance == 1.0 and d.statut == "applique"

def test_automatique_sous_le_seuil_reste_propose():
    pluie = {LUN: 0.9, date(2026, 12, 15): 0.4}
    [d] = proposer_decalages([ch(duree=1)], pluie, "automatique", 0.8)
    assert d.confiance == 0.6 and d.statut == "propose"
