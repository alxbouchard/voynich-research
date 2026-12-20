#!/usr/bin/env python3
"""Bords des mots: which edges of two neighbouring words carry information?

Standard library only. No network. Nothing is written unless --write is given.
PROTOCOLE.md and its addendum were committed before this file existed; the
rules below implement them and are numbered R1 to R8 as in the protocol.

From the repository root:

    python3 -B research/2026-12-19-bords-des-mots/bords.py
    python3 -B research/2026-12-19-bords-des-mots/bords.py --write research/2026-12-19-bords-des-mots/RESULTATS.json
    python3 -B research/2026-12-19-bords-des-mots/bords.py --verify research/2026-12-19-bords-des-mots/RESULTATS.json

Optional external controls, not redistributed (versions in METHODS.md):

    --seraphinianus PATH/CS_OCR_TRANSLITERATION.txt
    --gibberish PATH/gibberish_transcriptions.zip

No decipherment. EVA characters are labels for strokes, not letters.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import re
import sys
import zipfile
import zlib
from collections import Counter
from operator import add
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

INPUTS = {
    "IT": ("voynich_20261028/data/IT2a-n.txt",
           "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
    "ZL": ("voynich_20261028/data/ZL3b-n.txt",
           "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "macer": ("research/2026-11-18-opcheor-paralleles/latin/vers.tsv",
              "ccbb4145e1e00f3f5a55259a47e661da39d514ebe53618eacf98f956db4c6b34"),
    "austen": ("voynich_phase24/sources/austen_1342.txt",
               "48e0522844402a86a3ea98f0947ba85ea54838db3c59022299298ed968a5a163"),
    "timm": ("voynich_phase6/data/timm_generated_text.txt",
             "75e3bab72b7b9104d43efa048a17d53986df8f54088f9b4a2a9c9fb578c1bce2"),
    "naibbe": ("voynich_20261028/controls/generated/naibbe_ciphertext.txt",
               "0a513353388ab77af3650c2e9906bc8d5d9563f90bee3fa34ebc7f4089891f60"),
}
EXTERNAL = {
    "seraphinianus": "a0df6dc711b5ead2bc44c06b1ae850de65443a55248f2dbdfe08bbc6e452c5a6",
    "gibberish": "a4bfa58af956603ab6607227ad640e01cb695c7b492c6914488bd30f6d0aebbe",
}

# Edge pairings for neighbours w1 w2: index into w1, index into w2.
CORNERS = {"ES": (-1, 0), "SE": (0, -1), "SS": (0, 0), "EE": (-1, -1)}

SHUFFLES = 50          # label shuffles for a reported excess
HALF_REPS = 200        # half-samples of pages
HALF_SHUFFLES = 5      # shuffles inside each half-sample
PLANTED_SEEDS = range(1, 31)
BLOCK_WORDS = 270      # size of the Currier B blocks compared with volunteer texts
MIN_PAIRS = 100        # a block or document below this is not scored
MIN_HAND_WORDS = 1500  # R5

RX_PAGE = re.compile(r"^<(f[^.,>]*)>\s*<!(.*)>")
RX_LOCUS = re.compile(r"^<(f[^.>]+)\.([^,>]+),([^>]+)>\s*(.*)$")
RX_COMMENT = re.compile(r"<![^>]*>")
RX_HAND = re.compile(r"<@H=(\w+)>")
RX_TAG = re.compile(r"<[^>]*>")
RX_ALT = re.compile(r"\[([^\]:]*):[^\]]*\]")
RX_PARA_START = re.compile(r"^(?:<![^>]*>|<@[^>]*>)*<%>")
RX_PARA_END = re.compile(r"<\$>(?:<![^>]*>)*$")
RX_WORD = re.compile(r"[a-z]+")
BREAK = None           # an unreadable token or a gap: no pair is formed across it


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked(key: str) -> Path:
    rel, want = INPUTS[key]
    path = ROOT / rel
    got = sha256(path)
    if got != want:
        raise SystemExit(f"{rel}: SHA-256 {got} differs from the protocol's {want}. Stopping.")
    return path


def seed_of(label: str) -> int:
    """A seed that depends on the label only, never on the order of calls."""
    return zlib.crc32(label.encode("utf-8"))


# ---------------------------------------------------------------- readers

def line(page, items, seq, plus=True, para_start=False, para_end=False, lang=None, hand=None):
    return {"page": page, "items": items, "seq": seq, "plus": plus,
            "para_start": para_start, "para_end": para_end, "lang": lang, "hand": hand}


def read_ivtff(path: Path, comma_joins: bool = False) -> list[dict]:
    """Paragraph-type loci of an IVTFF file, in file order (protocol section 3)."""
    out, variables = [], {}
    hand_now, seq, page_now = {}, 0, None
    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw.startswith("#") or not raw.strip():
            continue
        m = RX_PAGE.match(raw)
        if m:
            variables[m.group(1)] = dict(re.findall(r"\$(\w)=(\w+)", m.group(2)))
            continue
        m = RX_LOCUS.match(raw)
        if not m:
            continue
        page, code, text = m.group(1), m.group(3), m.group(4).strip()
        if page != page_now:
            page_now, seq = page, 0
        seq += 1                      # counts every locus of the page, of any type
        if len(code) < 2 or code[1] != "P":
            continue
        h = RX_HAND.search(text)
        if h:
            hand_now[page] = h.group(1)
        v = variables.get(page, {})
        para_start = bool(RX_PARA_START.match(text))
        para_end = bool(RX_PARA_END.search(text))
        text = RX_COMMENT.sub("", text).replace("<%>", "").replace("<$>", "")
        text = RX_HAND.sub("", text)
        text = RX_TAG.sub(".\x00.", text)          # <-> and any other tag: a break
        text = RX_ALT.sub(lambda a: a.group(1), text)
        if comma_joins:
            text = text.replace(",", "")
        items = []
        for tok in re.split(r"[.,]", text):
            tok = tok.strip()
            if not tok:
                continue
            items.append(tok if RX_WORD.fullmatch(tok) else BREAK)
        out.append(line(page, items, seq, plus=code[0] == "+", para_start=para_start,
                        para_end=para_end, lang=v.get("L"), hand=hand_now.get(page, v.get("H"))))
    return out


def tokens_plain(text: str, fold: bool = True) -> list:
    """Whitespace tokens; a token that is not purely alphabetic is a break."""
    items = []
    for tok in text.split():
        tok = tok.lower() if fold else tok
        items.append(tok if (RX_WORD.fullmatch(tok) if fold else tok.isalpha()) else BREAK)
    return items


def read_macer(path: Path) -> list[dict]:
    out, seq = [], Counter()
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            page = "notice" + row["notice"]
            seq[page] += 1
            out.append(line(page, RX_WORD.findall(row["texte_edite"].lower()), seq[page]))
    return out


def read_prose(path: Path, start: str | None = None, end: str | None = None,
               comment: str | None = None, letters_only: bool = False) -> list[dict]:
    """Plain text, one written line per line. A blank line starts a new block."""
    out, block, seq, on = [], 0, 0, start is None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if start and raw.startswith(start):
            on = True
            continue
        if end and raw.startswith(end):
            break
        if not on or (comment and raw.startswith(comment)):
            continue
        if not raw.strip():
            block, seq = block + 1, 0
            continue
        items = RX_WORD.findall(raw.lower()) if letters_only else tokens_plain(raw)
        if items:
            seq += 1
            out.append(line(f"block{block}", items, seq))
    return out


def read_seraphinianus(path: Path) -> list[dict]:
    """Ponzi's OCR transliteration: upper and lower case are different signs."""
    out, page, seq = [], "p0", 0
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if raw.startswith("###PAGE"):
            page, seq = raw.strip(), 0
            continue
        if raw.startswith("#") or not raw.strip():
            continue
        items = [tok if tok.isalpha() else BREAK
                 for part in raw.split() for tok in part.split(".") if tok]
        if items:
            seq += 1
            out.append(line(page, items, seq))
    return out


def read_gibberish(path: Path) -> dict[str, list[dict]]:
    """Gaskell and Bowern volunteer texts, read from the archive without extraction."""
    docs = {}
    with zipfile.ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            if not name.lower().endswith(".txt"):
                continue
            body = archive.read(name).decode("utf-8", errors="replace")
            lines = []
            for n, raw in enumerate(body.splitlines(), 1):
                items = []
                for tok in raw.split():
                    tok = tok.lower().strip(".,-'*+")
                    if tok:
                        items.append(tok if RX_WORD.fullmatch(tok) else BREAK)
                if items:
                    lines.append(line(name, items, n))
            docs[name] = lines
    return docs


# ------------------------------------------------------------------ pairs

def within_pairs(lines, minlen=1, drop_identical=False):
    out = []
    for ln in lines:
        items = ln["items"]
        for a, b in zip(items, items[1:]):
            if a is BREAK or b is BREAK or len(a) < minlen or len(b) < minlen:
                continue
            if drop_identical and a == b:
                continue
            out.append((a, b))
    return out


def break_pairs(lines, literal=False):
    """Last word of a line with the first word of the next line (Addendum 1)."""
    out = []
    for cur, nxt in zip(lines, lines[1:]):
        if nxt["page"] != cur["page"] or nxt["seq"] != cur["seq"] + 1 or not nxt["plus"]:
            continue
        if not literal and (nxt["para_start"] or cur["para_end"]):
            continue
        if not cur["items"] or not nxt["items"]:
            continue
        a, b = cur["items"][-1], nxt["items"][0]
        if a is not BREAK and b is not BREAK:
            out.append((a, b))
    return out


def flat_pairs(lines):
    """All neighbouring pairs of a short document or block, across its lines."""
    seq = [x for ln in lines for x in ln["items"]]
    return [(a, b) for a, b in zip(seq, seq[1:]) if a is not BREAK and b is not BREAK]


def n_words(lines) -> int:
    return sum(1 for ln in lines for x in ln["items"] if x is not BREAK)


# --------------------------------------------------------------- quantity

def excess(pairs, corner: str, label: str, shuffles: int = SHUFFLES) -> float:
    """Mutual information of the two edges, minus its mean under shuffling (bits)."""
    n = len(pairs)
    if n < 2:
        return float("nan")
    i, j = CORNERS[corner]
    xs_raw = [a[i] for a, _ in pairs]
    ys_raw = [b[j] for _, b in pairs]
    code = {ch: k for k, ch in enumerate(sorted(set(xs_raw) | set(ys_raw)))}
    size = len(code)
    xs = [code[x] * size for x in xs_raw]
    ys = [code[y] for y in ys_raw]
    cx, cy = Counter(xs), Counter(ys)

    def information(ys_now):
        joint = Counter(map(add, xs, ys_now))
        return sum(c / n * math.log2(c * n / (cx[k - k % size] * cy[k % size]))
                   for k, c in joint.items())

    observed = information(ys)
    rng = random.Random(seed_of(f"{label}|{corner}"))
    null = 0.0
    for _ in range(shuffles):
        rng.shuffle(ys)
        null += information(ys)
    return observed - null / shuffles


def panel(pairs, label, corners=("ES", "SE"), shuffles=SHUFFLES) -> dict:
    out = {"pairs": len(pairs)}
    for c in corners:
        out[c] = round(excess(pairs, c, label, shuffles), 4)
    return out


def half_samples(lines, label) -> dict:
    """200 half-samples of pages without replacement: [6th lowest, median, 6th highest]."""
    by_page = {}
    for ln in lines:
        by_page.setdefault(ln["page"], []).append(ln)
    pages = sorted(by_page)
    values = {"ES": [], "SE": []}
    for r in range(HALF_REPS):
        rng = random.Random(seed_of(f"{label}|half|{r}"))
        chosen = rng.sample(pages, len(pages) // 2)
        pairs = within_pairs([ln for p in sorted(chosen) for ln in by_page[p]])
        for c in values:
            values[c].append(excess(pairs, c, f"{label}|half|{r}", HALF_SHUFFLES))
    out = {"pages": len(pages)}
    for c, v in values.items():
        v.sort()
        mid = (v[HALF_REPS // 2 - 1] + v[HALF_REPS // 2]) / 2
        out[c] = [round(v[5], 4), round(mid, 4), round(v[-6], 4)]
    return out


# --------------------------------------------------------- planted control

def planted_text(lines, seed: int) -> list[dict]:
    """R2: a seam rule and nothing else, on the manuscript's own words and line sizes."""
    rng = random.Random(seed)
    freq = Counter(x for ln in lines for x in ln["items"] if x is not BREAK)
    vocab = sorted(freq)
    cum, total = [], 0
    for w in vocab:
        total += freq[w]
        cum.append(total)
    by_first = {}
    for w in vocab:
        words, weights = by_first.setdefault(w[0], ([], []))
        words.append(w)
        weights.append((weights[-1] if weights else 0) + freq[w])
    seam = {}
    for (e, s), c in sorted(Counter((a[-1], b[0]) for a, b in within_pairs(lines)).items()):
        firsts, weights = seam.setdefault(e, ([], []))
        firsts.append(s)
        weights.append((weights[-1] if weights else 0) + c)
    out = []
    for k, ln in enumerate(lines):
        size = sum(1 for x in ln["items"] if x is not BREAK)
        if not size:
            continue
        words = [rng.choices(vocab, cum_weights=cum)[0]]
        while len(words) < size:
            last = words[-1][-1]
            if last in seam:
                first = rng.choices(seam[last][0], cum_weights=seam[last][1])[0]
            else:
                first = rng.choices(vocab, cum_weights=cum)[0][0]
            words.append(rng.choices(by_first[first][0], cum_weights=by_first[first][1])[0])
        out.append(line("planted", words, k))
    return out


# ------------------------------------------------------------------- study

def manuscript(lines, tag: str, full: bool) -> dict:
    out = {}
    for lang in ("B", "A"):
        sub = [ln for ln in lines if ln["lang"] == lang]
        entry = {"lines": len(sub), "words": n_words(sub),
                 "within": panel(within_pairs(sub), f"{tag}|{lang}|within",
                                 ("ES", "SE", "SS", "EE") if full else ("ES", "SE"))}
        if full:
            entry["within_len5"] = panel(within_pairs(sub, minlen=5), f"{tag}|{lang}|len5")
            entry["within_no_identical"] = panel(within_pairs(sub, drop_identical=True),
                                                 f"{tag}|{lang}|noident")
            entry["break_in_paragraph"] = panel(break_pairs(sub), f"{tag}|{lang}|break")
            entry["break_literal_rule"] = panel(break_pairs(sub, literal=True),
                                                f"{tag}|{lang}|breaklit")
            if lang == "B":
                entry["half_samples"] = half_samples(sub, f"{tag}|{lang}")
        out[lang] = entry
    if full:
        hands = {}
        for hand in sorted({ln["hand"] for ln in lines if ln["hand"]}):
            sub = [ln for ln in lines if ln["hand"] == hand]
            words = n_words(sub)
            if words < MIN_HAND_WORDS:
                hands[hand] = {"words": words, "scored": False}
                continue
            entry = {"words": words, "scored": True,
                     "languages": dict(sorted(Counter(ln["lang"] or "?" for ln in sub
                                                      for x in ln["items"] if x is not BREAK).items()))}
            entry.update(panel(within_pairs(sub), f"{tag}|hand{hand}"))
            hands[hand] = entry
        out["hands"] = hands
    return out


def control(lines, tag: str) -> dict:
    return {"lines": len(lines), "words": n_words(lines),
            "within": panel(within_pairs(lines), f"{tag}|within"),
            "within_len5": panel(within_pairs(lines, minlen=5), f"{tag}|len5"),
            "line_break": panel(break_pairs(lines), f"{tag}|break")}


def blocks(lines) -> list[list[dict]]:
    out, cur, count = [], [], 0
    for ln in lines:
        cur.append(ln)
        count += sum(1 for x in ln["items"] if x is not BREAK)
        if count >= BLOCK_WORDS:
            out.append(cur)
            cur, count = [], 0
    return out


def scored(groups: dict) -> dict:
    """R8: near and far corner per short document, over all its neighbouring pairs."""
    rows, skipped = {}, []
    for name, lines in groups.items():
        pairs = flat_pairs(lines)
        if len(pairs) < MIN_PAIRS:
            skipped.append(name)
            continue
        rows[name] = panel(pairs, f"doc|{name}", shuffles=30)
    near = sorted(r["ES"] for r in rows.values())
    passing = sorted(n for n, r in rows.items() if r["ES"] > 0.15 and r["SE"] < 0.05)
    return {"scored": len(rows), "not_scored": skipped,
            "near_median": near[len(near) // 2] if near else None,
            "near_p90": near[min(len(near) - 1, int(0.9 * len(near)))] if near else None,
            "near_max": near[-1] if near else None,
            "criterion_near_gt_0.15_far_lt_0.05": len(passing),
            "passing": passing, "rows": rows}


def run(seraphinianus: Path | None, gibberish: Path | None) -> dict:
    res = {"inputs": {k: v[1] for k, v in INPUTS.items()}}
    it = read_ivtff(checked("IT"))
    zl = read_ivtff(checked("ZL"))
    ms = {"IT": manuscript(it, "IT", True), "ZL": manuscript(zl, "ZL", True),
          "ZL_comma_joined": manuscript(read_ivtff(checked("ZL"), comma_joins=True), "ZLj", False)}
    res["manuscript"] = ms

    # R2 and R3: planted seam control on the Currier B lines of IT.
    b_it = [ln for ln in it if ln["lang"] == "B"]
    near, far, first_first, last_last = [], [], [], []
    for seed in PLANTED_SEEDS:
        pairs = within_pairs(planted_text(b_it, seed))
        near.append(round(excess(pairs, "ES", f"planted|{seed}"), 4))
        far.append(round(excess(pairs, "SE", f"planted|{seed}"), 4))
        first_first.append(round(excess(pairs, "SS", f"planted|{seed}"), 4))   # post hoc
        last_last.append(round(excess(pairs, "EE", f"planted|{seed}"), 4))     # post hoc
    target = ms["IT"]["B"]["within"]
    res["planted"] = {
        "manuscript_near": target["ES"], "manuscript_far": target["SE"],
        "manuscript_far_without_identical_pairs": ms["IT"]["B"]["within_no_identical"]["SE"],
        "near_min_median_max": [min(near), sorted(near)[len(near) // 2], max(near)],
        "far_min_median_max": [min(far), sorted(far)[len(far) // 2], max(far)],
        "near": near, "far": far,
    }

    res["controls"] = {
        "macer_latin_verse": control(read_macer(checked("macer")), "macer"),
        "austen_english_prose": control(read_prose(checked("austen"), start="*** START OF",
                                                   end="*** END OF", letters_only=True), "austen"),
        "timm_schinner_sample": control(read_prose(checked("timm"), comment="#"), "timm"),
        "naibbe_sample": control(read_prose(checked("naibbe")), "naibbe"),
    }

    res["blocks_currier_b_IT"] = scored({f"block{k:03d}": g for k, g in enumerate(blocks(b_it))})
    res["external"] = {}
    for key, path, reader in (("seraphinianus", seraphinianus, read_seraphinianus),
                              ("gibberish", gibberish, read_gibberish)):
        if path is None:
            res["external"][key] = "not run: no local file given"
            continue
        got = sha256(path)
        if got != EXTERNAL[key]:
            raise SystemExit(f"{key}: SHA-256 {got} differs from the pinned {EXTERNAL[key]}. Stopping.")
        res["external"][key] = (control(reader(path), key) if key == "seraphinianus"
                                else scored(reader(path)))
    res["decisions"] = decide(res)

    # Post hoc: added after the first run and after its figures were seen. Not part of
    # the protocol and not used by any decision. See METHODS.md, "After the first run".
    def span(values):
        return [min(values), sorted(values)[len(values) // 2], max(values)]

    macer_pairs = within_pairs(read_macer(checked("macer")))
    classes = [("v" if a[-1] in "aeiouy" else "c", "v" if b[0] in "aeiouy" else "c")
               for a, b in macer_pairs]
    post = {
        "manuscript_first_first": target["SS"], "planted_first_first_min_median_max": span(first_first),
        "manuscript_last_last": target["EE"], "planted_last_last_min_median_max": span(last_last),
        "macer_near_all_letters": res["controls"]["macer_latin_verse"]["within"]["ES"],
        "macer_near_vowel_or_consonant_only": round(excess(classes, "ES", "macer|vc"), 4),
    }
    gib = res["external"]["gibberish"]
    if not isinstance(gib, str):
        rows = res["blocks_currier_b_IT"]["rows"].values()
        post["blocks_above_volunteer_p90"] = sum(r["ES"] > gib["near_p90"] for r in rows)
        post["blocks_above_volunteer_max"] = sum(r["ES"] > gib["near_max"] for r in rows)
    res["post_hoc"] = post
    return res


def decide(res: dict) -> dict:
    """The decisions of protocol section 5, computed from the figures above."""
    ms, d = res["manuscript"], {}
    zb = ms["ZL"]["B"]["within"]
    d["R1_ZL_near_ge_0.15_and_far_le_0.03"] = zb["ES"] >= 0.15 and zb["SE"] <= 0.03
    p = res["planted"]
    ratio = p["near_min_median_max"][1] / p["manuscript_near"]
    d["R2_planted_median_near_over_manuscript"] = round(ratio, 3)
    d["R2_positive_control_passes"] = 0.75 <= ratio <= 1.25
    d["R3_manuscript_far_exceeds_all_planted"] = (
        p["manuscript_far"] > p["far_min_median_max"][2] if d["R2_positive_control_passes"] else None)
    d["R3_residue_manuscript_minus_planted_median"] = round(
        p["manuscript_far"] - p["far_min_median_max"][1], 4)
    c = res["controls"]
    for key in ("austen_english_prose", "macer_latin_verse"):
        w = c[key]["within"]
        d[f"R4_{key}_far_ge_third_of_near"] = w["SE"] >= w["ES"] / 3
    m = c["macer_latin_verse"]["within"]
    d["R4_macer_shows_manuscript_pattern"] = m["ES"] >= 0.15 and m["SE"] <= m["ES"] / 10
    d["R4_timm_near_le_0.10"] = c["timm_schinner_sample"]["within"]["ES"] <= 0.10
    for t in ("IT", "ZL"):
        for hand, h in ms[t]["hands"].items():
            if h["scored"] and hand in ("1", "2", "3"):
                d[f"R5_{t}_hand{hand}_near_ge_0.08_far_le_0.03"] = h["ES"] >= 0.08 and h["SE"] <= 0.03
        w = ms[t]["B"]["within_len5"]
        d[f"R6_{t}_len5_near_ge_0.10_far_le_0.03"] = w["ES"] >= 0.10 and w["SE"] <= 0.03
        d[f"R7_{t}_line_break_near_le_0.05"] = ms[t]["B"]["break_in_paragraph"]["ES"] <= 0.05
    return d


# ------------------------------------------------------------------ output

def flatten(obj, prefix=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from flatten(v, f"{prefix}/{k}")
    elif isinstance(obj, list):
        for k, v in enumerate(obj):
            yield from flatten(v, f"{prefix}[{k}]")
    else:
        yield prefix, obj


def show(res: dict) -> None:
    ms = res["manuscript"]
    print("Excess mutual information in bits. near = last of w1 with first of w2; far = first of w1 with last of w2.")
    print("\nManuscript, paragraph loci, within-line pairs")
    for t in ("IT", "ZL", "ZL_comma_joined"):
        for lang in ("B", "A"):
            w = ms[t][lang]["within"]
            print(f"  {t:16s} {lang}  near {w['ES']:+.4f}  far {w['SE']:+.4f}  pairs {w['pairs']}")
    for t in ("IT", "ZL"):
        b = ms[t]["B"]
        print(f"\n{t} Currier B")
        print(f"  all four edge pairings   {b['within']}")
        print(f"  both words >= 5 signs    {b['within_len5']}")
        print(f"  identical pairs removed  {b['within_no_identical']}")
        print(f"  line break, in paragraph {b['break_in_paragraph']}")
        print(f"  line break, literal rule {b['break_literal_rule']}")
        print(f"  half-samples of pages    {b['half_samples']}")
        for hand, h in ms[t]["hands"].items():
            print(f"  hand {hand}: {h}")
    p = res["planted"]
    print("\nPlanted seam control, 30 texts (min, median, max)")
    print(f"  near {p['near_min_median_max']}  manuscript {p['manuscript_near']:+.4f}")
    print(f"  far  {p['far_min_median_max']}  manuscript {p['manuscript_far']:+.4f}"
          f"  (identical pairs removed {p['manuscript_far_without_identical_pairs']:+.4f})")
    print("\nControls in the repository")
    for name, c in res["controls"].items():
        print(f"  {name:22s} within {c['within']}  len5 {c['within_len5']}  break {c['line_break']}")
    b = res["blocks_currier_b_IT"]
    print(f"\nCurrier B in blocks of ~{BLOCK_WORDS} words: {b['scored']} scored, near median {b['near_median']},"
          f" criterion met by {b['criterion_near_gt_0.15_far_lt_0.05']}")
    for key, e in res["external"].items():
        if isinstance(e, str):
            print(f"External {key}: {e}")
        elif key == "seraphinianus":
            print(f"External seraphinianus  within {e['within']}  len5 {e['within_len5']}  break {e['line_break']}")
        else:
            print(f"External gibberish: {e['scored']} scored, near median {e['near_median']}, p90 {e['near_p90']},"
                  f" max {e['near_max']}, criterion met by {e['criterion_near_gt_0.15_far_lt_0.05']} {e['passing']}")
    print("\nDecisions")
    for k, v in res["decisions"].items():
        print(f"  {k}: {v}")
    print("\nPost hoc, not part of the protocol")
    for k, v in res["post_hoc"].items():
        print(f"  {k}: {v}")


def main() -> int:
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--write", type=Path, help="write the results as JSON")
    cli.add_argument("--verify", type=Path, help="recompute and compare with a results file")
    cli.add_argument("--seraphinianus", type=Path, help="local CS_OCR_TRANSLITERATION.txt")
    cli.add_argument("--gibberish", type=Path, help="local gibberish_transcriptions.zip")
    args = cli.parse_args()
    res = run(args.seraphinianus, args.gibberish)
    if args.verify:
        want = dict(flatten(json.loads(args.verify.read_text(encoding="utf-8"))))
        got = dict(flatten(json.loads(json.dumps(res))))
        skipped = [k for k in want if k.startswith("/external/") and
                   isinstance(res["external"][k.split("/")[2]], str)]
        skipped += [k for k in want if k.startswith("/post_hoc/blocks_above_volunteer") and k not in got]
        bad = []
        for key in sorted(set(want) | set(got)):
            if key in skipped or (key.startswith("/external/") and key not in want):
                continue
            a, b = want.get(key), got.get(key)
            same = (abs(a - b) <= 5e-5 if isinstance(a, float) and isinstance(b, (int, float))
                    and not isinstance(b, bool) else a == b)
            if not same:
                bad.append((key, a, b))
        for key, a, b in bad[:40]:
            print(f"DIFFERENT {key}: file {a} · recomputed {b}")
        print(f"{'FAIL' if bad else 'OK'} {len(got)} values recomputed, {len(bad)} different,"
              f" {len(skipped)} external values not recomputed (no local file given)")
        return 1 if bad else 0
    show(res)
    if args.write:
        args.write.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"\nWritten: {args.write}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
