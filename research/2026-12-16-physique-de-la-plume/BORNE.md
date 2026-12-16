# Quand la quantité d’encre peut-elle imposer un apport ?

Complément de raisonnement décidé après le calcul sur la vitesse. On cherche une condition **suffisante**. Une recharge peut être réelle même si cette condition échoue.

## 1. Quel contre-exemple ferait abandonner la borne ?

Un trajet respectant les limites de capacité et de consommation, alimenté par une seule charge initiale sans autre apport, pour lequel la borne exige pourtant une recharge. Ne rien conclure non plus si l’encre a pu provenir d’un autre outil, si l’ordre des traits est incertain ou si l’on a compté un même dépôt deux fois.

## 2. Quand faut-il préférer un apport à une simple pause ?

Soit un tracé ordonné sans source extérieure autre que les recharges de la plume. L’encre sur l’extérieur de la pointe et celle utilisable dans le bec comptent toutes deux dans la capacité. Tout apport net à un arrêt est au plus égal à cette capacité. Le volume encore dans la plume et les pertes éventuelles sont positifs ou nuls. On compte le volume à l’instant du dépôt pour une encre de composition fixée. En cas d’évaporation, préférer une masse de matière conservée et comptée dans la même unité partout.

Pour une capacité majorée par **C** et un dépôt minoré par **M**, avec **n** apports en cours de trajet, on a nécessairement

`M ≤ (n + 1) C`, donc `n ≥ max(0, plafond(M/C) − 1)`.

Si M = C, aucune recharge n’est imposée. Si M > C, une pause sans ajout ne suffit pas. Ce constat ne localise généralement pas le geste et ne précise pas son motif.

Si l’on sait **séparément** qu’il y a exactement un apport, le dépôt avant cet apport et celui après doivent chacun tenir dans une charge. Pour 40 unités de dépôt uniforme et une capacité de 30, le geste peut se situer n’importe où entre la 10ᵉ et la 30ᵉ unité du trajet. Cette localisation se mesure en encre cumulée. Elle se convertit en millimètres seulement si le dépôt est uniforme et connu. Sans l’hypothèse d’un seul apport, plusieurs petits ajouts en dehors de cette zone peuvent suffire.

## 3. Comment contrôler le raisonnement ?

Avant le contrôle numérique, prendre les deux traits pleins de 20 mm du modèle à débit régulier (charge nominale de 30 ou de 60 mm). Réduire le dépôt total et augmenter la capacité du même pourcentage de leur valeur centrale. Les valeurs de 10 % et 20 % illustrent la sensibilité. Vérifier aussi l’égalité, la charge épuisée, plusieurs recharges et les positions possibles par énumération de petites suites entières, y compris des remplissages partiels. Une erreur de mesure n’est pas une probabilité.

Les mesures historiques nécessaires manquent. Le gris d’un pixel n’est ni un volume ni une masse. Cette borne ne donne donc **aucun décompte sur le Voynich**. L’étude 161 et le pilote actuel ne mesurent ni M ni C.
