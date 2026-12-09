# Voynich : carnet de recherche et expériences

**Mise à jour du 9 décembre 2026.** Le carnet couvre les 51 phases et 83 études sur les signes, les plantes, les bains et les diagrammes. [Consulter les découvertes et leurs rapports](DECOUVERTES.md).

**État : aucun déchiffrement, aucune langue et aucune traduction validés dans ce projet.**

**Documentation sur Google Drive : [ouvrir le dossier partagé](https://drive.google.com/drive/folders/1bHdug2Ng5kM1uNuCQiDq9LqFK9kDE2hm?usp=sharing).** Ce dossier a été fourni par Alex pour centraliser la documentation de recherche. Ses autorisations de partage sont gérées dans Google Drive.

Ce dépôt réunit les 51 phases et 83 études thématiques d'une étude exploratoire du manuscrit Voynich, Beinecke MS 408, menée avec l'assistance de ChatGPT/Codex pour les phases 1 à 51 et les 67 premières études, puis de Claude (Anthropic) pour les 16 études de décembre 2026. Il conserve les expériences réellement exécutées, leurs sources, les résultats négatifs, les corrections et les limites. Il ne constitue ni un article évalué par les pairs ni une expertise paléographique indépendante.

## Commencer

- [Bilan des 51 phases](docs/BILAN.md) : question, résultat et limite de chaque étape.
- [Index détaillé des phases](docs/PHASES.md) : rapports PDF, texte intégral, protocoles, code et résultats.
- [Reproduire les calculs](docs/REPRODUCTION.md) : installation, restauration des fichiers compressés et dépendances externes.
- [Sources et ressources](docs/SOURCES.md) : transcriptions, images Yale, imagerie multispectrale et travaux étudiés.
- [Journal et corrections](docs/JOURNAL.md) : évolution des hypothèses et traçabilité de cette migration.
- [Veille de décembre 2026](docs/VEILLE_2026-12.md) : travaux récents des autres équipes, non reproduits ici.
- [Pistes ouvertes](docs/PISTES.md) : tests possibles et critères de réussite.
- [Découvertes et études thématiques](DECOUVERTES.md) : les 83 études menées après les phases numérotées.

## Ce que nous avons établi

Les transcriptions possèdent une organisation graphique prédictible. Des solveurs récupèrent des textes artificiellement chiffrés dans les familles qu'ils savent modéliser, mais n'ont fourni aucune lecture validée du Voynich. Les scores de couverture, les correspondances de motifs et les proximités lexicales ne suffisent pas à attribuer un sens.

Les espaces incertains restent des variantes. Les rapprochements entre les marges et le texte principal restent des hypothèses. Le traitement de 22 captures multispectrales de f116v n'a pas levé de façon sûre l'ambiguïté initiale `oror/aror sheey`.

## Études de décembre 2026

Seize études, toutes faites les 8 et 9 décembre 2026 ; les dates de leurs dossiers (du 8 décembre au 2 janvier 2027) indiquent leur ordre, pas le jour réel.

- **Chiffres écartés avec témoins.** Une ou deux lettres par mot (pages B, latin) ; une lettre par signe composé, avec ou sans signes nuls, abréviations, mots à l'envers, signes déplacés ou anagrammes (pages A et B, latin et italien) ; un mot pour un mot d'un texte suivi. Chaque test a d'abord lu un texte connu chiffré de la même façon.
- **Listes et nombres.** Table en colonnes, énumération et liste à formules écartées.
- **Mots et dessins.** Aucun lien établi entre le texte et la couleur des plantes, les objets étiquetés ou les figures du zodiaque.
- **Fabrication.** Un procédé de copie sans message reproduit l'ordre des mots ; jugé sur le bruit de 30 tirages, il reste distinct du manuscrit sur 7 à 10 mesures sur 13, surtout pour le vocabulaire.
- **Veille.** Les travaux publiés en 2026 par d'autres équipes arrivent au même point.

Détail dans [DECOUVERTES](DECOUVERTES.md) et la [veille](docs/VEILLE_2026-12.md). Ces études n'ont pas été relues par un tiers.

## Organisation

Les dossiers historiques `voynich_20261028/` et `voynich_phase2/` à `voynich_phase51/` restent côte à côte pour préserver les chemins des scripts. Le dossier de phase 1 s'appelle `voynich_20261028` pour une raison historique. Chaque phase conserve ses propres conventions de filtrage, ses unités et ses critères ; les chiffres ne sont pas automatiquement comparables entre phases.

Les gros fichiers textuels sont conservés sous forme gzip, sans perte, dans `artifacts/compressed/`. Leur chemin d'origine et leur SHA-256 figurent dans [l'inventaire](artifacts/file_index.json). Les images sources et les grandes matrices binaires sont référencées séparément. Les 17 rapports PDF des premières phases et leur extraction textuelle sont inclus ; les phases 18 à 51 et les études thématiques ont un `RAPPORT.md` dans leur dossier.

```bash
python3 tools/verify_snapshot.py
python3 tools/hydrate.py
```

La première commande vérifie l'intégrité de cette édition. Elle ne réexécute aucune expérience et ne couvre que l'édition consolidée des phases 1 à 17. Consulter ensuite les instructions de la phase concernée.

## Lire les résultats correctement

1. Une transcription EVA représente une convention de signes, pas des sons connus.
2. Une clé qui améliore un score n'est pas une traduction.
3. Les transcriptions ZL et IT décrivent le même manuscrit ; elles ne constituent pas deux manuscrits indépendants.
4. Les pages exclues d'un ajustement ont parfois été vues dans des phases antérieures. Ne pas les présenter comme totalement inconnues de l'analyste.
5. Un contrôle synthétique positif établit une capacité dans la famille construite, pas une capacité générale de déchiffrement.
6. Les modifications après observation des résultats sont conservées dans les addenda.

## Droits et attribution

Les textes, codes et images tiers conservent leurs droits et crédits d'origine. Aucune licence globale n'est attribuée aux transcriptions ou aux travaux d'autres auteurs. Voir [NOTICE](NOTICE.md). Aucun service automatique, entraînement distant ou publication publique n'est activé par ce dépôt.

Date de l'édition consolidée des phases 1 à 17 : 30 octobre 2026 UTC. Documentation resynchronisée avec les phases 18 à 51 le 8 décembre 2026. Les dates internes des rapports sont conservées telles quelles, avec leurs conventions UTC ou Montréal.
