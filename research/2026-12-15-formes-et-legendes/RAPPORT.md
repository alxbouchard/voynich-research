# Étude 156 · Les formes les plus isolées se trouvent-elles près des dessins ?

**Oui, dans un sens restreint.** Parmi les formes qui n’apparaissent qu’une fois, celles des légendes sont plus souvent éloignées du reste du vocabulaire que celles des paragraphes. L’écart persiste quand on compare deux formes de même longueur sur le même panneau, sans supposer que l’ordre du fichier soit celui de la plume. Il est trop peu discriminant pour reconnaître le rôle de la plupart des formes. Il n’identifie aucun objet.

[Protocole](PROTOCOLE.md) · [Correction du dépliant](LECTURE.md) · [Methods and replication](METHODS.md) · [Vérifier les résultats](../../tools/verify_156_157.py) · [Le livre et l’interprète](../2026-12-15-deux-couronnes/LIVRE_ET_INTERPRETE.md)

## Une difficulté pour un copiste qui imiterait ce livre

Une façon économique de remplir un livre serait de reprendre des inscriptions récentes avec de petites modifications. Pourtant certaines formes longues ne se retrouvent ni parmi les voisins de la page ni parmi les formes usuelles, même avec deux différences. Comment se répartissent-elles sur la page ?

La question vient de l’[annexe E.3 de Paul Stark et Claude Opus 5.5](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/paper/src/appendix.md#L757-L767). La [prépublication](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/README.md) propose une procédure de copie et de variation. Ses auteurs évoquent eux-mêmes une difficulté de leur générateur avec les formes uniques. Nous avons réécrit le calcul de cette annexe pour la comparaison entre légendes et paragraphes. Le calcul suivant, qui apparie le panneau et la longueur et supprime l’ordre, est notre ajout. Aucun des deux ne tranche l’existence d’un message.

## Ce qui se reproduit

Une forme est dite unique si elle apparaît une seule fois dans la transcription filtrée. Pour la définition de départ, il faut au moins trois suppressions, insertions ou substitutions de caractères pour passer de la forme à chacun des mots fréquents du livre et à chacun des quarante mots qui la précèdent sur son panneau. Les mots fréquents apparaissent au moins dix fois. Les caractères sont ceux de la translittération. Ils ne coïncident pas nécessairement avec des signes indivisibles de l’original.

Dans ZL, il y a **5 526 formes uniques sur 38 616 occurrences retenues**. Nous retrouvons les **1 328 lignes**, dans l’ordre, sur les huit champs comparés du [catalogue externe](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/data/oneoff_catalogue/free_oneoffs_catalogue.csv). Il s’agit d’un décompte à travers toutes les catégories de texte.

| Emplacement | Parmi les formes uniques de cet emplacement | Part isolée |
|---|---:|---:|
| Légende, L | 138 / 419 | 32,94 % |
| Paragraphe, P | 1 038 / 4 551 | 22,81 % |

Le dénominateur est important. Il ne s’agit pas de dire qu’un tiers de toutes les légendes sont des mots isolés. La ligne « légende » peut comporter plus d’un mot. Le type L vient de l’édition. La correspondance de chaque mot avec une figure déterminée n’a pas été vérifiée ici.

Les [deux permutations](resultats/permutations.json) reproduisent les valeurs numériques publiées. On compte 2 tirages au moins aussi extrêmes sur 2 000, puis 0 sur 2 000 avec les classes de longueur. Après ajout d’une unité au numérateur et au dénominateur, les probabilités brutes valent 0,00150 et 0,00050. L’annexe mentionne une correction de Holm. Les valeurs affichées coïncident avec les probabilités brutes du [calcul C1](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/tools/tests/oneoffs/cluster.py#L10-L30). Nous n’avons pas pu certifier la famille ni la transformation finale de correction. Ce point ne change pas le contraste indépendant défini ci-dessous.

## Un nombre stable peut masquer un changement d’identité

Au lieu de regarder les quarante mots précédents, regardons les quarante suivants. Le total ZL reste de **1 328**. Pourtant **54 formes sortent et 54 autres entrent**, dont 16 changements touchent des formes de légendes. Pour une permutation uniforme de tout le panneau on attendrait en moyenne 1 337,31 formes isolées. Cette moyenne est un repère théorique. Elle ne fournit pas à elle seule un test de copie.

Sur le panneau f70v2, `dolaram` précède immédiatement `okaram` dans [ZL](../../voynich_20261028/data/ZL3b-n.txt#L3500-L3501) comme dans [IT](../../voynich_20261028/data/IT2a-n.txt#L2204-L2205). Il suffit de supprimer le `d` et de remplacer le `l` par `k`. La première forme passe le filtre en regardant en arrière, puis échoue en regardant en avant. La chronologie de l’écriture de ces figures reste inconnue.

Autre limite, `okaircham` en f72r2.15 a comme voisin `okarcham` dans [ZL, f72r2.31](../../voynich_20261028/data/ZL3b-n.txt#L3690). Dans [IT, au même endroit](../../voynich_20261028/data/IT2a-n.txt#L2318), `okar.cham` donne deux mots. Ainsi le voisin disparaît sans qu’une seule lettre de cette seconde inscription ne change.

## L’épreuve sans ordre de lecture

Nous exigeons maintenant qu’une forme unique soit à au moins trois modifications **de toutes les autres occurrences du panneau et de toutes les formes fréquentes du livre**. Nous ne comparons que les groupes contenant à la fois L et P de longueur identique. La comparaison sur le panneau fixe les indications locales de section, de main et de cahier. Elle ne neutralise pas la place en début de ligne, les écarts de segmentation ou le soin apporté à une légende.

| Mesure | [ZL](resultats/ZL-summary.json) | [IT](resultats/IT-summary.json) |
|---|---:|---:|
| Panneaux / groupes de retrait de feuillets | 35 / 21 | 32 / 18 |
| Groupes de longueur et panneau, dont informatifs | 101 / 57 | 96 / 46 |
| Isolées parmi les formes uniques L admissibles | 70 / 237 | 57 / 194 |
| Isolées parmi les formes uniques P admissibles | 76 / 367 | 55 / 360 |
| L isolées attendues à répartition interchangeable | 56,52 | 40,17 |
| Probabilité conditionnelle unilatérale | 0,000579 | 0,00000281 |
| Duels gagnés par L / perdus / à égalité | 173 / 78 / 626 | 165 / 41 / 573 |
| Score par paire, demi-point à égalité | 55,42 % | 57,96 % |
| Plus faible score après retrait d’un groupe de feuillets | 54,10 % | 56,45 % |

Exemple de lecture du tableau. Dans ZL, sur 877 paires possibles, la légende est seule à être isolée dans 173 cas. Le mot de paragraphe est seul à l’être dans 78 cas. Dans **626 cas**, l’information ne départage rien. Un même mot peut participer à plusieurs duels. Le score n’est ni une probabilité de bonne traduction ni une performance sur des pages nouvelles.

Les trois critères prévus sont atteints dans les deux éditions. Lorsque le rapport des chances d’isolement vaut quatre entre L et P, la loi exacte donne au test de décompte une puissance supérieure à 99 %. À un facteur deux, cette capacité tombe à 78 % et 69 %. Le contrôle positif concerne le nombre, pas le sens de ces inscriptions. Les deux transcriptions décrivent le même livre. Les probabilités supposent que les places L et P sont échangeables dans chaque groupe conditionnellement aux marges. Elles ne tiennent pas compte de toutes les dépendances entre mots.

## Interprétation et arrêt

Un imitateur voulant reproduire ce trait doit aussi faire varier la manière de créer des formes rares selon leur emplacement. Des noms particuliers, une écriture condensée, des gabarits propres aux légendes et des conventions éditoriales peuvent produire un tel écart. La [phase 23](../../voynich_phase23/RAPPORT.md) avait déjà montré qu’un gabarit sans message pouvait produire une différence de bord de mot. Elle ne testait pas la mesure de cette étude.

Les auteurs [ne trouvent pas de rapprochement concluant entre pages à plantes ressemblantes](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/results/CONSOLIDATED_FINDINGS.md#L1171-L1186) pour leur test. Nous n’avons pas rejoué cette partie. Un mot très rare et isolé serait justement difficile à reconnaître sur une autre page. Pour attribuer une signification, il faudrait une règle qui identifie correctement un même objet ou une même propriété sur d’autres feuillets, à l’aveugle et avec des leurres comparables. Les [limites d’éligibilité](../../voynich_phase26/RAPPORT.md) restent en vigueur.

Arrêt après cette comparaison. Aucune attribution de sens à un mot, aucune inférence sur la foi ou la sincérité des auteurs. L’[étude 157](../2026-12-15-deux-couronnes/RAPPORT.md) teste séparément une recette locale sur les couronnes du zodiaque.

[Positions ZL](resultats/ZL-positions.csv) · [Positions IT](resultats/IT-positions.csv) · [Groupes ZL](resultats/ZL-strata.csv) · [Groupes IT](resultats/IT-strata.csv) · [Empreintes](RESULTATS.csv)
