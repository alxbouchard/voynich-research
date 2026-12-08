# Une étiquette dépend-elle de l'objet dessiné à côté d'elle ?

10 décembre 2026. **Aucun mot traduit.** Les formes citées désignent des suites de signes.

**Résultat.** Dans aucune des trois sections testées, la forme des étiquettes ne distingue les deux sortes d'objets au seuil fixé. La section pharmaceutique donne l'indice le plus net, sans l'atteindre : aucune des 36 étiquettes de récipients ne finit par `r`, contre 22 des 141 étiquettes de fragments de plantes de la même page. La comparaison astronomique ne porte que sur 2 pages et ne conclut rien.

## Ce qui a été comparé

La sorte d'objet vient du type de locus de la transcription Zandbergen–Landini (ZL), attribué par son auteur d'après le dessin. Chaque comparaison se fait entre étiquettes d'une même page. Les unités sont le premier mot de l'étiquette, ses débuts et ses fins de 1 à 3 signes. La mesure retient l'unité la plus liée à la sorte d'objet et la compare à 5 000 redistributions des sortes à l'intérieur de chaque page. Le [protocole](PROTOCOLE.md) a été commité avant le calcul (commit `d01f5a1`). Seuil : 0,0167, pour trois comparaisons.

| Section | Comparaison | Pages | Étiquettes | Unité en tête | Première sorte | Autre sorte | Probabilité ZL | Probabilité IT |
|---|---|---:|---:|---|---:|---:|---:|---:|
| Pharmaceutique | récipient / fragment de plante | 12 | 36 / 141 | fin `r` | 0 sur 36 | 22 sur 141 | 0,087 | 0,144 |
| Astronomique | étoile / autre étiquette | 2 | 23 / 27 | début `yk` | 0 sur 23 | 6 sur 27 | 0,249 | 0,570 |
| Balnéaire | figure / tube ou bassin | 7 | 52 / 36 | début `o` | 26 sur 52 | 29 sur 36 | 0,090 | 0,111 |

Dans Takahashi (IT), l'unité en tête est la même pour les sections pharmaceutique (fin `r`, 0 contre 21) et astronomique. Pour la section balnéaire, IT place en tête le début `ot` (7 contre 14), ZL le début `o`. Les deux transcriptions décrivent le même manuscrit et partagent le découpage des étiquettes : leur accord n'est pas une confirmation indépendante. [Détail](RESULTATS.json)

## Longueur des étiquettes

Mesure secondaire, en nombre de signes.

| Section | Première sorte | Autre sorte | Probabilité ZL | Probabilité IT |
|---|---:|---:|---:|---:|
| Pharmaceutique : récipient / fragment | 6,9 | 6,1 | 0,068 | 0,096 |
| Astronomique : étoile / autre | 6,3 | 8,4 | 0,026 | 0,031 |
| Balnéaire : figure / tube ou bassin | 5,3 | 6,2 | 0,069 | 0,150 |

Les étiquettes d'étoiles sont plus courtes que les autres étiquettes des deux mêmes pages. Cet écart n'entre pas dans la règle de décision et peut tenir à la place disponible autour d'une étoile.

## Puissance

Part des essais où une unité fictive est détectée, selon la part d'étiquettes qui la portent dans la sorte la moins nombreuse et dans l'autre.

| Unité fictive | Pharmaceutique | Astronomique | Balnéaire |
|---|---:|---:|---:|
| 40 % / 5 % | 92 % | 44 % | 75 % |
| 25 % / 5 % | 46 % | 5 % | 20 % |
| 15 % / 3 % | 21 % | 0 % | 4 % |

Le test voit bien une marque portée par 40 % des étiquettes de récipients. Il voit mal une marque plus rare. Pour la section astronomique, il n'a presque aucune puissance : seules 2 pages portent à la fois des étiquettes d'étoiles et d'autres étiquettes.

## Ce que cela dit, et ne dit pas

- Aucune marque fréquente, en début ou en fin d'étiquette, ne distingue un récipient d'un fragment de plante.
- L'absence de la fin `r` sur les récipients est une piste, pas un résultat : sa probabilité isolée est de 0,009, mais 54 unités ont été essayées et la probabilité corrigée est de 0,087.
- Les trois probabilités voisines de 0,09 (pharmaceutique, balnéaire, longueurs) ne s'additionnent pas en preuve. Elles justifient de refaire le test avec plus d'étiquettes ou une attribution indépendante des objets.
- La sorte d'objet est le jugement d'un transcripteur.
- Une différence pourrait tenir à la mise en page plutôt qu'au contenu.
- Les étiquettes du zodiaque (299) ne sont pas testées : elles portent toutes le même type de locus, sans distinction d'objet.

## Reproduction

Python 3 avec NumPy et SciPy, depuis ce dossier :

```sh
python3 etiquettes.py RESULTATS.json
```

Le calcul prend environ cinq minutes.
