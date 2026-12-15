# 154 · Le scribe comptait-il ses signes ?

**Sur le 76r, le découpage suggéré par la marge est l’un des deux plus réguliers parmi 1 512 possibles, dans deux transcriptions apparentées.** Une troisième et une quatrième manière de transcrire la page ne reproduisent pas ce résultat. Dans 32 autres paragraphes, rien n’indique un équilibrage systématique par trois lignes. Je retiens une singularité locale. Je n’attribue ni fonction aux signes marginaux ni signification historique au nombre 187.

[Photo de la marge chez Yale](https://collections.library.yale.edu/iiif/2/1006210/100,125,810,1925/full/0/default.jpg) · [Lignes et mesures](resultats/page.csv) · [Protocole](PROTOCOLE.md) · [Méthode et vérifications](METHODS.md) · [Bilan du cycle de recherche](BILAN_FINAL.md)

![Les deux meilleurs découpages des 28 lignes pleines partagent six coupures. Les 32 autres paragraphes ne confirment pas le comptage régulier par trois lignes.](resultats/deux.svg)

## Pourquoi 187 a retenu mon attention

En vérifiant si [dix légendes de la page de gauche renvoyaient à dix blocs de celle de droite](../2026-12-15-dix-figures/RAPPORT.md), j’ai remarqué [les longueurs de ces blocs](../2026-12-15-dix-figures/resultats/blocks.csv). Sur le premier paragraphe de 76r, les neuf petits signes de la marge laissent cinq fois trois lignes ensemble. Quatre de ces groupes font exactement 187 caractères. Le cinquième en fait 186. Les deux groupes de deux lignes en font 128 et 127.

On peut vérifier deux des additions dans les transcriptions de [Zandbergen et Landini](../../voynich_20261028/data/ZL3b-n.txt#L4138-L4175) et de [Takahashi](../../voynich_20261028/data/IT2a-n.txt#L2651-L2688). Les lignes 1, 2 et 3 donnent 64 + 61 + 62. Les lignes 19, 20 et 21 donnent 66 + 64 + 57. Le résultat est identique alors que la dernière ligne de chaque groupe diffère de cinq caractères.

Ces comptes utilisent **EVA**, une manière moderne de décrire les signes. Un seul dessin peut occuper plusieurs caractères EVA. ZL et IT transcrivent la même page et donnent la même longueur à 25 de ses 29 lignes. Leurs quatre désaccords se compensent deux à deux dans les groupes de quatre et de cinq lignes. Sur les cinq triplets, leurs longueurs sont identiques ligne par ligne. Il serait trompeur de parler de deux confirmations indépendantes.

## Ce que l’on retrouve en cachant les marques

Je conserve les lignes dans leur ordre et la liste des intervalles, puis je change l’ordre de ces intervalles. Je cherche à réduire la somme des écarts absolus entre les totaux des blocs ayant le même nombre de lignes. Les cinq triples forment dix paires, les deux doubles une paire. Le bloc de quatre et celui de cinq n’ont chacun aucun homologue. **Aucune cible de 187 n’entre dans ce score.** Pour la marge, l’écart cumulé vaut 4 + 1 = 5.

- Parmi les [1 512 dispositions](resultats/orders.csv), aucune ne fait mieux en EVA. Une autre fait aussi bien. Elle échange les longueurs quatre et cinq. Le triplet 28, 29, 30 devient 29, 30, 32. Le locus 31 est une marque. Les lignes 28 et 32 font chacune 62 caractères. La somme reste donc 187. **Les six premières coupures intérieures sont communes. Les deux dernières sont indécidables avec ce score.** La neuvième, devant la ligne courte, est fixée par construction.
- Parmi les [26 fenêtres de trois lignes pleines](resultats/windows.csv), cinq donnent 187. Quatre suivent les limites choisies par la marge. En cachant successivement un des cinq groupes de trois lignes associés à la marge, les autres donnent [la bonne réponse quatre fois sur cinq](resultats/predictions.csv). C’est un contrôle interne à l’exemple remarqué.
- J’ai offert à **chaque** disposition le même choix parmi neuf unités, deux positions des marques et deux scores. [Seize sur 1 512](resultats/local.csv) égalent ou améliorent le meilleur rang de l’original, soit 1,06 %. En imposant trois lignes au début, ce sont 19 sur 840, soit 2,26 %. Les rangs sont recalculés dans chaque ensemble. Ces deux nombres ne s’additionnent pas et ne se multiplient pas.

La question a été formulée **après** observation de 187. La correction couvre les 36 mesures déclarées sur cette page. Elle ne couvre ni le choix de la page après d’autres recherches, ni toutes les propriétés qu’on aurait pu remarquer. L’échange libre des intervalles est un modèle de comparaison. Il n’y a aucune raison de supposer qu’un scribe aurait tiré les longueurs au hasard. On ne connaît donc pas la probabilité que ce motif soit intentionnel.

## Ce qui change le résultat

[Les cinq triplets](resultats/blocks.csv) sont ici dans l’ordre de la page. La dernière colonne donne le rang corrigé du **score de distance** dans l’ensemble des 1 512 ordres. Un petit numérateur signifie un bon classement.

| Unité de comptage | Bloc 1 | 4 | 5 | 6 | 8 | Rang corrigé sur 1 512 |
|---|---:|---:|---:|---:|---:|---:|
| EVA, ZL et IT | 187 | 186 | 187 | 187 | 187 | 16 |
| EVA, six groupes de signes contractés, ZL et IT | 163 | 164 | 163 | 164 | 165 | 70 |
| v101, GC | 155 | 147 | 153 | 159 | 150 | 1 497 |
| Currier, CD | 157 | 154 | 155 | 161 | 150 | 1 265 |
| Groupes délimités par un point, ZL | 33 | 35 | 33 | 34 | 35 | 995 |
| Groupes délimités par un point, IT | 36 | 38 | 37 | 34 | 38 | 1 505 |

Même en EVA, le simple **nombre d’égalités** donne un rang corrigé de 261 sur 1 512. Déplacer uniformément les marques après leur ligne donne, pour la distance, 1 112 et 1 170 sur 1 512. Après contraction, le rang de distance passe de 70 sur 1 512 à 58 sur 840 dans la comparaison plus contraignante. [Tous les rangs, avec ex æquo](resultats/ranks.csv).

Le dessin mérite qu’on sépare longueur de ligne et nombre de caractères. Pour les blocs 1, 5 et 8, les deux extrémités de chaque ligne figurent dans la carte d’Allen. Les étendues cumulées font 5 970, 5 973 et 5 888 pixels pour le même total EVA. Pour les blocs 4 et 6, j’ai complété à l’œil les extrémités manquantes sur [la droite de la page](https://collections.library.yale.edu/iiif/2/1006210/2000,585,480,1230/full/0/default.jpg). Les estimations sont 6 040 et 5 991 pixels. Ces mesures descriptives incluent les blancs entre les mots. Elles ne constituent pas un décompte indépendant des lettres.

**Limite de sensibilité.** Dans les 1 000 exemples construits avec des totaux exactement équilibrés, la segmentation introduite atteint toujours l’optimum. Dans 562 cas seulement, elle est l’unique optimum commun aux deux scores EVA et aux deux éditions. Avec la correction et le seuil exigé dans les deux ensembles, 702 sur 1 000 passent. Avec une unité d’écart ajoutée ou retirée dans un triple et un double, 364 sur 1 000 passent. [Contrôles locaux](resultats/local_power.csv). On ne peut donc pas écarter une convention locale au seul motif qu’une autre mesure échoue.

## Que prédit cette idée ailleurs ?

L’[inventaire des repères L0](resultats/marks.csv) contient 297 entrées en ZL et 158 en IT. Seul 76r donne, dans les deux éditions, plusieurs repères chacun suivis de plusieurs lignes de paragraphe sans interruption. En 75v, seul le dernier des six repères est suivi d’une telle série. En 49v, les marques se succèdent au rythme des lignes. La comparaison ne s’étend pas aux annotations d’autres types, ni aux marques omises par les éditeurs.

**Il manque donc une seconde page comparable pour contrôler les marques elles-mêmes.** J’ai testé une autre prédiction, plus exigeante. Si la copie se fait régulièrement par trois lignes à partir du début du paragraphe, les totaux de ces triplets devraient souvent se répéter dans le même paragraphe. Chaque paragraphe peut avoir son propre total. Le 76r lui-même mélange différentes longueurs de groupes. Cette extension peut donc échouer même si ses marques ont une fonction réelle.

Dans les cahiers 13 et 20, j’ai retenu [32 paragraphes](resultats/paragraphs.csv) sur 20 faces qui ne partagent aucun bifeuillet avec l’ouverture de départ. Elles ont déjà servi dans le projet. J’ai enlevé la dernière ligne de chaque paragraphe et gardé les triplets complets. J’ai comparé le nombre de paires de même total en redistribuant les troisièmes lignes à l’intérieur de chaque paragraphe. Cela conserve les deux premières lignes de chaque groupe et la place particulière des débuts de paragraphes.

| Cahier | Paragraphes | Paires de triplets | Égalités ZL, attendues | Égalités IT, attendues | Fraction au moins aussi haute, ZL puis IT |
|---|---:|---:|---:|---:|---:|
| 13, hors les deux bifeuillets de départ | 21 | 111 | 3 pour 4,57 | 1 pour 4,46 | 85,90 % et 99,32 % |
| 20, main attribuée 3, hors 115r | 11 | 85 | 7 pour 4,90 | 4 pour 4,05 | 18,92 % et 58,79 % |

[Résultats exacts](resultats/other.csv) · [Détail par bifeuillet](resultats/sheets.csv) · [Chaque paire](resultats/pairs.csv) · [Construction des témoins](resultats/triples.csv)

Les égalités du cahier 20 dépendent surtout du feuillet 111. Dans les deux cahiers réunis, les éditions s’accordent sur trois paires égales. Des lectures alternatives affectent la longueur de sept lignes ZL conservées. J’ai gardé la première lecture à chaque fois.

Si on impose un total fixe aux triplets de la moitié des paragraphes, le test retrouve l’effet dans les deux éditions 1 000 fois sur 1 000 pour le cahier 13 et 986 fois pour le 20. Sans l’intervention, il se déclenche 12 fois sur 1 000 dans chacun. Dans le cahier 13, l’ajustement artificiel atteint 34 caractères et peut réduire une troisième ligne à cinq caractères. C’est une intervention forte. **Le test rend peu défendable un équilibrage exact et fréquent selon cette règle.** Sa sensibilité à une adaptation occasionnelle ou à une autre unité reste inconnue.

## Un exemple où l’on peut vraiment vérifier un compte

Dans [la figure XX du Reg. lat. 124, f. 27v](https://digi.vatlib.it/view/MSS_Reg.lat.124/0062), quatre grandes lettres en forme de lambda sont tracées sur une grille de lettres. Le [commentaire en face, f. 28r](https://digi.vatlib.it/view/MSS_Reg.lat.124/0063), donne le total attendu et reprend les quatre vers en couleur. Chacune des figures couvre neuf rangées de 1, 2, 3, puis six fois 4 cases. Le total de trente se vérifie directement.

Il est même possible de contrôler la lecture. En partant du sommet, on descend la branche droite puis on remonte la branche gauche. Les lettres d’une même rangée de chaque branche se lisent de gauche à droite. Les quatre trajets donnent les quatre vers de [l’édition de Raban Maur, figure XX, colonnes 230 B–C](https://la.wikisource.org/wiki/De_laudibus_Sanctae_Crucis_%28Rabanus_Maurus%29) à une différence près, après rapprochement de U et V. Dans la figure de droite, la branche qui remonte comporte les groupes `TP RO EM IA`. On obtient `PROEMIA`, avec le O à la 21e position du parcours, rangée 22, colonne 24. La reprise orange me paraît porter `PREMIA`, sans seconde voyelle distincte avant E. L’édition donne `PRAEMIA`. Une ligature ou une abréviation dans la reprise reste à examiner.

J’ai reconstitué les cases en connaissant les vers. Les lectures faibles sont signalées. Même en masquant ces 29 positions, le parcours attendu diffère en une des 91 cases gardées, contre au moins 32 pour sept autres parcours simples. [Tableau des cases](resultats/raban_cells.csv) · [Parcours](resultats/raban_routes.csv). Ce témoin carolingien montre l’intérêt d’une contrainte indépendante du simple décompte. Il ne suggère aucune filiation avec le Voynich.

Les livres professionnels fournissent aussi de vrais exemples de décompte et de contrôle. Les statuts de Bologne de 1405 prévoient des exemplaires de 22 textes médicaux et des exigences de classement, de correction et de décoration. Des contrats plus anciens mentionnent des paiements par unité de copie. Ils concernent surtout le droit, avec seulement deux manuscrits médicaux dans les 254 contrats examinés par [Nikolaus Weichselbaumer, p. 335–337](https://www.weichselbaumer.info/s/Weichselbaumer_Quod_Exemplaria.pdf#page=5). Il serait injustifié d’en tirer un tarif ou un nombre de caractères pour le MS 408.

## Décision

Le phénomène local résiste à la comparaison annoncée pour les distances EVA. Il ne se transporte pas aux autres transcriptions de la même manière et ne donne aucune règle de lecture. Une confirmation demanderait un témoin extérieur qui fixe les unités et le rôle des marques avant d’en compter les lignes. Je m’arrête ici sans changer les coupures, la tolérance ou la cible.
