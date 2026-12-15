# 138 · Les plantes sont-elles inventées ?

**Nous ne savons pas quelle part d'invention entre dans ces images.** Il y a au moins une raison concrète de se méfier du diagnostic « impossible dans la nature ». À [f9v](https://collections.library.yale.edu/iiif/2/1006093/full/950,/0/default.jpg), on voit des fleurs à cinq pétales et deux formes de verdure. Or la [pensée sauvage](https://abiris.snv.jussieu.fr/herbier/Pensee_sauvage.html) possède à la base des feuilles deux appendices très découpés, les stipules. Ils peuvent [ressembler eux-mêmes à des feuilles](https://plants.ces.ncsu.edu/plants/viola-tricolor/). Il n'est pas nécessaire de greffer deux espèces pour obtenir cet aspect. Le [rapprochement ancien avec une pensée](https://www.voynich.nu/q02/index.html) est plausible. Les fleurs semblent retournées et la disposition des feuilles reste à expliquer. Aucune espèce n'est établie ici.

Un dessinateur peut aussi mêler observation et légende. Dans un [exemple du XIIIe siècle décrit par Wellcome](https://wellcomecollection.org/works/z4gfpapq), la mandragore prend la forme d'un être humain auquel on a attaché un chien. C'est un exemple extérieur au Voynich. La [comparaison de plusieurs autres dessins de mandragores](https://pmc.ncbi.nlm.nih.gov/articles/PMC2685323/) montre la diversité des représentations d'un même sujet.

## Une prédiction avant de réunir les images

Si le dessinateur choisit séparément ses feuilles et ses fleurs dans deux stocks de motifs, le milieu ne devrait pas renseigner sur le sommet, à conditions comparables. Certaines plantes réelles, dont de nombreuses [Apiacées](https://powo.science.kew.org/taxon/urn%3Alsid%3Aipni.org%3Anames%3A30000180-2/general-information), réunissent des feuilles très divisées et des bouquets en ombrelle. Laissons donc deux lecteurs voir la bande médiane du dessin et deux autres le haut. Ce sont des agents IA distincts utilisant le même modèle. Ils ne représentent pas quatre expertises botaniques.

Nous leur demandons de reconnaître deux géométries. Il faut des divisions secondaires visibles dans les feuilles, et au moins trois rayons issus d'un même petit foyer portant chacun une terminaison distincte. Un pétale n'est pas une fleur entière. Pour chaque zone, on exige deux réponses nettes concordantes. L'absence de détail lisible, l'hésitation ou le désaccord entraînent une abstention. [Protocole](PROTOCOLE.md) · [Cartes et lectures](METHODS.md)

## Là où le test fonctionne

Sur le sujet 142 de Purdue, les deux manuscrits ci-dessous portent le même nom grec dans le catalogue. Les feuilles se divisent plusieurs fois et les traits des bouquets convergent. Observer les trois groupes de petites boules à la cime. [Vienne, 144r](https://tulip.hort.purdue.edu/herbalimages/data/images/jac_144r.jpg) · [Naples, 40, droite](https://tulip.hort.purdue.edu/herbalimages/data/images/nap_40r.jpg)

| Feuilles de Vienne comparées au sommet de… | Couples lisibles sur 96 | Éventail si divisions secondaires | Éventail sinon | Écart | p unilatéral |
|---|---:|---:|---:|---:|---:|
| Vienne | 64 | 10/17 | 10/47 | +37,5 points | 0,0061 |
| Une autre copie | 58 | 7/14 | 10/44 | +27,3 points | 0,0559 |

Les [deux seuils prévus](resultats/contrastes.csv) sont franchis, avec une exigence plus souple pour la deuxième comparaison (0,10). Dans cette dernière, deux combinaisons de lecteurs sur quatre manquent ce seuil individuellement. Au [retrait de chaque sujet](resultats/retraits.csv) la direction se maintient. Les œuvres sont apparentées et on a volontairement inclus beaucoup d'Apiacées. Le classement de Purdue est [fortement lié aux deux traits](resultats/famille.csv). Une association dans cet échantillon ne donne donc aucune fréquence naturelle à exiger du Voynich. La simulation du calcul retrouve 500 écarts sur 500 quand on impose 60 points de différence, avec 7 alertes sur 500 sous indépendance conditionnelle.

## Là où il faut suspendre le jugement

Sur les 120 [vues botaniques de Yale](resultats/yale.csv), après masquage de 8 269 boîtes de mots, **deux** dessins ont obtenu deux votes pour des feuilles subdivisées, 98 deux votes pour la classe plus simple et 20 aucun verdict. Au sommet il y a 11 éventails, 65 autres terminaisons et 44 abstentions. Les votes ont précédé le rapprochement des deux régions.

- [f41v](https://collections.library.yale.edu/iiif/2/1006155/full/980,/0/default.jpg) est dans les 62 faces retenues d'avance, une par feuillet. Les feuilles ont des lobes eux-mêmes lobés. Le haut semble déployer un grand éventail bleu. Sur l'image entière, plusieurs fils très fins disparaissent derrière le vert avant que leur point de départ soit clair. Les deux lecteurs du sommet ont répondu « incertain ». Il serait tentant de transformer ce cas en réussite. Sa cotation reste inchangée.
- [f36r](https://collections.library.yale.edu/iiif/2/1006144/full/980,/0/default.jpg) est sur le revers de la face tirée pour ce feuillet. C'est l'unique association lisible des deux régions avec une feuille subdivisée sur les 120 faces. Les deux votes du haut classent le sommet hors éventail.
- À [f87v](https://collections.library.yale.edu/iiif/2/1043429/full/980,/0/default.jpg), les deux lecteurs du haut cochent l'éventail. L'un des deux autres hésite devant les feuilles. À f9v les votes donnent deux fois le dessin de feuille plus simple et deux fois une autre terminaison. Le critère ne porte pas sur la présence de stipules.

Sur les **62 faces** principales, 30 ont les deux régions cotées, toutes dans la même classe de feuille. Il n'y a donc **aucune comparaison possible** à main et variété constantes. Le 1 par défaut dans la colonne de probabilité provient d'une distribution vide de contrastes. Regrouper les deux côtés des feuillets laisse un seul cas informatif de feuilles subdivisées, pour cinq exigés au minimum. [Tous les votes](resultats/yale_lectures.csv) · [Groupes et lacunes](resultats/yale_strates.csv) · [Calculs détaillés](resultats/yale_contrastes.csv)

Le cadrage peut cacher une feuille, et une plume peut rendre par deux traits ce qu'un autre dessinateur détaille en vingt. Le résultat porte sur la rareté d'une forme jugée lisible selon la règle fixée. **Il ne démontre ni l'assemblage arbitraire des organes, ni la fidélité botanique.** Une plante fictive cohérente et une plante réelle stylisée pourraient toutes deux recevoir un nom. Pour cette question distincte, voir [le test sur les légendes](../2026-12-15-concept-et-rangee/RAPPORT.md).
