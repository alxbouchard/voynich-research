# Recovering the inputs to phases 37–51

See the [French replay guide](../docs/REPRODUCTION_37_51.md) for the tested commands, requirements, results and outstanding gaps. From the repository root, the following checks require Python 3.9+ with assertions enabled. They do not use the network or fit any model.

```sh
python3 -B tools/restore_phases.py audit
python3 -B tools/test_restoration.py
python3 -B tools/recount_127_146.py
python3 -B voynich_phase51/evaluator.py --self-test
```

To run a small offline replay, use a new directory outside this checkout. The staging command creates a workspace containing a phase subdirectory and any necessary sibling paths. Pass the workspace to the runner.

```sh
work="$(mktemp -d)"
python3 -B tools/restore_phases.py stage 47 "$work/p47"
python3 -B tools/replay_37_47.py 47 "$work/p47"
```

## Inventory and trust limits

* [archives.csv](archives.csv) identifies the original phase 37–50 delivery archives, their file counts, byte lengths and SHA-256 digests, and those of the internal inventories. With all 14 original ZIPs available, add `--archives DIR` to `audit`. The ZIPs themselves remain outside Git.
* [files.csv](files.csv) has one record per archived path. Phase 51 uses the 242 entries in its [freeze](../voynich_phase51/FREEZE.json) plus the freeze and [registration](../voynich_phase51/REGISTRATION.json) files. The original local commit is unavailable from the public repository. Reconstructing file contents cannot reconstruct Git ancestry or prove when an experiment was specified.
* All offsets and sizes are in **bytes**. Digests are SHA-256 of the original bytes before any checkout newline conversion. The same input may occur at several paths. The three embedded storage modes cover 1,811 records offline.
* `file` points to a Git path. `gzip` points to a single compressed object. For `packed`, verify the entire gzip file against [payloads.csv](payloads.csv), decompress it, take the slice `[offset:offset+bytes]`, and verify the slice against the row. These packs are concatenations of data and historical text. There is no object deserialization. The packs include original publication notes when an updated guide occupies the Git path.
* `remote` requires an original input or an explicit `--download`. The downloader checks allowed HTTPS hosts, pinned GitHub revisions, file lengths and digests. `manual` requires the two phase 44 JPEGs as specified in its [guide](../voynich_phase44/REPRODUCTION.md). Supply a directory of original inputs with `--inputs DIR`, where DIR has the structure *inside* a phase. A verified original `--archive FILE` is another option for phases 37–50.
* `image` is derived from authenticated material. The [PNG encoding record](png_encodings.json) permits recovery of historical files on the tested library builds. Unmatched digests cause staging to fail. `runtime` reconstructs 103 copies for phase 51 with four pinned substitutions. `local` denotes 27 phase 50 outputs that remain private. Do not use downloaded checkpoints for the smoke test.
* The [replay record](replay_2026-12-15.json) describes the scope actually checked in each phase. These are checks of historical software and archived input decisions. They cannot independently validate the visual judgments, the model or the meaning of a word.

## Execution boundaries

`audit` reads files and compiles project Python sources without running them. `stage` does not run downloaded research code. It verifies bytes before exporting a new workspace. Keep the original checkout, workspaces and downloaded data separate. Run only code you have reviewed in an isolated environment. In particular, the phase 43 replay uses third-party code. `replay_37_47.py` executes the authenticated replay in a temporary copy. For phases 40 and 41 it substitutes the system temporary directory for an absolute macOS path in memory. The [CTTS runner](../tools/replay_ctts.py) invokes a local Java toolchain on pinned inputs.

The phase 50 smoke runs and phase 51 data checks used an existing macOS ARM64 Python 3.9.6 installation with its scientific packages, an isolated environment and a temporary import path for [14 additional distributions](python_packages.json). The hashes document the packages used. This is a partial environment record, with no claim of a portable locked installation. No phase 51 training was started. See [source credits](../NOTICE.md) for the materials and their terms.
