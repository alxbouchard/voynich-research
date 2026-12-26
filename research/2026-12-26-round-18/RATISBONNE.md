# Ratisbonne · Deux listes sous les mauvais noms ?

Ouvrir le [feuillet 255r du Pal. lat. 1376](https://digi.vatlib.it/view/MSS_Pal.lat.1376/0520). Chercher les lignes *Scorpio* et *Sagitt…* au milieu de la table du haut. Sur la ligne noire, une **flèche rouge traversée de deux petits traits** surmonte le 15. Sur la ligne rouge, **trois traits noirs reliés par des barres** surmontent le 22. Des points de la même couleur que chaque marque apparaissent au-dessus des premiers nombres.

Sur la même feuille, dans la table du bas, la huitième ligne donne les trois traits entre barres, la neuvième la flèche. La [page opposée](https://digi.vatlib.it/view/MSS_Pal.lat.1376/0519) répète ces signes aux mêmes rangs dans les tableaux de gauche. La [grille de 254r](https://digi.vatlib.it/view/MSS_Pal.lat.1376/0518) donne les noms dans cet ordre. Ainsi, **la marque au-dessus de chaque série ressemble au signe de l'autre ligne**. C'est vérifiable avant de lire le moindre chiffre difficile.

### Où regarder à fort grossissement

Les pixels se rapportent à la version de [sources.csv](sources.csv) pour chaque feuillet, origine en haut à gauche. La réponse de 255r mesure 3516 × 5000 pixels malgré la largeur demandée de 3920. Les marges de ces rectangles sont délibérément larges.

| Feuillet | x début, y début, x fin, y fin | Objet |
|---|---|---|
| 255r | 217, 1270, 1050, 1572 | Renvois possibles au-dessus des nombres |
| 255r | 192, 2878, 488, 3339 | Signes au bas du feuillet, voisinage des huitième et neuvième rangs |
| 255r | 129, 1103, 3000, 1674 | Les trois tableaux à la fois |
| 254v | 206, 2900, 708, 3190 | Même succession à gauche |
| 254r | 2000, 212, 3327, 561 | Titres de colonnes |

Les points seuls ne suffisent pas à identifier un renvoi. Quelques traces pâles se voient aussi près du Bélier. Je n'ai pas retrouvé ce couple de formes au-dessus des autres lignes dans la première série. Dans les vues de 253r à 256v, les comparaisons les plus nettes se trouvent sur 254v et 255r. Les passages en prose et le verso de 255 ne fournissent pas de réplique utile de cette liste. La différence de couleur est un indice de repérage, sans garantie d'une autre main ou d'une autre date. Le rapprochement visuel a été fait après la première comparaison numérique.

## Première question · quels nombres se correspondent ?

Dans la grille du [254r](https://digi.vatlib.it/view/MSS_Pal.lat.1376/0518), partir du nom du signe en haut et noter à gauche le numéro de chaque ligne portant le mot « fosse » ou son abréviation dans cette colonne. Sur le [255r](https://digi.vatlib.it/view/MSS_Pal.lat.1376/0520), le même type d'information se présente comme une liste horizontale.

| Signe écrit | Grille 254r | Liste 255r | Accords directs | Accords avec la liste voisine |
|---|---|---|---:|---:|
| Scorpion | 9 10 22 27 | 7 12 15 28 27 30 | 1 | 3 |
| Sagittaire | 7 12 15 24 27 30 | 9 10 22 25 | 0 | 5 |

Le 27 se trouve dans les deux lignes de la grille. Il faut conserver les deux désaccords. Après échange, on lit 25 au lieu de 27 et 28 au lieu de 24. Même en se limitant aux deux premiers nombres de chaque ligne, les quatre débuts redeviennent corrects après échange dans la grille, sur la [roue d'Erfurt](https://digi.vatlib.it/view/MSS_Pal.lat.1340/0346) et en [Pal. lat. 1414, 4r](https://digi.vatlib.it/view/MSS_Pal.lat.1414/0013). Voir [debuts.csv](debuts.csv). Ces trois relevés ne sont pas trois traditions de transmission indépendantes.

Pour les douze signes, la grille comprend 56 positions. Les 59 nombres de la liste représentent 57 positions distinctes dans ma lecture. Le 29 du Verseau et un 4 des Poissons semblent répétés. Laisser libre un 9 possible est prudent. En Vierge, j'écarte sur la grille une mention biffée à la hauteur de 12. Après échange, on passe de **40 à 47 positions communes**, avec neuf positions propres à la grille et dix propres à la liste dédoublonnée. Le deuxième meilleur échange simple, Gémeaux et Sagittaire, donne 41. Le meilleur concurrent en admettant toute permutation donne 45. Il conserve déjà l'échange visé.

| Couples de sources | Ordre écrit | Meilleur ordre sans contrainte | Deuxième | Meilleur si retrait des nombres fragiles |
|---|---:|---|---:|---|
| Grille et liste | 40 | 47, Sc ↔ Sg | 45 | 43, Sc ↔ Sg |
| Grille et roue | 40 | 40, ordre écrit | 38 | 39, ordre écrit |
| Roue et liste | 41 | 45, Sc ↔ Sg | 42 | 43, Sc ↔ Sg |

Les entrées de la [roue d'Erfurt](erfurt.csv) en Lion, Vierge, Scorpion et Sagittaire sont particulièrement difficiles. Le signe lu 0 n'est pas un degré valide. Il est conservé comme marque sans correspondant dans la grille. Le classement ne change pas si on écarte les nombres litigieux définis dans le code. Dans **342 suppressions isolées** de nombres, la même solution garde une avance sur toute autre transposition simple et sur le maintien de l'ordre s'il est concurrent. Une lettre ou un nombre à la fois ne couvre pas les erreurs corrélées.

[Grille et liste](regensburg.csv) · [66 échanges avec et sans répétitions](ratisbonne.csv) · [Deux meilleures affectations globales](ajustements.csv) · [Suppressions](robustesse.csv).

## Deuxième question · l'erreur touche-t-elle la ligne entière ?

La colonne suivante contient une autre catégorie, sous une graphie proche de *azemena*. En comparant la [deuxième série](voisine.csv) avec ses propres marques dans la grille, on lit 19 29 au Scorpion et 17 18 19 au Sagittaire, dans les deux tableaux. Croiser ces listes ne garde que le 19 commun, une fois par ligne. Soit **5 sur 5 dans l'ordre, 2 sur 5 après échange**. Pour les douze signes on passe de 34 à 31 positions communes pour 36 sur la grille et 39 sur la liste. Le Lion et les limites de plusieurs séries restent incertains.

Même direction pour ces deux lignes comparées à Venise 1485, quatre accords directs et deux croisés. Bonatti et Lilly en donnent trois et deux. Le 17 médiéval face à 1 et 7 séparés chez les imprimés est à vérifier. Le 8 imprimé reste sans correspondant dans cette ligne du recueil. Je n'ai pas fusionné ces nombres.

## Troisième question · à quoi servent les sept nombres de droite ?

Ils correspondent à un calcul des dignités astrologiques. Les sept colonnes sont Saturne, Jupiter, Mars, Soleil, Vénus, Mercure et Lune. Dans chaque signe, les attributions traditionnelles rapportent **5 pour le domicile, 4 pour l'exaltation, 3 pour la triplicité, 2 pour les termes, 1 pour une face**. Pour les triplicités, les trois maîtres reçoivent chacun trois points. Pour les termes, c'est la présence d'une subdivision qui compte, quelle que soit sa largeur. Les nœuds lunaires ne sont pas dans les sept colonnes. On obtient 27 points sans exaltation planétaire et 31 avec une.

Les entrées se vérifient dans l'édition de 1485, [domiciles, exaltations et triplicités](https://archive.org/details/9410575.nlm.nih.gov/page/n12/mode/1up), [termes](https://archive.org/details/9410575.nlm.nih.gov/page/n15/mode/1up), [faces et poids écrits](https://archive.org/details/9410575.nlm.nih.gov/page/n16/mode/1up). Ce livre plus tardif donne une explication de la convention. Il ne peut pas être l'exemplaire copié par le scribe du milieu du siècle.

**Exemple reproductible.** Pour Mars dans le Scorpion, domicile 5, aucune exaltation, triplicité 3, terme 2 et première face 1. Total 11. Les deux lignes prédites sont exactement 2 2 11 1 6 2 3 et 6 10 2 3 2 3 1. Aucun des quatorze nombres n'est à la bonne place si on intervertit ces lignes.

- J'avais vu Bélier, Scorpion et Sagittaire en formulant [la règle](AVANT_DIGNITES.md). Les neuf autres lignes donnent 63 accords sur 63. **84 sur 84 au total**. Ces lignes étaient visibles. Aucune réserve indépendante. Une confusion moderne entre 4 et 5 est à surveiller, le 4 forme ici une boucle et le 5 un signe à jambage descendant.
- Chacune des [120 permutations des cinq poids](poids.csv) a été essayée comme diagnostic. Une seule retrouve 84 cases, la suivante en retrouve 67. Cette unicité se limite au modèle indiqué. On peut aussi retrouver les poids sur cinq cases choisies après coup. Soleil en Gémeaux donne 1, Mercure en Bélier 2, Lune en Vierge 3. Jupiter en Cancer donne 6 dont il faut retrancher 2. Soleil en Lion donne 8 dont il faut retrancher 3.
- Vérification interne des [faces](faces.csv). Les premières lignes de chaque dizaine dans la grille de 254r donnent les 36 maîtres attendus. La table de 254v en confirme 33 lisibles. Je laisse en suspens la dernière cellule du Bélier et deux marques du Verseau retouchées ou ambiguës. Ce relevé supplémentaire est postérieur au calcul. Les longueurs des termes et leur ordre n'entrent pas dans ce score.

[Attributions et valeurs observées](dignites.csv) · [Toutes les transpositions](colonnes.csv) · [Calcul](colonnes.py).

## Vérification en prose et objection

Le [catalogue de David Juste](https://ptolemaeus.badw.de/ms/719) distingue les tables 254r–255r de la section d'Alcabitius 256r–286r. Il signale un autre texte au [289vb](https://digi.vatlib.it/view/MSS_Pal.lat.1376/0591) qui se poursuit jusqu'au [293rb](https://digi.vatlib.it/view/MSS_Pal.lat.1376/0598). Les [douze débuts de notices](maisons.csv) donnent les douze domiciles attendus. Il n'y a pas de tableau de totaux comparable dans ces ouvertures. Six exaltations explicitement nommées concordent. Celle de la Vierge est comprise par renvoi au maître cité. L'abréviation des Gémeaux appelle une seconde lecture.

En [Sagittaire, 292ra](https://digi.vatlib.it/view/MSS_Pal.lat.1376/0596), la deuxième ligne du passage semble porter une forme abrégée de *Veneris* après le mot d'exaltation. Cette lecture incertaine donnerait quatre points de plus à Vénus si elle gouvernait le calcul du 255r. Or le total lu pour Vénus est 2. L'autre table du 255r donne à cet endroit un nœud, non compté dans les sept colonnes. Je conserve cette divergence possible, qui évite de supposer que tous les textes d'un recueil obéissent au même schéma.

**Conclusion bornée.** Une transposition locale des nombres des fosses, signalée par des symboles, explique les observations mieux qu'un déplacement des noms pour les trois tableaux. L'antériorité de la grille, l'ordre de copie, l'auteur et le moment d'une intervention restent inconnus. Une autre possibilité est que des chiffres aient déjà été associés aux mauvaises rubriques dans un modèle antérieur. L'attribution de l'ensemble du recueil ne date pas ces marques. Je n'ai établi ni la priorité scientifique de ce constat ni une filiation avec Yale.
