# Les dessins de plantes changent-ils avec le scribe ?

25 décembre 2026. Étude 172. **Aucun mot traduit, aucune plante identifiée.**

Lisa Fagin Davis distingue cinq mains dans le Voynich. Mais écrire et dessiner sont deux gestes : trois personnes ont pu écrire et deux autres dessiner. Le responsable du dépôt a proposé d’y regarder. Première question : quand l’écriture change, les dessins changent-ils aussi ?

**Réponse : oui pour les fleurs, pas démontré pour les racines.** Dans quatre cahiers de plantes (D à G), le scribe 1 alterne avec les scribes 2 et 5. Leurs feuilles n’ont pas les mêmes fleurs.

| Test caché, 32 pages | Scribe 1 | Scribes 2 et 5 | Le hasard ferait aussi bien | Réponse |
|---|---:|---:|---:|---|
| Fleur en boule, en couronne ou en écailles | 6 sur 18 | **10 sur 12** | 1,7 fois sur 100 | **retrouvé** |
| Racine à huit brins ou plus | 11 sur 20 | 10 sur 12 | 15 fois sur 100 | pas retrouvé |

C’est une piste, pas une règle de plus.

**Correction du 25 décembre 2026.** Cette différence était déjà connue, et la [première version](https://github.com/alxbouchard/voynich-research/blob/36e7b57ca6ff4c5f257369774922d451291231b5/research/2026-12-25-dessins-et-scribes/RAPPORT.md) de ce rapport ne le disait pas. [Koen Gheuens et Cary Rapaport](https://herculeaf.wordpress.com/2024/04/17/can-we-sort-plants-in-herbal-a-and-herbal-b-based-on-images-alone/) l’ont montrée en avril 2024. Ils ont examiné près de cent critères, sans compter la couleur, et gardé les plus parlants. Le plus souvent, le dessin seul suffit alors à dire si une plante est sur une page A ou sur une page B. Dans nos quatre cahiers, les pages A sont du scribe 1, les pages B des scribes 2 et 5. Notre test ne retrouve donc qu’une petite partie de leur résultat. Chez les scribes 2 et 5, nos fleurs couvrent dix de leurs onze pages à « marguerites », et onze autres pages. Nous aurions dû chercher leur travail avant.

## Comment nous avons fait

1. **Un premier regard**, sur deux pages de chacune des 16 feuilles. Il n’était pas à l’aveugle : l’écriture et les numéros se voyaient. Parmi six traits, les fleurs, les racines et la place du texte différaient.
2. **Une [règle](REGLE.md) écrite** avant de regarder les deux autres pages de chaque feuille. Elle n’a pas été publiée avant le test.
3. **Un test caché.** Les fleurs et les racines ont été découpées et mélangées. Un assistant IA neuf les a classées sans savoir ce qu’on cherchait.

## Ce que cela peut vouloir dire

Texte et dessins semblent organisés ensemble, feuille par feuille. Trois explications au moins restent possibles :

- chaque scribe dessinait ses plantes ;
- une même personne dessinait toujours pour le même scribe ;
- une seule personne dessinait tout, mais à deux moments ou d’après deux modèles.

**Le dessin ne suit pas toujours celui qui écrit** (ajouté avec la correction, d’après Gheuens et Rapaport). Dans le cahier H, le huitième, le scribe 5 écrit la variété B à côté de deux plantes du genre A, f57r et f66v. Dans le cahier F, il écrit à côté de marguerites du genre B, sur le f48. Cela gêne les deux premières explications.

Un seul cas devient moins probable : des dessins faits d’un trait, puis des feuilles données au hasard aux scribes.

**On ne peut pas compter les personnes.** Cela ne prouve pas non plus les cinq mains.

## Ce qui affaiblit ce résultat

- **Des hésitations.** Le lecteur a hésité sur 9 fleurs. Sans elles, l’écart garde le même sens (8 sur 10 contre 5 sur 11), mais le hasard ferait aussi bien 12 fois sur 100.
- **Le découpage.** L’assistant qui a découpé les images connaissait les pages et la question. Quelques bouts de lettres restaient visibles.
- **Les mêmes feuilles.** Les pages du test sont nouvelles, mais pas leurs feuilles. Ce n’est pas une confirmation indépendante.
- **Peu de feuilles.** Dix pour le scribe 1, cinq pour le 2, une seule pour le 5.
- **Une feuille de moins.** Si l’on ôte une des seize feuilles, l’écart reste du même côté. Mais neuf fois sur seize, le hasard fait alors aussi bien plus de 2,5 fois sur 100, notre limite (compté avec la correction).
- **Deux différences à la fois.** Dans ces cahiers, le scribe 1 écrit la variété de texte A, et les scribes 2 et 5 la variété B. On ne peut pas les séparer.

## Vérifier

```sh
python3 -B compte.py
```

[Méthode, en anglais](METHODS.md) · [Règle](REGLE.md) · [Premier regard](premier_regard.csv) · [Test caché](test_cache.csv)

Texte, découpage et calcul : Claude d’Anthropic. Le classement est d’une autre instance de Claude. Personne d’autre n’a relu ce travail.
