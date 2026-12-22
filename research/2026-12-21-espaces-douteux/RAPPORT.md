# Le Voynich enchaîne-t-il ses mots plus que le texte fabriqué ?

21 décembre 2026, corrigé le 22 décembre 2026. **Aucun déchiffrement. Aucune traduction.** Les formes citées désignent des suites de signes.

**Résultat.** En partie, et cela ne le sépare pas d’un texte fabriqué. Le texte fabriqué est ici celui du procédé de copie de ce dépôt, un programme qui écrit un texte sans signification. Dans les pages B, l’un des deux groupes de pages du manuscrit, et une fois mis à part les mots qui ont pu être coupés en deux, le manuscrit garde plus de lien entre mots voisins que chacun des douze jeux de réglages déjà publiés de ce procédé. Mais changer après coup une seule valeur de l’un d’eux suffit à combler l’écart. Dans les pages A, l’autre groupe, l’écart est plus petit.

Dans les pages B, chaque mot dépend en partie du précédent. Ce lien vaut 0,21 bit par mot dans la transcription ZL et de 0,18 à 0,19 dans la transcription IT. Par rapport à des mots mélangés, 0,21 bit multiplie par 1,16 en moyenne la probabilité donnée au mot suivant. Le lien tombe à 0,14 dans ZL quand on recolle les mots séparés par un espace douteux, c’est-à-dire un espace dont le transcripteur n’était pas sûr. Les versions 6 et 7 du procédé, les plus récentes, tirent plus des trois quarts du leur de couples où un mot a pu être coupé en deux, comme `or aiin`. Dans le manuscrit, c’est la moitié environ. Sur tous les autres couples, le manuscrit garde de 0,08 à 0,10 bit, et le procédé de 0,01 à 0,05 en moyenne selon ses réglages. Cet écart vient en grande partie des couples de deux mots longs, d’au moins cinq caractères chacun. Entre ces mots, il a deux causes. Leur lien est plus faible dans le procédé, et ceux qui reviennent souvent y sont moins souvent côte à côte : de 4 à 11 % des couples, contre 15 % dans le manuscrit.

**Un réglage suffit à combler l’écart.** Une règle du procédé accorde le début d’un mot à la fin du précédent. Les versions 6 et 7 l’appliquent 28 fois sur 100. Quand la version 7 l’applique toujours, elle garde de 0,10 à 0,11 bit sur ces autres couples, à peu près autant que le manuscrit, ou plus. Entre deux mots longs et fréquents, son lien est alors aussi fort que dans le manuscrit. Les deux textes ne se ressemblent pas pour autant. Le procédé a environ deux fois moins de ces couples, et son lien est en moyenne deux à trois fois trop fort quand un des deux mots est plus court. Le lien avec la fin du mot précédent devient aussi trop fort.

**Ce n’est pas la preuve d’une langue.** Une grande part du lien passe par le premier et le dernier caractère des mots, et une règle mécanique peut donner au procédé un lien aussi fort. Hors des mots qui ont pu être coupés, le latin de Pline donne davantage (0,16), mais presque rien entre mots longs (0,01), qui s’y répètent peu. La mesure ne permet donc ni d’affirmer une langue ni de l’écarter.

Cette étude est exploratoire, calculée après coup sur des transcriptions déjà étudiées. La règle écrite avant le calcul portait sur le lien total, mots coupés compris. Elle ne retient pas l’écart, car IT ne remplit qu’une de ses deux conditions. La [note](AVANT.md) qui la contient n’a pas été déposée dans le dépôt avant le calcul. Elle ne prévoyait ni l’analyse des espaces douteux, ni celles du 22 décembre.

**Correction du 22 décembre 2026.** La [première version](https://github.com/alxbouchard/voynich-research/blob/5f4022aae2b479e07a0e54a1cea383b66afe3ed4/research/2026-12-21-espaces-douteux/RAPPORT.md) disait que l’écart se ferme quand on recolle les espaces douteux. Cela ne vaut que pour le total, et surtout face à la version 7 du procédé. Elle découpait aussi mal les pages du texte de Timm et Schinner. Sa conclusion est remplacée. Ses tableaux sont conservés. [Détail de la correction](#correction).

[English methods](METHODS.md) · [Décomposition](DECOMPOSITION.json) · [Dispersion](DISPERSION.json) · [Espaces douteux](ESPACES.json) · [Couples](COUPLES.json) · [Bruit des mélanges](BRUIT.json)

Ajoutés le 22 décembre : [part des coupes, réglages et témoins](CONTROLES.json) · [mots longs et réglages publiés](REPARTITION.json) · [nouvelle recherche de réglages](REREGLAGE.json) · [échanges de mots](ECHANGES.json) · [texte de Timm et Schinner](TIMM.json)

## Textes et vocabulaire

- **ZL et IT** sont deux transcriptions du manuscrit, celle de René Zandbergen et Gabriel Landini et celle de Takeshi Takahashi. Elles notent les signes par des lettres latines, les **caractères EVA**. On n’en lit que les paragraphes, sans les étiquettes des dessins ni les textes en cercle. Les **pages A et B** sont les deux groupes de pages que Currier a distingués par leur texte.
- Le **procédé de copie** est un programme des études 79 à 82. Il écrit un texte sans signification, avec la mise en page de ZL. Pour chaque mot, il part d’un mot de la réserve commune, de la page ou des trois mots précédents. Dans les versions 6 et 7, il le retouche le plus souvent, et il en invente quelques-uns. Sa **règle d’accord** ajuste parfois le début d’un mot à la dernière lettre du précédent : `o` devient `qo` après un mot en `y`, par exemple. Son **étape de coupe** sépare parfois un mot en deux.
- La **version 7** ajoute à la version 6 un retour fréquent à cinquante mots favoris. Les deux sont réglées sur les pages A et appliquées sans retouche aux pages B. L’[étude 82](../2026-12-30-formes-uniques/RAPPORT.md) a retenu la version 6 et écarté la version 7, qui s’éloignait du manuscrit sur une mesure de plus dans les pages B. Les **versions 1 à 5** ont laissé dix autres réglages, mesurés ici dans les seules pages B.
- Un **mot long** a ici au moins cinq caractères EVA, ou cinq lettres en latin. Ces deux longueurs ne se valent pas : la comparaison avec Pline est seulement descriptive. Ce seuil est repris de la proposition 28, citée plus bas. Un mot **fréquent** apparaît au moins vingt fois dans les pages mesurées.
- Un **tirage** est un texte écrit par ce procédé. Une **graine** est le nombre qui fixe le hasard d’un calcul : une autre graine donne un autre tirage, ou d’autres mélanges du même texte. Une **partition** répartit les pages en deux moitiés, l’une pour apprendre, l’autre pour mesurer. La partition paire et impaire prend une page sur deux.
- Trois autres textes servent de repères : le texte sans signification de **Timm et Schinner**, qui recopie des mots de sa page en les modifiant, le livre 16 de **Pline** en latin, et ce même livre chiffré par la **méthode Naibbe**.

## D’où vient la question

L’[étude 83](../2027-01-02-signes-interchangeables/RAPPORT.md), faite les 8 et 9 décembre 2026 malgré la date de son dossier, mesurait comment le lien entre mots voisins change quand on fusionne des signes. Elle jugeait de combien ce lien monte ou baisse, pas son niveau. Ses [résultats](../2027-01-02-signes-interchangeables/RESULTATS.json) donnent aussi les niveaux de départ : 0,216 bit par mot dans le Voynich B en ZL et 0,1857 en IT, contre 0,1061 dans un texte fabriqué par la version 6 du procédé de copie. Le texte de Timm et Schinner donne 0,1425 et le latin de Pline 0,1629. Le procédé de copie rendrait-il mal ce que le mot précédent annonce du suivant ?

## Ce qui a été écrit avant le calcul

La [note](AVANT.md) a été rédigée et horodatée le 21 décembre 2026 à 22 h 56 UTC, avant tout calcul, dans la même session. Elle ne vaut pas un protocole déposé d’avance : l’historique du dépôt ne permet pas de vérifier l’ordre des décisions. Son empreinte SHA-256 est `853e8e8ed4db17746c96074ad7a0106c6bac00f2eb30b81698c79a5e0758a9eb`.

- **Question 1.** L’écart est retenu si ZL B et IT B dépassent le maximum des six tirages B du procédé et si l’écart dépasse l’étendue de la mesure sur cinq partitions des pages, c’est-à-dire la différence entre sa plus grande et sa plus petite valeur. La note ne dit pas pour quel texte. On a pris l’étendue de la transcription concernée, sur la partition paire et impaire et quatre partitions au hasard.
- **Question 2.** Description sans règle de décision. Quelle part du lien passe par la seule fin du mot précédent ? Que le mot entier ajoute-t-il ? Quelle part revient aux couples identiques ou à un caractère près ? La note attendait un supplément net du mot entier en latin et un procédé expliqué surtout par la fin du mot. Sinon, la décomposition n’était pas interprétable.

Le 21 décembre, quatre analyses ont été ajoutées après les premiers résultats : la liste des couples, la dispersion sur six autres partitions, le traitement des espaces douteux et le contrôle des mélanges. Le traitement des espaces douteux a été décidé au vu des couples qui portaient le supplément du mot entier. Le 22 décembre, quatre scripts ont été ajoutés pour éprouver la première conclusion, puis un cinquième, `repartition.py`, complété au fil des relectures du texte corrigé. Leurs résultats sont signalés par la mention « 22 décembre ».

## Mesure

La mesure **F** est celle de l’étude 83 (`fusion.py`). On apprend sur une moitié des pages à prédire un mot d’après le précédent, avec le lissage de Witten et Bell, qui réserve une part de la probabilité aux suites jamais vues. Sur l’autre moitié, on compare cette prédiction à celle qui ignore le mot précédent. On échange ensuite les deux moitiés et on prend la moyenne. On refait le même calcul sur des mots mélangés dans chaque page, avec deux à vingt mélanges selon les tableaux ([détail](METHODS.md)). F est la différence entre les deux résultats.

**F mesure un lien, pas une prédiction réussie** (22 décembre). Avant cette soustraction, le résultat est négatif dans tous les textes. Pour ZL B, il vaut −0,38 bit par mot, et −0,60 une fois les mots mélangés. La différence, calculée avant l’arrondi, donne F : 0,212. Sur des pages tenues à part, ce prédicteur fait donc moins bien que la seule fréquence des mots.

Deux prédicteurs s’ajoutent, mesurés de la même façon :

- **J2** ne connaît que les deux derniers caractères EVA du mot précédent ;
- **H2** ajoute l’identité du mot entier par-dessus J2.

**LEX = H2 − J2** est ce que le mot entier apporte au-delà de sa fin. J1 et H1, avec un seul caractère de fin, figurent dans [les sorties](DECOMPOSITION.json).

Le calcul de F a été réécrit d’après `fusion.py`. Sur les mêmes pages et avec les mêmes mélanges, il donne exactement la même valeur. Les écarts aux valeurs publiées viennent donc du seul tirage des mélanges. Avec vingt graines, la mesure de ZL B va de 0,207 à 0,219. La valeur publiée (0,216) et celle d’ici (0,212) sont dans cette plage. Il en va de même pour les huit textes de l’étude 83 ([détail](BRUIT.json)).

## Résultats quand chaque espace sépare deux mots

La convention du dépôt coupe les mots à chaque espace de ZL, même douteux. Valeurs en bits par mot, mélanges retranchés, sur la partition paire et impaire des pages.

| Texte | F | J2 | LEX | H2 |
|---|---:|---:|---:|---:|
| Voynich B, ZL | 0,212 | 0,329 | 0,087 | 0,416 |
| Voynich B, IT | 0,186 | 0,312 | 0,079 | 0,391 |
| Procédé v6, pages B, 3 graines | 0,112 – 0,121 | 0,228 – 0,236 | 0,030 – 0,040 | 0,261 – 0,276 |
| Procédé v7, pages B, 3 graines | 0,146 – 0,156 | 0,251 – 0,268 | 0,032 – 0,047 | 0,298 – 0,302 |
| Voynich A, ZL | 0,125 | 0,223 | 0,057 | 0,279 |
| Voynich A, IT | 0,091 | 0,170 | 0,045 | 0,215 |
| Procédé v6, pages A | 0,077 – 0,102 | 0,183 – 0,204 | 0,021 – 0,039 | 0,204 – 0,242 |
| Procédé v7, pages A | 0,095 – 0,130 | 0,191 – 0,238 | 0,022 – 0,050 | 0,222 – 0,289 |
| Timm et Schinner | 0,131 | 0,148 | 0,074 | 0,222 |
| Timm et Schinner, vraies pages (22 décembre) | 0,086 | 0,124 | 0,039 | 0,163 |
| Latin, Pline 16 | 0,158 | 0,175 | 0,054 | 0,229 |
| Pline chiffré par Naibbe | 0,161 | 0,079 | 0,132 | 0,212 |

La première ligne de Timm et Schinner garde le découpage de l’étude 83, qui ne suit pas les vraies pages de ce texte. La seconde les suit. Elle remplace la première dans la suite.

Sur six autres partitions au hasard, F va de 0,194 à 0,216 pour ZL B, de 0,166 à 0,194 pour IT B, de 0,101 à 0,136 pour la version 6 et de 0,138 à 0,169 pour la version 7.

**Question 1 : écart sur le total non retenu.** Les deux transcriptions dépassent les six tirages. ZL passe aussi la seconde condition, avec 0,212 − 0,156 = 0,056 pour une étendue de 0,021. IT ne la passe pas, avec 0,186 − 0,156 = 0,030 pour une étendue de 0,038. Face à la seule version 6, l’écart passerait dans les deux transcriptions, mais la règle portait sur les six tirages. Une autre lecture de la règle compare le minimum du manuscrit au maximum du procédé, chaque texte étant mesuré sur cinq partitions. Elle donne la même conclusion : 0,191 contre 0,167 pour ZL, 0,163 contre 0,167 pour IT.

Ce verdict dépend des partitions tirées (22 décembre). L’étendue d’IT n’est que de 0,028 sur les six autres partitions et de 0,012 sur dix de plus, moins que l’écart. Le verdict reste celui des premières partitions, comme la règle le demandait.

**Question 2 : la fin du mot porte l’essentiel.**

- Les deux derniers caractères du mot précédent prédisent mieux le mot suivant que l’identité du mot seule. Pour ZL B, J2 vaut 0,329 et F 0,212. Une fin de mot revient plus souvent qu’un mot entier, ce qui avantage J2 sur des pages tenues à part. J2 dépasse F dans tous les textes sauf le Pline chiffré par la méthode Naibbe, où le lien passe par l’identité des mots.
- Les deux contrôles vont dans le sens que la note attendait. Elle ne fixait pas de valeur. Le latin montre un supplément net du mot entier : 0,054, et de 0,056 à 0,064 sur six partitions. Dans le procédé, la fin du mot domine : J2 vaut de 0,228 à 0,268 et LEX de 0,030 à 0,047.
- La raison que la note donnait pour le procédé n’est pas la principale (22 décembre). Elle invoquait ses copies limitées à la page et sa règle d’accord. Or, sans l’étape de coupe, J2 tombe en moyenne de 0,237 à 0,065 dans la version 6 et de 0,253 à 0,081 dans la version 7. La fin du mot y signale surtout un mot coupé.
- LEX dépend de la taille du texte et de la richesse du vocabulaire. Il ne se compare qu’entre textes semblables sur ces deux points, ici le manuscrit et le procédé.
- Les couples identiques, comme `qokedy qokedy`, ou à un caractère près forment 4 à 5 % des couples voisins du manuscrit et 3 à 4,5 % dans le procédé. Ils portent une petite part de l’écart (22 décembre). Sans eux, le lien moyen par couple passe de 0,212 à 0,196 dans ZL B, et de 0,122 à 0,116 dans la version 6.

## Les espaces douteux

Dans le format IVTFF, une virgule marque un espace dont le transcripteur n’est pas sûr ([définition](../../voynich_20261028/data/IVTFF_format.txt#L914-L915)). Dans les paragraphes des pages B, ZL marque 1 634 séparations douteuses pour 19 076 séparations sûres. Dans les pages A, le compte est de 809 pour 8 971. IT ne marque aucun espace douteux. Le lecteur `lire_ivtff` du dépôt et celui de l’[étude 81](../2026-12-26-debuts-de-ligne/debuts.py) coupent les mots à chaque virgule. Le procédé tire de cette lecture sa réserve, la liste de mots où il puise.

Les couples qui portent le plus LEX dans ZL B sont `or aiin` (44 fois sur 29 pages), `shey qokain`, `ar aiin`, `qol chedy`, `shedy qokaiin`, `or aiiin`, `chedy qokeey` et `chedy qokain` ([liste](COUPLES.json)). `or aiin` et `ar aiin` s’écrivent aussi en un seul mot, `oraiin` et `araiin`. Plus largement, 7,9 % des couples voisins de ZL B donnent, une fois leurs deux mots réunis, un mot présent ailleurs dans le même texte. Cette part tombe à 5,4 % quand les virgules sont recollées. Elle est de 5,8 % dans IT.

| Paragraphes des pages B | Espace sûr | Espace douteux | Sans espace |
|---|---:|---:|---:|
| `or aiin`, ZL | 20 | 24 | 23 (`oraiin`) |
| `ar aiin`, ZL | 15 | 9 | 9 (`araiin`) |
| `s aiin`, ZL | 17 | 18 | 85 (`saiin`) |
| `or aiin`, IT | 41 | — | 27 (`oraiin`) |

Le tiret indique qu’IT ne marque pas d’espace douteux.

On peut recoller les virgules, c’est-à-dire les supprimer pour que les deux mots n’en fassent qu’un. ZL a donc deux **lectures** : virgules coupées, où chaque virgule compte pour un espace comme jusqu’ici, et virgules recollées. On reconstruit le procédé sur la même lecture. Sa réserve de mots, sa mise en page et ses marques de début de ligne changent alors. Ses réglages et ses graines restent les mêmes.

| Texte, virgules recollées | F | J2 | LEX | H2 |
|---|---:|---:|---:|---:|
| Voynich B, ZL | 0,139 | 0,280 | 0,057 | 0,337 |
| Procédé v6, pages B | 0,122 – 0,165 | 0,247 – 0,282 | 0,043 – 0,060 | 0,290 – 0,342 |
| Procédé v7, pages B | 0,153 – 0,186 | 0,273 – 0,286 | 0,033 – 0,064 | 0,317 – 0,350 |
| Voynich A, ZL | 0,077 | 0,175 | 0,035 | 0,210 |
| Procédé v6, pages A | 0,078 – 0,089 | 0,228 – 0,243 | 0,023 – 0,027 | 0,251 – 0,270 |
| Procédé v7, pages A | 0,092 – 0,114 | 0,205 – 0,233 | 0,030 – 0,041 | 0,241 – 0,269 |

- **Pages B.** Les totaux du manuscrit tombent dans la plage des six tirages, pour F comme pour J2, LEX et H2. Sur la partition paire et impaire et quatre partitions au hasard, F va de 0,131 à 0,157 pour ZL B et de 0,1045 à 0,1978 pour l’ensemble des tirages du procédé. Avec vingt tirages par réglage (22 décembre), la version 7 dépasse ZL dans 19 comparaisons sur 20. Mais ZL dépasse encore la version 6 dans 17 cas sur 20, et les dix réglages des versions 1 à 5 dans 199 sur 200. Même sur le total, l’écart ne se ferme donc nettement que face à la version 7.
- **Pages A.** Sur ces six tirages, le manuscrit passe sous le procédé pour F, de très peu (0,0775 contre 0,0784 à 0,1141), pour J2 (0,175 contre 0,205 à 0,243) et pour H2 (0,210 contre 0,241 à 0,270). Le procédé a été mis au point sur ces pages avec l’autre convention. Avec vingt tirages (22 décembre), le manuscrit rentre dans la plage de la version 6 pour F et J2, et reste sous celle de la version 7.
- **Recoller des espaces fait baisser F en soi** (22 décembre). Si on recolle plutôt, dans chaque page, autant d’espaces sûrs tirés au hasard, F passe de 0,212 à 0,177 en moyenne, contre 0,140 avec les virgules. La moitié environ de la baisse ne tient donc pas au fait que ces espaces sont douteux.

## D’où vient le total (22 décembre)

L’étape de coupe est le cinquième geste du procédé dans l’[étude 79](../2026-12-19-fabrication/RAPPORT.md). Dans les versions 6 et 7, un mot d’au moins quatre lettres, sauf le dernier de la ligne, a 9,4 % de chances d’être coupé devant sa finale, si cette finale est `aiin`, `ain`, `ar`, `or`, `al`, `ol`, `am`, `dy`, `s` ou `y` et s’il reste au moins deux lettres devant. Dans les dix autres réglages, ce taux va de 4,3 à 7,5 %. Chaque coupe crée un couple facile à prédire. Sans cette étape, F tombe en moyenne de 0,122 à 0,028 dans la version 6 et de 0,153 à 0,038 dans la version 7.

On range donc les couples voisins en deux groupes. Une **coupe est possible** quand le second mot est une de ces finales, ou quand les deux mots réunis forment un mot du même texte. Ce groupe réunit de 10 à 14 % des couples du manuscrit, de 13 à 18 % de ceux des versions 6 et 7, et de 8 à 16 % dans les dix autres réglages. Tous les autres couples forment le second groupe. Leur apport est leur part dans le texte, multipliée par leur lien moyen. Le reste de F revient aux coupes possibles.

| Pages B | F | Coupe possible | Autres couples |
|---|---:|---:|---:|
| Voynich, ZL | 0,212 | 0,113 | 0,099 (0,070 – 0,104) |
| Voynich, ZL, virgules recollées | 0,140 | 0,063 | 0,077 (0,056 – 0,081) |
| Voynich, IT | 0,184 | 0,082 | 0,102 (0,099 – 0,108) |
| Procédé v6 | 0,122 | 0,100 | 0,022 (0,012 – 0,035) |
| Procédé v6, virgules recollées | 0,127 | 0,104 | 0,022 (0,004 – 0,036) |
| Procédé v7 | 0,153 | 0,116 | 0,037 (0,019 – 0,051) |
| Procédé v7, virgules recollées | 0,172 | 0,134 | 0,038 (0,023 – 0,064) |
| Timm et Schinner | 0,083 | 0,056 | 0,027 (0,010 – 0,034) |
| Latin, Pline 16 | 0,161 | 0,000 | 0,162 (0,137 – 0,176) |
| Pline chiffré par Naibbe | 0,161 | 0,011 | 0,150 (0,135 – 0,149) |

Pour le procédé, on donne la moyenne et la plage de vingt tirages. Pour les autres textes, la valeur est celle de la partition paire et impaire, et la parenthèse donne la plage sur dix autres partitions, tirées au hasard. Les mélanges ont été tirés de nouveau, ce qui change les totaux de quelques millièmes d’un tableau à l’autre.

- **Hors des coupes possibles, le procédé reste en dessous avec ces réglages.** Sur une même partition des pages, ZL dépasse les versions 6 et 7 dans 80 comparaisons sur 80, soit vingt par version et par lecture.
- **Les espaces douteux concentrent les coupes possibles.** Recoller change aussi la liste des mots du texte, qui sert à décider quelles coupes sont possibles. Si on garde la liste d’avant, leur apport passe de 0,113 à 0,056 dans le manuscrit quand on recolle les virgules (0,063 dans le tableau, où la liste change). Il reste à 0,096 quand on recolle autant d’espaces sûrs, tirés au hasard. Pour les autres couples, les deux opérations se valent : 0,084 et 0,080.
- **Dans les pages A, l’écart est plus petit.** Les autres couples donnent de 0,046 à 0,047 dans le manuscrit et de 0,010 à 0,024 en moyenne dans le procédé, avec des plages qui se recouvrent en partie. Entre mots longs, on ne voit pas d’écart net.
- **Le texte de Timm et Schinner est du côté du procédé.** Il est deux fois plus court que les pages B. Ramené à cette taille, le manuscrit garde encore en moyenne 0,076 dans ZL, 0,064 avec les virgules recollées et 0,093 dans IT.
- **Une nouvelle recherche de réglages ne comble pas l’écart, mais elle ne le visait pas.** La version 6 a été réglée de nouveau sur les pages A, dans chaque lecture, avec quatre recherches de 59 essais. Sur les pages B, les autres couples donnent alors de 0,008 à 0,022 en moyenne. Cette recherche rapproche le procédé du manuscrit sur 13 mesures, comme la longueur des mots, les répétitions ou la part des formes uniques. Elles réagissent de façon irrégulière à la règle d’accord, dont il est question plus bas.

## L’écart se trouve en grande partie entre mots longs (22 décembre)

On partage les autres couples en deux : ceux de deux mots longs, et ceux qui ont au moins un mot plus court. On ajoute aussi les dix réglages des versions 1 à 5 du procédé, déposés avec les études 79 à 82. Six ont été mis au point sur les pages B. Ils appliquent la règle d’accord de 53 à 91 fois sur 100.

| Pages B | Autres couples | Deux mots longs | Un mot plus court |
|---|---:|---:|---:|
| Voynich, ZL | 0,099 | 0,066 | 0,033 |
| Voynich, ZL, virgules recollées | 0,077 | 0,055 | 0,022 |
| Voynich, IT | 0,102 | 0,068 | 0,034 |
| Procédé, douze réglages publiés | 0,013 – 0,049 | 0,003 – 0,017 | 0,010 – 0,032 |
| Procédé, douze réglages publiés, virgules recollées | 0,013 – 0,049 | 0,004 – 0,022 | 0,009 – 0,027 |
| Timm et Schinner | 0,027 | 0,003 | 0,024 |
| Latin, Pline 16 | 0,162 | 0,014 | 0,147 |
| Pline chiffré par Naibbe | 0,150 | 0,072 | 0,078 |

Pour le procédé, on donne la plus petite et la plus grande des douze moyennes, chacune sur vingt tirages.

- **Aucun réglage publié n’atteint ces apports.** Sur une même partition, ZL dépasse le procédé dans 480 comparaisons sur 480, pour la somme des autres couples comme pour les mots longs. Le plus proche est un réglage de la version 3 qui applique l’accord 91 fois sur 100.
- **Les mots longs portent la plus grande part de l’écart**, de 73 à 119 % selon le réglage et la lecture. Au-delà de 100 %, le procédé donne déjà plus de lien que le manuscrit aux couples qui ont un mot plus court : c’est le cas de deux réglages avec les virgules recollées. Sur ces couples, ZL ne dépasse le procédé que 357 fois sur 480.
- **Cette part dépend du seuil.** Si un mot est long dès quatre caractères, les couples de deux mots longs portent tout l’écart, et les autres n’apportent presque plus rien au manuscrit (0,002 bit, et 0,000 avec les virgules recollées). S’il en faut six, ces couples ne forment plus que 20 à 25 % du manuscrit et portent de 22 à 37 % de l’écart. Aux trois seuils, ZL dépasse le procédé entre mots longs dans 480 comparaisons sur 480.
- **Elle dépend aussi de la façon de compter.** Les autres couples sont un peu plus nombreux dans les mélanges que dans le texte, et le calcul ci-dessus écarte cette différence. Si on la leur attribue, leur apport monte à 0,119 dans ZL et à 0,091 avec les virgules recollées, contre 0,020 à 0,054 pour les réglages publiés. ZL reste devant 480 fois sur 480, mais les mots longs ne portent plus que de 48 à 74 % de l’écart.
- **Le texte de Timm et Schinner et le latin de Pline ne se répartissent pas non plus comme le manuscrit.** F n’y voit presque pas de lien entre mots longs. Pour le latin, cela tient en partie à la mesure : F compte des mots entiers, et les mots longs de Pline se répètent peu. Le même livre chiffré par la méthode Naibbe a autant de lien que le manuscrit entre mots longs, mais plus du double sur les couples qui ont un mot plus court. Avec l’autre façon de compter, c’est l’inverse : moitié plus entre mots longs (0,075 contre 0,050), et à peu près autant sur les autres (0,075 contre 0,069).

## Un réglage comble l’écart sur la somme des autres couples (22 décembre)

La règle d’accord s’applique 28 fois sur 100 dans les versions 6 et 7. On l’a appliquée toujours, sans rien changer d’autre. La colonne « Fin du mot » donne J2 sur les autres couples.

| Pages B | F | Coupe possible | Autres couples | Dont mots longs | Fin du mot |
|---|---:|---:|---:|---:|---:|
| Voynich, ZL | 0,212 | 0,113 | 0,099 | 0,066 | 0,207 |
| Procédé v7, réglages publiés | 0,153 | 0,116 | 0,037 | 0,011 | 0,097 |
| Procédé v7, accord toujours appliqué | 0,230 | 0,129 | 0,101 | 0,031 | 0,289 |
| Voynich, ZL, virgules recollées | 0,140 | 0,063 | 0,077 | 0,055 | 0,195 |
| Procédé v7, virgules recollées, réglages publiés | 0,172 | 0,134 | 0,038 | 0,015 | 0,106 |
| Procédé v7, virgules recollées, accord toujours appliqué | 0,248 | 0,142 | 0,106 | 0,039 | 0,311 |

- **Sur la somme des autres couples, la version 7 rejoint le manuscrit.** Sur une même partition, ZL ne la dépasse plus que 5 fois sur 20. Avec les virgules recollées, c’est elle qui dépasse ZL à chaque fois. Avec l’autre façon de compter, elle reste un peu en dessous quand les virgules sont coupées (0,107 contre 0,119, et ZL la dépasse 13 fois sur 20) et passe au-dessus quand elles sont recollées (0,113 contre 0,091). Dans les pages A aussi, les sommes se rejoignent : 0,044 et 0,046 dans le procédé, 0,047 et 0,046 dans ZL.
- **La somme est atteinte, mais pas la répartition.** Les couples de deux mots longs apportent encore moins que dans ZL : 0,031 contre 0,066, et 0,039 contre 0,055 avec les virgules recollées. Ceux qui ont un mot plus court apportent 2,1 et 3,1 fois plus, ou 1,2 et 1,8 fois plus avec l’autre façon de compter. Aux seuils de quatre et de six caractères, on retrouve cet excès. On retrouve aussi ce manque, sauf à quatre caractères avec les virgules recollées, où ZL ne dépasse la version 7 que 11 fois sur 20. La section suivante montre d’où vient le manque.
- **La fin du mot précédent pèse trop.** Avec un accord à 80 %, aucune des deux lectures de ZL ne réunit les deux valeurs. Virgules coupées, la fin du mot concorde (0,211 contre 0,207), mais pas la somme des autres couples (0,072 contre 0,099). Virgules recollées, la somme concorde (0,077 des deux côtés), mais la fin du mot pèse encore trop (0,226 contre 0,195).
- **Le lien total, F, dépend aussi du taux de coupe.** Avec l’accord toujours appliqué et les virgules recollées, il est trop élevé (0,248 contre 0,140). Un taux de coupe de 3 %, au lieu de 9,4 %, le ramène à 0,151 et change peu les autres couples (0,100 au lieu de 0,106). Avec les virgules coupées, le même taux le fait tomber trop bas (0,145 contre 0,212).
- **Dans la version 6, ce changement ne suffit pas.** Elle n’a pas le retour aux cinquante mots favoris, et elle ne fait que la moitié environ du chemin : de 0,022 à 0,054, et à 0,052 avec les virgules recollées.

Ce n’est pas une explication du manuscrit. Le réglage a été choisi en connaissant le résultat à atteindre, sur une version que l’étude 82 avait écartée, et il n’a pas été jugé sur des mesures tenues à part. Il montre seulement qu’un texte sans signification peut atteindre ce niveau sur la somme des autres couples.

## Force du lien et nombre des couples (22 décembre)

L’apport d’un groupe de couples mêle deux choses : le nombre de ces couples et la force de leur lien, c’est-à-dire leur lien moyen. Or F ne voit presque aucun lien entre des mots rares, car une suite doit revenir pour être apprise. Deux textes peuvent donc différer seulement parce que leurs mots ne reviennent pas aussi souvent. On range ici les autres couples selon la longueur de leurs deux mots et la fréquence du plus rare des deux.

| Pages B | Deux mots longs et fréquents : part des couples | Force de leur lien | Deux mots fréquents, dont un plus court : force du lien | Autres couples, à composition égale |
|---|---:|---:|---:|---:|
| Voynich, ZL | 14,8 % | 0,42 | 0,17 | 0,089 |
| Voynich, ZL, virgules recollées | 14,6 % | 0,40 | 0,14 | 0,070 |
| Voynich, IT | 15,4 % | 0,41 | 0,17 | 0,088 |
| Procédé, douze réglages publiés | 3,8 – 11,5 % | 0,06 – 0,23 | 0,05 – 0,19 | 0,029 – 0,077 |
| Procédé, douze réglages publiés, virgules recollées | 4,3 – 10,9 % | 0,08 – 0,24 | 0,06 – 0,19 | 0,033 – 0,071 |
| Procédé v7, accord toujours appliqué | 6,3 % | 0,39 | 0,35 | 0,127 |
| Procédé v7, virgules recollées, accord toujours appliqué | 7,2 % | 0,43 | 0,40 | 0,116 |

La dernière colonne range les couples en douze classes, deux de longueur et six de fréquence. Elle additionne la force du lien de chacune, multipliée par la part que cette classe a dans ZL. Elle ne compare donc plus que la force du lien.

- **Les mots longs et fréquents font presque tout le lien entre mots longs** : 0,062 des 0,066 bit dans ZL, et la totalité avec les virgules recollées. Le procédé a moins de ces couples, car ses mots longs reviennent moins. Dans ZL, 34 % des mots sont longs et fréquents, contre 24 % dans la version 7.
- **Avec les réglages publiés, leur lien est aussi plus faible.** ZL dépasse le procédé dans 480 comparaisons sur 480. À composition égale, l’écart sur l’ensemble des autres couples diminue, et ZL n’est plus devant que 428 fois sur 480. Un réglage publié s’approche même du manuscrit : 0,077 contre 0,089, et 0,071 contre 0,070 avec les virgules recollées. C’est celui de la version 3 qui applique l’accord 91 fois sur 100. Mais c’est par compensation. Son lien entre mots longs et fréquents reste bien plus faible (0,23 et 0,24, contre 0,42 et 0,40), et les couples qui ont un mot plus court y donnent plus que dans ZL, à composition égale (0,036 contre 0,027, et 0,027 contre 0,017). Cette proximité dépend aussi de la façon de ranger les fréquences ([détail](METHODS.md#strength-of-the-link-and-number-of-pairs-22-december)).
- **Avec l’accord toujours appliqué, le lien de la version 7 est aussi fort ou plus fort.** Entre mots longs et fréquents, ZL ne la dépasse plus que 6 fois sur 20 dans chaque lecture. À composition égale, c’est elle qui dépasse ZL à chaque fois. Il lui manque donc des mots longs qui reviennent, pas un lien entre eux. La version 6 atteint aussi le niveau de ZL à composition égale (0,087 et 0,084), mais là aussi par compensation : son lien entre mots longs et fréquents reste deux fois plus faible environ (0,20 et 0,22).

## Le lien passe en grande partie par le bord des mots (22 décembre)

On échange, dans chaque page, des mots qui ont le même premier et le même dernier caractère. La suite des débuts et des fins de mots ne change pas, mais les deux tiers environ des mots changent. Si le lien ne tenait qu’à ces bords, il ne baisserait pas. Un témoin montre ce qui reste quand autant de mots sont échangés sans regarder leurs bords.

| Pages B | F | Mots changés | Part gardée, mêmes bords | Part gardée, témoin |
|---|---:|---:|---:|---:|
| Voynich, ZL | 0,212 | 67 % | 55 % | 13 % |
| Voynich, ZL, virgules recollées | 0,141 | 70 % | 58 % | 11 % |
| Voynich, IT | 0,190 | 68 % | 57 % | 13 % |
| Procédé v6, 3 tirages | 0,107 – 0,122 | 63 % | 44 – 49 % | 19 – 21 % |
| Procédé v7, 3 tirages | 0,147 – 0,156 | 60 % | 54 – 60 % | 24 – 28 % |
| Procédé v7, accord toujours appliqué, 3 tirages | 0,227 – 0,239 | 59 – 60 % | 66 – 71 % | 17 – 20 % |
| Timm et Schinner | 0,084 | 63 % | 38 % | 17 % |
| Latin, Pline 16 | 0,159 | 43 % | 32 % | 24 % |
| Pline chiffré par la méthode Naibbe | 0,161 | 67 % | 5 % | 3 % |

- Si on exige les mêmes deux premiers et deux derniers caractères, un tiers des mots du manuscrit change. Il garde alors de 83 à 89 % du lien, contre 40 à 46 % pour le témoin.
- Un reste demeure. Cet échange plus strict a été refait vingt fois dans chacune des trois lectures du manuscrit, ZL, ZL aux virgules recollées et IT. Le lien du manuscrit dépasse celui de 59 de ces 60 versions. Les mots entiers, ou des caractères plus éloignés du bord, y comptent donc aussi un peu.
- Ce reste est plus petit dans le procédé. Il garde de 93 à 103 % de son lien avec ses réglages publiés, et de 95 à 97 % avec l’accord toujours appliqué. Mais un quart seulement de ses mots change, ce qui rend la comparaison moins nette.
- Pour l’échange à un seul caractère, le total du manuscrit se comporte comme celui du procédé, et non comme celui de la prose latine de Pline ou de sa version chiffrée, où les bords des mots comptent bien moins. Cette différence avec Pline n’est pas un argument contre une langue : la proposition 28, citée plus bas, trouve un lien aussi fort entre les bords des mots dans un poème latin.
- Hors des coupes possibles, le manuscrit s’écarte aussi du procédé réglé après coup : il garde 55 à 56 % de son lien, contre 80 à 92 % quand la version 7 applique toujours l’accord.

## Travaux proches

Le lien entre la fin d’un mot et le début du suivant est connu depuis Currier. L’[étude 86](../2026-12-13-signes-aux-espaces/RAPPORT.md) le rappelle.

La [proposition 7](https://github.com/alxbouchard/voynich-research/pull/7), de marceloadryao (stolenangel), ouverte le 14 décembre et non intégrée, avait déjà comparé le Voynich B à la version 4 du procédé, sur un tirage ([rapport à la révision `5b9e144`](https://github.com/alxbouchard/voynich-research/blob/5b9e144456b4824b73abcdbbaae1c030723c4e9e/research/2026-12-14-distributional-grammar-audit/RAPPORT.md)). Avec des classes de mots, elle mesure 0,195 bit entre voisins en ZL et 0,204 en IT, contre 0,034 dans le procédé. Elle désigne aussi `s aiin`, `r aiin` et `or aiin` comme de faux espaces probables. Ses chiffres n’ont pas été recalculés ici. L’[étude 155](../2026-12-15-fins-de-ligne/METHODS.md) a repris une autre de ses mesures.

La [proposition 28](https://github.com/alxbouchard/voynich-research/pull/28), de rrhoopes3, elle aussi ouverte, mesure le lien entre les deux signes qui touchent l’espace ([rapport à la révision `b42acc7`](https://github.com/alxbouchard/voynich-research/blob/b42acc797f9e1356bafb83a51dc6e0621a834f62/research/2026-12-19-bords-des-mots/RAPPORT.md), CC BY 4.0). Elle ne compare que les premiers et les derniers signes des mots voisins. Entre eux, elle trouve que ce lien porte presque toute la dépendance. Dans ses pages B, il passe de 0,247 à 0,207 bit en ZL quand les groupes sont réunis aux espaces douteux, et il vaut 0,153 bit entre mots d’au moins cinq caractères. Elle avait aussi comparé le manuscrit à trente textes fabriqués qui n’ont que ce lien, et trouvé un petit reste. Elle n’a pas fait tourner les procédés de ce dépôt.

La [proposition 35](https://github.com/alxbouchard/voynich-research/pull/35) porte, d’après son titre, sur les fins de ligne et les générateurs. Sa licence exclut l’usage par cet assistant. Son contenu n’a pas été ouvert.

Plusieurs études antérieures lisent déjà ZL avec les deux traitements des espaces douteux, par exemple l’[étude 33](../2026-11-18-otoldy-dessin/RAPPORT.md). Le présent rapport ajoute la part des coupes, la comparaison avec le procédé selon la longueur et la fréquence des mots, l’effet de la règle d’accord et les échanges à bords égaux.

## Ce que cela dit, et ne dit pas

- Dans les pages B, hors des coupes possibles, le manuscrit devance tous les réglages publiés du procédé. Cette avance ne se réduit pas aux espaces douteux. Une grande part se trouve entre mots longs, notamment parce que le manuscrit les répète plus. Mais changer une seule valeur de la version 7 l’efface sur la somme des autres couples, longs et plus courts réunis, sans l’effacer entre mots longs, faute de mots longs qui reviennent. Sur le lien total, elle n’existe déjà plus face à la version 7 publiée quand les virgules sont recollées (0,140 contre 0,172). Le niveau de ce lien ne peut donc pas servir d’argument pour une langue.
- Aucun texte fabriqué essayé ici ne reproduit toutes les parties de ce lien. Cela ne prouve pas qu’aucun ne le peut : deux réglages seulement ont été changés dans ce but.
- Un total peut cacher sa composition. C’était le cas de F, puis de la somme des autres couples, puis de l’apport des mots longs, qui mêle leur nombre et la force de leur lien.
- Une fois l’accord toujours appliqué, il manque surtout à la version 7 des mots longs qui reviennent, et le lien y est trop fort quand un des deux mots est plus court. Les 13 mesures qui servent à régler le procédé ne poussent pas de façon régulière vers plus d’accord. Elles donnent ensemble une distance au manuscrit, que la recherche de réglages essaie de réduire et où le lien entre voisins ne compte pas. Cette distance change de −23 à +5 % avec un accord à 80 %, et de −10 à +3 % quand il est toujours appliqué. Il faudrait leur ajouter une mesure du lien entre voisins selon la longueur des mots, et une de la fréquence des mots longs, puis juger le résultat sur des mesures tenues à part.
- Des suites comme `chedy qokeey` ou `shedy qokaiin` reviennent d’une page à l’autre. Ce calcul ne distingue pas une formule recopiée d’une contrainte de syntaxe.
- La conclusion de l’étude 83 portait sur la hausse du lien après fusion des signes. La correction des pages ne la change pas, mais ses chiffres pour le texte de Timm et Schinner changent ([voir plus bas](#correction)). On n’a pas vérifié si cette hausse dépend aussi des virgules.
- Une comparaison au niveau du mot qui lit ZL avec `lire_ivtff` coupe les mots aux virgules par défaut. La refaire avec les virgules recollées montrerait si sa conclusion en dépend. Cette étude ne dit pas quelles conclusions antérieures en dépendent.

<a id="correction"></a>

## Ce qui a changé

La première version est à la [révision `5f4022a`](https://github.com/alxbouchard/voynich-research/blob/5f4022aae2b479e07a0e54a1cea383b66afe3ed4/research/2026-12-21-espaces-douteux/RAPPORT.md). Ses scripts, ses sorties et les valeurs de ses tableaux n’ont pas été modifiés. Une ligne a été ajoutée au premier tableau. Les numéros de ligne ci-dessous sont ceux de cette révision.

1. **La conclusion** (lignes 5, 98, 103 et 104). Elle disait que l’écart se ferme des deux côtés avec les virgules recollées et que l’avance du manuscrit n’est pas une propriété stable. Elle ne regardait que des totaux sur l’ensemble des couples, et les seules versions 6 et 7.
2. **L’étape de coupe.** Le rapport n’en parlait pas, alors que l’étude 79 la décrit et qu’elle fournit la plus grande part de F dans le procédé.
3. **Le texte de Timm et Schinner** (ligne 51). Son fichier commence par 35 lignes de commentaires et annonce des pages de 29 lignes. Le découpage repris de l’étude 83 lisait les commentaires comme du texte et coupait toutes les 30 lignes. Presque chaque tranche mêlait deux vraies pages. Or ce texte recopie ses mots à l’intérieur d’une page, et les deux moitiés d’une page pouvaient servir l’une à apprendre, l’autre à mesurer. Sur les vraies pages, F passe de 0,131 à 0,086.
4. **Le mot « gagner »** (lignes 5, 13 et 26). Le rapport disait que le mot précédent « fait gagner » des bits. F est une différence avec des mots mélangés, et le résultat brut est négatif.
5. **Le contrôle du procédé** (ligne 63). Le rapport le disait conforme à la note, sans voir que la raison donnée par la note n’était pas la principale.
6. **Les couples presque identiques** (ligne 64). « Ils ne portent pas l’écart » était trop fort.
7. **Les travaux proches** (ligne 68). La comparaison avec le procédé de copie y passait pour nouvelle. La proposition 7 en avait déjà publié une, une semaine plus tôt.
8. **Les mots du procédé** (ligne 105). Le rapport disait que ses mots non recopiés sont tirés un à un d’une réserve. Environ un mot sur cinq est en fait une retouche d’un mot voisin de la ligne.
9. **Des précisions** (lignes 57, 63, 76 et 99). Dans l’autre lecture de la règle, chaque texte a ses propres partitions. Le supplément du latin n’est plus comparé à celui du Voynich B, car il dépend de la taille du texte. Le renvoi aux « soudures » de l’étude 82 est retiré. Dans les pages A, vingt tirages donnent un écart moins net que six.

<a id="autres-etudes"></a>

Le découpage décrit au point 3 ci-dessus touche aussi l’étude 83. Sur vingt graines, sa mesure du texte de Timm et Schinner passe de 0,134 à 0,083 avec les vraies pages. Après la fusion des signes, le lien vaut 0,72 fois celui d’avant, contre 0,86 avec l’ancien découpage. L’étude 83 avait publié 0,75, sur un seul tirage. Avec ce tirage et les vraies pages, on trouve 0,74. Le lien baisse dans les deux cas, comme elle l’écrivait.

Les études [68](../2026-12-08-message-ou-generateur/mesures.py), [75](../2026-12-15-transposition/transposition.py), [76](../2026-12-16-repertoire/repetition.py), [77](../2026-12-17-roues-combinatoires/roues.py), [78](../2026-12-18-listes-et-nombres/listes.py) et [79](../2026-12-19-fabrication/batterie.py) lisent aussi ce fichier avec ses commentaires. Le [rapport de l’étude 76](../2026-12-16-repertoire/RAPPORT.md) le signalait déjà pour son propre calcul. Les fonctions des études 68, 76, 77, 78 et 79 ont été relancées avec les deux lectures. Leurs verdicts portent sur le manuscrit et tiennent. Leurs chiffres pour ce texte changent. Deux phrases ne tiennent plus, et une troisième tient moins bien :

- [Étude 68](../2026-12-08-message-ou-generateur/RAPPORT.md), ligne 81 : le générateur ne répète plus un mot « aussi souvent que le hasard », mais 0,81 fois autant.
- [Étude 78](../2026-12-18-listes-et-nombres/RAPPORT.md), ligne 22 : l’excès vertical des pages B (1,68 et 1,70 fois le hasard) n’est plus « égal à celui du générateur ». Celui-ci passe de 1,61 à 1,28.
- [Étude 76](../2026-12-16-repertoire/RAPPORT.md), ligne 43 (45 depuis l’erratum) : le Voynich « se comporte comme le texte du générateur sans message » pour les répétitions immédiates. Ce texte passe de 0,89 à 0,79 fois le hasard, et le Voynich va de 1,04 à 1,16. La ligne « compatible avec toutes les mesures » du récapitulatif s’appuie en partie sur cette comparaison.

Le compte de l’[étude 79](../2026-12-19-fabrication/RAPPORT.md) (ligne 51, 6 mesures sur 11) reste juste, mais pas avec les mêmes mesures. Avec les vraies pages, la ressemblance entre mots voisins entre dans son intervalle, et l’alignement vertical en sort : il vaut 1,28 avec les 500 mélanges de l’étude 78, sous le minimum de 1,3216. Avec les 30 mélanges de l’étude 79, on obtient 1,326, donc 7 mesures, mais ce tirage est favorable : 16 graines sur 200 seulement atteignent ce minimum.

Les rapports des études 68, 76, 78, 79 et 83 ont ensuite reçu un erratum daté, et celui de l’étude 75 une réserve. Leur texte d’origine, leurs tableaux, leurs scripts et leurs sorties n’ont pas été modifiés. Les solveurs des études 68 et 75 n’ont pas été relancés. On ne sait donc pas si le gain que l’étude 75 mesure sur ce texte change. L’indice des études 77 et 79 qui compare les deux ordres d’un couple, `a b` et `b a`, change un peu d’un lancement à l’autre. Sur quatre lancements, il reste entre 0,15 et 0,16 dans les deux cas (sortie non archivée).

## Limites

- Calcul après coup, sur des données déjà vues. La note préalable n’a pas été déposée dans le dépôt avant le calcul. Les analyses du 22 décembre ont été choisies pour éprouver une conclusion déjà publiée.
- Les coupes possibles sont définies par les finales du procédé. Ce groupe contient donc aussi de vrais mots courts du manuscrit, comme `ar` ou `ol`.
- Le partage entre mots longs et mots plus courts a été ajouté après les quatre autres scripts du 22 décembre, quand une relecture du texte corrigé a montré que l’égalité obtenue en appliquant toujours la règle d’accord ne valait que pour une somme. Le contrôle par fréquence a été ajouté après une autre relecture, qui a montré que ce partage mêlait le nombre des couples et la force de leur lien. La seconde façon de compter vient d’une dernière vérification.
- Aucun réglage n’a été trouvé qui rende à la fois le total, les autres couples, la fin du mot et les mots longs. Pour viser ces quatre valeurs, on n’a fait varier que la règle d’accord et le taux de coupe.
- Seule ZL permet de recoller. IT tranche chaque espace sans signaler le doute.
- Aucune marge d’erreur formelle. La dispersion entre partitions des pages et entre graines est donnée à la place.
- Un seul texte latin, un seul texte chiffré et un seul texte de Timm et Schinner servent de repères. Ils sont plus courts que les pages B, sauf le texte chiffré.
- Code, calculs et rédaction par un assistant IA, Claude d’Anthropic. La correction du 22 décembre vient du même assistant, après plusieurs relectures par d’autres instances de cet assistant. Aucune relecture humaine indépendante.

## Sources et crédits

- Transcriptions ZL de René Zandbergen et Gabriel Landini, et IT de Takeshi Takahashi, avec les contributeurs nommés dans leurs en-têtes, lues dans les fichiers IVTFF de [`voynich_20261028/data`](../../voynich_20261028/data/). Voir les [crédits du dépôt](../../NOTICE.md).
- Texte généré de Torsten Timm et Andreas Schinner, [licence MIT](../../voynich_phase38/sources/timm/LICENSE), dans [`voynich_phase6/data`](../../voynich_phase6/data/).
- Pline, *Histoire naturelle*, livre 16, et un chiffrement de ce livre par la méthode Naibbe de Michael A. Greshko, dans [`voynich_20261028/controls`](../../voynich_20261028/controls/), avec [sa licence](../../voynich_20261028/controls/LICENSE_GRESHKO).
- Procédé de copie des [études 79 à 82](../2026-12-19-fabrication/RAPPORT.md) et mesure de l’[étude 83](../2027-01-02-signes-interchangeables/fusion.py). Les scripts importent sans les modifier des modules des études 68, 76 à 79, 81 et 83.
- Calculs, scripts et rédaction : Claude (Anthropic), dans une session Claude Code des 21 et 22 décembre 2026, à partir du code de ces études et à la demande du responsable du dépôt.

## Reproduction

Depuis ce dossier, avec Python 3.9 ou plus récent et la seule bibliothèque standard. Chacune des cinq premières commandes prend moins d’une minute.

```sh
python3 -B decomposition.py DECOMPOSITION.json
python3 -B dispersion.py DISPERSION.json
python3 -B espaces.py ESPACES.json
python3 -B couples.py COUPLES.json
python3 -B bruit.py BRUIT.json
```

Les cinq suivantes ont été ajoutées le 22 décembre. Elles occupent tous les cœurs. Sur quatre cœurs, les quatre premières prennent de deux à six minutes chacune, et la dernière une à deux minutes.

```sh
python3 -B reregler.py REREGLAGE.json
python3 -B controles.py CONTROLES.json
python3 -B repartition.py REPARTITION.json
python3 -B echanges.py ECHANGES.json
python3 -B timm.py TIMM.json
```

Les commandes réécrivent les sorties archivées. On doit retrouver les mêmes octets. Pour les garder intactes, travailler dans une copie. Les sorties viennent de Python 3.13. Un second passage dans une copie propre, avec Python 3.9, les a redonnées à l’octet près. `timm.py` a été complété ensuite pour les errata ; sa nouvelle sortie est elle aussi la même avec les deux versions de Python. `bruit.py` lit `DECOMPOSITION.json`, `controles.py` lit `REREGLAGE.json` et `repartition.py` lit `CONTROLES.json`. `espaces.py`, `reregler.py`, `controles.py` et `repartition.py` écrivent une copie temporaire de ZL sans virgules hors du dépôt et l’effacent à la fin.
