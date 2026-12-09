# D'où viennent les formes uniques ?

30 décembre 2026. **Aucun déchiffrement. Aucune traduction.**

**Résultat.** Le premier geste essayé, inventer parfois un mot neuf, ne ferme pas l'écart : la part de formes uniques passe de 0,55 à 0,57 sur les pages A, pour 0,69 dans le manuscrit, et la vérification sur les pages B échoue (10 écarts sur 13). L'étude donne en revanche un diagnostic précis. Le manuscrit oppose un petit noyau de mots très fréquents à un grand nombre de mots écrits une seule fois ; le procédé fabrique à la place trop de mots de fréquence moyenne. Un second changement, ne plus recopier les variantes, est retenu : il porte la part de formes uniques à 0,64–0,65 dans les deux groupes de pages, sans fermer l'écart ni réduire le nombre total d'écarts. Un troisième, un noyau de mots favoris, rétablit la concentration du texte sur quelques mots mais n'est pas retenu : il ajoute un écart sur les pages B.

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

## Version 6 : les variantes ne sont pas recopiées

Ajout du 31 décembre. Code et addendum commités avant la mise au point (commit `5f7d1a5`), réglages avant les évaluations (commit `f25d760`).

**Résultat.** Le changement est retenu : la part de formes uniques monte à 0,64 sur les pages A et 0,65 sur les pages B, pour 0,69 et 0,68 dans le manuscrit. C'est le premier geste qui réduit nettement cet écart, et il le réduit autant sur les pages B, non retouchées, que sur les pages A. Mais il ne le ferme pas tout à fait, il dérègle d'autres mesures, et le nombre total d'écarts ne baisse pas : 9 sur 13 pour A, 10 pour B.

**Ce qui a changé.** Seuls les mots recopiés tels quels peuvent servir de modèles. Un mot retouché, inventé, marqué, accordé ou coupé n'est plus recopié ailleurs sur la page.

| 30 tirages | Manuscrit A | Version 5 | Version 6 | Manuscrit B | Version 5, sans retouche | Version 6, sans retouche |
|---|---:|---:|---:|---:|---:|---:|
| Part de formes uniques | 0,688 | 0,563 – 0,583 | **0,620 – 0,656** | 0,678 | 0,546 – 0,577 | **0,631 – 0,655** |
| Formes différentes par mot | 0,286 | 0,233 – 0,246 | **0,285 – 0,302** ✓ | 0,207 | 0,172 – 0,180 | 0,221 – 0,234 |
| Mots existant dans la section | 0,76 | 0,774 – 0,789 | **0,748 – 0,773** ✓ | 0,827 | 0,801 – 0,815 | 0,779 – 0,794 |
| Formes existant dans la section | 0,393 | 0,339 – 0,356 | 0,326 – 0,356 | 0,399 | 0,297 – 0,315 | 0,290 – 0,311 |
| Ressemblance entre voisins | 0,018 | 0,016 – 0,022 ✓ | 0,024 – 0,032 | 0,012 | 0,014 – 0,020 | 0,023 – 0,029 |
| Écarts sur 13 | | 9 | 9 | | 10 | 10 |

✓ : la valeur du manuscrit est dans l'étendue des 30 tirages.

- **Gagné sur A :** les formes uniques s'approchent, les formes différentes par mot et les mots existants rentrent dans le bruit.
- **Perdu :** la ressemblance entre voisins devient trop forte, dans les deux groupes. La mise au point a porté à 27 % la part des mots écrits comme variante du voisin.
- **Inchangé :** les formes existantes, toujours trop basses, surtout pour B (0,30 pour 0,40).
- **Sur B,** les formes différentes par mot dépassent maintenant le manuscrit (0,23 pour 0,21) : les réglages de A donnent trop de formes pour B.

La règle fixée demandait une réduction de l'écart sur les formes uniques pour A et pour B, sans plus d'écarts sur B que la version 5 non retouchée. Elle est remplie. [Pages A](../2026-12-19-fabrication/EVALUATION6_A.json) · [pages B](../2026-12-19-fabrication/EVALUATION6_B_sans_retouche.json)

**Le diagnostic, refait sur cinq tirages par groupe.** Part des mots selon le nombre de fois où leur forme apparaît :

| Forme vue… | Manuscrit A | Version 6, A | Manuscrit B | Version 6, B |
|---|---:|---:|---:|---:|
| 1 fois | 19,6 % | **18,9 %** | 14,0 % | **14,7 %** |
| 6 à 20 fois | 18,5 % | 32,6 % | 14,3 % | 23,3 % |
| plus de 20 fois | 44,5 % | 29,8 % | 59,3 % | 48,0 % |

Les mots écrits une seule fois ont maintenant la bonne part. La classe moyenne reste trop nombreuse, et le noyau de mots très fréquents trop maigre. Ne plus recopier les variantes règle donc la moitié du diagnostic : le nuage de formes jetables, pas le noyau. [Détail](SPECTRE_version6.json)

## Version 7 : un noyau de mots favoris

Ajout du 1er janvier. Code et addendum commités avant la mise au point (commit `5829c45`), réglages avant les évaluations (commit `0b57cbf`).

**Résultat.** Le noyau fait ce qu'on lui demandait : la part du texte tenue par les formes très fréquentes se rapproche du manuscrit dans les deux groupes de pages. Sur les pages A, le procédé descend à 8 écarts sur 13. Mais sur les pages B, non retouchées, il monte à 11. La règle fixée d'avance n'est pas remplie : **le changement n'est pas retenu tel quel.**

**Ce qui a changé.** Une fois sur cinq (20,5 % après mise au point), le scribe écrit tel quel l'un de ses 50 mots favoris. Tous les autres réglages de la version 6 sont restés bloqués, sauf la part de variantes du mot voisin.

| Part des mots dont la forme apparaît… | Manuscrit A | Version 6 | Version 7 | Manuscrit B | Version 6 | Version 7 |
|---|---:|---:|---:|---:|---:|---:|
| 1 fois | 19,6 % | 18,9 % | 15,8 % | 14,0 % | 14,7 % | 12,1 % |
| 6 à 20 fois | 18,5 % | 32,6 % | 24,7 % | 14,3 % | 23,3 % | 21,6 % |
| plus de 20 fois | 44,5 % | 29,8 % | **42,0 %** | 59,3 % | 48,0 % | **53,8 %** |

Cinq tirages par groupe. Le noyau est presque rétabli pour A. La classe moyenne diminue sans atteindre sa valeur, et les mots écrits une seule fois reculent un peu. [Détail](SPECTRE_version7.json)

| 30 tirages | Pages A, version 6 | Pages A, version 7 | Pages B sans retouche, version 6 | Pages B sans retouche, version 7 |
|---|---:|---:|---:|---:|
| Écarts sur 13 | 9 | **8** | 10 | **11** |

- **Pages A :** la répétition immédiate, la ressemblance entre voisins, le début de ligne, l'alignement vertical et le sens dans l'ordre des mots sont dans le bruit. Les formes existantes y sont presque (0,37 – 0,39 pour 0,39). Restent le vocabulaire (formes uniques 0,62 – 0,65 pour 0,69), la longueur des mots, devenue trop courte (4,59 pour 4,79), et la fin de ligne.
- **Pages B :** les mots existants entrent dans le bruit, mais la longueur des mots chute (4,88 pour 5,09), l'alignement vertical et les suites répétées deviennent trop faibles, le début de ligne trop fort.
- **La longueur des mots** est le prix du noyau : les mots favoris sont courts, et en écrire un sur cinq raccourcit tout le texte.

[Pages A](../2026-12-19-fabrication/EVALUATION7_A.json) · [pages B](../2026-12-19-fabrication/EVALUATION7_B_sans_retouche.json)

## Bilan des versions mises au point sur A

| Version | Changement | Écarts A | Écarts B, sans retouche | Retenu ? |
|---|---|---:|---:|---|
| 5 | Inventer parfois un mot neuf | 9 | 10 | non |
| 6 | Ne pas recopier les variantes | 9 | 10 | oui : formes uniques rapprochées dans les deux groupes |
| 7 | Noyau de 50 mots favoris | 8 | 11 | non : plus d'écarts sur B |

Chaque geste corrige ce qu'il vise et dérègle autre chose. Les réglages trouvés sur A ne se transportent pas à B : le compte d'écarts sur B ne descend jamais sous 10 sans retouche.

## Ce que cela dit, et ne dit pas

- L'écart de vocabulaire ne vient pas d'un manque d'invention : inventer davantage ne le ferme pas.
- Il vient de la forme de la répartition : un noyau très répété, un nuage de formes jetables, peu de choses entre les deux. C'est le profil qu'on trouve dans les langues, et aussi dans tout procédé où seuls quelques mots servent de modèles.
- Ce diagnostic a été fait après coup, sur un seul tirage par groupe de pages.
- Un procédé de copie où chaque mot écrit devient un modèle possible ne produit pas le vocabulaire du Voynich. Réserver le rôle de modèle aux mots habituels corrige la part de formes uniques, pas la concentration du texte sur quelques mots très fréquents.

## Suite possible

Deux points précis restent : le noyau raccourcit les mots, et les réglages de A ne valent pas pour B. Avant d'ajouter un geste de plus, il serait plus utile de faire relire l'ensemble : sept versions ont été essayées par la même personne, avec une batterie de mesures qu'elle a elle-même choisie.

## Reproduction

```sh
python3 uniques.py ETAPE1_A.json A
cd ../2026-12-19-fabrication
SECTION=A GRAINE0=801 python3 fabriquer4.py evaluer REGLAGES5_A.json EVALUATION5_A.json
SECTION=B GRAINE0=901 python3 fabriquer4.py evaluer REGLAGES5_A.json EVALUATION5_B_sans_retouche.json
SECTION=A GRAINE0=1001 python3 fabriquer4.py evaluer REGLAGES6_A.json EVALUATION6_A.json
SECTION=B GRAINE0=1101 python3 fabriquer4.py evaluer REGLAGES6_A.json EVALUATION6_B_sans_retouche.json
SECTION=A GRAINE0=1201 python3 fabriquer4.py evaluer REGLAGES7_A.json EVALUATION7_A.json
SECTION=B GRAINE0=1301 python3 fabriquer4.py evaluer REGLAGES7_A.json EVALUATION7_B_sans_retouche.json
```
