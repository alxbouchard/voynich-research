# Round 18 · Que montrent les étoiles des deux côtés du feuillet 73 ?

**Le Scorpion porte davantage d’étoiles aux rayons ocrés que le Sagittaire. Les tables astrologiques comparées prévoient le contraire si cette couleur y représente les degrés lumineux.** On peut vérifier cet écart sans savoir où commence une couronne. Dans un autre livre du XVe siècle, deux séries de nombres semblent justement avoir été interverties entre ces deux signes. Les petits symboles dessinés au-dessus des nombres donnent un moyen de vérifier où l’échange s’arrête.

## Deux observations que l’on peut contrôler à l’œil

| Détail | [Scorpion, f. 73r](https://collections.library.yale.edu/iiif/2/1006206/full/1500,/0/default.jpg) | [Sagittaire, f. 73v](https://collections.library.yale.edu/iiif/2/1006207/full/1500,/0/default.jpg) |
|---|---:|---:|
| Exemple en haut du dessin | [Les rayons sont teintés](https://collections.library.yale.edu/iiif/2/1006206/1177,297,164,164/full/0/default.jpg) | [Le centre est marqué](https://collections.library.yale.edu/iiif/2/1006207/1466,312,164,164/full/0/default.jpg) |
| Positions périphériques repérées | 30 | 29 |
| Étoiles dont les rayons peuvent être teintés, sur 30 places | 18 à 30 | 1 à 4 |
| Si l’on retient seulement les marques concordantes sur deux jeux de vues | **15 à 30** | **0 à 12** |
| Degrés lumineux dans les quatre imprimés relevés | 11 à 13 | 20 à 23 |
| Trois tables manuscrites aux deux lignes exploitables | 11, 11, 11 | 16, 16, 23 |

Sur la seconde ligne de calcul, j’ai compté **15 rayonnements teintés** au recto et **18 points centraux sans rayons teintés** au verso qui conservent leur classement sur les deux jeux de vues. Je laisse les autres places entièrement libres. Même si on colorait les douze autres au verso, le recto en aurait encore trois de plus. [Contrôle position par position](accord.csv). Un lecteur peut faire tomber cette conclusion visuelle en modifiant trois des 33 décisions concordantes dans le sens défavorable. La couleur apparente est sensible au vieillissement, aux prises de vue et à la façon de classer une marque.

## Ce que cette différence permet de trancher

Le [Round 17](https://github.com/alxbouchard/voynich-research/pull/71) rapprochait les sujets centraux de livres où ils portent des titres lisibles. Le pourtour restait à expliquer. Cette fois, je demande si les petites figures illustrent directement des tables à trente degrés. Les rubriques lumineuses, obscures, enfumées et vides se lisent dans les livres de comparaison. Le lien proposé avec la peinture de Yale est une hypothèse.

- **Contrôle sur livres lisibles.** Avec les lectures retenues, les trois autres imprimés s’écartent de la référence de Venise de 0, 2 et 3 places lumineuses au total. Aucun des 57 décalages ou renversements ne passe le critère. Une lettre de Lilly est abîmée. Si on lui donne l’autre lecture, ce contrôle échoue et il faut suspendre le transfert formel. [Lectures et variantes](TABLES.md).
- **Sur les dix signes du Voynich.** En laissant jouer les incertitudes des deux relevés, les positions centrales et les variantes de chaque imprimé, il reste au moins **35** écarts pour les rayons, **37** si un point au centre suffit et **48** pour les figures dans les récipients comparées aux degrés dits « en fosse ». Les limites fixées étaient dix au total et trois par signe. [Tous les décomptes](Yale.md).
- **L’échange qui semblait prometteur.** Dans un [recueil de Ratisbonne](https://digi.vatlib.it/view/MSS_Pal.lat.1376/0520), échanger deux listes améliore leur concordance avec une [grille antérieure du même volume](https://digi.vatlib.it/view/MSS_Pal.lat.1376/0518) de 1 à 8 sur les dix positions des deux signes. La colonne suivante passe de 5 à 2 accords, les valeurs planétaires de 14 à 0. Le calcul que j’ai reconstitué explique les **84 cases** des planètes dans l’ordre écrit. [Les deux marques, les nombres et les points faibles de ma lecture](RATISBONNE.md).
- **À Yale**, échanger Scorpion et Sagittaire laisse encore 22 écarts dans le calcul le plus indulgent sur les rayons. Même si l’on permet toutes les réattributions des dix noms de signes, quatre lignes demandent une petite valeur et seulement trois peuvent la fournir. Aucun ordre ne satisfait les deux limites. Il s’agit d’un diagnostic ajouté après observation.

## Décision

Je m’arrête sur ces deux lectures littérales des tables. La comparaison manuscrite montre que plusieurs familles de tables diffèrent au-delà du seuil retenu. Il serait donc excessif d’écarter toute référence aux degrés. Ce test n’identifie ni le sens d’une légende, ni la langue, ni l’intention du concepteur. Aucun témoin examiné ne donne la même suite de porteurs d’étoiles avec des légendes lisibles. L’échange de Ratisbonne concerne des « fosses », une autre série que la luminosité. Rien ici ne démontre un lien direct entre les deux volumes.

Un témoin utile devrait prédire à l’avance **quel personnage est associé à quel attribut inhabituel à plusieurs places successives**, avec un texte lisible, puis le refaire dans une partie réservée. Une vérification indépendante des zones proposées et des signes de renvoi est possible dès maintenant.

## Reproduire

Depuis ce dossier, avec Python 3.9 ou ultérieur et sa bibliothèque standard, hors réseau.

```sh
python3 -B verifier.py
```

Ce contrôle refait 15 tableaux à partir des relevés. Les observations visuelles restent à vérifier sur les originaux. [Sources et chronologie](SOURCES.md) · [Méthode technique en anglais](METHODS_EN.md) · [Protocole initial](PROTOCOLE.md) · [Images de Yale](scans.csv) · [Livres et inventaires](sources.csv) · [Autre jeu de vues](archives.csv).
