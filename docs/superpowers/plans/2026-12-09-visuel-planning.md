# Premier visuel planning Pirson — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Une petite appli web locale qui montre à Brice son planning de 5 équipes (météo, décalages à valider, alertes de commande, mode contrôle/automatique) et la vue téléphone d'un chef d'équipe, entièrement calculée par les règles existantes.

**Architecture:** Les règles restent dans `pirson/commandes.py` et `pirson/meteo.py`. Un jeu de démo (`pirson/demo.py`), un état en mémoire (`pirson/etat.py`) et des aides d'affichage pures (`pirson/vue.py`) alimentent une appli FastAPI à gabarits Jinja2 (`pirson/web/`). Un export écrit une copie HTML statique.

**Tech Stack:** Python 3.9+, FastAPI, Jinja2, python-multipart, uvicorn ; tests pytest + httpx (TestClient).

**Spec:** `docs/superpowers/specs/2026-12-09-visuel-planning-design.md`

## Global Constraints

- Python 3.9+ ; CI GitHub sur 3.9 et 3.12. Tests : `.venv/bin/python -m pytest -q`. Les 20 tests existants restent verts.
- Les règles ne sont pas réécrites ; seule extension permise : `figes` (Task 1), rétrocompatible.
- Aucun appel réseau à l'exécution : pas de CDN, polices système, CSS locale.
- Interface en français, vocabulaire : chantier, équipe, chef d'équipe, commande, décalage, contrôle / automatique.
- « Aujourd'hui » = lundi 14/12/2026 (`AUJOURDHUI`).
- Seuil de confiance : 50 à 100 %, pas de 5, défaut 80 %.
- Météo : ☀ si < 30 %, ☁ si 30–59 %, 🌧 si ≥ 60 % (`SEUIL_PLUIE`), « – » si pas de prévision.
- Après une validation, l'écran affiche exactement « Pensez à prévenir le client ».
- Bandeau de la copie statique, exactement : « Copie de démonstration, la version interactive se montre en rendez-vous ».
- Écran chef d'équipe lisible à 375 px (balise viewport, une colonne).
- Ajout (choix de Claude, absent du design) : un chantier dont la commande est déjà passée ne lève pas d'alerte (`Fiche.commande_passee`), sinon tous les chantiers de la semaine seraient « en retard ».

## Review Focus

1. Paramètre `semaine` absent ou invalide dans l'URL → semaine du 14/12/2026, pas d'erreur → `test_semaine_invalide` (Task 5).
2. Valider/Refuser/Annuler sur un chantier sans proposition (double clic, page périmée, id inconnu) → rien ne change, retour au planning, pas d'erreur 500 → `test_action_perimee` (Task 5) et `test_valider_sans_proposition` (Task 3).
3. Seuil hors bornes ou non numérique dans le formulaire → état inchangé, pas d'erreur → `test_seuil_invalide` (Task 5).
4. Annuler un décalage automatique puis rester/repasser en automatique → le chantier n'est pas re-décalé → `test_annuler_fige` (Task 3).
5. Chantier à cheval sur le week-end → visible sur les deux semaines, « suite » sur la seconde → `test_grille_suite` (Task 4).

---

### Task 1: Chantiers figés dans les règles

**Files:**
- Modify: `pirson/meteo.py` (`proposer_decalages`)
- Test: `tests/test_conflits.py`

**Interfaces:**
- Produces: `proposer_decalages(chantiers, pluie, mode, seuil_confiance, figes: frozenset = frozenset()) -> list[Decalage]` — un chantier dont l'id est dans `figes` n'est jamais proposé ni déplacé, mais ses jours restent des obstacles pour les autres.

- [ ] **Step 1: Write the failing test** (dans `tests/test_conflits.py`)

```python
def test_chantier_fige_jamais_propose_mais_bloque():
    a, b = ch("C1", "E1", LUN, 1), ch("C2", "E1", MAR, 1)
    res = proposer_decalages([a, b], {LUN: 0.9, MAR: 0.9}, "controle", 0.8, figes=frozenset({"C1"}))
    assert debuts(res) == {"C2": MER}  # C1 figé : pas proposé ; C2 libre dès mercredi
    res = proposer_decalages([a, b], {LUN: 0.9}, "controle", 0.8, figes=frozenset({"C2"}))
    assert debuts(res) == {"C1": MER}  # C2 figé reste un obstacle mardi
```

- [ ] **Step 2: Run** `.venv/bin/python -m pytest tests/test_conflits.py -q` → FAIL (TypeError `figes`)
- [ ] **Step 3: Implement** : sauter les chantiers figés dans la boucle des chantiers touchés ; ne rien changer d'autre.
- [ ] **Step 4: Run** `.venv/bin/python -m pytest -q` → 21 passed
- [ ] **Step 5: Commit** `feat: chantiers figés dans les propositions de décalage`

### Task 2: Jeu de démonstration

**Files:**
- Create: `pirson/demo.py`
- Test: `tests/test_demo.py`

**Interfaces:**
- Consumes: `Chantier` (commandes.py), `proposer_decalages`, `alertes_commande`
- Produces (`pirson/demo.py`):
  - `@dataclass(frozen=True) class Equipe: id: str; nom: str; chef: str; couleur: str` (couleur hex)
  - `@dataclass(frozen=True) class Fiche: client: str; commune: str; nature: str; commande_passee: bool`
  - `AUJOURDHUI: date`, `EQUIPES: list[Equipe]`, `CHANTIERS: list[Chantier]`, `FICHES: dict[str, Fiche]`, `PLUIE: dict[date, float]`

Données exactes (dates en décembre 2026) :

| id | équipe | début | durée | délai fourn. | client | commune | nature | commande passée |
|---|---|---|---|---|---|---|---|---|
| C1 | E1 | 14 | 2 | 10 | Dupont | Saulzoir | Réfection de toiture | non |
| C2 | E1 | 17 | 1 | 0 | Lemoine | Haussy | Remplacement de tuiles | oui |
| C3 | E2 | 15 | 1 | 0 | Martin | Vendegies-sur-Écaillon | Recherche de fuite | oui |
| C4 | E2 | 21 | 2 | 0 | Fontaine | Bermerain | Pose de fenêtres de toit | oui |
| C5 | E3 | 14 | 1 | 0 | Leroy | Sommaing | Réparation de faîtage | oui |
| C6 | E3 | 17 | 3 | 0 | Caron | Bermerain | Réfection de toiture | oui |
| C7 | E4 | 16 | 2 | 0 | Petit | Haussy | Zinguerie, gouttières | oui |
| C8 | E4 | 21 | 1 | 3 | Moreau | Verchain-Maugré | Démoussage et traitement | non |
| C9 | E5 | 21 | 3 | 5 | Dubois | Solesmes | Réfection de toiture | non |
| C10 | E5 | 15 | 1 | 0 | Gosselin | Capelle | Remplacement d'ardoises | oui |

Équipes E1–E5, chefs : Kévin Lemaire, Julien Delattre, Mickaël Dufour, Romain Lefèvre, Thierry Carpentier ; `nom` = « Équipe Kévin », etc. ; 5 couleurs distinctes lisibles.
`PLUIE` : 14 → 0.10, 15 → 0.80, 16 → 0.70, 17 → 0.20, 18 → 0.10, 21 → 0.35, 22 → 0.15, 23 → 0.05. `AUJOURDHUI = date(2026, 12, 14)`.

- [ ] **Step 1: Write the failing tests** (`tests/test_demo.py`)

```python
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
```

- [ ] **Step 2: Run** `.venv/bin/python -m pytest tests/test_demo.py -q` → FAIL (module absent)
- [ ] **Step 3: Implement** `pirson/demo.py` avec les données ci-dessus.
- [ ] **Step 4: Run** `.venv/bin/python -m pytest -q` → 24 passed
- [ ] **Step 5: Commit** `feat: jeu de démonstration Pirson`

### Task 3: État de la démo

**Files:**
- Create: `pirson/etat.py`
- Test: `tests/test_etat.py`

**Interfaces:**
- Consumes: Task 1 `proposer_decalages(..., figes=)`, Task 2 données, `alertes_commande`, `SEUIL_PLUIE`, `jours_du_bloc`
- Produces (`pirson/etat.py`):
  - `Decision = Literal["valide", "applique", "refuse", "annule"]`
  - `@dataclass(frozen=True) class Entree: chantier_id: str; equipe: str; ancien_debut: date; nouveau_debut: date; confiance: float; decision: Decision`
  - `class EtatDemo` avec attributs `mode: Mode`, `seuil: float`, `planning: dict[str, Chantier]`, `journal: list[Entree]`, `figes: set[str]` et méthodes :
    - `reinitialiser() -> None` (appelée par `__init__`) : mode `"controle"`, seuil `0.8`, planning = `CHANTIERS`, journal et figés vides
    - `propositions() -> list[Decalage]` : décalages de statut `"propose"` calculés sur le planning courant avec `figes`
    - `valider(chantier_id: str) -> None` : déplace le chantier au début proposé, journal `"valide"` ; `ValueError` si aucune proposition pour ce chantier
    - `refuser(chantier_id: str) -> None` : ajoute aux figés, journal `"refuse"` (nouveau_debut = date proposée) ; `ValueError` si aucune proposition
    - `annuler(chantier_id: str) -> None` : uniquement si sa dernière entrée est `"applique"` ; remet l'ancien début, ajoute aux figés, journal `"annule"` ; sinon `ValueError`
    - `changer_mode(mode: Mode, seuil: float) -> None` : `ValueError` si mode inconnu ou seuil hors [0.5, 1.0]
    - `alertes() -> list[Alerte]` : `alertes_commande` sur les chantiers du planning dont la commande n'est pas passée, avec `AUJOURDHUI`
    - `sans_creneau() -> list[str]` : chantiers dont un jour du bloc a une pluie ≥ `SEUIL_PLUIE`, non figés, sans proposition
    - `changements(equipe: str) -> list[Entree]` : entrées `valide`, `applique`, `annule` de cette équipe, la plus récente d'abord
    - `annulables() -> list[Entree]` : chantiers dont la dernière entrée est `applique`
  - Règle d'automatisme : après `reinitialiser`, `changer_mode` et chaque action, si mode `"automatique"`, appliquer chaque décalage de statut `"applique"` (déplacement + journal `"applique"`), et recommencer jusqu'à ce qu'il n'y en ait plus (10 tours au plus).

- [ ] **Step 1: Write the failing tests** (`tests/test_etat.py`)

```python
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
```

- [ ] **Step 2: Run** `.venv/bin/python -m pytest tests/test_etat.py -q` → FAIL
- [ ] **Step 3: Implement** `pirson/etat.py`.
- [ ] **Step 4: Run** `.venv/bin/python -m pytest -q` → 33 passed
- [ ] **Step 5: Commit** `feat: état de la démo (décisions, mode, journal)`

### Task 4: Aides d'affichage

**Files:**
- Create: `pirson/vue.py`
- Test: `tests/test_vue.py`

**Interfaces:**
- Produces (`pirson/vue.py`, fonctions pures) :
  - `lundi_de(d: date) -> date`
  - `jours_semaine(lundi: date) -> list[date]` (5 jours ouvrés)
  - `icone_meteo(p: Optional[float]) -> str` (« – », ☀, ☁, 🌧 selon les seuils globaux)
  - `jour_court(d: date) -> str` (ex. « mar. 15/12 »)
  - `@dataclass(frozen=True) class Case: chantier_id: str; suite: bool`
  - `grille(chantiers: Iterable[Chantier], lundi: date) -> dict[str, dict[date, Case]]` : équipe → jour de la semaine occupé → case ; `suite=True` sur le premier jour affiché d'un bloc commencé une semaine précédente

- [ ] **Step 1: Write the failing tests** (`tests/test_vue.py`)

```python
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
```

- [ ] **Step 2: Run** `.venv/bin/python -m pytest tests/test_vue.py -q` → FAIL
- [ ] **Step 3: Implement** `pirson/vue.py` (réutiliser `jours_du_bloc` et `SEUIL_PLUIE`).
- [ ] **Step 4: Run** `.venv/bin/python -m pytest -q` → 37 passed
- [ ] **Step 5: Commit** `feat: aides d'affichage (semaine, météo, grille)`

### Task 5: Écran de Brice

**Files:**
- Create: `requirements.txt` (`fastapi`, `jinja2`, `python-multipart`, `uvicorn`, `httpx`, `pytest`, bornes basses seulement pour rester installable sous 3.9)
- Modify: `.github/workflows/ci.yml` et `release.yml` (`pip install -r requirements.txt` au lieu de `pip install pytest`)
- Create: `pirson/web/__init__.py`, `pirson/web/app.py`, `pirson/web/templates/base.html`, `pirson/web/templates/planning.html`, `pirson/web/static/style.css`
- Test: `tests/test_web_planning.py`

**Interfaces:**
- Consumes: `EtatDemo` (Task 3), `EQUIPES`, `FICHES`, `PLUIE`, `AUJOURDHUI` (Task 2), aides de `pirson/vue.py` (Task 4)
- Produces (`pirson/web/app.py`) :
  - `creer_app(etat: Optional[EtatDemo] = None) -> FastAPI` et `app = creer_app()`
  - `GET /?semaine=AAAA-MM-JJ[&message=prevenir]` → planning ; semaine absente ou invalide → semaine de `AUJOURDHUI`
  - `POST /decalages/{chantier_id}/valider` (redirige vers `/?message=prevenir`), `/refuser`, `/annuler` ; `POST /mode` (formulaire `mode`, `seuil` en % entier) ; `POST /reinitialiser` — tous répondent 303 vers `/` ; une `ValueError` de l'état ou un formulaire invalide laisse l'état inchangé
  - Gabarits rendus avec le contexte `statique: bool` (False ici) et `base: str` (préfixe des liens, `""` ici) ; `planning.html` doit pouvoir être rendu par Task 7 sans requête (liens via `base`, formulaires et navigation entourés de `{% if not statique %}`)
- Contenu de l'écran : grille équipes × jours (nom d'équipe = lien vers `/equipe/{id}`), en-tête météo (`icone_meteo` + « 80 % »), blocs colorés par équipe (client, commune, « suite » le cas échéant), panneau alertes (« En retard », « Aujourd'hui », « Bientôt » + `jour_court` de la date limite), panneau décalages (client, `jour_court` ancien → nouveau, confiance en %, Valider / Refuser), lignes « Appliqué automatiquement » avec Annuler, « Pas de créneau libre trouvé, à replanifier à la main » pour `sans_creneau()`, sélecteur contrôle / automatique + curseur 50–100 pas 5, bouton Réinitialiser la démo, liens semaine précédente / suivante.

- [ ] **Step 1: Write the failing tests** (`tests/test_web_planning.py`)

```python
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
```

- [ ] **Step 2: Run** `.venv/bin/pip install -r requirements.txt` puis `.venv/bin/python -m pytest tests/test_web_planning.py -q` → FAIL (module absent)
- [ ] **Step 3: Implement** l'appli, les gabarits et la CSS (sobre, lisible, couleurs d'équipe de `Equipe.couleur`). Attention : Jinja2 échappe l'apostrophe des variables en `&#39;` ; écrire les libellés avec apostrophe (« Aujourd'hui », « Pensez à prévenir le client ») en texte littéral dans les gabarits.
- [ ] **Step 4: Run** `.venv/bin/python -m pytest -q` → 44 passed ; puis `.venv/bin/uvicorn pirson.web.app:app --port 8000` et `curl -s localhost:8000/ | grep -c "Équipe"` ≥ 5, puis arrêter le serveur.
- [ ] **Step 5: Commit** `feat: écran planning de Brice`

### Task 6: Écran téléphone du chef d'équipe

**Files:**
- Modify: `pirson/web/app.py`
- Create: `pirson/web/templates/equipe.html` (+ styles dans `style.css`)
- Test: `tests/test_web_equipe.py`

**Interfaces:**
- Consumes: Task 5 (`creer_app`, `base`, `statique`), `EtatDemo.changements`
- Produces: `GET /equipe/{equipe_id}?semaine=AAAA-MM-JJ` → 404 si équipe inconnue ; même règle de semaine que `/`. Une colonne : nom du chef, puis chaque jour (`jour_court`, icône météo, client, commune, nature ou « Pas de chantier »), puis « Changements reçus » (« Décalé du mar. 15/12 au jeu. 17/12 », « Décalage annulé, retour au mar. 15/12 ») ou « Aucun changement pour l'instant » ; lien retour vers le planning si non statique. `<meta name="viewport" content="width=device-width, initial-scale=1">` dans `base.html`.

- [ ] **Step 1: Write the failing tests** (`tests/test_web_equipe.py`)

```python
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
```

- [ ] **Step 2: Run** `.venv/bin/python -m pytest tests/test_web_equipe.py -q` → FAIL
- [ ] **Step 3: Implement** la route et le gabarit.
- [ ] **Step 4: Run** `.venv/bin/python -m pytest -q` → 47 passed
- [ ] **Step 5: Commit** `feat: écran téléphone du chef d'équipe`

### Task 7: Copie partageable et mode d'emploi

**Files:**
- Create: `pirson/web/export.py`
- Modify: `.gitignore` (ajouter `export/`), `README.md` (section « Lancer le visuel » : installer `requirements.txt`, lancer uvicorn, ouvrir http://localhost:8000, produire la copie)
- Test: `tests/test_export.py`

**Interfaces:**
- Consumes: gabarits de Tasks 5–6 rendus avec `statique=True`, `base` relatif
- Produces: `exporter(dossier: Path) -> list[Path]` qui écrit `index.html` (planning, semaine du 14/12, état initial, mode contrôle), `equipe-E1.html` … `equipe-E5.html`, `style.css` ; liens entre pages relatifs (`equipe-E1.html`, `index.html`) ; `python -m pirson.web.export [dossier]` (défaut `export/`).

- [ ] **Step 1: Write the failing tests** (`tests/test_export.py`)

```python
from pirson.web.export import exporter

BANDEAU = "Copie de démonstration, la version interactive se montre en rendez-vous"

def test_export_complet(tmp_path):
    noms = sorted(p.name for p in exporter(tmp_path))
    assert noms == ["equipe-E1.html", "equipe-E2.html", "equipe-E3.html", "equipe-E4.html",
                    "equipe-E5.html", "index.html", "style.css"]
    index = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert BANDEAU in index and "Dupont" in index and 'href="equipe-E1.html"' in index
    assert "<form" not in index and "/static/" not in index
    assert BANDEAU in (tmp_path / "equipe-E1.html").read_text(encoding="utf-8")
```

- [ ] **Step 2: Run** `.venv/bin/python -m pytest tests/test_export.py -q` → FAIL
- [ ] **Step 3: Implement** l'export (environnement Jinja2 sur le même dossier de gabarits) et la doc.
- [ ] **Step 4: Run** `.venv/bin/python -m pytest -q` → 48 passed ; `.venv/bin/python -m pirson.web.export /tmp/pirson-export && ls /tmp/pirson-export` → 7 fichiers
- [ ] **Step 5: Commit** `feat: copie HTML partageable et mode d'emploi du visuel`
