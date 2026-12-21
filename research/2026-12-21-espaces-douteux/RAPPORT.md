# Le Voynich enchaîne-t-il ses mots plus que le texte fabriqué ?

21 décembre 2026. **Aucun déchiffrement. Aucune traduction.** Les formes citées désignent des suites de signes.

**Résultat.** L’avance du Voynich B sur le procédé de copie dépend de la lecture des espaces douteux. La convention du dépôt coupe les mots à chaque espace douteux de ZL. Avec elle, le mot précédent fait gagner 0,212 bit par mot dans les pages B de ZL et 0,186 dans celles d’IT. Six tirages du procédé, versions 6 et 7, donnent de 0,112 à 0,156. Selon la règle écrite avant le calcul, cet écart n’est pas retenu, car IT ne la passe pas. On peut aussi recoller ces espaces dans le manuscrit et reconstruire le procédé sur la même lecture. Le manuscrit (0,139) tombe alors dans la plage du procédé (0,122 à 0,186). Il y reste pour les trois autres composantes mesurées. Ces espaces séparent par exemple `or aiin`. Dans la prose des pages B, ZL l’écrit 20 fois avec un espace sûr, 24 fois avec un espace douteux et 23 fois sans espace.

Étude exploratoire, calculée après coup sur des transcriptions déjà étudiées. La [note écrite avant le calcul](AVANT.md) n’a pas été commitée avant le calcul et ne prévoyait pas l’analyse des espaces douteux.

[English methods](METHODS.md) · [Décomposition](DECOMPOSITION.json) · [Dispersion](DISPERSION.json) · [Espaces douteux](ESPACES.json) · [Couples](COUPLES.json) · [Bruit des mélanges](BRUIT.json)

## D’où vient la question

L’[étude 83](../2027-01-02-signes-interchangeables/RAPPORT.md), faite les 8 et 9 décembre 2026 malgré la date de son dossier, jugeait la hausse de la dépendance entre mots voisins quand on fusionne des signes, c’est-à-dire un rapport. Ses [résultats](../2027-01-02-signes-interchangeables/RESULTATS.json) donnent aussi les niveaux de départ. Sur des pages tenues à part, le mot précédent fait gagner 0,216 bit par mot dans le Voynich B en ZL et 0,1857 en IT. Le gain est de 0,1061 dans le texte fabriqué de la version 6, sur un seul tirage. Il est de 0,1425 dans le texte de Timm et Schinner et de 0,1629 dans le latin de Pline. Le procédé de copie rendrait-il mal ce que le mot précédent annonce du suivant ?

## Ce qui a été écrit avant le calcul

La [note](AVANT.md) a été rédigée et horodatée le 21 décembre 2026 à 22 h 56 UTC, avant tout calcul, dans la même session. Elle ne constitue pas un gel au sens du dépôt : l’ordre des décisions ne peut pas être vérifié dans Git. Son empreinte SHA-256 est `853e8e8ed4db17746c96074ad7a0106c6bac00f2eb30b81698c79a5e0758a9eb`.

- **Question 1.** L’écart est retenu si ZL B et IT B dépassent le maximum des six tirages B du procédé et si l’écart dépasse l’étendue de la mesure sur cinq partitions des pages. La note ne dit pas de quelle étendue il s’agit. On a pris celle de la transcription concernée, sur la partition paire et impaire et quatre partitions aléatoires.
- **Question 2.** Description sans règle de décision. Quelle part de la dépendance passe par la seule fin du mot précédent ? Que le mot entier ajoute-t-il ? Quelle part revient aux couples identiques ou à un caractère près ? La note attendait un supplément net du mot entier en latin et un procédé expliqué surtout par la fin du mot. Sinon, la décomposition n’était pas interprétable.

Quatre analyses ont été ajoutées après les premiers résultats : la liste des couples, la dispersion sur six autres partitions, le traitement des espaces douteux et le contrôle des mélanges. Le traitement des espaces douteux a été décidé au vu des couples qui portaient le supplément du mot entier.

## Mesure

La mesure **F** est celle de l’étude 83 (`fusion.py`). On apprend sur une page sur deux à prédire un mot d’après le précédent, avec le lissage de Witten et Bell. Sur les autres pages, on compte les bits gagnés par rapport à une prédiction qui ignore le mot précédent. Les deux sens sont moyennés. On retranche le même gain calculé sur des mots mélangés dans chaque page, avec cinq mélanges.

Deux prédicteurs s’ajoutent, mesurés de la même façon :

- **J2** ne connaît que les deux derniers caractères EVA du mot précédent ;
- **H2** ajoute l’identité du mot entier par-dessus J2.

**LEX = H2 − J2** est ce que le mot entier apporte au-delà de sa fin. J1 et H1, avec un seul caractère de fin, figurent dans [les sorties](DECOMPOSITION.json).

Le calcul de F a été réécrit d’après `fusion.py`. Sur les mêmes pages et avec les mêmes mélanges, il donne exactement la même valeur. Les écarts aux valeurs publiées viennent donc du seul tirage des mélanges. Avec vingt graines, la mesure de ZL B va de 0,207 à 0,219. La valeur publiée (0,216) et celle d’ici (0,212) sont dans cette plage. Il en va de même pour les huit textes de l’étude 83 ([détail](BRUIT.json)).

## Avec la convention du dépôt

Bits par mot, moins la référence mélangée. Partition paire et impaire des pages.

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
| Latin, Pline 16 | 0,158 | 0,175 | 0,054 | 0,229 |
| Pline chiffré par Naibbe | 0,161 | 0,079 | 0,132 | 0,212 |

Les versions 6 et 7 du procédé viennent de l’[étude 82](../2026-12-30-formes-uniques/RAPPORT.md). Elles sont réglées sur les pages A et appliquées sans retouche aux pages B. L’étude 82 a retenu la version 6 et écarté la version 7, qui ajoutait un écart sur les pages B. Sur six autres partitions aléatoires des pages, F va de 0,194 à 0,216 pour ZL B, de 0,166 à 0,194 pour IT B et de 0,138 à 0,169 pour la version 7.

**Question 1 : écart non retenu.** Les deux transcriptions dépassent les six tirages. ZL passe aussi la seconde condition, avec 0,212 − 0,156 = 0,056 pour une étendue de 0,021. IT ne la passe pas, avec 0,186 − 0,156 = 0,030 pour une étendue de 0,038. Face à la seule version 6, l’écart passerait dans les deux transcriptions, mais la règle portait sur les six tirages. Une autre lecture de la règle compare le minimum du manuscrit au maximum du procédé, sur toutes ces partitions. Elle donne la même conclusion : 0,191 contre 0,167 pour ZL, 0,163 contre 0,167 pour IT.

**Question 2 : la fin du mot porte l’essentiel.**

- Les deux derniers caractères du mot précédent prédisent mieux le mot suivant que l’identité du mot seule. Pour ZL B, J2 vaut 0,329 et F 0,212. Une fin de mot revient plus souvent qu’un mot entier, ce qui avantage J2 sur des pages tenues à part. C’est le cas dans tous les textes sauf un. Le mot entier, ajouté par-dessus, apporte 0,087 dans le manuscrit et de 0,030 à 0,047 dans le procédé.
- Le Pline chiffré par Naibbe est le seul texte au profil inverse : 0,079 par la fin du mot, 0,132 par le mot entier. Ce chiffre fait passer la dépendance par l’identité des mots, le manuscrit par leur fin. C’est un seul chiffre, avec ses propres tables. On ne peut pas en tirer une règle pour tous les chiffres dits bavards.
- Les contrôles se comportent comme la note l’annonçait. Le latin montre un supplément net du mot entier : 0,054, et de 0,056 à 0,064 sur six partitions. Il reste plus faible que celui du Voynich B. LEX dépend aussi de la taille du texte et de la richesse du vocabulaire. Il ne se compare donc qu’entre textes semblables sur ces deux points, ici le manuscrit et le procédé.
- Les couples identiques, comme `qokedy qokedy`, ou à un caractère près forment 4 à 5 % des couples voisins du manuscrit, et 3 à 4,5 % dans le procédé. Leur apport brut à F, avant le retrait de la référence mélangée, ne dépasse pas 0,012 bit par mot. Ils ne portent pas l’écart.

## Travaux proches

Le lien entre la fin d’un groupe et le début du suivant est connu depuis Currier. L’[étude 86](../2026-12-13-signes-aux-espaces/RAPPORT.md) le rappelle. La [proposition 28](https://github.com/alxbouchard/voynich-research/pull/28), encore ouverte et non intégrée à ce dépôt, le mesure entre les deux signes qui touchent l’espace. Elle trouve que ce lien porte presque toute la dépendance entre voisins. Dans ses pages B, il passe de 0,247 à 0,207 bit en ZL quand les groupes sont réunis aux espaces douteux. Elle n’a pas fait tourner les procédés de ce dépôt. Le présent calcul rejoint ses observations avec une autre mesure. Il y ajoute la comparaison avec le procédé de copie sous une même lecture des espaces.

Plusieurs études antérieures lisent déjà ZL avec les deux traitements des espaces douteux, par exemple l’[étude 33](../2026-11-18-otoldy-dessin/RAPPORT.md).

## Les espaces douteux

Dans le format IVTFF, une virgule marque un espace dont le transcripteur n’est pas sûr ([définition](../../voynich_20261028/data/IVTFF_format.txt#L914-L915)). Dans la prose des pages B, ZL marque 1 634 séparations douteuses pour 19 076 séparations sûres. Dans les pages A, le compte est de 809 pour 8 971. IT ne marque aucun espace douteux. Le lecteur `lire_ivtff` du dépôt et celui de l’[étude 81](../2026-12-26-debuts-de-ligne/debuts.py) coupent les mots à chaque virgule. Le procédé tire sa réserve de mots de cette lecture.

Les couples qui portent le plus LEX dans ZL B sont `or aiin` (44 fois sur 29 pages), `shey qokain`, `ar aiin`, `qol chedy`, `shedy qokaiin`, `or aiiin`, `chedy qokeey` et `chedy qokain` ([liste](COUPLES.json)). `or aiin` et `ar aiin` s’écrivent aussi en un seul mot, `oraiin` et `araiin`. En recollant ses deux mots, 7,9 % des couples voisins de ZL B forment un mot présent ailleurs dans le même texte. Cette part tombe à 5,4 % quand les virgules sont recollées. Elle est de 5,8 % chez IT. L’[étude 82](../2026-12-30-formes-uniques/RAPPORT.md) appelait déjà « soudure » une forme unique qui se coupe en deux formes existantes.

| Prose des pages B | Espace sûr | Espace douteux | Sans espace |
|---|---:|---:|---:|
| `or aiin`, ZL | 20 | 24 | 23 (`oraiin`) |
| `ar aiin`, ZL | 15 | 9 | 9 (`araiin`) |
| `s aiin`, ZL | 17 | 18 | 85 (`saiin`) |
| `or aiin`, IT | 41 | — | 27 (`oraiin`) |

Le tiret indique qu’IT ne marque pas d’espace douteux.

On peut recoller les virgules dans le manuscrit et reconstruire le procédé sur la même lecture. La réserve de mots, la mise en page et les marques de début de ligne changent alors. Les réglages et les graines restent les mêmes.

| Texte, virgules recollées | F | J2 | LEX | H2 |
|---|---:|---:|---:|---:|
| Voynich B, ZL | 0,139 | 0,280 | 0,057 | 0,337 |
| Procédé v6, pages B | 0,122 – 0,165 | 0,247 – 0,282 | 0,043 – 0,060 | 0,290 – 0,342 |
| Procédé v7, pages B | 0,153 – 0,186 | 0,273 – 0,286 | 0,033 – 0,064 | 0,317 – 0,350 |
| Voynich A, ZL | 0,077 | 0,175 | 0,035 | 0,210 |
| Procédé v6, pages A | 0,078 – 0,089 | 0,228 – 0,243 | 0,023 – 0,027 | 0,251 – 0,270 |
| Procédé v7, pages A | 0,092 – 0,114 | 0,205 – 0,233 | 0,030 – 0,041 | 0,241 – 0,269 |

- **Pages B.** Le manuscrit tombe dans la plage des six tirages pour les quatre composantes. L’écart se ferme des deux côtés : F descend de 0,212 à 0,139 dans le manuscrit et monte de 0,112 – 0,156 à 0,122 – 0,186 dans le procédé. Sur la partition paire et impaire et quatre partitions aléatoires, F va de 0,131 à 0,157 pour ZL B et de 0,1045 à 0,1978 pour l’ensemble des tirages du procédé.
- **Pages A.** Le manuscrit passe sous le procédé pour F, de très peu (0,0775 contre 0,0784 à 0,1141), pour J2 (0,175 contre 0,205 à 0,243) et pour H2 (0,210 contre 0,241 à 0,270). Le procédé a été mis au point sur ces pages avec l’autre convention.

## Ce que cela dit, et ne dit pas

- L’avance du Voynich B sur le procédé n’est pas une propriété stable du manuscrit. Elle dépend du traitement de 8 % des séparations, celles que ZL marque comme douteuses. Elle ne peut pas servir d’argument pour une structure de langue absente du procédé.
- L’accord obtenu en recollant les virgules ne valide pas non plus le procédé. Il montre que cette mesure ne départage pas ici le manuscrit et le procédé.
- Des suites comme `chedy qokeey` ou `shedy qokaiin` reviennent d’une page à l’autre. Ce calcul ne distingue pas une formule recopiée d’une page à l’autre d’une contrainte de syntaxe. Le procédé ne recopie des suites de mots qu’à l’intérieur de la page. Ses autres mots sont tirés un à un d’une réserve commune.
- La conclusion de l’étude 83 portait sur la hausse après fusion des signes. Ce calcul ne la touche pas directement. On n’a pas vérifié si cette hausse dépend aussi des virgules.
- Une comparaison au niveau du mot qui lit ZL avec `lire_ivtff` coupe les mots aux virgules par défaut. La refaire avec les virgules recollées montrerait si sa conclusion en dépend. Cette étude ne dit pas quelles conclusions antérieures en dépendent.

## Limites

- Calcul après coup, sur des données déjà vues. La note préalable n’a pas été commitée avant le calcul. Le traitement des espaces douteux a été décidé au vu des couples.
- Trois graines par version du procédé. Ses réglages n’ont pas été refaits pour la lecture aux virgules recollées.
- Seule ZL permet de recoller. IT tranche chaque espace sans signaler le doute.
- Aucune marge d’erreur formelle. La dispersion entre partitions des pages et entre graines de mélange est donnée à la place.
- Un seul texte latin et un seul texte chiffré servent de repères.
- Code, calculs et rédaction par un assistant IA, Claude d’Anthropic. Aucune relecture humaine indépendante.

## Sources et crédits

- Transcriptions ZL de René Zandbergen et Gabriel Landini, et IT de Takeshi Takahashi, avec les contributeurs nommés dans leurs en-têtes, lues dans les fichiers IVTFF de [`voynich_20261028/data`](../../voynich_20261028/data/). Voir les [crédits du dépôt](../../NOTICE.md).
- Texte généré de Torsten Timm et Andreas Schinner, [licence MIT](../../voynich_phase38/sources/timm/LICENSE), dans [`voynich_phase6/data`](../../voynich_phase6/data/).
- Pline, *Histoire naturelle*, livre 16, et un chiffrement de ce livre par la méthode Naibbe de Michael A. Greshko, dans [`voynich_20261028/controls`](../../voynich_20261028/controls/), avec [sa licence](../../voynich_20261028/controls/LICENSE_GRESHKO).
- Procédé de copie des [études 79 à 82](../2026-12-19-fabrication/RAPPORT.md) et mesure de l’[étude 83](../2027-01-02-signes-interchangeables/fusion.py). Les scripts importent sans les modifier des modules des études 68, 79, 81 et 83.
- Calculs, scripts et rédaction : Claude (Anthropic), dans une session Claude Code du 21 décembre 2026, à partir du code de ces études et à la demande du responsable du dépôt.

## Reproduction

Depuis ce dossier, avec Python 3.9 ou plus récent et la seule bibliothèque standard. Les calculs ont été faits avec Python 3.13. Chaque commande prend moins d’une minute.

```sh
python3 -B decomposition.py DECOMPOSITION.json
python3 -B dispersion.py DISPERSION.json
python3 -B espaces.py ESPACES.json
python3 -B couples.py COUPLES.json
python3 -B bruit.py BRUIT.json
```

Les commandes réécrivent les sorties archivées. On doit retrouver les mêmes octets. Pour les garder intactes, travailler dans une copie. `bruit.py` lit `DECOMPOSITION.json`. `espaces.py` écrit une copie temporaire de ZL sans virgules hors du dépôt et l’efface à la fin.
