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

# --- fix wave : revue finale ---

def test_valider_conserve_la_semaine():
    _, c = client()
    r = c.post("/decalages/C1/valider", data={"semaine": "2026-12-21"})
    assert "lun. 21/12" in r.text and "Pensez à prévenir le client" in r.text

def test_autres_actions_conservent_la_semaine():
    e, c = client()
    r = c.post("/decalages/C3/refuser", data={"semaine": "2026-12-21"}, follow_redirects=False)
    assert r.headers["location"] == "/?semaine=2026-12-21"
    r = c.post("/mode", data={"mode": "automatique", "seuil": "80", "semaine": "2026-12-21"},
               follow_redirects=False)
    assert r.headers["location"] == "/?semaine=2026-12-21"
    r = c.post("/decalages/C7/annuler", data={"semaine": "2026-12-21"}, follow_redirects=False)
    assert r.headers["location"] == "/?semaine=2026-12-21"
    r = c.post("/reinitialiser", data={"semaine": "2026-12-21"}, follow_redirects=False)
    assert r.headers["location"] == "/?semaine=2026-12-21"

def test_semaine_absente_ou_invalide_redirige_vers_la_racine():
    _, c = client()
    assert c.post("/reinitialiser", follow_redirects=False).headers["location"] == "/"
    r = c.post("/reinitialiser", data={"semaine": "bof"}, follow_redirects=False)
    assert r.headers["location"] == "/"
    r = c.post("/decalages/C1/valider", data={"semaine": "bof"}, follow_redirects=False)
    assert r.headers["location"] == "/?message=prevenir"

def test_formulaires_portent_la_semaine():
    _, c = client()
    html = c.get("/?semaine=2026-12-21").text
    assert html.count('name="semaine" value="2026-12-21"') >= 4   # mode, valider/refuser, reset

def test_semaine_hors_limites():
    _, c = client()
    for s in ("9999-12-31", "0001-01-01"):
        assert c.get(f"/?semaine={s}").status_code == 200
        assert c.get(f"/equipe/E1?semaine={s}").status_code == 200

def test_liens_equipe_et_retour_gardent_la_semaine():
    _, c = client()
    assert 'href="/equipe/E1?semaine=2026-12-21"' in c.get("/?semaine=2026-12-21").text
    assert 'href="/?semaine=2026-12-21"' in c.get("/equipe/E1?semaine=2026-12-21").text

def test_entete_planning_cinq_jours_dans_une_ligne():
    _, c = client()
    thead = c.get("/").text.split("<thead>")[1].split("</thead>")[0]
    assert thead.count("<tr>") == 1 and thead.count('<th class="jour') == 5

def test_sans_creneau_affiche(monkeypatch):
    from datetime import date, timedelta
    pluie = {date(2026, 12, 14) + timedelta(days=i): 0.9 for i in range(60)}
    monkeypatch.setattr("pirson.etat.PLUIE", pluie)
    e = EtatDemo()
    assert e.sans_creneau()
    html = TestClient(creer_app(e)).get("/").text
    assert "Pas de créneau libre trouvé, à replanifier à la main" in html

def test_mode_seuil_pas_de_5():
    e, c = client()
    c.post("/mode", data={"mode": "automatique", "seuil": "83"})
    assert e.mode == "controle"
    c.post("/mode", data={"mode": "automatique", "seuil": "55"})
    assert e.mode == "automatique" and e.seuil == 0.55

def test_style_sans_regle_nue_partagee():
    from pathlib import Path
    css = (Path(__file__).parent.parent / "pirson/web/static/style.css").read_text(encoding="utf-8")
    for nu in (".jour {", ".jour.libre", ".jour .meteo", ".jours {"):
        assert "\n" + nu not in css
    assert "!important" not in css
