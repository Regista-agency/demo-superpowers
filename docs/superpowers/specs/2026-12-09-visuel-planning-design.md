# Premier visuel : planning partagé Pirson (design)

> Produit avec `superpowers:brainstorming`. Base : proposition commerciale RG20261209PIRV1 (9/12/2026), cas d'usage 1 « Planning partagé et commandes », p. 6.

## Intention et pourquoi
Thomas veut un premier visuel à montrer à **Brice et Sandrine (Toiture Pirson, SAS TAISNE)**, pendant que l'offre court (jusqu'au 10/01/2027). En le voyant, Brice doit se dire « c'est mon planning, en mieux » : ses 5 équipes, la météo, les décalages que l'outil propose et qu'il valide, les commandes qui ne passent plus à la trappe.
Le visuel doit être **une base solide**, pas une maquette jetable : tout ce qui s'affiche est calculé par les règles Python déjà testées (`pirson/commandes.py`, `pirson/meteo.py`), et le code sert de point de départ au produit.

## Objectifs
1. **Écran de Brice** (ordinateur ou tablette), une semaine à la fois :
   - grille 5 équipes × 5 jours ouvrés, chaque chantier en bloc sur ses jours ;
   - météo par jour : icône + probabilité de pluie (☀ < 30 %, ☁ 30–59 %, 🌧 ≥ 60 %, ce dernier seuil = `SEUIL_PLUIE`) ;
   - **alertes de commande** issues de `alertes_commande` (en retard / aujourd'hui / bientôt), avec la date limite ;
   - **décalages proposés** issus de `proposer_decalages` : ancien → nouveau début, confiance en %, boutons **Valider** / **Refuser** ;
   - **bouton contrôle / automatique** et **seuil de confiance** réglable. En automatique, les décalages au-dessus du seuil sont appliqués d'office et restent visibles avec un bouton **Annuler** ; ceux en dessous restent à valider.
   - navigation semaine précédente / suivante.
2. **Écran téléphone d'un chef d'équipe** : sa semaine (liste jour par jour, chantier et adresse), et la liste des **changements reçus** (décalages validés ou appliqués qui concernent son équipe). Lecture seule. Lien vers chaque équipe depuis l'écran de Brice.
3. **Démo reproductible** : « aujourd'hui » est fixé au lundi 14/12/2026 ; jeu de données d'exemple crédible (5 équipes, chefs nommés, ~12 chantiers sur les semaines 51 et 52 de 2026 à Bermerain et communes voisines, réfections et petites réparations, délais fournisseurs variés) et une prévision de pluie qui déclenche au moins : un décalage simple, un conflit d'équipe évité, une alerte « en retard », une « aujourd'hui », une « bientôt ». Bouton **Réinitialiser la démo**.
4. **Copie partageable** : une commande produit une version HTML statique des deux écrans (état initial), pour l'envoyer à Brice en lien privé.
5. Tests automatisés pour chaque écran et chaque action, CI existante verte.

## Non-objectifs
Connexion Batigest, devis, déclarations, absences, compétences des compagnons, vraie API météo, vraies notifications sur téléphone, comptes et mots de passe, base de données, hébergement en ligne, glisser-déposer des chantiers.

## Anti-objectifs
- Un chiffre, une alerte ou un décalage affiché qui n'est pas calculé par les règles (pas de faux dessiné à la main).
- Un décalage appliqué que Brice ne peut ni voir ni annuler.
- Laisser croire que l'outil prévient les clients : c'est Brice qui appelle (offre p. 3 et 6). Le texte de l'écran le rappelle après une validation (« Pensez à prévenir le client »).
- Un écran qui casse sur téléphone (l'écran chef d'équipe doit être lisible à 375 px de large).

## Contraintes
- Python 3.9+ (Python du Mac), CI GitHub sur 3.9 et 3.12. Tests : `.venv/bin/python -m pytest -q`.
- Les règles restent dans `pirson/commandes.py` et `pirson/meteo.py` ; l'appli web les appelle, ne les réécrit pas. Une extension des règles est permise si elle est rétrocompatible et testée (voir « chantiers figés »).
- Dépendances ajoutées dans un `requirements.txt` (FastAPI, Jinja2, uvicorn, httpx pour les tests, pytest), installé par la CI.
- Aucun appel réseau à l'exécution (démo hors ligne) : pas de CDN, polices système.
- Interface en français, vocabulaire de l'offre : chantier, équipe, chef d'équipe, commande, décalage, contrôle / automatique.
- Travail sur une branche `feature/visuel-planning` partant de `feature/conflits-equipe` (pas encore fusionnée), PR vers `master`.

## Approches considérées
1. **Petite appli web Python branchée sur les règles (retenue, choix de Claude, Thomas n'a pas objecté)** : FastAPI + gabarits HTML côté serveur, CSS simple. Même code, mêmes tests, même CI ; c'est la base du produit. Limite : il faut la lancer sur le Mac (ou envoyer la copie statique, objectif 4).
2. Page web seule partageable : rapide et cliquable par Brice, mais règles réécrites en JavaScript, donc dupliquées et jetables.
3. Lovable (React + base hébergée) : rendu soigné et lien en ligne, mais règles dans un autre outil, hors des tests et du flux superpowers.

## Décisions de conception
- **État de la démo en mémoire** dans le serveur (mode, seuil, décisions prises, planning courant) ; redémarrer ou « Réinitialiser » revient au jeu de données d'exemple.
- **Valider** un décalage change le début du chantier dans le planning courant ; **Refuser** le garde à sa place et l'outil ne le repropose pas (on mémorise le couple chantier + ancien début). Un chantier refusé continue d'occuper ses jours pour les autres calculs.
- **Annuler** (mode automatique) remet le chantier à son ancien début et compte comme un refus.
- Les propositions sont recalculées à chaque affichage à partir du planning courant, en excluant les refus.
- Changer de mode ou de seuil recalcule tout ; passer d'automatique à contrôle n'annule pas ce qui a déjà été appliqué.

## Décisions complémentaires (choix de Claude après relecture, à corriger)
- **Chantiers figés.** `proposer_decalages` reçoit un paramètre optionnel `figes: frozenset[str]` (ids de chantiers) : ces chantiers ne sont jamais déplacés mais occupent leurs jours comme obstacles. Par défaut vide, donc les 20 tests existants ne changent pas. Les refus et annulations passent par là, ce qui évite qu'une proposition se cale sur des jours qu'un chantier refusé garde.
- **Journal des décisions.** L'état garde un journal : chantier, ancien début, nouveau début, confiance, décision (validé, appliqué automatiquement, refusé, annulé), équipe. Il alimente la ligne « Appliqué · Annuler » chez Brice et les « changements reçus » du chef d'équipe. Les propositions en attente sont recalculées à chaque affichage.
- **Pas de créneau.** Un chantier sous la pluie sans proposition (rien de libre dans les 30 jours) s'affiche avec « Pas de créneau libre trouvé, à replanifier à la main ».
- **Météo.** Prévision fixe dans le jeu d'exemple, semaines 51 et 52 ; jour sans prévision = affiché « – » et considéré sec. Pas de week-end à l'écran. Navigation libre de semaine en semaine.
- **Chantier à cheval** sur deux semaines : découpé, avec la mention « suite » sur la partie de la semaine suivante.
- **Alertes de commande** : liste globale (pas filtrée par semaine), recalculée à partir du planning courant ; « aujourd'hui » reste le 14/12/2026.
- **Seuil de confiance** : curseur de 50 à 100 %, pas de 5, défaut 80 %. Le jeu d'exemple contient au moins un décalage au-dessus de 80 % et un en dessous, pour montrer les deux comportements du mode automatique.
- **Copie partageable** : écran de Brice + une page par équipe, liens relatifs entre elles, état initial en mode contrôle ; boutons masqués et bandeau « Copie de démonstration, la version interactive se montre en rendez-vous ». « Changements reçus » vide est acceptable dans la copie.
- **Écran chef d'équipe** : état courant de la démo, semaine affichée navigable comme chez Brice.

## Laissé au constructeur
Structure des fichiers web, noms internes, couleurs et mise en page exactes (sobre, lisible, couleurs d'équipe distinctes), choix entre gabarits Jinja2 et HTML généré, contenu précis du jeu d'exemple dans le respect de l'objectif 3.
