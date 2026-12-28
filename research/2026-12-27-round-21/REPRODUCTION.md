# Refaire le round 21

[Conclusion française](README.md) · [English summary](SUMMARY_EN.md) · [Images citées, par cas](DOCUMENTS.md) · [Registre des fichiers](sources.csv)

## Calcul autonome

Depuis la racine du dépôt, avec Python 3.9 ou plus récent, sans optimisation et sans installation de bibliothèque supplémentaire.

```sh
cd research/2026-12-27-round-21
python3 -B verify.py
```

Dans la copie autonome, ouvrir directement le répertoire de cette étude et lancer la seconde ligne. [verify.py](verify.py) vérifie les empreintes des fichiers de l'étude, relance les calculs et les tests ci-dessous et s'arrête sur la première divergence. Il ne télécharge rien. La vérification des enregistrements antérieurs se fait si l'étude 90 est installée à côté. Les extraits nécessaires aux calculs sont fournis. [SHA256SUMS](SHA256SUMS) ne couvre ni lui-même ni les fichiers du dépôt parent. Comparer le manifeste à une version publiée de confiance pour vérifier la provenance.

```sh
python3 -B score.py --check
python3 -B pavia.py --check
python3 -B simples.py --check
python3 -B margins.py --check
python3 -B identity.py --check
python3 -B crosscheck.py
python3 -B -m unittest -v test_score test_simples test_documentary
```

Les cinq commandes avec `--check` refont les sorties **octet par octet**. Sans option, elles affichent les résultats sans écriture. Leur option `--write` remplace les résultats dérivés dans une copie de travail. Les 32 tests couvrent entre autres les abstentions, les seuils, le témoin sans paire positive, la conservation des lacunes, les changements groupés, la permutation des identités, le contrôle sans T038 et les correspondances entre images et relevés.

[Le second calcul](crosscheck.py) ne dépend pas du module de notation. Une autre instance IA a d'abord recalculé les mesures principales de Wellcome et Florence sans voir le calcul initial ni ses résultats. La version intégrée compare ces valeurs et a été étendue pour le MS.626 par le coordinateur. Elle repart des mêmes lectures. Aucune indépendance paléographique ou statistique n'en découle. [Le cas de Pavie](pavia.py) dispose de tests spécifiques. Les essais arithmétiques ne peuvent pas détecter une erreur de lecture commune à deux relevés.

## Revoir les sources et les masques

Chaque ligne de [sources.csv](sources.csv) représente un fichier, parfois la même photographie à une autre largeur. Le nom est local au registre. Les URL pointent vers l'institution, jamais vers un compte privé. Les 942 fichiers vérifiés comprennent 863 JPEG, des fiches de recherche, des manifestes et d'autres métadonnées. Ce ne sont ni 942 feuillets ni 942 essais. Les neuf entrées sans horodatage du transfert sont des fichiers de préparation récupérés séparément. Les noms de fichiers, cotes, URL et empreintes ont été conservés. Les réponses des catalogues et les octets d'un JPEG servi par une bibliothèque peuvent changer avec le temps.

Les scans ne sont pas incorporés à ce répertoire. Pour une vérification locale facultative, placer les fichiers autorisés sous leur nom exact dans un ou plusieurs répertoires à plat. La première commande ci-dessous requiert tous les fichiers du registre. La seconde requiert seulement les sources des extraits. Elle lit un répertoire et ne produit aucune image sur disque.

```sh
python3 -B verify.py --local-sources /chemin/vers/les/originaux
python3 -B audit_masks.py /chemin/vers/les/originaux
```

[Le contrôle des masques](audit_masks.py) a reproduit les **620 tableaux de pixels RVB sur 620** à partir des sources locales. [Les empreintes](data/mask_hashes.csv) ont été établies à partir des images de travail avant la confrontation avec la reconstruction. Elles portent sur les octets RVB ordonnés par ligne, avec largeur et hauteur en colonnes distinctes. Elles ne couvrent pas chaque agrandissement ponctuel, les pages de préparation, les vues d'ensemble ou les recadrages de contrôle. Le contrôle d'image est facultatif. Environnement de production de ces extraits, Python 3.13, Pillow 12.2.0 et libjpeg-turbo 3.1.4.1. Une autre version du décodeur JPEG ou de la police des planches peut changer les pixels.

- Les vues Wellcome et Cambridge utilisent les identifiants des images à partir de 1. Une ouverture 213 donne L à gauche et R à droite, U indique une face seule pour 1825. T désigne une ligne dans le relevé complet. Pour 213 les T001–T020 appartiennent à la fenêtre secondaire. B désigne un début dans la liste du corps. Pour Florence, I est l'indice **à partir de zéro** de l'étude 90. Le numéro du fichier de Pavie est celui du serveur. Oxford utilise les indices des vues de l'étude 90. Le f. 41r porte le numéro d'article 89 à l'indice 83 et le f. 44r le numéro 95 à l'indice 89.
- Le coordinateur a choisi les séries, préparé les extraits et assuré les contrôles visuels. Il a vu les exemples publics, plusieurs listes en clair, des pages de repérage et les retours des lecteurs. Les lecteurs IA ont la même famille de modèles. Ils ne constituent pas un jury externe. Ils ont pu agrandir des détails des zones fournies. Le masquage limite l'information disponible à une étape précise. Il ne garantit pas qu'aucun repère ne demeure.
- Les corps 7022, 702, 213 et 1825 sont mélangés séparément avec la graine 24339. Les lecteurs de rubriques n'ont pas reçu les renvois de leur table. Ils voyaient des titres ou numéros de chapitres pour constituer les données de comparaison. Sur 1825, des compléments du haut de la page au centre ont été nécessaires. Le [contrôle de 40 passages de feuillet](data/w702_turns.csv), graine 6145, montre deux détails superposés. Les appariements anglais ne recevaient que des titres ou résumés avec identifiants, sans adresses ou pages du corps et sans le choix de l'autre lecteur. Leur ordre relatif était visible. Les deux fenêtres de 213 partagent trois faces. La droite de la vue 170 a été exclue de la lecture de la table.
- [Florence](data/florence_table.csv) comprend les coordonnées finales des 91 découpes et cinq champs non identifiés. La première lecture a disposé du contexte. La seconde a utilisé les découpes mélangées, graine 71232. Les cotes des 16 rectos ont été lues après le score, graine 271213. [Les numéros d'article](data/florence_join.csv) viennent de quatre listes de l'étude 90 dont [les empreintes](data/florence_inputs.csv) sont conservées. Le rapprochement exige deux lectures du numéro, unique de chaque côté. Le raccord n'est jamais réparé avec le renvoi. [Pavie](PAVIE-LECTURES.md) utilise deux ordres, graines 19277 et 87901. Les lecteurs voient les rubriques de leur propre livre, sans donnée florentine. L'identité des textes entre copies ne découle pas de la seule égalité des numéros.
- Pour le [MS.626](SIMPLES-TABLE.md), trois extraits de table dans l'ordre, puis 41 faces du corps dans un ordre mélangé, graine 210626. Le corps a été lu deux fois sous le même masquage. Les deux attributions des intitulés ont ensuite reçu les noms et les incipits dans l'ordre de chaque liste, sans adresses ni frontières de page. [Le protocole d'Oxford](OXFORD-AVANT.md) et [les deux résolutions](OXFORD.md) concernent une note séparée.
- Les marques inconnues, multiples ou douteuses restent dans la série. Dans les tables d'origine, « ? » indique notamment l'incertitude et « + » plusieurs valeurs. Une case vide dans les résultats indique une impossibilité de vérifier ou de prédire, selon la colonne. Dans [predictions.csv](predictions.csv), 0 signifie continuité, 1 signifie changement, les deux colonnes *to_next* concernent l'intervalle suivant. Le groupe est identifié par la série, le type et le numéro. Les témoins négatifs et les variantes partagent des observations avec la série principale.

## Antériorité et dérogations

Les étapes sont indiquées dans l'ordre des commits. Elles documentent l'état des décisions à chaque étape, sans constituer un enregistrement par un tiers. La sélection est raisonnée. Un passage réservé désigne un passage tenu à l'écart des exemples de préparation de cette expérience. Aucun des passages ainsi publié ne pourra à nouveau être présenté comme inédit.

| Étape | Trace datée | Ce qui était déjà visible |
|---|---|---|
| Question, seuils, condition botanique | [a218c7b](https://github.com/alxbouchard/voynich-research/commit/a218c7be392a7c9d3a08d4c08718c4837f579092) | Cas d'Oxford et Florence, listes et exemples de Cambridge décrits dans le protocole |
| O.1.9, liste et cinq cotes | [26d2bfd](https://github.com/alxbouchard/voynich-research/commit/26d2bfd48cc096e075cfaa1ee83d7093dc933618) | Listes, avant la lecture des cinq cibles |
| Passages Wellcome et choix des feuillets de 213 | [112b146](https://github.com/alxbouchard/voynich-research/commit/112b146f6c6be2f2240cb2d4ebd18a31dcedf7d3) et [c80b28b](https://github.com/alxbouchard/voynich-research/commit/c80b28b477ad2ee2aaba8d23469bb92b0f62e2e2) | Exemples de préparation nommés, avant téléchargement du lot réservé |
| Dernière table fixée | [ac7a224](https://github.com/alxbouchard/voynich-research/commit/ac7a224eca02b75f9671412f8ae825aa682ac1db) | Les lecteurs du corps ne reçoivent pas ces adresses |
| Décisions d'appariement puis gel des lectures | [6d12acf](https://github.com/alxbouchard/voynich-research/commit/6d12acf54d79336738ff38f908c74e8c7052de77) et [7b86d90](https://github.com/alxbouchard/voynich-research/commit/7b86d900e12aa15f8a47303c5c7c75a1a7f060cc) | Premières correspondances déjà vues avant l'exigence de double accord, toutes les lectures avant les scores |
| Premiers scores et contraste de Pavie | [22c87a6](https://github.com/alxbouchard/voynich-research/commit/22c87a65ffabcd3d3ed5955f55fd57050e2024af), puis [ad53519](https://github.com/alxbouchard/voynich-research/commit/ad535195b5dbe428d4e466d36d67cf0a53562f62) | Florence connue, complément de Pavie défini avant les autres faces puis déposé avant confrontation |
| Lettre P puis extension aux reprises | [cdcc9aa](https://github.com/alxbouchard/voynich-research/commit/cdcc9aab9bed9d476ceca061a0853b93885b679c), [7d8dd10](https://github.com/alxbouchard/voynich-research/commit/7d8dd10c26ec17bd5b74ccdb9feab87290489317) et [56a7cd9](https://github.com/alxbouchard/voynich-research/commit/56a7cd9fec3f4019fe067c1baef31c698fd16d65) | Choix avant localisation, convention de reprise après table, lectures avant comparaison |
| Contrôle des cotes et question sur Oxford | [1608e1c](https://github.com/alxbouchard/voynich-research/commit/1608e1cb5945ec63c6c070fa64dbd97e99a4b694), [ca67127](https://github.com/alxbouchard/voynich-research/commit/ca6712761817685260f30c2223aa56d74da78dd1) et [634a224](https://github.com/alxbouchard/voynich-research/commit/634a224712c95eea9459eb03650da2e3dfe5fad2) | Après les résultats. La première résolution a été conservée avant de passer à la seconde |

Le contrôle des [échanges d'identités](identity.py) a été construit en dernier. Il utilise explicitement la destination vraie. C'est un contre-exemple logique, sans valeur de nouvelle validation sur des pages réservées.

## Droits et attribution

Les institutions citées sur [chaque cas](DOCUMENTS.md) conservent leurs propres conditions d'utilisation. Respecter les notices d'origine avant toute reproduction. Remerciements à Valery35 et aux participants de la discussion 77 pour les exemples, corrections et questions. Aucune réponse n'est attribuée à une bibliothèque, à un lecteur humain ou à l'autre équipe.
