from fastapi.testclient import TestClient
from pirson.etat import EtatDemo
from pirson.web.app import creer_app

def test_semaine_du_chef():
    html = TestClient(creer_app(EtatDemo())).get("/equipe/E1").text
    assert "Kévin Lemaire" in html and "Dupont" in html and "Lemoine" in html
    assert "Aucun changement pour l'instant" in html and 'name="viewport"' in html

def test_changement_recu_apres_validation():
    e = EtatDemo(); c = TestClient(creer_app(e)); c.post("/decalages/C3/valider")
    assert "Décalé du mar. 15/12 au jeu. 17/12" in c.get("/equipe/E2").text

def test_equipe_inconnue():
    assert TestClient(creer_app(EtatDemo())).get("/equipe/E9").status_code == 404

def test_annulation_visible_sur_le_telephone():
    e = EtatDemo(); c = TestClient(creer_app(e))
    c.post("/mode", data={"mode": "automatique", "seuil": "80"})
    c.post("/decalages/C3/annuler")
    assert "Décalage annulé, retour au mar. 15/12" in c.get("/equipe/E2").text
