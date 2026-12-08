# Zodiaque : l'étiquette dépend-elle de la place ou de l'aspect de la figure ?

11 décembre 2026. **Aucun mot traduit.** Les formes citées désignent des suites de signes.

**Résultat.** La forme des étiquettes ne dépend pas de l'anneau où se trouve la figure, et ce test avait la puissance de voir un lien net. Seule la longueur diffère : les étiquettes de l'anneau intérieur sont plus courtes. Pour les figures vêtues ou nues, deux pages seulement mêlent les deux sortes : le test ne conclut rien.

## Test A : anneau intérieur contre le reste

L'anneau de chaque étiquette vient des commentaires du transcripteur dans le fichier Zandbergen–Landini. Sur les 12 pages, 290 étiquettes lisibles : 107 sur l'anneau intérieur, 183 ailleurs. Les unités sont le premier mot, ses débuts et ses fins de 1 à 3 signes (65 unités). L'unité la plus liée à l'anneau est comparée à 5 000 redistributions à l'intérieur de chaque page. [Protocole](PROTOCOLE.md) commité avant calcul (commit `9ad7906`).

| Mesure | Anneau intérieur | Reste | Probabilité |
|---|---:|---:|---:|
| Unité en tête : fin `edy` | 8 sur 107 | 3 sur 183 | 0,50 |
| Même test, espaces incertains joints | 8 sur 107 | 3 sur 183 | 0,50 |
| Longueur moyenne en signes | 6,1 | 6,9 | 0,003 |

Un tirage au hasard sur deux fait aussi bien que la meilleure unité réelle. La différence de longueur est nette, mais l'anneau intérieur offre moins de place : elle peut venir de la mise en page.

**Puissance.** Une unité fictive portée par 40 % des étiquettes intérieures et 5 % des autres est détectée dans 100 % des essais ; à 25 % / 5 %, dans 95 % ; à 15 % / 3 %, dans 58 %.

Sur f72r1, le transcripteur signale que l'anneau intérieur est celui des figures dans un tonneau. Les cinq étiquettes intérieures (`ofaralar`, `otchoshy`, `otchdal`, `okeey ary`, `otainy`) et les dix extérieures ne partagent aucune marque propre à l'un des deux groupes. Quinze étiquettes ne permettent pas de test.

## Test B : figure vêtue contre figure nue

Addendum commité avant le relevé (commit `a414123`). Deux lecteurs IA séparés ont reçu uniquement des vues de cinq diagrammes, sans transcription ni étiquette, et ont noté chaque figure vêtue, nue ou incertaine. Leurs relevés sont dans [lecteur_1.json](lecteur_1.json) et [lecteur_2.json](lecteur_2.json).

- Les deux lecteurs retrouvent le nombre attendu de figures sur chaque anneau.
- Sur 84 figures notées par les deux, ils s'accordent sur 83.
- L'appariement aux étiquettes se fait par ordre d'horloge dans chaque anneau ; l'écart moyen entre la position relevée et celle du transcripteur va de 4 à 15 minutes d'horloge.

| Diagramme | Vêtues | Nues | Écartées |
|---|---:|---:|---:|
| Poissons, f70v2 | 0 | 28 | 1 |
| Bélier sombre, f70v1 | 7 | 5 | 3 |
| Bélier clair, f71r | 14 | 0 | 1 |
| Taureau clair, f71v | 12 | 3 | 0 |
| Taureau sombre, f72r1 | 0 | 14 | 1 |

Seuls le Bélier sombre et le Taureau clair portent les deux sortes : 27 étiquettes, 19 vêtues et 8 nues. Sur ces 27 étiquettes, 6 unités seulement atteignent le minimum de 5 occurrences. L'unité en tête est le début `ota` (4 vêtues, 5 nues), probabilité 0,13. La puissance est de 23 % pour une marque portée par 40 % des étiquettes d'une sorte. **Ce test ne peut rien conclure.** [Détail](RESULTATS.json) · [appariement](ANNOTATIONS.json)

Le relevé apporte tout de même un fait de dessin : la tenue des figures suit surtout la page. Les Poissons et le Taureau sombre n'ont que des figures nues, le Bélier clair que des figures vêtues.

## Ce que cela dit, et ne dit pas

- Sur les 12 pages, aucune marque en début ou en fin d'étiquette ne distingue l'anneau intérieur.
- Le test A ne voit pas un lien porté par des mots tous différents, comme le seraient des noms propres.
- Le test B manque de données, pas de méthode : il faudrait d'autres pages mêlant figures vêtues et nues, et il n'y en a pas dans le zodiaque.
- Les lecteurs sont deux IA du même modèle. Leur accord ne vaut pas une expertise indépendante.
- Une seule transcription porte les anneaux ; Takahashi n'a pas servi de vérification.

## Reproduction

Python 3 avec NumPy et SciPy, depuis ce dossier :

```sh
python3 zodiaque.py
python3 apparier.py lecteur_1.json lecteur_2.json ANNOTATIONS.json
python3 test_anneaux.py RESULTATS.json ANNOTATIONS.json
```

Les vues données aux lecteurs sont des découpes des images Yale 127 à 130 de `voynich_resources/yale/image_index.json` ; elles ne sont pas copiées ici.
