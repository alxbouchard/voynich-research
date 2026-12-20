# Reproduire et vérifier

**Contrôle initial hors ligne.** Depuis une copie vierge, lancer `python3 -B tools/check_handoff.py` avec Python 3.9 ou plus récent. Le contrôle vérifie les inventaires, la navigation, les octets archivés et les tests des outils. Il laisse les fichiers compressés en place.

- [Round 8 bis](../research/2026-12-20-round-8b/README.md) · `python3 -I -B research/2026-12-20-round-8b/replay.py` vérifie les engagements, le contrôle interne, les paires et le verdict. Avec `--full --workers 3`, le rejeu reconstruit les deux lectures de chaque livre et l’application historique. [Archive commune](../sources/README.md#round-8b).

- [Round 8](../research/2026-12-20-round-8/README.md) · `python3 -I -B research/2026-12-20-round-8/replay.py` vérifie les prédictions, le seuil et l’arrêt. Ajouter `--full --workers 3` pour reproduire les pilotes, le développement et le lot à l’aveugle depuis les transcriptions archivées. L’ensemble fonctionne hors ligne avec la bibliothèque standard. [Versions vérifiées et méthode](../research/2026-12-20-round-8/METHODS_EN.md).

- [Plan d’acquisition JSON](../sources/acquisition.json) · `python3 -B tools/recover.py --available --ivtff --json` identifie les entrées et leurs empreintes avant tout téléchargement. Pour les scripts et les références, consulter `python3 -B tools/guide.py sources S7 --json` en remplaçant l’identifiant.
- [Phases 1 à 17 et recadrages P31](../sources/README.md) · `python3 -B tools/recover.py --omitted` indique les fichiers à obtenir avant export. Le même outil accepte `--ivtff` pour les huit versions des transcriptions.
- [Phases 18 à 22](../reproduction/phase18-22.json) · `python3 -B tools/catalogue.py check` contrôle les cinq manifestes et leurs 1 314 entrées.
- [P28 et P29](../tools/rebuild_texts.py) · `python3 -B tools/rebuild_texts.py` vérifie les témoins préparés et les deux inventaires. [P30](../sources/EDITION.md) · les trois images de la mini-édition sont réduites. Leur restitution retrouve les trois empreintes.
- [P24 et P29](../voynich_phase29/sources/README.md) · `python3 -B tools/restore_controls.py` contrôle le livre d’Austen, la notice et 16 témoins historiques. Les quatre fichiers `truth.json` demeurent absents. Ces témoins ont déjà été utilisés.
- [Phases 23 à 36](../sources/recovery.csv) · les rapports sont disponibles, une partie des entrées et programmes manque. `python3 -B tools/recovery.py find voynich_phase24/src` affiche les références cibles.

**Pour les phases 37 à 51**, suivre le [guide de vérification et de rejeu](REPRODUCTION_37_51.md). Les commandes historiques supposent des données qui doivent d’abord être préparées dans un dossier distinct. Le [registre technique](../reproduction/README.md) distingue les entrées fournies, les acquisitions, les dérivés et les journaux privés.

## 1. Vérifier l'édition

Depuis la racine du dépôt :

```bash
python3 tools/verify_snapshot.py
python3 tools/hydrate.py
```

Le premier programme recalcule les SHA-256 des fichiers de l'inventaire, en décompressant les gros fichiers en mémoire si nécessaire. Le second restaure ces fichiers à leur chemin historique. Il refuse d'écraser un fichier existant différent. Les octets restaurés sont identiques à ceux des archives sources.

Les empreintes historiques conservées dans chaque phase couvrent parfois des images omises ici. Une différence de périmètre avec ces manifestes n'est pas nécessairement une altération. L'inventaire de cette édition est `artifacts/file_index.json`.

## 2. Environnement

Python 3.12 a servi aux expériences. Le compilateur g++ avec C++17 est nécessaire aux solveurs C++. Node est nécessaire à l'audit de phase 11. Poppler sert à rendre les rapports PDF.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Les versions racines décrivent l'environnement de consolidation. Les fichiers `ENVIRONMENT.json`, `requirements.txt` et notices de chaque phase font autorité pour leur exécution historique. Le parcours des optimiseurs peut varier avec le compilateur ou les arrondis ; ne pas confondre cela avec une validation de lecture.

## 3. Choisir une phase

Lire d'abord son `README.txt` ou `LISEZ_MOI.txt`, puis son protocole et ses addenda. Les dossiers restent voisins. Certains scripts partent de leur dossier, d'autres du dossier parent : suivre les commandes de la notice de la phase.

Exemples de vérifications rapides, sans nouveau déchiffrement :

```bash
python3 voynich_phase15/src/controls.py
python3 voynich_phase17/src/crib_scan.py
```

Ces commandes réécrivent leurs résultats. Pour préserver la référence, travailler dans une copie ou une branche dédiée. Les commandes d'optimisation complètes sont plus longues. Certaines réutilisent des résultats présents : vérifier les options `--force` ou les instructions de suppression dans une copie avant de revendiquer une nouvelle exécution.

## 4. Images, modèles et ressources externes

Les sources photographiques Yale, les TIFF multispectraux et certaines matrices binaires ne sont pas inclus dans Git. Leur inventaire est dans `artifacts/omitted_binary_assets.json`. Les sources officielles sont décrites dans `docs/SOURCES.md` et les manifestes d'origine. Certaines petites figures dérivées sont également omises ; elles peuvent être régénérées lorsque les données sources correspondantes sont présentes.

Les [compléments du Drive](../sources/supplements.csv) incluent des recadrages, la matrice de la phase 17, des figures et des tables binaires. Voir [les étapes de restitution](../sources/DERIVATIVES.md). Aucun téléchargement de TIFF ou recalcul scientifique ne se lance automatiquement.

Pour la phase 17, la cryptanalyse utilise les deux fichiers IVTFF inclus. L'analyse spectrale requiert en plus `data/f116v_native_roi_22bands.npz`, ou les captures brutes référencées. Ne pas annoncer une reproduction spectrale si seule la cryptanalyse a été exécutée.

## 5. Portée de la validation de cette migration

La migration vérifie les archives ZIP utilisées, les octets des fichiers sélectionnés, les rapports PDF et les chemins de documentation. Elle ne réexécute pas les 17 séries de calculs. Les comptes rendus de vérification historique sont archivés dans chaque dossier `results/`.

La copie locale ZIP de phase 5 était illisible au moment de la consolidation. Les 285 fichiers de phase 5 présents dans l'archive valide de phase 6 ont servi de source de récupération. La provenance de chaque fichier est enregistrée, et le PDF de phase 5 a été conservé séparément. Aucun contenu absent n'a été inventé.

## Études 102 à 108 du 14 décembre 2026

Lancer `python3 -B research/2026-12-14-blancs-au-hasard/check_series.py` pour vérifier les empreintes des 509 fichiers recensés. Les [procédures et témoins](../research/2026-12-14-blancs-au-hasard/REPRODUCTION.md) distinguent les entrées externes, les calculs à refaire et les preuves entières à vérifier directement.

## Études 90 à 101 du 14 décembre 2026

Depuis la racine, `python3 -B research/2026-12-14-alphabet-de-ligne/check_inputs.py` contrôle les inventaires, cinq entrées du dépôt et 217 sorties de calcul sans réseau. Le [guide de reproduction](../research/2026-12-14-alphabet-de-ligne/REPRODUCTION.md) sépare les certificats vérifiables avec le seul dépôt des recalculs qui demandent les sources externes. La copie Git propre a reproduit les 21 fichiers de l’[étude 90](../research/2026-12-14-manuscrits-apparentes/REPLAY.json) et les 196 des [études 91 à 101](../research/2026-12-14-alphabet-de-ligne/REPLAY.json) à données et avis visuels fixés. Le [guide illustré](../research/2026-12-14-alphabet-de-ligne/PLANCHE.md) accompagne la planche locale.

## Étude 89 du 14 décembre 2026

Le [guide des gestes du scribe](../research/2026-12-14-gestes-du-scribe/REPRODUCTION.md) sépare la vérification des résultats archivés, le recalcul à partir des 106 fichiers externes et la planche locale des 18 détails de Yale. Depuis la racine, cette commande vérifie les tables avec Python seul.

```bash
python3 -B research/2026-12-14-gestes-du-scribe/verify89.py
```

Les deux recalculs complets avec votes visuels conservés ont retrouvé les [75 fichiers de résultats](../research/2026-12-14-gestes-du-scribe/REPLAY.json) à l’identique. Le mode utilisant le registre déjà publié en reprend sept et en recalcule 68.

## Études 86 à 88 du 13 décembre 2026

Le [guide des trois études](../research/2026-12-13-coupures-obligatoires/REPRODUCTION.md) précise les versions, les 58 fichiers externes, les contrôles sans connexion et les commandes complètes. Les [421](../research/2026-12-13-signes-aux-espaces/REPLAY.json), [36](../research/2026-12-13-retour-au-repere/REPLAY.json) et [63](../research/2026-12-13-coupures-obligatoires/REPLAY.json) fichiers de résultats ont été reproduits deux fois à l’identique. Pour contrôler les résultats archivés depuis la racine, avec Python et NumPy, sans réseau ni compilation, utiliser ces trois commandes.

```sh
python3 -B research/2026-12-13-signes-aux-espaces/audit.py
python3 -B research/2026-12-13-retour-au-repere/audit.py
python3 -B research/2026-12-13-coupures-obligatoires/audit.py
```

## Études 84 et 85 des 12 et 13 décembre 2026

Depuis la racine, les deux contrôles rapides sont disponibles sans réseau.

```sh
python3 -B research/2026-12-12-initiales-masquees/src/audit.py
python3 -B research/2026-12-12-unites-de-lecture/src/audit_report.py
```

Le [guide des initiales masquées](../research/2026-12-12-initiales-masquees/REPRODUCTION.md) couvre ses 34 étapes et les examens visuels. Le [guide des unités de lecture](../research/2026-12-12-unites-de-lecture/REPRODUCTION.md) détaille les 88 étapes, les vérifications isolées, les caches de sources externes et la génération locale des planches et de la carte étoilée. Le contrôle historique `verify_snapshot.py` reste limité aux phases 1 à 17.

Sur une archive Git du code des deux études, les tests en mode `python3 -B -m unittest discover -s tests -q` passent dans les deux répertoires respectifs, 39 pour les initiales et 73 pour les unités. Le [test des grilles](../research/2026-12-12-unites-de-lecture/grille/RAPPORT.md), les [votes et alignements](../research/2026-12-12-unites-de-lecture/lectures/METHODS.md) et les [calculs de sensibilité](../research/2026-12-12-unites-de-lecture/echelles/METHODE.md) ont leurs propres commandes. La lecture d’une photographie et la validation d’une hypothèse linguistique ne font pas partie des tests automatisés.

Les deux recalculs isolés ont rendu [522 fichiers sur 522](../research/2026-12-12-initiales-masquees/verification-isolee.json) et [667 sur 667](../research/2026-12-12-unites-de-lecture/replay-01-88.json). Depuis la racine, `python3 -B research/2026-12-12-unites-de-lecture/audit_bilan.py` contrôle les chiffres de clôture et vérifie les empreintes des 88 dossiers. Ces vérifications reposent sur les données publiées, sans accès réseau.

## Seize études des 8 et 9 décembre 2026

Les seize études antérieures de `research/2026-12-08-…` à `research/2027-01-02-…` (hors initiales masquées et unités de lecture) ont chacune une section « Reproduction » dans leur `RAPPORT.md`. Elles demandent en plus : un compilateur C++ (`g++`), SciPy, et le téléchargement de textes latins et italiens dont les adresses et empreintes sont dans `research/2026-12-08-message-ou-generateur/SOURCES_LATIN.json` et `SOURCES_ITALIEN.json`. Les images Yale se récupèrent aux adresses de `voynich_resources/yale/image_index.json`. Aucune de ces chaînes n'a été rejouée d'un bout à l'autre dans un dossier neuf.

## Études 109 à 112 du 14 décembre 2026

Le [bilan](../research/2026-12-14-deux-voix/BILAN.md) renvoie aux quatre méthodes. Pour vérifier les [89 résultats](../research/2026-12-14-deux-voix/RESULTATS.csv) sans connexion, puis refaire les deux contrôles arithmétiques des dernières études à partir des fichiers conservés, exécuter depuis la racine du dépôt avec Python standard.

```sh
python3 -B research/2026-12-14-deux-voix/verify112.py
python3 -B research/2026-12-14-rouge-et-lune/audit111.py
python3 -B research/2026-12-14-deux-voix/audit112.py
```

Ces trois commandes ne téléchargent pas les sources. Elles ne refont ni les examens visuels ni l’étalonnage.

## Études 113 à 115 du 14 décembre 2026

Depuis la racine, `python3 -B research/2026-12-14-herbier-en-vers/verify115.py` vérifie hors ligne les [46 résultats](../research/2026-12-14-herbier-en-vers/RESULTATS.csv). Le recalcul se fait successivement selon les méthodes sur [les phases lunaires](../research/2026-12-14-cinq-figures/METHODS.md), [les éclipses](../research/2026-12-14-eclipse-et-legende/METHODS.md) et [la copie en vers](../research/2026-12-14-herbier-en-vers/METHODS.md). Les références externes vérifiées par empreinte sont précisées dans chaque dossier. Les relevés visuels sont les entrées des calculs. Leur vérification exige de rouvrir les images.

## Études 116 à 118 du 14 décembre 2026

Depuis la racine, `python3 -B research/2026-12-14-cle-hebraique/verify118.py` compare les [50 sorties](../research/2026-12-14-cle-hebraique/RESULTATS.csv) à leurs empreintes. [Instructions séparées de reproduction](../research/2026-12-14-cle-hebraique/BILAN.md#vérification). Les lectures de photos, les signatures de reconnaissance et le relevé de la ligne imprimée exigent une vérification visuelle distincte.

## Études 119 et 120 des 14 et 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-14-ordre-des-signes/verify120.py` compare les [34 fichiers de sortie](../research/2026-12-14-ordre-des-signes/RESULTATS.csv) aux tailles et empreintes attendues. Les [mesures photographiques](../research/2026-12-14-barre-du-scribe/METHODS.md) et les [contraintes sur l’ordre des signes](../research/2026-12-14-ordre-des-signes/METHODS.md) ont chacune leurs sources et instructions de recalcul. Les jugements masqués sont les entrées enregistrées.

## Études 121 et 122 du 15 décembre 2026

Vérification hors ligne depuis la racine avec `python3 -B research/2026-12-15-marques-doubles/verify122.py`. [31 empreintes](../research/2026-12-15-marques-doubles/RESULTATS.csv) · [Méthode pour les cinq mots](../research/2026-12-15-cinq-mots/METHODS.md) · [Règles bibliques et borne sur les marques](../research/2026-12-15-marques-doubles/METHODS.md). Les extraits de Yale servent au contrôle visuel distinct du recalcul.

## Études 123 et 124 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-lettres-repetees/verify124.py` vérifie [29 fichiers](../research/2026-12-15-lettres-repetees/RESULTATS.csv). Pour recalculer, voir les étapes et sources de la [prédiction locale](../research/2026-12-15-place-de-daiin/METHODS.md) et de la [comparaison des éditions](../research/2026-12-15-lettres-repetees/METHODS.md). Le recalcul dans une copie distincte a redonné les 29 fichiers à l’octet près.

## Étude 125 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-profils-de-repetition/verify125.py` vérifie [24 résultats](../research/2026-12-15-profils-de-repetition/RESULTATS.csv). La [méthode](../research/2026-12-15-profils-de-repetition/METHODS.md) fournit les archives, les six commandes et les contrôles sur 3 800 distances. Le recalcul dans une autre copie redonne les 24 fichiers à l’octet près.

## Étude 126 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-la-lettre-double/verify126.py` vérifie les [14 fichiers de résultats](../research/2026-12-15-la-lettre-double/RESULTATS.csv). Les [quatre commandes](../research/2026-12-15-la-lettre-double/METHODS.md) les ont reproduits à l’octet près dans une autre copie.

## Étude 127 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-ordre-des-mots/verify127.py` vérifie les [23 fichiers de résultats](../research/2026-12-15-ordre-des-mots/RESULTATS.csv). La [procédure](../research/2026-12-15-ordre-des-mots/METHODS.md) inclut le solveur C++17, les quatre conditions sur neuf textes, la suite et le décompte indépendant. Les sorties ont été reproduites à l’octet près dans une autre copie.

## Étude 128 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-signes-au-choix/verify128.py` vérifie les [huit fichiers](../research/2026-12-15-signes-au-choix/RESULTATS.csv). [Reproduction](../research/2026-12-15-signes-au-choix/METHODS.md) avec Python et NumPy à partir des lectures et livres déjà référencés. Seconde exécution identique à l’octet près.

## Étude 129 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-formule-des-simples/verify129.py` vérifie les [résultats](../research/2026-12-15-formule-des-simples/RESULTATS.csv). [Reproduction](../research/2026-12-15-formule-des-simples/METHODS.md). Python standard et deux sources de texte externes. Les 17 fichiers ont été régénérés à l’octet près, y compris avec un second téléchargement du *Tacuinum*.

## Étude 130 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-lecture-orak/verify130.py` vérifie les [résultats](../research/2026-12-15-lecture-orak/RESULTATS.csv). [Reproduction](../research/2026-12-15-lecture-orak/METHODS.md). Préciser les répertoires des scans de Yale et des quatre PDF historiques. L’extraction et les cinq contrôles sur données réelles s’ajoutent à six tests de construction. Les onze sorties ont été régénérées à l’identique.

## Étude 131 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-encre-seule/verify131.py` vérifie les [résultats](../research/2026-12-15-encre-seule/RESULTATS.csv). [Reproduction](../research/2026-12-15-encre-seule/METHODS.md). Le transfert à partir des 180 JPEG, pilote compris, exige NumPy et OpenCV. Les témoins utilisent les trajectoires Omniglot. Une seconde exécution séparée retrouve les prédictions à l’octet près.

## Étude 132 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-racines-et-table/verify132.py` vérifie les [résultats](../research/2026-12-15-racines-et-table/RESULTATS.csv). [Reproduction](../research/2026-12-15-racines-et-table/METHODS.md). Une révision externe de *Voynich Lossy Generator* et NumPy sont nécessaires. Le rejeu dans une copie propre régénère les 23 fichiers à l’identique. La préparation facultative des planches dépend des scans de Yale et de libjpeg.

## Étude 133 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-sens-de-copie/verify133.py` vérifie les [résultats](../research/2026-12-15-sens-de-copie/RESULTATS.csv). [Reproduction](../research/2026-12-15-sens-de-copie/METHODS.md). JDK 21, Python, code externe de Timm, archives et métadonnées de Gaskell et Bowern. Les dix fichiers de résultats sont identiques dans une copie propre.

## Étude 134 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-retour-de-plume/verify134.py` vérifie les [résultats](../research/2026-12-15-retour-de-plume/RESULTATS.csv). [Reproduction](../research/2026-12-15-retour-de-plume/METHODS.md). Python, NumPy, OpenCV, comparaisons de Gaskell et Bowern et 32 photographies Yale. Le rejeu reproduit les dix fichiers de résultats.

## Étude 135 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-place-restante/registry135.py` vérifie les [résultats](../research/2026-12-15-place-restante/RESULTATS.csv). [Reproduction](../research/2026-12-15-place-restante/METHODS.md). Bibliothèque standard de Python et fichiers déjà déposés. Le rejeu reproduit les neuf sorties à l’identique. Le programme `registry135.py` vérifie les empreintes, `verify135.py` contrôle séparément les calculs.

## Étude 136 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-deux-lectures/verify136.py` vérifie les [résultats](../research/2026-12-15-deux-lectures/RESULTATS.csv). [Reproduction](../research/2026-12-15-deux-lectures/METHODS.md). La copie de la source externe de l’étude 132 est requise avec NumPy, et trois relevés IVTFF pour l’exemple multialphabétique. La reproduction en copie propre retrouve 19 fichiers identiques.

## Étude 137 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-concept-et-rangee/verify137.py` vérifie les [résultats](../research/2026-12-15-concept-et-rangee/RESULTATS.csv). [Reproduction](../research/2026-12-15-concept-et-rangee/METHODS.md). La révision de Showerhead de l’étude 132 avec `analysis/row_clusters.json` est requise. Les 14 fichiers de résultats sont identiques après exécution en copie propre.

## Étude 138 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-feuilles-et-ombelles/verify138.py` vérifie les [résultats](../research/2026-12-15-feuilles-et-ombelles/RESULTATS.csv). [Reproduction](../research/2026-12-15-feuilles-et-ombelles/METHODS.md). Les relevés de votes seuls permettent de rejouer les calculs. Pour refaire les planches, prévoir les trois catalogues Purdue, 192 dessins, 120 photos de Yale et libjpeg-turbo.

## Étude 139 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-atelier-de-copie/verify139.py` vérifie les [résultats](../research/2026-12-15-atelier-de-copie/RESULTATS.csv). [Reproduction](../research/2026-12-15-atelier-de-copie/METHODS.md). Rejoué hors ligne avec Python et NumPy. Les 18 fichiers correspondent octet pour octet.

## Étude 140 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-dictee-des-blancs/verify140.py` vérifie les [résultats](../research/2026-12-15-dictee-des-blancs/RESULTATS.csv). [Reproduction](../research/2026-12-15-dictee-des-blancs/METHODS.md). Les contrôles et les constructions locales ont été recalculés dans une extraction séparée. Les certificats des 342 problèmes ont été vérifiés en sens inverse en arithmétique entière, y compris les dix calculs communs. Les fichiers des dix recherches longues ont été contrôlés avec leurs témoins conservés.

## Étude 141 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-fin-des-recettes/verify141.py` vérifie les [résultats](../research/2026-12-15-fin-des-recettes/RESULTATS.csv). [Reproduction](../research/2026-12-15-fin-des-recettes/METHODS.md). Tous les fichiers ont été recalculés à partir des deux transcriptions en Python standard.

## Étude 142 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-poudres-et-mesures/verify142.py` vérifie les [résultats](../research/2026-12-15-poudres-et-mesures/RESULTATS.csv). [Reproduction](../research/2026-12-15-poudres-et-mesures/METHODS.md). Le recalcul des 12 fichiers a donné les mêmes empreintes. Les nombres relevés sur les fac-similés restent des entrées manuelles.

## Étude 143 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-astres-et-humeurs/verify143.py` vérifie les [résultats](../research/2026-12-15-astres-et-humeurs/RESULTATS.csv). [Reproduction](../research/2026-12-15-astres-et-humeurs/METHODS.md). Les 20 sorties ont été reproduites octet pour octet. Les notices médiévales sont des relevés manuels avec normalisation explicite, sur deux copies apparentées.

## Étude 144 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-main-et-encre/verify144.py` vérifie les [résultats](../research/2026-12-15-main-et-encre/RESULTATS.csv). [Reproduction](../research/2026-12-15-main-et-encre/METHODS.md). Les 20 fichiers ont été reproduits à l’identique. Pour l’extraction il faut les 43 JPEG Yale, la carte datée de Ryan Allen et les chiffres manuscrits UCI.

## Étude 145 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-lettres-abregees/verify145.py` vérifie les [résultats](../research/2026-12-15-lettres-abregees/RESULTATS.csv). [Reproduction](../research/2026-12-15-lettres-abregees/METHODS.md). Les neuf fichiers ont été reproduits à l’identique avec la table latine, les deux transcriptions et le contrôle des empreintes des douze scans.

## Étude 146 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-blanc-au-dessus/verify146.py` vérifie les [résultats](../research/2026-12-15-blanc-au-dessus/RESULTATS.csv). [Reproduction](../research/2026-12-15-blanc-au-dessus/METHODS.md). Les 27 fichiers ont été reproduits à l’identique. Les lectures visuelles sont des entrées conservées. Le programme reconstruit les planches à partir des 21 photographies.

## Étude 147 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-contrepartie/verify147.py` vérifie les [résultats](../research/2026-12-15-contrepartie/RESULTATS.csv). [Reproduction](../research/2026-12-15-contrepartie/METHODS.md). Les douze fichiers ont été reproduits à l’identique dans une seconde exécution. Les observations visuelles sont conservées comme entrées.

## Étude 148 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-reclames/verify148.py` vérifie les [résultats](../research/2026-12-15-reclames/RESULTATS.csv). [Reproduction](../research/2026-12-15-reclames/METHODS.md). Les onze résultats ont été reproduits à l’identique à partir des images et des observations consignées.

## Étude 149 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-au-bord-du-cahier/verify149.py` vérifie les [résultats](../research/2026-12-15-au-bord-du-cahier/RESULTATS.csv). [Reproduction](../research/2026-12-15-au-bord-du-cahier/METHODS.md). Les neuf fichiers ont été reproduits à l’identique avec les clichés et les coordonnées enregistrées.

## Étude 150 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-les-deux-moities/verify150.py` vérifie les [résultats](../research/2026-12-15-les-deux-moities/RESULTATS.csv). [Reproduction](../research/2026-12-15-les-deux-moities/METHODS.md). Les huit fichiers sont reproduits à l’identique avec les photos, les transcriptions, les tuiles, les coordonnées et les observations fixées.

## Étude 151 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-empreintes-en-miroir/verify151.py` vérifie les [résultats](../research/2026-12-15-empreintes-en-miroir/RESULTATS.csv). [Reproduction](../research/2026-12-15-empreintes-en-miroir/METHODS.md). Les dix fichiers ont été reproduits à l’identique avec les 111 clichés et les coordonnées enregistrées.

## Étude 152 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-entre-les-lignes/verify152.py` vérifie les [résultats](../research/2026-12-15-entre-les-lignes/RESULTATS.csv). [Reproduction](../research/2026-12-15-entre-les-lignes/METHODS.md). Les sept fichiers ont été reproduits à l’identique en vérifiant l’arrêt prévu du programme.

## Étude 153 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-dix-figures/verify153.py` vérifie les [résultats](../research/2026-12-15-dix-figures/RESULTATS.csv). [Reproduction](../research/2026-12-15-dix-figures/METHODS.md). Les quatorze fichiers ont été reproduits à l’identique dans une extraction séparée. 400 témoins positifs et 160 petits problèmes vérifiés par énumération complète.

## Étude 154 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-le-compte-des-lignes/verify154.py` vérifie les [résultats](../research/2026-12-15-le-compte-des-lignes/RESULTATS.csv). [Reproduction](../research/2026-12-15-le-compte-des-lignes/METHODS.md). Les 23 sorties ont été reproduites dans une extraction distincte. [Sources et construction de l’animation de l’étude 146](../research/2026-12-15-le-compte-des-lignes/film/README.md).

## Étude 155 du 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-15-fins-de-ligne/verify155.py` vérifie les [résultats](../research/2026-12-15-fins-de-ligne/RESULTATS.csv). [Reproduction](../research/2026-12-15-fins-de-ligne/METHODS.md). Quatorze fichiers régénérés à l’identique dans une extraction distincte. [Audit des décisions](../research/2026-12-15-fins-de-ligne/audit155.py) en Python standard.

## Études 156 et 157 du 15 décembre 2026

Depuis la racine, `python3 -B tools/verify_156_157.py` vérifie hors ligne les quatre entrées et les [neuf fichiers de l’étude 156](../research/2026-12-15-formes-et-legendes/RESULTATS.csv) et [six de l’étude 157](../research/2026-12-15-deux-couronnes/RESULTATS.csv). Les arguments facultatifs `156` ou `157` limitent le contrôle à une étude. Les empreintes certifient la stabilité des fichiers.

- [156, méthode et reproduction](../research/2026-12-15-formes-et-legendes/METHODS.md). Les calculs principaux utilisent la bibliothèque standard. NumPy 2.4.6 sert au contrôle des permutations de l’article. Le catalogue tiers est optionnel, son empreinte est exigée pour l’option `--catalogue`.
- [157, méthode et reproduction](../research/2026-12-15-deux-couronnes/METHODS.md). Les exemples, les simulations et la confrontation se rejouent séparément en Python standard. Les deux tables de départ sont dans le dépôt.

Sous CPython 3.14.6, une copie construite à partir de l’index Git, dépourvue des quinze sorties initiales, a produit les quinze fichiers à l’octet près. Le contrôle a également détecté l’altération volontaire d’une copie temporaire de `shifts.csv`. C’est une répétition technique sur les mêmes données.
