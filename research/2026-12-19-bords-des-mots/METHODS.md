# Methods, sources and credits

No decipherment, no translation. This file is the technical companion of [RAPPORT.md](RAPPORT.md). The decision rules are in [PROTOCOLE.md](PROTOCOLE.md), which was committed before the program.

## What kind of contribution this is

- **A new measurement program**, [bords.py](bords.py), written on 19 December 2026 for this repository. It shares no code with the November scripts it follows up, which are not included.
- **Partly a re-measurement.** The near-corner and far-corner figures for IT2a-n, the length control and the split by hand had been obtained in November 2026 with a looser reading rule. The protocol lists them in its first section. The figures here are new runs under a stricter rule, not copies.
- **Partly new.** The second transliteration under an independent reader, the planted control, the four controls taken from this repository and the per-document recount of the volunteer texts had not been run before the protocol was committed.
- **Not an independent replication.** The same contributor and the same family of AI tools produced the November work and this one. Nobody outside has checked it.

## Order of events

| Commit | Content |
|---|---|
| `671b0cb` | Protocol only |
| `da87ffe` | Addendum 1: the `+` locus code does not mean "same paragraph"; line-break rule corrected. No program yet |
| `edef85e` | Program and the unedited output of its first run |
| later commits | Two post hoc checks added to the program, the reports, a merge of `main` after Round 7 was published, then the nine generated index lines |

Commit dates are the contributor's local clock. They were not public before the pull request, so the ordering rests on the commit history as pushed.

[Round 7](../2026-12-20-round-7/SUMMARY_EN.md) was merged into `main` after the first run and before this pull request was opened. It was read afterwards. No figure was changed because of it. The report now cites its neighbouring-word result, and the terms of the volunteer texts below were corrected from its sources note.

## Quantity

For a list of word pairs and a choice of one edge from each word, the program computes mutual information in bits from the counts, then subtracts the mean of the same quantity over 50 shuffles of the second edge among the pairs. The shuffle keeps both marginal distributions and removes the association, so the difference corrects the upward bias of mutual information computed from counts. Seeds are derived from a text label with CRC-32, so a figure does not depend on the order in which the program computes things.

Uncertainty on the two main figures comes from 200 half-samples of pages drawn without replacement. The reported range is the sixth lowest and sixth highest of the 200 values. Inside each half-sample the null is the mean of 5 shuffles. A with-replacement bootstrap is not used: repeated pages repeat pairs, which inflates mutual information computed from counts.

## Reading the transliterations

The rule is fixed in the protocol, section 3 and Addendum 1. In short: paragraph-type loci only; `<->` and any unreadable token break adjacency; `.` and `,` both count as spaces, with one sensitivity row that joins at `,`; in ZL an alternative `[a:b]` takes its first reading; an edge is one EVA character.

Two consequences worth knowing:

- The November figures bridged over unreadable tokens and drawing gaps. Under the stricter rule the IT2a-n Currier B figures move from +0.226 and +0.008 to +0.230 and +0.008.
- Folio 115r carries an inline hand change. The program follows it, which assigns that page's lines to hands 2 and 3. The November scripts dropped the page from the hand split. Hand 2 goes from 10,704 to 10,824 readable words and hand 3 from 11,551 to 11,875.

## The planted control

For each of 30 seeds the program writes a text with the same number of lines, and the same number of words in each line, as the Currier B paragraph lines of IT2a-n. The first word of a line is drawn from the Currier B word frequencies. Each following word is drawn in two steps: its first character from the observed distribution of first characters given the previous word's last character, then a word with that first character from the word frequencies. The text therefore has the manuscript's words, its line sizes and its seam table, and no other link between neighbours.

It serves two purposes. It is the positive control: the measure must return the planted near-corner value (it returns 0.227 to 0.250 for a manuscript value of 0.230). And it shows how much a seam alone leaks into the other edge pairings through the relation between a word's first and last characters.

## Controls from this repository

| Control | File | How it is read |
|---|---|---|
| Latin verse | `research/2026-11-18-opcheor-paralleles/latin/vers.tsv` | column `texte_edite`, lower case, runs of a to z; one verse is one line; line breaks are counted inside a notice |
| English prose | `voynich_phase24/sources/austen_1342.txt` | body between the Project Gutenberg start and end marks, lower case, runs of a to z; one printed line is one line; a blank line ends a paragraph |
| Self-citation sample | `voynich_phase6/data/timm_generated_text.txt` | lines not starting with `#`, whitespace tokens |
| Verbose cipher sample | `voynich_20261028/controls/generated/naibbe_ciphertext.txt` | whitespace tokens |

In the English text an apostrophe splits a word, so `don't` is read as `don` and `t`. Three accented characters in the Latin text split their words the same way.

## External controls, not redistributed

| Control | Where | Version | Terms |
|---|---|---|---|
| *Codex Seraphinianus*, OCR transliteration | [marcoponzi/codex_seraphinianus_ocr](https://github.com/marcoponzi/codex_seraphinianus_ocr), `CS_OCR_TRANSLITERATION.txt` | commit `6bc7c936462f0b3273511c4162ccfa42c11503b4`, SHA-256 `a0df6dc711b5ead2bc44c06b1ae850de65443a55248f2dbdfe08bbc6e452c5a6` | no licence stated in the repository; the codex is a work in copyright. Not copied here |
| Volunteer invented texts | [danielgaskell/voynich](https://github.com/danielgaskell/voynich), `data/gibberish_transcriptions.zip` | commit `d076a7d081f35098fa405928239595afd2e75927`, SHA-256 `a4bfa58af956603ab6607227ad640e01cb695c7b492c6914488bd30f6d0aebbe` | the authors' modified MIT notice in the repository's README covers the invented texts and asks that the [2022 paper](https://ceur-ws.org/Vol-3313/paper4.pdf) be cited; a copy of the notice is [in this repository](../2026-12-20-round-7/GASKELL_BOWERN_NOTICE.txt). Not copied here |

In the Seraphinianus file, upper and lower case are different signs and are kept apart. In the volunteer texts, tokens are lower-cased, leading and trailing punctuation is stripped, and a token with any other non-letter (the archive uses `_` for unclear signs) breaks adjacency. Two of the 38 documents have fewer than 100 neighbouring pairs and are not scored. All 38 are kept in the list; study 133 notes that three are by the experimenters. [RESULTATS.json](RESULTATS.json) holds one line of derived figures per document, no text.

To include them:

```sh
python3 -B research/2026-12-19-bords-des-mots/bords.py \
  --seraphinianus /path/to/CS_OCR_TRANSLITERATION.txt \
  --gibberish /path/to/gibberish_transcriptions.zip
```

The program reads the archive in memory and extracts nothing. It stops if a digest differs.

## After the first run

No programming error was found, and no figure of the first run was changed: the output committed in `edef85e` is reproduced value for value by the current program. Two checks were added after the first-run figures had been seen. They sit under the key `post_hoc` in the results and are used by no decision.

1. **Other edge pairings in the planted texts.** The protocol compared only the far corner. After seeing that the manuscript's first-with-first value (0.052) was larger than its far corner, the same thirty planted texts were measured on first-with-first and last-with-last.
2. **Vowel or consonant in the Latin verse.** After seeing that Macer has a near-corner value as large as the manuscript's, each edge was reduced to vowel (`a e i o u y`) or consonant. 0.114 of the 0.265 bits remain.

A count of how many Currier B blocks exceed the 90th percentile and the maximum of the volunteer documents was also added under the same key. It is arithmetic on first-run figures.

## Deviations from the protocol

- The protocol's section 3 misread the `+` locus code. This was caught and corrected in Addendum 1 before any measurement. Both versions of the line-break figure are in the results.
- The protocol says "median" for the thirty planted values. With an even count the program reports the sixteenth lowest.
- R4 for Latin verse: the prediction failed, since the far corner is well under a third of the near corner. The stricter condition that would have forced the verdict to say "does not separate from verse" was missed on all word pairs (0.035 for 0.026 allowed) and met on long words (0.017 for 0.024 allowed). The report states both and goes no further.

## What was not done

- The generators of this repository were not run. Open pull request 7 reports a figure for `fabriquer4.py` with its own measure.
- No line was added to `DECOUVERTES.md` and no study number was taken. Both are left to the maintainer, since several open pull requests touch the same lists. The two generated inventories that record this folder, `sources/documents.csv` and `sources/links.csv`, were rebuilt with `tools/catalogue.py build` in a separate final commit: nine added lines, with empty identifiers.
- The false-space candidates isolated in pull request 7 were not tested against the seam.
- No bifolium, quire or section stratification. No test on labels.
- The November material that is not in this folder (generators, a metric battery, label tests, a 71-language panel) is listed with its status in [AUDIT.md](AUDIT.md). None of its figures is asserted here.

## Checks run

- `python3 -B tools/check_handoff.py` on a clean checkout of `816e49d80f5451d258511b551060feb070ea9d41`, the commit the branch started from: PASS.
- `main` then moved to `4ddcea598c2ee03773de39fd784a147361d1916f` (Round 7) and was merged into the branch. None of the six inputs changed; the program checks their digests at every run.
- The same check with this folder present and the catalogue not yet rebuilt: every check passes except `catalogue`, which reports `stale documents.csv, run build`. After `python3 -B tools/catalogue.py build`: PASS.
- `python3 -B research/2026-12-19-bords-des-mots/bords.py --verify research/2026-12-19-bords-des-mots/RESULTATS.json`, with and without the two external files, under Python 3.15 and 3.9.

## Credits

- **Transliterations.** René Zandbergen, Gabriel Landini and Takeshi Takahashi, with the full contribution history in the ZL and IT file headers. Hand identification in `$H` by Lisa Fagin Davis, as stated in `voynich_20261028/data/000_README.txt`.
- **Latin verse.** *De viribus herbarum* (Macer Floridus), Latin Wikisource revision and Corpus Corporum as credited in [this repository's notice](../2026-11-18-opcheor-paralleles/latin/SOURCE.md), CC BY-SA 4.0. Read in place, not copied.
- **English prose.** Jane Austen, *Pride and Prejudice*, Project Gutenberg no. 1342, as kept in phase 24.
- **Self-citation sample.** Torsten Timm's generator, MIT, as kept in phase 6.
- **Volunteer invented texts.** Daniel E. Gaskell and Claire L. Bowern, 2022, *Gibberish after all? Voynichese is statistically similar to human-produced samples of meaningless text*, CEUR Workshop Proceedings, International Conference on the Voynich Manuscript 2022, University of Malta. Copyright 2022 the authors, modified MIT notice. Only one line of derived figures per document is kept here.
- ***Codex Seraphinianus* transliteration.** Marco Ponzi's OCR transliteration. Only derived figures are kept here.
- **Naibbe sample.** The control text kept under `voynich_20261028/controls/generated/`, with Michael A. Greshko's licence beside it (`LICENSE_GRESHKO`).
- **Earlier descriptions of the dependence across spaces.** Prescott Currier; Emma May Smith and Marco Ponzi, 2019, both already cited by study 86. The verse-like behaviour of the line: Tessio22, `voynich-statistical-tests`, MIT. The page-first words mentioned in the audit: John Grove, as recorded in Jorge Stolfi's notes.
- **AI tools.** Gemini (Google) for the first November session; Claude (Anthropic) for the November audit and, as Claude Fable 5.2, for this protocol, program and report; Grok (xAI) for July work that is not in this folder. Model versions for the earlier sessions were not all recorded.

## Reuse

The program in this folder is offered under the MIT licence, and the texts and results under CC BY 4.0, by the contributor. Third-party sources keep their own terms. This does not change the terms of anything else in the repository.
