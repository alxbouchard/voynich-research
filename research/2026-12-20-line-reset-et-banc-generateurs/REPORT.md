# Line-break reset, a 10-constraint generator benchmark, and three negative controls

Author: Thiago Campos (GitHub `mucoucah`). Prepared 20 December 2026 (CT). The work was orchestrated by Grok Bot. Hypotheses, code and reports were produced with AI-agent assistance: GPT-6.3 Astra (codex), Gemini 4 Neon and Gemini 4 Carbon (agy), and Claude Opus 5.5 High (agy, reserve) as proposers/challengers, and Claude Opus (claude) as verifier, using subscription command-line tools only.

**No decipherment, translation, key or language identification is claimed. Nothing here says whether the manuscript carries a message.**

## Résumé (français)

- **R47 (réplication indépendante de la question de l’issue #21).** Dans ZL3b, l’association entre la fin d’un mot et le début du suivant est forte dans la ligne (A 129,50 mnats/jonction, z = 24,05 ; B 284,07, z = 60,07) et reste entière près des bords. Au retour à la ligne elle tombe à β_BREAK = 0,02 dans les deux langues (IC 95 % [−0,12, 0,16] en A, [−0,04, 0,08] en B). Un Markov remis à zéro à chaque ligne reproduit l’effet.
- **Banc de 10 contraintes.** Aucun des 7 mécanismes de départ ni des 3 hybrides sans message plus forts n’obtient 10 PASS, ni en Currier A ni en B.
- **Trois contrôles négatifs.** Lois de conservation : 0/46. Éviction de mémoire de travail : non soutenue, mais un mot déjà vu dans le paragraphe revient 3,657 à 5,783 fois plus souvent selon la strate. Descendants des graphies ambiguës : aucune asymétrie, 0/272 tests après Bonferroni.

## Data

| File | Bytes | SHA-256 |
|---|---:|---|
| ZL3b-n.txt | 411671 | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| IT2a-n.txt | 342104 | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| vnu_VT0e-n.txt | 335205 | `e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426` |
| vnu_RF1b-er.txt | 343891 | `eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2` |

Transcriptions: René Zandbergen, Gabriel Landini and Takeshi Takahashi (ZL, IT), and the other IVTFF editions distributed by voynich.nu. No transcription file is included in this folder. ZL3b-n and IT2a-n in `alxbouchard/voynich-research` (`voynich_20261028/data/`) are byte-identical to the copies used here.

## 1. R47: association across line breaks (ZL3b)

Source: duet Round 47, verdict `VERIFIED_FINDING`, 2026-12-18 09:07:40 CT. Proposer GPT-6.3 Astra (codex), challenger Claude Opus (agy reserve), verifier Claude Opus.

The proposer's own test (recovering the order of intact lines by exchanging them) found nothing: `SUPPORT strata: []`, endpoint power at most 0.16. The finding comes from the challenger's counter-test.

Counter-test statistic: T = mean held-out PMI(final character, next initial character) minus its exact within-page permutation expectation. beta = T_type / T_MID. Training excludes the physical test leaf. Bootstrap resamples leaves.

| Join type | Currier A: N | A: T (mnats/join) | A: z | A: beta [95% CI] | Currier B: N | B: T | B: z | B: beta [95% CI] |
|---|---:|---:|---:|---|---:|---:|---:|---|
| MID (inside line) | 5504 | 129.50 | 24.05 | 1.00 | 14013 | 284.07 | 60.07 | 1.00 |
| EDGE_L | 1276 | 114.83 | 12.22 | 0.89 [0.73, 1.05] | 2107 | 297.90 | 26.24 | 1.05 [0.96, 1.14] |
| EDGE_R | 1133 | 118.64 | 9.05 | 0.92 [0.72, 1.15] | 2003 | 284.62 | 21.50 | 1.00 [0.86, 1.11] |
| GAP (`<->`) | 477 | 22.20 | 1.71 | 0.17 [−0.02, 0.40] | 197 | 47.02 | 1.84 | 0.17 [0.01, 0.27] |
| BREAK (line break) | 1184 | 3.21 | 0.28 | 0.02 [−0.12, 0.16] | 1840 | 5.80 | 0.56 | 0.02 [−0.04, 0.08] |
| PARA | 33 | −39.86 | −1.25 | −0.31 [−0.90, 0.27] | 340 | 7.11 | 0.52 | 0.03 [−0.09, 0.16] |

BREAK vs edge joins: P_boot(BREAK >= EDGE_L) = 0.0020 and P_boot(BREAK >= EDGE_R) = 0.0020 in both A and B. BREAK vs GAP: P_boot(BREAK >= GAP) = 0.1257 (A), 0.0499 (B), so GAP and BREAK are not separated at alpha = 0.025.

Message-free calibration (beta_BREAK):

| Surrogate | Currier A | Currier B |
|---|---|---|
| Markov, continuous across lines | 1.16 [0.94, 1.45] | 0.89 [0.80, 0.99] |
| Markov, reset at each line | 0.15 [−0.04, 0.34] | −0.01 [−0.09, 0.07] |

Sensitivity: STRICT (whole-line exclusion) beta_BREAK 0.15 [−0.12, 0.47] (A), −0.05 [−0.18, 0.06] (B). NOCOPY (near-copy joins removed) 0.00 [−0.15, 0.14] (A), 0.01 [−0.05, 0.08] (B).

Limits stated by the verifier:
- Stratum labels are a resolution artefact: 300 bootstrap replicates give a minimum p of 0.0033, above the corrected 0.025/9 = 0.00278. Read by direction, the upper CI of beta_BREAK is below 0.5 in A/1/H, A/1/P, B/2/B, B/2/T, B/3/S and B/5/H; B/2/H is only partly attenuated (0.23 [0.06, 0.54]); A/3/S returns T = 0.0 exactly (degenerate).
- The Markov surrogates do not model line-position glyph preferences.
- A message-free line-reset generator reproduces the effect, so this constrains production, not content.
- Single seed (4747) and single transcription (ZL3b-n).

Relation to prior work: extends phase P9 of `alxbouchard/voynich-research` (predict next initial from previous final), which as recorded in our prior-work notes did not split the gain by join type. Issue #21 of that repository already reported the same qualitative drop at line returns on ZL, IT and RF1b, and noted that suffix agreement can persist across breaks. R47 should be read as an independent replication with different controls.

## 2. Ten-constraint inverse generative-model benchmark (exp9, exp9b)

Constraints (from `exp9_tournament.py`):
- C1: in-line final-to-initial predictive gain T_MID (mnats/join), 5-fold leaf-grouped CV
- C2: cross-line reset ratio beta_BREAK = T_BREAK / T_MID
- C3: character conditional entropy h2 within words
- C4: word-length CV
- C5: Zipf slope (log-log OLS, ranks 1..min(500, V))
- C6: type-token ratio V/N
- C7: character positional locking
- C8: line-edge specialization, JSD(line-initial vs interior) + JSD(line-final vs interior)
- C9: within-line local near-copy echo (lag 1..3, exact or 1-edit), excess over shuffled baseline
- C10: paragraph-level word burstiness (top-50 Fano factor ratio vs fixed-margin shuffle)

Grading: z <= 2 PASS, 2 < z <= 5 PARTIAL, z > 5 FAIL. Seed 42, 10 replicates, 30 bootstrap resamples.

Note: C1 and C2 here are re-implementations of the R47 idea with 5-fold leaf-grouped CV, so their real values (for example C2 = 0.0411 on Currier B) differ from the R47 counter-test values (beta_BREAK = 0.02).

### exp9: seven starting mechanisms

| Model | Currier B: PASS/PARTIAL/FAIL | B: FAIL constraints | Currier A: PASS/PARTIAL/FAIL | A: FAIL constraints |
|---|---|---|---|---|
| M1 character Markov (order 3, continuous) | 5/2/3 | C2, C8, C10 | 5/3/2 | C2, C8 |
| M2 word Markov (order 2, continuous) | 5/2/3 | C2, C8, C10 | 6/1/3 | C2, C6, C8 |
| M3 Timm–Schinner copy-mutate | 4/4/2 | C1, C8 | 3/4/3 | C1, C8, C9 |
| M4 rigid prefix-core-suffix slot / Cardan table | 1/3/6 | C1, C3, C5, C6, C8, C10 | 1/4/5 | C1, C3, C5, C6, C8 |
| M5 homophonic Zipf substitution | 4/2/4 | C1, C6, C8, C10 | 4/2/4 | C1, C5, C6, C8 |
| M6 shorthand / abbreviation | 5/2/3 | C1, C8, C10 | 5/2/3 | C1, C4, C8 |
| M7 line-reset hybrid | 6/1/3 | C1, C9, C10 | 5/3/2 | C1, C9 |

Selected values, Currier B (real: C1 344.6999, C2 0.0411, C10 1.5510): M1 C2 0.9920; M2 C2 0.9751; M3 C1 −0.5173 and C10 1.5173; M7 C1 83.0806, C2 0.0094, C10 1.1432. Currier A real: C1 173.2356, C2 0.0959.

### exp9b: stronger message-free hybrids

M8 = line-reset within-line word bigram with line-edge conditioning. M9 = M8 plus a paragraph copy-pool boost. M10 = M9 plus echo and an adjacent-repeat cap. Hyperparameters tuned on training leaves: B boost M9 1.5, M10 2.0, echo 0.08; A boost M9 0.1, M10 0.75, echo 0.08.

| Split | Model | PASS/PARTIAL/FAIL | FAIL constraints |
|---|---|---|---|
| Full B | M7 (ref) | 6/1/3 | C1, C9, C10 |
| Full B | M8 | 7/2/1 | C10 |
| Full B | M9 | 7/3/0 | none (C6 0.1414 vs 0.2071, z 4.98; C8 z 2.59; C10 2.0790 vs 1.5510, z 4.50: all PARTIAL) |
| Full B | M10 | 5/4/1 | C1 (247.4653, z 6.10) |
| Held-out leaves B | M7 (ref) | 7/1/2 | C1, C10 |
| Held-out leaves B | M8 | 7/2/1 | C10 |
| Held-out leaves B | M9 | 8/1/1 | C10 (2.3410 vs 1.5171, z 5.60) |
| Held-out leaves B | M10 | 5/3/2 | C9, C10 |
| Full A | M7 (ref) | 5/3/2 | C1, C9 |
| Full A | M8 | 7/2/1 | C6 |
| Full A | M9 | 8/1/1 | C6 (0.2048 vs 0.2870, z 5.64) |
| Full A | M10 | 6/4/0 | none |
| Held-out leaves A | M7 (ref) | 5/3/2 | C1, C9 |
| Held-out leaves A | M8 | 7/2/1 | C6 |
| Held-out leaves A | M9 | 6/3/1 | C6 (0.2442 vs 0.3409, z 5.17) |
| Held-out leaves A | M10 | 5/5/0 | none |

Result: no model reaches 10 PASS on any split. Within-line dependency (C1) rose from M7's 80.3233 to 316.2248 (M8) and 324.8344 (M9) on full Currier B, against 344.6999 real. What remains is C6 (vocabulary richness) and, in Currier B, C10 (paragraph burstiness), which trade off against each other and against C1/C9.

Limits: M5 and M6 are stylized synthetic models, not real 15th-century corpora. Generators are fitted on the corpus they are scored against; held-out leaves test only hyperparameter transfer.

## 3. Three negative controls

### 3.1 Experiment #1: conservation laws (ZL3b)

Small-integer relations a*N(w1) + b*N(w2) + c*N(w3) = 0 with coefficients in {−2, −1, 1, 2}, chosen on training leaves and tested on held-out leaves (50/50 leaf split, seed 42), against fixed-margin shuffle, word-Markov and copy-mutate nulls.

| Stratum | Evaluated relations | Bonferroni-significant on test | Mean shuffle z of top 5 |
|---|---:|---:|---:|
| B/3/S (Stars-Recipes) | 8 | 0 | 0.35 |
| A/1/H (Herbal-A) | 10 | 0 | −1.316 |
| B/2/B (Balneo) | 8 | 0 | 0.142 |
| ALL_B (Currier B) | 10 | 0 | −1.206 |
| ALL_A (Currier A) | 10 | 0 | −1.05 |
| Total | 46 | 0 | |

Verdict: refuted as tested. Training hits fall to chance on held-out leaves.

### 3.2 Experiment #2: working-memory eviction (ZL3b)

Test: at fixed token lag d = 5..24, does first-return probability fall with the number of distinct intervening word types K? 100 null draws each.

| Stratum | Test beta_K | p (distance-decay null, one-sided less) | p (Timm–Schinner null, one-sided less) |
|---|---:|---:|---:|
| B/3/S | 0.000837 | 0.9802 | 1.0 |
| A/1/H | −0.000393 | 0.1287 | 0.5347 |
| B/2/B | −0.000206 | 0.2574 | 0.5248 |
| ALL_B | −0.0002 | 0.2673 | 0.7426 |
| ALL_A | −0.000196 | 0.2178 | 0.6832 |

Verdict: a ~7-item eviction tray is not supported.

Secondary observation (paragraph copy-pool persistence), return rates:

| Stratum | Fresh (not seen earlier in paragraph window) | Refreshed recently | Refreshed earlier | Recent / fresh | Earlier / fresh |
|---|---:|---:|---:|---:|---:|
| B/3/S | 0.00567 | 0.02023 | 0.01871 | 3.568 | 3.300 |
| A/1/H | 0.00625 | 0.03599 | 0.03041 | 5.758 | 4.866 |
| B/2/B | 0.00923 | 0.03673 | 0.03689 | 3.979 | 3.997 |
| ALL_B | 0.00728 | 0.02662 | 0.02743 | 3.657 | 3.768 |
| ALL_A | 0.00640 | 0.03701 | 0.03163 | 5.783 | 4.942 |

This is descriptive; no separate significance test of the ratio was run.

### 3.3 Experiment #3: do ambiguous glyphs have descendants?

Question: at loci where two transcriptions disagree (edit distance 1–2), do later unambiguous copies lean toward the minority reading more than earlier ones? Statistic: mean over loci of (forward score − backward score), windows of 15 and 40 words within the same paragraph, null = 1000 paired sign flips, seed 42.

| Comparison | Aligned lines | Disagreement loci (edit 1–2) | W15 word: diff, z, p | W15 glyph: diff, z, p | W40 word: diff, z, p | W40 glyph: diff, z, p |
|---|---:|---:|---|---|---|---|
| ZL3b vs IT2a | 2487 | 955 | −0.000421, −0.32, 0.7572 | −0.016955, −0.984, 0.3177 | −0.000917, −0.813, 0.4256 | −0.015435, −0.929, 0.3257 |
| ZL3b vs VT0e | 2506 | 994 | −0.000963, −0.741, 0.4625 | −0.022179, −1.306, 0.1898 | −0.001315, −1.193, 0.2507 | −0.018955, −1.159, 0.2488 |
| ZL3b vs RF1b-er | 2576 | 936 | −0.00035, −0.242, 0.8232 | −0.016869, −1.013, 0.2997 | −0.000161, −0.125, 0.9021 | −0.015845, −1.001, 0.3017 |
| ZL3b inline `[a:b]` alternates | n/a | 412 | −0.000217, −0.158, 0.8911 | −0.016744, −0.973, 0.3277 | −0.000276, −0.256, 0.8012 | −0.020956, −1.314, 0.1978 |

p values are two-sided sign-flip p.

Across 272 tests (4 comparisons x 2 windows x 2 levels x pooled/language/hand/section strata), 86 differences are positive, 173 negative and 13 zero; 5 have p < 0.05 (smallest 0.021), all of them negative, i.e. opposite to the predicted forward excess. None survives Bonferroni (threshold 0.05/272 = 0.00018).

Verdict: refuted as tested. The transcriptions are different readings of one manuscript, not independent samples.

## Note de méthode : le duel contradictoire, et pourquoi nous avons changé d’approche

- **Dispositif.** Travail orchestré par **Grok Bot** sur le PC de Thiago Campos. À chaque tour, deux modèles co-responsables alternaient : l’un proposait une hypothèse et un test Python sur `ZL3b-n.txt`, l’autre jouait le contradicteur et concevait un contre-test. L’orchestrateur exécutait lui-même les deux scripts et conservait leur sortie. Un vérificateur distinct (Claude Opus, via la CLI `claude`) attribuait ensuite un verdict à partir de la seule sortie exécutée : `VERIFIED_FINDING`, `PARTIAL_LEAD`, `REFUTED` ou `DUPLICATE_OR_UNVERIFIED`. Les co-responsables étaient GPT-6.3 Astra (via `codex`) et, selon la période, Gemini 4 Neon, Gemini 4 Carbon (via `agy`) ou Claude Opus 5.5 High (via `agy`, réserve). La nouveauté était contrôlée par rapport aux travaux antérieurs d’Alex Bouchard et à nos propres tours.
- **Outils et coût.** Uniquement des outils en ligne de commande sur abonnement (`codex`, `agy`, `claude`). L’orchestrateur retire les variables de clés d’API (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `XAI_API_KEY`) avant chaque appel.
- **Contrôles.** Le vérificateur devait ne retenir que les nombres présents dans la sortie exécutée, vérifier que des témoins nuls étaient calculés, que Currier A/B, mains ou sections étaient séparés si nécessaire, et que les lectures incertaines étaient traitées. De nombreux tours, dont R47, excluaient la feuille physique testée de l’entraînement et utilisaient des permutations ou mélanges. Le script du proposeur a fonctionné dans 191 tours sur 212.
- **Bilan.** 212 tours terminés : 1 `VERIFIED_FINDING` (R47), 77 `PARTIAL_LEAD`, 110 `REFUTED`, 24 `DUPLICATE_OR_UNVERIFIED`.
- **Rendements décroissants.** Sur les tours 204 à 211, 0 tour sur 8 a donné un bon verdict (`VERIFIED_FINDING` ou `PARTIAL_LEAD`) : 6 `REFUTED` et 2 `DUPLICATE_OR_UNVERIFIED`. Après environ 200 tours sur une seule transcription d’39 012 mots (CORPUS_STATS.txt), les nouvelles propositions étaient de plus en plus des variantes étroites ou des répétitions. Notre interprétation (un jugement, pas une mesure) : la limite venait de la transcription unique et du format « une hypothèse isolée par tour », pas du calcul.
- **Changement d’approche.** Nous avons arrêté la boucle ouverte après le tour 212 (20 décembre 2026, 12 h 39 min 58 s CT) pour passer à des tests ciblés : trois tests de réfutation fixés à l’avance (lois de conservation, éviction de mémoire de travail, descendants des graphies ambiguës) et un tournoi de générateurs à 10 contraintes, qui demande si un mécanisme candidat peut satisfaire toutes les contraintes mesurées à la fois.

## Method note: the adversarial duet, and why we pivoted

- **Setup.** The work was orchestrated by **Grok Bot** on Thiago Campos's PC. Two co-lead models alternated roles each round: one proposed a single hypothesis plus a Python test on `ZL3b-n.txt`, the other acted as an adversarial challenger and designed a counter-test. The orchestrator ran both scripts itself and kept their captured output. A separate verifier model (Claude Opus, via the `claude` CLI) then assigned one verdict from the executed output only: `VERIFIED_FINDING`, `PARTIAL_LEAD`, `REFUTED` or `DUPLICATE_OR_UNVERIFIED`. The co-leads were GPT-6.3 Astra (via `codex`) and, at different times, Gemini 4 Neon, Gemini 4 Carbon (via `agy`) or Claude Opus 5.5 High (via `agy`, reserve). Proposals were checked for novelty against Alex Bouchard's prior work and against our own earlier rounds.
- **Tools and cost.** Only subscription command-line tools were used (`codex`, `agy`, `claude`). The orchestrator removes API-key environment variables (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `XAI_API_KEY`) before every model call.
- **Controls.** The verifier was instructed to trust only numbers in the executed output, and to check that null or baseline controls were computed, that Currier A/B, hands or sections were separated where relevant, and that uncertain readings were handled. Many rounds, including R47, trained with the physical test leaf held out and used permutation or shuffle baselines. The proposer's test script ran successfully in 191 of 212 rounds.
- **Outcome.** 212 completed rounds: 1 `VERIFIED_FINDING` (R47), 77 `PARTIAL_LEAD`, 110 `REFUTED`, 24 `DUPLICATE_OR_UNVERIFIED`.
- **Diminishing returns.** In rounds 204–211, 0 of 8 rounds were good (`VERIFIED_FINDING` or `PARTIAL_LEAD`): 6 were `REFUTED` and 2 were `DUPLICATE_OR_UNVERIFIED`. After about 200 rounds on one transcription of 39,012 words (CORPUS_STATS.txt), new proposals were increasingly narrow variants or repeats of earlier tests. Our interpretation (a judgment, not a measurement): the limit was the single transcription and the isolated, one-hypothesis-per-round design, not compute.
- **Pivot.** We stopped the open-ended loop after round 212 (20 December 2026, 12:39:58 PM CT) and switched to targeted work: three pre-specified falsification tests (conservation laws, working-memory eviction, ambiguous-glyph descendants) and a 10-constraint generator tournament, which asks whether any candidate mechanism can satisfy all measured constraints at once.

## Ce que nous avons déjà écarté (pour éviter les doublons)

Décomptes tirés de notre journal de tours (`LEDGER.jsonl`) et des fichiers de résultats.

**Duel contradictoire, 212 tours terminés sur ZL3b :**

| Verdict | Tours |
|---|---:|
| VERIFIED_FINDING | 1 (R47, rupture au retour à la ligne) |
| PARTIAL_LEAD | 77 |
| REFUTED | 110 |
| DUPLICATE_OR_UNVERIFIED | 24 |

- Les 110 tours `REFUTED` sont des hypothèses contredites par les résultats exécutés ou par le contradicteur : nombreuses variantes étroites sur l’association aux frontières de mots, les effets de position dans la ligne, les alternances graphiques (`q`/`o`, `k`/`t`, `p`/`f`, `e`/`ee`), les préférences de voisinage et de radical, et des effets de mise en page.
- Les 24 tours `DUPLICATE_OR_UNVERIFIED` ne sont pas tous des impasses : cette étiquette couvre aussi les répétitions de travaux antérieurs ou de nos propres tours, les nombres non confirmés par la sortie exécutée et les scripts en échec. Dans 14 de ces 24 tours, le script du proposeur n’a pas fonctionné.
- Les 77 tours `PARTIAL_LEAD` restent ouverts ; ils ne sont pas écartés.
- Tours antérieurs sur les retours à la ligne : R1 et R15 `REFUTED`, R31 et R65 `PARTIAL_LEAD`, avant R47.

**Tests ciblés, trois contrôles négatifs :**

| Test | Résultat |
|---|---|
| n° 1 Lois de conservation entre effectifs de mots fréquents | 0 relation sur 46 survit à Bonferroni sur les feuilles réservées |
| n° 2 Éviction de mémoire de travail (~7 mots distincts intercalés) | soutenue dans aucune des 5 strates ; aucune strate ne bat les témoins de décroissance avec la distance ou Timm–Schinner dans le sens prédit |
| n° 3 Descendants des graphies ambiguës (ZL3b contre IT2a, VT0e, RF1b-er ; alternatives `[a:b]` de ZL3b) | 0 test sur 272 ne survit à Bonferroni (seuil 0,00018) |

**Tournoi de générateurs :** aucun des 7 mécanismes de départ ni des 3 hybrides sans message plus forts n’obtient 10 PASS au banc de 10 contraintes, en Currier A comme en B.

## What we already ruled out (to avoid rework)

Counts are from our round ledger (`LEDGER.jsonl`) and the pivot result files.

**Adversarial duet, 212 completed rounds on ZL3b:**

| Verdict | Rounds |
|---|---:|
| VERIFIED_FINDING | 1 (R47, line-break reset) |
| PARTIAL_LEAD | 77 |
| REFUTED | 110 |
| DUPLICATE_OR_UNVERIFIED | 24 |

- The 110 `REFUTED` rounds are hypotheses contradicted by the executed results or by the challenger. They cover many narrow variants of word-boundary association, line-position effects, spelling alternations (`q`/`o`, `k`/`t`, `p`/`f`, `e`/`ee`), neighbour and stem preferences, and layout effects.
- The 24 `DUPLICATE_OR_UNVERIFIED` rounds are not all dead ends: the label also covers repeats of prior work or of our own rounds, numbers that could not be confirmed from executed output, and failed scripts. In 14 of these 24 rounds the proposer's script did not run successfully.
- The 77 `PARTIAL_LEAD` rounds are open, not ruled out.
- Related earlier rounds on line breaks: R1 and R15 `REFUTED`, R31 and R65 `PARTIAL_LEAD`, before R47.

**Targeted pivot, three negative controls:**

| Test | Result |
|---|---|
| #1 Conservation laws between frequent-word counts | 0 of 46 evaluated relations survive Bonferroni on held-out leaves |
| #2 Working-memory eviction (~7 distinct intervening words) | not supported in any of the 5 strata; no stratum beats the distance-decay or Timm–Schinner nulls in the predicted direction |
| #3 Ambiguous-glyph descendants (ZL3b vs IT2a, VT0e, RF1b-er; ZL3b `[a:b]` alternates) | 0 of 272 tests survive Bonferroni (threshold 0.00018) |

**Generator tournament:** none of 7 starting mechanisms and none of 3 stronger message-free hybrids reaches 10 PASS on the 10-constraint benchmark, in Currier A or B.
