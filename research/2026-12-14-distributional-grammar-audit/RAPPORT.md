# Independent Distributional Grammar, Line-Boundary & Generator Audit

**Contributor:** stolenangel ([`@moisasADR`](https://x.com/moisasADR) on X) · **Date:** 2026-12-14 · **AI assistance disclosure:** code and statistical analysis built with AI-agent assistance (Antigravity / Gemini), verified offline with deterministic scripts (`seed=42`).

> **Scope & disclaimer (Français / English):** **Aucun déchiffrement revendiqué / Zero decipherment claimed.** This study evaluates purely structural, out-of-sample distributional grammar properties of the Voynich Manuscript (`ZL3b` & `IT2a`) directly against this repository's meaningless copying generator (`research/2026-12-19-fabrication/fabriquer4.py`), single-author medieval Latin (*Macer Floridus*), and controlled transformations (syllabification & a Naibbe-style verbose slot cipher). All results are reproducible offline from files already in this repository ([REPRODUCTION.md](REPRODUCTION.md)).

---

## 1. Motivation

The [13 December 2026 final summary](../2026-12-13-coupures-obligatoires/BILAN_FINAL.md) and [open leads](../../docs/PISTES.md) note that:
1. Meaningless copying generators (`fabriquer4.py`) match many unigram/bigram surface statistics yet still diverge on 7–10 of 13 measures.
2. Independent replication and new falsifiable, out-of-sample structural diagnostics—without assuming phonetic values—remain useful to sharpen constraints on both generators and encoding hypotheses.

Here we apply **six unsupervised, zero-translation grammatical diagnostics** using strict alternating-folio 50/50 out-of-sample splits (even folios = train, odd folios = test) and page-order-independent semantic clustering:

1. **Hierarchical Brown Clustering** (Liang 2005 / Brown et al. 1992, `K=12`, permutation-debiased MI evaluated **within lines** vs **across line breaks**).
2. **Discrete Unsupervised HMM** (`10` hidden states, log-space Baum-Welch EM, held-out cross-entropy gain $\Delta H$ in bits/token over unigram baseline).
3. **Exact Hypergeometric Montemurro–Zanette Semantic Information ($I_{MZ}$)** — strictly **folio-order-independent** (respecting Layfield & Davis, Oct 2026).
4. **Adjacent Morphological Suffix Agreement (`Suf2`) & Boundary Sandhi** — evaluated separately **within lines** vs **across line breaks** (strictly excluding identical word repeats `w_i == w_{i+1}`).
5. **False-Space / Split-Word Detector** (PMI + directional conditional stickiness + reverse ratio).
6. **Hard Line-Slot & Morphological Transition Laws** (`Suffix → Next Prefix`, `Prefix → Next Prefix`, `Suffix → Next Suffix`, and line-position enrichment).

---

## 2. Main Quantitative Comparison (100% Offline, `seed=42`)

All numbers below are verified byte-for-byte in [resultats/summary.json](resultats/summary.json).

| Corpus | Tokens | Brown MI Intra (bits) | Brown MI Cross (bits) | HMM ΔH (bits) | MZ Info $I_{MZ}$ (bits) | `Suf2` Agree Intra → Cross | Sandhi Intra → Cross (bits) | Medial/Edge Entropy | Pref2×Suf2 MI (bits) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Voynich B (ZL3b)** | 22,869 | **0.1950** | 0.0268 | **+0.0453** | **0.313** | **1.22 → 1.21x** *(z=+14.8 / +3.3)* | **0.244 → 0.022** | 1.206 | 0.396 |
| **Voynich B (IT2a)** | 22,584 | **0.2038** | 0.0000 | **+0.0595** | **0.319** | **1.21 → 1.16x** | **0.230 → 0.028** | 1.209 | 0.396 |
| **Voynich Hand 2** | 10,664 | **0.1781** | 0.0000 | **+0.0571** | **0.362** | **1.20 → 1.24x** | **0.261 → 0.018** | 1.272 | 0.478 |
| **Voynich A (ZL3b)** | 10,772 | 0.0595 | 0.0000 | -0.0399 | 0.299 | **1.44 → 1.26x** | 0.136 → 0.000 | 1.167 | 0.561 |
| **Voynich Hand 1** | 10,020 | 0.0495 | 0.0404 | -0.0487 | 0.266 | **1.41 → 1.13x** | 0.137 → -0.003 | 1.161 | 0.585 |
| **Macer Latin (pure)** | 13,967 | 0.4547 | 0.3156 | +0.0714 | 0.063 | 0.98 → 0.98x | 0.153 → 0.151 | 1.091 | 1.923 |
| **Latin [Syllabified]** | 22,000 | 0.3134 | 0.3682 | +0.3232 | 0.064 | 0.38 → 0.40x | 0.392 → 0.369 | 0.902 | 3.000 |
| **Latin [Naibbe Slots]** | 22,005 | 0.1481 | 0.0939 | +0.0186 | **-0.003** | **0.92 → 0.81x** | **0.001 → 0.003** | **0.554** | 0.457 |
| **Alex Generator v4** | 23,039 | **0.0340** | 0.0112 | **+0.0059** | **0.095** | **0.94 → 0.85x** | 0.185 → 0.007 | 1.159 | 0.358 |

---

## 3. Four Independent Structural Gaps Between Voynich B and `fabriquer4.py`

1. **Out-of-sample sequential syntax (HMM & Brown Clustering):**
   - On held-out odd folios, Voynich B achieves **`+0.0453` bits** (`ZL3b`), **`+0.0595` bits** (`IT2a`), and **`+0.0571` bits** (`Hand 2`) in HMM cross-entropy gain—roughly **8x–10x higher** than `fabriquer4.py` (`+0.0059` bits) and **3x higher** than our Naibbe-style verbose slot cipher (`+0.0186` bits), approaching single-author Macer Latin (`+0.0714` bits).
   - Permutation-debiased Brown class MI within lines is **`0.1950`–`0.2038` bits** in Voynich B vs **`0.0340` bits** in `fabriquer4.py` (**~6x gap**).
   - Notably, **Currier B / Hand 2** shows positive HMM generalization (`+0.057b`) while **Currier A / Hand 1** yields negative HMM gain (`-0.040b` / `-0.049b`), reinforcing a sharp syntactic distinction between the two hands/dialects.

2. **Line-break decoupling vs. cross-line suffix agreement:**
   - Confirming recent observations (Tessio22, Nov 2026), **both character sandhi** (`0.244 → 0.022`, -91%) and **Brown class transitions** (`0.195 → 0.027` in ZL3b; `0.204 → 0.000` in IT2a; `0.178 → 0.000` in Hand 2) collapse across line breaks in Voynich B—unlike Latin, syllabified Latin, or Naibbe slots where transitions cross line breaks smoothly.
   - **Crucially, however, adjacent 2-char suffix agreement (`Suf2`, excluding exact word repeats) persists across line breaks**: `1.22x → 1.21x` (`z=+14.8` intra, `z=+3.3` cross) in Voynich B and `1.44x → 1.26x` in Voynich A, whereas **both** `fabriquer4.py` (`0.94x → 0.85x`) and Naibbe slots (`0.92x → 0.81x`) remain below chance (`<1.0x`).

3. **Folio-order-independent semantic clustering ($I_{MZ}$):**
   - Exact hypergeometric Montemurro–Zanette information averages **`0.313`–`0.362` bits** in Voynich B (`ZL3b`/`IT2a`/`Hand 2`), **3.3x–3.8x higher** than `fabriquer4.py` (`0.095` bits) and completely destroyed by homophonic Naibbe expansion (`-0.003` bits).
   - High-$I_{MZ}$ content words segregate sharply by section—e.g. Section B (Baths): `qokain` (`n=274, I_MZ=1.026`), `qol` (`n=132, I_MZ=0.994`, 76% in Section B), `olkain` (`1.024`); Section S (Recipes/Stars): `lk-` family (`lkain` 82% S, `lkaiin` 81% S, `lkeedy` 81% S), `cheo` (90% S), `okeey` (`n=122`, 80% S)—while global function-like words sit near $I_{MZ} \approx 0$ (`daiin` `-0.041`, `or` `0.028`, `dar` `0.063`, `chedy` `0.103`).

4. **Hard morphological transition laws, false spaces, and line-slot structure:**
   - **False-space separation:** The split-word detector isolates `[s / r / or] + aiin` as the dominant false-space cluster (`s aiin`: `PMI=4.38`, `P(B|A)=0.37`, `rev=8.5x`; `r aiin`: `rev=18.0x`; `or aiin`: `rev=14.3x`), whereas alternating `CH/SH ↔ QO` pairs (`shedy qokedy`, `ol shedy`, `qol chedy`) show low split-word cohesion (`0.07–0.16`) and high bilateral branching.
   - Even **after merging confirmed false spaces**, Voynich B Section B exhibits **9 hard forbidden `Suffix → Next Prefix` transitions** (vs **0** in `fabriquer4.py`), with Cramér's $V$ **2.75x stronger** on `Prefix → Next Prefix` (`0.110` vs `0.040`) and **3.3x stronger** on `Suffix → Next Suffix` (`0.082` vs `0.025`):
     - **Two-pole `qo-` law:** `-edy → qo-` is strongly boosted (`1.97x`, `1,413` obs vs `717` exp, `z=+26.0`), whereas all `-n/-r/-l` endings (`-aiin`, `-ain`, `-ar`, `-al`, `-or`) strongly repel `qo-` (`0.29x–0.38x`, `z=-10` to `-14.3`).
     - **Gallows repulsion:** `-aiin / -ain` strongly repel `p/t/f/k-` (`0.16x–0.17x`, `z=-9.9`), whereas `-ol` (`2.55x`, `z=+14.8`) and `-al` (`1.93x`) attract `p/t/f/k-`.
     - **Line-slot asymmetry:** `-am/-m` is suppressed at line start/interior (`0.1x–0.2x`) and spikes **`7.7x`** at line-final position, accompanied by monotonic word-length shortening (`5.55 → 5.14 → 5.18 → 5.12 → 4.74` chars).
     - **4-word alternating skeleton:** `CH -> QO -> CH -> QO` occurs `126` times across `41` distinct folios (`4.51x` lift over marginal independence).

---

## 4. Limitations (Consistent with This Repository's Standards)

- None of these metrics identify a natural language, phonetic mapping, or decipherment.
- As in the main repository, Voynich B's very low internal `Prefix2 × Suffix2` MI (`0.396` bits vs `1.923` in Macer Latin) and line-bounded Brown transitions remain unexplained by ordinary running alphabetical prose.
- Rather than claiming a decoding, these 4 reproducible gaps provide concrete quantitative targets that any future meaningless generator or encoding model must simultaneously satisfy to match Beinecke MS 408.
