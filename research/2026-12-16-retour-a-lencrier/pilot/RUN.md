# Operating the quill pilot offline

**With real participants, first read [the protocol](METHODS.md).** The software is for the coordinator, keeper, reader and witness. A volunteer needs only [two printed pages](Voynich-Quill-Pilot-EN-v1.1.pdf). No personal data or recordings are requested on GitHub.

## Environment and custody

Use a private work area outside the repository, with separate access for each role. Keep scan-only folders physically separate from keys, films, original filenames, metadata and consent records. Examples use paths relative to this code folder. Place actual data elsewhere. Set restrictive local permissions, for example `umask 077` on Unix. No code here uploads anything.

Use one fixed Python, NumPy and Pillow environment. The reference environment is Python 3.12.16, NumPy 2.3.5 and Pillow 13.0.0. Before any scans, record the repository revision, command `python3 -c 'import pilot; print(pilot.method())'` and operating environment with a witness. The method digest covers the exact bytes of METHODS.md, optics.py, pilot.py and the three software versions. Keep line endings unchanged. Changing a dependency or covered file between stages closes the gate.

```sh
python3 -m unittest -v test_pilot
python3 pilot.py forms ../my-empty-forms
```

The `forms` command requires a new folder. The [blank copies](blank/) are identical. The unit tests create artificial rectangles, fake event tables and placeholder bytes in a temporary folder. They test calculations, controls and file handling. They do not simulate ink physics or calibrate the method against people.

## 1. Keeper, one page at a time

Generate an unused random ID with `python3 -c 'import secrets; print(secrets.token_hex(6))'`. Agree on it before recording and retain a private assignment ledger. A coordinator must check that no writer, film or sheet is used across slots or stages. Set up separate, private output directories. After consent, recording and review, transcribe [events.csv](blank/events.csv) without reordering physical lines. Ineligible attempts remain in the private ledger. Never correct a draw or guess an obscured event to make a file pass.

* Enter uppercase A, B, C or D in both `drawn` and `seen`. A discrepancy stops the session.
* Enter elapsed video times in **integer milliseconds**. For example 12.375 seconds becomes 12375. Enter 1 for a dry line and 0 otherwise. A dry line stays in the experiment.
* Keep one lossless, stripped, upright RGB file. Use a byte-for-byte copy named `D1.scan` inside the scan-only directory. Use the same code for its receipt and coordinates. The extension is neutral. The files are PNG or TIFF. Do not rename the film or log into this directory.

Example on the keeper's computer, substituting a real random ID, actual ppi and private paths. The `--verified` flag records a human action in the procedure. It does not make the program check film content, permissions or eligibility.

```sh
python3 pilot.py seal D1 "$SESSION" 600 /private/dev/D1.scan /private/film/D1.mov \
  /private/ledger/D1.csv /private/keys/D1.key.json /private/dev/D1.receipt.json --verified
```

The receipt binds the slot, random ID, ppi, file SHA-256, decoded RGB SHA-256 and salted commitment. The key includes a random 256-bit nonce, film digest and event list. Keep the nonce secret with the key. A raw hash of the gesture order alone would be guessable. Store the receipt and printed digest with the witness before releasing any scan. Send only the clean scan and receipt privately to the reader. Do not send the key, ledger, film or keeper sheet. Hold V1–V6 entirely until development passes.

## 2. Reader and witness, development

A development folder must contain only D1.scan, D1.receipt.json, D1.csv and the analogous D2 files. Make each coordinate file using [dev-boxes.csv](blank/dev-boxes.csv), following [the placement rules](METHODS.md). Label rows by physical line 1–16. Specify native pixel coordinates with right and bottom endpoints excluded. Use disjoint word rectangles, each side at least half the control-square edge. At 600 ppi that edge is 48 pixels. A blinded reader should cross-check order and geometry, record any ambiguous placements and file all coordinates with the witness before measuring. Do not run the extractor repeatedly to choose boxes. Use a fresh output outside the scan folder.

```sh
python3 pilot.py lock dev /private/dev /private/locks/dev.json
```

The witness keeps the original prediction file and printed SHA-256 digest outside the reader's control, recording receipt time before key release. A filter failure exits with status 3 and saves the unsuccessful result. Stop with both development keys sealed and no validation scans released. A malformed or incomplete batch stops without a scientific decision. Document the problem.

After a filter pass, a verifier obtains only D1 and D2 keys. Use the digest the witness retained earlier, never a digest freshly computed on the file about to be checked.

```sh
python3 pilot.py reveal dev /private/dev /private/locks/dev.json \
  "$DEV_LOCK_SHA" /private/dev-keys /private/reports/dev.json
```

Proceed only if the printed result is `dev_pass` and the witness has checked the report, identity register, film review, exact hashes, originals, timestamps and slot assignments. Preserve the report and digest independently. `stop_dev` ends the attempt. Do not put a held key in the development key folder.

## 3. Reader and witness, six reserved writers

Use [held-boxes.csv](blank/held-boxes.csv), not the development form. All six pages must be present in their own directory. Hold all answers until the witness has archived the file with every prediction, including abstentions. Substitute the independently stored report digest from step 2 in both commands.

```sh
python3 pilot.py lock held /private/held /private/locks/held.json \
  --dev /private/reports/dev.json "$DEV_REPORT_SHA"
```

Only after the witness has separately secured the prediction file and its digest may the verifier receive the six keys.

```sh
python3 pilot.py reveal held /private/held /private/locks/held.json \
  "$HELD_LOCK_SHA" /private/held-keys /private/reports/held.json \
  --dev /private/reports/dev.json "$DEV_REPORT_SHA"
```

`reveal` checks the retained digest, recomputes the blind predictions from the scans, then compares each key to its receipt. A per-set tie or missing primary reading cannot become a hit. Compare the primary count against an independent hand tally of the 24 filmed events. Check all six writer totals, the A–B comparisons, abstention count, timing, first-word and width diagnostics. Keep the report private. Release only consented aggregate results, including deviations, uncertainty and failures.

| Status | Action |
|---|---|
| `stop_held` | The complete batch misses at least one of the two primary targets. Retire this rule. |
| `timing_confounded` | The primary targets pass but duration also reaches the writer threshold. No isolated refill effect. |
| `eligible_for_new_modern_test` | Review diagnostics and design a separate free-text test. No transfer to historical scans. |
| Missing, compromised or invalid material | Report what prevented a valid test. Do not treat unavailable evidence as a negative result. |

## Limits of the software

A digest is neither a trusted timestamp nor proof of independent custody. An altered file paired with a newly supplied digest can circumvent the intended procedure. This is why an independent witness retains the originals and hashes. The code rejects exact file or RGB duplication across batches. It cannot recognize every recropped sheet, every reused writer or an untruthful log. It does not verify real ppi, inspect the film, detect concealed metadata or prove that blind work actually happened. The keeper and coordinator must verify those points. Stop on a compromised protocol even if a program prints a pass.
