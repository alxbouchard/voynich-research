# Le Voynich peut-il être un texte suivi noté mot pour mot ?

16 décembre 2026. **Aucun déchiffrement. Aucune traduction.**

**Résultat.** Non. Dans 47 vrais textes latins et italiens, un mot n'est presque jamais suivi du même mot : entre 0 et 0,24 fois ce que donnerait le hasard, 0,02 en médiane. Dans le Voynich, c'est 1,04 à 1,24 fois le hasard, pour les pages A comme B et dans les deux transcriptions. Aucun remplacement mot pour mot ne peut changer ce chiffre. L'idée d'un répertoire appliqué à un texte suivi est écartée.

Le [protocole](PROTOCOLE.md) a été commité avant le calcul (commit `4b381e1`).

## Pourquoi ce test

Les études du 8 au 15 décembre ont écarté les chiffres où un signe ou un morceau de mot vaut une lettre. Il restait l'idée d'un **répertoire** : chaque mot du Voynich remplacerait un mot d'un texte clair. Aucun solveur ne peut l'attaquer. Mais un tel système conserve tout ce qui ne dépend que de l'identité des mots et de leur ordre, et cela se mesure sans rien déchiffrer.

## Mesure

Nombre de fois où un mot est identique au suivant dans la même page, divisé par le nombre attendu si les mots de la page étaient dans un ordre quelconque. Le nombre attendu est calculé exactement. Un rapport de 1 signifie « comme au hasard » ; les langues sont très en dessous, parce qu'elles évitent de répéter un mot aussitôt.

## Résultats

| Texte (environ 9 000 mots) | Répétitions observées | Attendues par hasard | Rapport |
|---|---:|---:|---:|
| 47 textes latins et italiens, minimum | — | — | 0,00 |
| 47 textes latins et italiens, médiane | — | — | 0,02 |
| 47 textes latins et italiens, **maximum** (Salluste) | — | — | **0,24** |
| Générateur de Timm et Schinner (sans message) | 88 | 98,9 | 0,89 |
| **Voynich A**, ZL | 81 | 77,8 | **1,04** |
| **Voynich B**, ZL | 91 | 79,5 | **1,15** |
| **Voynich A**, IT | 90 | 78,3 | **1,15** |
| **Voynich B**, IT | 92 | 79,1 | **1,16** |

Sur le texte entier, le rapport est de 1,07 (A) et 1,22 (B) pour ZL. Le panel couvre la prose technique (Pline, Columelle, Caton, Varron, Vitruve), l'encyclopédie d'Isidore, l'histoire, la philosophie, les vers de Dante et de l'Arioste, et des romans. [Détail par texte](RESULTATS.json)

La règle fixée déclarait l'idée écartée si le Voynich dépassait le maximum du panel pour A et B dans les deux transcriptions. Il le dépasse quatre à cinq fois.

Un répertoire où plusieurs mots codés valent le même mot clair ne ferait que baisser le rapport. Il ne peut donc pas expliquer un rapport de 1.

Aux distances 2 et 3, la mesure ne sépare rien : certains vrais textes y dépassent largement 1 (tournures du type « et… et… »), et le Voynich aussi.

## Ce que cela dit, et ne dit pas

- Le Voynich n'est pas un texte suivi, en latin ou en italien, dont chaque mot aurait été remplacé par un autre.
- Sur cette mesure, il se comporte comme le texte du générateur sans message.
- Le panel ne contient ni liste pure, ni table de nombres, ni litanie. Un contenu de ce genre pourrait répéter davantage.
- Seuls le latin et l'italien sont représentés.
- Un répertoire qui changerait aussi l'ordre des mots n'est pas couvert.

## Où en est la question du déchiffrement

| Idée | Verdict | Étude |
|---|---|---|
| Un mot = une ou deux lettres | écartée (B, latin) | 8 décembre |
| Un signe composé = une lettre | écartée | 13 décembre |
| Idem avec signes nuls ou abréviations | écartée | 14 décembre |
| Idem avec mots à l'envers, signes déplacés, anagrammes | écartée | 15 décembre |
| Un mot = un mot d'un texte suivi | écartée | cette étude |
| Liste, table de nombres ou notation propre | non testable par ces moyens | — |
| Texte fabriqué sans message | compatible avec toutes les mesures | — |

Aucune méthode de ce dépôt ne fournit de lecture, et les résultats réunis rendent improbable qu'un texte latin ou italien suivi se cache derrière ces pages. Ils ne prouvent pas l'absence de tout contenu.

## Reproduction

Python 3, textes latins et italiens téléchargés comme dans les études précédentes, puis depuis ce dossier :

```sh
python3 repetition.py "$T" RESULTATS.json
```

Quelques secondes.
