# Protocole — listes et nombres

18 décembre 2026. Rédigé et commité avant le calcul.

## Question

Le 16 décembre, la répétition immédiate des mots a écarté l'idée d'un texte suivi noté mot pour mot. Une sortie restait : le Voynich ne serait pas de la prose mais des **listes** ou des **nombres**, écrits dans une notation propre. Les mots à structure rigide feraient penser à des chiffres romains.

Cette idée recouvre quatre contenus différents, qui ne prédisent pas la même chose. Toutes les mesures ci-dessous ne dépendent que de l'identité des mots et de leur place ; aucune ne suppose une valeur pour un signe.

| Contenu supposé | Ce qu'il prédit | Mesure |
|---|---|---|
| **Énumération** (1, 2, 3… en tête de ligne, comme un calendrier) | le mot qui commence une ligne annonce celui qui commence la suivante | chaînes de débuts de ligne |
| **Table en colonnes** | un mot ressemble à celui qui est juste au-dessus | alignement vertical |
| **Liste à formules** (recettes, litanies) | les mêmes suites de trois mots reviennent | suites répétées |
| **Quantités sans ordre** | rien de plus que des tirages au hasard | non testable : indiscernable d'un texte sans message |

## Mesures

- **Chaînes de débuts de ligne.** Parmi les paires formées par le premier mot d'une ligne et le premier mot de la ligne suivante, part de celles dont le couple ordonné apparaît au moins deux fois dans le texte. Comparée à 500 mélanges de l'ordre des lignes dans chaque page.
- **Alignement vertical.** Pour les cinq premières places de la ligne : nombre de fois où le mot est identique à celui de même rang dans la ligne suivante, divisé par le nombre attendu si les mots de la page étaient placés au hasard (500 mélanges).
- **Suites répétées.** Part des mots pris dans une suite de trois mots qui apparaît au moins deux fois, divisée par la même part après mélange des mots dans chaque page (200 mélanges).

## Repères

- **Table fabriquée** : un calendrier de quatre ans, une ligne par jour (quantième, mois, position du soleil en degrés et minutes, âge de la lune), en chiffres romains. Elle montre ce qu'une vraie table produit sur ces mesures. Elle est construite, pas tirée d'un manuscrit.
- **Liste réelle** : Caton, *De agri cultura* (recettes, inventaires, quantités), et Columelle 12.
- **Prose** : Pline 16.
- **Sans message** : le générateur de Timm et Schinner.

Le Voynich : pages A et B, transcription ZL puis IT, lignes réelles.

## Règle

Pour chacun des trois contenus testables, l'idée est **soutenue** si le Voynich dépasse le hasard d'un rapport d'au moins 2 avec une probabilité inférieure à 0,01, pour A et B dans les deux transcriptions, et si ce rapport atteint au moins la moitié de celui du repère correspondant. Sinon elle est **écartée**.

## Limites connues avant calcul

- La table est fabriquée ; une vraie table médiévale peut être moins régulière.
- Les lignes du Voynich sont celles de la transcription ; dans les pages illustrées, elles contournent les dessins.
- Le quatrième contenu ne peut pas être testé.
