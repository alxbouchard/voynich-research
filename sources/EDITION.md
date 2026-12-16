# Trois témoins de la phase 30 · Three image witnesses

[Étude d’origine](https://github.com/alxbouchard/voynich-research/tree/main/voynich_phase30) · [Édition critique](https://github.com/alxbouchard/voynich-research/blob/main/voynich_phase30/critical_edition/EDITION_CRITIQUE.md) · [Provenance](https://github.com/alxbouchard/voynich-research/blob/main/voynich_phase30/critical_edition/IMAGE_PROVENANCE.json)

**Crédit pour chaque vue** — Beinecke Rare Book & Manuscript Library MS 408, Yale University, avec le folio indiqué.

| Feuillet | Source Yale | Fichier du dossier `voynich_phase30/critical_edition/images` | Dimensions en pixels |
|---|---|---|---|
| f1r | [1006076](https://collections.library.yale.edu/iiif/2/1006076/full/full/0/default.jpg) | `f1r.jpg` | 2 972 × 3 766 → 1 263 × 1 600 |
| f116v | [1006277](https://collections.library.yale.edu/iiif/2/1006277/full/full/0/default.jpg) | `f116v.jpg` | 2 686 × 3 697 → 1 162 × 1 600 |
| f70v2 | [1006200](https://collections.library.yale.edu/iiif/2/1006200/full/full/0/default.jpg) | `f70v2.png` | 3 945 × 3 772 → 1 255 × 1 200 |

**Correction de provenance, 16 décembre 2026.** Les deux JPEG étaient présentés comme des vues natives inchangées dans le champ `kind`. Ils sont identiques aux copies de travail attendues par P30. Tous les trois sont des versions réduites des images Yale archivées dans les deux ZIP du projet. Pour une mesure, repartir des images sources et vérifier leurs coordonnées. En particulier, le nom de fichier f70v2 suit le dossier historique. Le libellé du canevas Yale est « 70v (part) ». Le rapprochement avec une inscription de mois reste une hypothèse de lecture.

Les trois fichiers obtenus ont les tailles et SHA-256 de P30. Les paramètres ont été retrouvés après comparaison avec les empreintes, sans nouvelle lecture du texte. L’édition livrée dans le ZIP reprend la copie publique avec trois liens relatifs rétablis vers les fichiers inclus. Les notices, variantes, empreintes et la fiche vierge sont conservées. Un lecteur souhaitant proposer une lecture indépendante doit partir des originaux et de la fiche vierge avant de consulter les variantes.

## Reproduction

Use the [rebuild script](https://github.com/alxbouchard/voynich-research/blob/main/tools/rebuild_edition.py) from the repository root with Pillow 12.2.0 and the unmodified `Voynich_Yale_images_01.zip` and `Voynich_Yale_images_02.zip`. The two JPEGs are reduced facsimiles even though the metadata calls them native. Use the original hashes in `original_source_sha256` for the larger images and `sha256` for the reduced copies. Matching hashes authenticate the copies only. No independent reading is implied.

```sh
python3 -B tools/rebuild_edition.py ../inputs
python3 -B tools/rebuild_edition.py ../inputs --out ../Voynich_edition_critique_P30.zip
python3 -B tools/verify_sources.py ../Voynich_edition_critique_P30.zip
```

The reconstruction uses bicubic Pillow thumbnails bounded by 1,600 × 1,600 for JPEG (quality 94, default subsampling, no optimization) and 1,255 × 1,200 for PNG. The original run's exact instructions are unknown. These settings reproduce the archived output bytes.
