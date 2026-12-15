# Quel corpus comparons-nous, et quelle ligne lisons-nous ?

[Sources et premières prédictions](SOURCE.md) · [Correction faite sur la figure](CORRECTION.md) · [Contrôles annoncés ensuite](EXTENSION.md)

**Mise à jour après reconstitution.** Le [fichier paginé publié par Sravana Reddy](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data/voy.b.paged.wds) résout l’écart de 49 caractères. Les 44 séparateurs supplémentaires et les cinq astérisques en plus au [groupe 10 de f103r.6](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data/voy.b.ann.wds#L922) suffisent. La chronologie ci-dessous distingue ce que l’on pouvait inférer avant de disposer des fichiers et ce que l’on peut [vérifier directement](RAPPORT.md).

## Deux fichiers qui ne racontent pas la même histoire

[Reddy et Knight, 2011, p. 79](https://aclanthology.org/W11-1511.pdf#page=2) indiquent `voynich.now`. L’[adresse citée, en HTTPS](https://www.voynich.net/reeds/gillogly/voynich.now) et la [copie du catalogue de René Zandbergen](https://voynich.nu/hist/rand/voynich_now.txt) donnent les mêmes 164 743 octets. Je trouve 27 des 43 faces nécessaires dans les lignes de ce fichier. L’[étude rétrospective de Zandbergen](https://voynich.nu/misc/misc_01.html) identifie les vingt faces de f75 à f84 et les vingt-trois de f103 à f116r. Le [catalogue, note 22](https://voynich.nu/transcr.html) associe le fichier Vnow aux articles. Nous ne disposons d’aucune empreinte fournie par Hauer et Kondrak attestant la version effectivement reçue.

La [transcription IT de Takeshi Takahashi](../../voynich_20261028/data/IT2a-n.txt), issue de [l’interlinéaire de Landini et Stolfi](https://www.ic.unicamp.br/~stolfi/EXPORT/00-EXPORT/98-12-28-interln16e6/), permet de reconstruire les indicateurs publiés en 2011. Compter **tous les groupes**, y compris les légendes, et considérer une interruption graphique comme une limite. Ainsi, les deux derniers groupes de la figure de f81v correspondent à [la ligne d’étiquette](../../voynich_20261028/data/IT2a-n.txt#L3174). Dans la [table Currier / EVA](https://voynich.nu/extra/sp_analysis.html), on privilégie le code le plus long. Pour les `c` isolés, on a d’abord mis un astérisque, puis `C` après lecture des trois différences. Cette correction est la seule introduite. Les `h` isolés, `x` et `?` non convertis deviennent des astérisques.

| Observation | Publication | Reconstitution | Usage dans l’enquête |
|---|---:|---:|---|
| Groupes imprimés de f81v qui coïncident dans l’ordre | 258 | 255 puis 258 | La figure sert à corriger la lecture |
| Pages de l’ensemble B étudié | 43 | 43 | Sélection connue |
| Groupes de ces pages | 17 597 | 17 597 | Vérifié avant conversion |
| Formes distinctes | 3 920 | 3 923 puis 3 920 | Vu en testant la correction |
| Signes différents, astérisque compris | 35 | 35 | Après conversion |
| Entropie des mots, bits | 9,666 | 9,665719 | Vérification après correction |
| Toutes les pages avec texte | 225 | 225 | Vérification après correction |
| Groupes sur ces pages | 37 919 | 37 919 | Vérification après correction |
| Formes sur ces pages | 8 114 | 8 114 | Vérification après correction |
| Caractères des 43 faces, article de 2016 | 95 465 | 95 416 avec un espace entre groupes | Écart de 49 résolu ensuite |

[Résultats par page](resultats/corrected_pages.csv) · [Avant correction](resultats/reconstruction.json) · [Après correction](resultats/corrected.json). L’entropie et le vocabulaire de l’ensemble sont des vérifications supplémentaires de la même hypothèse éditoriale, corrélées aux premiers comptes. À ce stade, les conventions concernant les caractères douteux, les espaces et les retours à la ligne ne sont pas entièrement identifiables. Remplacer tous les `iir` par deux signes donnerait arithmétiquement les 49 positions manquantes, mais supprimerait l’unique source du signe `U` présent dans [l’ordre imprimé en 2016, p. 83](https://aclanthology.org/Q16-1006.pdf#page=9). L’auteur de ce fichier ne peut être déduit des seuls comptes.

## Une différence décisive pour la première ligne

Le groupe 7 est `QOR92` dans [l’article de 2016, p. 84](https://aclanthology.org/Q16-1006.pdf#page=10) et dans `voynich.now`. L’[édition IT](../../voynich_20261028/data/IT2a-n.txt#L6) donne `cthres`, soit `QRC2`, **quatre** signes. Les neuf autres groupes coïncident. Aucune permutation des quatre signes, avec une lettre par signe, ne peut donner les **cinq** lettres de l’une ou l’autre des [deux lectures publiées](../2026-12-14-cle-hebraique/RAPPORT.md). Cette incompatibilité concerne le passage d’une édition à l’autre. Les auteurs avaient imprimé la forme longue.

Le début de f1r ainsi converti comporte 243 positions dans les 72 premiers groupes, dont deux astérisques. Il y a bien 241 signes renseignés. Le rang 47 ne contient qu’un astérisque. L’effacer ferait disparaître un groupe. Parmi les [96 départs assez longs](resultats/starts.csv) de f1r et des faces de plantes identifiées par le champ H, aucun ne donne exactement 241 positions si l’on garde les astérisques. Un texte continu pouvant franchir une limite de page n’a pas été recherché. On ne peut pas déterminer l’entrée exacte des cinq mots.

## Deux groupes et un seul trait douteux

Reprenons les [cinq sorties proposées](../2026-12-15-cinq-mots/RAPPORT.md). Sur les 72 premiers groupes de f1r convertis, avec une lettre distincte pour chaque signe distinct employé dans les indices, il n’y a **aucun placement** des cinq mots si l’astérisque est littéral ou si on évite les groupes douteux. En permettant une lettre inconnue à cet endroit, les 75 placements exigent tous que les deux mots de quatre lettres, rendus par « agriculteur » et « air », se répartissent entre le rang **35** (`Q*AR`) et le rang **42** (`SCAR`). Cette concentration est apparue après le calcul.

![Lignes 4 et 5 de f1r, Beinecke MS 408, Yale](https://collections.library.yale.edu/iiif/2/1006076/515,735,2012,245/full/0/default.jpg)

- Au [rang 35, f1r.4](https://collections.library.yale.edu/iiif/2/1006076/1370,697,379,195/full/0/default.jpg), le tracé pris entre une double hampe et une petite boucle est sur une zone verdâtre. Une courte oblique est visible avec un retour pâle. Le [rang 42, f1r.5](https://collections.library.yale.edu/iiif/2/1006076/722,757,361,191/full/0/default.jpg) présente à gauche du groupe un trait plus horizontal.
- Après avoir constaté l’importance du rang 35, j’ai remplacé la lacune par chacun des 36 codes possibles de la table et un symbole nouveau. Deux règles de dénombrement, par clés et par intersections, donnent le [même résultat](resultats/one_hole.csv). Seuls `C` (EVA `e`, ou `c` isolé dans notre convention) et `S` (EVA `ch`) laissent une solution. Les 50 placements avec `C` et les 75 avec `S` se chevauchent. Cela ne donne pas 125 emplacements différents.
- On peut le vérifier sans statistiques. Les deux mots clairs ont trois lettres en commun, א, י et ר. Les groupes `Q?AR` et `SCAR` ont déjà `A` et `R` en commun. `Q` est absent de `SCAR`. Pour un troisième signe commun, il reste `S` ou `C`. L’énumération des cinq mots montre que la paire est obligatoire dans ce cadre.
- [ZL, ligne 27](../../voynich_20261028/data/ZL3b-n.txt#L27) propose `cthiar`, donc `QIAR` si on sépare le groupe suivant. La virgule signale que cette limite est douteuse. [IT, ligne 9](../../voynich_20261028/data/IT2a-n.txt#L9) écrit `cth?ar`. Une seconde lecture par un autre agent sans les hypothèses de lettre ou de traduction relève surtout l’oblique, avec une jonction incertaine à gauche. Les choix de formes étaient proposés. Il s’agit d’une inspection IA, sans expertise humaine indépendante. Elle ne fournit aucune attestation positive de `C` ou de `S`.

La règle à trois signes communs dépend de l’injectivité. Des homophones changent le problème. Sur f1v on trouve 211 positions combinées et sur f2r 28, sans les 241 positions attendues. Ce ne sont pas des pages de remplacement proposées. Ces chiffres et les [contrôles sur de l’hébreu connu](../2026-12-15-cinq-mots/ETALON.md) montrent à quel point il est facile de trouver des placements. **Aucun lien entre une illustration et un mot hébreu ne résulte de ces données.**

[Comptages](resultats/clues.csv) · [Positions](resultats/clue_positions.csv) · [Clés locales des deux complétions](resultats/completions.csv)

## Vérifications complémentaires hors de la figure

Après la conversion, un autre agent a proposé des comparaisons tirées du même article. Je les ai refaites avec [un second calcul](other124.py). Dans le passage de six groupes de [f75r.38](../../voynich_20261028/data/IT2a-n.txt#L2563) cité [p. 82](https://aclanthology.org/W11-1511.pdf#page=5), la conversion coïncide six fois sur six et le fichier public cinq fois. Au premier groupe, la différence porte sur F ou P. Les 154 formes obtenues en combinant les bases et les affixes de la table 3 figurent toutes dans l’édition complète convertie, dont 143 dans le sous-ensemble B et 14 sur la page de l’illustration. La forme `OEFAU` qui emploie `U` se retrouve à [f114r.26](../../voynich_20261028/data/IT2a-n.txt#L5240).

Pour la [table 7, p. 84](https://aclanthology.org/W11-1511.pdf#page=7), calculer le cosinus des vecteurs de fréquences brutes des groupes par page et demander si la page la plus proche est contiguë dans la série considérée. [35/225](resultats/closest_all.csv) donnent les 15,6 % publiés. Pour les [43 faces](resultats/closest_B.csv), le résultat est **14/43, soit 32,6 %**, contre 38,8 % dans la table. Il n’y a aucun ex æquo. Aucune fraction entière sur 43 ne s’arrondit à 38,8 % à une décimale. Une autre sélection ou un autre dénominateur sont possibles.

Le [même diagnostic](resultats/additional_checks.json) relève 48 interruptions de dessin en prose P0, une sur une ligne de légendes et deux dans des lignes Pr. Compter seulement les 49 interruptions du premier cahier avec un espace supplémentaire, ou les 48 de prose avec un retour final, reproduirait le total de 2016. Ces deux conventions ont été imaginées après coup. **Toutes deux sont écartées par le fichier retrouvé.** L’égalité du total ne suffisait pas à choisir comment segmenter.
