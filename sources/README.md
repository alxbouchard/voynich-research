# Sources du Voynich · Data access

[Accueil](../README.md) · [Reprise scientifique](../docs/REPRISE.md) · [Agents](../AGENTS.md) · [Contribuer](../CONTRIBUTING.md) · [Bibliographie](../docs/SOURCES.md) · [Crédits](../NOTICE.md)

<a id="round-9"></a>

## Round 9 · 20 December 2026

[Offline ZIP, 1.56 MB](Voynich-Round-9-2026-12-20.zip) · [French report](../research/2026-12-20-round-9/README.md) · [English summary](../research/2026-12-20-round-9/SUMMARY_EN.md) · [Replay instructions](../research/2026-12-20-round-9/METHODS_EN.md#replay) · [Source roster](../research/2026-12-20-round-9/sources.csv) · [Manifest](../research/2026-12-20-round-9/MANIFEST.sha256)

SHA-256 of the ZIP, 1,562,795 bytes

```text
a47114227bf7cc3e93cc4eb4b0893c54919496cef2d185438926cb8ae4ad23e9
```

After extraction, enter `Voynich-Round-9`. Run `python3 -I -B replay.py --folds` with Python 3.13 to verify the archived files and reconstruct all 960 predictions and both implementations from numeric windows. No downloads, credentials or full transcriptions are needed. The results are from 80 held-out source books, with six conditions and two spelling versions each. The historical manuscript received no score.

La [liste des 107 ouvrages examinés](../research/2026-12-20-round-9/sources.csv) comprend les 19 exclusions, les huit livres de développement et les 80 de validation. Les empreintes et références permettent de repérer les éditions d’origine. Le choix des paragraphes se vérifie avec les fichiers texte séparés. Les données numériques de l’archive ont été préparées après ouverture et contrôlées par rapport aux prédictions figées.

<a id="round-8b"></a>

## Round 8B · 20 December 2026

[Download both Round 8 studies, 1.15 MB](https://raw.githubusercontent.com/alxbouchard/voynich-research/main/sources/Voynich-Round-8b-2026-12-20.zip) · [French report](../research/2026-12-20-round-8b/README.md) · [English summary](../research/2026-12-20-round-8b/SUMMARY_EN.md) · [Methods](../research/2026-12-20-round-8b/METHODS_EN.md) · [Manifest](../research/2026-12-20-round-8b/MANIFEST.sha256)

SHA-256 of [the combined ZIP](Voynich-Round-8b-2026-12-20.zip), 1,154,425 bytes

```text
b119ea30dfc99362b1d874e8c9e6b4fad1bfd97209e9e3cf44db1bf29e21724b
```

Keep the two research folders side by side. From the extracted `Voynich-Round-8b` directory, run `python3 -I -B research/2026-12-20-round-8b/replay.py` to verify the new decisions offline. The original folder supplies the frozen implementation and the records used to choose the revised threshold. The initial stop remains documented separately.

L’archive contient les deux expériences, le graphique, le PDF et les données par paire. Depuis la racine extraite, ajouter `--full --data /chemin/vers/les/transcriptions` à la commande ci-dessus pour régénérer les 800 nouveaux livres et vérifier la décision historique. [Fichiers à fournir](../research/2026-12-20-round-8b/METHODS_EN.md#offline-verification). Les originaux des deux transcriptions restent dans le dépôt.

<a id="round-8"></a>

## Round 8 · 20 December 2026

[Download only Round 8, 654 kB](https://raw.githubusercontent.com/alxbouchard/voynich-research/main/sources/Voynich-Round-8-2026-12-20.zip) · [French report](../research/2026-12-20-round-8/README.md) · [English summary](../research/2026-12-20-round-8/SUMMARY_EN.md) · [Technical method](../research/2026-12-20-round-8/METHODS_EN.md) · [Manifest](../research/2026-12-20-round-8/MANIFEST.sha256)

SHA-256 of [the Round 8 ZIP](Voynich-Round-8-2026-12-20.zip), 654,260 bytes

```text
789c9352b1ed8f1c4e1bc4c9a54f5e0b433714abae0c74556bc9ee5336d2442a
```

After extraction, open `Voynich-Round-8/README.md`. Run `python3 -I -B replay.py` in that folder to verify the 43 listed files, the predictions, the numerical decision and the post-opening tables offline. The [full replay](../research/2026-12-20-round-8/METHODS_EN.md#replay-from-the-evidence) uses the two archived input files and the Python standard library. No credentials or model access are required.

L’archive contient le bilan, les quatre procédés, les deux implémentations du calcul, les prédictions et le plan ouvert. Pour le rejeu complet hors du dépôt, placer les deux [fichiers de transcription cités dans la méthode](../research/2026-12-20-round-8/METHODS_EN.md#known-material-and-selection) dans un même dossier et ajouter `--full --data /chemin/vers/ce/dossier`. Les 800 livres sont désormais connus. Ils servent à vérifier le calcul.

<a id="round-7"></a>

## Round 7 · 20 December 2026

[Download only Round 7, 3.1 MB](https://raw.githubusercontent.com/alxbouchard/voynich-research/main/sources/Voynich-Round-7-2026-12-20.zip) · [Browse the files](../research/2026-12-20-round-7/README.md) · [English summary](../research/2026-12-20-round-7/SUMMARY_EN.md) · [Input versions and hashes](../research/2026-12-20-round-7/sources.json).

SHA-256 of [the Round 7 ZIP](Voynich-Round-7-2026-12-20.zip), 3,058,956 bytes

```text
91a9d3d10f4378298fc2ff290787e9719571465af37acfb82b46ffc52e6be702
```

After extraction, open `Voynich-Round-7/README.md`. From that folder, run `python3 -I -B verify_offline.py` with the Python 3.12 standard library. The [full replay](../research/2026-12-20-round-7/README.md#replay) uses NumPy and 14 pinned inputs. Both input paths, local files and explicit HTTPS download, reproduced all 31 result files.

Le ZIP contient le rapport illustré, le résumé anglais, l’index HTML autonome et les tables dérivées. Le [manifeste](../research/2026-12-20-round-7/MANIFEST.sha256) couvre les 60 fichiers qu’il accompagne. Les corpus bruts et les contributions privées restent exclus. Les 217 entrées du relevé source précèdent l’ajout du bilan `R7`. L’archive du 16 décembre ci-dessous est inchangée.

**Pointage du 16 décembre 2026.** [Index consultable et filtrable sur Google Sheets](https://docs.google.com/spreadsheets/d/1WkTmqKtmMefAdOCzk-jrXB_nlGRB61rrqXzjY0KlGt4/edit) · [Dossier partagé, fichiers originaux et compléments](https://drive.google.com/drive/folders/1bHdug2Ng5kM1uNuCQiDq9LqFK9kDE2hm)

**English quick start.** From the repository root, run the first block offline with Python 3.9+. Use `--json` for complete records. For one image use `jpeg` or `archive_url` and `member` in [yale.csv](yale.csv). For multispectral data use `original` in [lazarus.csv](lazarus.csv). The [Google Sheet](https://docs.google.com/spreadsheets/d/1WkTmqKtmMefAdOCzk-jrXB_nlGRB61rrqXzjY0KlGt4/edit) is a convenience view. Versioned CSV files contain the checksums. Use `tools/recover.py --available --ivtff --json` for a complete acquisition plan with expected hashes. The plan reports uncovered references too. Only `--fetch-public` fetches the small public inputs, never Drive. Supply downloaded archives by basename with `--inputs`. Use a new directory outside this repository for `--out`. A missing item or a changed digest halts the export. Never rely on a partial export after an error.

## Lire les rapports hors ligne

[ZIP sur GitHub](https://raw.githubusercontent.com/alxbouchard/voynich-research/main/sources/Voynich_reprise_217_76b96cd.zip) · [ZIP sur Drive](https://drive.google.com/file/d/1eBTsj3h_FbT_bkw25G4fz72NrpY6xYjO/view) · [Reçu JSON](reading_kit.json) · [Version source 76b96cd](https://github.com/alxbouchard/voynich-research/tree/76b96cde3c684b841defc11c6315287ea1a32547)

L’archive de 1 558 060 octets contient **215 rapports distincts pour 217 entrées**, 17 guides, 17 registres, quatre tables de S150, un index, un manifeste et des sommes de contrôle. Elle est séparée des cinq compléments d’images et de données. Elle peut être lue avec un simple éditeur de texte. Son SHA-256 est `aaf93e4314576a5cea1255ac406d6d44ffcff9116a65a52705683a6678595c43`.

1. Extraire le dossier et ouvrir `START_HERE.md`. Choisir un numéro ou rechercher une expression dans `sources/research.json`. Les entrées S158 à S160 renvoient au même rapport.
2. Lire le texte correspondant dans `reports/`. Les fichiers `.txt` conservent les octets des rapports. Les liens relatifs à l’intérieur de ces textes supposent le dépôt complet. L’index pointe vers chaque rapport à la révision citée.
3. Dans `manifest.json`, `path` désigne le texte local et `original` le chemin du dépôt. Les registres contiennent les chemins du dépôt. Les images, les outils de calcul et la plupart des données brutes sont à obtenir séparément.
4. Pour vérifier les fichiers une fois extraits, lancer `shasum -a 256 -c SHA256SUMS.txt` dans le dossier. Dans une copie Git qui contient la révision historique et le [générateur](../tools/reading_kit.py), la commande ci-dessous compare le ZIP directement aux objets Git sans exécuter de code des études.

```sh
python3 -B tools/reading_kit.py 76b96cde3c684b841defc11c6315287ea1a32547 --verify sources/Voynich_reprise_217_76b96cd.zip
```

La commande accepte aussi `--out ../nouveau.zip` pour reconstruire le dossier depuis une révision disponible localement. Selon la bibliothèque de compression, les octets de l’enveloppe ZIP peuvent différer. `--verify` compare les fichiers internes. Pour les travaux plus récents, consulter la branche principale.

## Partir d’une question, d’une page ou d’une empreinte

```sh
python3 -B tools/check_handoff.py
python3 -B tools/guide.py study 146
python3 -B tools/guide.py sources S146 --json
python3 -B tools/guide.py sources voynich.nu --json
python3 -B tools/guide.py folio f82v.44
python3 -B tools/guide.py folio f116v --json
python3 -B tools/guide.py opening f78v-f81r --json
python3 -B tools/recovery.py find atlas_regions
python3 -B tools/recover.py --omitted
```

Les deux dernières commandes consultent les références et préparent la liste d’acquisition. Aucune commande ci-dessus ne télécharge de données. `search` porte sur les résumés et reconnaît aussi des termes sur [l’ordre des pages](../docs/ORDRE_DES_PAGES.md). `opening` retrouve les marges et les assemblages déjà étudiés pour le cahier 13. `sources` accepte un identifiant exact ou un fragment d’URL ou de chemin. Seul `--json` donne toutes les lignes.

| Registre | Ce qu’il contient | Clés et précautions |
|---|---|---|
| [research.json](research.json) | 51 phases, 161 études, 5 notes antérieures et les dossiers R7, R8, R8B et R9 | `id`, `report`, `report_sha256`. Les numéros P et S sont distincts. |
| [documents.csv](documents.csv) | Protocoles, sources, notices, manifestes et méthodes repérés par leur nom | `ids` séparés par des espaces, `path`, `bytes`, `sha256`. Une ligne peut relever de plusieurs études. |
| [links.csv](links.csv) | 4 529 occurrences de liens Markdown correspondant à 2 700 URL distinctes | `cited_in` et `line` indiquent le contexte. Les URL citées ne sont pas toutes vérifiées. Les liens privés, Drive et certains paramètres sont exclus. |
| [references.csv](references.csv) | 22 697 couples fichier–URL dans 364 fichiers JSON, CSV et TSV, soit 13 823 URL distinctes | `first` est un pointeur JSON RFC 6901 ou `RnCm`, en comptant lignes logiques et colonnes à partir de 1, en-têtes compris. `occurrences` donne le nombre de fois que la valeur est citée dans ce fichier. |
| [commands.csv](commands.csv) | 1 164 appels explicites de scripts Python dans les notes étudiées | `cited_in`, `line`, `program`, `lookup` et `resolved_path`. Le repérage ne lance aucun programme. |
| [ivtff.csv](ivtff.csv) | 8 versions de transcriptions comparées aux empreintes du [registre antérieur](../research/2026-11-18-consignes-de-couleur/inventaire/REGISTRE.json) | `header` contient l’alphabet. `local` indique ZL et IT incluses. Plusieurs fichiers sont apparentés. |
| [yale.csv](yale.csv) | 213 vues JPEG, couvertures comprises | `oid`, `canvas`, `candidate_folios`, `jpeg` et `member`. Les empreintes concernent les JPEG d’archive. Les liens `tiff_url` ne certifient aucun téléchargement. |
| [lazarus.csv](lazarus.csv) | 479 objets du fonds multispectral, 478 contenus distincts | Utiliser `original` pour identifier un objet. `mirror`, `archive` et `member` repèrent les copies. Les deux fichiers `f71r_PSC.jpg` ont des identifiants différents et le même contenu. |
| [regions.csv](regions.csv) | 50 recadrages documentés avec coordonnées et empreintes | Consulter `reference` et `row` avant usage. Les positions ne sont pas des traductions. [Méthode et erreurs de cadrage](REGIONS.md). |
| [drive.csv](drive.csv) · [zip.csv](zip.csv) | Les 10 fichiers de référence et les 294 entrées des 7 ZIP initiaux | Liens directs par fichier, chemin interne exact, taille et SHA-256. |
| [supplements.csv](supplements.csv) · [supplement_zip.csv](supplement_zip.csv) | Les cinq compléments et les 168 entrées des quatre nouveaux ZIP, notices comprises | Les empreintes des fichiers historiques sont indépendantes de celles des nouveaux conteneurs. |
| [external.csv](external.csv) | 15 petits fichiers externes vérifiés auprès des sources citées | Lien d’origine, version par empreinte, attribution et date. Pas de redistribution automatique. |
| [acquisition.json](acquisition.json) | Plan complet de retrait des fichiers disponibles et des huit éditions IVTFF | `sources` donne les liens, tailles et empreintes. `outputs` associe chaque chemin de sortie à sa source et à son membre de ZIP éventuel. |
| [missing.csv](missing.csv) | 214 chemins sans copie vérifiée, pour 220 références de fichiers et 212 empreintes | `ids`, `reports` et `references` relient chaque pièce au travail concerné. Les 15 journaux marqués `private_log` doivent rester privés. [Vérifier une ancienne copie](../CONTRIBUTING.md#verifier-une-copie). |
| [recovery.csv](recovery.csv) · [commits_23_36.csv](commits_23_36.csv) | Chemins recherchés, copies, manques et commits non résolus | Voir la portée précise en fin de page. |

Les deux registres de liens réunissent **15 245 URL distinctes**. Une citation atteste la présence d’une référence, sans garantir sa disponibilité aujourd’hui. Les fichiers structurés sont parcourus par valeurs complètes. Des URL incluses dans des phrases ou du code peuvent donc manquer. La table de reproduction est reliée à chaque phase concernée.

Le relevé des commandes recherche les appels littéraux de type `python3 -B script.py` dans les fichiers Markdown des dossiers indexés, hors sources tierces. Pour 1 054 appels, le chemin est présent (`in_tree`). Trois autres demandent de contrôler le répertoire de lancement (`nearby_check_cwd`). Cinq proviennent du [programme externe de S132](../research/2026-12-15-racines-et-table/METHODS.md#L23-L31). Les 85 appels `unresolved` concernent 66 couples identifiant–nom de programme, répartis sur 24 entrées. Par exemple, `python3 -B tools/guide.py sources S7` indique les deux programmes cités dans cette étude. Un chemin non résolu ne suffit pas à prouver la disparition du script. Les appels dynamiques et les modules importés ne sont pas couverts.

## Obtenir une image et sa transcription

Pour `f82v.44`, le [JPEG Yale](https://collections.library.yale.edu/iiif/2/1006223/full/full/0/default.jpg) est la vue 150, identifiant 1006223. [Lire l’exemple commenté](../docs/REPRISE.md). Pour retrouver exactement les octets utilisés, télécharger [l’archive Yale 01](https://drive.google.com/file/d/1iia43JtozjmfTjCs8jQUSY0omo5oUhil/view) puis lancer la commande suivante. Dans tous les exemples, `../inputs` désigne un dossier de téléchargements préparé par le lecteur.

```sh
python3 -B tools/verify_sources.py ../inputs/Voynich_Yale_images_01.zip \
  --member yale/images/150_82v.jpg --out ../f82v.jpg
```

L’outil vérifie l’archive et ses entrées. La destination doit être un fichier neuf. Pour les transcriptions supplémentaires, on peut fournir les six fichiers absents avec `--inputs ../inputs` à la place de `--fetch-public`.

```sh
python3 -B tools/recover.py --ivtff --fetch-public --out ../editions
python3 -B tools/guide.py folio f82v.44 --editions ../editions --json
```

`folio` rapproche les identifiants IVTFF littéraux, sans réaligner les alphabets ni décider quelles lignes correspondent physiquement. Les lignes vides restent vides. Pour un dépliant comme `f70v1`, vérifier le panneau sur l’image. Trois premiers cadrages de P31 sont explicitement écartés par `wrong_region_do_not_read`. Les reprises après comparaison portent `exploratory_after_comparison`. Les aperçus IIIF ne remplacent pas les pixels d’archive.

## Ce qui a été contrôlé sur Drive

Les sept ZIP et le [fac-similé Yale](https://collections.library.yale.edu/catalog/2002046) ont été contrôlés sur les fichiers téléchargés. Les tailles, empreintes et contenus des ZIP sont consignés. Les deux fichiers de [l’inventaire TIFF](https://drive.google.com/drive/folders/1Gn8oDKJysvCLFFJiTrT9KulauvKLIvx_) ont été comparés ligne par ligne.

Le [fonds Lazarus](https://drive.google.com/drive/folders/1mNQGKQDSCR4M_c2M2JrsU5soghvYwMig) expose 428 TIFF bruts, 13 TIFF traités, 6 TIFF Lab, 25 JPEG traités, 6 JPEG RVB et une notice. Les métadonnées de taille et de SHA-256 concordent pour **429 sur 429 TIFF** de l’inventaire historique. La vérification de ces 429 références utilise les métadonnées du fournisseur. Elle ne suppose pas que tous les TIFF ont été téléchargés.

Le Drive du projet contient 113 copies individuelles et 26 dans les ZIP, avec trois recouvrements. Cela représente 136 des 429 TIFF. Les **293 autres** restent directement accessibles à la source via `original`, sans dupliquer 29 476 929 290 octets. Le registre comprend aussi les 12 TIFF traités et les 6 TIFF Lab hors de cet inventaire. Pour chaque utilisation, indiquer le folio, **Beinecke Rare Book & Manuscript Library MS 408**, **The Lazarus Project and The Chester F. Carlson Center for Imaging Science at Rochester Institute of Technology** et consulter la [notice originale](https://drive.google.com/file/d/1nzKNlV2BqCEz3VvheAFZ_4IULFwLExng/view).

Pour le lot initial complet, placer les dix fichiers de `drive.csv` sous leurs noms d’origine. Les deux inventaires doivent être à la racine ou dans `Voynich_TIFF/`, en un seul exemplaire. Un contrôle de dossier couvre ces dix fichiers. Vérifier séparément les cinq compléments ou un TIFF isolé en passant leurs chemins.

```sh
python3 -B tools/verify_sources.py ../inputs
python3 -B tools/verify_sources.py ../inputs --pixels
python3 -B tools/verify_sources.py ../inputs/Voynich_regions_P08_P14_P16_P31.zip \
  ../inputs/f116v_native_roi_22bands.npz ../inputs/Voynich_figures_et_tables_P02_P06-P10_P17.zip \
  ../inputs/Voynich_planches_P40-P42_P44-P46.zip ../inputs/Voynich_edition_critique_P30.zip
```

`--pixels` demande Pillow et NumPy et contrôle 14 recadrages P31 et 22 bandes P17. Ce contrôle d’intégrité ne corrige pas les erreurs de localisation.

## Retrouver les pièces des phases 1 à 17

Les trois premiers compléments du Drive contiennent les pièces des phases 1 à 17. Les deux autres concernent les phases 30 et 40 à 46.

- [50 PNG des phases 8, 14, 16 et 31](https://drive.google.com/file/d/1iV_L0Y-IjDTqXpoeD3DOr9HCvJuWoO4C/view) avec [coordonnées et limites](REGIONS.md).
- [Matrice de f116v, 22 bandes](https://drive.google.com/file/d/1NoC7KxeJpUhLnyewvAZOYzvcqv0mAJgW/view) avec [code de reconstruction](../tools/rebuild_regions.py).
- [43 figures, planches et tables des phases 2, 6 à 10 et 17](https://drive.google.com/file/d/1k_EzIyi6M0B2XIOR6dutlgfocJMkn-lC/view) avec [procédure de restitution](DERIVATIVES.md).

Pour `--omitted`, placer dans `../inputs` ces trois compléments, les deux archives Yale JPEG et `Voynich_multispectral_et_analyses_01.zip`. La commande sans autre option donne les liens et les noms précis. Les 14 petits fichiers publics requis peuvent être placés à côté ou obtenus explicitement par HTTPS.

```sh
python3 -B tools/recover.py --omitted
python3 -B tools/recover.py --omitted --inputs ../inputs --fetch-public
python3 -B tools/recover.py --omitted --inputs ../inputs --fetch-public --out ../restored
```

Le deuxième appel vérifie sans exporter. Le dernier écrit uniquement des fichiers dont les empreintes correspondent, dans un dossier neuf qui doit être extérieur au dépôt. En cas d’échec, considérer toute sortie comme partielle. L’[inventaire des omissions](../artifacts/omitted_binary_assets.json) comporte 148 références. **133 sont restituables**, soit 128 chemins et 119 SHA-256 distincts. Les 15 références restantes sont des journaux `.log` non récupérés. L’export ne réexécute aucune expérience et ne reconstruit pas la totalité des archives de session.

## Phases suivantes et lacunes

- [Édition critique P30 sur Drive](https://drive.google.com/file/d/1ZypLVLEXvn7HFD0DJu8kBUxXY57GnGCn/view) avec les trois images de f1r, f116v et f70v2, les variantes, leurs sources et une fiche de relecture. [Correction des dimensions](EDITION.md). Les JPEG décrits comme natifs sont réduits. Leurs octets concordent exactement avec les empreintes archivées de P30.
- [Planches de P40 à P42 et P44 à P46 sur Drive](https://drive.google.com/file/d/1lQU_9NMsx9_lEVotYhDTmzveSFtQV6o9/view) avec les coordonnées et les crédits. Les [46 images](PANELS.md) représentent 45 contenus distincts. L’aperçu `1006251_overview.png` est commun à P45 et P46.

```sh
python3 -B tools/verify_sources.py ../inputs/Voynich_planches_P40-P42_P44-P46.zip \
  --member voynich_phase44/evidence/A_left.png --out ../A_left.png
python3 -B tools/rebuild_edition.py ../inputs
python3 -B tools/rebuild_panels.py ../inputs
```

Le premier appel demande uniquement la bibliothèque standard. Les deux autres sont facultatifs et reconstruisent les fichiers en mémoire à partir des images des ZIP initiaux. Les versions des bibliothèques d’image sont indiquées dans chaque notice.

**P18–22.** Les cinq dossiers correspondent à [la révision indiquée par Tyler Harris dans la PR 9](https://github.com/alxbouchard/voynich-research/tree/7542c393ad441383c0d9957a1eee999682ba1f03). Voir [les arbres, manifestes et différences avec l’édition précédente](../reproduction/phase18-22.json). Les cinq manifestes couvrent 1 314 entrées. Dix documents qui avaient reçu des corrections éditoriales sont revenus à leurs octets d’origine. Certains liens et exemples de chemins sont historiques. Utiliser [l’index actuel](../docs/PHASES.md) pour naviguer. Les solveurs n’ont pas été relancés pour cette restauration.

**P23–36.** Le dépôt conserve des rapports et une partie des entrées. Les [sources de Timm](../voynich_phase24/vendor/timm/source) et les [trois fichiers Manzoni et Perseus](../voynich_phase28/sources) correspondent aux empreintes attendues. Apulée comporte un saut de ligne de plus que la version amont, comme documenté dans [NOTICE](../NOTICE.md). L’[édition archivée d’Austen](../voynich_phase24/sources/austen_1342.txt) correspond à l’empreinte de P24. Deux versions plus récentes de Gutenberg 1342 examinées avaient des octets différents. Les [témoins préparés](../voynich_phase28/data/source_texts) de Manzoni et d’Apulée ont été reconstitués à partir des livres archivés et vérifiés contre les deux inventaires P28 et P29. On peut extraire une copie de Manzoni pour P29 hors de Git.

Dans [P29](../voynich_phase29/sources/README.md), les seize fichiers de texte clair et chiffré des quatre cas déjà connus sont vérifiables. Les quatre `truth.json` manquent. Les [inventaires](recovery.csv) de P24 et P29 comptent respectivement 47 références de fichiers récupérables sur 55 et 27 sur 43.

```sh
python3 -B tools/rebuild_texts.py
python3 -B tools/restore_controls.py
python3 -B tools/recover.py voynich_phase29/sources/manzoni.txt --out ../phase29
python3 -B tools/recovery.py find voynich_phase24/src
```

Dans les six inventaires figés examinés, 29 chemins distincts sous `src/` sont encore sans copie vérifiée. Le catalogue `voynich_phase26/data/atlas_regions.json` reste à retrouver. Les 19 identifiants de révision de projet [contrôlés sur GitHub](commits_23_36.csv) n’ont pas été résolus à la date indiquée. La réponse HTTP 422 ne prouve pas que les fichiers sont perdus.

**P37–51.** Utiliser la [procédure de rejeu par phase](../docs/REPRODUCTION_37_51.md) et le [registre des dépendances](../reproduction/files.csv). L’audit d’intégrité et un entraînement complet répondent à des questions différentes.

### Lire le registre de restitution

`recovery.csv` réunit **588 références** provenant de [210 notices](../docs/PIECES_REFERENCES.md), des 148 omissions initiales et de 230 entrées `files` de six inventaires des phases 24, 25, 27, 28 et 29. Cinq références sont des répertoires. Les 583 références de fichiers correspondent à 517 empreintes distinctes. Le périmètre est borné à ces inventaires. Certaines dépendances, notamment les acquisitions spécifiques aux études, figurent uniquement dans les rapports et leurs manifestes.

`status` décrit le chemin demandé. Même si celui-ci est `missing`, `location` peut désigner une copie vérifiée ailleurs. `storage` distingue un fichier au chemin attendu, une copie, une décompression et un segment d’archive. Pour cette édition, en comptant chaque référence une seule fois et en privilégiant les octets de Git, on obtient les catégories suivantes.

| Meilleure piste disponible | Nombre de références de fichiers |
|---|---:|
| Octets vérifiés dans le dépôt, dont 98 au chemin demandé | 151 |
| ZIP du Drive initial | 54 |
| Cinq compléments du Drive | 132 |
| Fichiers publics externes contrôlés | 26 |
| Aucune voie identifiée dans ces sources | 220 |

Le registre offre une voie de restitution pour **363 références sur 583**, soit **353 chemins et 305 contenus distincts**. Les 220 références de fichiers sans voie vérifiée représentent 214 chemins et 212 empreintes. Le [PDF de Caspari et Faccini](https://pure.mpg.de/rest/items/item_3644902_2/component/file_3644903/content) et deux documents déjà décrits dans [files.csv](../reproduction/files.csv) complètent les quinze fichiers de [external.csv](external.csv). Les 151 références disponibles dans Git, toutes phases confondues, et les 133 omissions récupérables de P1 à P17 désignent deux ensembles différents.

### Préparer un export complet du périmètre récupérable

```sh
python3 -B tools/recover.py --available --ivtff --json
python3 -B tools/recover.py --available --ivtff --inputs ../inputs --fetch-public
python3 -B tools/recover.py --available --ivtff --inputs ../inputs --fetch-public --out ../material
```

La première commande restitue hors ligne [le JSON directement consultable](acquisition.json). Elle liste les sources à fournir, leurs tailles et empreintes, les sorties prévues et le nombre de références hors couverture. Mettre les huit fichiers `supply_locally` dans `../inputs` sous les noms indiqués. Il s’agit des deux ZIP Yale, de l’archive multispectrale et des cinq compléments. Les 24 petits fichiers `opt_in_https` peuvent être fournis dans le même dossier pour fonctionner sans `--fetch-public`. Le total de ces 32 entrées est de 1 290 165 195 octets. Les huit éditions IVTFF ajoutent huit chemins aux 353, soit **361 sorties pour 311 empreintes distinctes**. Le dossier de lecture figé à `76b96cd` conserve le plan antérieur à la restauration des témoins P24 et P29. Pour télécharger les sources, utiliser [la version courante du plan](acquisition.json). Chaque sortie est vérifiée sur ses propres octets. Aucune archive entière de session ni programme de recherche n’est exécuté.

Ces nombres portent sur les références, avec réemplois. Les liens vers les sources et les membres de ZIP aident à retrouver les fichiers. Le lecteur doit encore contrôler les octets récupérés. Les archives de session indiquées par `source_archive_phase` ou `source_member` sont des pistes de provenance. Leur disponibilité publique n’est pas garantie. [Signaler une source retrouvée ou un lien défectueux](https://github.com/alxbouchard/voynich-research/issues/new?template=missing-source.md).
