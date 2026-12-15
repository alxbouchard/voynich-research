# 128 · Deux signes peuvent-ils cacher la même lettre ?

**La clé à 22 valeurs avec au plus deux signes équiprobables par valeur échoue avant même de choisir une langue.** Sur les 43 faces dites B de Reddy et Knight, elle en demanderait au moins 26. La conclusion résiste à une remise en ordre arbitraire des signes à l’intérieur de chaque mot. Elle dépend de l’unité de transcription et du mécanisme de choix.

[Protocole](PROTOCOLE.md) · [Justification des probabilités](CALCUL.md) · [Méthode et sources en anglais](METHODS.md) · [Vérifier les sorties](RESULTATS.csv)

## Voir le problème

![Première ligne de f108v, début, bibliothèque Beinecke de Yale](https://collections.library.yale.edu/iiif/2/1006265/535,123,1966,326/full/0/default.jpg)

Au début de [f108v, vue Yale 1006265](https://collections.library.yale.edu/iiif/2/1006265/535,123,1966,326/full/0/default.jpg), les deuxième et quatrième groupes se ressemblent beaucoup. On voit le rond et les deux petites courbes. La fin change.

| Lecture | Quatre premiers groupes |
|---|---|
| [Reddy et Knight](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data/voy.b.ann.wds#L1424) | `BSC8AE 4OFCC8AR OPC89 4OFCC89` |
| [IT](../../voynich_20261028/data/IT2a-n.txt#L4858) et [ZL](../../voynich_20261028/data/ZL3b-n.txt#L7549) | `pchedal qokeedar otedy qokeedy` |

Dans le quatrième groupe de la première lecture, on compte deux `C` et un `O` dans un mot contenant `9`. Dans le deuxième, on compte les mêmes quantités dans un mot dépourvu de `9`. Chaque position compte. Les symboles sont des conventions de transcription. Le `C` de Reddy ne désigne pas l’unité appelée `C` dans notre autre codage.

Sur **cette face**, on compte 603 `C` et 310 `O`. Parmi ces 913 positions, 591 appartiennent à un mot qui contient `9`. Si le scribe choisit au hasard entre `C` et `O` pour la même valeur, en conservant sa préférence propre à la page, on attend en moyenne 591 × 603 / 913 = 390,33 `C` dans ces mots. On en observe 437.

Sur **les 43 faces**, en refaisant le calcul séparément pour chacune, on en attend 7 105,80. On en observe **9 203** et seulement 4 306 `O` dans ces mots. Les totaux de 11 689 `C` contre 10 806 `O`, pris seuls, ne franchissaient même pas notre seuil très prudent contre le choix à parts égales. Le contenu des mots tranche. Ce contraste a été choisi pour l’illustration après calcul parmi [toutes les paires testées](resultats/pairs.csv). [Détail par face](resultats/contrast.csv)

## De la paire à toutes les clés

On cache les deux signes sous une marque commune. On demande si leur répartition selon la longueur du mot, les autres signes du mot ou les répétitions de la marque peut s’expliquer par des tirages indépendants. On garde les comptes séparés de chaque face. Pour la question supplémentaire des chances égales, on garde uniquement le total des deux signes et on vérifie aussi son partage.

La [recherche de clé précédente](../2026-12-15-ordre-des-mots/RAPPORT.md) savait retrouver des lettres sur des messages connus. Son échec sur le Voynich pouvait venir d’un mauvais dictionnaire ou d’une mauvaise clé. Ici, aucune clé particulière n’est choisie. Les résultats couvrent toutes les affectations respectant les hypothèses, avec un risque global de fausse exclusion borné à 1 % pour la famille précisée dans le protocole.

Sur les 17 496 groupes sans astérisque des 43 faces, les 34 signes permettent 561 paires.

| Choix du représentant, ordre libre dans le mot | Paires écartées | Valeurs nécessaires sans plafond de variantes | Si deux signes au plus par valeur |
|---|---:|---:|---:|
| Préférences libres sur chaque face | 306 | 18 | 19 |
| Chances égales entre les variantes d’un répertoire fixe | 502 | 22 | **26** |

**Pourquoi 26 ?** Pour passer de 34 signes à 22 valeurs avec au plus deux signes par valeur, il faut trouver 12 paires disjointes. Or parmi les 59 paires encore possibles à chances égales, **18 signes n’ont aucun partenaire**. Les 16 autres permettent au plus huit paires. On peut effectivement en choisir huit, `VI 3D U6 WG 15 HK LY JT`. Ce sont de simples possibilités arithmétiques. Il reste 34 − 8 = 26 valeurs au minimum. Le [diagnostic fait ensuite](resultats/diagnostic.csv) en n’utilisant que les fréquences n’aurait imposé que 20 valeurs.

**Et si chacun choisissait à sa guise sur chaque page ?** Sous l’hypothèse de tirages indépendants, les 18 signes `2489ABCEFIMNOPRSXZ` se distinguent deux à deux et portent **75 971 des 77 300 positions**. Même avec plus de deux variantes, gardons pour chaque valeur son signe globalement le plus fréquent, un seul en cas d’égalité. On couvre ainsi au moins autant de positions. Les autres représentants réunis peuvent donc occuper au plus **1 329 positions, soit 1,72 %**. Une valeur très fréquente pourrait avoir une variante rare. Ce calcul ne limite ni le nombre de fois où le scribe avait le choix, ni le nombre de lettres du sens caché.

## Ce qui dépend de la transcription

Tous les chiffres ci-dessous tolèrent un mélange interne aux mots. Les lignes réemploient souvent les mêmes pages. Les minima tiennent compte des seules exclusions, sans garantie qu’un système à ce minimum fonctionne.

| Lecture | Signes | Groupes | Préférences libres, nombre de variantes libre | Chances égales, deux au plus |
|---|---:|---:|---:|---:|
| Reddy B, 20 premières faces | 31 | 6 889 | 14 | 23 |
| Reddy B, 23 suivantes | 33 | 10 607 | 17 | 25 |
| Reddy B, ensemble | 34 | 17 496 | 18 | 26 |
| Reddy, 225 faces | 35 | 37 527 | 19 | 27 |
| IT regroupé, 43 faces | 30 | 17 584 | 21 | 26 |
| ZL regroupé, 43 faces | 33 | 15 075 | 20 | 28 |
| IT regroupé, toute la prose P0 | 31 | 33 383 | 22 | 26 |
| ZL regroupé, toute la prose P0 | 35 | 28 491 | 21 | 28 |
| IT caractère par caractère, P0 | 21 | 33 383 | 17 | 20 |
| ZL caractère par caractère, P0 | 25 | 28 491 | 17 | 22 |

[Les 40 cas, avec et sans contrainte d’ordre](resultats/witnesses.csv) · [Signes isolés et plus grosse paire restante](resultats/checked.csv) · [Pages et empreintes](resultats/pages.csv)

Une autre observation, faite après calcul, précise ce qui reste ouvert. Dans la prose P0, `k` et `t`, pris séparément, se distinguent par la présence de `q` dans le mot. Chez IT on compte 3 132 `k` dans ce contexte au lieu de 2 796,95 attendus. Chez ZL, 2 978 au lieu de 2 647,67. Pour les formes composées `ckh` et `cth`, aucune des épreuves ne franchit le seuil dans ces deux lectures, malgré un déséquilibre en début de mot. Leurs totaux sont 863 contre 888 chez IT et 779 contre 770 chez ZL. Une non-exclusion laisse plusieurs explications, dont le manque de puissance. Elle n’identifie aucune lettre.

## Contrôles et limites

- [Douze passages chiffrés de quatre façons](resultats/controls.csv) donnent 36 tables conformes au modèle et 12 volontairement déviantes. Aucun rejet erroné parmi les 430 paires véritablement représentées des 36 premières. On détecte les 12 choix volontairement dictés par la longueur pour une lettre fréquente.
- On impose au moins 18 valeurs dans 28 des 30 essais hébreux et latins prévus ensemble, dont 10/10 à parts égales, 10/10 à 90/10 et 8/10 avec tri et préférence variable. Le tri après tirage explique une précaution essentielle. Un test qui suppose l’ordre déjà fixé séparerait à tort **127 paires sur 143** dans les douze passages triés.
- [Vérifications](resultats/validation.json) sur 46 410 probabilités de queue en petite taille et 1 339 graphes. Un deuxième programme recompte les deux contrastes conservés pour chacune des 4 682 paires et vérifie les certificats. Les huit sorties ont été reproduites à l’octet près dans une autre copie. Ces contrôles internes ne remplacent pas une expertise indépendante du manuscrit.

**Portée.** Le mélange autorisé déplace les unités déjà constituées. Mélanger des caractères EVA avant de regrouper `ii`, `iii` ou `ch` peut modifier ces unités. Un signe doit avoir une valeur fixe dans l’échantillon, les frontières de mots doivent être conservées et les omissions ou choix de transcription ne doivent pas sélectionner une variante de façon différentielle. Les choix dictés par la position, le mot ou un signe voisin, une table qui change de sens, des abréviations ou d’autres unités restent possibles. Le test ne permet de conclure ni à l’absence d’hébreu, ni à l’existence d’un texte chiffré. Il élimine un mécanisme précis dans des lectures précisées. Aucun mot n’est traduit.
