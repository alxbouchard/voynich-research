# Comment les mots rares du Voynich sont-ils formés ?

21 décembre 2026. **Aucun déchiffrement. Aucune traduction.**

**Résultat.** La règle qui prédit le mieux les formes nouvelles est la plus simple : chaque signe dépend des deux précédents. Elle bat la grille en douze cases, le collage d'un début et d'une fin, et la retouche d'un mot connu, dans les pages A comme B et dans les deux transcriptions. Les formes nouvelles du Voynich sont aussi bien plus prévisibles que celles d'un texte latin : environ 18,5 bits contre 26.

Le [protocole](PROTOCOLE.md) a été commité avant le calcul (commit `aa75d08`).

## Dispositif

Les pages d'une section sont séparées en deux moitiés, une page sur deux. Chaque règle est apprise sur les formes de la première moitié. On regarde ensuite les formes de la seconde moitié qui n'apparaissent pas dans la première : 1735 formes nouvelles pour les pages B, 1143 pour les pages A.

- **Surprise** : bits attribués en moyenne à une forme nouvelle. Plus c'est bas, mieux la règle prédit.
- **Justesse** : parmi les formes inédites que la règle fabrique, part qui existe vraiment dans la seconde moitié.
- **Part de nouveauté** : part des formes fabriquées qui sont inédites.

## Pages B, transcription ZL

| Règle | Surprise (bits) | Justesse | Part de nouveauté |
|---|---:|---:|---:|
| Enchaînement, mémoire 1 | 18,87 | 6,5 % | 47 % |
| **Enchaînement, mémoire 2** | 18,75 | 8,8 % | 47 % |
| Enchaînement, mémoire 3 | 20,25 | 9,6 % | 37 % |
| Grille en douze cases | 22,41 | 2,4 % | 87 % |
| Début + fin | 19,73 | 7,6 % | 70 % |
| Une retouche | 19,97 | 1,6 % | 95 % |

## Pages A, transcription ZL

| Règle | Surprise (bits) | Justesse | Part de nouveauté |
|---|---:|---:|---:|
| Enchaînement, mémoire 1 | 18,56 | 7,5 % | 50 % |
| **Enchaînement, mémoire 2** | 18,63 | 9,9 % | 48 % |
| Enchaînement, mémoire 3 | 20,48 | 9,6 % | 36 % |
| Grille en douze cases | 21,96 | 4,0 % | 84 % |
| Début + fin | 19,55 | 7,8 % | 70 % |
| Une retouche | 19,87 | 1,5 % | 95 % |

La transcription IT donne le même classement ([détail](RESULTATS.json)).

## Repère : latin de Pline, lettres simples

| Règle | Surprise (bits) | Justesse | Part de nouveauté |
|---|---:|---:|---:|
| Enchaînement, mémoire 1 | 29,05 | 1,2 % | 92 % |
| **Enchaînement, mémoire 2** | 26,54 | 1,0 % | 94 % |
| Enchaînement, mémoire 3 | 26,03 | 1,4 % | 84 % |
| Début + fin | 29,86 | 1,1 % | 94 % |
| Une retouche | 32,20 | 0,3 % | 99 % |

## Lecture

- **L'enchaînement de signes gagne sur les deux mesures.** Avec une mémoire de deux signes, une forme inédite sur dix existe réellement dans l'autre moitié du manuscrit. C'est deux à quatre fois mieux que la grille et six fois mieux que la retouche d'un signe.
- **La grille en douze cases est la moins bonne en surprise.** Elle décrit l'ordre des signes, mais des cases remplies indépendamment produisent surtout des combinaisons que le manuscrit n'emploie pas.
- **La retouche d'un signe** atteint 77 à 82 % des formes nouvelles, mais elle se disperse : presque tout ce qu'elle fabrique est inédit, et 1,5 % seulement existe.
- **Allonger la mémoire à trois signes** n'aide pas : la surprise remonte, faute de données.
- **Le Voynich est bien plus régulier que le latin.** En latin, aucune règle ne dépasse 1,4 % de justesse, et une forme nouvelle coûte 26 à 32 bits. Les mots latins nouveaux portent de l'information que les mots connus ne laissent pas deviner. Ceux du Voynich beaucoup moins.

## Ce que cela dit, et ne dit pas

- Les mots rares du Voynich se comportent comme les produits d'une habitude d'enchaînement des signes, pas comme des retouches ponctuelles de mots connus ni comme des cases remplies une à une.
- C'est un classement entre six règles. Une règle non essayée peut faire mieux.
- La justesse est sous-estimée pour toutes les règles : une forme bien formée mais absente de la seconde moitié compte comme fausse.
- Cette régularité s'accorde avec un texte fabriqué, mais elle ne le prouve pas : une notation très contrainte donnerait le même tableau.

## Usage

Cette règle sert de base à la troisième version du procédé de fabrication : voir [l'étude du 19 décembre](../2026-12-19-fabrication/RAPPORT.md).

## Reproduction

```sh
python3 formation.py RESULTATS.json
```

Environ une minute.
