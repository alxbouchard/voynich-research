# Feuilles volantes, ou cahier déjà assemblé ?

26 décembre 2026. [Protocole publié avant l’épreuve](PROTOCOLE.md) · [Méthode, en anglais](METHODS.md) · [Résultats](RESULTAT.json) · [Essais](ESSAIS.json) · [Calculs ajoutés après coup](APRES_COUP.json)

**Feuille par feuille : c’est la réponse de l’épreuve.** Les deux moitiés d’une feuille pliée se ressemblent presque autant que le recto et le verso d’un même feuillet, et plus que deux feuillets voisins dans le livre. Un cahier déjà assemblé, écrit dans l’ordre, ferait l’inverse.

**Elle vient surtout du scribe 1.** Pris seuls, les scribes 2 et 3 restent *indécis*.

**Un indice trouvé après coup va dans le même sens chez les trois.** Un feuillet ressemble autant à son voisin qu’à l’autre moitié de la feuille de ce voisin. Le travail aurait donc avancé feuille après feuille, pas feuillet après feuillet.

La [proposition 41](https://github.com/alxbouchard/voynich-research/pull/41) l’avait déjà entrevu, sur les mêmes pages. Cette étude le vérifie avec une règle publiée d’avance.

## La balance

Voici le premier cahier. Quatre feuilles pliées y sont glissées l’une dans l’autre.

```text
feuille A   1 ─────────── 8
feuille B     2 ─────── 7
feuille C       3 ─── 6
feuille D         4─5
```

Une feuille pliée donne deux feuillets, soit quatre pages. Le feuillet 2 a donc deux sortes de compagnons : le 7, sur la même feuille, et ses voisins, le 1 et le 3. Auxquels ressemble-t-il le plus ? Nous avons pesé 48 feuillets, sur 24 feuilles.

| Ressemblance en plus, par rapport aux autres feuilles | Les trois scribes | Scribe 1 seul |
|---|---:|---:|
| Recto et verso d’un feuillet | 10 % | 14 % |
| Les deux moitiés d’une feuille | 9 % | 14 % |
| Deux feuillets voisins | 4 % | 6 % |
| **Réponse** | **feuille par feuille** | **feuille par feuille** |

Ces nombres viennent de la transcription ZL. L’autre, IT, donne les mêmes réponses. **La ressemblance passe le pli presque entière** : 89 %, entre 72 et 106 %.

| Scribe | Pages | Feuillets | Autre moitié | Voisins | Réponse |
|---|---|---:|---:|---:|---|
| 1 | plantes | 24 | 14 % | 6 % | *feuille par feuille* |
| 2 | plantes et bains | 12 | 3 % | 3 % | *indécis* |
| 3 | étoiles | 12 | 6 % | 2 % | *indécis* |

La lecture plus stricte reste *indécise*. La page du même côté de la feuille a 8 à 9 % de ressemblance en plus. Celle qui lui fait face dans le livre en a 5 à 6 %.

## Ce que donneraient d’autres façons de faire

| | Les deux moitiés | Les voisins | Recto et verso |
|---|---:|---:|---:|
| **Le manuscrit** | **9 %** | **4 %** | **10 %** |
| Feuille par feuille, dans l’ordre du livre | 8 % | 5 % | 10 % |
| Feuille par feuille, dans un ordre quelconque | 8 à 11 % | 0 % | 10 à 11 % |
| Cahier assemblé, feuilles mélangées ensuite ou non | 0 à 3 % | 7 à 8 % | 9 à 11 % |
| Cahiers assemblés, défaits, puis dispersés | 3 à 5 % | 0 à 1 % | 10 % |
| Un style par cahier | 6 % | 7 % | 6 % |
| Feuillet par feuillet | 0 % | 0 % | 11 % |

Ce sont des moyennes de livres simulés. La façon la plus proche du manuscrit est la première.

## L’indice trouvé après coup

Les voisins se ressemblent aussi, un peu. Pourquoi ? Le voisin du feuillet 1 est le 2. Et le 2 est sur la même feuille que le 7.

- Si le scribe suivait les **feuillets**, le 1 ressemble au 2, et presque pas au 7.
- S’il prenait les **feuilles** l’une après l’autre, le 1 ressemble autant au 7 qu’au 2.

| Un feuillet ressemble | à son voisin | à l’autre moitié de la feuille du voisin | Le voisin l’emporte |
|---|---:|---:|---:|
| **Le manuscrit** | **4 %** | **4 %** | **non** |
| Scribe 1 | 6 % | 6 % | non |
| Scribe 2 | 2 % | 3 % | non |
| Scribe 3 | 2 % | 4 % | non |
| Livres simulés, cahier assemblé | 8 % | 1 % | 40 fois sur 40 |
| Livres simulés, feuille par feuille, dans l’ordre du livre | 5 % | 6 % | 0 fois sur 40 |

Aucun de nos 80 livres simulés en cahier assemblé ne descend aussi bas que le manuscrit. C’est vrai aussi pour chaque scribe pris seul. Cet indice est net, mais nous l’avons cherché après avoir vu la réponse.

## Ce que cela dit de la fabrication

- **La feuille pliée semble avoir été l’unité de travail**, surtout chez le scribe 1. Il en aurait rempli les quatre pages à peu près au même moment, avant de passer à une autre. D’ordinaire, au Moyen Âge, on formait le cahier [avant d’écrire](https://nottingham.ac.uk/manuscriptsandspecialcollections/researchguidance/medievalbooks/quires.aspx) (page lue en extrait).
- **L’ordre d’aujourd’hui garde peut-être une trace de l’ordre du travail.** Deux feuilles glissées l’une dans l’autre se ressemblent un peu. Les autres feuilles du même cahier, presque pas. L’écart est à la limite de la marge (après coup). Soit le scribe prenait les feuilles dans cet ordre, soit quelqu’un les a rangées ensemble plus tard.
- **On voit maintenant deux étages.** Dans l’herbier du scribe 1, une part de la ressemblance s’arrête à chaque page ([étude 179](../2026-12-26-page-tournee/RAPPORT.md)). Le reste s’étend à toute la feuille. Entre les deux, rien ne montre un étage propre au feuillet.
- **Une bonne explication du texte devra le donner.** Les habitudes changent d’une feuille à l’autre, pas d’un feuillet au suivant.
- **Des feuilles isolées, reliées ensuite dans le mauvais ordre ?** C’est l’idée de [Layfield et Davis](https://doi.org/10.4000/16k0a), que nous n’avons lue qu’en extraits. Notre réponse va dans leur sens pour les feuilles isolées. Elle ne dit pas si l’ordre est mauvais.

## Ce que l’épreuve ne sépare pas

- On écrivait les feuilles avant de les assembler.
- Plusieurs personnes se les partageaient, sous le nom de « scribe 1 ».
- Chaque feuille avait son sujet. Mais les petites habitudes de la main suivent aussi la feuille, pas seulement les mots.
- Le manuscrit est une copie, page pour page, et c’est le modèle qui a été écrit ainsi.

Elle ne dit pas non plus si la feuille était à plat ou pliée. Deux pages du même côté ne se ressemblent pas plus que deux pages dos à dos : 11 % contre 12 % (après coup).

## Les points faibles

- **Ce sont les mêmes pages que dans la proposition 41**, et nous attendions cette réponse.
- **Sans le scribe 1, l’épreuve ne tranche plus** (après coup). Il fournit la moitié des feuillets, et sa ressemblance est la plus forte.
- **Un vrai livre, écrit dans l’ordre d’aujourd’hui ?** Quatre livres connus, versés dans les mêmes pages, n’ont jamais donné « feuille par feuille », 0 fois sur 160. Ils penchent même vers le cahier assemblé, 81 fois. Mais leur ressemblance est plus faible que celle du manuscrit, 1 à 7 % entre recto et verso. La comparaison a donc ses limites.

## Ce que cela ne dit pas

- Aucun mot n’est traduit. Rien ne dit si le texte a un sens.
- L’ordre des feuilles reste inconnu.
- Aucune des onze règles ne gagne de preuve.
- Les scribes sont ceux de Lisa Fagin Davis, une attribution.

## Contrôles

- Le protocole, les deux programmes et les essais ont été publiés au commit `03ba6aa4`, avant de peser un seul feuillet contre ses vrais compagnons. Le calcul a été lancé une fois, et les programmes n’ont pas changé depuis.
- **Second programme** : 283 valeurs refaites, 0 différente. Il est du même auteur que le premier. Ce n’est donc pas une relecture indépendante.
- **Une feuille pliée retirée** (après coup) : la réponse tient 24 fois sur 24.
- **Feuille par feuille** (après coup) : 17 feuilles sur 24 penchent vers leur autre moitié dans ZL, 18 dans IT.
- **Signes faciles à confondre réunis** (après coup) : même réponse.
- **Les transcripteurs** ont sans doute lu le livre dans l’ordre. Leurs propres habitudes rapprocheraient donc les voisins, pas les deux moitiés d’une feuille.
- **Ce que nous attendions** : « feuille par feuille », et c’est arrivé.

Programmes, calcul et rédaction : Claude d’Anthropic, à la demande du responsable du dépôt. Aucun lecteur humain indépendant n’a relu cette étude.
