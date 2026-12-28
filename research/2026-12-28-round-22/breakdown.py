"""Post-screen diagnostics only. Never changes a visibility decision."""
from collections import Counter
import argparse
import json
from pathlib import Path
import tempfile

from corpus import HERE, check, read, write


def ceiling(pairs, flags):
    """Hold every other rating fixed, allow only the listed images to be fully usable."""
    potential = []
    for p in pairs:
        if p["both_pair"] == "1":
            continue
        missing = {p[k] for k in ("jac", "nap") if p[k+"_ok"] == "0"}
        if missing and missing <= flags:
            potential.append(int(p["subject"]))
    return sorted(potential)


def compute(dest):
    pairs = read(HERE/"results/pairs.csv")
    frame = read(HERE/"results/frames.csv")
    grid = {i["item"]: i for i in read(HERE/"results/images.csv")}
    n = sum(p["both_pair"] == "1" for p in pairs)
    h = {i["item"] for i in frame if i["C"] == i["D"] == "E"}
    affected = sorted({int(grid[i]["subject"]) for i in h})
    gain = ceiling(pairs, h)
    lines = []
    for p in pairs:
        if int(p["subject"]) not in affected:
            continue
        blocked = [p[k] for k in ("jac", "nap") if p[k+"_ok"] == "0" and p[k] not in h]
        lines.append((p["subject"], p["jac"], p["nap"], int(p["jac"] in h), int(p["nap"] in h),
                      " ".join(blocked), int(int(p["subject"]) in gain)))
    write(dest/"frame_cases.csv", "subject jac nap jac_EE nap_EE other_exclusion possible_gain", lines)
    out = {
        "visibility_cross": dict(Counter("A"+p["A_pair"]+"_B"+p["B_pair"] for p in pairs)),
        "root_rejections": {
            "subjects_with_any_R": sum(any(p[r] == "R" for r in ("jac_A","jac_B","nap_A","nap_B"))
                                       for p in pairs),
            "subjects_with_any_RR": sum(any(p[k+"_A"] == p[k+"_B"] == "R" for k in ("jac","nap"))
                                        for p in pairs),
            "images_RR": sum(i["stratum"] == "RR" for i in frame)
        },
        "hypothetical_only": {
            "if_all_naples_images_were_usable": sum(p["jac_ok"] == "1" for p in pairs),
            "if_all_vienna_images_were_usable": sum(p["nap_ok"] == "1" for p in pairs),
            "if_only_EE_frames_could_be_fully_restored": {
                "n_images": len(h), "subjects": affected, "potential_additions": gain,
                "remaining_blocked": sorted(set(affected)-set(gain)),
                "ceiling": n+len(gain), "shortfall": 96-n-len(gain)
            }
        }
    }
    (dest/"breakdown.json").write_bytes((json.dumps(out, indent=2, sort_keys=True)+"\n").encode())
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true")
    group.add_argument("--check", action="store_true")
    args = cli.parse_args()
    if args.write:
        print(compute(HERE/"results"))
    else:
        with tempfile.TemporaryDirectory() as tmp:
            compute(Path(tmp))
            for file in Path(tmp).iterdir():
                check(file.read_bytes() == (HERE/"results"/file.name).read_bytes(), file.name)
        print("Descriptive counts and the conditional upper bound agree.")
