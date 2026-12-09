# D'où viennent les formes uniques ?

30 décembre 2026. **Aucun déchiffrement. Aucune traduction.**

**Résultat.** Le geste essayé, inventer parfois un mot neuf, ne ferme pas l'écart : la part de formes uniques passe de 0,55 à 0,57 sur les pages A, pour 0,69 dans le manuscrit, et la vérification sur les pages B échoue (10 écarts sur 13). L'étude donne en revanche un diagnostic précis. Le manuscrit oppose un petit noyau de mots très fréquents à un grand nombre de mots écrits une seule fois ; le procédé fabrique à la place trop de mots de fréquence moyenne.

Tout a été mis au point sur les pages A ; les pages B n'ont été regardées qu'une fois, à la fin, sans retouche. [Protocole](PROTOCOLE.md) commité avant le calcul (commit `d538ee1`), addendum et geste avant la mise au point (commit `468a339`), réglages avant les évaluations (commit `b891af6`).

## Étape 1 : à quoi ressemblent les formes uniques des pages A

Chaque forme écrite une seule fois est classée : **soudure** si elle se coupe en deux formes qui existent ailleurs, **voisine** si elle est à un signe d'écart d'une forme vue au moins deux fois.

| Formes uniques | Soudure | Voisine | Ni l'une ni l'autre |
|---|---:|---:|---:|
| Manuscrit, pages A (2 199 formes) | 71 % | 70 % | 13,5 % |
| Formes tirées au hasard de l'enchaînement des signes | 65 % | 60 % | 19 % |
| Texte fabriqué, version 4 (1 404 formes) | 90 % | 77 % | 4 % |

- Les formes uniques du manuscrit ne sont guère plus proches du vocabulaire existant que des formes tirées au hasard selon l'enchaînement habituel des signes.
- Celles du texte fabriqué en sont beaucoup trop proches : le procédé dérive ses mots rares de mots déjà écrits, le manuscrit beaucoup moins.

| Place dans la ligne | Part de mots à forme unique, manuscrit | Texte fabriqué |
|---|---:|---:|
| Début | 29 % | 29 % |
| Milieu | 16 % | 8,5 % |
| Fin | 29 % | 17 % |

Le procédé met assez de formes uniques en début de ligne, deux fois trop peu ailleurs. Dans le manuscrit, les formes uniques sont aussi plus longues que les formes fréquentes : 5,3 signes contre 3,6.

## Étape 2 : le geste du mot neuf

Avec une certaine probabilité, le scribe n'utilise pas de mot source et écrit un mot neuf, signe après signe, selon son enchaînement habituel. La « soudure » envisagée au départ n'a pas été retenue, puisque le texte fabriqué en a déjà trop. Mise au point : 60 essais sur les pages A, qui retiennent 4,8 % de mots neufs.

| Pages A, 30 tirages | Manuscrit | Version 4 réglée sur A | Version 5 |
|---|---:|---:|---:|
| Part de formes uniques | 0,688 | 0,534 – 0,568 | 0,563 – 0,583 |
| Formes différentes par mot | 0,286 | 0,215 – 0,229 | 0,233 – 0,246 |
| Formes existant dans la section | 0,393 | 0,333 – 0,354 | 0,339 – 0,356 |
| Écarts sur 13 | | 9 | 9 |

Le geste va dans le bon sens, mais de très peu. La recherche n'a pas voulu de plus de 5 % de mots neufs : au-delà, les formes fabriquées n'existent plus assez dans le manuscrit.

## Étape 3 : vérification sur les pages B, sans retouche

| Pages B, 30 tirages | Manuscrit | Version 5, réglages de A |
|---|---:|---:|
| Part de formes uniques | 0,678 | 0,546 – 0,577 |
| Formes différentes par mot | 0,207 | 0,172 – 0,180 |
| Formes existant dans la section | 0,399 | 0,297 – 0,315 |
| Écarts sur 13 | | 10 |

La règle fixée demandait que le geste réduise l'écart sur les formes uniques pour A et pour B sans augmenter le nombre d'écarts sur B. Il ne la remplit pas : **le geste n'est pas retenu.** [Pages A](../2026-12-19-fabrication/EVALUATION5_A.json) · [pages B](../2026-12-19-fabrication/EVALUATION5_B_sans_retouche.json)

## Diagnostic : trop de mots de fréquence moyenne

Mesure ajoutée après les évaluations, hors protocole. Part des mots du texte selon le nombre de fois où leur forme apparaît.

| Forme vue… | Manuscrit A | Fabriqué A | Manuscrit B | Fabriqué B |
|---|---:|---:|---:|---:|
| 1 fois | 19,6 % | 13,7 % | 14,0 % | 9,8 % |
| 2 fois | 7,0 % | 7,7 % | 4,6 % | 5,4 % |
| 3 à 5 fois | 10,4 % | 10,6 % | 7,8 % | 8,1 % |
| 6 à 20 fois | 18,5 % | **31,6 %** | 14,3 % | 16,9 % |
| plus de 20 fois | 44,5 % | 36,3 % | 59,3 % | 59,8 % |

Dans les pages A du manuscrit, près de la moitié du texte tient en moins d'une centaine de formes très fréquentes, et un mot sur cinq est une forme vue une seule fois. Le texte fabriqué a une classe moyenne trop nombreuse : un tiers de ses mots ont une forme vue 6 à 20 fois, contre moins d'un cinquième dans le manuscrit. Cela se comprend : dans le procédé, une variante une fois écrite peut être recopiée à son tour, et devient un mot de fréquence moyenne. Dans le manuscrit, les variantes restent sans lendemain. [Détail](SPECTRE.json)

## Ce que cela dit, et ne dit pas

- L'écart de vocabulaire ne vient pas d'un manque d'invention : inventer davantage ne le ferme pas.
- Il vient de la forme de la répartition : un noyau très répété, un nuage de formes jetables, peu de choses entre les deux. C'est le profil qu'on trouve dans les langues, et aussi dans tout procédé où seuls quelques mots servent de modèles.
- Ce diagnostic a été fait après coup, sur un seul tirage par groupe de pages.
- Cinq versions du procédé, mises au point sur l'un ou l'autre groupe, laissent le même écart. Un procédé de copie où chaque mot écrit devient un modèle possible ne produit pas le vocabulaire du Voynich.

## Suite possible

Un seul changement découle du diagnostic : les variantes ne sont pas recopiées. Le scribe ne prendrait pour modèles que ses mots habituels, et chaque variante resterait unique. À essayer avec la même discipline : mise au point sur A, une seule vérification sur B.

## Reproduction

```sh
python3 uniques.py ETAPE1_A.json A
cd ../2026-12-19-fabrication
SECTION=A GRAINE0=801 python3 fabriquer4.py evaluer REGLAGES5_A.json EVALUATION5_A.json
SECTION=B GRAINE0=901 python3 fabriquer4.py evaluer REGLAGES5_A.json EVALUATION5_B_sans_retouche.json
```
