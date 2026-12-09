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

## Addendum du 24 décembre : mesurer le bruit

Rédigé et commité avant le calcul.

**Défaut à corriger.** Les intervalles acceptés (0,8 à 1,2 fois la valeur du Voynich) ont été posés sans savoir combien chaque mesure varie d'un tirage à l'autre. Sur les pages A, la même fabrication donne des suites répétées de 1,7 à 7,2 selon la graine. On ne peut donc pas dire si une mesure manquée est un vrai écart.

**Essai.** Pour chaque groupe de pages, 30 textes sont fabriqués avec ses propres réglages (version 3, graines 101 à 130), sans rien changer d'autre. Pour chaque mesure, on relève la plus petite et la plus grande des 30 valeurs.

**Règle.** Une mesure est un **vrai écart** si la valeur du Voynich (transcription ZL) tombe hors de l'étendue des 30 tirages. Sinon elle est **dans le bruit du procédé**. La transcription IT est rapportée à côté.

Pour les deux mesures de formes des mots, la valeur de référence reste celle d'une moitié du Voynich comparée à l'autre, qui n'est pas construite exactement comme celle du texte fabriqué ; elles sont rapportées à part.

**Lecture.** Le compte des vrais écarts remplace le compte des mesures « dans l'intervalle » comme bilan du procédé.

## Addendum du 25 décembre : régler sur le bruit mesuré

Rédigé et commité avant le calcul.

**Question.** Les neuf écarts des pages B tiennent-ils aux réglages, cherchés jusqu'ici pour entrer dans des intervalles trop larges, ou au procédé lui-même ?

**Essai.** Mêmes règles (version 3). Les onze réglages sont cherchés à nouveau sur les pages B. Chaque essai est noté par la somme, sur les 13 mesures, des carrés de l'écart au Voynich divisé par l'écart-type de la mesure sur les 30 tirages du 24 décembre. La recherche part des réglages actuels et retient à chaque pas le meilleur essai : 80 essais.

**Évaluation.** Trente textes neufs (graines 201 à 230) avec les réglages retenus. Même règle que le 24 décembre : une mesure est un vrai écart si la valeur du Voynich est hors de l'étendue des 30 tirages.

**Lecture.**
- Si le nombre d'écarts tombe à 2 ou moins, les écarts tenaient aux réglages.
- S'il reste des écarts sur le vocabulaire, le procédé ne produit pas la richesse de formes du manuscrit, quels que soient ses réglages.

## Addendum du 27 décembre : quatrième version, débuts de ligne corrigés

Rédigé et commité avant la construction.

**Changement.** L'[étude des débuts de ligne](../2026-12-26-debuts-de-ligne/RAPPORT.md) donne trois corrections, appliquées à la version 3 sans toucher aux autres gestes :

1. en début de paragraphe, un signe orné est mis devant un mot ordinaire ;
2. en début de ligne, une fois sur deux on choisit un mot qui commence par un signe de début de ligne, une fois sur deux on met ce signe devant un mot ordinaire ;
3. le premier signe d'un mot n'est jamais remplacé.

Les signes de début de ligne et de paragraphe, et leurs poids, sont relevés dans la section (excès de chaque signe en tête de ligne par rapport aux mots ordinaires). Le texte fabriqué reprend en plus la place des débuts de paragraphe du manuscrit.

**Mise au point.** 60 essais sur les pages B, notés sur le bruit mesuré comme le 25 décembre, en partant des réglages de la version 3.

**Évaluation.** Trente textes neufs (graines 301 à 330), même règle : une mesure est un vrai écart si la valeur du Voynich est hors de l'étendue des 30 tirages. Point de comparaison : 9 écarts sur 13 pour la version 3, 8 après réglage sur le bruit.

**Lecture.** L'essai réussit si l'effet de début de ligne rentre dans le bruit sans que les mesures de formes en sortent.

## Addendum du 28 décembre : notation des essais corrigée

Écrit après l'évaluation de la quatrième version (10 écarts sur 13) et avant le nouveau calcul.

**Constat.** La quatrième version met l'effet de début de ligne dans le bruit, comme visé. Mais la mise au point a fait sortir trois mesures d'ordre des mots (répétition, suites répétées, sens). La notation des essais divise chaque écart par l'écart-type de la mesure ; pour les mesures de vocabulaire, cet écart-type est minuscule, et elles écrasent toutes les autres.

**Correction.** L'écart de chaque mesure est divisé par le plus grand de deux nombres : son écart-type sur 30 tirages, ou 5 % de la valeur du Voynich. Rien d'autre ne change : mêmes règles, 60 essais en partant des réglages de la quatrième version, puis 30 tirages neufs (graines 401 à 430) et la même règle d'écart.

Cette correction est faite après avoir vu un résultat décevant. Les deux évaluations sont rapportées.

## Addendum du 29 décembre : la quatrième version sur les pages A

Rédigé et commité avant le calcul.

**Deux essais**, jugés comme pour B : une mesure est un vrai écart si la valeur du Voynich A (ZL) est hors de l'étendue de 30 tirages.

1. **Sans rien retoucher.** Les réglages de B (notation corrigée) sont appliqués aux pages A : réserve, mise en page, paragraphes et signes de début de ligne viennent de A. Graines 501 à 530. C'est la seule vraie validation.
2. **Réglée à part.** 60 essais sur les pages A avec la notation corrigée (écart-type des 30 tirages A du 24 décembre, borné par 5 % de la valeur), en partant des réglages de B. Puis 30 tirages neufs, graines 601 à 630.

**Repères.** Version 3 : 7 écarts sur 13 pour A avec ses propres réglages. Version 4 sur B : 7 écarts.

**Lecture.** Si l'essai 1 fait aussi bien que l'essai 2, les deux groupes de pages relèvent du même procédé et des mêmes habitudes, une fois les signes de début de ligne relevés dans chaque groupe. Sinon, l'écart entre les deux mesure ce qui dépend des habitudes.
