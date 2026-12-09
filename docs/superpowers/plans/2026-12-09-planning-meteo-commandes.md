# Planning météo et commandes : plan d'implémentation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Noyau de règles Python qui calcule les alertes de commande et les décalages météo.
**Architecture:** Fonctions pures sur des dataclasses ; aucune I/O.
**Tech Stack:** Python 3.11+, pytest.
**Spec:** `docs/superpowers/specs/2026-12-09-planning-meteo-commandes-design.md`

## Global Constraints
- Jours ouvrés = lundi à vendredi (H3).
- Marge commande = 2 jours ouvrés, horizon d'alerte = 5 jours (H1).
- Seuil pluie = 0.6 (H2).

## Review Focus
1. Date limite de commande tombant un week-end → doit reculer au vendredi.
2. Délai fournisseur nul → la date limite reste valable.
3. Pluie plusieurs jours de suite → le chantier saute au premier jour sec, pas au lendemain.
4. Mode automatique sous le seuil de confiance → doit rester une proposition.
5. Prévision absente pour un jour → traité comme sec (à confirmer), jamais d'exception.

---

### Task 1: Alertes de commande
**Files:** Create `pirson/commandes.py`, Test `tests/test_commandes.py`
**Interfaces:** Produces `jours_ouvres_avant(d: date, n: int) -> date`, `date_limite_commande(chantier: Chantier) -> date`, `alertes_commande(chantiers: list[Chantier], aujourdhui: date) -> list[Alerte]`, dataclasses `Chantier(id, equipe, debut: date, duree_jours: int, delai_fournisseur_jours: int)` et `Alerte(chantier_id, date_limite, niveau: "en_retard"|"aujourdhui"|"bientot")`.
- [ ] Step 1: écrire les tests (cas nominal, week-end, délai nul, retard, hors horizon)
- [ ] Step 2: lancer `pytest tests/test_commandes.py` → FAIL (module absent)
- [ ] Step 3: implémentation minimale
- [ ] Step 4: `pytest` → PASS
- [ ] Step 5: commit

### Task 2: Propositions de décalage météo
**Files:** Create `pirson/meteo.py`, Test `tests/test_meteo.py`
**Interfaces:** Consumes `Chantier`. Produces `proposer_decalages(chantiers, pluie: dict[date, float], mode: "controle"|"automatique", seuil_confiance: float) -> list[Decalage]`, dataclass `Decalage(chantier_id, ancien_debut, nouveau_debut, confiance: float, statut: "propose"|"applique")`.
- [ ] Step 1: tests (pas de pluie, pluie 1 jour, pluie 3 jours, mode contrôle, automatique au-dessus et en dessous du seuil, prévision absente)
- [ ] Step 2: `pytest tests/test_meteo.py` → FAIL
- [ ] Step 3: implémentation minimale
- [ ] Step 4: `pytest` → PASS
- [ ] Step 5: commit
