# Protocole — une étiquette dépend-elle de l'objet dessiné à côté d'elle ?

10 décembre 2026. Rédigé et commité avant tout calcul. Seul le nombre d'étiquettes par type et par page a été compté.

## Idée

Si une étiquette nomme ou décrit l'objet qu'elle accompagne, les étiquettes de deux sortes d'objets devraient différer. La comparaison se fait **à l'intérieur d'une même page**, pour écarter l'effet de la page, du cahier et de la main.

## Sorte d'objet

Elle vient du type de locus de la transcription Zandbergen–Landini, attribué par son auteur d'après le dessin. Ce n'est pas une mesure par pixels : c'est un jugement humain publié, indépendant de ce projet.

| Section | Comparaison | Types de locus |
|---|---|---|
| Pharmaceutique | récipient contre fragment de plante | `Lc` contre `Lf` |
| Astronomique et cosmologique | étoile contre autre étiquette de la même page | `Ls` contre `L0` et `La` |
| Balnéaire (ajout, même méthode) | figure contre tube ou bassin | `Ln` contre `Lt` |

Seules les pages portant les deux sortes sont gardées.

## Unités et mesure

Pour chaque étiquette : son premier mot entier, ses débuts de 1 à 3 signes EVA et ses fins de 1 à 3 signes. Une unité est gardée si au moins 5 étiquettes de la comparaison la portent.

Pour chaque unité, test exact de Fisher bilatéral entre « l'étiquette porte l'unité » et la sorte d'objet. La statistique est la plus petite probabilité parmi toutes les unités. Elle est comparée à 5 000 redistributions de la sorte d'objet entre les étiquettes d'une même page.

Mesure secondaire, rapportée à part : écart de longueur moyenne (nombre de signes de l'étiquette entière, et nombre de mots), même redistribution.

## Décision

Trois comparaisons : lien retenu pour une section si la probabilité de la mesure principale est inférieure à 0,05 / 3 = 0,0167 dans ZL, et si la même unité arrive en tête, avec un écart de même sens, dans Takahashi (IT).

## Puissance

Une unité fictive est portée par une part p1 des étiquettes de la sorte la moins nombreuse et p0 des autres : (40 % ; 5 %), (25 % ; 5 %), (15 % ; 3 %). 200 essais par niveau, 300 redistributions chacun.

## Limites connues avant calcul

- La sorte d'objet est le jugement d'un transcripteur. IT reprend en grande partie le même découpage des loci.
- Une différence peut tenir à la mise en page (place disponible près d'un récipient) plutôt qu'au contenu.
- `L0` désigne une étiquette qui n'est près d'aucun élément précis : la comparaison astronomique oppose donc « près d'une étoile » à « ailleurs sur la page ».
- Un lien positif montrerait une dépendance entre la forme de l'étiquette et l'objet, pas le sens de l'étiquette.
