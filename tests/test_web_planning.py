from fastapi.testclient import TestClient
from pirson.etat import EtatDemo
from pirson.web.app import creer_app

def client():
    e = EtatDemo(); return e, TestClient(creer_app(e))

def test_planning_initial():
    _, c = client(); html = c.get("/").text
    for mot in ("Équipe Kévin", "Équipe Thierry", "Dupont", "🌧", "80 %", "Valider", "Refuser",
                "En retard", "Aujourd'hui", "Bientôt", "Contrôle", "Automatique"):
        assert mot in html

def test_valider_puis_message():
    e, c = client()
    r = c.post("/decalages/C1/valider")
    assert r.status_code == 200 and "Pensez à prévenir le client" in r.text   # redirection suivie
    assert e.planning["C1"].debut.day == 18

def test_mode_automatique_et_annuler():
    e, c = client()
    c.post("/mode", data={"mode": "automatique", "seuil": "80"})
    assert "Appliqué automatiquement" in c.get("/").text
    c.post("/decalages/C3/annuler")
    assert e.planning["C3"].debut.day == 15

def test_semaine_invalide():
    _, c = client()
    assert c.get("/?semaine=nimporte").status_code == 200
    assert "mar. 15/12" in c.get("/?semaine=nimporte").text
    assert "lun. 21/12" in c.get("/?semaine=2026-12-21").text      # semaine 52

def test_action_perimee():
    e, c = client()
    assert c.post("/decalages/C5/valider").status_code == 200
    assert c.post("/decalages/inconnu/refuser").status_code == 200
    assert e.journal == []

def test_seuil_invalide():
    e, c = client()
    c.post("/mode", data={"mode": "automatique", "seuil": "abc"})
    c.post("/mode", data={"mode": "automatique", "seuil": "30"})
    assert e.mode == "controle"

def test_reinitialiser():
    e, c = client(); c.post("/decalages/C1/valider"); c.post("/reinitialiser")
    assert e.journal == []
