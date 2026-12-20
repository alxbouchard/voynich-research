# Protocole · Protocol

19 décembre 2026 (heure locale), 20 décembre UTC. **Aucun déchiffrement, aucune traduction.**

**En bref.** On mesure, entre deux mots voisins d'une même ligne, quelle paire de bords porte de l'information : la fin du premier mot avec le début du second (les deux signes qui touchent l'espace), ou le début du premier avec la fin du second (les deux bords éloignés). Une partie de ces mesures a déjà été vue en novembre 2026 sur une seule transcription. Ce protocole fixe, avant tout nouveau calcul, les règles de lecture des fichiers, les témoins et les seuils. Il est déposé seul, dans un commit qui précède le programme et les résultats.

The rest is in English so that the method is accessible. The report with the question and verdict is in French.

## 1. What had already been seen when this was written

This is not a blind study. Stated plainly:

- **Seen, November 2026, IT2a-n only, with a looser reading rule** (adjacency was bridged over unreadable tokens and over `<->` gaps; uncertainty from half-samples of lines): Currier B near-corner and far-corner excess (+0.205 and +0.007 over all pairs, +0.226 and +0.008 within lines), the same with both words of length ≥ 5 (+0.154 and +0.005), the split by hand `$H` for hands 1 to 3, and two external comparisons (Codex Seraphinianus, an English novel).
- **Seen second-hand, not independently measured:** an earlier AI-run session reported that the near-corner coupling falls to about zero across line breaks, that it repeats on ZL3b-n, and per-document values for the Gaskell and Bowern volunteer texts. Those figures came from that session's own scripts and are treated here as claims to check.
- **Not seen before this protocol:** any figure from the program described below. In particular the ZL3b-n figures from an independent reader, the effect of the stricter reading rule, every in-repository control (Macer, Austen, Timm and Schinner, Naibbe), and the planted control of section 5.

Thresholds below were chosen with the November IT2a-n figures in view. They are therefore not a test of those figures. They are a test of whether the pattern survives a second transliteration, a stricter reading rule, new controls and one new question.

## 2. Inputs

All primary inputs are files already in this repository. The program checks each SHA-256 and stops on a mismatch.

| Role | Path | SHA-256 |
|---|---|---|
| Manuscript, primary | `voynich_20261028/data/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| Manuscript, second transliteration | `voynich_20261028/data/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| Latin verse | `research/2026-11-18-opcheor-paralleles/latin/vers.tsv` | `ccbb4145e1e00f3f5a55259a47e661da39d514ebe53618eacf98f956db4c6b34` |
| English prose | `voynich_phase24/sources/austen_1342.txt` | `48e0522844402a86a3ea98f0947ba85ea54838db3c59022299298ed968a5a163` |
| Self-citation generator sample | `voynich_phase6/data/timm_generated_text.txt` | `75e3bab72b7b9104d43efa048a17d53986df8f54088f9b4a2a9c9fb578c1bce2` |
| Verbose cipher sample | `voynich_20261028/controls/generated/naibbe_ciphertext.txt` | `0a513353388ab77af3650c2e9906bc8d5d9563f90bee3fa34ebc7f4089891f60` |

Two external controls are optional and are not redistributed. The program runs them only when given a local path, checks the digest, and otherwise marks the section as not run.

| Role | Source | Pinned version |
|---|---|---|
| Asemic codex | `CS_OCR_TRANSLITERATION.txt`, github.com/marcoponzi/codex_seraphinianus_ocr | commit `6bc7c936462f0b3273511c4162ccfa42c11503b4`, SHA-256 `a0df6dc711b5ead2bc44c06b1ae850de65443a55248f2dbdfe08bbc6e452c5a6` |
| Volunteer invented texts | `data/gibberish_transcriptions.zip`, github.com/danielgaskell/voynich | commit `d076a7d081f35098fa405928239595afd2e75927` (the revision already cited by study 133), SHA-256 `a4bfa58af956603ab6607227ad640e01cb695c7b492c6914488bd30f6d0aebbe`, 38 text files read from the archive without extraction |

The two transliterations describe the same manuscript. Agreement between them is a check on reading conventions, not a second sample.

## 3. Reading rule, fixed here

- **Loci.** Paragraph-type loci only: the locus type begins with `P`. Labels, circles and rings are excluded.
- **Page variables.** Currier language from `$L`, hand from `$H` (Lisa Fagin Davis' identification, per the file's README). An inline `<@H=n>` tag changes the hand for the rest of that page.
- **Markup.** `<!…>` comments, `<%>` and `<$>` are removed. `<->` is a break: no pair is formed across it. In ZL, an alternative `[a:b]` is replaced by its first reading.
- **Word separators.** Both `.` and `,` are treated as spaces. One sensitivity row for ZL joins the groups at `,` instead.
- **Readable token.** A token made only of the letters a to z after the steps above. Any other token (containing `?`, `{…}`, `@…;`, digits or an apostrophe) is unreadable. It is dropped **and it breaks adjacency**: no pair is formed across it.
- **Within-line pair.** Two readable tokens that are immediate neighbours in the same locus, with no break between them.
- **Line-break pair.** The last token of a paragraph locus and the first token of the next locus on the same page, when that next locus is marked as a continuation (`+`) and both tokens are readable and unbroken at the join.
- **Edge.** The first or the last single EVA character of the token. EVA characters are labels for strokes, not letters.

## 4. Quantity

For a set of pairs, mutual information in bits between the two chosen edges, computed from counts, minus the mean of the same quantity after shuffling the second edge among the pairs (50 shuffles, fixed seed). This difference is called the excess. Four edge pairings are reported for neighbours `w1 w2`:

| Name | Edges | In words |
|---|---|---|
| near corner, E→S | last of `w1`, first of `w2` | the two characters flanking the space |
| far corner, S→E | first of `w1`, last of `w2` | the two outer edges |
| S→S | first of `w1`, first of `w2` | |
| E→E | last of `w1`, last of `w2` | |

**Uncertainty.** 200 half-samples of pages, without replacement, fixed seeds; the 2.5 and 97.5 percentiles are reported. Pages are folio sides as numbered in the file. Pages of one bifolium, quire or hand are not independent, so these ranges are a floor on the real uncertainty. No ratio of excesses is used as a headline: the far-corner value is small and a ratio of it is unstable.

## 5. Decisions fixed before measurement

One run. Thresholds are not adjusted afterwards. A programming error found after the first run is corrected and logged in `METHODS.md` with the figures before and after.

**R1. Second transliteration.** Currier B, within-line pairs, ZL3b-n. The one-corner pattern is replicated if the near-corner excess is at least 0.15 bit and the far-corner excess at most 0.03 bit. Otherwise it is reported as not replicated on ZL. The same figures on IT2a-n under the stricter reading rule are reported next to the November figures.

**R2. Positive control.** A planted text with a seam rule and nothing else: same number of lines and words per line as the Currier B paragraph lines of IT2a-n; first word of each line drawn from the Currier B word frequencies; each next word drawn by first choosing its first character from the observed table of first characters given the previous word's last character, then a word with that first character from the word frequencies. Thirty seeds. The control passes if the median near-corner excess of the thirty texts lies between 0.75 and 1.25 times the manuscript's. **If it fails, R3 is not interpreted.**

**R3. Is the far corner only a leak from the seam?** This is the new question. In a planted text the far corner can still carry a little information, because inside real words the first and last characters are related. Compare the manuscript's far-corner excess (Currier B, IT2a-n, within lines) with the thirty planted values.

- If it is at most the largest of the thirty, the manuscript's far corner is not distinguishable from a seam leak, and the description "one corner only" stands in its strong form.
- If it is larger than all thirty, there is a dependence between neighbouring words beyond the seam. The strong form is then false, and the residue (manuscript minus planted median) is reported.

Descriptive only, no threshold: the same comparison after removing pairs of two identical words from the manuscript.

**R4. Controls already in the repository.** Predictions written before the run.

- *English prose (Austen)*: both corners carry information; far-corner excess at least one third of the near-corner excess.
- *Latin verse (Macer)*: same prediction. Tessio22 reports that verse shares the within-line and line-break behaviour of the manuscript. **If Macer instead shows a near-corner excess of at least 0.15 bit with a far-corner excess at most one tenth of it, then the one-corner pattern does not separate the manuscript from verse, and the report's verdict must say so.**
- *Timm and Schinner sample*: near-corner excess at most 0.10 bit.
- *Naibbe sample*: no prediction of our own. Reported as measured.

**R5. Hands.** For each of hands 1, 2 and 3, in each transliteration, within-line pairs: near corner at least 0.08 bit and far corner at most 0.03 bit. A hand with fewer than 1,500 readable paragraph words is reported as too small and is not scored.

**R6. Length.** Currier B, both words at least five characters long: near corner at least 0.10 bit and far corner at most 0.03 bit, in each transliteration.

**R7. Line breaks.** Currier B, line-break pairs: near-corner excess at most 0.05 bit in each transliteration. This checks an earlier unaudited figure of ours and should agree with Tessio22 and with the open pull request 7 of this repository, which report the same collapse.

**R8. External controls, when available.** Codex Seraphinianus: within-line near and far corner, all lengths and length ≥ 5 (already seen in November: both corners coupled). Volunteer texts: near and far corner per document over all neighbouring pairs, recomputed from the archive. For comparison, Currier B is cut into consecutive blocks of about 270 words and each block is measured the same way. A document or block with fewer than 100 neighbouring pairs is not scored. The archive's 38 documents are all kept; study 133 notes that three of them are by the experimenters. The criterion "near corner above 0.15 and far corner below 0.05" is inherited from the November work, where it was chosen after looking; counts under it are descriptive.

## 6. What would overturn the description

- R1, R5 or R6 failing on ZL3b-n: the pattern would then depend on one transliteration's conventions.
- R4 Macer showing the manuscript's pattern: the pattern would then be a property of verse lines, not of this text.
- R3, second outcome: "one corner only" would be an overstatement, to be replaced by "mostly the seam".
- Any later demonstration that a different reading rule for spaces (for instance, treating a class of spaces as false) removes the near-corner excess. Open pull request 7 isolates candidate false spaces; this protocol does not test that.

## 7. What this cannot show

A seam rule is easy to imitate. Study 79 of this repository already adds an "accord" gesture to its generator, and other work reports that seam statistics can be matched by generators with no message. Passing or failing these thresholds therefore says nothing about meaning, cipher, language, intent or how the book was made. The measurements describe where the dependence between neighbouring words sits. They do not explain it.

## Addendum 1, before any run of the program

19 December 2026 (local). Written after the first commit of this protocol and before the program existed. No measurement had been made.

**Error in section 3.** The reading rule assumed that the locus code `+` marks a continuation inside a paragraph. A count of the locus codes shows otherwise: about 500 of the roughly 3,800 `+` paragraph loci in each transliteration begin with the paragraph-start mark `<%>`, and each of them follows a locus that ends with `<$>`. The `+` code marks a following line, not a paragraph continuation. This count read the markup only; no edge statistic was computed.

**Correction.** A line-break pair is formed only when the next locus is on the same page, is coded `+`, **does not begin with `<%>`, and the current locus does not end with `<$>`**. R7 is judged on these within-paragraph line breaks. The figure under the literal rule of section 3, which also joins the end of one paragraph to the start of the next, is reported beside it and is not used for the decision.

Nothing else changes.
