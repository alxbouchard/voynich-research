"""Offline verification of the Round 22 records. Standard library only."""
import argparse
from pathlib import Path, PurePosixPath
import re
from tempfile import TemporaryDirectory
import unittest

from corpus import HERE, check, digest, read, validate_files
from compare import run as recount
from screen import derive
from edges import diagnostics
from breakdown import compute


def manifest():
    seen = set()
    for line in (HERE / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  ([a-zA-Z0-9_.-]+(?:/[a-zA-Z0-9_.-]+)*)", line)
        check(match, "Invalid SHA256SUMS row")
        sha, name = match.groups()
        check(name not in seen and ".." not in PurePosixPath(name).parts, "Invalid path")
        file = HERE / name
        check(file.resolve().is_relative_to(HERE) and file.is_file() and not file.is_symlink(), name)
        check(digest(file) == sha, "File changed: " + name)
        seen.add(name)
    required = {p.relative_to(HERE).as_posix() for pattern in ("*.py", "*.md", "data/*", "results/*")
                for p in HERE.glob(pattern) if p.is_file() and not p.name.startswith(".")}
    check(seen == required, "Incomplete or stale SHA256SUMS")
    print(f"{len(seen)} study files verified.")


def check_results():
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        report = derive(out)
        # Later diagnostics use only previously checked primary tables.
        def compare(names):
            for name in names:
                check((out / name).read_bytes() == (HERE / "results" / name).read_bytes(), name)
        compare(["screen.json", "images.csv", "pairs.csv", "pages.csv"])
        recount()
        diagnostics(out)
        compare(["frames.json", "frames.csv"])
        compute(out)
        compare(["breakdown.json", "frame_cases.csv"])
        check(len(list(out.iterdir())) == 8, "Expected eight results")
        print("Eight outputs reproduced byte for byte.")
        z = report["visibility"]["both"]
        print(f"{report['decision']} | {z['pairs']} pairs | {z['max_per_arm']} per arm at most")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--jpeg", type=Path, help="optional local folder containing archived JPEGs")
    cli.add_argument("--grids", type=Path, help="optional local folder containing A and B grids")
    args = cli.parse_args()
    manifest()
    check_results()
    tests = unittest.defaultTestLoader.loadTestsFromNames(["test_screen", "test_frames"])
    check(unittest.TextTestRunner(verbosity=1).run(tests).wasSuccessful(), "Tests failed")
    if args.jpeg is not None:
        print(f"{validate_files(args.jpeg)} JPEG hashes verified.")
    if args.grids is not None:
        grids = read(HERE / "data/grids.csv")
        for r in grids:
            path = args.grids / r["session"] / ("%02d.png" % int(r["sheet"]))
            check(digest(path) == r["sha256_png"], f"Grid mismatch: {path.name}")
        print(f"{len(grids)} inspection grid hashes verified.")
    if args.jpeg is None or args.grids is None:
        print("Image checks require the corresponding optional local files.")


if __name__ == "__main__":
    main()
