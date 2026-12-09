# Protocole — comment le texte a-t-il pu être fabriqué ?

19 décembre 2026. Rédigé et commité après le calcul des valeurs de référence et avant la construction du procédé.

## Question

Les études du 8 au 18 décembre ont écarté les messages chiffrés testables et montré que le Voynich se comporte comme un texte sans message. Il reste à savoir si un procédé simple, à la portée d'un scribe du XVe siècle, produit un texte qui a **toutes** les propriétés mesurées du Voynich à la fois.

## Batterie

Onze mesures (`batterie.py`), aucune ne supposant un sens : répétition immédiate, ressemblance entre voisins, effet de début de ligne, effet de fin de ligne, alignement vertical, suites de trois mots répétées, sens privilégié dans l'ordre des mots, nombre de formes par mot, part de formes uniques, longueur moyenne des mots, prévisibilité du signe suivant. Valeurs de référence dans `REFERENCES.json`.

## Cible et tolérance

La cible est la section B. Pour chaque mesure, l'intervalle accepté va de 0,8 fois la plus petite des deux valeurs (ZL, IT) à 1,2 fois la plus grande. Pour la ressemblance entre voisins, proche de zéro, l'intervalle est élargi de 0,01 de chaque côté.

## Procédé

Un seul procédé, décrit en phrases : le scribe écrit chaque mot en recopiant un mot déjà écrit (au-dessus, à gauche ou ailleurs sur la page), tel quel ou avec une petite retouche tirée d'une courte liste, et marque le début et la fin des lignes. Il part d'une réserve de mots de départ. Le texte fabriqué reprend la mise en page de la section : mêmes pages, mêmes lignes, même nombre de mots par ligne.

La réserve de départ est faite des mots les plus fréquents de la section. Cela introduit le vocabulaire du Voynich dans le procédé ; les mesures portent sur la structure, pas sur le vocabulaire.

## Mise au point et validation

- **Mise au point** sur la section B : les réglages sont cherchés par essais, autant qu'il en faut. Le nombre d'essais et de réglages est rapporté.
- **Réussite** si les onze mesures tombent dans leur intervalle pour B, sur trois textes fabriqués avec trois graines différentes.
- **Validation** sur la section A : mêmes règles et mêmes réglages, seules la réserve de départ et la mise en page viennent de A. Aucun réglage n'est retouché. On rapporte combien des onze mesures tombent dans les intervalles de A.
- **Repères** : le texte publié du générateur de Timm et Schinner et un texte latin passent par la même grille.

## Ce que le résultat voudra dire

Un succès montre qu'un tel procédé **suffit** à produire ces propriétés. Il ne montre pas que le manuscrit a été fait ainsi, ni qu'il n'a aucun contenu. Un échec sur une mesure précise désignerait ce que le procédé n'explique pas.

## Limites connues avant calcul

- Onze mesures choisies par ce projet ; un texte peut les satisfaire et différer du Voynich sur d'autres points.
- Les réglages sont ajustés sur la section visée. Seule la validation sur A échappe à cet ajustement.
- Le procédé reprend le principe publié par Timm et Schinner (2020) ; ce n'est pas une idée nouvelle.
