# Étude 136 · Deux lectures de la table font-elles un mot ?

**La table sait fabriquer beaucoup de ces mots en deux fois. Avec deux tirages indépendants, elle prédit à peine mieux que le centre les séparations indiquées par l’autre transcription.** Sur 36 formes offrant plusieurs coupures et une indication d’espace dans l’autre édition, le calcul en place correctement 15. Couper au plus près du milieu en place 14. Sur les données fabriquées par la table elle-même, le même choix retrouve 6 496 jonctions sur 6 886 cas ambigus.

## Une distinction visible sur le parchemin

Sur [f24v, neuvième ligne](https://collections.library.yale.edu/iiif/2/1006121/567,1175,844,209/full/0/default.jpg), regardez le dernier groupe de la ligne centrale, à gauche de la peinture bleue. Takahashi le transcrit `chorom`. L’autre édition coupe en `chor.om`. Les sorties de la table permettent trois choix, `ch + orom`, `cho + rom` et `chor + om`. Le plus probable est ici le bon, au sens où il rejoint la seconde édition.

Sur [f108r, ligne 39](https://collections.library.yale.edu/iiif/2/1006264/277,2394,619,206/full/0/default.jpg), la première grande boucle de la ligne centrale ouvre `porol`. Le calcul choisit `por + ol`. L'autre édition indique `poro.l`. La table ne peut même pas produire `poro` en un seul tirage. Une transcription des espaces est un jugement de lecture. Aucun de ces deux exemples ne donne accès au geste mental du scribe.

| Autre cas avec point dans ZL | IT | Découpage de plus grande probabilité | ZL |
|---|---|---|---|
| [f21r.1](https://collections.library.yale.edu/iiif/2/1006114/506,583,774,244/full/0/default.jpg) | `ofychey` | `ofy + chey` | `o.fychey` |
| [f85r1.34](https://collections.library.yale.edu/iiif/2/1006228/349,2587,821,146/full/0/default.jpg) | `qokoror` | `qokor + or` | `qokor.or` |

Ces quatre cas sont tous les points ZL du lot principal. J’ai examiné les [quatre photographies et quatre autres détails](photos.csv) après le test. La proximité des traits rend les séparations discutables. Les images illustrent les emplacements, sans fournir une troisième transcription indépendante.

## D’où viennent les 1 690 formes ?

Dans le [dépôt signalé sur X](https://github.com/dapmeupfam/voynich-lossy-generator/tree/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b), [Showerhead propose](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/paper/voynich_lossy_generator.tex#L419-L440) qu’une partie des formes rares viennent de deux lectures successives de sa table. Son programme autorise à la fin du mot un second milieu et une seconde terminaison. Nous avons repris son programme, puis posé une question supplémentaire. Chaque moitié peut-elle vraiment sortir du [générateur B](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/scripts/synthetic_generator.py#L112-L139) ?

La transcription IT telle que l’analyse la source contient 37 886 occurrences, 8 148 graphies et 5 645 graphies qui n’apparaissent qu’une fois. Parmi ces dernières, 4 044 résistent au premier découpage. On retrouve exactement les [effectifs publiés](resultats/reproduction.json). La terminaison élargie en accepte 1 690. La règle combinée en accepte 1 965, soit **48,6 % des 4 044**, et non de toutes les occurrences rejetées. La règle combinée est une autre expression régulière. Réunir simplement les quatre listes donne 1 799 formes.

| Ce qu’on demande aux 1 690 formes | Nombre |
|---|---:|
| Deux tirages possibles, à n’importe quelle coupure | 1 626 |
| Deux tirages possibles à la coupure indiquée par la règle de terminaison | 1 575 |
| Les deux sorties existent aussi isolément ailleurs, hors du bifeuillet, à une coupure possible | 1 386 |
| Cette attestation extérieure existe à la coupure de la règle | 1 222 |
| Une seule coupure possible | 208 |
| Un seul couple de rangées possible | 73 |
| Il faut au moins trois tirages | 63 |
| Impossible même en répétant les tirages à volonté | 1 |

Ces lignes se recoupent. Sur les 208 coupures uniques, 135 laissent encore le choix des rangées. À [f27r.1](https://collections.library.yale.edu/iiif/2/1006126/741,452,950,274/full/0/default.jpg), le groupe de la ligne du haut à grande traverse se lit `chforaiin` dans les deux éditions. La règle suggère `chfor + aiin`. Il faut au moins trois sorties de la table, par exemple `ch + f + oraiin`. L’unique cas sans aucun découpage, `daiiirchy` à f8r.15, est de lecture incertaine dans ZL. Il serait fragile d’en faire l’argument central. [Liste des prédictions IT](resultats/predictions.csv) · [Inventaire de toutes les graphies](resultats/lexique.csv)

La simple possibilité d’une coupure est très peu sélective. Sur les **37 886 occurrences entières**, même celles déjà produites en un seul tirage, **35 714** peuvent aussi être fabriquées en deux. [Effectifs par population](resultats/besoins.csv)

## Prédire une séparation avant de l’ouvrir

Le [protocole](PROTOCOLE.md) fixe un choix unique. Nous additionnons les probabilités de toutes les manières de produire une même moitié. Nous retenons la coupure qui donne le produit le plus élevé pour les deux moitiés. Chaque égalité au meilleur rang compte comme abstention. Le concurrent prend la coupure autorisée la plus proche du milieu. La règle de terminaison donne aussi sa propre prédiction.

**Contrôle positif.** Nous avons joint les deux sorties de 10 000 couples artificiels, répartis en 50 séries, en retenant le même filtre de forme. La table retrouve 9 610 jonctions, le milieu 6 491, la règle de terminaison 8 063. Les 50 séries sur 50 passent le critère. Lorsque l’on choisit au hasard parmi les jonctions possibles sur les mêmes formes, aucune série sur 50 ne passe. Ce contrôle suppose les deux tirages indépendants et les poids exacts du générateur. [Résultats de calibration](resultats/calibration.csv)

**Épreuve dans l’autre transcription.** Les [1 690 prédictions ont été enregistrées](https://github.com/alxbouchard/voynich-research/commit/b1a7c1636154ba5c69a1096aa4a103a5b993541d) avant la comparaison spécifique avec Zandbergen et Landini. Nous connaissions déjà les deux transcriptions. La comparaison principale retient les lignes de prose entièrement lisibles avec les mêmes caractères dans le même ordre, les mêmes coupures de dessin et les deux bords du groupe confirmés. Sur 517 formes retenues, 471 restent entières en ZL, deux ont plusieurs séparations et 44 en ont une. Pour 40 de ces 44, la marque est une virgule indiquant un espace incertain.

| Une seule séparation en ZL | Cas | Table | Milieu | Règle de terminaison |
|---|---:|---:|---:|---:|
| Lignes entières, toutes les cibles évaluables | 44 | 21 | 20 | 23 |
| Dont plusieurs jonctions possibles | 36 | 15 | 14 | 17 |
| Dont un point et plusieurs jonctions possibles | 4 | 2 | 0 | 2 |
| Dont une virgule et plusieurs jonctions possibles | 32 | 13 | 14 | 15 |
| En acceptant aussi un ancrage sur un seul bord de ligne, cas ambigus | 64 | 30 | 21 | 33 |

Pour les 36 cas de 22 bifeuillets, 11 séparations de ZL sont impossibles avec deux sorties. Même en donnant toujours raison au meilleur découpage rétrospectif de chaque forme, on plafonnerait à **25/36**, juste sous le seuil de 70 %. La différence observée de 15 contre 14 donne une probabilité unilatérale de 0,50 sous échange des scores par bifeuillet. Avec les ancrages étendus, 30 contre 21 donne 0,099. Sur les huit points de ce second ensemble, le résultat est de 5 contre 1. Les deux ensembles se recouvrent. Une performance sur des jonctions créées en laboratoire ne suffit donc pas à transférer la lecture du modèle aux signes du livre.

[Positions](resultats/frontieres.csv) · [Séparations](resultats/espaces.csv) · [Exclusions](resultats/exclusions.csv) · [Scores et comparaisons](resultats/scores.csv)

## Et si tous les espaces étaient mal placés ?

Dans les 14 043 occurrences sans coupure interne en ZL sur des lignes concordantes, **133 exigent plus de deux tirages et 105 sont impossibles**. D’où ce [contrôle supplémentaire après observation](SANS_ESPACES.md). Retirons toutes les séparations, même les interruptions par des dessins. Laissons le programme lire autant de fois qu’il le désire. On lui permet même de produire les caractères isolés que sa propre table sait écrire.

Il reste **112 lignes impossibles sur 2 016**, à travers les deux variétés de texte. Il faut au minimum 125 insertions, suppressions ou substitutions de caractères EVA sur 82 707 caractères pour les rendre toutes compatibles. Ces corrections sont une distance mathématique au modèle. Elles n’indiquent ni quoi corriger ni qui se serait trompé. En ne gardant que les 1 992 lignes exclusivement formées de caractères présents dans la table, il reste 88 lignes impossibles et au moins 96 changements. [Par ligne](resultats/par_ligne.csv) · [Résumé](resultats/sans_espaces.csv) · [Résidus groupés](resultats/residus.csv)

**La preuve la plus courte.** La table ne peut jamais écrire `q` sans le faire suivre immédiatement de `o`. Or on trouve le groupe `qekchdy` sur trois bifeuillets. Sur chacun, l’ordre `qe` reste impossible même si l’on ignore les deux bouts de la ligne. Les images permettent d’examiner le petit trait ouvert après le grand signe ressemblant à un 4. À f107v, le groupe immédiatement précédent donne une comparaison utile, avec une boucle fermée après ce signe.

| Détail photographique, Yale MS 408 | Deux éditions EVA | FG | CD | GC |
|---|---|---|---|---|
| [f41r.10](https://collections.library.yale.edu/iiif/2/1006154/242,2845,887,198/full/0/default.jpg) | `qekchdy` | `4CDT8G` | `4CFS89` | `4ch189` |
| [f76v.17](https://collections.library.yale.edu/iiif/2/1006211/1514,1362,937,230/full/0/default.jpg) | `qekchdy` | `4CDT8G` | `4CFS89` | `4ch189` |
| [f107v.18](https://collections.library.yale.edu/iiif/2/1006263/432,1070,987,229/full/0/default.jpg) | `qekchdy` | `4CDT8G` | Ligne absente | `4ch179` |

Les conventions alphabétiques diffèrent et les relevés ont des sources communes. GC diverge plus loin dans le dernier groupe. Les photos n’établissent pas que `e` et `o` aient deux valeurs de lecture distinctes. Même avec des lignes ouvertes aux deux extrémités, les [124 obstacles disjoints](resultats/obstacles.csv) de 111 lignes exigent au moins autant de changements si tous les signes sont conservés selon la convention choisie. Pour la 112e ligne, f3v.3, c’est le `i` final de `okai` qui résiste à une lecture s’arrêtant au bout de la ligne. [Fichiers, lignes et voisins](resultats/temoins.csv)

## Conclusion

La table publiée ne peut produire le relevé littéral complet, même avec un nombre illimité de lectures et des espaces libres. Le test des frontières ne valide pas le principe des doubles lectures. Un système qui fusionne volontairement les sorties sans laisser d’espace ne promet pas une telle trace. Les auteurs envisagent eux-mêmes des écarts au mécanisme. Les erreurs de copie, d’autres combinaisons ou d’autres valeurs des traits restent possibles. On n’a identifié ni l’outil du scribe ni la signification d’un groupe.

[Calculs et vérifications en anglais](METHODS.md) · [Empreintes](RESULTATS.csv) · [Première partie de l’audit](../2026-12-15-racines-et-table/RAPPORT.md)
