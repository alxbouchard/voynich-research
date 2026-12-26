# Dépôt du 25 décembre 2026 · étude, test Classe A/B et générateur `v9`

Ce dossier archive tels quels des résultats produits hors de ce dépôt, sur une copie lue en lecture seule au commit `718162ac949b85c81b750e18c725ccce730adf2b`. **Aucun déchiffrement, aucune langue et aucun sens de mot ne sont établis ici.** Les hypothèses ci-dessous sont des hypothèses de travail, pas des lectures.

## Conclusions, telles que livrées

1. **Étude initiale (`etude/`)** : la relecture du dépôt n'a trouvé aucune solution négligée.
2. **Suite Classe A/B (`classe-ab/`)** : le test pré-enregistré s'est conclu par une abstention, orientée vers la Classe B (générateur à créneaux sans message). La recherche de dialectes pour 1404–1438 n'a pas été lancée.
3. **Calibration `v9` (`v9/`)** : `v9` a reproduit les cibles de calibration sur `ZL_full`. Sur `IT`, `H2 = 1,8005` pour une cible de `1,7380`, soit un écart de `+0,0625` pour une tolérance de `±0,060`. **Le contrôle de calibration sur `IT` a donc échoué.**
4. **Résidu Herbaire A (`A_1_H`)** : le script de phase 2 a écrit `NOT_ABSORBED`. La règle verrouillée (`v9/protocol_v9_locked.json`) prévoit toutefois `INCONCLUSIVE` en cas d'échec de la porte de calibration. Comme `IT` a échoué cette porte, **le verdict selon la lettre du protocole est inconclusif**, même si le résidu dépasse nettement `v9` sur les deux transcriptions :
   - `ZL_strict_dot` : `+0,004815` bit/paire contre une moyenne `v9` de `+0,000446` ;
   - `IT` : `+0,004976` contre `+0,000329`.
5. **Origine du résidu (exploratoire)** : environ 61–66 % du résidu disparaît quand on retire les paires contenant `daiin`, `chol`, `chor`, `shol` ou `shor`. Un reste d'environ `+0,00175` (`ZL`) et `+0,00203` (`IT`) demeure significatif.
6. **Générateur formulaire (`v9_formula`)** : exploratoire et post hoc. Ses cadres ont été tirés des paires observées ; il ne constitue donc pas une preuve indépendante.

Le rapport `v9/rapport-v9.md` qualifie l'écart sur `IT` de « réserve » ; la lecture retenue ici est celle du protocole verrouillé (échec de la porte, verdict inconclusif). Les fichiers d'origine ne sont pas modifiés.

## Index des fichiers

### `etude/` · étude en lecture seule du dépôt

- `rapport-etude-voynich.md` : rapport de synthèse.
- `notes/01` à `06` : notes de travail (hypothèses et audit, statistiques du texte et chiffres, structure des mots et glyphes, illustrations, étiquettes et codicologie, lacunes non testées, synthèse critique).

### `classe-ab/` · métriques nettoyées, test Classe A/B, contre-audit

- `rapport-suite-voynich-classe-ab.md` : rapport de la suite.
- `notes/07` à `09` : audit des métriques nettoyées, résultats du test Classe A/B, contre-audit de l'étape 2.
- `step1-clean-metrics/` : `voynich_clean_io.py`, `run_clean_audit.py`, `results.json`.
- `step2-class-ab-test/` : protocole verrouillé (`protocol_locked.json`), parseur, métriques, invariants et générateurs, scripts des phases A, B et C avec leurs JSON, et l'analyse exploratoire `exploratory_m1_forensics.*`.
- `step2-audit/` : scripts du contre-audit (`audit_integrity.py`, `audit_m1_*`, `audit_m2_ablation.py`, `audit_m3_clause.py`, `audit_supplement.py`, `build_audit_results.py`) et leurs JSON.

### `v9/` · générateur `v9` et test du résidu Herbaire A

- `rapport-v9.md` : rapport de l'expérience.
- `protocol_v9_locked.json` et `run_phase1_lock_protocol.py` : protocole verrouillé et calibration.
- `loader.py`, `generator_v9.py`, `calibrate_v9.py`, `sweep2_v9.py` à `sweep4_v9.py` : chargement, générateur et balayages de paramètres.
- `run_phase2_residual_test.py` → `phase2_residual_results.json` : test pré-enregistré du résidu.
- `run_phase3_herbal_a_forensics.py` → `phase3_herbal_a_forensics.json` : ablation des mots-pivots (exploratoire).
- `run_phase3b_formula_check.py` → `phase3b_formula_diagnostic.json` : générateur formulaire (exploratoire, post hoc).

## Chemins absolus

Plusieurs scripts, notes et JSON contiennent des chemins absolus de la machine d'exécution : `/agent/repos/voynich-research/...`, `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/...` et, dans `v9/rapport-v9.md`, `/workspace/voynich-v9/`. Ils sont laissés intacts pour préserver l'expérience enregistrée (les empreintes SHA-256 de `loader.py` et `generator_v9.py` sont vérifiées par la phase 2). Pour relancer un script, adapter ces chemins dans une copie de travail hors de ce dossier ; ces scripts n'ont pas été rejoués lors du dépôt.

Ce dossier n'est pas encore indexé dans `sources/research.json` ni dans les autres catalogues.
