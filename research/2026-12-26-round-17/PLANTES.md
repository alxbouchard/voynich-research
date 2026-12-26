# Comment vérifier une suite de plantes

**Un cas passe les quatre seuils de ressemblance. L'inspection du dessin l'écarte comme copie fidèle.** On peut le contrôler sur [Yale 7r](https://collections.library.yale.edu/iiif/2/1006088/full/950,/0/default.jpg) et [Munich, vue 20](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00094611_00020/full/780,/0/default.jpg). L'un porte une étoile de longues lames au-dessus d'une racine à deux bras presque lisses. L'autre a plusieurs rameaux feuillus et une souche horizontale garnie de protubérances.

[Premier plan](AVANT_PLANTES.md) · [Extension](AVANT_FAMILLES.md) · [Recherche avec des lacunes](AVANT_LACUNES.md) · [Reproduction](METHODS_EN.md)

## Le principe et les témoins connus

Deux dessins d'une série de quatre, le premier et le troisième, servent à choisir une série dans un second livre. Si c'est le bon endroit, le deuxième et le quatrième devraient se ressembler eux aussi. Le programme classe des **images de pages**. Il peut réagir à la disposition du texte, aux marges et aux couleurs. La position de la bonne réponse et la morphologie des dessins restent à vérifier séparément.

Par exemple, avec les images 9 et 11 de l'herbier de Florence, on retrouve la série 9 à 12 à Oxford. Les deux images réservées arrivent en tête du classement. La dernière se reconnaît à une double chaîne de racines en V. Vérifier [Florence, 12](https://improntedigitali.unifi.it/iiif-server/dd6f00bf-1a16-402d-ad14-51796fd6af7e/full/560,/0/default.jpg) et [Oxford, 5v](https://iiif.bodleian.ox.ac.uk/iiif/image/d285ca4a-0085-4e8f-9482-e5e882b4d5be/full/512,/0/default.jpg).

| Jeux concurrents introduits lors du contrôle | Florence vers Oxford | Oxford vers Florence | Fausses suites acceptées dans chaque sens |
|---|---:|---:|---:|
| [LJS 419, deux modes](plantes/controles.csv) | 14/15 | 13/15 | 0/15 et 0/15 |
| [Trois autres livres](extension/controles.csv) | 14/15 | 14/15 | 0/15 et 0/15 |

Pour réussir, il fallait trouver la bonne série avec ses quatre positions dans le dixième de tête, au moins 8 fois sur 15 dans chaque sens. Les positions 2 et 4 d'une autre requête remplaçaient celles attendues dans les fausses suites, avec au plus une réussite tolérée par sens. **Les mêmes quinze suites ont servi deux fois, dans les deux directions.** Elles étaient déjà connues de l'[étude 90](../2026-12-14-manuscrits-apparentes/BOTANIQUE.md). Ce contrôle interne vérifie le repérage dans une famille connue.

## La comparaison avec le Voynich

Les 52 feuillets retenus, dans la partie botanique de f2 à f56, appartiennent à 26 feuilles doubles complètes. Deux ordres sont considérés. D'abord les deux feuillets d'une même feuille double. Ensuite deux feuillets consécutifs du même cahier. Cela donne 26 et 44 paires dont six communes, soit 64 paires différentes. Les premiers choix des [deux premières collections](plantes/choix.csv) et des [trois autres livres](extension/choix.csv) ont été enregistrés avant le calcul des rangs sur les versos pour chaque lot. Les versos étaient déjà connus d'autres recherches. Ce ne sont pas de nouvelles données réservées.

| Livre et ordre des images comparées | Images | Départs de quatre images | Deux rectos admissibles sur 64 | Aucun verso | Un seul verso | Les deux versos |
|---|---:|---:|---:|---:|---:|---:|
| Florence, Botanica 106, nos 1–96 | 96 | 93 | 29 | 24 | 5 | 0 |
| Penn, LJS 419, 1r–99r | 197 | 194 | 36 | 31 | 5 | 0 |
| Même Penn, rectos seuls | 99 | 96 | 24 | 18 | 6 | 0 |
| Penn, LJS 46, deux blocs | 104 | 98 | 32 | 29 | 3 | 0 |
| Munich, Cod.ital. 149 | 50 | 47 | 23 | 15 | 7 | 1 |
| Vatican, Pal.lat.1078, 1r–15v | 30 | 27 | 21 | 17 | 4 | 0 |
| **Total après retrait des six doubles comptes par série** | | **555** | **165** | **134** | **30** | **1** |

Le calcul a parcouru 555 départs pour chacune des 64 paires, soit 35 520 comparaisons, puis gardé 384 premières propositions. Les six séries reposent sur cinq livres. Le même LJS 419 est parcouru deux fois. Les fenêtres, feuilles et requêtes se recoupent. **Ni les 35 520 comparaisons ni les 165 propositions retenues ne sont des essais indépendants.** Chaque lot contient 210 lignes avec les recouvrements et 192 premières propositions distinctes. Voir les [rangs du premier lot](plantes/verification.csv) et les [rangs de l'extension](extension/verification.csv).

### Le cas de Munich

Les deux rectos désignent les vues 18 et 20 parmi 50. Les versos prévus sont donc les vues 19 et 21. Numérotation du lecteur de Munich à partir de 1. Les identifiants du fichier commencent à zéro.

| Yale | Munich | Rang sur 50 | Lecture visuelle |
|---|---|---:|---|
| [6r](https://collections.library.yale.edu/iiif/2/1006086/full/980,/0/default.jpg) | [18](https://www.digitale-sammlungen.de/en/view/bsb00094611?page=18) | 2 | Des groupes de feuilles latérales. Leur répartition diffère. |
| [6v](https://collections.library.yale.edu/iiif/2/1006087/full/980,/0/default.jpg) | [19](https://www.digitale-sammlungen.de/en/view/bsb00094611?page=19) | 5 | À Yale, des têtes rondes bleues au-dessus de feuilles étoilées. À Munich, des feuilles groupées par trois. La notice paraît commencer par *Herba trifoglio*, lecture normalisée à contrôler. |
| [7r](https://collections.library.yale.edu/iiif/2/1006088/full/980,/0/default.jpg) | [20](https://www.digitale-sammlungen.de/en/view/bsb00094611?page=20) | 4 | Rosette de longues lames contre rameaux à feuilles plus larges. |
| [7v](https://collections.library.yale.edu/iiif/2/1006089/full/980,/0/default.jpg) | [21](https://www.digitale-sammlungen.de/en/view/bsb00094611?page=21) | 2 | À Munich, un renflement racinaire volumineux, absent à Yale. |

Il fallait deux réussites sans feuille ou image commune et une rareté suffisante dans la même combinaison d'ordre et de livre. Il n'y en a qu'une. En réattribuant ensemble les deux versos de chaque feuille double, à cahier et main attribuée constants, **82 944 des 248 832 permutations** donnent au moins autant de réussites de premier choix pour Munich, ordre relié. Cette fréquence de 1 sur 3 est conditionnelle à ces échanges. Elle ne mesure pas la probabilité d'une filiation. Voir les [six premiers décomptes](plantes/bilan.csv) et les [six de l'extension](extension/bilan.csv).

### Les deux rapprochements repérés après avoir vu les réponses

- [Florence](plantes/a_examiner.csv), dessins 29–32 contre 25r, 25v, 32r, 32v à Yale. Il s'agit d'une feuille double. La grande rosette divisée de [25v](https://collections.library.yale.edu/iiif/2/1006123/full/930,/0/default.jpg) ne ressemble guère à l'éventail compact de [Florence, 30](https://improntedigitali.unifi.it/iiif-server/67a347c7-5a8e-49f8-b49f-2194ed1f283a/full/560,/0/default.jpg).
- [Penn LJS 419](plantes/a_examiner.csv), vues n172–175 contre 36r, 36v, 37r, 37v. Le même cas est compté dans les deux ordres. Sur [37v](https://collections.library.yale.edu/iiif/2/1006147/full/930,/0/default.jpg), trois boutons terminaux et une racine sombre ramifiée. Sur [86v](https://archive.org/details/ljs419/page/n175/mode/1up), deux formes rouges sur le côté et une racine transverse.

Ces deux cas apparaissent uniquement si l'on examine toutes les positions après vérification. Les [autres livres](extension/a_examiner.csv) ne livrent que le cas de Munich décrit plus haut. Aucun nom n'a été reporté sur le Voynich.

## Des dessins qui changent de place

On peut reconnaître une plante même lorsque le compilateur a modifié la suite. Le rapprochement des herbiers de cette famille a été signalé dans un [compte rendu de la recherche de Bryce Beasley](https://ciphermysteries.com/2025/02/02/bryce-beasley-alchemical-herbals-and-voynich-herbal-a). Voici deux vérifications sur les images elles-mêmes.

- À [Florence, n° 5](https://improntedigitali.unifi.it/iiif-server/30eb8690-e0a7-4747-9c00-07ea5fa2d1ed/full/560,/0/default.jpg) et à [Penn LJS 46, n84](https://archive.org/details/ljs46/page/n84/mode/1up), on lit *Stellaria* en normalisant la graphie. Même étoile rouge sur la racine, mêmes deux fleurs et trois groupes de feuilles à trois lobes.
- La mandragore, avec le chien à gauche et le personnage à droite, vient **après** à [Florence, n° 40](https://improntedigitali.unifi.it/iiif-server/5f389ccc-361a-4897-a733-a60b813d7490/full/560,/0/default.jpg) et **avant** à [Penn, n36](https://archive.org/details/ljs46/page/n36/mode/1up).

Cela concerne les noms inscrits et les dessins des deux livres de comparaison. Aucune identification de plante vivante ou filiation directe n'en découle. Les [huit motifs](extension/motifs.csv) ont été choisis après inspection et avant classement. Les deux dessins ci-dessus sont premiers l'un pour l'autre dans les deux sens. L'inversion prouve aussi qu'une recherche strictement consécutive peut manquer des modèles proches.

## La tentative avec des lacunes s'arrête aux témoins

J'ai demandé à deux témoins de désigner le même numéro d'illustration et d'avoir tous deux pour premier choix le dessin de départ en retour. On cherche ensuite une suite croissante dans les trois livres, avec des sauts. Cela tolère des omissions et ne permet pas de réordonner arbitrairement les images.

- **Naples face à New York et Vienne.** Sur 405 demandes, 115 accords, 61 réciproques, 57 corrects et quatre faux selon la concordance de Purdue. La plus longue chaîne a 28 positions, 27 correctes. Aucun des 9 999 mélanges par blocs de pages n'égale cette longueur. Le décalage des numéros de Vienne ne conserve aucun accord réciproque. Le [tableau intégral](lacunes/nap_m652.csv) montre par exemple une erreur dans la chaîne. [La racine de Naples, 130 à droite](https://tulip.hort.purdue.edu/herbalimages/data/images/nap_130r.jpg) est numérotée 310. Les deux voisins retenus sont les racines n° 309 de [New York, en haut](https://tulip.hort.purdue.edu/herbalimages/data/images/m652_143v1.jpg) et de [Vienne, en haut](https://tulip.hort.purdue.edu/herbalimages/data/images/jac_284v1.jpg). Les [bonnes](https://tulip.hort.purdue.edu/herbalimages/data/images/m652_143v2.jpg) [positions](https://tulip.hort.purdue.edu/herbalimages/data/images/jac_284v2.jpg) se trouvaient juste en dessous.
- **LJS 46 face à Florence et Oxford.** Sur 104 requêtes, 44 numéros communs, 39 réciproques. Sur les six motifs fixés et vérifiables, seuls les numéros 12 et 92 sont retrouvés, sans erreur sur ces six. Le 73 perd la réciprocité, les 68 et 78 donnent des numéros différents, le 5 tombe sur une [autre page d'Oxford](https://iiif.bodleian.ox.ac.uk/iiif/image/8e787abf-78fc-45e3-8750-9f8be4cb8321/full/512,/0/default.jpg) sans numéro admis dans la concordance. Le décalage des numéros ne conserve aucun accord. Les autres accords restent sans vérité de référence établie. Une [chaîne de huit](lacunes/results.json) ne remplace pas ce contrôle.

Il fallait retrouver au moins **trois des six** motifs. **Arrêt avant Yale.** Les 39 rapprochements de Penn ne sont pas 39 identifications vérifiées. Une recherche de correspondances omettant ou réarrangeant des dessins reste donc en suspens. [Données du second contrôle](lacunes/l46_fi.csv).
