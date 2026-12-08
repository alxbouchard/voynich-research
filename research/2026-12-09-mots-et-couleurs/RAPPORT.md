# Les mots d'une page annoncent-ils les couleurs de sa plante ?

9 décembre 2026. **Aucun mot traduit.** Les formes citées désignent des suites de signes.

**Résultat.** Sur 119 pages d'herbier, aucun mot, aucun début et aucune fin de mot n'est attaché à la présence de bleu ou de rouge dans le dessin au-delà de ce que donne le hasard. Le test mot par mot aurait repéré presque à coup sûr un mot présent sur 60 % des pages portant la couleur et 10 % des autres. Un mot de couleur aussi régulier n'existe donc pas dans ces pages. Un lien plus faible reste possible.

## Ce qui a été mesuré

**Côté dessin.** [`couleurs.py`](couleurs.py) compte les pixels de peinture bleue et rouge sur l'image Yale de chaque page, sans intervention humaine. Une page est dite BLEU à partir de 0,03 % de pixels bleus, ROUGE à partir de 0,10 % de pixels rouges. Sur 119 pages, 53 portent du bleu et 42 du rouge. Les seuils ont été fixés après avoir regardé [six pages](planche_detecteur.jpg) pour vérifier le détecteur, avant tout calcul sur le texte.

**Côté texte.** Les mots des paragraphes de chaque page, transcription Zandbergen–Landini (ZL), vérification avec Takahashi (IT).

**Hasard de référence.** La couleur est redistribuée 2 000 fois entre pages, de deux façons : à l'intérieur de chaque cahier et langue de Currier, puis à l'intérieur de chaque bifeuillet. La seconde est stricte : les quatre pages d'un bifeuillet ont été écrites et peintes ensemble.

Le [protocole](PROTOCOLE.md) a été commité avant les calculs (commit `606978e`) et son addendum avant la mesure mot par mot. Les 119 pages sont les pages d'herbier qui ont une image à elles seules ; les dépliants f90 et f95 et la page f94v sont exclus, ainsi que f65r, sans paragraphe dans la transcription. Le protocole annonçait 120 pages ; le compte réel est 119.

## Mesure mot par mot

Pour chaque mot présent sur au moins 5 pages, un test exact compare « le mot est sur la page » et « la page porte la couleur ». On retient le mot le plus lié, puis on regarde si le hasard fait aussi bien.

| Couleur, transcription | Mot le plus lié | Pages du mot | Dont avec la couleur | Probabilité, par cahier et langue | Probabilité, par bifeuillet |
|---|---|---:|---:|---:|---:|
| Bleu, ZL | `dy` | 76 | 41 | 0,57 | 0,64 |
| Bleu, IT | `olaiin` | 9 | 8 | 0,66 | 0,72 |
| Rouge, ZL | `kchy` | 26 | 15 | 0,55 | 0,58 |
| Rouge, IT | `shocthy` | 7 | 6 | 0,62 | 0,66 |

Dans plus d'un tirage au hasard sur deux, un mot fait aussi bien que le meilleur mot réel. Le mot en tête change d'une transcription à l'autre. [Détail et cinq premiers mots](RESULTATS_MOTS.json)

**Puissance.** Un mot fictif a été ajouté aux pages portant la couleur avec une probabilité p1, aux autres avec p0, 100 fois par niveau.

| Mot fictif : pages avec la couleur / autres pages | Détecté, bleu | Détecté, rouge |
|---|---:|---:|
| 60 % / 10 % | 96 % | 100 % |
| 40 % / 10 % | 46 % | 61 % |
| 30 % / 5 % | 44 % | 51 % |

## Débuts et fins de mots

Ajout du 10 décembre, fixé dans le second addendum du protocole avant calcul (commit `4b8580a`). Les unités sont les débuts et les fins de 1 à 3 signes EVA, gardés s'ils apparaissent sur au moins 10 pages : 338 unités dans ZL, 332 dans IT. Pour chacune, on compare la part des mots qui la portent entre les pages avec et sans la couleur, et on retient le plus grand écart.

| Couleur, transcription | Unité en tête | Part des mots, pages avec la couleur | Part des mots, pages sans | Probabilité, par cahier et langue | Probabilité, par bifeuillet |
|---|---|---:|---:|---:|---:|
| Bleu, ZL | début `of` | 0,33 % | 0,06 % | 0,52 | 0,74 |
| Bleu, IT | début `c` | 22,2 % | 27,1 % | 0,87 | 0,97 |
| Rouge, ZL | début `tod` | 0,05 % | 0,24 % | 0,80 | 0,81 |
| Rouge, IT | fin `oar` | 0,03 % | 0,22 % | 0,43 | 0,40 |

Aucun début ni aucune fin de mot n'est lié au bleu ou au rouge au-delà du hasard, et l'unité en tête change d'une transcription à l'autre.

**Puissance.** Une unité fictive portée par une part des mots sur les pages colorées, et une part plus faible ailleurs, est détectée ainsi sur 100 essais :

| Unité fictive : pages avec la couleur / autres | Détectée, bleu | Détectée, rouge |
|---|---:|---:|
| 5 % des mots / 1 % | 100 % | 100 % |
| 3 % / 1 % | 99 % | 100 % |
| 2 % / 0,5 % | 100 % | 98 % |

Une marque de couleur portée par seulement 2 mots sur 100 aurait donc été vue. La simulation ajoute une unité nouvelle et rare ; un petit déplacement d'une unité déjà très fréquente, comme le début `c`, serait plus difficile à voir. [Détail](RESULTATS_AFFIXES.json)

## Mesure globale

Un classifieur prédit la couleur d'une page à partir de tous ses mots, les pages d'un même bifeuillet étant retirées ensemble de l'ajustement.

| Trait prédit | Gain observé (bits par page) | Gain moyen du hasard | Probabilité, par cahier et langue | Probabilité, par bifeuillet |
|---|---:|---:|---:|---:|
| Bleu, ZL | −1,49 | −1,70 | 0,24 | 0,41 |
| Rouge, ZL | −1,19 | −1,45 | 0,18 | 0,45 |
| Bleu, IT | −1,61 | −1,68 | 0,41 | 0,73 |
| Rouge, IT | −1,31 | −1,49 | 0,28 | 0,53 |
| **Contrôle : langue de Currier, ZL** | **+0,67** | −1,43 | **0,002** | — |
| **Contrôle : langue de Currier, IT** | **+0,67** | −1,44 | **0,002** | — |

Un gain négatif signifie que le classifieur prédit moins bien que la simple fréquence de la couleur. Le contrôle montre que le dispositif voit un lien réel quand il existe : il retrouve la langue de Currier, qui dépend du texte par définition. Cette mesure globale a cependant peu de puissance pour un mot isolé : le mot fictif à 60 % / 10 % n'est détecté que 25 % du temps pour le bleu et 53 % pour le rouge. C'est pourquoi la mesure mot par mot a été ajoutée. [Résultats ZL](RESULTATS_ZL.json) · [Résultats IT](RESULTATS_IT.json)

## Ce que cela dit, et ne dit pas

- Les mots entiers des paragraphes ne signalent pas la couleur bleue ou rouge de la plante de façon régulière.
- Les tests voient un mot entier, un début ou une fin de mot. Ils ne verraient pas une couleur notée par plusieurs mots différents ou par le milieu d'un mot.
- La peinture a pu être posée par une autre main, plus tard. Le texte pourrait alors décrire une plante sans que la couleur peinte lui corresponde.
- Un herbier peut décrire une plante sans nommer sa couleur.
- Deux traits seulement sont testés. Les formes de racines, de feuilles et de fleurs demandent un jugement sur l'image et ont déjà fait l'objet d'autres études du dépôt.
- La mesure mot par mot a été conçue après avoir vu le premier résultat sur le bleu.

## Reproduction

Python 3 avec NumPy, SciPy et Pillow. Les images viennent de la bibliothèque de Yale, aux adresses de `voynich_resources/yale/image_index.json`, réduites à 900 pixels de large (`/full/900,/0/default.jpg`) et nommées `f<étiquette>.jpg`. Elles ne sont pas copiées ici.

```sh
python3 couleurs.py dossier_images COULEURS.json
python3 lien.py COULEURS.json RESULTATS_ZL.json ZL
python3 lien.py COULEURS.json RESULTATS_IT.json IT
python3 lien_mot.py COULEURS.json RESULTATS_MOTS.json
python3 lien_affixe.py COULEURS.json RESULTATS_AFFIXES.json
```

`lien.py` prend environ 40 minutes pour ZL à cause de la simulation de puissance.
