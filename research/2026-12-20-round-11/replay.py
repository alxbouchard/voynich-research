"""Rebuild the controls and measurements in an empty temporary folder."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

# Explicitly support isolated Python (-I), without importing from the caller's cwd.
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audit
import calibrate
import followup
import gc_audit
import measure
import other
import short
import three
import verify

OPTIONAL = {"currier.csv", "other.json", "gc.json"}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def replay(data, others=None):
    verify.integrity()
    verify.run()
    audit.run(data)
    saved = HERE / "results"
    with TemporaryDirectory(prefix="voynich-r11-") as tmp:
        base = Path(tmp) / "results"

        def step(label, task, *args):
            print("Replaying", label, flush=True)
            with redirect_stdout(StringIO()):
                task(*args)

        def match(name):
            if digest(base / name) != digest(saved / name):
                raise ValueError("Different output, stop here: "+name)

        step("32,000 primary controls", calibrate.run, data, base)
        match("controls.json")
        step("primary measures", measure.run, data, base/"controls.json", base/"observed")
        step("sensitivity checks", followup.run, data, base/"scope")
        step("14,000 exploratory controls", three.run, data, base/"three")
        match("three/controls.json")
        step("mixture diagnostic", three.run, data, base/"three", True)
        step("14,000 additional ASCII controls", short.run, data, base/"short")
        match("short/controls.json")
        step("groups excluding all four letters", short.run, data, base/"short", True)
        if others is not None:
            step("GC2a", gc_audit.run, data, others/"GC2a-n.txt", base)
            step("CD2a and FG2a", other.run, data, others, base)
        else:
            print("Skipped optional rechecks of GC, CD and FG. Supply --others to include them.")
        def paths(root):
            return {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
        expected = paths(saved) - (OPTIONAL if others is None else set())
        if paths(base) != expected:
            raise ValueError("Different list: " + str(paths(base) ^ expected))
        for name in sorted(expected):
            match(name)
        print("OK", len(expected), "result files identical byte for byte")


if __name__ == "__main__":
    args = ArgumentParser(description=__doc__)
    args.add_argument("data", type=Path)
    args.add_argument("--others", type=Path, help="local folder with GC2a-n, CD2a-n and FG2a-n")
    opt = args.parse_args()
    replay(opt.data, opt.others)
