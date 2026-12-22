# Cinq habitudes de plume dans le Voynich

**Dans le dernier cahier, une étoile peut repérer un endroit sans que la ligne précédente s'arrête plus tôt.** Sur [111r](https://collections.library.yale.edu/iiif/2/1006266/full/full/0/default.jpg), onze étoiles jalonnent un bloc continu de trente lignes. On peut le vérifier sur la page sans attribuer de sens à un seul signe.

[Les cinq planches illustrées](Voynich-conventions-2026-12-22.pdf) · [Méthode, sources et limites en anglais](METHODS.md) · [Plan du contrôle](PLAN.md) · [Comptage par face](tables/inventory.csv) · [Résultats](tables/summary.json)

Complément de lecture des études [111](../2026-12-14-rouge-et-lune/INVENTAIRE.md), [112](../2026-12-14-deux-voix/RAPPORT.md) et [146](../2026-12-15-blanc-au-dessus/RAPPORT.md) et des rounds 7, 10, 11 et 12. Les quatre premières observations reprennent des résultats existants. La cinquième ajoute une vérification de la marge droite sur des pages déjà connues. Le terme « paragraphe » désigne ici une unité délimitée par les transcripteurs. Les lettres latines de la notation EVA sont des repères graphiques. Le point sépare deux groupes.

## Suivre la main sur la page

| Lieu | Observation | Limite |
|---|---|---|
| [104r, ligne 36](../2026-12-15-blanc-au-dessus/PHOTOS.md) | Le signe transcrit `p` mesure 72 pixels sous le texte du dessus dans `chopar`, puis 95 et 107 dans le blanc à droite, dans `qopchar` et `opam`. Sur 949 signes examinés, 20 des 21 pages contribuent dans le sens d'une hauteur plus grande du côté dégagé. | Le premier groupe est exclu. La [seule page de sens contraire](../2026-12-15-blanc-au-dessus/resultats/sensitivity_pages.csv) est 104r elle-même, sur 41 sites. Les mesures sont en grande partie automatiques et portent sur un seul cahier. |
| [11v, ligne 2](../../voynich_20261028/data/ZL3b-n.txt#L516) | Dans `dam<->ykchy.dain`, la tige est suivie de `y` puis de `k`. Après une seule interruption, les formes `k t p f` n'ouvrent jamais le premier groupe dans la sélection de 263 lignes. Elles apparaissent dans ce groupe 120 fois et ouvrent le deuxième 29 fois. | Le [round 10](https://github.com/alxbouchard/voynich-research/blob/9cb067af948cb8835283cc3afd39c28e16595219/research/2026-12-20-round-10/README.md) ne tranche pas la cause. [Deux exceptions en tête de paragraphe](https://github.com/alxbouchard/voynich-research/blob/7fa18728841cf8ddead9d4ec5b7415141f32400a/research/2026-12-20-round-11/README.md) sont visibles dans les transcriptions, à 28v.7 et 40r.8. |
| [116r, ligne 15](../../voynich_20261028/data/ZL3b-n.txt#L8454) | Sur la même ligne, `daiin.okeedy` puis `al.keedy`. Dans les [comparaisons du groupe B](https://github.com/alxbouchard/voynich-research/blob/e0b596208366d0ad22386a91a81322dad41a6d6b/research/2026-12-21-trois-formes/CONSTAT.txt), une même suite admissible apparaît sans `o` ni `qo` dans 2/243 cas après `n`, contre 93/221 après `l` en ZL. | Le rapprochement porte sur les formes. À [113r.32](../../voynich_20261028/data/ZL3b-n.txt#L8005), `okaiin` suit les deux finales. Les groupes pourraient avoir des sens différents. |
| [104r, lignes 36 à 38](../../voynich_20261028/data/ZL3b-n.txt#L6903-L6905) | La ligne 36 finit par `opam`, la suivante par `qotir`. Dans les deux cas le paragraphe continue. Sur [67 parties de page du groupe B](../2026-12-20-round-7/README.md), les finales `m` ou `g` se rencontrent dans 24,64 % des lignes suivies d'une autre dans le même paragraphe et 8,37 % des fins de paragraphe, après ajustement en ZL. | Ces finales restent minoritaires. Leur fonction de ponctuation n'est pas établie. Le [round 12](https://github.com/alxbouchard/voynich-research/blob/c34406d0187b6ff6fcb5579c7f17f365515ea35e/research/2026-12-21-round-12/README.md) n'a pas dégagé de règle générale sur le groupe suivant. |

Des copistes de textes connus adaptent la taille des lettres à l'espace disponible. Voir le [manuel TM 771, feuillets 33v et 34](https://www.textmanuscripts.com/blog/entry/03-22-margins-the-limit-of-the-text), copié dans le [nord de la France vers 1450–1500](https://www.textmanuscripts.com/medieval/confessional-antonino-pierozzi-61002). Ce rapprochement illustre un geste, sans situer l'origine du Voynich.

## La cinquième habitude, marquer sans aller à la ligne

[![111r, des étoiles à la hauteur des lignes 6, 8, 10 et 13. Seule la ligne 5 se termine nettement plus tôt dans le haut de ce détail.](https://collections.library.yale.edu/iiif/2/1006266/112,352,2256,592/1128,/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006266/full/full/0/default.jpg)

*Beinecke Rare Book & Manuscript Library, MS 408, f. 111r. Courtesy of the Yale University Library.* [Page complète](https://collections.library.yale.edu/catalog/2002046?child_oid=1006266) · [ZL 3b](../../voynich_20261028/data/ZL3b-n.txt#L7637-L7682) · [IT 2a](../../voynich_20261028/data/IT2a-n.txt#L4916-L4947)

Suivre la ligne 5. Elle s'arrête à l'abscisse 1 403 sur la photographie. À gauche, l'étoile suivante accompagne la ligne 6. Elle ouvre un paragraphe dans les deux éditions. Devant les étoiles des lignes 10 et 13, la ligne précédente va beaucoup plus loin, jusqu'à 2 218 et 2 173 pixels. Les lignes 6 à 35 forment un seul bloc. Les dix étoiles à l'intérieur du bloc tombent sur les lignes 8, 10, 13, 17, 20, 23, 26, 29, 32 et 34. Pour les lignes 8 et 34, on écarte la mesure de fin de ligne précédente, trop incertaine.

**Le contre-exemple est sur la même page.** Avant l'ouverture étoilée de la ligne 51, la ligne 50 va jusqu'à 2 292 pixels. On trouve aussi le cas inverse sur [116r](https://collections.library.yale.edu/iiif/2/1006276/80,1440,800,704/full/0/default.jpg). Un grand signe commence la ligne 31 après un blanc, sans étoile dans la marge.

### Ce qu'on a compté

Sur 23 faces du dernier cahier, les [lectures visuelles](../2026-12-14-rouge-et-lune/INVENTAIRE.md) donnent 323 grandes étoiles et une petite compagne. La comparaison porte sur les 323 [rattachements](../2026-12-14-deux-voix/resultats/02-liens/stars.csv) déjà publiés. On ne connaît pas l'ordre d'exécution du texte et des étoiles.

| Début de paragraphe explicite à la ligne associée | Les 323 grandes étoiles | Centre le plus proche de la ligne associée |
|---|---:|---:|
| Les deux transcriptions | 262 | 195 |
| Aucune des deux | 50 | 36 |
| ZL seulement ou IT seulement | 11 (7 et 4) | 6 (5 et 1) |
| Total | 323 | 237 |

Les 262 accords sur une ouverture étoilée ne sont pas les [261 paragraphes aux limites et lignes identiques](../2026-11-18-paires-ingredients/notices/NOTE.md) d'un travail antérieur. Sur les 278 débuts communs, 16 n'ont pas d'étoile rattachée. Parmi les 50 étoiles intérieures, 31 se concentrent sur la feuille double T6, soit les deux faces de 108 et de 111. Le [catalogue de René Zandbergen](https://voynich.nu/q20/index.html) signalait déjà la longueur particulière du deuxième paragraphe de 111r.

Le [dépôt d2kx](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/README.md#L32) donne 269 et 54. Ce décompte se retrouve avec ZL seul. En IT, les nombres passent à 266 et 57. Qualifier les deux catégories de recettes et d'étapes exigerait un indice de contenu indépendant. Le rapprochement porte sur le chiffre publié à la révision citée. Aucun programme de ce tiers n'a été exécuté.

### Que reste-t-il de la différence sur la photographie ?

Pour chaque étoile intérieure, on regarde la ligne précédente. L'encre s'arrête-t-elle aussi tôt qu'avant une ouverture de paragraphe étoilée, ou aussi loin que dans du texte suivi ? On peut mesurer ce point dans 40 cas sur 15 faces. Quatre fins de ligne sont de lecture incertaine et six autres manquent de repères fiables.

| Pourcentage de comparaisons où la première situation laisse davantage de blanc à droite | Ensemble | T6 | Autres feuilles |
|---|---:|---:|---:|
| Avant une ouverture étoilée contre du texte suivi, contrôle | 97,50 % | 88,57 % | 99,29 % |
| Avant une ouverture étoilée contre une étoile intérieure | 93,36 % | 88,75 % | 94,29 % |
| Avant une étoile intérieure contre du texte suivi | 56,39 % | 46,20 % | 58,43 % |

Chaque comparaison se fait à l'intérieur d'une même face. Les faces puis les feuilles doubles reçoivent le même poids à chaque niveau. Les égalités valent une demi-comparaison. Le deuxième contraste va dans le même sens sur les 15 faces. Le troisième varie beaucoup, en particulier sur les faces avec une seule étoile intérieure. Pour les 23 cas encore comparables sur les 13 faces du [contrôle d'alignement](tables/nearest.csv), les deux derniers taux passent à 92,28 % et 51,60 %.

**La marge et le blanc en fin de ligne donnent deux repères qui peuvent se dissocier.** Un lecteur pourrait suivre une suite de points à l'intérieur du texte sans que le copiste sacrifie une demi-ligne à chaque fois. Une décoration régulière ou des marques ajoutées après la copie restent compatibles avec ces observations. Les transcripteurs voient les blancs, qui ont pu guider leur découpage. Le contrôle est interne. Les taux ne mesurent ni la probabilité d'un sens ni celle d'une intention.

Un exemple historique aide à imaginer l'usage. Dans deux copies de la même liste de Tinctoris, des marques distinguent les éléments. Sur le manuscrit de Valence 835, f. 3r, la liste tient dans le texte courant. Sur celui de Bologne 2573, f. 4r, chaque élément occupe sa ligne. [Christian Goursaud décrit les deux mises en page, p. 26 du PDF](https://www.open-access.bcu.ac.uk/10223/1/The%20Production%20and%20History%20of%20Valencia%20835%202.5.pdf#page=26). Cette analogie ne prouve aucun lien entre ces livres et le Voynich.

### Vérifier

Depuis ce dossier, avec Python 3.9 ou plus récent et sa bibliothèque standard, les deux commandes suffisent pour recalculer les marges à partir du registre du dépôt puis contrôler les tableaux archivés par un second calcul.

```sh
python3 -B recount.py
python3 -B verify.py
```

[Chaque ligne et motif d'exclusion](tables/lines.csv) · [Scores par face](tables/main.csv) · [Sources et recalcul depuis la carte](METHODS.md) · [Plan antérieur aux mesures de largeur](PLAN.md) · [Notice d'attribution](../../NOTICE.md)

Le projet a réutilisé ses propres relevés, avec assistance de Codex. Aucune transcription ni photographie complète n'est jointe à ce complément. Les illustrations et les mesures ont été vérifiées en interne. Les interprétations et les anciennes lectures n'ont pas reçu de validation humaine indépendante.
