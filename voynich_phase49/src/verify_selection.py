#!/usr/bin/env python3
"""Independent source/selection reconstruction; never imports the preparation code.

Stdlib only. No Java, solver outputs, scores, candidate keys or cleartext readings
are consulted. The only output is results/SELECTION_VERIFICATION.json.
"""
import bisect
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
CHECKS = []


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(name, condition, details=None):
    entry = {"check": name, "passed": bool(condition)}
    if details is not None:
        entry["details"] = details
    CHECKS.append(entry)


def load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def without_tags(payload):
    """Scan inline IVTFF tags instead of using the preparer's substitution."""
    visible, tags = [], []
    index = 0
    while index < len(payload):
        if payload[index] != "<":
            visible.append(payload[index])
            index += 1
            continue
        end = payload.find(">", index + 1)
        if end < 0:
            visible.append(payload[index:])
            break
        tags.append(payload[index + 1:end])
        index = end + 1
    return "".join(visible).strip(), tags


def folio_fold(number):
    return int.from_bytes(hashlib.sha256(number.encode("ascii")).digest(), "big") % 3


def read_source(relative):
    """Rebuild records from headers, with explicit complete-line exclusions."""
    data = (ROOT / relative).read_text(encoding="utf-8")
    metadata, current_page = {}, None
    accepted, rejected, prose = [], [], []
    for source_line, line in enumerate(data.splitlines(), 1):
        if not line.startswith("<") or ">" not in line:
            continue
        address, payload = line[1:].split(">", 1)
        if "," not in address:
            if address.startswith("f") and "." not in address:
                current_page = address
                metadata = {}
                for item in payload.replace(">", " ").split():
                    if len(item) > 3 and item[0] == "$" and item[2] == "=":
                        metadata[item[1]] = item[3:]
            continue
        locus, kind = address.split(",", 1)
        page, separator, row_number = locus.rpartition(".")
        match = re.fullmatch(r"f([0-9]+)[rv][0-9]*", page)
        if not separator or not row_number.isdigit() or not match:
            continue
        if len(kind) < 2 or kind[1] != "P" or kind[0] == "!":
            continue
        assert current_page == page, (relative, source_line, current_page, page)
        cleaned, tags = without_tags(payload)
        reasons = []
        if "-" in tags or "~" in tags:
            reasons.append("explicit_interruption")
        if not cleaned or any(char not in "abcdefghijklmnopqrstuvwxyz.," for char in cleaned):
            reasons.append("non_literal_or_uncertain_transcription")
        record = {"locus": locus, "page": page, "physical_folio": match[1],
                  "fold": folio_fold(match[1]), "meta": dict(metadata),
                  "source_line": source_line, "tags": tags, "reasons": reasons}
        prose.append(record)
        if reasons:
            rejected.append(record)
            continue
        words = [word for word in cleaned.replace(",", ".").split(".") if word]
        if words:
            record["words"] = words
            accepted.append(record)
    check(relative + ": unique prose loci", len({r["locus"] for r in prose}) == len(prose))
    return accepted, rejected, prose


def tokenize(words, mode):
    out = []
    for word in words:
        if mode == "eva":
            out.extend(word)
            continue
        index = 0
        while index < len(word):
            token = next((s for s in ("cth", "ckh", "cph", "cfh", "ch", "sh")
                          if word.startswith(s, index)), word[index])
            out.append(token)
            index += len(token)
    return out


def take_lines(records, mode, floor):
    selected, sequence = [], []
    for record in records:
        if len(sequence) >= floor:
            break
        selected.append(record)
        sequence += tokenize(record["words"], mode)
    assert len(sequence) >= floor
    assert len(sequence) - len(tokenize(selected[-1]["words"], mode)) < floor
    return selected, sequence


def weighted_draw(population, weights, rng):
    """Independent expression of Random.choices' cumulative-weight sampling."""
    cumulative = list(itertools.accumulate(weights))
    index = bisect.bisect_right(cumulative, rng.random() * float(cumulative[-1]),
                               0, len(population) - 1)
    return population[index]


def markov_replay(training, length, seed):
    transitions = {}
    for index in range(len(training) - 2):
        state = (training[index], training[index + 1])
        next_symbol = training[index + 2]
        counts = transitions.setdefault(state, {})
        counts[next_symbol] = counts.get(next_symbol, 0) + 1
    states = sorted(transitions)
    totals = [sum(transitions[state].values()) for state in states]
    rng = random.Random(seed)
    generated = list(weighted_draw(states, totals, rng))
    restarts = 0
    while len(generated) < length:
        counts = transitions.get(tuple(generated[-2:]))
        if counts is None:
            generated += weighted_draw(states, totals, rng)
            restarts += 1
        else:
            alternatives = sorted(counts)
            generated.append(weighted_draw(alternatives,
                                           [counts[s] for s in alternatives], rng))
    return generated[:length], {"seed": seed, "length": length,
                               "training_triples": len(training) - 2,
                               "states": len(states), "dead_end_restarts": restarts}


def main():
    frozen = load("MANUSCRIPT_FREEZE.json")
    freeze_failures = []
    for name, expected in frozen["files"].items():
        path = ROOT / name
        if not path.is_file() or digest(path.read_bytes()) != expected:
            freeze_failures.append(name)
    check("current manuscript freeze", not freeze_failures,
          {"entries": len(frozen["files"]), "mismatches": freeze_failures})
    original = load("MANUSCRIPT_FREEZE_v1.json")["files"]
    changed = sorted(name for name in original if original[name] != frozen["files"].get(name))
    added = sorted(set(frozen["files"]) - set(original))
    check("startup correction does not alter selection or input hashes",
          changed == ["src/manuscript_run.py"] and
          added == ["MANUSCRIPT_FREEZE_v1.json", "STARTUP_CORRECTION.md"],
          {"changed": changed, "added": added})

    selection = load("data/MANUSCRIPT_SELECTION.json")
    cases = load("data/MANUSCRIPT_CASES.json")
    protocol = load("MANUSCRIPT_PROTOCOL.json")
    source_reports, sources, exclusions = {}, {}, {}
    for source in ("ZL", "IT"):
        path = ROOT / "sources" / (source + ".txt")
        content = path.read_bytes()
        matches = {}
        for phase in (44, 45, 47):
            previous = ROOT.parent / ("voynich_phase" + str(phase)) / "sources" / path.name
            matches[str(phase)] = previous.is_file() and previous.read_bytes() == content
        check(source + ": inherited source identity", all(matches.values()), matches)
        rows, rejected, all_prose = read_source("sources/" + path.name)
        sources[source], exclusions[source] = rows, rejected
        rejected_loci = [r["locus"] for r in rejected]
        check(source + ": complete exclusion inventory",
              rejected_loci == selection[source + "_excluded_loci"])
        source_reports[source] = {
            "sha256": digest(content), "bytes": len(content),
            "header": content.decode("utf-8").splitlines()[:4],
            "identical_local_prior_phases": matches,
            "clean_prose_rows": len(rows), "excluded_prose_rows": len(rejected),
            "candidate_prose_rows": len(all_prose),
            "interrupted_rows": sum("explicit_interruption" in r["reasons"] for r in rejected),
            "non_literal_or_uncertain_rows": sum("non_literal_or_uncertain_transcription" in r["reasons"] for r in rejected),
            "scope": "Local byte provenance, not new visual adjudication or live source authenticity verification."
        }

    it_by_locus = {row["locus"]: row for row in sources["IT"]}
    expected_samples, expected_cases, expected_files = [], [], {}
    sample_reports, null_reports = [], []
    global_fit_folios, global_transfer_folios = set(), set()
    for group_index, (language_group, hand) in enumerate((("A", "1"), ("B", "2"))):
        group = [row for row in sources["ZL"]
                 if (row["meta"].get("L"), row["meta"].get("H")) == (language_group, hand)]
        for unit_index, mode in enumerate(("eva", "atoms")):
            sample = language_group + hand + "_" + mode
            fit_rows, fit = take_lines([r for r in group if r["fold"] in (1, 2)], mode, 3000)
            transfer_rows, transfer = take_lines([r for r in group if r["fold"] == 0], mode, 1000)
            it_rows = [it_by_locus[r["locus"]] for r in transfer_rows if r["locus"] in it_by_locus]
            it_transfer = [unit for row in it_rows for unit in tokenize(row["words"], mode)]
            missing = [r["locus"] for r in transfer_rows if r["locus"] not in it_by_locus]
            fit_folios = {row["physical_folio"] for row in fit_rows}
            transfer_folios = {row["physical_folio"] for row in transfer_rows}
            global_fit_folios |= fit_folios
            global_transfer_folios |= transfer_folios
            check(sample + ": disjoint physical folios", not (fit_folios & transfer_folios))
            check(sample + ": IT counterpart group metadata",
                  all((r["meta"].get("L"), r["meta"].get("H")) == (language_group, hand) for r in it_rows))
            alphabet = sorted(set(fit) | set(transfer) | set(it_transfer))
            symbols = {unit: "c%03d" % i for i, unit in enumerate(alphabet)}
            annotations = {r["locus"]: [t for t in r["tags"] if t not in ("%", "$")]
                           for r in fit_rows + transfer_rows if any(t not in ("%", "$") for t in r["tags"])}
            check(sample + ": no selected interruption or hidden hand override",
                  all(not r["reasons"] and not any(t in ("-", "~") or t.startswith("@H=") for t in r["tags"])
                      for r in fit_rows + transfer_rows + it_rows))
            expected_samples.append({
                "sample": sample, "currier": language_group, "hand": hand, "units": mode,
                "symbol_to_unit": {identifier: unit for unit, identifier in symbols.items()},
                "fit_loci": [r["locus"] for r in fit_rows],
                "transfer_loci": [r["locus"] for r in transfer_rows],
                "transfer_IT_loci": [r["locus"] for r in it_rows],
                "transfer_IT_missing_or_uncertain": missing,
                "fit_physical_folios": sorted(fit_folios), "transfer_physical_folios": sorted(transfer_folios),
                "fit_units": len(fit), "transfer_units": len(transfer), "transfer_IT_units": len(it_transfer)
            })
            sample_reports.append({
                "sample": sample, "group_clean_prose_rows": len(group),
                "fit_lines": len(fit_rows), "transfer_lines": len(transfer_rows), "IT_lines": len(it_rows),
                "fit_units": len(fit), "transfer_units": len(transfer), "IT_units": len(it_transfer),
                "fit_physical_folios": sorted(fit_folios), "transfer_physical_folios": sorted(transfer_folios),
                "folds": {f: folio_fold(f) for f in sorted(fit_folios | transfer_folios)},
                "IT_missing_or_uncertain": missing, "retained_nonstructural_annotations": annotations,
                "IT_units_unseen_in_manuscript_fit": sorted(set(it_transfer) - set(fit)),
                "f1r_in_reserve": any(r["page"] == "f1r" for r in transfer_rows),
                "whole_last_line_retained": True
            })
            for family in ("manuscript", "markov2"):
                fit_input, transfer_input = fit, transfer
                if family == "markov2":
                    fit_input, fit_info = markov_replay(fit, len(fit), 69000 + group_index * 100 + unit_index)
                    transfer_input, transfer_info = markov_replay(fit, len(transfer), 79000 + group_index * 100 + unit_index)
                    null_reports.append({"sample": sample, "fit": fit_info, "transfer": transfer_info,
                                         "transfer_unseen_in_generated_fit": sorted(set(transfer_input) - set(fit_input))})
                directory = "data/manuscript/" + sample + "_" + family
                streams = {"fit": fit_input, "transfer": transfer_input}
                if family == "manuscript":
                    streams["transfer_IT"] = it_transfer
                for name, stream in streams.items():
                    expected_files[directory + "/" + name + ".txt"] = (
                        " ".join(symbols[s] for s in stream) + "\n").encode("ascii")
                for lang_index, target_language in enumerate(("latin", "italian")):
                    expected_cases.append({
                        "id": sample + "_" + family + "_" + target_language,
                        "sample": sample, "family": family, "language": target_language,
                        "max_homophones": 3,
                        "solver_seed": 89000 + group_index * 100 + unit_index * 10 + lang_index,
                        "input_directory": directory,
                        "fit_length": len(fit_input), "transfer_length": len(transfer_input),
                        "fit_types": len(set(fit_input)),
                        "transfer_unseen": sorted(set(transfer_input) - set(fit_input))
                    })

    check("four selections independently reconstructed", selection["samples"] == expected_samples)
    check("sixteen cases independently reconstructed", cases == expected_cases)
    check("global physical folio separation", not (global_fit_folios & global_transfer_folios))
    actual_paths = {str(path.relative_to(ROOT)) for path in (ROOT / "data/manuscript").rglob("*.txt")}
    check("exactly twenty input files", actual_paths == set(expected_files) and len(expected_files) == 20)
    file_reports = []
    for path, expected in sorted(expected_files.items()):
        actual = (ROOT / path).read_bytes()
        equal = actual == expected
        check(path + ": exact independent byte reconstruction", equal)
        file_reports.append({"path": path, "bytes": len(actual), "tokens": len(actual.split()),
                             "sha256": digest(actual), "reconstructed_sha256": digest(expected),
                             "byte_identical": equal})
    check("historical prior exposure explicitly acknowledged",
          selection.get("selection_not_historically_blind") is True
          and "not a genuinely blind historical reserve" in protocol.get("prior_exposure", ""))

    report = {
        "status": "PASS" if all(c["passed"] for c in CHECKS) else "FAIL",
        "scope": "Independent reconstruction of source parsing, selection, folio partition, symbol encoding and Markov2 input generation only; not solver, score, decipherment or semantic validation.",
        "implementation": "Stdlib, independent parser/scanner and greedy tokenizer; cumulative-weight draws use random.Random directly, without importing manuscript_prepare.py or any project module.",
        "verifier_sha256": digest(Path(__file__).read_bytes()),
        "manuscript_freeze_sha256": digest((ROOT / "MANUSCRIPT_FREEZE.json").read_bytes()),
        "sources": source_reports, "samples": sample_reports, "markov_replays": null_reports,
        "input_files": file_reports, "checks": CHECKS,
        "limitations": [
            "The inherited ZL/IT readings and their page metadata are not independently authenticated against manuscript images in this verification.",
            "A1 reserve includes f1r, historically exposed; folio separation is real but is not historical blinding.",
            "The symbol-ID alphabet is defined over fit plus both reserves; no symbol frequencies, reference score or plaintext from reserves enters key fitting. This is not a completely sealed alphabet holdout.",
            "Each selection concatenates words and lines; Markov training includes transitions across those joins. Atomic parsing is performed inside the original words before concatenation.",
            "Four matched Markov draws are reused for the two language comparisons, not eight independent null experiments. Dead-end restarts and final truncation reproduce the declared generator.",
            "The retained ZL comment !@253; at f1r.11 is dropped as an annotation. This does not assert a reading for that non-Voynich mark.",
            "The source-order, minimum-length sample is not a random representative sample of either manuscript group."
        ]
    }
    output = ROOT / "results/SELECTION_VERIFICATION.json"
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "checks": len(CHECKS),
                      "failed": [c["check"] for c in CHECKS if not c["passed"]],
                      "files_reconstructed": len(file_reports), "output": str(output)}))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
