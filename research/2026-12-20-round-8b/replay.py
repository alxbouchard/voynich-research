"""Verify the audit kit. Numerical replay is offline, with no new random draws."""
from pathlib import Path
import argparse
import json
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import study
from study import ORIGINAL, PLAN, require, digest, dump
import decide
import keeper
import prepare
import generate


def files():
    seen = set()
    for line in (BASE / "MANIFEST.sha256").read_text("utf8").splitlines():
        sha, rel = line.split("  ", 1)
        f = BASE / rel
        require(f.resolve().is_relative_to(BASE) and rel not in seen and not f.is_symlink(),
                "Unsafe or duplicate entry")
        study.fixed_file(f, sha)
        seen.add(rel)
    required = {"threshold.json", "bundle.json", "PROTOCOL.md", "replay.py", "study.py",
                "audit_blind.py", "test_study.py", "blind/plan-ouvert.json", "blind/manifeste.json",
                "blind/predictions.jsonl", "results/verdict.json", "results/scores.csv"}
    require(seen >= required, "Manifest omits a required file")
    print("Manifest entries verified", len(seen), flush=True)


def regen(tmp, data, workers, receipt):
    profile = tmp / "profile.json"
    profile.write_bytes(prepare.render(data))
    require(digest(profile.read_bytes()) == generate.PROFILE_SHA256, "Profile")
    require(study.make_bundle(profile, BASE / "threshold.json") ==
            json.loads((BASE / "bundle.json").read_bytes()), "Rebuilt bundle differs")
    saved = (ORIGINAL / "inventory.csv").read_bytes()
    interpreter = [sys.executable, "-S", "-B", "-X", "utf8"]
    require(subprocess.check_output([*interpreter, ORIGINAL / "inventory.py", data],
                                    stderr=subprocess.PIPE) == saved, "Different inventory")
    k = tmp / "keeper.py"
    k.write_bytes((ORIGINAL / "keeper.py").read_bytes())
    output = subprocess.check_output([*interpreter, k, "replay", "--workers", str(workers),
        "--commit", PLAN, "--plan", BASE / "blind/plan-ouvert.json",
        "--sha256", receipt["predictions_sha256"], "--bundle", receipt["bundle"],
        "--inputs-sha256", receipt["inputs_sha256"], "--generator", ORIGINAL / "generate.py",
        "--scorer", ORIGINAL / "score.py", "--support", ORIGINAL / "verifier.py",
        "--support", profile, "--support", BASE / "threshold.json"], cwd=tmp)
    require(output.decode().strip() == receipt["predictions_sha256"], "Reproduction failed")
    print("All 800 synthetic inputs and blinded predictions reproduced", flush=True)


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=study.DATA)
    p.add_argument("--full", action="store_true")
    p.add_argument("--workers", type=int, choices=range(1, 5), default=3)
    args = p.parse_args()
    files()
    gate, receipt, lock, outputs = study.review()
    public = json.loads((BASE / "blind/gate.json").read_bytes())
    require(public["passed"] == gate["passed"] and public["alerts"] == json.loads(outputs["audit.json"])["counts"],
            "Mismatch in prior public decision")
    for k, v in outputs.items():
        require(digest(v) == public["verified_before_historical_application"][k], "Earlier digest " + k)
        require((BASE / "results" / k).read_bytes() == v, "Mismatch in " + k)
    actual = json.loads((BASE / "results/verdict.json").read_bytes())
    require(gate["passed"] == actual["scored"], "Historical gate mismatch")
    if gate["passed"]:
        from audit_result import review_result, tables
        for filename, raw in tables(actual).items():
            require((BASE / "results" / filename).read_bytes() == raw, "Audit table " + filename)
        require(review_result(actual, gate, lock) == actual["decision"], "Verdict mismatch")
    else:
        require(actual == {"scored": False, "decision": "stop_calibration"}, "Unexpected transfer")
    print("Internal checks OK", json.loads(outputs["audit.json"])["counts"], actual["decision"],
          flush=True)
    if args.full:
        data = args.data.resolve()
        with tempfile.TemporaryDirectory() as name:
            regen(Path(name), data, args.workers, receipt)
        require(study.develop.shape_from_sources(data) == lock["shape"], "Input geometry")
        rebuilt = decide.real_if_passed(gate, lock, data)
        require(dump(rebuilt) == dump(actual), "Historical decision or data mismatch")
        print("Published decision reproduced from the original inputs")


if __name__ == "__main__":
    main()
