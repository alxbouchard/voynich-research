# Round 7 · Ce que la ligne révèle

**20 décembre 2026 · Les recherches de traduction s’arrêtent avec les données actuelles.** Aucun mot du Voynich n’a reçu de sens vérifié dans ce projet. L’écriture présente deux régularités que les prochaines explications devront prendre en compte.

[English summary](SUMMARY_EN.md) · [Rapport illustré, 8 pages](Voynich-Round-7-2026-12-20.pdf) · [Analyse technique en anglais](METHODS_EN.md) · [Protocole](PROTOCOL.md) · [Sources et crédits](ORIGINS.md)

## Une ligne se termine. Le paragraphe continue-t-il ?

Dans le groupe B de Currier, on a comparé **1 438 lignes suivies d’une autre ligne du même paragraphe** à **399 fins de paragraphe**. On observe si le texte continue. La raison exacte du retour à la ligne reste inconnue.

| Finales transcrites `m` ou `g` | Le paragraphe continue | Le paragraphe se termine | Écart ajusté |
|---|---:|---:|---:|
| ZL | 24,64 % | 8,37 % | +16,26 points |
| IT | 24,69 % | 8,11 % | +16,58 points |

Les taux tiennent compte des 67 panneaux qui fournissent les deux types de ligne, parmi 78 examinés. Les écarts sont calculés avant arrondi. Les lettres sont des conventions graphiques, sans valeur phonétique établie. Les deux éditions décrivent les mêmes pages. La tendance se retrouve sur 17 des 19 bifeuillets comparables. En retirant le cahier T, elle descend à +9,46 et +10,45 points.

Un procédé de copie et de variation locale, dans sa version 4, atteint au maximum **+6,19 points en 100 simulations**. Ce procédé précis rend mal compte de l’écart. Une imitation plus élaborée reste envisageable. Le contraste était déjà visible dans [la fiche 21](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869617096). Ce tour compare les deux régularités sur une même sélection de lignes et de livres simulés, à panneau comparable, puis retire chaque bifeuillet et chaque cahier à tour de rôle.

## Un effet entre mots voisins

Sur les cas appariés à l’intérieur des lignes, à graphie restante identique et sur le même panneau, les débuts `o` ou `qo` sont plus fréquents après une finale `n` qu’après `l`. Les **13 bifeuillets comparables sur 13** donnent le même sens dans les deux éditions. Le nombre de cas appariés reste insuffisant dans 54 des 100 simulations et dans le sous-ensemble des bifeuillets pairs. Nous retenons l’association. La comparaison avec le procédé reste ouverte.

[Décisions et seuils](results/B/decisions.json) · [Tableaux de calcul](results/B/effects.csv) · [Retrait de pages et de cahiers](results/B/sensitivity.csv) · [Résultats par bifeuillet](results/C/by_sheet.csv)

## Pourquoi nous nous arrêtons

Notre méthode reconnaît 63 des 72 textes témoins porteurs de sens, mais range aussi 13 des 35 pseudo-textes dans cette catégorie. Sur des blocs de 160 unités et avec d’autres mesures, elle en confond 15 sur 30. Dans une comparaison distincte, elle ne retrouve que 7 des 15 textes en langue construite avec les mesures publiées. Les règles fixées avant le calcul conduisent à **ne donner aucun classement au Voynich**. [Contrôles](results/A/decisions.json)

Notre hypothèse de travail est que les scribes suivaient des conventions sensibles au voisinage et à la place dans la ligne. Le choix entre langue naturelle, langue construite et imitation demeure ouvert. Une notation professionnelle et une fonction de prestige pourraient coexister avec plusieurs de ces possibilités. Les traces graphiques seules ne révèlent pas l’intention des auteurs.

Une source indépendante solidement reliée au manuscrit, par exemple un exemplaire annoté, pourrait conduire à des prédictions précises sur des passages réservés. Une nouvelle comparaison de procédés devrait d’abord distinguer des exemples connus gardés à part. [Cinq hypothèses et conditions de reprise](results/D/hypotheses.csv)

## Parcourir les travaux

- Télécharger le [fichier HTML autonome](Voynich-Round-7-2026-12-20.html) avec le bouton de téléchargement de GitHub puis l’ouvrir dans un navigateur. Les recherches, filtres et comparaisons fonctionnent hors ligne. [Version CSV](results/D/index.csv).
- Le relevé des fiches 12 à 21 est arrêté au **20 décembre 2026 à 02 h 35 UTC**. Les 46 comptes rendus retenus s’ajoutent aux 217 entrées du catalogue d’origine, qui renvoient à 215 rapports distincts. Les contributions ultérieures restent hors de ce périmètre.
- Les empreintes des rapports ont été contrôlées. Seuls les calculs indiqués dans la méthode ont été rejoués. Certaines dates internes dépassent celle du relevé. Les références pointent donc vers les fichiers de la [révision étudiée](https://github.com/alxbouchard/voynich-research/tree/816e49d80f5451d258511b551060feb070ea9d41).
- Le protocole du Round 7 a été fixé localement après consultation des études antérieures et avant les nouveaux décomptes. Les résultats antérieurs étaient connus. Il reste à obtenir une vérification indépendante.

<a id="replay"></a>

## Audit trail and replay

Use a fresh extraction. Run the following commands from the directory containing this file with Python assertions enabled. The reference environment used Python 3.12.16 and NumPy 2.3.5. The first command needs only the Python standard library. The full run needs NumPy installed in the selected Python environment. The scripts do not install anything.

### Offline checks

```sh
python3 -I -B verify_offline.py
```

This checks [MANIFEST.sha256](MANIFEST.sha256), recalculates 536 row decisions across the views, checks the matched contrasts using the included counts, and verifies links between local records. File hashes detect changes relative to this copy. The manifest has no external signature. Book-level and subgroup comparisons share data. A repeated calculation cannot supply new historical evidence.

### Rebuild all 31 result files

Choose one command. Each requires a new destination in an existing parent directory. Use [sources.json](sources.json) for the 14 filenames, exact URLs and SHA-256 values. Both local replay and the optional download mode reproduced all 31 outputs. Download mode needs direct HTTPS access to raw.githubusercontent.com and rejects redirects. The pin for research.json is the earlier catalogue, before this report was added.

```sh
python3 -I -B full_replay.py ../round7-replay --inputs ../sources14
```

Alternatively, to request the pinned data explicitly,

```sh
python3 -I -B full_replay.py ../round7-download --download
```

The replay runs the offline checks first, constructs a separate output tree, checks all input hashes and compares the delivered and recomputed files. CSV or JSON numbers may differ within 1e-9 absolute or relative tolerance. The compressed table is compared after decompression. This does not rerun the historical experiments summarized in the index. After the local replay, optionally verify the 215 report hashes against a copy of the project at revision `816e49d80f5451d258511b551060feb070ea9d41`. Adjust the last path to that checkout.

```sh
python3 -I -B ledger.py ../round7-replay/data ../ledger-check --check-root ../voynich-research
```

### Map of the results

| Directory | Contents | Main constraint |
|---|---|---|
| [A](results/A/decisions.json) | Known-source groups, held-out classifications, feature deletion, 199 shuffles per comparison, document exclusions | No transfer to the unknown manuscript |
| [B](results/B/effects.csv) | Both adjusted contrasts, strata, 100 imitations, positive and null checks, removal of sheets and quires | Adequate simulation support only for the full line-ending comparison |
| [C](results/C/audit.json) | Separate implementation checks, sheet signs, f107r examples, archived height measurements | Related observations on the same support |
| [D](results/D/index.csv) | Reports, themes, five hypotheses and 46 selected GitHub audit replies | 263 references, including a report shared by three studies |

The PDF and HTML are finished products. To rebuild the index, run `python3 -I -B build_index.py` in a disposable copy of this folder. Rebuilding the PDF with `report_fr.py` also needs the original Yale photograph in `data/1006262.jpg`, ReportLab 4.4.10, its image dependencies and suitable local fonts. Font availability can affect layout. Rebuilding either artifact may change its hash. Keep the original archive for verification.

See [ORIGINS.md](ORIGINS.md) for credits and limits. External links and repository contributions are treated as research material only. No third-party program is needed from the source repositories.
