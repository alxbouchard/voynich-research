"""Verify the Round 21 release offline. Standard library only, Python >= 3.9."""
from argparse import ArgumentParser
import csv
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
STUDY = ROOT.parent / "2026-12-14-manuscrits-apparentes"
STEPS = ("score.py", "pavia.py", "simples.py", "margins.py", "identity.py")


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def digest(path):
    h = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def verify_files():
    seen = set()
    for line in (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        m = re.fullmatch(r"([a-f0-9]{64})  ((?:data/)?[a-zA-Z0-9_][a-zA-Z0-9_.-]*)", line)
        require(m and m[2] not in seen, "Malformed or duplicate file in SHA256SUMS")
        path = ROOT / m[2]
        require(path.is_file() and path.resolve() == path, "Missing or linked file: " + m[2])
        require(digest(path) == m[1], "Changed file: " + m[2])
        seen.add(m[2])
    required = set(STEPS) | {"readings.py", "crosscheck.py", "verify.py", "sources.csv",
                             "test_score.py", "test_documentary.py", "test_simples.py"}
    require(required <= seen, "Release manifest is incomplete")
    print("Release hashes verified:", len(seen), flush=True)


def old_oxford():
    other = STUDY / "catalogues"
    if not other.is_dir():
        print("Standalone copy. Prior catalogues unavailable. Checking the included extracts.", flush=True)
        return
    images = {r["item"]: r for r in rows(other / "hash-external.csv")}
    links = {r["item"]: r for r in rows(other / "external.csv")}
    for record in rows(ROOT / "data/oxford_archive.csv"):
        key = record["key"]
        require(all(images[key][k] == record[k] for k in ("bytes", "sha256", "width", "height")),
                "Archive image mismatch: " + key)
        require(all(links[key][k] == record[k] for k in ("url", "label")), "Archive link mismatch: " + key)
    print("Nine archive records match study 90.", flush=True)


def local_sources(folders):
    """Check local holdings by exact registry basename. Never fetch or open as code."""
    records = rows(ROOT / "sources.csv")
    checked = 0
    for entry in records:
        name = entry["file"]
        require(Path(name).name == name and name not in ("", ".", ".."), "Invalid source filename")
        candidates = [d / name for d in folders if (d / name).is_file()]
        require(candidates, "Missing local source: " + name)
        for path in candidates:
            require(not path.is_symlink() and path.stat().st_size == int(entry["bytes"])
                    and digest(path) == entry["sha256"], "Different local source: " + name)
        checked += 1
    print("Local source files verified:", checked, flush=True)


def run(*args):
    # Fixed filenames from this release. Never evaluate arguments from a document or source URL.
    command = [sys.executable, "-E", "-s", "-B", *args]
    proc = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if proc.returncode:
        sys.stdout.buffer.write(proc.stdout)
        raise SystemExit(proc.returncode)
    print("OK", " ".join(args), flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--local-sources", type=Path, nargs="+", metavar="DIR",
                        help="Check every local source against sources.csv, using one or more folders.")
    args = parser.parse_args()
    require(sys.version_info >= (3, 9) and __debug__, "Use Python 3.9 or later without -O.")
    verify_files()
    old_oxford()
    if args.local_sources:
        local_sources(args.local_sources)
    for script in STEPS:
        run(script, "--check")
    run("crosscheck.py")
    run("-m", "unittest", "test_score", "test_simples", "test_documentary")
    if not args.local_sources:
        print("No scans requested. Offline calculations only.")


if __name__ == "__main__":
    main()
