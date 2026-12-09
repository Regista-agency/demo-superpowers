# Décalages météo sans conflit d'équipe (design court, démo)

> Produit avec le skill `superpowers:brainstorming` (petite modification, design court). Démo pédagogique, pas la base du produit.

## Intention
Aujourd'hui `proposer_decalages` cherche le prochain créneau sec **sans regarder les autres chantiers de l'équipe**. Exemple : l'équipe A a le chantier C1 lundi (pluie) et C2 mardi–mercredi. Le code propose de mettre C1 mardi, par-dessus C2. La spec d'origine dit pourtant « prochain jour ouvré sec **de la même équipe** ». Brice recevrait une proposition inapplicable, ce qui casse la confiance dans l'outil.

## Objectifs
- Un décalage proposé ne tombe jamais sur un jour déjà occupé par un autre chantier de la même équipe.
- Deux chantiers décalés le même jour pour la même équipe ne se retrouvent pas sur le même créneau.
- Les équipes différentes ne se gênent pas.

## Non-objectifs
Réorganiser tout le planning, gérer plusieurs équipes par chantier, signaler les chantiers sans créneau trouvé (comportement actuel conservé : pas de proposition).

## Anti-objectifs
- Déplacer un chantier que la pluie ne touche pas.

## Hypothèses (choix de Claude, à corriger)
| # | Hypothèse | Pourquoi |
|---|---|---|
| H6 | Les chantiers touchés sont traités par date de début, le plus tôt d'abord ; le premier servi réserve son créneau | Simple et prévisible pour Brice |
| H7 | Un créneau proposé (même non appliqué) est réservé pour la suite du calcul | Sinon deux propositions peuvent se chevaucher |
| H8 | Les jours libérés par un chantier décalé ne sont pas réutilisés | Prudent et prévisible : un jour libéré n'est pas redistribué dans le même calcul (même s'il est sec) |

## Approches considérées
1. **Créneaux occupés = indisponibles (retenu)** : on cherche le prochain bloc sec *et libre* pour l'équipe. Petit changement dans `meteo.py`, respecte l'anti-objectif.
2. Décaler en cascade les chantiers suivants de l'équipe : plus proche d'un vrai planning, mais déplace des chantiers non touchés par la pluie (anti-objectif) et multiplie les appels clients de Brice.
3. Seulement signaler le conflit : trivial, mais laisse Brice refaire le travail à la main, ce qu'on veut justement éviter.

## Laissé au constructeur
Noms internes, structure du code.
