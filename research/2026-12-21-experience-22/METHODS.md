# Replaying the entry inventory

21 December 2026 · [French report](RAPPORT.md) · [Decision rules](PROTOCOLE.md)

This note documents prior public use of entry identifiers. It does not evaluate the proposed readings. Run from the repository root with Python 3.9 or later and its standard library.

```sh
cd research/2026-12-21-experience-22
python3 -B reproduire.py --check
python3 -B -m unittest -q test_reproduire
shasum -a 256 -c MANIFEST.sha256
```

With no arguments, `python3 -B reproduire.py` writes UTF-8 CSV with LF endings to stdout. Only `--check` reads [NOTICES.csv](NOTICES.csv), after reconstructing the file in memory. A difference returns a nonzero exit code. The [manifest](MANIFEST.sha256) also covers changes to inputs that leave the CSV unchanged.

## What was recorded

The four inputs are a dated extraction of public metadata. The replay starts after extraction and uses no network. The original directories can change.

1. [registre.txt](inputs/registre.txt) pairs each one-based line number with the entry identifier in Jorge Stolfi’s [December register](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/bencao/ctp/bencao-5.utf), SHA-256 `19143f7b91fc14bbdfdb961c57ffc2e61f2d7b8b11620b9b507d57466b91db0b`. The 365 standalone headings plus the heading on line 296 give 366 IDs. Ignore references in editorial comments. The MADD annotation and b1.2.070 share that line.
2. [fevrier.txt](inputs/fevrier.txt) lists the 359 heading IDs in the [February archive](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/bencao/ctp/SAVE/2026-02-22-110000/bencao-3.uts), SHA-256 `fd4a864f7128fd629ace9f9ce0d984d2c65f9aff0106022aa3a24892eaae2f31`. Membership measures identifier persistence. Titles and contents can change under the same ID.
3. [index.txt](inputs/index.txt) retains relevant filenames relative to [Notes/077/](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/). We extracted the names in the table below from public directory listings. No file contents or full directory pages are bundled.
4. [mentions.json](inputs/mentions.json) records 21 cited IDs and the inclusive interval in [Stolfi’s May post, no. 534](https://www.voynich.ninja/thread-4746-page-54.html), plus 52 codes from his [November list](https://www.voynich.ninja/showthread.php?mode=threaded&pid=95308&tid=4746). We selected the relevant lists and extracted the identifiers. The interval boundaries and the precautionary `revision` flag are editorial annotations. The latter follows lines 41–49 of the December register, where b3.3.579 is listed in a split involving b3.3.080. Its independence is uncertain.

| Source | Names | Selection |
|---|---:|---|
| [bencao/clean/wh](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/bencao/clean/wh/) | 72 | Four-letter code, hyphen, ID and .utf extension. The [py](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/bencao/clean/py/) and [en](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/bencao/clean/en/) lists had the same basenames. |
| [cribs](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/cribs/) | 94 | Four-letter entry codes with .cribs or -new.cribs suffix, excluding NONE. Both versions count once per code. |
| [by-hand](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/by-hand/) and [JUNK](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/by-hand/JUNK/) | 12 + 23 | ID-named .txt files, including numbered copies. The [report](RAPPORT.md) links the additional passage references checked by inspection. |
| [dics](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/dics/) | 395 | Code, passage and variant in the filename. Omit aggregate files. Each of the 79 distinct pairs has variants 0 through 4. |

## Decisions and limits

The script joins by ID and then by code. It rejects ambiguous mappings, unknown references and incomplete variant groups. The first applicable row in the report determines the class. Separate flags preserve overlapping sources. For example, b1.2.023 occurs in the May list and interval and has a manual file, so its class is `ancien`. The five ROOS filenames count as one passage. The [tests](test_reproduire.py) also alter a temporary copy of the metadata to exercise both reclassification and rejection.

The 59 identifiers include six older references whose titles may have changed. The 254 with no specific trace remain unresolved. Under rule 4, every `admissible` value stays zero until an independent record establishes a reserve. These totals count identifiers, and neither the number of attempts nor the correctness of readings follows from them.

OpenAI Codex assisted with source review, extraction, implementation, tests and drafting. This is a recount of the cited metadata. No third-party program was run or adapted. Source texts, images and forum posts remain with their respective rights holders. Public access does not confer redistribution rights. The included metadata consist of factual references for checking the inventory.
