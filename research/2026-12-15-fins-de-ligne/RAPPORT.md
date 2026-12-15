# Les fins de mots permettent-elles de remettre les lignes dans l’ordre ?

**Étude 155 · 15 décembre 2026 · Yale, Beinecke MS 408**

**Je retrouve la ressemblance signalée dans la [PR nº 7](https://github.com/alxbouchard/voynich-research/pull/7). Elle ne me permet pas de reconnaître de façon fiable la ligne suivante.** Dans les deux transcriptions, la règle s’abstient environ sept fois sur dix. Quand elle choisit, elle se trompe presque une fois sur deux.

[Graphique](resultats/ordre.svg) · [Cas individuels](resultats/quadruples.csv) · [Protocole](PROTOCOLE.md) · [Méthode et reproduction en anglais](METHODS.md) · [Bilan des études 102 à 154](../2026-12-15-le-compte-des-lignes/BILAN_FINAL.md)

## Deux exemples que l’on peut vérifier à la main

Prenons quatre lignes consécutives et cachons l’ordre des deux du milieu. À chaque passage d’une ligne à la suivante, comparons le dernier mot de la première au premier mot de la seconde. Donnons un point si les deux mots sont distincts, lisibles, longs d’au moins trois caractères et partagent leurs deux derniers caractères de transcription EVA. L’ordre qui obtient le plus de points sur les trois passages gagne. À égalité, la règle s’abstient.

- **Sur le 75r, lignes 9 à 12, la règle réussit.** La ligne 10 finit par `lchedy` et la 11 commence par `qokeedy`. La finale commune `dy` donne un point à l’ordre réel. L’inversion en donne zéro. [Zandbergen et Landini](../../voynich_20261028/data/ZL3b-n.txt#L3990-L3993) · [Takahashi](../../voynich_20261028/data/IT2a-n.txt#L2534-L2537).
- **Sur le 77r, lignes 25 à 28, la même finale induit en erreur.** En lisant la 27 avant la 26, on rapproche `qotedy` et `qoteedy`. L’ordre inversé gagne un à zéro. [Zandbergen et Landini](../../voynich_20261028/data/ZL3b-n.txt#L4284-L4287) · [Takahashi](../../voynich_20261028/data/IT2a-n.txt#L2774-L2777).

J’ai choisi ces exemples après le calcul. Les deux éditions s’accordent sur les groupes cités. On ignore la prononciation de `dy` et même si ces deux caractères correspondent à deux unités d’écriture.

## Pourquoi rouvrir le dossier ?

Dans sa contribution, **marceloadryao, qui signe stolenangel**, compare les finales voisines à celles qu’on obtiendrait en redistribuant les finales de droite dans l’ensemble du corpus étudié. Il relève un excès jusque de part et d’autre des sauts de ligne. Le générateur 4 du dépôt produit un déficit. Cette différence suggère une épreuve concrète. Peut-on utiliser les finales pour retrouver un voisin perdu ? C’est la question ajoutée ici. L’auteur de la PR ne revendique aucun déchiffrement.

J’ai réécrit le calcul du diagnostic `Suf2`. Dans la partie dite B de Currier, je retrouve les [rapports publiés](resultats/replication.csv) entre le nombre de correspondances et la moyenne de 40 mélanges. À la jonction des lignes, les rapports valent **1,2082 pour ZL et 1,1646 pour IT**, contre **0,8486** pour le témoin artificiel. Ce constat porte sur ce générateur et ce réglage. Je n’ai pas reproduit les autres analyses de la PR.

### Une erreur de découpage qui n’explique pas tout

Dans les [transcriptions IVTFF](../../voynich_20261028/data/IVTFF_format.txt#L952-L959), les éditeurs indiquent explicitement les paragraphes. La PR s’appuie sur des [marques de position](../../voynich_20261028/data/IVTFF_format.txt#L743-L755) pour les reconstituer. Sur [75r.26 et 75r.27](../../voynich_20261028/data/ZL3b-n.txt#L4007-L4009), le même code `+P0` figure de part et d’autre d’une coupure explicite.

Parmi les jonctions retenues en B, **361 dans ZL et 376 dans IT** franchissent un changement de paragraphe. Huit autres dans ZL concernent du [texte sans balises de paragraphe sur 84v](../../voynich_20261028/data/ZL3b-n.txt#L5148-L5158). Après retrait de ces cas, en conservant encore la lecture des mots de la PR, on trouve 155 correspondances dans ZL et 158 dans IT. Une redistribution des finales à l’intérieur de chaque face, en préservant les mains attribuées, en attend respectivement 136,6 et 137,5. **L’excès descriptif persiste.** [Détail des jonctions](resultats/pr_joins.csv) · [Étapes de la correction](resultats/margins.csv).

## Ce que prédit réellement la règle

Une page peut favoriser certaines finales. Un paragraphe aussi. Quand on déplace des lignes entières à l’intérieur du même paragraphe, une ligne emporte avec elle ses deux bouts. Chaque solution concurrente est donc un ordre possible de ces mêmes lignes. Les extrémités de chaque suite restent fixes. Les limites de paragraphes sont celles des transcripteurs.

J’ai retenu les suites continues d’au moins quatre lignes de texte ordinaire, de même main attribuée. Chaque bord douteux vaut zéro, sans passer au mot suivant. Ces critères changent l’échantillon en plus de changer la comparaison. On ne peut donc pas attribuer tout l’écart à la correction des paragraphes.

| Édition de la partie B | Suites | Lignes | Points réels | Moyenne théorique des mélanges | Mélanges faisant aussi bien ou mieux |
|---|---:|---:|---:|---:|---:|
| ZL | 269 | 1 789 | 104 | 101,64 | 8 022 sur 19 999 |
| IT | 270 | 1 788 | 121 | 116,89 | 6 484 sur 19 999 |

![Distributions des scores sur les lignes mélangées, rang de l’ordre réel et décisions sur quatre lignes](resultats/ordre.svg)

| Sur quatre lignes | Bon ordre | Ordre inversé choisi | Abstentions | Probabilité unilatérale sous le hasard, hors égalités |
|---|---:|---:|---:|---:|
| ZL | 52 | 46 | 281 | 0,307 |
| IT | 59 | 51 | 267 | 0,252 |

Les deux tests manquent le seuil prévu de 0,025 dans les deux éditions. En retirant le seul bifeuillet marqué `T3`, le petit excès de points devient même négatif dans les deux cas. Sur les bords où les transcriptions concordent, on obtient 87 points pour 84,0 attendus. Ce sont deux lectures du même manuscrit, sur des pages déjà étudiées. [Inventaire](resultats/inventory.csv) · [Scores et variantes prévues](resultats/orders.csv) · [Retraits par bifeuillet](resultats/sheets.csv) · [Décisions](resultats/decision.csv).

## Jusqu’où va le résultat négatif ?

Avant de mesurer le score réel, j’ai fabriqué des ordres où les suites présentant une correspondance supplémentaire avaient deux fois plus de poids. Le test global a détecté cette forte préférence dans **1 000 simulations sur 1 000 pour ZL et 999 pour IT**. Sans préférence, il s’est déclenché 22 et 15 fois. Avec un facteur de 1,25, il n’a réussi que 353 et 382 fois. [Contrôles](resultats/calibration.csv) · [Vérifications exhaustives](resultats/exhaustive.csv).

J’écarte donc cette règle comme moyen fiable de remettre les lignes en ordre ici. Une dépendance plus faible reste possible. La répétition d’une terminaison peut tenir au sujet, à une convention de copie, à une structure linguistique ou à un procédé d’imitation. L’épreuve ne tranche pas entre ces explications.

**Je déclare forfait pour le déchiffrement avec les preuves disponibles.** Mon hypothèse reste celle d’un recueil de consultation dont les lecteurs connaissaient les conventions. La [mise en page](../2026-12-15-blanc-au-dessus/RAPPORT.md) donne des indices sur le geste du scribe. Les [parallèles historiques](../2026-12-15-astres-et-humeurs/HISTOIRE.md) rendent ce type d’ouvrage plausible. Aucun mot n’a reçu de traduction vérifiée. Changer la longueur de la finale après cet échec reviendrait à choisir une nouvelle règle sur les mêmes pages. Une glose reliée sans ambiguïté à un passage, ou une règle capable de prédire à l’avance la lecture d’un passage tenu à l’écart, justifierait de rouvrir l’enquête.
