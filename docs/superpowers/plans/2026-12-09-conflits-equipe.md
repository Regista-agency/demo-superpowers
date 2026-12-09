# Décalages météo sans conflit d'équipe — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Un décalage météo proposé ne tombe jamais sur un jour déjà occupé par un autre chantier de la même équipe.

**Architecture:** On calcule l'occupation de chaque équipe (jours ouvrés de ses chantiers), puis `proposer_decalages` cherche le prochain bloc sec *et libre*, en traitant les chantiers touchés du plus tôt au plus tard et en réservant chaque créneau proposé.

**Tech Stack:** Python 3.9+ (stdlib seulement), pytest dans `.venv`.

**Spec:** `docs/superpowers/specs/2026-12-09-conflits-equipe-design.md`

## Global Constraints

- Lancer les tests avec `.venv/bin/python -m pytest -q` (déjà créé, pytest installé). `.venv/` ne doit pas être commité.
- Stdlib uniquement, code compatible Python 3.9.
- Les 11 tests existants doivent continuer à passer.
- H6 : chantiers touchés traités par `debut` croissant, le premier servi réserve son créneau.
- H7 : un créneau proposé (statut `propose` ou `applique`) est réservé pour la suite du calcul.
- H8 : les jours libérés par un chantier décalé ne sont pas rendus disponibles aux autres.
- Anti-objectif : ne jamais déplacer un chantier que la pluie ne touche pas.

## Review Focus

1. Deux chantiers de la même équipe touchés par la pluie : créneaux proposés distincts, indépendants de l'ordre d'entrée → `test_deux_chantiers_touches_ne_se_chevauchent_pas` (Task 2).
2. Bloc multi-jours dont un seul jour est occupé : refusé → `test_bloc_partiellement_occupe_refuse` (Task 2).
3. Chantier d'une autre équipe sur le créneau : n'empêche rien → `test_autre_equipe_ne_gene_pas` (Task 2).
4. Chantier non touché par la pluie : jamais dans le résultat → `test_decalage_evite_chantier_meme_equipe` (Task 2).
5. Aucun créneau libre sur 30 jours : pas de proposition, pas d'erreur → `test_aucun_creneau_libre` (Task 2).

---

### Task 1: Occupation des équipes

**Files:**
- Modify: `pirson/meteo.py` (ajout d'une fonction)
- Modify: `.gitignore` (créer si absent, ajouter `.venv/` et `__pycache__/`)
- Test: `tests/test_conflits.py` (nouveau)

**Interfaces:**
- Consumes: `Chantier` (pirson/commandes.py), `jours_du_bloc(debut: date, duree: int) -> list[date]` (pirson/meteo.py)
- Produces: `jours_occupes(chantiers: list[Chantier]) -> dict[str, set[date]]` — clé = `equipe`, valeur = union des `jours_du_bloc` de ses chantiers.

- [ ] **Step 1: Write the failing test** dans `tests/test_conflits.py`

```python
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
```

- [ ] **Step 2: Run** `.venv/bin/python -m pytest tests/test_conflits.py -q` → FAIL (ImportError `jours_occupes`)
- [ ] **Step 3: Implement** `jours_occupes` dans `pirson/meteo.py` à partir de `jours_du_bloc`.
- [ ] **Step 4: Run** `.venv/bin/python -m pytest -q` → 12 passed
- [ ] **Step 5: Commit** `git add .gitignore pirson/meteo.py tests/test_conflits.py && git commit -m "feat: occupation des équipes (Task 1, TDD)"`

### Task 2: Décalages qui évitent les chantiers de la même équipe

**Files:**
- Modify: `pirson/meteo.py` (`proposer_decalages`)
- Test: `tests/test_conflits.py`

**Interfaces:**
- Consumes: `jours_occupes` (Task 1)
- Produces: `proposer_decalages(chantiers, pluie, mode, seuil_confiance) -> list[Decalage]` — signature inchangée ; résultat trié par `ancien_debut` croissant (ordre de traitement H6).

- [ ] **Step 1: Write the failing tests** (ajoutés à `tests/test_conflits.py`, importer aussi `proposer_decalages`)

```python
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
```

- [ ] **Step 2: Run** `.venv/bin/python -m pytest tests/test_conflits.py -q` → les tests 1, 3, 4, 5 échouent (le code actuel ignore l'équipe)
- [ ] **Step 3: Implement** dans `proposer_decalages` : occupation initiale = `jours_occupes(chantiers)` ; chantiers touchés triés par `debut` (tri stable) ; pour chacun, jours interdits = occupation de son équipe moins ses propres jours ; un candidat est retenu si son bloc est sec **et** disjoint des jours interdits ; après chaque proposition, ajouter les jours du nouveau bloc à l'occupation de l'équipe (H7) sans retirer les anciens (H8). Le reste (confiance, statut, `RECHERCHE_MAX_JOURS`) ne change pas.
- [ ] **Step 4: Run** `.venv/bin/python -m pytest -q` → 17 passed
- [ ] **Step 5: Commit** `git add pirson/meteo.py tests/test_conflits.py && git commit -m "feat: décalages sans conflit d'équipe (Task 2, TDD)"`
