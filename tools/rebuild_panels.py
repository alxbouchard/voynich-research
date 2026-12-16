#!/usr/bin/env python3
"""Recreate 46 evidence PNGs from the three archived image ZIPs, without research runs."""
import argparse
import collections
import csv
import io
from pathlib import Path
import sys
import tempfile
import zipfile

if __package__:
    from . import restore_phases as rp
    from .rebuild_regions import sources
    from .restore_panels import make_panels
else:
    import restore_phases as rp
    from rebuild_regions import sources
    from restore_panels import make_panels

COUNTS = {40: 5, 41: 6, 42: 3, 44: 10, 45: 8, 46: 14}
AUX = {"NOTICE.md", "SOURCES.json", "ANCHORS.json",
       "evidence/GEOMETRY.json", "evidence/CROP_GEOMETRY.json"}
GUIDE = "sources/PANELS.md"


def verified(directory):
    files = rp.ledger()
    inputs = collections.defaultdict(list)
    payload = {GUIDE: (rp.ROOT / GUIDE).read_bytes()}
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for phase in COUNTS:
            base = f"voynich_phase{phase}/"
            rp.compare_inventory(phase, files[phase])
            for name, record in files[phase].items():
                if name in AUX:
                    payload[base + name] = rp.content(record)
                    rp.save(work, base + name, payload[base + name])
                elif name.endswith(".jpg"):
                    inputs[record["sha256"]].append((base + name, record))
        for jobs, content in sources(directory, inputs):
            for path, record in jobs:
                rp.save(work, path, rp.check(content.getvalue(), record))
        for phase, count in COUNTS.items():
            base = f"voynich_phase{phase}/"
            make_panels(phase, work / base)
            requested = {name for name, r in files[phase].items() if r["storage"] == "image"}
            generated = {p.relative_to(work / base).as_posix()
                         for p in (work / base / "evidence").glob("*.png")}
            rp.require(generated == requested and len(requested) == count, base)
            for name in sorted(requested):
                payload[base + name] = rp.check((work / base / name).read_bytes(), files[phase][name])
            print("OK", phase, count, "verified images")
    return payload


def bundle(payload):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, mode="w", compression=zipfile.ZIP_STORED) as archive:
        for name, content in sorted(payload.items()):
            info = zipfile.ZipInfo(rp.safe(name), (2026, 12, 16, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, help="folder with the Yale and multispectral archives")
    parser.add_argument("--out", type=Path, help="new ZIP destination, optional")
    args = parser.parse_args()
    result = bundle(verified(args.inputs))
    with (rp.ROOT / "sources/supplements.csv").open(encoding="utf-8", newline="") as f:
        (record,) = [r for r in csv.DictReader(f) if r["method"] == "panels"]
    rp.check(result, record)
    print("46 PNGs plus notices and provenance", len(result), rp.sha(result))
    if args.out:
        with args.out.open("xb") as target:
            target.write(result)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as exc:
        sys.exit(f"Stopped: {exc}")
