# 124 · Les 49 caractères retrouvés et le mot qui change de longueur

**Nous avons retrouvé un fichier qui permet de refaire la comparaison des langues sur les 43 pages annoncées.** Il contient exactement 95 465 octets. La même source diffère sur la première ligne que les auteurs ont tenté de lire en hébreu. Cette distinction change ce que l’on peut vérifier.

## Où se cachaient les 49 caractères ?

[Reddy et Knight, 2011](https://aclanthology.org/W11-1511.pdf#page=2) renvoient à un texte qui, dans sa version publique actuelle, ne couvre que 27 des 43 faces concernées. [Hauer et Kondrak, 2016, p. 82](https://aclanthology.org/Q16-1006.pdf#page=8) disent avoir reçu directement leur corpus. Une première reconstruction à partir de Takahashi donnait 95 416 caractères en comptant un espace entre les groupes. Nous l’avons [conservée avant de comparer les fichiers](https://github.com/alxbouchard/voynich-research/commit/a98c94b0fccb1f62b76cd43e123639e5eae9453a).

Un second agent a retrouvé les [données de Sravana Reddy](https://github.com/sravanareddy/deciphervoynich/tree/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data). Son [programme](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/basic_stats.py#L64) désigne [le fichier paginé B](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data/voy.b.paged.wds). J’ai vérifié directement les octets des quatre fichiers, leurs 225 et 43 faces, les 1 999 lignes renseignées du sous-ensemble et tous leurs groupes.

| Ce qui est compté | Reconstruction | Fichier publié | Différence |
|---|---:|---:|---:|
| Signes et positions marquées comme illisibles | 77 820 | 77 825 | +5 |
| Espaces | 17 596 | 17 597 | +1 |
| Fins de ligne | 0 | 43 | +43 |
| Ensemble | 95 416 | 95 465 | +49 |

[![Détail de f103r, lignes 3 à 8, Yale, Beinecke MS 408](https://collections.library.yale.edu/iiif/2/1006254/1140,326,1250,318/full/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006254/full/850,/0/default.jpg)

**f103r.6, groupe 10** · Vers le centre de ce détail, juste après `qotedy`, on distingue le début du groupe puis la grande tache brune. [IT, ligne 4345](../../voynich_20261028/data/IT2a-n.txt#L4345) donne `qot???`, soit `4OP***` après conversion. [Reddy, ligne 922](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data/voy.b.ann.wds#L922) donne `4OP********`. Ce sont **cinq marques d’incertitude supplémentaires**. Le scan ne permet pas d’en déduire cinq lettres de plus.

## Ce qui coïncide, ce qui change

- **17 596 groupes sur 17 597** se correspondent par forme et par page, en tenant compte des répétitions. Sept autres faces changent l’ordre. Si l’on compare directement les positions une à une, on trouve 1 413 différences. Six de ces faces conservent intégralement les enregistrements de deux groupes ou plus dans le même ordre. Sur la septième, [f75v.10 et .11](../../voynich_20261028/data/IT2a-n.txt#L2589-L2590) correspondent à [un seul enregistrement](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data/voy.b.ann.wds#L63). Les trois lignes [57 à 59](../../voynich_20261028/data/IT2a-n.txt#L2636-L2638) passent [après les onze suivantes](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data/voy.b.ann.wds#L106-L122). L’ordre devient important pour une étude des voisins.
- Sur le **manuscrit entier**, par page et sans exiger l’ordre, [huit groupes sur 37 919](resultats/long_gaps.csv) diffèrent. Ramener à trois chaque suite de plus de trois astérisques suffit à faire coïncider les effectifs de toutes les formes sur toutes les faces. Ce contrôle a été choisi après lecture des différences. Il ne résout aucune lacune.
- On retrouve les 3 920 formes, l’entropie de 9,666 bits par groupe et **3 726 groupes sur les dix premières pages** de B, avec les extrêmes de 292 et 556 indiqués [en 2016](https://aclanthology.org/Q16-1006.pdf#page=10). Le fichier est un candidat documenté particulièrement précis. Nous n’avons pas l’empreinte de la copie privée employée pour chaque expérience.
- La statistique des [pages voisines de 2011](https://aclanthology.org/W11-1511.pdf#page=7) reste à expliquer. Avec les fichiers publiés, [35/225](resultats/author_closest_all.csv) et [14/43](resultats/author_closest_B.csv) ont comme page la plus proche une voisine immédiate. On reproduit 15,6 % sur l’ensemble. Pour le sous-ensemble, 32,6 % diffère des 38,8 % imprimés. Aucun ex æquo ni choix de l’ordre des mots dans une page ne résout cet écart.

## Pourquoi il n’y a toujours pas de lecture hébraïque vérifiée

Sur [f1r, premier enregistrement](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data/voy.ann.wds#L1-L5), le septième groupe devient `QRC2`, **quatre** signes. Le texte imprimé en 2016 donne `QOR92`, **cinq** signes, comme le [fichier public plus ancien](https://www.voynich.net/reeds/gillogly/voynich.now). Avec une lettre par signe même permutée, une lecture de cinq lettres ne se transporte pas sur la forme courte. On ne peut présumer que la ligne, l’essai sur cinq mots et l’identification de langue ont tous utilisé une édition unique.

Dans les 225 pages de Reddy, **aucun des 188 débuts d’au moins 72 groupes** ne donne les 241 positions annoncées pour les 72 premiers mots de la partie botanique, astérisques conservés. Sur f1r, en les ôtant, on obtient 241 signes et on perd un mot entier. Sur [l’autre édition, étude 121](../2026-12-15-cinq-mots/RAPPORT.md), il y avait aussi un choix éditorial à faire.

En gardant les 72 groupes de Reddy, les [cinq indices hébreux](DOSSIER.md) n’ont **aucun placement** sous une même substitution injective locale sur les groupes lisibles. En admettant l’inconnu au rang 35, les 75 possibilités obligent deux mots à occuper les rangs 35 et 42 dans un ordre ou l’autre. Le tracé de [f1r, ligne 4](https://collections.library.yale.edu/iiif/2/1006076/1370,697,379,195/full/0/default.jpg) ne confirme aucune des deux formes requises. Une substitution avec homophones lève cette obligation. Cette incompatibilité demeure propre au modèle et à la transcription indiqués.

**Ce que nous avons établi est vérifiable sans attribuer de sens à un seul signe.** La mesure de proximité entre langues peut à présent être examinée avec une source précisément identifiée. La phrase hébraïque exigerait, en plus, une clé qui fonctionne ailleurs et une explication documentée de la version à lire.

[Enquête et photos](DOSSIER.md) · [Données par page](resultats/author_comparison.csv) · [Totaux](resultats/author_checks.json) · [Sources et empreintes](resultats/author_sources.csv) · [Reproduction](METHODS.md)
