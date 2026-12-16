# Contribuer · Contributing

[Reprise scientifique](docs/REPRISE.md) · [Guide for AI agents](AGENTS.md) · [Sources](sources/README.md) · [Crédits](NOTICE.md) · [Propositions en cours](https://github.com/alxbouchard/voynich-research/pulls)

Contributions in English or French are welcome. Start with the [agent guide](AGENTS.md) and the closest earlier report. A verified missing file, a failed replication or a documented correction is useful by itself. Review open issues and pull requests to avoid duplicate work. No need to run a historical solver or download the entire Drive to submit a correction.

## Choisir une contribution

| Apport | Point d’entrée | Preuve utile |
|---|---|---|
| Pièce manquante, source modifiée | [Signaler une source](https://github.com/alxbouchard/voynich-research/issues/new?template=missing-source.md) · [registre](sources/recovery.csv) | Chemin, révision, version, crédit, licence, empreinte attendue et obtenue. |
| Correction ou réplication | [Historique](docs/JOURNAL.md) · [guide de reproduction](docs/REPRODUCTION.md) | Commande exacte, données, environnement, sortie obtenue, écart et effet sur la conclusion. |
| Nouvelle observation d’image | [Coordonnées](sources/regions.csv) · [exemple f82v](docs/REPRISE.md) | Folio physique, panneau, identifiant Yale ou Lazarus, fichier et empreinte, dimensions, orientation, rectangle et variantes des transcriptions brutes. |
| Expérience discriminante | [Proposer un test](https://github.com/alxbouchard/voynich-research/issues/new?template=discriminating-test.md) · [critères de reprise](docs/PISTES.md) | Prédiction nouvelle, concurrent sérieux, contrôle positif, témoins réalistes et validation encore possible. |

Une question simple peut aller dans une [issue](https://github.com/alxbouchard/voynich-research/issues). Pour livrer des modifications, partir de la branche principale actualisée, créer une branche dédiée dans sa copie puis ouvrir une pull request vers `main`. Utiliser un fork si nécessaire. Une issue préalable est facultative. Les modèles sont aussi disponibles [pour une source](.github/ISSUE_TEMPLATE/missing-source.md), [pour un test](.github/ISSUE_TEMPLATE/discriminating-test.md) et [pour une PR](.github/PULL_REQUEST_TEMPLATE.md).

<a id="verifier-une-copie"></a>

## Vérifier une ancienne copie

La [liste des pièces recherchées](sources/missing.csv) regroupe les répétitions du [registre](sources/recovery.csv) par chemin et empreinte. Elle classe chaque pièce par étude ou phase et cite le rapport correspondant. Exemple utile, [le catalogue de régions de P26](docs/PIECES_REFERENCES.md#piece-d0f992cefc94b1). Pour [P25](voynich_phase25/RAPPORT.md), le guide de lecture humaine décrit un paquet historique dont les cartes ne sont plus présentes dans ce dépôt. Ne pas transmettre les résultats à un lecteur censé annoter à l’aveugle.

Depuis la racine, chercher la référence puis remplacer le dernier argument de la seconde commande par un fichier que vous avez le droit de vérifier.

```sh
python3 -B tools/recovery.py find atlas_regions.json
python3 -B tools/recovery.py identify ../copie/atlas_regions.json
```

L’outil lit un seul fichier ordinaire, sans l’exécuter, l’extraire, le recopier ou le transmettre. Le nom peut avoir changé. Comparer les octets après extraction si l’empreinte recherchée concerne un membre d’une archive. Pour vérifier la commande sur un exemple fourni, utiliser `python3 -B tools/recovery.py identify voynich_phase24/sources/austen_1342.txt`.

- `matched: true` indique une correspondance SHA-256. `has_route: false` signale une pièce qui manque encore dans le registre. Vérifier la provenance et la licence avant de [signaler la source](https://github.com/alxbouchard/voynich-research/issues/new?template=missing-source.md).
- `private_log: true` signale un journal à garder privé. Décrire le résultat sans joindre le fichier. Vérifier la confidentialité des autres fichiers aussi.
- `matched: false` signifie que le contenu n’a aucune empreinte exacte dans ce registre. Une autre édition peut rester utile si elle est documentée séparément. Le programme renvoie 0 pour une correspondance, 1 si elle est absente et 2 en cas d’erreur.

**For contributors.** Run `python3 -B tools/recovery.py identify FILE` locally before sharing anything. This checks one regular file against the historical ledger. Only matches return public reference metadata. A missing route is a useful lead. Keep logs private and check permissions before providing any other material. A matching digest does not establish authorship or the validity of an experiment.

## Avant tout nouveau calcul scientifique

1. Quel résultat observable ferait abandonner l’hypothèse ?
2. Quel autre résultat la ferait préférer à sa meilleure concurrente ?
3. Le jeu disponible permet-il les deux résultats, avec un contrôle positif qui doit réussir et des témoins négatifs difficiles ?

Si le troisième point échoue, consigner la pièce ou la donnée nécessaire et s’arrêter. Une hypothèse déjà éliminée mérite une nouvelle expérience seulement si un fait nouveau change sa prédiction ou rend la décision réellement possible.

Déposer le protocole avant de regarder les résultats. Un commit daté permet de retrouver la version choisie. Indiquer ce qui a déjà été vu. Fixer unité d’indépendance, exclusions, taille, seuils, égalités, multiplicité, coût, graines et critères d’abstention. Pour les illustrations, séparer annotation aveugle, association au texte, arbitrage et test. Contrôler section, main, support et mise en page. Pour une clé, décrire la lecture précise qu’elle prédit sur un passage à part et comment la contrôler.

Si le témoin positif échoue, arrêter l’inférence sur le manuscrit. Conserver les échecs et nommer les diagnostics ajoutés après observation. Ne jamais présenter une page déjà ouverte comme une nouvelle réserve, ou plusieurs transcriptions dérivées comme plusieurs validations indépendantes.

## Organisation et traçabilité

- Pour une correction, citer le fichier, la ligne et la révision exacte. Préserver les originaux figés et ajouter un erratum daté dans [le journal](docs/JOURNAL.md) et à l’entrée concernée. Vérifier si le bilan change.
- Pour une étude, préférer `research/AAAA-MM-JJ-sujet/` avec une question et un verdict en français, une méthode technique accessible en anglais, la liste des sources, le protocole daté, le code, les commandes et les sorties minimales qui permettent un contrôle indépendant. Déclarer les transferts de code et les outils IA utilisés. Distinguer lecture, recomptage, exécution du code original et reproduction indépendante.
- Indiquer les conditions de réutilisation et la provenance de chaque apport. Un accès public n’autorise pas automatiquement la redistribution. Pour les pièces lourdes ou restreintes, fournir le lien légitime et le condensat. Ne joindre ni chemins privés, ni identifiants de connexion, ni jetons, ni copies privées de sessions. Conserver les mentions requises pour chaque image.
- Utiliser un nouvel identifiant `S` après le dernier numéro libre au moment de l’intégration. Ne pas renuméroter les entrées historiques. Dans [DECOUVERTES.md](DECOUVERTES.md), ajouter une ligne suivant le modèle des études thématiques avec le numéro, le titre, le lien et un résultat borné. Les études 158 à 160 illustrent un rapport commun. Pour une phase, mettre à jour ensemble [PHASES](docs/PHASES.md) et [BILAN](docs/BILAN.md). Une simple notice n’a pas besoin d’un numéro scientifique.
- Les fichiers `sources/research.json`, `documents.csv`, `links.csv`, `commands.csv`, `references.csv`, `yale.csv`, `regions.csv`, `recovery.csv`, `missing.csv` et `acquisition.json` sont générés. Les autres inventaires sont des entrées à documenter. Les copies de `regions.csv`, `REGIONS.md`, `DERIVATIVES.md`, `PANELS.md` et `EDITION.md` dans les ZIP sont figées. Versionner séparément toute extension. Les archives des phases 18 à 22 sont comparées octet par octet.

Si une commande manque, chercher `python3 -B tools/guide.py sources S7 --json` en remplaçant `S7` par l’identifiant concerné. Vérifier le contexte et le dossier de lancement dans le rapport. Le repérage est statique. Conserver la distinction entre un script retrouvé avec son ancienne empreinte, une copie candidate et une nouvelle implémentation. Ne jamais prendre le même nom de fichier ailleurs comme preuve d’identité.

Le [dossier de lecture](sources/reading_kit.json) est une copie datée. Une nouvelle contribution ne doit pas écraser cette archive. Pour préparer une édition, utiliser `tools/reading_kit.py` sur une révision déjà publiée, examiner les fichiers inclus et attribuer un nouveau nom. Comparer le contenu avec `--verify`. N’inclure ni correspondance privée, ni données sans autorisation, ni exécutables.

## Check and submit

From a clean checkout with Python 3.9 or later, record the base revision and run the offline checks.

```sh
git rev-parse HEAD
git status --short
python3 -B tools/check_handoff.py
```

For changes to indexed content, stage the intended new research files by path first. The tools use the Git index for file discovery and read current working-tree bytes. Regenerate only when the records change. Review every added path, URL and digest before staging the generated files. Do not regenerate inventories simply to silence an unexpected failure.

```sh
python3 -B tools/catalogue.py build
python3 -B tools/recovery.py build
git diff --stat
python3 -B tools/check_handoff.py
git diff --cached --check
```

Include the exact commands and any unrun checks in the PR. Where the experiment needs external inputs, give a small example that can be checked without restricted files. Explain what would overturn the result and which data remain genuinely unseen. A checksum confirms the copy. A replication must also establish what code ran, what it measured and whether it reproduced the claim.
