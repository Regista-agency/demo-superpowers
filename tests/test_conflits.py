from datetime import date
from pirson.commandes import Chantier
from pirson.meteo import jours_occupes, proposer_decalages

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

LUN = date(2026, 12, 14)
MAR, MER, JEU, VEN = (date(2026, 12, d) for d in (15, 16, 17, 18))

def debuts(res):
    return {d.chantier_id: d.nouveau_debut for d in res}

def test_decalage_evite_chantier_meme_equipe():
    res = proposer_decalages([ch("C1", "E1", LUN, 1), ch("C2", "E1", MAR, 2)], {LUN: 0.9}, "controle", 0.8)
    assert debuts(res) == {"C1": JEU}  # C2 (mar-mer, sec) n'est pas déplacé

def test_autre_equipe_ne_gene_pas():
    res = proposer_decalages([ch("C1", "E1", LUN, 1), ch("C2", "E2", MAR, 2)], {LUN: 0.9}, "controle", 0.8)
    assert debuts(res) == {"C1": MAR}

def test_deux_chantiers_touches_ne_se_chevauchent_pas():
    pluie = {LUN: 0.9, MAR: 0.9}
    a, b = ch("C1", "E1", LUN, 1), ch("C2", "E1", MAR, 1)
    for entree in ([a, b], [b, a]):
        res = proposer_decalages(entree, pluie, "controle", 0.8)
        assert [d.chantier_id for d in res] == ["C1", "C2"]
        assert debuts(res) == {"C1": MER, "C2": JEU}

def test_bloc_partiellement_occupe_refuse():
    res = proposer_decalages([ch("C1", "E1", LUN, 2), ch("C2", "E1", MER, 1)], {LUN: 0.9}, "controle", 0.8)
    assert debuts(res) == {"C1": JEU}  # mar-mer et mer-jeu touchent C2

def test_aucun_creneau_libre():
    res = proposer_decalages([ch("C1", "E1", LUN, 1), ch("C2", "E1", MAR, 30)], {LUN: 0.9}, "controle", 0.8)
    assert res == []

def test_chantiers_deja_superposes():
    a, b = ch("A", "E1", LUN, 2), ch("B", "E1", MAR, 1)  # partagent déjà mar 15
    res = proposer_decalages([a, b], {LUN: 0.9}, "controle", 0.8)
    assert debuts(res) == {"A": MER}  # bloc mer-jeu ; jamais sur mar (occupé par B)

def test_jours_liberes_restent_reserves():  # H8
    res = proposer_decalages([ch("A", "E1", LUN, 1), ch("B", "E1", MAR, 3)],
                             {LUN: 0.9, MAR: 0.9}, "controle", 0.8)
    assert debuts(res) == {"A": VEN, "B": date(2026, 12, 21)}

def test_reservation_aussi_en_automatique():  # H7
    pluie = {LUN: 0.9, MAR: 0.9}
    res = proposer_decalages([ch("C1", "E1", LUN, 1), ch("C2", "E1", MAR, 1)], pluie, "automatique", 0.8)
    assert debuts(res) == {"C1": MER, "C2": JEU}
    assert all(d.statut == "applique" for d in res)

def test_chantier_fige_jamais_propose_mais_bloque():
    a, b = ch("C1", "E1", LUN, 1), ch("C2", "E1", MAR, 1)
    res = proposer_decalages([a, b], {LUN: 0.9, MAR: 0.9}, "controle", 0.8, figes=frozenset({"C1"}))
    assert debuts(res) == {"C2": MER}  # C1 figé : pas proposé ; C2 libre dès mercredi
    res = proposer_decalages([a, b], {LUN: 0.9}, "controle", 0.8, figes=frozenset({"C2"}))
    assert debuts(res) == {"C1": MER}  # C2 figé reste un obstacle mardi
