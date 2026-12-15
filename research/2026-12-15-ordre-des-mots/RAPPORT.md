# 127 · Retrouver une clé sans connaître l’ordre des mots

**Le programme retrouve 235 des 238 correspondances cachées dans sept livres hébreux. Sur les 43 faces du Voynich, la clé qu’il propose échoue aux trois prévisions fixées.** Je n’attribue donc aucune valeur hébraïque à un signe du manuscrit.

Le classement de l’hébreu [reproduit dans l’étude 125](../2026-12-15-profils-de-repetition/RAPPORT.md) ne demandait pas qu’un signe garde une valeur d’un mot à l’autre. La [contrainte des doubles](../2026-12-15-la-lettre-double/RAPPORT.md) le demandait mais ne retrouvait aucune lettre. Ici, il faut construire une clé en ignorant même le sens de lecture du texte et lui faire prédire l’ordre de deux mots qu’elle n’a pas vus ensemble.

## Ce que reçoit le programme

Dans le modèle principal, le scribe emploie 34 signes pour 22 lettres. Douze lettres peuvent s’écrire de deux façons. Il choisit au hasard à chaque occasion, puis brouille les lettres à l’intérieur de chaque mot. Chaque signe garde une seule valeur. Les mots gardent leur ordre.

Pour les 6 889 premiers groupes, le programme reçoit les totaux par longueur et les nombres de fois où deux signes occupent deux places du même groupe, dans un ordre ou dans l’autre. Il ne voit ni mot entier ni suite de mots. Si un signe apparaît deux fois et un autre trois fois, ils se rencontrent dans six paires de positions. Ce décompte permet d’additionner correctement leurs contributions lorsque deux signes désignent la même lettre. Le programme cherche les correspondances qui ressemblent à celles de 14 textes de référence.

Une fois la clé figée, un second programme examine 10 607 autres groupes. Il peut alors consulter les mots et les successions de mots des textes de référence. Il doit reconnaître des combinaisons nouvelles et indiquer lequel de deux groupes voisins de même longueur venait en premier. On tient aussi compte de la possibilité que la transcription entière ait été faite en sens inverse.

Ce travail reprend la question de [Hauer et Kondrak, `4–5](https://aclanthology.org/Q16-1006.pdf#page=5) avec un autre algorithme. Il diffère de nos [essais latins et italiens](../2026-12-15-transposition/RAPPORT.md) par la séparation stricte entre les données qui ajustent une clé et celles qui en vérifient l’effet sur l’ordre des mots.

## Ce qui marche sur des textes connus

Les [éditions](editions.csv) viennent de Sefaria. Deux livres ont servi à la mise au point. Les sept autres ont servi à l’épreuve. Le filtrage prévu a consulté les cinq mots consécutifs de tous les passages clairs, suites comprises, pour retirer **13 142 occurrences** des textes de référence. Il en reste 1 294 081. Des fragments plus courts, des citations modifiées et des traditions communes subsistent. L’aveugle porte sur les entrées du solveur. Les textes clairs ont servi à préparer les données et à corriger ses réponses.

| Livre d’épreuve | Signes bien attribués | Occurrences inédites dont toutes les lettres sont retrouvées | Ordre correct des paires |
|---|---:|---:|---:|
| *Akeidat Yitzchak* | 34/34 | 3 454/3 454 | 67,63 % |
| *Menorat HaMaor* | 34/34 | 3 462/3 462 | 65,46 % |
| Ralbag sur les Proverbes | 34/34 | 3 427/3 427 | 66,13 % |
| Ramban sur la Genèse | 34/34 | 3 188/3 188 | 65,63 % |
| *Sefer Mitzvot Gadol* | 34/34 | 3 770/3 770 | 65,07 % |
| *Ba’alei HaNefesh* | 31/34 | 2 641/3 065 | 64,53 % |
| *Sefer HaYashar* | 34/34 | 3 205/3 205 | 69,23 % |
| **Total** | **235/238** | **23 147/23 571** | **66,23 %** |

Une occurrence inédite contient un ensemble de lettres, avec leurs multiplicités, absent du début du livre dans le texte clair. Les lettres peuvent encore former plusieurs mots. **Leur ordre interne n’est pas retrouvé.** Les sept clés ne sont pas sept langues indépendantes. Les 238 correspondances sont les 34 valeurs de sept tables.

- Le programme restitue 297 339 des 298 321 positions, avec une confusion entre צ et ס sur *Ba’alei HaNefesh*. Les trois signes concernés échouent au filtre de stabilité entre les deux moitiés d’ajustement. Après ce filtre, les 295 658 positions conservées sont exactes. Ce taux ne se transpose pas à un autre système d’écriture.
- En utilisant les seules fréquences, on retrouve 35 correspondances sur 238 et 111 occurrences inédites sur 23 571. Le gain de la méthode complète combine longueurs et rencontres des signes. Il ne mesure pas la contribution isolée de chaque information.
- Un échange volontaire entre signes de fréquence voisine fait tomber le nombre de mots compatibles avec le lexique de 14 538 à 11 754 sur les 15 099 occurrences touchées. La baisse concerne les sept livres.
- Pour simuler des signes rares absents de l’ajustement, trois variantes sont introduites seulement dans la suite. Avec les abstentions comptées comme erreurs, les sept épreuves passent encore. [Tous les livres et les quatre conditions](resultats/held_books.csv) · [Toutes les affectations contrôlées](resultats/held_letters.csv) · [Échanges](resultats/held_swaps.csv).

**Aucun des 55 contrôles négatifs ne passe l’ensemble des critères.** Ce sont sept changements de clé, sept mélanges entre positions de même longueur, sept propositions par fréquences seules, deux passages en judéo-arabe, deux en latin et 30 séquences fabriquées sans nouveau message à partir des formes mêmes du manuscrit. Ces contrôles partagent des sources. Ce résultat ne donne pas un taux de faux positifs pour l’ensemble des langues ou des chiffres. [Contrôles sur les sept livres](resultats/held_controls.csv) · [Autres témoins](resultats/additional.csv) · [Décisions](resultats/gates.json).

## Le résultat du Voynich

Le programme a pris les [20 premières faces du fichier B](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data/voy.b.paged.wds), de f75r à f84v. Il y observe 31 signes ordinaires, dont dix reçoivent une valeur stable. Trois autres apparaissent 25 fois au total dans les **23 faces suivantes**, de f103r à f116r. Cette coupure traverse un changement de section. Le projet a déjà étudié ces pages. La séparation concerne la recherche de la clé et son évaluation.

| Sur la suite, avec la clé figée | Seuil | Sept livres en hébreu, condition principale | Voynich |
|---|---:|---:|---:|
| Combinaisons de lettres inédites d’au moins trois signes attestées dans la référence, par occurrence | ≥ 75 % | 81,72 à 95,77 % | **1 676/2 663, soit 62,94 %** |
| Paires de même longueur remises dans le sens majoritaire, égalités à moitié | ≥ 55 % | 64,53 à 69,23 % | **52,35 %** |
| Paires que départage la succession de deux combinaisons entières | ≥ 12 % | 32,24 à 51,30 % | **110/1 064, soit 10,34 %** |

**62,94 % n’est pas un taux de déchiffrement.** On peut ranger les lettres de ces groupes de façon à former au moins un mot rencontré ailleurs. Les occurrences inédites sont définies sous la clé proposée puisque le vrai texte clair est inconnu. En ne comptant qu’une fois chaque combinaison inédite, on trouve 932 sur 1 709. En réintroduisant les mots déjà vus, la proportion par occurrence monte à 83,91 %. Même les fréquences seules donnent alors 82,99 %. C’est pourquoi le test fixait à l’avance ce qu’il fallait tenir à l’écart.

Sur les 1 064 paires disjointes, le programme choisit 554 fois le sens de la transcription, 504 fois le sens inverse et s’abstient 6 fois. Un [diagnostic ajouté après lecture](resultats/after.csv) précise le rôle des 110 paires que le lexique départage à lui seul. Il en place 70 dans le sens attendu. Pour 106 des 110, les deux combinaisons sont déjà apparues dans la partie d’ajustement et 68 paires ne comportent que deux signes par mot. Il ne reste que **quatre paires** comprenant au moins une combinaison inédite. On ne peut justifier une lecture de nouvelles phrases par ces quatre exemples.

[Clé candidate rejetée](resultats/candidate.csv) · [Mesures sur le manuscrit](resultats/manuscript.csv) · [Les 1 064 choix](resultats/pairs.csv) · [Deuxième décompte](resultats/recount.json).

## Deux rectifications après relecture

Le [contrôle mélangé avec la vraie clé](resultats/gold_shuffled.csv) était annoncé. Le premier programme a utilisé la clé estimée, différente sur un livre. En reprenant les mêmes mélanges après la mesure du manuscrit, la précision de direction sur ce livre passe de 52,49 à 52,59 %. Il reste sous 55 %. Les deux sorties sont conservées. Le premier programme calculait aussi la médiane des écarts de précision. La [différence entre les deux médianes](resultats/medians.csv) prévue au protocole donne le même gain de 81,83 points pour la condition principale. Les deux valeurs diffèrent dans deux diagnostics. Aucune décision ne change.

## Portée

Ce test met en difficulté **une lecture hébraïque qui garderait les mots du fichier de Reddy dans leur ordre, avec des lettres permutées et une ou deux graphies par lettre selon les mécanismes calibrés**. Il ne démontre pas l’inexistence d’une autre clé. Un texte très différent des éditions disponibles, une convention d’abréviations, des homophones conditionnés par le geste, une autre segmentation ou deux clés différentes dans les deux sections restent possibles. Un programme d’optimisation peut aussi manquer une solution. L’épreuve ne choisit ni une autre langue ni l’absence de message.

[Protocole](PROTOCOLE.md) · [Critères après les pilotes](DECISION.md) · [Méthode et reproduction](METHODS.md).
