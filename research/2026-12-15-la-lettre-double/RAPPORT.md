# 126 · La même lettre devrait revenir deux fois dans 3 095 mots

**Une clé fixe qui transforme chaque caractère de Reddy et Knight en une lettre devrait produire la même lettre au moins deux fois dans 17,59 % des mots du texte clair.** Même si le copiste avait ensuite mélangé les lettres de chaque mot à sa guise. Le chiffre tombe à 5,41 % sur les groupes lisibles quand on traite les doubles et triples courbes consécutives comme des unités distinctes. La forme de l’écriture compte jusque dans un calcul qui oublie l’ordre des signes.

Cette contrainte est vérifiable sur toute lecture proposée. Nous avons échoué à en tirer un critère fiable d’exclusion de l’hébreu.

## 1. Ce qu’une clé ne peut pas changer

Les [profils de 2016](../2026-12-15-profils-de-repetition/RAPPORT.md) traitent pareillement `FCC89` et `8A8ES`, exemple construit. Dans chaque cas, un signe est présent deux fois et trois autres une fois. Or une clé fixe doit expliquer avec la même lettre tous les doubles de `C` du texte.

On autorise plusieurs signes pour une lettre, toutes les permutations internes et un ordre différent à chaque mot. On exige une valeur fixe d’une lettre par signe et un mot par groupe écrit. Dès que `C` apparaît deux fois, sa lettre doit figurer au moins deux fois dans le mot clair. Elle peut y figurer plus souvent si d’autres signes lui correspondent aussi. Un triplet ne compte que pour un mot.

Le [fichier de 43 faces](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data/voy.b.paged.wds) est l’échantillon B de l’[étude 124](../2026-12-15-lettres-repetees/RAPPORT.md). **Sur chacune des 43 faces**, `C` arrive en tête du [compte des répétitions par mot](resultats/by_page.csv). Les faces appartiennent à deux ensembles et ne constituent pas 43 épreuves indépendantes.

| Groupe de pages | Mots avec au moins deux `C` | Part des mots |
|---|---:|---:|
| f75r à f84v | 979 / 6 915 | 14,16 % |
| f103r à f116r, faces retenues dans le fichier | 2 116 / 10 682 | 19,81 % |
| Ensemble | 3 095 / 17 597 | 17,59 % |
| Ensemble sans les groupes à astérisque | 3 090 / 17 496 | 17,66 % |
| Seulement les groupes de six signes, fichier entier | 998 / 2 472 | 40,37 % |

Les 11 711 `C` occupent 8 278 groupes. Parmi les 3 095 répétitions, 2 787 sont des doubles exacts et 308 comportent trois `C` ou davantage. Dans 2 933 groupes on trouve deux `C` à la suite. Les 162 autres n’ont que des `C` séparés. Le signe suivant au classement, `O`, se répète dans 954 groupes. [Tous les signes](resultats/by_sign.csv) · [Les 3 095 emplacements](resultats/positions.csv) · [Les 49 lectures et les deux ensembles](resultats/comparisons.csv).

## 2. Ce qu’on peut vérifier sur le parchemin

Sur [f81v, début des deux premières lignes](https://collections.library.yale.edu/iiif/2/1006221/807,337,666,218/full/0/default.jpg), le troisième groupe de la première ligne présente deux petites courbes entre la grande forme à hampes et la forme en huit. [IT](../../voynich_20261028/data/IT2a-n.txt#L3147-L3148) et [ZL](../../voynich_20261028/data/ZL3b-n.txt#L4766-L4767) lisent `keedy`. [Reddy](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data/voy.b.ann.wds#L608-L609) donne `FCC89`, [Currier–D’Imperio](https://www.voynich.nu/data/CD2a-n.txt) `PCC89` à la ligne 2216 et [Claston](https://www.voynich.nu/data/GC2a-n.txt) `hC89` à la ligne 3304. Le premier groupe de la ligne suivante, `qokedy`, montre une courbe simple à cet endroit.

Sur [f108v, trois premières lignes](https://collections.library.yale.edu/iiif/2/1006265/535,123,1966,326/full/0/default.jpg), la troisième ligne comporte deux occurrences de `lkeedy` aux rangs 4 et 6 chez [IT](../../voynich_20261028/data/IT2a-n.txt#L4858-L4860), [ZL](../../voynich_20261028/data/ZL3b-n.txt#L7549-L7551) et deux `EFCC89` chez [Reddy](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data/voy.b.ann.wds#L1424-L1426). Claston distingue `ehC89` et `ehcc89` à la ligne 5227. Sa [table](https://www.voynich.nu/img/extra/v101a.jpg) oppose une paire liée à deux courbes simples. Son `C` et le `C` de Reddy ont donc des valeurs graphiques différentes. La photographie permet de localiser les deux tracés. Elle ne décide pas combien de lettres le scribe voulait écrire. Le [travail antérieur sur l’encre](../2026-12-12-unites-de-lecture/protocoles/15-encre.md) posait déjà cette question graphique.

**Diagnostic ajouté après le résultat.** On remplace, dans chaque série de courbes identiques, les triples puis les paires par deux signes nouveaux. Les mots, les espaces et tous les autres signes restent en place. On recalcule celui qui se répète dans le plus de mots. Le seuil appris plus bas ne sert pas à choisir une lecture.

| Même liste à chaque ligne | Caractères séparés | Seules les séries de `C` ou de `e` regroupées | Unités de l’étude 125 |
|---|---:|---:|---:|
| Reddy sans `*`, 17 496 | `C` 17,66 % | `O` 5,41 % | — |
| IT strict, 17 584 | `e` 17,50 % | `i` 10,82 % | `o` 5,43 % |
| ZL strict, 15 075 | `e` 18,34 % | `i` 11,08 % | `o` 5,24 % |

La dernière colonne réunit aussi les séries de `i` et certaines formes composées. [Détail des changements à effectif constant](resultats/attribution.csv). Dans la première ligne, 2 930 groupes changent de forme et le nombre où le `C` simple se répète tombe à 161. Ce regroupement mécanique ne suit pas toutes les nuances de Claston.

## 3. Pourquoi je n’exclus pas l’hébreu

Le [protocole](PROTOCOLE.md) distingue l’inégalité certaine pour une clé et son propre texte clair, et un plafond appris sur d’autres textes. Six sources hébraïques, avec et sans distinction des formes finales, donnent un [maximum](resultats/ceiling.json) de **401 sur 4 000**. Il provient du 49e bloc de la Bible hébraïque, avec la lettre ה. Les huit nouveaux ouvrages ou sections en hébreu passent tous à l’échelle entière.

| Contrôle sur les mêmes 102 passages de 4 000 mots dans chaque orthographe | Résultat par orthographe |
|---|---:|
| Vraies clés bijectives, lettres mélangées, égalité vérifiée | 102 / 102 |
| Vraies clés avec homophones, inégalité vérifiée | 102 / 102 |
| Concentrations artificielles repérées en conservant les profils de chaque mot et les fréquences par longueur | 102 / 102 |
| Passages hébreux respectant le plafond appris | **96 / 102**, minimum prévu 97 |
| Passages respectant le second plafond par longueur | **91 / 102**, minimum prévu 97 |

Cinq des six faux rejets au plafond global viennent des *Devoirs des cœurs*, dont un bloc avec 487 répétitions de ו sur 4 000. Le sixième vient du *Guide des égarés*. Les passages d’un même auteur peuvent se ressembler. [Échec consigné avant le comptage du manuscrit](PORTEE.md) · [Contrôles](resultats/gates.csv) · [Blocs](resultats/transfer.csv). Aucune correction du plafond.

Pour **un clair dont on exigerait** un maximum de 401 sur 4 000, il faudrait changer au moins 1 331 mots du fichier de Reddy, même en choisissant les exceptions librement. On obtient 1 337 sur les groupes sans astérisque. Les plafonds par longueur en imposeraient au moins 542 à longueurs conservées dans le fichier entier. Ces deux bornes sont conditionnelles et ne s’additionnent pas. La meilleure valeur dans le [calcul par lettre](resultats/letter_limits.csv) n’est pas une lecture du signe.

**Contre-exemples.** Deux œuvres en judéo-arabe, écrites en caractères hébraïques, montrent la lettre א répétée dans 13,36 % des mots du *Guide* et 14,92 % du *Kuzari*. Les [30 copistes simulés](resultats/copy.csv) de l’étude 125 réemploient les formes du manuscrit sans message nouveau et obtiennent 15,31 à 16,54 % en notation Currier. Ni le chiffre élevé ni le changement de chiffre selon la transcription n’identifient la langue.

**Ce que l’on peut réfuter.** Un clair prétendant donner un mot par groupe et une lettre fixe par signe de Reddy, mais sans une même lettre répétée dans au moins ces 3 095 groupes précis, est contradictoire. Une lecture avec d’autres unités doit annoncer comment les reconnaître sur des pages distinctes, puis prédire des mots. Les signes muets, les abréviations, un déplacement des espaces ou une lecture contextuelle restent hors de cette preuve.

[Méthode et reproduction](METHODS.md) · [Sources des éditions supplémentaires](resultats/sources.csv).
