# Reproduire le contrôle de visibilité

## Vérification hors ligne

Depuis la racine du dépôt ou du dossier extrait, utiliser Python 3.9 ou ultérieur. Le calcul a été vérifié avec Python 3.13.12. Il utilise uniquement la bibliothèque standard, sans téléchargement. Le premier contrôle lit les empreintes du dossier et les cinq tables historiques, refait les huit fichiers de résultats dans un répertoire temporaire, compare les deux décomptes et lance les tests.

```sh
cd research/2026-12-28-round-22
python3 -E -B -s verify.py
```

Résultat attendu pour la décision numérique.

```text
Two computations agree on 515 images, 132 pairs, 66 page blocks and the visibility decision.
Eight outputs reproduced byte for byte.
stop_before_matching | 81 pairs | 40 per arm at most
```

Le calcul a aussi été testé avec l’option Python `-S` pour désactiver le chargement de bibliothèques installées. Le programme indique les contrôles d’images omis lorsque les originaux ne sont pas fournis. Les 14 tests couvrent les seuils, les entrées invalides, les 5 460 petits cas de répartition en blocs, le calcul de l’accord, les échantillons et les cas où plusieurs dessins concernent le même sujet. L’option `--check` des trois scripts de résultats conserve les fichiers publiés. Commandes de détail depuis ce même dossier.

```sh
shasum -a 256 -c SHA256SUMS
python3 -E -B -s screen.py --check
python3 -I -B audit22.py .. --votes data/votes_A.txt data/votes_B.txt
python3 -E -B -s compare.py
python3 -E -B -s edges.py --check
python3 -E -B -s breakdown.py --check
python3 -E -B -s -m unittest -q test_screen test_frames
```

Le contre-calcul [audit22.py](audit22.py) est autonome. Il a sa propre lecture des sources, son propre décodage des bulletins et son propre calcul de la capacité des groupes par ensembles de sommes possibles. [compare.py](compare.py) vérifie les valeurs élémentaires. Ces calculs partagent les bulletins. Une erreur de lecture visuelle commune peut subsister.

## Entrées exactes

La base est la [révision 718162a](https://github.com/alxbouchard/voynich-research/tree/718162ac949b85c81b750e18c725ccce730adf2b). [corpus.py](corpus.py) et [audit22.py](audit22.py) vérifient séparément les sommes des cinq fichiers. Conserver les sous-dossiers et les fins de ligne d’origine.

| Source | Usage |
| --- | --- |
| [Catalogue local de l’étude 90](../2026-12-14-manuscrits-apparentes/catalogues/external.csv) | Filtrer les livres `jac` et `nap`, les dessins disponibles et les clés non vides. |
| [Empreintes et dimensions](../2026-12-14-manuscrits-apparentes/catalogues/hash-external.csv) | Vérifier la version des JPEG pour chaque identifiant. |
| [Séquences pilotes](../2026-12-14-manuscrits-apparentes/resultats-complets/pilot.csv) et [séquences réservées](../2026-12-14-manuscrits-apparentes/resultats-complets/reserved.csv) | Exclure les sujets ciblés par l’étude 90. |
| [Sujets de l’étude 138](../2026-12-15-feuilles-et-ombelles/resultats/sujets.csv) | Compléter les exclusions directes puis exclure les pages de Naples touchées. |

Les listes des études 90 et 138 ont respectivement 92 et 96 sujets, soit 164 identifiants distincts. Seuls 148 sont communs aux deux herbiers locaux. La règle d’exclusion par page tient aussi compte des sujets présents à Naples sans équivalent à Vienne.

## Retrouver un dessin et ses avis

- Les [images](results/images.csv) portent chacune une adresse chez Purdue, une empreinte, des dimensions et les positions dans les deux [ordres de lecture](data/grids.csv). Les positions des deux lecteurs commencent à 1. Les numéros de planche sont suivis de 20 votes, 15 sur la dernière. Le sujet sert à relier les livres, le champ `item` à relier les fichiers. Le numéro d’image de Naples vient du catalogue utilisé.
- [A](data/votes_A.txt) et [B](data/votes_B.txt) ont noté un pourcentage positif de 5 à 95 par pas de 5 pour un dessin accepté. Il repère la base de la plante depuis le haut. F indique une feuille insuffisante, R une racine insuffisante, D les deux, S une séparation impraticable et U le doute. [Notes A](data/notes_A.txt) et [notes B](data/notes_B.txt) documentent une sélection de cas. Seuls les codes entrent dans le calcul.
- [Paires](results/pairs.csv) donne les quatre votes et trois décisions selon le lecteur retenu. `both_pair` exige l’accord positif sur les deux dessins. Dans [pages](results/pages.csv), chaque rangée représente une page de Naples, y compris les pages sans paire retenue. Le tirage descriptif reproduit 20 000 fois un échantillon avec remise de 66 pages. La proportion est le nombre de paires utilisables divisé par le nombre de paires candidates du tirage entier.
- Pour les [54 cadres](results/frames.csv), `C_id` et `D_id` correspondent aux rangs dans les fichiers [C](data/frame_C.csv) et [D](data/frame_D.csv). E signifie interruption nette au bord, I terminaison dans le cadre, N aucune racine discernable, U incertitude. [CADRAGE.md](CADRAGE.md) décrit le prélèvement exploratoire. Les groupes RR et YY sont définis par les premiers avis, avant les seconds. [frame_cases.csv](results/frame_cases.csv) liste les seuls sujets concernés par au moins un accord E/E.

## Audit facultatif des images présentes localement

Les 515 JPEG du fonds archivé ont été vérifiés, ainsi que les 52 planches effectivement présentées à A et B. Les JPEG de [Purdue, Herbal Images](https://tulip.hort.purdue.edu/herbalimages/index.php) sont attribués à Jules Janick, Anna Whipkey et John Stolarczyk. Le site mentionne les droits réservés de Purdue University. Les fichiers et leurs dérivés ne sont pas redistribués. Utiliser uniquement des copies autorisées correspondant aux empreintes de [l’inventaire](results/images.csv).

Pour un fichier `jac-0086.jpg`, le nom de base est le champ `item`. Les grilles sont organisées en `A/01.png` à `A/26.png` et `B/01.png` à `B/26.png`. Les deux contrôles optionnels sont indépendants. Avec les dossiers nécessaires, remplacer les noms en majuscules par des chemins locaux.

```sh
python3 -E -B -s verify.py --jpeg JPEG --grids PLANCHES
```

Pour préparer une nouvelle inspection privée à partir de ces JPEG, utiliser des destinations absentes. Seule la production des planches réduites nécessite des bibliothèques supplémentaires, ici ReportLab 5.0.0 et PyMuPDF 1.28.0. La version du rendu peut modifier les empreintes PNG. Les ordres des dessins se vérifient séparément, sans ces bibliothèques.

```sh
python3 -B grids.py JPEG NOUVELLES_PLANCHES
python3 -E -B -s edges.py --prepare JPEG NOUVEAUX_CADRES
```

Les quatre lecteurs ont utilisé des sessions IA séparées du même modèle, sans historique ni corrigé fourni. L’ordre diffère par lecteur. Les sessions de lecture ne forment pas un environnement techniquement cloisonné. Les inscriptions d’origine pouvaient encore apparaître. Les scripts ont été écrits pour ce contrôle et aucun code de tiers provenant des commentaires n’a été exécuté.

## Chronologie vérifiable

1. [Règles de décision](https://github.com/alxbouchard/voynich-research/commit/d6eb821bf73967be1fb1bfc886224435de8a46b5), puis [ordres et empreintes des grilles](https://github.com/alxbouchard/voynich-research/commit/6d6417bc2fb62d74f8e510603806021d6b14849b).
2. [Deux méthodes de décompte](https://github.com/alxbouchard/voynich-research/commit/552a4122e78c61e10b7f0f9cee6b160db957d46c), puis [premier vote](https://github.com/alxbouchard/voynich-research/commit/cfa8df693484e6aaade10afe0e7604f1e508fff8) et [second vote](https://github.com/alxbouchard/voynich-research/commit/191a4b63cd29e61a3774ddbc6f36884e3746798d).
3. [Arrêt du contrôle principal](https://github.com/alxbouchard/voynich-research/commit/cf0160a0486375f6f70aa48e4ac98c8e09201e1e) avant le [plan de contrôle du cadrage](https://github.com/alxbouchard/voynich-research/commit/8377079b0af7354344530528e7ef3f7d018de3a3).
4. [Deux lectures des cadres](https://github.com/alxbouchard/voynich-research/commit/c94005d3eda8f9afc08acaeafb80c59f3025e88e) puis [résultats descriptifs](https://github.com/alxbouchard/voynich-research/commit/513543a2e51ded5dcfe37b1ea4819accc94016d5).

La vérification hors ligne reproduit les décisions enregistrées et leurs conséquences. Une nouvelle lecture visuelle peut différer et doit rester distincte. Aucune évaluation de reconnaissance ni application au Voynich n’a eu lieu.
