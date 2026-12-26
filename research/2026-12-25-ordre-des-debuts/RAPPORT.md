# D’une ligne à la suivante, le scribe 3 suit-il le même ordre que les scribes 1 et 2 ?

25 décembre 2026. Étude 174. **Aucun mot traduit.**

On ne lit que le premier signe de chaque ligne. Chez les scribes 1 et 2, certains débuts se suivent plus souvent dans un sens que dans l’autre. Nous avions prédit que le scribe 3 ferait pareil. Le [protocole](PROTOCOLE.md) a été publié au commit `b2240184`, avant le calcul.

**Réponse : *oui*, mais ce *oui* est fragile.**

- **La règle fixée d’avance est remplie.** Sur les 256 façons de retourner ou non les huit feuilles, 6 font aussi bien, la vraie comprise. C’est 2 sur 100. La limite était 5.
- **L’ordre du scribe 3 a une force de 0,73.** Il vaudrait 1 s’il était aussi marqué que chez les deux autres. Huit feuilles sont peu : tout ce qui va de 0,28 à 1,39 reste possible.
- **Il ne tient pas à une seule feuille.** La réponse reste *oui* quelle que soit celle qu’on ôte.
- **Un second programme** retrouve les 190 valeurs et la même réponse.

## Ce que les trois scribes partagent

Nombre de passages d’une ligne à la suivante, contre le passage inverse (transcription ZL) :

| | Scribe 1 | Scribe 2 | Scribe 3 |
|---|---:|---:|---:|
| `o` ou `d`, puis `q` | 114 contre 65 | 81 contre 49 | **37 contre 11** |
| `q`, puis `ch` ou `sh` | 42 contre 27 | 40 contre 15 | **15 contre 5** |
| `q`, puis `y` | 32 contre 12 | 27 contre 14 | 8 contre 6 |
| `y`, puis `o` ou `d` | 90 contre 57 | 41 contre 27 | 55 contre 56 |
| Tous les passages, dans le sens habituel | 57 sur 100 | 57 sur 100 | 53 sur 100 |

L’ordre commun tient donc surtout aux **lignes ouvertes par `q`** : elles viennent après une ligne en `o` ou en `d`, et avant une ligne en `ch` ou en `sh`. Passer de `y` à `o` ou à `d` ne se retrouve pas chez le scribe 3. Ce tri a été fait après coup.

**À l’intérieur des lignes, c’est l’inverse** (compté après coup). Un mot en `q` y vient plutôt *avant* un mot en `o` ou en `d`, et *après* un mot en `ch` ou en `sh`, chez les trois scribes. Chez le 3, `o` ou `d` puis `q` : 428 fois contre 523. L’ordre des débuts de ligne n’est donc pas celui des mots qui se suivent.

## Ce qui fragilise ce oui

- **Deux passages se devinaient.** Le protocole le disait : un compte public laissait deviner `o` puis `q`, et `q` puis `ch`. Sans eux, la réponse devient *indécis* (9 sur 100, pour une limite de 5).
- **Le réglage compte un peu.** Si tous les passages pèsent autant, elle devient *indécis* de justesse (6 sur 100). Avec trois autres réglages, elle reste *oui*.
- **La plus grande feuille n’a pas d’ordre.** Aux folios 108 et 111, 48 passages vont dans le sens habituel et 55 dans l’autre.

## Ce que cela dit de la fabrication

**Une onzième règle.** Comme annoncé, elle a trois preuves sur quatre : elle existe, elle est partagée par les scribes 1, 2 et 3, et elle a été prédite avant le calcul. C’est la première règle de la ligne prédite dans un protocole. Mais la deuxième et la troisième preuve viennent ici du même calcul, qui est fragile. Et la quatrième manque.

- **Remplir des lignes ne suffit pas à la produire.** Chez six scribes de Nuremberg et dans deux poèmes, une fois ôté ce qui tient à la place de la ligne, l’ordre est au moins deux fois et demie plus faible que chez chacun de nos trois scribes.
- **Recopier des mots en les retouchant ne suffit pas non plus.** Le programme de l’[étude 79](../2026-12-19-fabrication/RAPPORT.md) ne montre pas cet ordre.
- **Décaler la ligne du dessus non plus.** Nous avons essayé cette idée après coup, chez les scribes 1 et 2 : les mots ressemblent un peu à ceux de la ligne du dessus, mais autant à tous les décalages.

**Cela se passe au début des lignes** (compté après coup, chez les scribes 1 et 2 seulement). L’ordre est fort au premier mot. Au deuxième, il est encore net chez le scribe 2 et faible chez le 1. Au troisième, il a disparu. Il ne vient donc sans doute pas de ce que contient toute la ligne.

On ne sait pas pourquoi les scribes faisaient cela. Restent une habitude apprise pour varier les débuts de ligne, un geste fait à la marge, ou un contenu placé en tête, comme dans une liste. Le scribe 3 n’a pas été regardé pour le deuxième mot : il reste en réserve.

## Vérifier

```sh
python3 -B ordre.py
python3 -B recompte.py
python3 -B apres_coup.py
```

[Protocole](PROTOCOLE.md) · [Méthode, en anglais](METHODS.md) · [Résultats complets](RESULTAT.json) · [Essais et textes de comparaison](ESSAIS.json) · [Calculs ajoutés après coup](APRES_COUP.json)

Protocole, programmes, calculs et texte : Claude d’Anthropic, assistant IA. Il a écrit seul les deux programmes. Personne d’autre n’a relu ce travail.
