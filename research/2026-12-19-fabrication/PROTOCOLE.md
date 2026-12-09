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

## Addendum du 20 décembre : règles de formation des mots

Rédigé et commité avant la construction de la seconde version.

**Défaut à corriger.** La première version invente trop de formes absentes du manuscrit : 62 % de ses mots existent dans les pages B, contre 83 % quand on compare une moitié du Voynich à l'autre.

**Changement.** La liste de 43 retouches est remplacée par une grille de formation des mots tirée de la littérature (Zattera, 2022, citée de mémoire) : un mot est une suite de douze cases dans un ordre fixe, chacune vide ou remplie par un signe de sa liste.

| Case | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Signes | q s d | o y | l r | t k p f | ch sh | cth ckh cph cfh | e ee eee | s d | o a | i ii iii | d l r m n | y |

Une retouche consiste à changer le contenu d'une case, à la vider ou à la remplir. Les marques de début et de fin de ligne, l'accord et la coupure agissent aussi sur les cases. Le choix d'un signe suit sa fréquence dans la réserve de départ. Les six gestes restent les mêmes.

**Deux mesures ajoutées à la batterie**, soit treize en tout :

- part des mots fabriqués dont la forme existe dans la section ; cible : 0,8 à 1,2 fois la part des mots d'une moitié du Voynich présents dans l'autre moitié ;
- part des formes fabriquées qui existent dans la section ; même règle.

**Évaluation.** Comme avant : mise au point sur B, puis trois textes pour B, puis les pages A sans rien retoucher. Ajout : un second essai sur A où seuls trois réglages sont repris (marque de début de ligne, copie de suites, copie telle quelle), pour voir si cela suffit à passer de B à A.

## Addendum du 23 décembre : régler les pages A à part

Rédigé et commité avant le calcul.

**Question.** La troisième version, réglée sur les pages B, passe 12 mesures sur 13 pour B mais seulement 7 à 10 pour A. Les deux groupes de pages relèvent-ils du même procédé avec des habitudes différentes ?

**Essai.** Le procédé de la troisième version est repris sans changer une seule règle. Ses onze réglages sont cherchés à nouveau, cette fois sur les pages A (réserve et mise en page de A), en partant des réglages de B. Puis évaluation sur trois textes fabriqués avec trois graines neuves.

**Lecture.**
- Si les pages A atteignent au moins 12 mesures sur 13 sur les trois textes, le même procédé décrit les deux groupes, et la comparaison des deux jeux de réglages dit en quoi les habitudes diffèrent.
- Sinon, les mesures manquées désignent ce que le procédé ne sait pas faire pour A.

**Contrôle croisé.** Les réglages de A sont appliqués aux pages B, et inversement. Si chaque jeu de réglages ne convient qu'à son groupe, les deux groupes se distinguent bien par leurs habitudes et non par le hasard des tirages.

**Limite.** Régler sur A puis évaluer sur A est un ajustement, pas une validation. Seul le contrôle croisé y échappe.
