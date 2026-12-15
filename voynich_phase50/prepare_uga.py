#!/usr/bin/env python3
"""Inventory the published Ugaritic/Hebrew input without inventing IPA values.

This preflight intentionally produces no training TSV or phonetic vocabulary.
It imports no upstream module and performs no optimization.
"""
import ast
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def main():
    source = ROOT / "inputs/uga-heb.small.no_spe.cog"
    data = source.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()
    expected_blob = "e512824bc946f1c841eb7bbc105a7101207c5a11"
    assert blob == expected_blob, "Published primary-source blob mismatch"
    rows = list(csv.reader(io.StringIO(data.decode("utf-8")), delimiter="\t"))
    assert rows[0] == ["uga-no_spe", "heb-no_spe"]
    assert all(len(row) == 2 for row in rows[1:])
    rows = rows[1:]
    parsed = [[[] if cell == "_" else cell.split("|") for cell in row] for row in rows]
    assert all(all(word and word != "_" for word in side) for row in parsed for side in row)
    languages = {}
    for side, name in enumerate(("ugaritic", "hebrew")):
        words = [word for row in parsed for word in row[side]]
        counts = Counter(words)
        characters = Counter(char for word in words for char in word)
        languages[name] = {
            "rows_with_words": sum(bool(row[side]) for row in parsed),
            "missing_rows": sum(not row[side] for row in parsed),
            "rows_with_alternatives": sum(len(row[side]) > 1 for row in parsed),
            "word_occurrences_in_file": len(words), "unique_word_forms": len(counts),
            "character_occurrences": dict(sorted(characters.items())),
            "symbols_outside_lowercase_ascii_letters": sorted(c for c in characters if not "a" <= c <= "z"),
            "ipa_mapping": None
        }

    transcriber = ROOT / "upstream/xib/xib/aligned_corpus/transcriber.py"
    generator = ROOT / "upstream/xib/scripts/gen_corpus_tsv.py"
    tree = ast.parse(transcriber.read_text(encoding="utf-8"))
    mapping_keys = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "_ipa_dict" for t in node.targets):
            assert isinstance(node.value, ast.Dict)
            mapping_keys = [ast.literal_eval(key) for key in node.value.keys]
    assert mapping_keys == ["got", "germ"]
    generator_tree = ast.parse(generator.read_text(encoding="utf-8"))
    imported_local_helpers = [node.module for node in ast.walk(generator_tree)
                              if isinstance(node, ast.ImportFrom) and node.module and
                              (node.module.startswith("xib.data_prepare") or node.module.startswith("xib.gothic"))]
    report = {
        "status": "INPUT_PROVENANCE_VERIFIED_PHONETIC_PREPARATION_NOT_AVAILABLE",
        "ready_for_tacl_training": False,
        "training_tsv_written": False, "ipa_values_invented": False,
        "source": {
            "path": str(source.relative_to(ROOT)), "bytes": len(data), "sha256": sha256(data),
            "git_blob_sha": blob, "primary_blob_match": True,
            "primary_commit": "480bad2487820e3737fecfdd108214efa769e34b",
            "url": "https://github.com/j-luo93/NeuroDecipher/blob/480bad2487820e3737fecfdd108214efa769e34b/data/uga-heb.small.no_spe.cog",
            "rows_without_header": len(rows), "both_sides_present": sum(bool(r[0]) and bool(r[1]) for r in parsed),
            "ugaritic_only_rows": sum(bool(r[0]) and not r[1] for r in parsed),
            "hebrew_only_rows": sum(bool(r[1]) and not r[0] for r in parsed),
            "both_sides_missing_rows": sum(not r[0] and not r[1] for r in parsed),
            "duplicate_raw_rows": len(rows) - len(set(map(tuple, rows)))
        },
        "languages": languages,
        "author_format_contract": {
            "url": "https://github.com/j-luo93/NeuroDecipher/blob/480bad2487820e3737fecfdd108214efa769e34b/data/README.md",
            "contract": "Tab-separated languages; same-row entries are cognates; underscore means missing; vertical bar separates alternatives.",
            "scope": "The small subset is documented for ACL 2019. It is not the absent TACL 2021 processed aligned corpus."
        },
        "upstream_tacl": {
            "commit": "50dd1d4133ad154d89f37c476ad7a4adff06e970",
            "rule_based_transcriber_language_keys": mapping_keys,
            "transcriber_sha256": sha256(transcriber.read_bytes()),
            "generator_sha256": sha256(generator.read_bytes()),
            "generator_imports_not_in_tacl_tree": imported_local_helpers,
            "generator_scope": "The provided main script builds Gothic/Old English data; its embedded rule map covers Gothic and the germ alias, not Hebrew or Ugaritic."
        },
        "bounded_primary_search": [
            "https://github.com/j-luo93/DecipherUnsegmented/tree/3cdd0f42572a6af5f4c386a09f322d8fbf3b8347",
            "https://github.com/j-luo93/xib/tree/50dd1d4133ad154d89f37c476ad7a4adff06e970",
            "https://github.com/j-luo93/xib/blob/ec06a4d62b8187b23966ae713f1b91a6ad4362d0/notebooks/preprocess.ipynb",
            "https://github.com/j-luo93/NeuroDecipher/blob/480bad2487820e3737fecfdd108214efa769e34b/README.md",
            "https://github.com/j-luo93/NeuroDecipher/blob/480bad2487820e3737fecfdd108214efa769e34b/data/README.md",
            "https://aclanthology.org/2021.tacl-1.5.pdf",
            "https://aclanthology.org/P10-1107.pdf"
        ],
        "missing_evidence": [
            "A primary documented conversion from this exact ASCII Hebrew symbol inventory to the intended IPA convention.",
            "The authors' TACL 2021 uga.real.small.tsv and heb.real.stems, or a reproducible source-supported reconstruction of their phonetic preprocessing."
        ],
        "next_step": "Preserve raw forms and cognate evaluation labels. Obtain an explicit primary mapping before writing IPA fields. Any later reconstructed dataset must have a distinct manifest and must not be described as an exact paper replication.",
        "not_semantic_validation": True,
        "limitations": [
            "No mapping is inferred from cognate pairs or shared character spellings.",
            "No alphabetic ASCII label is silently treated as an IPA phoneme.",
            "Failure to locate a mapping in this bounded audit does not establish that no mapping exists elsewhere.",
            "Counts describe the published file, not historical corpus frequencies or successful decipherment."
        ]
    }
    destination = ROOT / "UGA_PREPARATION_AUDIT.json"
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "data_rows": len(rows),
                      "unique_words": {k: v["unique_word_forms"] for k, v in languages.items()},
                      "output": str(destination)}))


if __name__ == "__main__":
    main()
