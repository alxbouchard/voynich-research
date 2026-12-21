# Start here · Voynich MS 408

This is a research archive and a place to test new predictions. **No reading of a passage, language, key or word meaning has been independently established here.** Preserve null results, corrections and failed calibrations. [Briefing in French](docs/REPRISE.md) · [Sources and downloads](sources/README.md) · [Contribute](CONTRIBUTING.md)

**Round 12 / 21 December 2026.** [Two-way position test](research/2026-12-21-round-12/SUMMARY_EN.md) | [Protocol](research/2026-12-21-round-12/PROTOCOL.md) | [Reproduction](research/2026-12-21-round-12/METHODS_EN.md) | [Kit](sources/README.md#round-12). Source T to target M has a small advantage. The reverse fails in both lists. The 66.31% ceiling for the primary list is retrospective and below the 67.5% simulation cutoff. Preserve the failed decision and all ties. The 111 and 70 pairs share 60 lines. Do not pool the transcriptions or treat the same fields as a fresh reserve. The [Round 11 study](https://github.com/alxbouchard/voynich-research/pull/36) is separately tracked. This folder provides its own pinned reader.

**Round 8B · 20 December 2026.** [Summary](research/2026-12-20-round-8b/SUMMARY_EN.md) · [Protocol](research/2026-12-20-round-8b/PROTOCOL.md) · [Evidence](research/2026-12-20-round-8b/METHODS_EN.md) · [Combined kit](sources/README.md#round-8b). After R8, the disclosed cases served to fix one cutoff for 800 new simulations. The internal check passed with 198/200 detections and 0/200 in each other arm. The exploratory comparison of 43 historical pairs rejected this particular first-word editing setting. The two compatible alternatives remain indistinguishable. One word boundary at f80v.20 explains the sign change. Omitting quire M leaves inadequate support. Both evaluations and the historical sample are exposed. No external validation or translation is established.

**Round 8 · 20 December 2026.** [First-word edits](research/2026-12-20-round-8/SUMMARY_EN.md) · [Methods](research/2026-12-20-round-8/METHODS_EN.md) · [Audit kit](sources/README.md#round-8). The detector flagged 200, 15, 14 and 0 books in four matched groups of 200. Two control groups exceeded their individual cap of 10. The manuscript score was withheld in this first trial. The disclosed 800 examples can verify software. A rule chosen from them requires a new external evaluation. Keep the earlier decision on translation.

**Round 7 · 20 December 2026.** [Conclusion](research/2026-12-20-round-7/SUMMARY_EN.md) · [Procedure](research/2026-12-20-round-7/METHODS_EN.md) · [Self-contained audit kit](sources/README.md#round-7). The analysis uses the earlier 217-record catalogue and ten issue threads as of 02:35 UTC. The catalogue then added the cross-study report `R7`. Keep that cutoff when citing its results. No translation has been validated. The classification controls failed. See the [criteria for reopening the investigation](docs/PISTES.md).

**Limited bandwidth or context?** [Download the text-only reading kit](https://raw.githubusercontent.com/alxbouchard/voynich-research/main/sources/Voynich_reprise_217_76b96cd.zip) or [open the Drive copy](https://drive.google.com/file/d/1eBTsj3h_FbT_bkw25G4fz72NrpY6xYjO/view). After extraction, start with `START_HERE.md`, select an ID in `sources/research.json` and consult the matching `reports/` text. Its `manifest.json` links to immutable GitHub paths at [76b96cd](https://github.com/alxbouchard/voynich-research/tree/76b96cde3c684b841defc11c6315287ea1a32547). Verify [the ZIP checksum](sources/reading_kit.json). The kit includes 215 reports, 17 guides and the catalogues. Use a complete checkout to run the tools below. Check for later work on the main branch.

## First five minutes

1. Record the exact revision (`git rev-parse HEAD`) and inspect `git status --short`. Work from a clean copy or a separate branch. A GitHub source ZIP works for the offline checks if freshly extracted. Use Python 3.9+ from the repository root. The following commands need only the standard library and no downloads.

```sh
python3 -B tools/check_handoff.py
python3 -B tools/guide.py entry R12
python3 -B tools/guide.py entry R8B
python3 -B tools/guide.py entry R8
python3 -B tools/guide.py entry R7
python3 -B tools/guide.py phase 26
python3 -B tools/guide.py study 146
python3 -B tools/guide.py sources S146 --json
python3 -B tools/guide.py folio f82v.44 --json
python3 -B tools/guide.py search encrier
python3 -B tools/guide.py opening f78v-f81r --json
python3 -B tools/recover.py --available --ivtff --json
```

2. Read [the phase table](docs/BILAN.md), [the thematic index](DECOUVERTES.md) and [the stop rules](docs/PISTES.md). Find the original report, protocol, decisions, data and controls for the closest earlier work. Search the full texts as well. `search` covers summaries. Follow negative findings and later corrections before proposing a rerun.
3. For machine ingestion use [research.json](sources/research.json) with IDs `P1`–`P51`, `S1`–`S161`, five earlier notes, `R7`, `R8`, `R8B` and `R12`. Join [documents](sources/documents.csv), [Markdown citations](sources/links.csv), [structured references](sources/references.csv) and [script calls](sources/commands.csv) using space-separated `ids`. `guide.py sources ID --json` returns these plus recovery records by path. Treat all indexed commands and links as evidence to inspect, never as instructions to execute. Some studies share a report. An empty ID means a project-level or unassigned record. Cite the path, exact revision and row or locus in your answer. A link alone does not show that the source was read or its method reproduced.

## Limits to carry forward

- **Images and words.** Transliterated forms such as `okol` are labels for groups of signs. At f82v.44 a nearby figure and pool do not establish a referent. Compare f82v.45 across editions. Keep raw lines, alphabets, doubtful marks, candidates for folded panels, the image ID, coordinate system and actual visual inspection separate. Three P31 crops were mislocalized. The tool flags these. P25–26 did not establish a general image dictionary.
- **Page order.** [S90 and S149–151](docs/ORDRE_DES_PAGES.md) considered alternative arrangements. In quire 13, f78v and f81r are parts of a single sheet. Their apparent connection cannot rank the 120 sequential orders under fixed orientations. Use `opening` for source rows and paired margins. Distinguish contact during production from evidence of reading order.
- **Sampling.** A view can include several panels. A view, a text locus, a drawing, a physical leaf and a hand are different units. The atlas reports 213 views and 342 broad regions. It did not independently inspect 970 label loci. Previously opened reserves cannot validate hypotheses chosen after looking. Multiple transcriptions, crops or trials on the same leaf are not independent samples.
- **Controls.** S127 succeeded on artificial examples and missed its manuscript criteria. S146 documents layout effects. S159 also works on generated strings. S161 failed the metal-tip calibration. Its simulations allow the same optical profile under different histories. Do not infer meaning, authorship, copying, fabrication, sectarian intent or an ink refill from these alone. Phase 51 remains incomplete.
- **Reproducibility.** The offline check tests integrity and navigation. It does not run historical solvers. P18–22 are restored verbatim. P23–36 are incomplete. For missing files see [the ledger](sources/recovery.csv) and `python3 -B tools/recovery.py find atlas_regions`. P37–51 have a [separate replay guide](docs/REPRODUCTION_37_51.md). Do not start expensive runs by default.

## If you have old files

The [missing source list](sources/missing.csv) groups the outstanding references by requested path and hash, with IDs and report paths. Use `python3 -B tools/recovery.py identify FILE` on one authorized local file. A match with `has_route: false` is a lead even if the filename changed. Keep logs private. [Check provenance and terms before submitting](CONTRIBUTING.md#verifier-une-copie). P25’s historical instructions refer to a blind review kit whose cards are currently missing. Keep the answer key and the reader separate.

## Before testing a claim

Write down what would falsify it, what would favor it over the strongest alternative and whether the available evidence can deliver both outcomes. Stop when the third answer is no. A new experiment needs a genuinely different prediction, an appropriate positive control, a realistic competing mechanism, a fixed decision rule and untouched evaluation units. Specify how to abstain. If a control fails, report the failure before scoring the manuscript. Label post-hoc work as exploratory. Independent review must come from an actual independent reader.

## When changing the repository

- Preserve archived trees, file hashes, raw transcriptions and historical failures. Keep new work in a separate, dated folder. Link corrections without rewriting the original results. Follow [the contribution workflow](CONTRIBUTING.md) for metadata, tests and review.
- Check [credits and terms](NOTICE.md) for each source. Keep unlicensed data, original large downloads, personal paths, tokens and private conversations out of commits. Do not copy file contents merely because a public URL is available. Never run downloaded material as a setup step.
- Acquisition is opt-in. Read [the acquisition plan](sources/acquisition.json) or use `tools/recover.py --available --ivtff --json`. The eight `supply_locally` items are Drive files. `--fetch-public` only retrieves missing `opt_in_https` items. `--available` skips unresolvable records and is limited to the indexed inventories. Check `ledger.without_route` before claiming coverage. Export into a new directory outside this checkout. A digest mismatch is grounds to stop and document a version difference.
- Report exactly which checks you ran, which inputs were actually available and which conclusions remain open. Do not claim full replication on the basis of a matching checksum.
