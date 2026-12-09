# Protocole — transposition

15 décembre 2026. Rédigé et commité avant tout calcul. Chaîne, modèles de langue et découpage en signes composés repris des études des 8, 13 et 14 décembre.

## Question

Les études précédentes supposaient que les signes se lisent dans l'ordre où ils sont écrits. Ici, chaque signe composé vaut toujours une lettre (plusieurs signes possibles par lettre), mais l'ordre a été changé.

## Partie 1 : ordres fixes

Quatre réarrangements sont défaits avant de lancer le solveur du 8 décembre :

| Nom | Ce qui est supposé |
|---|---|
| Mots à l'envers | chaque mot est écrit de la fin vers le début |
| Texte à l'envers | chaque page se lit du dernier signe au premier |
| Dernier signe en tête | le dernier signe de chaque mot a été déplacé au début |
| Premier signe en queue | le premier signe de chaque mot a été déplacé à la fin |

**Puissance.** Un témoin apparié auquel on applique le réarrangement inverse redonne, une fois le réarrangement défait, exactement le témoin sans transposition. Un seul témoin par section et par langue suffit donc pour les quatre. La recherche de clé utilise les 30 000 premiers signes ; le témoin est calculé dans les mêmes conditions.

**Critère.** Comme le 13 décembre : gain d'ordre (mots mélangés dans chaque page) au moins égal à la moitié de celui du témoin, et bits réservés au plus 0,3 au-dessus du témoin. ZL : texte réel et deux mélanges ; IT : texte réel et un mélange.

## Partie 2 : ordre des lettres du mot perdu (anagrammes)

Hypothèse : chaque mot du Voynich contient les lettres d'un mot clair, rangées dans un ordre de convention. Elle expliquerait que les signes occupent des places si régulières dans les mots.

**Solveur** (`solveur3.cpp`). Pour une clé donnée, les lettres de chaque mot sont triées par ordre alphabétique, puis notées par un modèle de langue construit sur des textes dont chaque mot a subi le même tri. Seul le contenu du mot compte, pas l'ordre de ses signes.

**Témoin.** Un texte connu absent du modèle est chiffré mot par mot avec les signes de la section, les signes de chaque mot étant rangés dans un ordre fixe arbitraire. La longueur des mots est celle du texte clair, pas celle du Voynich. Puissance démontrée si au moins 80 % des occurrences de signes reçoivent la bonne lettre.

**Hasard de référence.** Les signes sont redistribués entre les mots d'une même page, en gardant la longueur de chaque mot. Le contenu des mots est détruit.

**Critère.** Gain (bits du texte redistribué moins bits du texte réel) au moins égal à la moitié de celui du témoin, et bits réservés au plus 0,3 au-dessus du témoin.

Les réglages du solveur sont fixés sur le témoin B latin ; les trois autres servent de validation.

## Limites connues avant calcul

- Quatre ordres fixes parmi beaucoup d'autres (permutations plus longues, grilles, colonnes).
- La partie 2 suppose que les espaces du Voynich séparent de vrais mots.
- Dans la partie 2, un texte très régulier peut gagner un peu sur son mélange sans porter de message ; c'est pourquoi le critère exige aussi des bits proches du témoin.
- Latin classique et italien surtout moderne.

## Addendum avant les calculs sur le Voynich

Le solveur d'anagrammes a été réglé sur le témoin B latin. Avec 240 balayages il restait bloqué à 3,2 bits alors que la clé vraie donne 2,60 ; avec 800 balayages et un recuit de 1 000 à 20, une graine atteint 2,55 bits. Ce réglage est figé, avec quatre graines.

Chaque calcul prend alors environ cinq minutes. Pour tenir dans le temps disponible, la partie 2 est allégée par rapport au plan : pour ZL, le texte réel et **une** redistribution au lieu de trois ; pour IT, le texte réel seul. Un défaut du solveur (les signes rares gonflaient le nombre de symboles) a été corrigé avant tout résultat.

## Second addendum, pendant la partie 2

Écrit après les résultats des pages B et avant tout calcul sur le générateur.

Sur les pages B, le Voynich gagne environ 1,1 bit sur sa version aux signes redistribués, autant que le témoin, tout en restant à 3,4 bits contre 2,6 pour le témoin. Le critère à deux conditions le déclare non compatible. Reste à savoir d'où vient ce gain.

**Contrôle ajouté.** Le texte du générateur de Timm et Schinner, qui ne porte aucun message, passe par le même solveur d'anagrammes : texte réel et une redistribution, en latin et en italien. S'il gagne autant sur sa redistribution, le gain du Voynich s'explique par la régularité de composition de ses mots et ne dit rien d'un message.
