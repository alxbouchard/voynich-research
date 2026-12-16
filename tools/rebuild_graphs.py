#!/usr/bin/env python3
"""Recover archived graphs from verified summary tables, without importing reports.

Usage: python3 -B tools/rebuild_graphs.py [--out NEW_DIRECTORY]
An existing file is never overwritten. Omitting --out runs a read-only comparison.
Historical versions: Matplotlib 3.10.8, NumPy 2.3.5, Pillow 12.3.0.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
from rebuild_regions import archival_zlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def boundary_information(rows):
    """voynich_phase6/make_report.py, lines 131, 143–147."""
    labels = {"ZL_A": "ZL A", "ZL_B": "ZL B", "IT_A": "IT A", "IT_B": "IT B",
              "Latin_Pliny": "Pline, latin", "Italian_Paradiso": "Dante, italien",
              "Naibbe_Pliny": "Naibbe sur Pline", "Timm_generated": "Générateur Timm"}
    fig, ax = plt.subplots(figsize=(9, 4.9))
    key = "last_first_mutual_information_bits"
    for i, row in enumerate(rows):
        null = row["nulls"]["line_ends_fixed"][key]
        ax.plot([null["p025"], null["p975"]], [i, i], color="#98AAAD",
                linewidth=6, solid_capstyle="round")
        ax.scatter(null["mean"], i, color="#667B81", s=24, zorder=3)
        ax.scatter(row["observed"][key], i, color="#137B80" if i < 4 else "#B07335",
                   s=52, zorder=4)
    ax.set_yticks(range(8), [labels[r["case"]] for r in rows])
    ax.invert_yaxis()
    ax.set_xlabel("Information mutuelle, en bits")
    ax.set_xlim(0, .265)
    ax.grid(axis="x", alpha=.18)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    return png(fig, dpi=190, bbox_inches="tight")


def space_crossing(rows):
    """voynich_phase7/make_report.py, lines 15, 34, 58–63."""
    data = {r["case"]: r for r in rows}["ZL"]["bpe"]
    fig, ax = plt.subplots(figsize=(8.3, 4.0))
    for label, key, color in [("Espaces incertains ZL", "2", "#B07335"),
                              ("Espaces nets ZL", "1", "#137B80")]:
        for rep, style in [("raw", "-"), ("composed", "--")]:
            x = [0, 32, 64, 128]
            values = [next(r for r in data if r["representation"] == rep and
                           r["merges"] == n and r["stratum"] == "all") for n in x]
            y = [100 * r["crossing_rates"][key] for r in values]
            ax.plot(x, y, style, color=color, marker="o", markersize=4,
                    label=label + (" : EVA brut" if rep == "raw" else " : unités composées"))
    ax.set_xlabel("Nombre de regroupements appris")
    ax.set_ylabel("Séparateurs traversés (%)")
    ax.set_xticks([0, 32, 64, 128])
    ax.grid(alpha=.17)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    return png(fig, dpi=180)


def reliability(summary):
    """voynich_phase8/make_report.py, lines 17, 49."""
    fig, ax = plt.subplots(figsize=(7, 2.5), layout="constrained")
    d = summary["deciles"]
    ax.plot([0, 1], [0, 1], color="#ADB6BA", linestyle="--", linewidth=1,
            label="Accord idéal entre score et fréquence")
    ax.plot([r["mean_p"] for r in d], [r["IT_split_fraction"] for r in d],
            "o-", color="#087E82", linewidth=1.6, label="Fréquence observée dans IT")
    ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Score moyen du modèle pour « espace »",
           ylabel="Fraction séparée par IT")
    ax.grid(alpha=.15)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=7, loc="lower right")
    return png(fig, dpi=200)


def lag_profile(rows):
    """voynich_phase9/make_report.py, lines 15, 49–51."""
    data = {r["case"]: r for r in rows}
    fig, ax = plt.subplots(figsize=(7, 3), layout="constrained")
    for key, color, style in [("ZL_A", "#087D82", "-"), ("ZL_B", "#B56832", "-"),
                              ("IT_A", "#087D82", "--"), ("IT_B", "#B56832", "--")]:
        ax.plot([1, 2, 3], [data[key]["lags"][str(i)]["gain_bits"] for i in [1, 2, 3]],
                marker="o", color=color, linestyle=style, label=key.replace("_", " / "))
    ax.axhline(0, color="#59676C", linewidth=.8)
    ax.set(xticks=[1, 2, 3], xlabel="Distance du groupe précédent",
           ylabel="Gain hors cahier (bits / cible)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=.15)
    ax.legend(frameon=False, ncol=2, fontsize=8)
    return png(fig, dpi=200)


def png(fig, **options):
    stream = io.BytesIO()
    fig.savefig(stream, format="png", **options)
    plt.close(fig)
    return stream.getvalue()


PLOTS = [(6, "adjacency_summary.json", boundary_information),
         (7, "summary.json", space_crossing),
         (8, "transfer_summary.json", reliability),
         (9, "pooled_summary.json", lag_profile)]


def matches(content, record):
    return len(content) == record["bytes"] and hashlib.sha256(content).hexdigest() == record["sha256"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    repo = Path(__file__).resolve().parents[1]
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    if args.out:
        args.out.mkdir()

    def manifest(name):
        return {r["path"]: r for r in json.loads((repo / "artifacts" / name).read_bytes())}

    inputs, expected = manifest("file_index.json"), manifest("omitted_binary_assets.json")
    passed = 0
    for phase, source, plot in PLOTS:
        base = f"voynich_phase{phase}/results/"
        original = (repo / base / source).read_bytes()
        if not matches(original, inputs[base + source]):
            raise ValueError("Summary SHA-256 mismatch: " + base + source)
        target = plot.__name__ + ".png"
        record = expected[base + target]
        raw = plot(json.loads(original))
        if matches(raw, record):
            method = "direct"
            output = raw
        else:
            method = "IDAT"
            output = archival_zlib(raw)
        if not matches(output, record):
            print("MISMATCH", target, "direct", len(raw), "IDAT", len(output), "expected", record["bytes"])
            continue
        if args.out is not None:
            with (args.out / target).open("xb") as f:
                f.write(output)
        print("OK", target, method, len(output), hashlib.sha256(output).hexdigest())
        passed += 1
    return int(passed != len(PLOTS))


if __name__ == "__main__":
    raise SystemExit(main())
