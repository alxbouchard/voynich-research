# Round 11 · Là où le texte reprend

**20 décembre 2026 · Une préférence d’écriture liée à la place dans la ligne.** À fin de groupe identique, la forme en `y` gagne du terrain sur la forme en `o` juste après une interruption signalée par la transcription. La forme en `qo` est beaucoup plus fréquente au début d’une ligne qu’à la reprise. Le même type de préférence apparaît aussi dans des groupes sans aucune des quatre lettres évitées en tête de reprise. On peut donc prévoir une partie des choix graphiques. Le sens des groupes reste inconnu.

[Bilan en ASCII](CONSTAT.txt) · [English summary](SUMMARY_EN.md) · [Protocole fixé](PROTOCOL.md) · [Témoins](CALIBRATION.md) · [Méthode et reproduction](METHODS_EN.md) · [Fichiers et crédits](ORIGINS.md) · [Fiche 23](https://github.com/alxbouchard/voynich-research/issues/23)

## Deux paires à lire soi-même

Le point est un espace ordinaire. La balise `<->` indique que le transcripteur signale un dessin au milieu de la ligne. Les caractères EVA servent à décrire les formes. Nous avons utilisé uniquement les fichiers ASCII et leurs annotations. Aucun dessin n’a été examiné dans ce test.

| Après l’interruption | Après un espace | Ce qui reste identique |
|---|---|---|
| [f94v.11](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L6106) `chdy<->ykol` | [f95r1.9](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L6124) `chdy.okol` | `chdy` puis la fin `kol` |
| [f26r.4](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L1091) `qokedy<->ytedy` | [f26v.2](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L1108) `qokedy.otedy` | `qokedy` puis la fin `tedy` |

Ces deux paires sont les seules à garder le groupe de gauche entier dans les comparaisons Y des deux éditions. Elles ont été repérées après les mesures. [La liste complète](results/scope/exact_previous.csv) contient une troisième paire en IT seulement. On lit `qol<->otain` à f75r.18 et `qol.otain` à f81r.25. Cette fois, le `o` demeure dans les deux cas.

**Le meilleur contre-exemple tient sur une seule ligne.** [À f48v.8](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L2086), les deux transcriptions donnent `chkey<->okedy.chckhedy.ykedy`. Le `o` vient après la coupure, le `y` en pleine ligne. Sur [f75r.11](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L3992), `qokeedy` ouvre la ligne puis revient juste après la coupure. Une règle qui réécrirait chaque `o` en `y`, ou effacerait systématiquement `q`, contredirait ces lectures.

Même la fin du voisin gauche ne suffit pas à lever l’ambiguïté. Sur [deux lignes consécutives de f33v en ZL](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L1393-L1394) comme [en IT](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L846-L847), on lit `dy<->ykar` puis `oldy<->okar`. Même page, même terminaison `dy` à gauche, même `kar` à droite et deux initiales différentes. Il faut conserver les deux lectures.

## L’observation de départ et ses limites

Une [discussion de 2019](https://www.voynich.ninja/thread-2945.html) et [la piste signalée par BTTP1605](https://github.com/alxbouchard/voynich-research/issues/23) décrivaient déjà la rareté des initiales `k`, `t`, `p`, `f` à cet endroit. Le [décompte commun antérieur](https://github.com/alxbouchard/voynich-research/issues/23#issuecomment-7885570835) trouvait zéro cas au premier groupe et 29 au deuxième sur les mêmes 263 lignes. Notre question porte sur le choix entre des formes qui restent toutes possibles après cette exclusion.

Dans l’[inventaire ASCII](results/observed/inventory.json), nous comptons ici chaque marque alignée des lignes de prose déjà commencée, y compris les lignes à plusieurs marques. Les fragments notés `=P0` sont isolés, ce qui retire dix marques par édition des anciens comptes bruts de 614 et 637. L’inventaire inclut les cahiers pilotes.

| Lecture | Marques `<->` | Initiales indécises | Initiales littérales `k/t/p/f` | Groupe entier en a–z | Dont `k/t/p/f` en deuxième place |
|---|---:|---:|---:|---:|---:|
| [ZL 3b](results/observed/ZL_interruptions.csv) | 604 | 5 | **0 / 599** | 586 | 192 |
| [IT 2a](results/observed/IT_interruptions.csv) | 627 | 6 | **0 / 621** | 620 | 204 |

L’absence concerne la première place, qui est définie dans les fichiers. Sur les lignes ouvrant un paragraphe, deux cas par édition échappent à cette description, à f28v.7 et f40r.8. Il s’agit de deux occurrences physiques lues dans deux éditions.

## Ce que la position permet de prédire

On garde une même suite finale R, de son premier `k` ou `t` jusqu’au dernier caractère du groupe, avec au moins un caractère après ce `k` ou ce `t`. On compare des occurrences dans le même cahier, le même groupe Currier, la même section et la même main attribuée, au même statut de fin de ligne. Les cahiers A, C et H ont servi à définir la règle et sont exclus des tests suivants. Aucun nouveau passage indépendant du projet n’est revendiqué.

| Question | Lecture | Reprise | Référence | Écart en points | Probabilité conditionnelle unilatérale |
|---|---|---:|---:|---:|---:|
| [Y](results/observed/Y.json) · part de `yR` parmi `yR, oR` | ZL | 47,4 % | 20,0 % après un point | +27,4 | 0,000284 |
| Y | IT | 44,0 % | 25,7 % après un point | +18,3 | 0,00805 |
| [Q](results/observed/Q.json) · part de `qoR` parmi `yR, oR, qoR` | ZL | 18,0 % | 59,9 % en tête de ligne | −41,8 | 0,000000511 |
| Q | IT | 18,5 % | 58,9 % en tête de ligne | −40,4 | 0,000000300 |

Les pourcentages donnent plus de poids aux comparaisons bien fournies des deux côtés. Les écarts ont été calculés avant arrondi. Dans les fichiers techniques, Q se lit dans l’autre sens, début moins reprise. Y tient aussi compte de la présence d’un `y` en fin du groupe précédent. **Même à la reprise, `o` reste majoritaire dans Y.** L’augmentation de `y` est relative.

- **Portée.** Parmi les reprises admissibles, Y en apparie 48 sur 126 en ZL et 62 sur 149 en IT. Q en apparie 45 sur 145 et 49 sur 170. Il faut trouver la même fin écrite chez les témoins. Ces proportions ne valent donc pas pour tous les groupes du livre.
- **Stabilité.** Chacun des deux écarts garde son sens quand on retire un cahier entier ou une suite R. Sur les emplacements de graphie et d’adresse concordantes, il reste +21,8 points pour Y et −37,7 pour Q. Sur un seul panneau à la fois, Y tombe à +15,3 et +11,5 points, avec seulement 19 et 26 reprises. Voir [les vérifications de portée](results/scope/scope.json).
- **Confiance.** Les deux éditions décrivent un seul livre et peuvent partager des choix de balisage. Les probabilités du tableau supposent qu’à marges fixées, on puisse échanger les graphies entre positions comparables. Des répétitions dans le même passage peuvent mettre cette hypothèse en défaut. Les seuils sont internes à cette étude.

## L’habitude dépasse-t-elle les quatre lettres ?

Si la seule opération à la reprise était de placer un caractère devant un `k`, `t`, `p` ou `f` initial en laissant les autres choix inchangés, que devrait-on observer dans des groupes **entièrement dépourvus de ces quatre lettres** ? Leur répartition devrait rester identique à contexte égal. Le [test complémentaire](SHORT.md) compare des suites en `ch` ou `sh` et les mêmes suites précédées d’un seul `d`, `y` ou `s`. Il impose cette fois le même bifeuillet et la même classe de finale à gauche.

**Sur une seule ligne**, [f47v.11 en ZL](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L2048) et [en IT](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L1257) donnent `chdy.chy.key.chyky<->dchy.daiin.chy`. La suite `chy` apparaît avant et après. La forme `dchy` suit immédiatement la coupure. La dernière occurrence `chy` illustre la ligne, mais son statut final l’exclut de la comparaison avec `dchy`.

| Lecture | Forme plus longue après un point | À la reprise | Taux pondérés, point → reprise |
|---|---:|---:|---:|
| [ZL](results/short/ZL_members.csv) | 3 / 115 | 14 / 43 | 2,2 % → 34,5 % |
| [IT](results/short/IT_members.csv) | 8 / 164 | 16 / 50 | 4,6 % → 34,0 % |

La plus grande part de la différence vient de `d`. Sur neuf cahiers, [cinq montrent un écart positif et quatre une égalité](results/short/observed.json). À l’échelle d’un même panneau, l’écart reste de +33,2 et +28,5 points. Le groupe cible des tests Y et Q ne peut jamais entrer dans cette famille. Des lignes entières ont déjà servi au test d’emplacement. Il s’agit d’une vérification exploratoire, sans nouvelle réserve.

**La seule protection contre ces quatre initiales explique mal l’ensemble.** L’emploi plus fréquent d’une forme longue peut aussi venir du choix de groupes différents, de leur longueur ou du découpage. [À f10r.8](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L278), on trouve `otol.chol.cholor<->chol`. [À f49r.3](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L1286), on lit `dsho<->dchor.dchor`. La forme courte comme la longue peuvent rester identiques. La comparaison ne démontre pas que le scribe a ajouté un caractère à une forme préexistante.

## Peut-on retrouver une interruption cachée ?

Sur les lignes admissibles, une coupure a été transformée en point. On sait qu’il existe exactement une coupure et qu’elle se trouve parmi au moins deux candidats. Les quatre méthodes écartent déjà les initiales nues `k/t/p/f`. La base utilise la position, la longueur du groupe suivant et la finale du groupe précédent. La méthode « début » reproduit la tendance des débuts de ligne. « Mixte » combine les deux. La règle « reprise » multiplie le poids de base par 3 devant `y` ou `s` hors `sh`, par 0,35 devant `q` et par 1 ailleurs.

| Lignes évaluées | Base | Début | Mixte | Reprise | Erreurs de reprise |
|---|---:|---:|---:|---:|---:|
| [ZL, 270 lignes](results/observed/ZL_lines.csv) | 107 | 130 | 130 | **134** | 136 |
| [IT, 322 lignes](results/observed/IT_lines.csv) | 112 | 129 | 130 | **139** | 183 |
| ZL, 104 lignes à choix concordants | 37 | **43** | 42 | 40 | 64 |
| IT, les mêmes 104 lignes | 37 | **42** | 41 | 40 | 64 |

La règle passe les [critères de localisation](results/observed/location.json) sur les ensembles complets. Elle gagne 27 bonnes réponses sur la base dans chaque édition. **Son avantage sur la méthode « début » s’inverse sur les 104 lignes** où le numéro de coupure, le nombre de champs et les candidats concordent. Le gain moyen en probabilité logarithmique s’inverse aussi. Impossible d’affirmer que la règle fournit le meilleur repère en général. À [f11v.2](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L516), elle retrouve `dam<->ykchy`. À [f29r.6](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L1201), elle choisit le troisième espace alors que la marque suit le cinquième groupe.

## Une convention unique reste à démontrer

Un [contrôle exploratoire supplémentaire](THREE.md) compare les trois positions pour les mêmes fins de groupe dans un seul ensemble. Il reste 39 reprises en ZL et 43 en IT. Le score minimal contre une combinaison fixe des habitudes du milieu et du début devait atteindre 20 dans chaque édition. [Résultat](results/three/diagnostic.json) de 143,41 en ZL et **10,22 en IT**. La décision commune échoue. Cela ne démontre pas qu’un tel mélange explique le manuscrit.

Les autres éditions ASCII ne tranchent pas. [GC](results/gc.json) et [FG](results/other.json) n’indiquent aucune coupure alignée sur leurs lignes P0. [Currier](results/currier.csv) en compte 216 hors ouvertures sur cinq cahiers. À `f41r.4`, sa lecture `2S89<->FC89` contraste avec [ZL](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L1740) et [IT](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L1064), qui donnent `schdy<->ytedy`. Le `F` de Currier correspond souvent au `k` EVA dans les cas comparables. Cette possible exception reste ouverte.

**Verdict.** Nous gardons une convention descriptive locale. Plusieurs procédés pourraient produire le même résultat, dont la sélection de groupes différents, une adaptation du début ou une différence de segmentation. Nous n’avons aucun motif d’attribuer le même sens à `okol` et `ykol`. Il faudrait observer ce que devient une même séquence lorsqu’elle change de position, dans une copie identifiable indépendamment des graphies à comparer. Sans cet appui, nous arrêtons ici les ajustements.

## Accès et vérification

Les 60 000 simulations comprennent [32 000 témoins principaux](CALIBRATION.md), 14 000 pour le [diagnostic de mélange](results/three/controls.json) et [14 000 pour les formes sans les quatre lettres](SHORT_CONTROLS.md). Un deuxième lecteur ASCII a vérifié les 7 769 enregistrements P0 des deux éditions, les 1 091 entrées appariées en comptant les recoupements et les 3 892 positions candidates. Les 48 fichiers de résultats ont été reproduits à l’octet près. Il s’agit de contrôles internes.

Depuis ce dossier, Python 3.10 ou plus récent, bibliothèque standard. La première commande vérifie le kit sans les fichiers sources. Les trois suivantes utilisent les deux fichiers du dépôt. Le [mode de reproduction complet](METHODS_EN.md) précise les trois autres entrées à fournir localement. Le lecteur HTML autonome reste sur la machine où il est produit.

```sh
python3 -I -B verify.py
python3 -I -B audit.py ../../voynich_20261028/data
python3 -I -B replay.py ../../voynich_20261028/data
python3 -I -B viewer.py ../../voynich_20261028/data ../../../Voynich-R11-ASCII.html
```
