import pytest
from datetime import date
from pirson.etat import EtatDemo

def d(j): return date(2026, 12, j)
def ids(decs): return sorted(x.chantier_id for x in decs)

def test_etat_initial_controle():
    e = EtatDemo()
    assert e.mode == "controle" and e.seuil == 0.8
    assert ids(e.propositions()) == ["C1", "C10", "C3", "C7"]
    assert sorted(a.chantier_id for a in e.alertes()) == ["C1", "C8", "C9"]

def test_valider_deplace_et_journalise():
    e = EtatDemo(); e.valider("C1")
    assert e.planning["C1"].debut == d(18)
    assert e.journal[-1].decision == "valide"
    assert "C1" not in ids(e.propositions())
    assert e.changements("E1")[0].nouveau_debut == d(18)

def test_valider_sans_proposition():
    e = EtatDemo()
    with pytest.raises(ValueError): e.valider("C5")
    with pytest.raises(ValueError): e.valider("inconnu")

def test_refuser_fige():
    e = EtatDemo(); e.refuser("C3")
    assert e.planning["C3"].debut == d(15) and "C3" not in ids(e.propositions())
    assert e.changements("E2") == []

def test_automatique_applique_au_dessus_du_seuil():
    e = EtatDemo(); e.changer_mode("automatique", 0.8)
    assert {c: e.planning[c].debut for c in ("C3", "C7", "C10")} == {"C3": d(17), "C7": d(17), "C10": d(17)}
    assert ids(e.propositions()) == ["C1"]          # 65 % < 80 % : reste à valider
    assert sorted(x.chantier_id for x in e.annulables()) == ["C10", "C3", "C7"]

def test_annuler_fige():
    e = EtatDemo(); e.changer_mode("automatique", 0.8); e.annuler("C3")
    assert e.planning["C3"].debut == d(15) and e.journal[-1].decision == "annule"
    e.changer_mode("automatique", 0.5)
    assert e.planning["C3"].debut == d(15)           # pas re-décalé

def test_seuil_hors_bornes():
    with pytest.raises(ValueError): EtatDemo().changer_mode("automatique", 0.3)

def test_sans_creneau_apres_refus_aucun():
    e = EtatDemo(); e.refuser("C1")
    assert e.sans_creneau() == []                    # un refus n'est pas « sans créneau »

def test_reinitialiser():
    e = EtatDemo(); e.changer_mode("automatique", 0.8); e.reinitialiser()
    assert e.mode == "controle" and e.journal == [] and e.planning["C3"].debut == d(15)

def test_annuler_sans_decalage_applique():
    e = EtatDemo()
    with pytest.raises(ValueError): e.annuler("C3")      # jamais décalé
    e.valider("C3")
    with pytest.raises(ValueError): e.annuler("C3")      # validé à la main, pas appliqué

def test_mode_inconnu():
    with pytest.raises(ValueError): EtatDemo().changer_mode("manuel", 0.8)

def test_sans_creneau_positif(monkeypatch):
    from datetime import timedelta
    monkeypatch.setattr("pirson.etat.PLUIE", {d(14) + timedelta(days=i): 0.9 for i in range(60)})
    e = EtatDemo()
    assert "C3" in e.sans_creneau() and e.propositions() == []
    e.figes.add("C3")
    assert "C3" not in e.sans_creneau()
