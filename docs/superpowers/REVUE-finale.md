# Revue de branche (skill requesting-code-review), démo

Tests : 11/11 verts (`python3 -m pytest -q`).

## Ce que la revue trouve (à trancher, pas corrigé exprès pour la démo)
1. **Important : collision d'équipe.** Deux chantiers de la même équipe peuvent être décalés sur les mêmes jours. La spec ne parle pas de capacité d'équipe (H4). → question pour Brice au cadrage : une équipe peut-elle tenir deux petits chantiers le même jour ?
2. **Important : aucun créneau sec sur 30 jours.** Le chantier est ignoré en silence. Il faudrait une alerte « à replanifier à la main ».
3. **Mineur : prévision absente = sec** (Review Focus n°5). Comportement codé mais pas testé.
4. **Mineur : la confiance (H5) est un indicateur de démo**, pas une vraie probabilité.

## Rulings pris pendant l'exécution
- Ruling : la confiance porte sur tout le nouveau créneau, pas seulement sur le premier jour (spec H5 mise à jour). Coût si faux : seuil d'automatisme à recalibrer.
