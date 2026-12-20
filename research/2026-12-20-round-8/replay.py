"""Offline R8 handoff. The full replay needs two already archived text inputs.

Default: check the manifests and all label decisions from stored observations.
--full: also reconstruct marginal profiles, pilots, development and blind books.
No network, no changes to the checked-out evidence, no scoring of real flanks.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import audit_counts
import decide
import describe
import generate
from inventory import HASHES
import keeper

PYTHON = [sys.executable, "-S", "-B", "-X", "utf8"]
PROTOCOL = "4f398d7fd2beb016e39e4c8ef2b5f78c2f4f61bceba54a3a2b07009023412056"
PREDICTIONS = "016d41d2a6c27310e788cabaaab2a2a28d9180f6f05a8c4062878476f2d670cf"
PLAN = "b6e9f34907bb538af504e6da6493304c90e25fc4af333b9d46cd756ddcc81157"
THRESHOLD = "ff65b533c16588047dee511051a59b8d9febebb8e98541f042cdf5db85b8c33e"


def check(condition, title):
    if not condition:
        raise ValueError(title)


def digest(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()


def run(*args, cwd=None):
    return subprocess.check_output([*PYTHON, *args], cwd=cwd or BASE)


def equal(one, two):
    check(Path(one).read_bytes() == Path(two).read_bytes(), "Different bytes in " + str(one))


def file_check():
    for name, value in [("PROTOCOL.md", PROTOCOL), ("blind/plan-ouvert.json", PLAN),
                        ("blind/predictions.jsonl", PREDICTIONS),
                        ("development/threshold.json", THRESHOLD)]:
        check(digest(BASE / name) == value, name)
    f = BASE / "MANIFEST.sha256"
    lines = f.read_text(encoding="utf8").splitlines()
    seen = set()
    for line in lines:
        h, rel = line.split("  ", 1)
        path = (BASE / rel).resolve()
        check(path.is_relative_to(BASE) and rel not in seen and not (BASE / rel).is_symlink(),
              "Unsafe or repeated manifest path")
        check(digest(path) == h, rel)
        seen.add(rel)
    for item in ("PROTOCOL.md", "replay.py", "blind/plan-ouvert.json",
                 "development/books.jsonl", "generate.py", "score.py", "results/verdict.json"):
        check(item in seen, "Missing " + item)
    print("Manifest confirmed for", len(seen), "files")


def recount(tmp):
    file_check()
    audit = run(BASE / "audit_counts.py", BASE).decode()
    check(audit.rstrip().endswith("Décision arrêt"), "Independent count mismatch")
    lock = decide.group_threshold(BASE / "development")
    meta = describe.get("blind/manifeste.json")
    check(meta["sources"]["keeper_sha256"] == digest(BASE / "keeper.py"), "Keeper source")
    for key, expected in meta["sources"]["files"].items():
        if key == "profile.json":
            check(expected == generate.PROFILE_SHA256, "Profile digest")
        else:
            entry = "development/" + key if key == "threshold.json" else key
            check(digest(BASE / entry) == expected, "Frozen source " + entry)
    blind = BASE / "blind"
    plan = keeper.parse_plan((blind / "plan-ouvert.json").read_bytes(), PLAN)
    scores = (blind / "predictions.jsonl").read_bytes()
    rows = [json.loads(l) for l in scores.splitlines()]
    check(keeper.canonical_answers(rows, plan) == scores, "Noncanonical records")
    lookup = {r["id"]: r for r in rows}
    groups = {m: [] for m in generate.FAMILIES}
    for entry in plan["rows"]:
        r = lookup[entry["id"]]
        check(r["prediction"] == (r["S"] > lock["threshold"] and bool(r["adequate"])),
              "Alert mismatch")
        groups[entry["mechanism"]].append(r)
    gate = decide.decide(groups)
    check(gate == describe.get("results/controls.json"), "Controls mismatch")
    check(not gate["passed"] and describe.get("results/verdict.json") ==
          {"decision": "stop_calibration", "scored": False}, "Unexpected verdict")
    describe.build(tmp)
    for key in ("scores.csv", "descriptive.json"):
        equal(tmp / key, BASE / "results" / key)
    print("Predictions and controls verified. 200 / 15 / 14 / 0. Transfer stopped.")


def full(tmp, data, workers):
    for filename, value in HASHES.items():
        check(digest(data / filename) == value, "Transcription " + filename)
    check(run(BASE / "inventory.py", data) == (BASE / "inventory.csv").read_bytes(),
          "Different inventory")
    profile = tmp / "profile.json"
    run(BASE / "prepare.py", data, profile)
    check(digest(profile) == generate.PROFILE_SHA256, "Different marginal profile")
    for study in ("pilots/pilot1", "pilots/pilot2", "development"):
        label = Path(study).name
        cfg = describe.get(study + "/settings.json")
        rep = tmp / label
        run(BASE / "develop.py", cfg["phase"], rep, "--data", data,
            "--profile", profile, "--settings", json.dumps(cfg["settings"]),
            "--n", str(cfg["n"]), "--workers", str(workers))
        for f in rep.iterdir():
            equal(f, BASE / study / f.name)
        print(label, "reproduced", flush=True)
    # Use a fresh working copy for the supervisor. No files written in the archive.
    local = tmp / "keeper.py"
    local.write_bytes((BASE / "keeper.py").read_bytes())
    meta = describe.get("blind/manifeste.json")
    out = run(local, "replay", "--plan", BASE / "blind/plan-ouvert.json",
              "--workers", str(workers), "--commit", PLAN, "--sha256", PREDICTIONS,
              "--inputs-sha256", meta["inputs_sha256"], "--bundle", meta["bundle"],
              "--generator", BASE / "generate.py", "--scorer", BASE / "score.py",
              "--support", BASE / "verifier.py", "--support", profile,
              "--support", BASE / "development/threshold.json", cwd=tmp)
    check(out.decode().strip() == PREDICTIONS, "Blind replay mismatch")
    run(BASE / "decide.py", tmp / "decision", "--data", data)
    for k in ("controls.json", "verdict.json"):
        equal(tmp / "decision" / k, BASE / "results" / k)
    print("Regenerated all 800 books, both readings, predictions and stop decision.")


def main():
    if not __debug__:
        raise SystemExit("Checks require assertions. Please omit -O.")
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--data", type=Path,
                    default=BASE.parent.parent / "voynich_20261028" / "data")
    ap.add_argument("--workers", type=int, choices=range(1, 5), default=3)
    args = ap.parse_args()
    with tempfile.TemporaryDirectory(prefix="r8-replay-") as directory:
        tmp = Path(directory)
        recount(tmp)
        if args.full:
            full(tmp, args.data.resolve(), args.workers)


if __name__ == "__main__":
    main()
