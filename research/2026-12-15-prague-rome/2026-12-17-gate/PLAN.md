# Comparer les traces sur les deux faces

17 décembre 2026 UTC. Les dix vues de GATE ont déjà été regardées. Ce diagnostic a été défini après observation et avant la mesure numérique. Il n’y a ni réserve indépendante ni préenregistrement externe.

**Question.** Les traces pâles à l’intérieur de la zone de l’adresse sur le 354r suivent-elles les traits du 354v par transparence ? Même contrôle secondaire pour le corps de lettre vu sur le 127v. On peut tester une correspondance spatiale. Ces fichiers ne permettent ni de prouver une absence totale d’encre, ni de localiser une feuille détachée.

**Comparaisons.** Utiliser la paire 142v–142r du manuscrit 568 comme témoin positif. Le dessin de la monnaie se distingue sur son revers. Pour chaque face pâle, comparer en parallèle la face correspondante réfléchie horizontalement, cette même face à l’endroit et le 353r de Baresch réfléchi, qui contient un autre texte. Ne pas ajuster la taille. Centrer les largeurs en cas d’écart, conserver l’origine verticale. Le 353r sert de témoin de document différent, sans prétendre représenter tous les faux positifs possibles.

**Mesure.** Origine en haut à gauche des JPEG extraits du PDF. Rectangles demi-ouverts en pixels. Moyenne des trois canaux et de blocs de 4 × 4 pixels. Soustraire la luminosité locale moyenne sur 15 × 15 blocs. Sur la zone du haut, maximiser la corrélation de Pearson entre la face pâle et la face comparée, en autorisant des translations entières de −20 à +20 blocs sur chaque axe pour chacune des trois configurations. Appliquer le même décalage à la zone du bas sans le réajuster. Aucune correction de rotation, de perspective ou de contraste par zone.

| Face pâle | x | y haut | y bas |
|---|---|---|---|
| 568, 142v | 340–1280 | 944–1108 | 1160–1340 |
| 557, 354r | 352–1040 | 1116–1248 | 1280–1412 |
| 557, 127v | 208–1080 | 136–424 | 516–860 |

**Règle.** Si, sur la zone du bas du témoin positif, la bonne face réfléchie n’obtient pas une corrélation strictement positive et supérieure à celles des deux concurrentes, ne rien conclure numériquement sur le 557. Appliquer ensuite la même condition séparément à chaque paire du 557. En cas d’échec, s’abstenir pour la paire concernée. Publier tous les scores et déplacements. Un écart favorable reste un indice descriptif de transparence à cet endroit. Avec un seul témoin positif et des zones choisies à vue, il n’autorise ni estimation d’un taux d’erreur ni conclusion sur tous les autres traits du feuillet.
