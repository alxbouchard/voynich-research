# Étude 157 · Le scribe reprenait-il la légende d’en face ?

**Sur les neuf panneaux retenus, une seule des 76 positions intérieures présente une légende identique ou à une modification près de sa voisine extérieure.** On obtient couramment autant de rapprochements en tournant les textes de la couronne extérieure. Les deux transcriptions ne permettent pas d’expliquer un tiers de ces emplacements par cette recette. Elles laissent cependant trop de désaccords pour garantir la même conclusion sur les signes originaux.

[Protocole](PROTOCOLE.md) · [Methods and replication](METHODS.md) · [Table des 76 positions, deux marges](resultats/bounds.csv) · [Les trois questions de décision](DECISIONS.md) · [Le livre et l’interprète](LIVRE_ET_INTERPRETE.md)

## Le cas qui donne envie d’y croire

Sur le panneau du Lion, deux figures sont situées vers huit heures et demie si l’on lit le cercle comme un cadran. Dans les deux éditions, les inscriptions diffèrent par un caractère.

| Position | Lecture de la ligne entière | ZL | IT |
|---|---|---|---|
| f72v3.17, extérieure | `okaly` | [ligne 3766](../../voynich_20261028/data/ZL3b-n.txt#L3766) | [ligne 2372](../../voynich_20261028/data/IT2a-n.txt#L2372) |
| f72v3.31, intérieure | `otaly` | [ligne 3782](../../voynich_20261028/data/ZL3b-n.txt#L3782) | [ligne 2386](../../voynich_20261028/data/IT2a-n.txt#L2386) |

[Voir le détail à Yale](https://collections.library.yale.edu/iiif/2/1006204/1080,1260,960,1130/full/90/default.jpg) · [Vue de contexte de la figure extérieure](../2026-11-18-mots-des-images/figures-etoiles/paire/hors-gemeaux/contexte-f72v3.17.jpg) · [État de l’annotation de la figure intérieure](../../voynich_phase25/results/verification.json#L350-L363)

L’examen de l’image après le calcul montre des figures, des étoiles, une zone intérieure pâle et un pli foncé. L’orientation du détail a été adaptée pour la consultation. L’heure vient des repères de ZL et décrit la figure de façon approximative. Je n’ai pas établi une nouvelle lecture indépendante de l’encre ni l’ordre des gestes. Pour la figure intérieure, six caractéristiques visuelles seulement sur douze étaient renseignées dans le contrôle antérieur. Il en aurait fallu huit pour sa comparaison de motifs. Le rapprochement des inscriptions ne donne ni « étoile », ni « femme », ni aucun autre sens.

Sur ce seul panneau, déplacer la liste extérieure de cinq places donne par exemple `okaly` près de `okary`. Sur les 18 décalages, origine incluse, [cinq donnent une paire proche dans ZL](resultats/shifts.csv) et quatre dans IT. La coïncidence initiale n’est donc pas singulière au point de distinguer l’ordre réel.

## Ce que la recette exige

Imaginons une personne qui remplit une deuxième couronne en reprenant régulièrement la légende de la figure d’en face. Nous avons défini « régulièrement » avant de mesurer comme **au moins un tiers** des positions intérieures, soit **26 sur 76**. Nous admettons la reprise exacte, une substitution, une insertion ou une suppression d’un seul caractère de transcription sur l’inscription entière. Le seuil d’un tiers sert à éprouver une recette fréquente. On ne connaît aucune consigne d’atelier imposant cette proportion.

L’[inventaire des 300 positions](resultats/coverage.csv) comprend 299 inscriptions et une place sans inscription. Les couronnes retenues comportent 128 positions extérieures et 76 intérieures. Trois panneaux ont été écartés et 21 autres positions appartiennent à un centre ou à une autre rangée. Les neuf panneaux se trouvent sur les feuillets numérotés 70 à 73, regroupés en trois bifeuillets, avec une seule main attribuée. Ils ne forment pas neuf manuscrits indépendants.

Pour chaque figure intérieure, on garde toutes les figures extérieures à la plus petite distance angulaire. Il y a 17 égalités de distance. Aucune position n’est créditée deux fois. Une marge supplémentaire de 15 minutes de cadran ajoute des possibilités à trois positions, sans changer les totaux.

## Le plafond, avant tout calcul de probabilité

| Ce que l’on accepte comme lecture | Positions complètement lisibles | Compatibles observées | En suspens | Maximum compatible sur 76 |
|---|---:|---:|---:|---:|
| ZL seule | 64 | 1 | 12 | 13 |
| IT seule | 73 | 1 | 3 | 4 |
| L’une ou l’autre lecture complète, lacunes créditées | 61 | 1 | 15 | **16** |
| Uniquement les lectures identiques entre éditions | 33 | 1 | 43 | **44** |

Pourquoi la dernière ligne change-t-elle la conclusion ? Pour **60 positions**, les deux lectures complètes excluent la proximité, chacune avec ses propres caractères. Même en accordant les 15 positions incomplètes, on obtient au plus 16 possibilités. Cette borne accorde le bénéfice du doute à chaque lacune et accepte une paire si l’une des éditions suffit. Elle ne combine pas la moitié d’une lecture avec la moitié d’une autre.

Si l’on refuse de trancher entre les éditions dès qu’elles divergent, il ne reste que 33 positions entièrement concordantes. Trente-deux sont incompatibles et une convient. Les 43 restantes pourraient théoriquement receler assez de rapprochements pour atteindre le seuil de 26. C’est une borne de prudence, **pas 44 copies observées**. L’accord des deux transcriptions ne garantit pas non plus que le découpage des signes soit exact.

## Le contrôle des orientations

Le second calcul conserve l’ordre circulaire des textes et leurs lacunes, mais déplace leur point de départ sur chaque couronne extérieure. Il y a [17 335 296 000 combinaisons](resultats/summary.json) équiprobables dans ce modèle. Nous obtenons la distribution exacte par combinaison des décomptes de chaque panneau.

| Édition | Cas observés | Moyenne des décalages | Part avec au moins autant de cas |
|---|---:|---:|---:|
| ZL | 1 | 1,34 | 79,42 % |
| IT | 1 | 1,15 | 72,79 % |

Cette fois les lectures manquantes ne marquent aucun point, dans l’ordre réel comme dans les décalages. Le contraste ne franchit ni le seuil de 1 % ni la condition de stabilité par retrait de feuillet. La probabilité élevée ne démontre aucune absence de copie à faible fréquence. C’est le plafond précédent qui exclut la recette forte dans les éditions.

Avant d’examiner l’alignement, les [contrôles](resultats/calibration.json) ont détecté les copies implantées dans 500 simulations sur 500 pour chaque édition, avec ou sans petite erreur d’angle. Dans les trois séries de comparaison sans copie d’une couronne à l’autre, on compte 1, 1 et 5 détections sur 500 dans ZL, puis 2, 1 et 2 dans IT. Les simulations préservent les inventaires et les lacunes pour la redistribution initiale, puis modifient certaines inscriptions. Elles ne reproduisent pas le travail d’un scribe réel.

## Décision

Écarter cette règle forte dans les deux éditions sur les neuf panneaux. Laisser ouverte la question sur l’encre originale si les désaccords sont jugés bloquants. Aucune conclusion sur une technique de copie plus libre, sur la direction du geste ou sur les inscriptions ailleurs dans le volume. La règle ne distingue pas un récit oral d’un livre privé. [L’histoire du lecteur unique](LIVRE_ET_INTERPRETE.md) repose sur une autre catégorie de preuves.

Ne pas changer après coup la distance, l’angle ou la fréquence visée. Un examen paléographique indépendant des lectures litigieuses pourrait réduire l’incertitude. Il ne pourrait suffire à établir une mise en scène, une tromperie ou un déchiffrement.

[Données du contrôle](resultats/simulations.csv) · [Empreintes](RESULTATS.csv) · [Étude 156](../2026-12-15-formes-et-legendes/RAPPORT.md)
