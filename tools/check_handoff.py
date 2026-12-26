#!/usr/bin/env python3
"""Run the offline handoff checks from any working directory. No scientific runs."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
GUIDES = (
    "README.md", "AGENTS.md", "CONTRIBUTING.md", "NOTICE.md", "DECOUVERTES.md",
    "voynich_phase29/sources/README.md",
    "docs/REPRISE.md", "docs/REGLES_DES_SCRIBES.md", "docs/ORDRE_DES_PAGES.md", "docs/PHASES.md", "docs/PIECES_REFERENCES.md", "docs/BILAN.md",
    "docs/SOURCES.md", "docs/JOURNAL.md", "docs/PISTES.md", "docs/REPRODUCTION.md",
    "docs/REPRODUCTION_37_51.md", "sources/README.md", "sources/REGIONS.md",
    "sources/DERIVATIVES.md", "sources/PANELS.md", "sources/EDITION.md", ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/ISSUE_TEMPLATE/missing-source.md", ".github/ISSUE_TEMPLATE/discriminating-test.md",
)
CHECKS = (
    ("catalogue", ("tools/catalogue.py", "check")),
    ("recovery", ("tools/recovery.py", "check")),
    ("phase_1_17", ("tools/verify_snapshot.py",)),
    ("phase_28_29", ("tools/rebuild_texts.py",)),
    ("archived_controls", ("tools/restore_controls.py",)),
    ("phase_37_51", ("tools/restore_phases.py", "audit")),
    ("study_156_157", ("tools/verify_156_157.py",)),
    ("tools", ("-m", "unittest", "discover", "-s", "tools", "-p", "test_*.py")),
)


def links():
    """Check local inline Markdown paths and explicit row anchors in entry points."""
    n = 0
    for name in GUIDES:
        source = ROOT / name
        body = source.read_text(encoding="utf-8")
        for m in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", body):
            url = urlsplit(m[1])
            if url.scheme or url.netloc or not url.path:
                continue
            dest = (source.parent / unquote(url.path)).resolve()
            if not dest.is_relative_to(ROOT) or not dest.exists():
                raise ValueError(f"{name} links to a missing or external path {url.path}")
            fragment = unquote(url.fragment)
            lines = re.fullmatch(r"L(\d+)(?:-L(\d+))?", fragment)
            if lines:
                if not 0 < int(lines[1]) <= int(lines[2] or lines[1]) <= len(dest.read_bytes().splitlines()):
                    raise ValueError(f"{name} has an invalid line number {m[1]}")
            if fragment.startswith("piece-") and f'id="{fragment}"' not in dest.read_text(encoding="utf-8"):
                raise ValueError(f"{name} links to a missing reference {m[1]}")
            n += 1
    return f"{len(GUIDES)} entry points, {n} local inline paths"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--json", action="store_true", help="structured results with subprocess output")
    args = cli.parse_args()
    if sys.version_info < (3, 9):
        cli.error("Python 3.9+ required")
    results = []

    def record(name, success, message):
        results.append({"check": name, "ok": success, "output": message})
        if not args.json:
            print("OK" if success else "FAIL", name, flush=True)
            print(message, flush=True)

    try:
        record("guides", True, links())
    except (OSError, ValueError) as exc:
        record("guides", False, str(exc))
    for code, command in CHECKS:
        proc = subprocess.run([sys.executable, "-E", "-B", "-X", "utf8", *command],
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              encoding="utf-8", errors="replace", cwd=ROOT)
        record(code, proc.returncode == 0, proc.stdout.strip())
    ok = all(r["ok"] for r in results)
    scope = "Offline integrity and navigation only. No external availability or scientific replication implied."
    if args.json:
        print(json.dumps({"ok": ok, "checks": results, "scope": scope}, ensure_ascii=False, indent=2))
    else:
        print("PASS" if ok else "FAIL", scope)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
