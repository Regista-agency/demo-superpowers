# Planning Pirson : alertes de commande et décalages météo (design, démo)

> Spec courte produite avec le skill `superpowers:brainstorming`. But : démo pédagogique du flux, pas la base du produit.

## Intention
Brice refait son planning à la main chaque semaine, une commande tardive a déjà retardé un chantier, et la pluie impose des reports « réguliers ». On veut un noyau de règles qui (1) dit quand une commande doit partir et (2) propose des décalages quand la pluie est annoncée, en mode « contrôle » (proposition à valider) ou « automatique ».

## Objectifs
- Calculer la date limite de commande d'un chantier : date de début − délai fournisseur − marge de sécurité.
- Lever une alerte quand cette date est aujourd'hui, passée, ou dans les N jours.
- Pour une prévision de pluie, proposer de décaler chaque chantier touché au prochain jour ouvré sec de la même équipe.
- Mode « contrôle » : tout reste en proposition. Mode « automatique » : appliqué seulement si la confiance ≥ seuil choisi par Brice, sinon proposition.

## Non-objectifs
Interface téléphone, liaison Batigest, notifications, API météo réelle, déclarations, devis.

## Anti-objectifs
- Décaler un chantier sans que Brice puisse le voir ni l'annuler.
- Prévenir le client à la place de Brice (il appelle lui-même ses clients, proposition p. 3).

## Hypothèses (à confirmer au cadrage S1)
| # | Hypothèse | Pourquoi |
|---|---|---|
| H1 | Marge de sécurité commande = 2 jours ouvrés, alerte dès J-5 | Aucune valeur dans la proposition |
| H2 | Un jour est « pluvieux » si probabilité de pluie ≥ 60 % | Seuil à fixer avec Brice |
| H3 | Pas de chantier le samedi ni le dimanche | Usage courant en couverture |
| H4 | Un chantier occupe une équipe sur des jours consécutifs ; on décale le bloc entier | Simplification |
| H5 | Confiance = 1 − plus forte probabilité de pluie sur les jours du nouveau créneau | Stand-in de démo |

## Approches considérées
1. **Noyau de règles pur en Python, testé (retenu)** : rapide, montre le TDD, branchable plus tard sur n8n ou une API.
2. Workflow n8n direct : visuel, mais difficile à tester en TDD et peu adapté pour montrer le flux superpowers.
3. Appli complète (Supabase + front) : trop gros pour une démo ; superpowers demanderait de le découper en sous-projets.

## Laissé au constructeur
Noms internes, structure des fichiers, format des messages.
