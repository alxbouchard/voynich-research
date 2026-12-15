# 145 · Peut-on rétablir deux abréviations à partir des autres mots du livre ?

**Le test s’arrête sur le latin.** Le programme a rendu six décisions justes et sept abstentions sur treize graphies inédites. Il fallait au moins trente graphies de **chaque** marque. Ce contrôle ne nous autorise à choisir aucun développement pour le Voynich.

[Plan initial](PROTOCOLE.md) · [Décisions avant ouverture du corrigé](https://github.com/alxbouchard/voynich-research/commit/03ca9eb0a9a11e913cba476fd105f81724ee3dc0) · [Table du contrôle](resultats/latin_summary.csv) · [Seize détails de Yale](PHOTOS.md) · [Méthode et reproduction](METHODS.md)

## La question soulevée par le lien de Yale

L’[article de Yale](https://library.yale.edu/news/alumna-joins-long-search-unlock-enigmatic-15th-century-manuscript) présente le travail de Lisa Fagin Davis sur les mains du manuscrit. Après le [test du changement de main à f115r](../2026-12-15-main-et-encre/RAPPORT.md), je me suis intéressé à une autre proposition, exposée dans [sa communication de 2022, section 5.1](https://ceur-ws.org/Vol-3313/keynote2.pdf#page=7). Elle propose que les signes appelés `p` et `f` en EVA représentent `ke` et `te`. Elle exclut les formes traversées. Les lettres latines décrivent ici les tracés. Elles ne disent rien de leur prononciation.

On peut regarder soi-même trois inscriptions sur [la même photographie](https://collections.library.yale.edu/iiif/2/1006203/full/1900,/0/default.jpg).

- [f71v.10](https://collections.library.yale.edu/iiif/2/1006203/625,1610,282,348/full/0/default.jpg) commence par `opalar` selon les deux transcriptions.
- [f72r2.5](https://collections.library.yale.edu/iiif/2/1006203/5614,417,328,210/full/0/default.jpg) donne `okealar` chez Zandbergen–Landini et `okeolar` chez Takahashi. Seule la première lecture réalise le parallèle complet proposé.
- [f72r2.8](https://collections.library.yale.edu/iiif/2/1006203/4682,628,385,277/full/0/default.jpg) donne `okalar` dans les deux éditions. Remplacer `p` par le seul `k` a donc aussi un parallèle. Rien ne garantit que les dessins soient censés porter le même nom.

Pour départager les possibilités, j’ai proposé de cacher la marque et de garder le reste du groupe. On essaie les deux développements, puis on cherche chaque forme entière ailleurs dans l’écriture non abrégée. Une seule retrouvée autorise une annonce. Les deux ou aucune imposent le silence. Aucune de ces trois étiquettes ne sert à étalonner le calcul.

## Pourquoi un corpus de 267 633 lignes ne suffit pas ici

Le [corpus de Michael Schonhardt](https://zenodo.org/records/16735498) porte sur cinq manuscrits du décret de Burchard du XIe siècle. C’est une situation où l’on connaît les développements proposés par les éditeurs. Les lignes informatiques sont des fenêtres qui peuvent réutiliser les mêmes mots. Il y a [17 077 fenêtres sources distinctes](resultats/overlap.csv) après normalisation. Des 994 graphies courtes admissibles, 981 avaient déjà été vues dans les 16 000 premières lignes utilisées pour préparer l’expérience. Elles ont été exclues, même en cas de réapparition.

| Développements | Graphies nouvelles | Décisions correctes | Abstentions | Développements mécaniques confirmés par l’édition | Probabilité exacte sous permutation |
|---|---:|---:|---:|---:|---:|
| `per` ou `pro` | 4 et 2 | 1 | 5 | 4/4 et 0/2 | 2/3 |
| `us` ou `ur` | 4 et 3 | 5 | 2 | 4/4 et 3/3 | 2/35 |

Une abstention n’est pas une erreur de marque. Une annonce de marque et une lecture complète sont deux résultats distincts. En particulier, la règle mécanique appliquée à `ꝓroponimus` donne `proroponimus`, tandis que l’édition a `proponimus`. À `ꝓhiben` correspond `prohibenda`. Ce sont les [lignes sources 17 016 et 17 101](resultats/latin_keys.csv), hors en-tête. Le désaccord peut venir de la transcription, d’une autre abréviation, de l’alignement ou de l’édition. Sans examiner ces originaux, il serait imprudent d’en accuser les copistes.

Les [quatre témoins fabriqués](resultats/toys.csv) donnent les décisions prévues et restituent les ambiguïtés introduites. Les [1 000 permutations sans information](resultats/exact.csv) ne produisent aucune réussite à tous les seuils. Cela vérifie une procédure, sans lui conférer la capacité de reconnaître une convention historique dans ce corpus. Aucune des deux paires latines ne passe. Le classement des développements sur les mots du Voynich **n’a pas été exécuté**. L’hypothèse de Davis reste ouverte.

## Ce qui se vérifie directement dans le manuscrit

Le [relevé descriptif séparé](EXCEPTIONS.md) vérifie la rareté des séquences `pe` et `fe` discutée dans la communication. Sur les seules lignes de prose codées P0, la [recherche littérale](resultats/counts.csv) donne deux `pe` et aucun `fe` pour ZL 3b, cinq `pe` et quatre `fe` pour IT 2a. Le premier résultat retrouve les nombres cités par Davis. Le périmètre, la date et la convention de lecture peuvent différer des siens.

J’ai regardé **les dix lignes** signalées par au moins une des deux éditions. Une seule donne le même cas littéral dans les deux, [`peshol` à f103r.2](https://collections.library.yale.edu/iiif/2/1006254/925,206,577,195/full/0/default.jpg). Les alternatives entre crochets de ZL ajoutent deux lignes à examiner et portent aussi sur un cas déjà compté chez IT. Les [photographies avec les variantes](PHOTOS.md) montrent pourquoi une traverse, une séparation, un trait délavé ou un regroupement de courbes changent ce résultat. Deux fichiers ne valent pas deux observations indépendantes.

Enfin, [à f75v.1](https://collections.library.yale.edu/iiif/2/1006209/467,302,1216,221/full/0/default.jpg), les deux transcriptions donnent `qokedy.opchedy.qopdy` avant l’illustration. Davis signale précisément `qopdy` comme exception à la contrainte devant `d`. La proximité est réelle. Elle ne démontre pas que le premier et le dernier groupe doivent se lire de la même manière.

**Limite.** Un parallèle remarqué dans un livre peut suggérer une règle. Pour le transformer en indice de lecture, il faudrait notamment que cette règle sache choisir entre des concurrents sur des passages nouveaux. Ici, le contrôle historique est trop petit pour cela. Ni une traduction, ni une élimination de toutes les abréviations n’en découle.
