# Sources du Voynich · Data access

[Accueil](../README.md) · [Reprise scientifique](../docs/REPRISE.md) · [Agents](../AGENTS.md) · [Contribuer](../CONTRIBUTING.md) · [Bibliographie](../docs/SOURCES.md) · [Crédits](../NOTICE.md)

**Pointage du 16 décembre 2026.** [Index consultable et filtrable sur Google Sheets](https://docs.google.com/spreadsheets/d/1WkTmqKtmMefAdOCzk-jrXB_nlGRB61rrqXzjY0KlGt4/edit) · [Dossier partagé, fichiers originaux et compléments](https://drive.google.com/drive/folders/1bHdug2Ng5kM1uNuCQiDq9LqFK9kDE2hm)

**English quick start.** From the repository root, run the first block offline with Python 3.9+. Use `--json` for complete records. For one image use `jpeg` or `archive_url` and `member` in [yale.csv](yale.csv). For multispectral data use `original` in [lazarus.csv](lazarus.csv). The [Google Sheet](https://docs.google.com/spreadsheets/d/1WkTmqKtmMefAdOCzk-jrXB_nlGRB61rrqXzjY0KlGt4/edit) is a convenience view. Versioned CSV files contain the checksums. `tools/recover.py` prints a plan before any download. Only `--fetch-public` fetches the small public inputs, never Drive. Supply downloaded archives by basename with `--inputs`. Use a new directory outside this repository for `--out`. A missing item or a changed digest halts the export. Never rely on a partial export after an error.

## Partir d’une question, d’une page ou d’une empreinte

```sh
python3 -B tools/check_handoff.py
python3 -B tools/guide.py study 146
python3 -B tools/guide.py sources S146 --json
python3 -B tools/guide.py sources voynich.nu --json
python3 -B tools/guide.py folio f82v.44
python3 -B tools/guide.py folio f116v --json
python3 -B tools/recovery.py find atlas_regions
python3 -B tools/recover.py --omitted
```

Les deux dernières commandes consultent les références et préparent la liste d’acquisition. Aucune commande ci-dessus ne télécharge de données. `search` porte sur les résumés. `sources` accepte un identifiant exact ou un fragment d’URL ou de chemin. Seul `--json` donne toutes les lignes.

| Registre | Ce qu’il contient | Clés et précautions |
|---|---|---|
| [research.json](research.json) | 51 phases, 161 études, 5 notes complémentaires | `id`, `report`, `report_sha256`. Les numéros P et S sont distincts. |
| [documents.csv](documents.csv) | Protocoles, sources, notices, manifestes et méthodes repérés par leur nom | `ids` séparés par des espaces, `path`, `bytes`, `sha256`. Une ligne peut relever de plusieurs études. |
| [links.csv](links.csv) | 4 420 occurrences de liens Markdown correspondant à 2 646 URL distinctes | `cited_in` et `line` indiquent le contexte. Les URL citées ne sont pas toutes vérifiées. Les liens privés, Drive et certains paramètres sont exclus. |
| [ivtff.csv](ivtff.csv) | 8 versions de transcriptions comparées aux empreintes du [registre antérieur](../research/2026-11-18-consignes-de-couleur/inventaire/REGISTRE.json) | `header` contient l’alphabet. `local` indique ZL et IT incluses. Plusieurs fichiers sont apparentés. |
| [yale.csv](yale.csv) | 213 vues JPEG, couvertures comprises | `oid`, `canvas`, `candidate_folios`, `jpeg` et `member`. Les empreintes concernent les JPEG d’archive. Les liens `tiff_url` ne certifient aucun téléchargement. |
| [lazarus.csv](lazarus.csv) | 479 objets du fonds multispectral, 478 contenus distincts | Utiliser `original` pour identifier un objet. `mirror`, `archive` et `member` repèrent les copies. Les deux fichiers `f71r_PSC.jpg` ont des identifiants différents et le même contenu. |
| [regions.csv](regions.csv) | 50 recadrages documentés avec coordonnées et empreintes | Consulter `reference` et `row` avant usage. Les positions ne sont pas des traductions. [Méthode et erreurs de cadrage](REGIONS.md). |
| [drive.csv](drive.csv) · [zip.csv](zip.csv) | Les 10 fichiers de référence et les 294 entrées des 7 ZIP initiaux | Liens directs par fichier, chemin interne exact, taille et SHA-256. |
| [supplements.csv](supplements.csv) · [supplement_zip.csv](supplement_zip.csv) | Les trois compléments et les 97 entrées des deux nouveaux ZIP, notices comprises | Les empreintes des fichiers historiques sont indépendantes de celles des nouveaux conteneurs. |
| [external.csv](external.csv) | 15 petits fichiers externes vérifiés auprès des sources citées | Lien d’origine, version par empreinte, attribution et date. Pas de redistribution automatique. |
| [recovery.csv](recovery.csv) · [commits_23_36.csv](commits_23_36.csv) | Chemins recherchés, copies, manques et commits non résolus | Voir la portée précise en fin de page. |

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

Pour le lot initial complet, placer les dix fichiers de `drive.csv` sous leurs noms d’origine. Les deux inventaires doivent être à la racine ou dans `Voynich_TIFF/`, en un seul exemplaire. Un contrôle de dossier couvre ces dix fichiers. Vérifier séparément les trois compléments ou un TIFF isolé en passant leurs chemins.

```sh
python3 -B tools/verify_sources.py ../inputs
python3 -B tools/verify_sources.py ../inputs --pixels
python3 -B tools/verify_sources.py ../inputs/Voynich_regions_P08_P14_P16_P31.zip \
  ../inputs/f116v_native_roi_22bands.npz ../inputs/Voynich_figures_et_tables_P02_P06-P10_P17.zip
```

`--pixels` demande Pillow et NumPy et contrôle 14 recadrages P31 et 22 bandes P17. Ce contrôle d’intégrité ne corrige pas les erreurs de localisation.

## Retrouver les pièces des phases 1 à 17

Les trois compléments déposés sur Drive correspondent aux empreintes historiques.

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

**P18–22.** Les cinq dossiers correspondent à [la révision indiquée par Tyler Harris dans la PR 9](https://github.com/alxbouchard/voynich-research/tree/7542c393ad441383c0d9957a1eee999682ba1f03). Voir [les arbres, manifestes et différences avec l’édition précédente](../reproduction/phase18-22.json). Les cinq manifestes couvrent 1 314 entrées. Dix documents qui avaient reçu des corrections éditoriales sont revenus à leurs octets d’origine. Certains liens et exemples de chemins sont historiques. Utiliser [l’index actuel](../docs/PHASES.md) pour naviguer. Les solveurs n’ont pas été relancés pour cette restauration.

**P23–36.** Le dépôt conserve des rapports et une partie des entrées. Les [sources de Timm](../voynich_phase24/vendor/timm/source) et les [trois fichiers Manzoni et Perseus](../voynich_phase28/sources) correspondent aux empreintes attendues. Apulée comporte un saut de ligne de plus que la version amont, comme documenté dans [NOTICE](../NOTICE.md). Deux versions actuelles de [Gutenberg 1342](https://www.gutenberg.org/ebooks/1342) diffèrent du fichier Austen de P24. Aucune n’a été substituée à l’original. On peut extraire une copie de Manzoni pour P29 hors de Git.

```sh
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
| Octets vérifiés dans le dépôt, dont 75 au chemin demandé | 127 |
| ZIP du Drive initial | 54 |
| Trois compléments du Drive | 98 |
| Fichiers publics externes contrôlés | 22 |
| Autre piste dans les inventaires de reproduction, à vérifier | 35 |
| Aucune voie identifiée dans ces sources | 247 |

Ces nombres portent sur les références, avec réemplois. Les liens vers les sources et les membres de ZIP aident à retrouver les fichiers. Le lecteur doit encore contrôler les octets récupérés. Les archives de session indiquées par `source_archive_phase` ou `source_member` sont des pistes de provenance. Leur disponibilité publique n’est pas garantie. [Signaler une source retrouvée ou un lien défectueux](https://github.com/alxbouchard/voynich-research/issues/new?template=missing-source.md).
