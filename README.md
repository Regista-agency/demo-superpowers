# Démo superpowers × Pirson

Démo pédagogique du flux superpowers (obra/superpowers v7.0.2) sur le cas « alertes de commande + décalages météo » de Toiture Pirson. Ce n'est pas la base du produit.

Historique git = une étape du flux par commit :
1. `docs/superpowers/specs/…-design.md` : sortie du brainstorming (hypothèses H1–H5 à valider au cadrage).
2. `docs/superpowers/plans/…md` : sortie de writing-plans (tâches TDD, Review Focus).
3. `pirson/commandes.py` + tests : Task 1 en TDD (test rouge, puis vert).
4. `pirson/meteo.py` + tests : Task 2 en TDD.
5. `docs/superpowers/REVUE-finale.md` : revue de fin de branche.

Lancer : `pip install pytest && python3 -m pytest -q`

## Workflow de travail (type feature)
1. Partir de `master` à jour : `git switch master && git pull`, puis `git switch -c feature/<sujet>`.
2. Travailler avec superpowers (brainstorm → plan → sous-agents), commits sur la branche.
3. `git push -u origin feature/<sujet>` puis ouvrir une PR vers `master`.
4. La CI (`.github/workflows/ci.yml`) lance les tests sur Python 3.9 et 3.12 ; on fusionne seulement si elle est verte.
5. Release : `git tag v0.X.0 && git push origin v0.X.0` ; `.github/workflows/release.yml` relance les tests et crée la release GitHub avec les notes générées.

## Lancer le visuel
Écran planning de Brice et écran téléphone du chef d'équipe, sur les données de démonstration.

1. Installer les dépendances : `.venv/bin/pip install -r requirements.txt`
2. Lancer le serveur : `.venv/bin/uvicorn pirson.web.app:app --reload`
3. Ouvrir http://localhost:8000 dans le navigateur.

Copie partageable (pages HTML sans serveur, bandeau « Copie de démonstration… ») : `.venv/bin/python -m pirson.web.export` produit le dossier `export/` ; ouvrir `export/index.html`.
