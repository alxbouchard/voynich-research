# Le texte a-t-il été écrit feuille pliée par feuille pliée ?

[Méthode en anglais](METHODS.md) · [Tous les nombres](resultats/) · [Rejouer les calculs](#rejouer)

**Oui, c'est ce que le vocabulaire suggère.** Un cahier se compose de feuilles de parchemin pliées en deux et emboîtées. Les deux moitiés d'une même feuille sont donc souvent loin l'une de l'autre dans le livre relié. À scribe égal, elles partagent pourtant plus de mots que deux feuillets qui se suivent. Aucune des 4 999 redistributions des feuillets au hasard n'atteint l'écart observé, dans les deux transcriptions.

![Vocabulaire commun à deux pages selon leur place dans le cahier](resultats/feuilles.svg)

Ce résultat va dans le sens de la thèse de [Layfield et Davis](https://doi.org/10.4000/16k0a), pour qui le manuscrit a été fait de feuilles isolées, reliées ensuite. Il porte sur la fabrication du livre. **Il ne dit pas si le texte a un sens et ne traduit rien.**

> **Étude exploratoire, sans protocole préalable.** Les tests ont été choisis en regardant des pages déjà ouvertes par les études précédentes. ZL et IT transcrivent le même manuscrit et ne valent pas deux confirmations. Les valeurs p décrivent ces calculs et ne tiennent pas compte du nombre d'essais.

## 1. L'effet de la feuille

On compare deux pages du même cahier et du même scribe, à partir des mots intérieurs des lignes. L'écart est exprimé en écarts-types des paires, une fois retirés la moyenne du cahier et l'effet de la longueur des pages.

| Paire de pages | Paires (ZL) | ZL | IT | Latin copié page après page | Latin copié feuille après feuille |
|---|---:|---:|---:|---:|---:|
| **Même feuille pliée, deux feuillets** | 120 | **+0,40** (p = 0,0002) | **+0,44** (p = 0,0002) | −0,04 (p = 0,58) | +0,19 (p = 0,007) |
| Face à face, autre feuille | 42 | +0,11 (p = 0,09) | +0,06 (p = 0,21) | +0,43 (p = 0,001) | +0,02 (p = 0,45) |
| Feuillets voisins, autre feuille | 125 | −0,11 | −0,06 | +0,08 | −0,02 |
| Autres paires | 602 | −0,14 | −0,13 | −0,08 | −0,07 |
| Recto et verso du même feuillet | 75 | +0,57 | +0,47 | +0,25 | +0,13 |
| Centre du cahier | 28 | +0,16 (p = 0,16) | −0,04 (p = 0,44) | +0,17 | +0,32 |

Au centre du cahier, les deux feuillets sont à la fois voisins et sur la même feuille. Cette ligne ne départage rien et reste à part.

**La méthode sait distinguer les deux façons de copier.** On a versé un texte latin d'Apulée dans la mise en page du Voynich. Copié dans l'ordre du livre, il rapproche les pages face à face. Copié feuille après feuille, il rapproche les moitiés d'une même feuille. Le Voynich ressemble au second cas.

**L'effet ne tient pas à un seul cahier.** L'écart entre « même feuille » et « autres feuilles » vaut +0,53 en ZL et +0,56 en IT. Il reste entre +0,45 et +0,63 quand on retire n'importe quel cahier. Dans l'herbier de la main 1 seul, il vaut +0,55 et +0,63. Il varie beaucoup d'un cahier à l'autre : très fort en F et G, nul pour la main 2 du cahier E, légèrement négatif en D.

**Les scribes aussi changent par feuille.** Dans les cahiers D à G, où plusieurs mains alternent, les 16 feuilles sont chacune d'une seule main. Si les feuillets étaient appariés au hasard, il y aurait environ une chance sur 20 000. Les mains sont celles attribuées par Lisa Fagin Davis. Cette attribution a pu tenir compte des feuilles, ce compte n'est donc pas une preuve séparée.

**Ce qui pourrait l'expliquer autrement.** Une feuille a pu être consacrée à un thème. Les habitudes d'un scribe ont pu dériver d'une séance à l'autre. Une « main 1 » a pu réunir plusieurs personnes. Dans les trois cas la feuille reste l'unité de travail, mais la raison change. Le calcul ne choisit pas.

## 2. Le sujet compte au moins autant que le scribe

| Comparaison entre feuilles | Feuilles | Séparation ZL | Séparation IT |
|---|---:|---:|---:|
| Même main 2, herbier contre bains | 5 et 5 | +0,102 (p = 0,008) | +0,106 (p = 0,008) |
| Même herbier B, main 2 contre mains 3 et 5 | 5 et 3 | +0,026 (p = 0,09) | +0,021 (p = 0,13) |
| Même herbier B, main 2 contre main 5 | 5 et 2 | +0,054 (p = 0,05) | +0,052 (p = 0,10) |
| Même main 3, herbier contre étoiles | 1 et 7 | +0,016 (p = 0,38) | +0,003 (p = 0,50) |

Un même scribe change nettement de vocabulaire entre les plantes et les bains. Deux scribes qui écrivent sur les plantes diffèrent moins. La main 3 ne montre pas de changement, mais une seule feuille d'herbier est disponible. Avec si peu de feuilles, il s'agit d'un indice.

## 3. La règle du `q` faiblit de l'autre côté d'un dessin

Dans Currier B, un mot commence souvent par `q` après un mot en `y`. On regarde les lignes coupées par un dessin.

| Lignes avec dessin, Currier B | Après `y` | Après un autre signe |
|---|---:|---:|
| ZL, mots voisins | 167/621 (26,9 %) | 30/658 (4,6 %) |
| ZL, de part et d'autre du dessin | 10/118 (8,5 %) | 6/101 (5,9 %) |
| IT, mots voisins | 154/585 (26,3 %) | 32/620 (5,2 %) |
| IT, de part et d'autre du dessin | 11/116 (9,5 %) | 6/94 (6,4 %) |

L'association est environ 5 fois plus faible à travers le dessin en ZL et 4 fois en IT. **Pris seul, ce résultat reste incertain.** Il repose sur 13 feuilles et les intervalles à 95 % contiennent 1, soit l'absence d'affaiblissement ([0,8 ; 10,2] et [0,5 ; 8,1]). Dans Currier A, où la règle est faible, on ne peut pas conclure.

**Ce n'est pas une découverte de cette étude.** La [proposition 35](https://github.com/alxbouchard/voynich-research/pull/35) de Thiago Campos, déposée la veille, mesure la même rupture aux dessins sur toutes les finales et initiales, avec des feuillets tenus à l'écart. La disparition du lien au retour à la ligne était déjà décrite par [Tessio22](https://github.com/Tessio22/voynich-statistical-tests) et dans la [fiche 21](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869617096). Notre recomptage va dans le même sens. Les [Rounds 10](https://github.com/alxbouchard/voynich-research/pull/34) et [11](https://github.com/alxbouchard/voynich-research/pull/36) décrivent d'autres particularités de la reprise après un dessin.

## 4. Les finales `m` et `g` : une nuance sur le Round 7

Le [Round 7](../2026-12-20-round-7/README.md) a montré que ces finales sont plus fréquentes quand le paragraphe continue que quand il se termine. Nous retrouvons cet écart. Mais la dernière ligne d'un paragraphe est souvent courte, et `m` pourrait simplement marquer une ligne pleine.

| Currier B, lignes sans dessin, même page | ZL | IT |
|---|---:|---:|
| Toutes les lignes | +17,5 points [12,9 ; 21,5] | +17,1 [12,6 ; 21,2] |
| Lignes à 80 % et plus de la largeur habituelle | +12,1 [0,6 ; 19,7] | +12,3 [6,5 ; 18,4] |
| Lignes à 90 % et plus | +7,9 [−5,7 ; 17,4] | +6,6 [−3,1 ; 14,6] |

Entre lignes pleines, l'écart baisse de moitié et devient incertain, avec seulement 39 et 51 fins de paragraphe pleines. **Le constat du Round 7 tient. Son explication reste ouverte :** suite du texte, place restante, ou les deux. La largeur est ici un nombre de caractères, sans mesure sur la photo. Le [contrôle géométrique de la fiche 21](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869645306) arrivait déjà à une abstention sur le rôle de la marge.

Deux autres repères : `m` et `g` restent rares devant un dessin (2,8 % en ZL contre 22,3 % au retour à la ligne), et Currier A ne montre pas d'écart entre retour à la ligne et fin de paragraphe (14,6 % et 13,0 %).

## 5. Essais abandonnés

- **Copie avec retouche.** Les mots à un signe près se regroupent sur une même ligne (1,22 fois le hasard). Le français de Verne en fait autant (1,89) et l'espagnol de Cervantes davantage d'une ligne à la suivante (1,40 contre 1,17). Cette mesure ne distingue pas une copie d'un texte ordinaire.
- **`m` comme mot coupé.** La ligne suivante commence par un mot connu dans 75,4 % des cas après `m` ou `g`, contre 76,9 % après une autre finale. Aucun appui.
- **Quel signe `m` remplace-t-il ?** Les débuts de mots désignent plutôt `al`. Les finales qui manquent en bout de ligne désignent plutôt `ain` et `ar`. Les deux indices se contredisent. Sans réponse.
- **Couper le corpus une page sur deux.** Deux moitiés ainsi formées se partagent des feuilles. La fuite existe mais reste sous 1,5 point de vocabulaire commun. Les études qui ont employé ce découpage ne sont pas remises en cause pour autant.

## Ce qu'on peut en retenir

Les faits sont compatibles avec des scribes qui remplissaient des feuilles séparées, avec des habitudes propres à chaque sujet et adaptées à la mise en page. Un texte porteur de sens et un texte inventé peuvent tous deux être produits ainsi.

**Conséquence pratique.** La feuille pliée est la bonne unité pour mettre des pages de côté ou calculer une incertitude. Deux feuillets d'une même feuille ne sont pas indépendants. Une [étude antérieure](../2026-11-18-mots-et-dessins/prose/RAPPORT.md#L15) du dépôt avait déjà dû en tenir compte.

**Ce qui trancherait.** Des indices matériels indépendants du texte : encre, réglure, traces de pigment ou de pliure qui relient des feuilles entre elles. Le même calcul sur un manuscrit dont on connaît l'ordre de copie donnerait aussi un meilleur témoin que le latin versé ici.

## Rejouer

Python 3.10 ou plus récent, sans rien installer. Environ vingt secondes. Depuis ce dossier :

```sh
python3 -B rejouer.py
```

Le programme recalcule les cinq fichiers de [resultats/](resultats/) et signale tout écart, sans rien modifier. `python3 -B rejouer.py feuilles` ne refait que le test principal. `python3 -B figure.py` redessine le graphique.

## Sources et outils

Transcriptions [ZL 3b](../../voynich_20261028/data/ZL3b-n.txt) de René Zandbergen et Gabriel Landini et [IT 2a](../../voynich_20261028/data/IT2a-n.txt) de Takeshi Takahashi, déjà au dépôt. Textes témoins et crédits dans [NOTICE.md](../../NOTICE.md). Le texte intégral de Layfield et Davis n'a pas été relu pour cette étude, qui ne reproduit pas leurs scores. Analyse, code et rédaction par l'assistant IA Claude Code, à la demande du responsable du dépôt. Aucun code du dépôt n'a été repris.
