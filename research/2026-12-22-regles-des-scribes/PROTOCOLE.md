# Protocole · recompter les règles des scribes, main par main

22 décembre 2026. Écrit et enregistré dans Git avant de lancer le programme sur le manuscrit.

## Question

Le but du projet est d'expliquer comment le texte du Voynich a été produit et de prouver les règles que suivaient les scribes. Plusieurs habitudes sont déjà décrites, dans des études qui ne lisent pas toutes les mêmes lignes et ne comptent pas toutes de la même façon. **Lesquelles se retrouvent chez chaque scribe, dans les deux transcriptions, avec un seul et même programme ?**

Ce n'est pas la découverte de règles nouvelles. Les pages sont déjà ouvertes et les effets principaux sont connus. Les définitions ci-dessous reprennent ces travaux et leurs résultats ont guidé le sens attendu. Le recomptage peut en revanche montrer qu'une règle manque chez un scribe, dépend de la transcription ou ne tient pas.

## Texte

- Transcriptions ZL (`ZL3b-n.txt`) et IT (`IT2a-n.txt`). Elles décrivent le même manuscrit et ne font pas deux échantillons.
- Lignes ordinaires des paragraphes (type `P0`). Mains de Lisa Fagin Davis et groupes A et B de Currier, tels qu'ils figurent dans les fichiers.
- `ch`, `sh`, `cth`, `ckh`, `cph` et `cfh` comptent pour un signe. Première lecture proposée quand le transcripteur hésite. Un mot au bord illisible est écarté des mesures qui utilisent ce bord. Les espaces douteux séparent les mots, mais ne servent pas à mesurer le passage d'un mot au suivant.
- L'unité d'incertitude est la feuille pliée. Intervalle à 95 % en retirant au sort des feuilles entières, 1 000 fois. **Moins de quatre feuilles : abstention.** Avant tout calcul d'effet, le décompte donne 27 feuilles pour la main 1, 12 pour la main 2, 8 pour la main 3, 2 pour la main 4 et 2 pour la main 5. Les mains 4 et 5 ne pourront donc pas être jugées.

## Règles et sens attendu

| Règle | Mesure | Suivie si l'intervalle à 95 % est |
|---|---|---|
| `q` ouvre le mot, `o` le suit | part des `q` en première place, part des `q` suivis de `o` | au-dessus de 0,9 |
| `n` et `m` ferment le mot | part de ces signes en dernière place | au-dessus de 0,9 |
| Les signes ont un ordre fixe dans le mot | part des couples de signes d'un mot rangés dans l'ordre habituel des **autres** mains | au-dessus de celui du latin de Pline |
| La fin d'un mot règle le début du suivant | deux raccords de la même page : la table apprise sur les **autres** mains retrouve qui suit qui | au-dessus de 0,5 |
| Ce raccord s'affaiblit au retour à la ligne et au passage d'un dessin | même mesure | en dessous de celui de l'intérieur de la ligne |
| Après `y`, le mot suivant commence plus souvent par `q` | écart de part, dans la ligne | au-dessus de 0 |
| `d`, `y` et `s` ouvrent les lignes | premiers mots contre mots intérieurs | au-dessus de 0 |
| Le premier mot de la ligne est plus long, le dernier plus court | écart de longueur en signes | au-dessus de 0, en dessous de 0 |
| Deux lignes qui se suivent évitent le même premier signe | vus sur attendus au hasard dans le paragraphe | en dessous de 1 |
| `m` et `g` finissent les lignes | dernier mot avant une suite contre mots intérieurs | au-dessus de 0 |
| Ils sont plus rares quand le paragraphe s'arrête | dernier mot avant une suite contre dernier mot du paragraphe | au-dessus de 0 |
| `p`, `t`, `k` et `f` ouvrent les paragraphes | premier mot du paragraphe contre premier mot des autres lignes | au-dessus de 0 |
| `p` et `f` se concentrent sur la première ligne du paragraphe | mots contenant l'un de ces signes, premier mot exclu | au-dessus de 0 |
| Un mot est souvent suivi d'un mot presque identique | couples voisins à un signe près, vus sur attendus dans la page | au-dessus de 1 |
| Un mot est suivi du même mot plus souvent que par hasard | couples identiques, vus sur attendus dans la page | au-dessus de 1 |

**Décision pour une main.** La règle est « suivie » si la condition est remplie dans ZL **et** dans IT. Sinon elle est « non montrée ». **Règle commune** : suivie par les mains 1, 2 et 3. Aucune correction pour le nombre de règles : une quinzaine de règles et trois mains donnent quelques accords possibles par hasard, surtout pour les intervalles qui frôlent la limite.

## Contrôles

- **Textes fabriqués dont les règles sont connues** (`essai_synthetique.py`), essayés avant l'écriture de ce protocole. Le programme retrouve les règles introduites et donne des intervalles qui contiennent l'absence d'effet, à l'erreur attendue près, quand il n'y en a pas.
- **Mots mélangés dans chaque page.** Les règles internes au mot ne changent pas, par construction. Les autres doivent disparaître.
- **Comparaison avec les procédés.** Les mêmes mesures sur le texte du procédé de copie de l'étude 79 (version 4), sur le texte de Timm et Schinner et sur la prose latine de Pline diront ce que chacun reproduit. Pour ces textes et pour le groupe B, la table des ordres et des raccords est apprise sur une moitié des pages et essayée sur l'autre.

## Ce que ce recomptage ne peut pas montrer

La cause d'une habitude, l'intention du scribe, l'existence d'un message ou d'une langue. Une règle commune à trois mains peut venir d'un apprentissage partagé, d'un modèle recopié, du système d'écriture lui-même ou du découpage choisi par les transcripteurs.

Correction faite avant le calcul : la première version de ce protocole comptait 9 feuilles pour la main 3 au lieu de 8, parce qu'une même feuille y était comptée deux fois.

## Complément · comparaison avec les procédés

Ajouté le 22 décembre 2026 après la lecture des résultats par main, avant tout calcul sur les textes de comparaison avec ce programme. Les bilans antérieurs de ces procédés étaient connus.

- **Textes.** Procédé de copie de l'étude 79, version 4 : 20 tirages avec les réglages de B sur les pages B, 20 tirages avec ceux de A sur les pages A (graines 3001 à 3020). Texte publié de Timm et Schinner, en pages de 29 lignes. Livre 16 de Pline, en pages de 30 lignes, où un signe est une lettre et où les lignes sont celles de l'édition.
- **Même sens.** Pour le procédé, nombre de tirages, sur 20, du côté attendu. Pour les deux textes uniques, la condition du tableau, avec un intervalle qui retire au sort des pages.
- **Même force.** Pour le procédé seulement : la valeur du manuscrit (ZL) tombe entre le plus petit et le plus grand des 20 tirages.
- **Ne s'applique pas.** Paragraphes et dessins pour Timm et Schinner, dessins pour le procédé, règles attachées à un signe du Voynich pour Pline.
- Un procédé qui reproduit une habitude montre qu'elle peut naître sans message. Il ne montre pas que les scribes travaillaient ainsi. Plusieurs de ces habitudes ont d'ailleurs été mises à la main dans le procédé.
