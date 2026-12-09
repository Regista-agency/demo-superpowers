# Démo superpowers × Pirson

Démo pédagogique du flux superpowers (obra/superpowers v7.0.2) sur le cas « alertes de commande + décalages météo » de Toiture Pirson. Ce n'est pas la base du produit.

Historique git = une étape du flux par commit :
1. `docs/superpowers/specs/…-design.md` : sortie du brainstorming (hypothèses H1–H5 à valider au cadrage).
2. `docs/superpowers/plans/…md` : sortie de writing-plans (tâches TDD, Review Focus).
3. `pirson/commandes.py` + tests : Task 1 en TDD (test rouge, puis vert).
4. `pirson/meteo.py` + tests : Task 2 en TDD.
5. `docs/superpowers/REVUE-finale.md` : revue de fin de branche.

Lancer : `pip install pytest && python3 -m pytest -q`
