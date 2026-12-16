# Vérification et rejeu des phases 37 à 51

Le 15 décembre 2026, une relecture a signalé des commandes inutilisables dans [l’édition précédente](https://github.com/alxbouchard/voynich-research/tree/e68a47c9d355ab07125816269e800d21ec764398). Il manquait **46 chemins de scripts** cités dans les blocs de commandes des phases 37 à 50, plus quatre en phase 51. Le comptage distingue deux fichiers homonymes dans deux phases. Les 50 chemins sont désormais présents avec leurs auxiliaires, soit **82 programmes Python du projet et un fichier Java**. Le contenu vient des livraisons du 17 novembre. Les protocoles et les résultats historiques gardent leurs empreintes.

## Accès direct aux planches

Les 46 fichiers PNG d’illustration de P40 à P42 et P44 à P46 sont disponibles dans un [ZIP séparé](https://drive.google.com/file/d/1lQU_9NMsx9_lEVotYhDTmzveSFtQV6o9/view) avec leurs notices. Les [instructions](../sources/PANELS.md) permettent de vérifier le ZIP ou de le reconstruire à partir des trois archives sources de Yale et du projet Lazarus. Pour P44, les deux images manuelles se trouvent aussi dans `Voynich_multispectral_et_analyses_01.zip`. Conserver le SHA-256 de chaque image. Le rejeu historique ci-dessous garde ses propres étapes.

## Vérifier en quelques secondes

Depuis la racine d’une copie Git neuve, sans réseau ni installation de modèle, sous Python 3.9 ou plus récent, avec les assertions activées. Utiliser un dossier temporaire distinct du dépôt pour tout rejeu.

```sh
python3 -B tools/restore_phases.py audit
python3 -B tools/test_restoration.py
python3 -B tools/recount_127_146.py
python3 -B voynich_phase51/evaluator.py --self-test
```

Le [premier outil](../tools/restore_phases.py) vérifie les inventaires, les entrées fournies, les références anciennes et les chemins de scripts. Les [huit tests](../tools/test_restoration.py) incluent un fichier corrompu, un décalage erroné et le refus d’écraser une destination. L’[évaluateur](../voynich_phase51/evaluator.py) vérifie dix cas artificiels. Aucune de ces commandes ne lance une optimisation.

### Recompter les deux résultats signalés

Le [calcul de contrôle](../tools/recount_127_146.py) utilise les lignes publiées sans importer les programmes de recherche.

* **[Étude 146](../research/2026-12-15-blanc-au-dessus/RAPPORT.md).** À partir des [949 observations](../research/2026-12-15-blanc-au-dessus/resultats/observations.csv) et des [186 fins de ligne](../research/2026-12-15-blanc-au-dessus/resultats/lines.csv), il recalcule les écarts, le poids de la place libre et la hauteur logarithmique centrée par page et forme, puis par ligne. Deux lignes sans signe admissible contribuent aux fins possibles, 184 fournissent les signes. Le score de hauteur vaut 11,325527965. Il est positif sur **20 pages sur 21**, f104r étant l’exception. Le score de choix de forme vaut 18,431664050 et est positif sur 14 pages. Les deux sont positifs sur les six bifeuillets d’un seul cahier. Ces comptes ne sont ni des réplications par 21 scribes ni une lecture des signes. Les photographies et les permutations originales n’ont pas été remesurées par ce contrôle.
* **[Étude 127](../research/2026-12-15-ordre-des-mots/RAPPORT.md).** Dans la condition principale `equal` des sept livres témoins, 235 des 238 affectations signe–valeur correspondent à la clé implantée. Sur les [1 064 paires disjointes du manuscrit](../research/2026-12-15-ordre-des-mots/resultats/pairs.csv), le contrôle combine d’abord l’association exacte puis, à défaut, la règle sur les lettres. On obtient 554 paires dans le sens attendu, 504 inversées et 6 égalités. Donc (554 + 6/2) / 1 064 = **52,35 %**, sous les 55 % requis. La première règle seule tranche 110 paires, soit 10,34 % pour 12 % exigés. La [synthèse archivée](../research/2026-12-15-ordre-des-mots/resultats/manuscript.csv) fournit les deux effectifs de couverture inédite, 1 676/2 663 = 62,94 % pour 75 % exigés. Ces deux effectifs ne sont pas redérivés du lexique par le contrôle. La clé n’a pas été réajustée.

## Rejouer les phases 37 à 47

Exemple entièrement hors ligne en bibliothèque standard, dans un nouveau dossier. Les 84 cas de la phase 37 génèrent 1 266 fichiers comparés aux références.

```sh
work="$(mktemp -d)"
python3 -B tools/restore_phases.py stage 37 "$work/p37"
python3 -B tools/replay_37_47.py 37 "$work/p37"
```

Remplacer `37` dans les deux lignes et choisir une destination neuve. Pour les sources externes, ajouter `--download` à la **première** commande de programme. Avec un ancien dossier de phase, utiliser `--inputs dossier_de_la_phase`. Avec l’archive ZIP d’origine des phases 37 à 50, utiliser `--archive livraison.zip`. L’outil vérifie la taille et l’empreinte de l’archive et de chacun des membres avant réemploi. Pour une collection complète, `python3 -B tools/restore_phases.py audit --archives dossier_des_zip`. Les archives locales restent hors du dépôt.

La préparation reconstruit les fichiers dans un espace temporaire, refuse une destination existante et ne lance aucun code acquis. Le [lanceur](../tools/replay_37_47.py) exécute le rejeu dans une autre copie, après nouveau contrôle des octets. En phases 40 et 41 uniquement, il laisse Python choisir le répertoire temporaire à la place du chemin macOS fixe dans le lanceur, en mémoire. Les scripts de calcul restent intacts. Les deux programmes d’origine ont également été exécutés tels quels sur macOS. Lire le code avant exécution, notamment en phase 43 où le calcul importe deux scripts tiers et extrait une fonction d’un troisième.

| Phase | Préparation depuis GitHub | Sorties du rejeu identiques | Ce qui est repris |
|---|---|---:|---|
| [37](../voynich_phase37/REPRODUCTION.md) | Hors ligne | 1 266 | Génération des cas, deux méthodes, contrôles. L’ancien diagnostic de développement dépend de la phase 36 et reste hors du rejeu. |
| [38](../voynich_phase38/REPRODUCTION.md) | `--download` | 11 | Table partielle de Caspari et Faccini et contrôles. Les six textes Timm sont fixes. |
| [39](../voynich_phase39/REPRODUCTION.md) | Hors ligne | 6 | Corpus PEN. La conversion facultative des 1 879 lignes a aussi été vérifiée avec Polars 1.35.2. |
| [40](../voynich_phase40/REPRODUCTION.md) | `--download`, Pillow | 8 | Cinq repérages astronomiques conservés. |
| [41](../voynich_phase41/REPRODUCTION.md) | `--download`, Pillow, NumPy | 5 | Séquences de f57v, reconstruction de la bande circulaire. |
| [42](../voynich_phase42/REPRODUCTION.md) | Hors ligne, Pillow | 7 | Compteurs de f49v et contrôles. |
| [43](../voynich_phase43/REPRODUCTION.md) | `--download` | 2 | Essai du code de rotation et du syllabaire disponibles. |
| [44](../voynich_phase44/REPRODUCTION.md) | Deux JPEG manuels, `--download`, Pillow | 2 | Collation des trois lectures IA conservées. Aucun nouveau lecteur. |
| [45](../voynich_phase45/REPRODUCTION.md) | `--download`, Pillow | 5 | Scores sur les associations de plantes enregistrées. |
| [46](../voynich_phase46/REPRODUCTION.md) | `--download`, Pillow | 5 | Transfert et vérification des [huit extraits](../voynich_phase46/PLANCHES.md). |
| [47](../voynich_phase47/REPRODUCTION.md) | Hors ligne | 11 | Grammaire et certificats de compatibilité Naibbe. |

**Total de 1 328 fichiers comparés.** Un fichier de calcul ne correspond pas à une hypothèse indépendante. Les associations visuelles, les sources et les lectures enregistrées restent les mêmes.

### Les deux images de f17r

Les métadonnées Google Drive des deux fichiers publics de [The Lazarus Project et du Chester F. Carlson Center for Imaging Science, Rochester Institute of Technology](../voynich_phase44/NOTICE.md), Beinecke MS 408, f17r, ont livré les tailles et SHA-256 attendus le 15 décembre. Pour le rejeu, les deux JPEG archivés ont été utilisés. Enregistrer la [couleur](https://drive.google.com/file/d/1vG_-oLxf1ChLhI2s5NlvQcu8JsHJRTen/view) sous `entree44/sources/msi_color.jpg` et le [gris](https://drive.google.com/file/d/1C7Z2sythCjTy6BoPBmUlfYIo0ckzX7dC/view) sous `entree44/sources/msi_gray.jpg`. La troisième vue est celle de Yale.

```sh
python3 -B tools/restore_phases.py stage 44 essai44 --inputs entree44 --download
python3 -B tools/replay_37_47.py 44 essai44
```

Les [46 images dérivées](../tools/restore_panels.py) sont régénérées à partir de la géométrie historique. Deux installations de Pillow, 11.3.0 et 12.2.0, ont produit six différences de compression sans changement d’un seul pixel, dont une même vue en double. Le [registre des cinq encodages distincts](../reproduction/png_encodings.json) conserve les différences binaires de fin de flux et de longueur. L’outil ne les applique qu’à une empreinte exactement connue, exige les mêmes données décompressées et compare les pixels, puis exige le SHA-256 historique. Une autre version du codec peut entraîner un refus. Aucune tolérance sur la géométrie, les octets des JPEG ou la valeur des pixels n’est utilisée.

## Phase 48

Le [rejeu CMM](../voynich_phase48/REPRODUCTION.md) requiert NumPy, pandas et matplotlib. L’analyse exécute les fonctions auditées du programme tiers après une correction d’encodage dans un commentaire. La vérification indépendante lit les tables sans exécuter le programme tiers. Dans la copie testée, les six fichiers de sortie du calcul et les deux rapports de vérification retrouvent leurs octets. Aucune inférence BERT.

```sh
work="$(mktemp -d)"
python3 -B tools/restore_phases.py stage 48 "$work/p48" --download
d="$work/p48/voynich_phase48"
python3 -B "$d/src/analyse.py" --out "$work/calcul48"
python3 -B "$d/src/provenance_audit.py"
python3 -B "$d/src/verify_independent.py"
for f in "$work"/calcul48/*.json
do
  cmp "$f" "$d/results/$(basename "$f")" || exit 1
done
```

## Phase 49

Le [lanceur Java isolé](../tools/replay_ctts.py) crée un répertoire de compilation neuf et utilise le JDK indiqué. Il conserve les paramètres historiques. Les trois vérificateurs Python fonctionnent aussi sans JDK. L’outil de préparation rétablit les six fichiers ZL et IT requis dans les dossiers voisins et le fichier compressé de phase 10 avec son index. Ces copies ne constituent pas une restauration intégrale de ces autres phases.

```sh
work="$(mktemp -d)"
python3 -B tools/restore_phases.py stage 49 "$work/p49" --download
d="$work/p49/voynich_phase49"
python3 -B "$d/src/verify_independent.py"
python3 -B "$d/src/verify_selection.py"
python3 -B "$d/src/verify_manuscript.py"
python3 -B tools/replay_ctts.py "$work/p49" --jdk-bin "$JAVA_HOME/bin"
```

Définir `JAVA_HOME` pour Temurin 25.0.1 avant la dernière ligne. **11 classes, 8 sorties de calibration, 16 sorties de comparaison et deux inventaires de calcul identiques**. Les huit clés témoins sont retrouvées. Aucun des huit candidats appliqués au manuscrit ne satisfait au filtre exploratoire de cette phase. [Résultat et limites](../voynich_phase49/RAPPORT.md).

## Phases 50 et 51

Le code tiers de Luo et collaborateurs reste hébergé chez les auteurs. La reconstruction vérifie les 103 fichiers d’origine et les quatre différences de compatibilité. [Versions](../voynich_phase51/requirements_runtime.txt) et [empreintes des quatorze paquets complémentaires](../reproduction/python_packages.json). Le rejeu du 15 décembre a utilisé Python 3.9.6, macOS ARM64, NumPy 1.26.4, pandas 1.5.3 et PyTorch 2.8.0 déjà présents. Les modules manquants ont été chargés depuis un répertoire isolé avec `PYTHONPATH`, y compris le sous-dossier `ipapy` de l’archive source. Aucun environnement vierge universel n’est certifié.

**[Phase 50](../voynich_phase50/REPRODUCTION.md).** Préparer `python3 -B tools/restore_phases.py stage 50 essai50 --download`. Dans le dossier reconstruit, la notice indique l’ordre corrigé. Le vérificateur attend les trois dossiers suffixés `_1`. Produire ces essais dans une copie neuve avant de les vérifier. Il relit les poids locaux avec PyTorch, donc ne jamais lui fournir des poids provenant d’un tiers. Les 27 fichiers des anciens essais, dont les checkpoints et les journaux, restent hors de la copie publique. Les trois essais artificiels de cinq étapes ont réussi. Ils vérifient l’invariance des tenseurs entre interventions, sans épreuve linguistique. Les six empreintes de checkpoints et neuf chemins diffèrent du premier rapport. Les autres champs, y compris prédictions et mesures, concordent. Le prétraitement phonétique ougaritique historique reste indisponible.

**[Phase 51](../voynich_phase51/REPRODUCTION.md).** L’identifiant `b38fa082fcc9e732114a54a636a68a8e64026888` de la [fiche locale](../voynich_phase51/REGISTRATION.json) ne résout pas un commit public dans ce dépôt. Le [gel](../voynich_phase51/FREEZE.json) permet une reconstruction vérifiable sans ce commit. Sur 139 fichiers de base et 103 fichiers dérivés, 242 empreintes concordent. Les 15 fichiers IE-CoR ont été authentifiés par identité de blob, taille et SHA-256. Les cinq entrées ont été régénérées à l’identique à partir du parseur. Les dix tests de l’évaluateur et les deux partitions passent. **Aucun entraînement de phase 51 n’a été relancé**. La [campagne à budget étendu](../voynich_phase51_longbudget/fin_deux_essais/RAPPORT.md) reste arrêtée à deux essais sur cinq. Aucune évaluation globale et aucune application au Voynich.

## Limites et provenance

Les [14 ZIP originaux](../reproduction/archives.csv) ont concordé avec les reçus disponibles, leurs 2 028 membres avec les copies décompressées et les manifestes correspondants. Les reçus conservés au même endroit attestent la cohérence interne. Ils ne constituent pas un horodatage ou une certification par un tiers. Les [références antérieures](PIECES_REFERENCES.md) donnent 62 contrôles de chemin et d’empreinte communs, plus une [note de sources](../voynich_phase51/research_notes/anchor_search/SOURCE_CHECKS.json) distincte et postérieure au gel.

Le [registre](../reproduction/files.csv) contient **2 272 entrées** en comptant la phase 51, dont son gel et son enregistrement. Le mode hors ligne vérifie 1 811 entrées fournies. Les 283 références téléchargeables correspondent à 178 URL distinctes testées le 15 décembre. Le service peut changer. Les deux images manuelles, les 46 images reconstruites et les 103 copies du moteur portent le total vérifié en préparation à **2 245**. Les 27 autres sont les sorties locales historiques de phase 50 décrites ci-dessus. Voir le [bilan par phase](../reproduction/replay_2026-12-15.json) et le [format technique](../reproduction/README.md).

Ces contrôles couvrent les phases 37 à 51 dans les limites précisées, plus deux recalculs ciblés. Les phases 18 à 36 n’ont pas fait l’objet de cet audit de reproduction. L’exactitude d’une interprétation linguistique et la datation des décisions ne se déduisent pas de la répétabilité d’un programme.
