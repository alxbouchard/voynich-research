#!/usr/bin/env python3
"""R9. Local blind holdout, Python standard library only. See --help."""
import argparse
import hashlib
import hmac
import io
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
PRIVATE = ROOT / ".private"
PUBLIC = ROOT / "public"
OPENED = ROOT / "opened"


def check(condition, reason):
    if not condition:
        raise SystemExit(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def line(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


def unique(items):
    result = dict(items)
    check(len(result) == len(items), "Duplicate JSON field.")
    return result


def obj(raw):
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    check(type(value) is dict, "JSON object required.")
    return value


def write(path, raw):
    with path.open("xb") as dst:
        dst.write(raw)
        dst.flush()
        os.fsync(dst.fileno())


def publish(folder, files):
    check(not folder.exists(), "Output already exists.")
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".output-") as name:
        for key, raw in files.items():
            write(Path(name) / key, raw)
        Path(name).rename(folder)


def commit():
    check(not (ROOT / "commitment.sha256").exists(), "Already committed.")
    PRIVATE.mkdir(mode=0o700)
    seed = secrets.token_bytes(32)
    write(PRIVATE / "seed.bin", seed)
    write(ROOT / "commitment.sha256", (sha(seed) + "\n").encode("ascii"))
    print(sha(seed))


def private_seed(commitment):
    seed = (PRIVATE / "seed.bin").read_bytes()
    check(len(seed) == 32 and sha(seed) == commitment and
          (ROOT / "commitment.sha256").read_bytes() == (commitment + "\n").encode("ascii"),
          "Seed commitment mismatch.")
    return seed


def derive(seed, purpose, index):
    # Zero-based generator order. Independent domains, unrelated to book contents.
    return hmac.digest(seed, b"R9/v1/" + purpose + b"\0" + index.to_bytes(8, "big"), "sha256")


def pseudonym(seed, index):
    return derive(seed, b"id", index)[:16].hex()


def check_truth(value):
    check(type(value) is dict and type(value.get("source_id")) is str
          and re.fullmatch("[0-9]+", value["source_id"])
          and all(type(value.get(k)) is str for k in ("family", "version")),
          "Invalid truth schema.")


def invoke(script, data, timeout):
    # The score process has no seed, filename, pseudonym or truth in its input.
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".process-") as cwd:
        proc = subprocess.run([sys.executable, "-I", "-B", str(script)], input=data,
                              cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              timeout=timeout, env={"PATH": os.defpath, "LC_ALL": "C"})
        check(proc.returncode == 0, "Child process failed.")
        return io.BytesIO(proc.stdout)


def inputs(args):
    return {"generator_sha256": sha(args.generator.read_bytes()),
            "scorer_sha256": sha(args.scorer.read_bytes()),
            "keeper_sha256": sha(Path(__file__).read_bytes())}


def evaluate(args, seed, expected):
    files = inputs(args)
    check(all(files[k] == v for k, v in expected.items()), "Program digest mismatch.")
    source = str(args.source.resolve(strict=True))
    check(args.timeout > 0 and (args.count is None or args.count > 0), "Invalid limits.")
    request = line({"seed": seed.hex(), "source": source})
    if args.cmd == "run":
        # Reserve the only real run after preflight, before executing either child.
        write(PRIVATE / "started", (args.commit + "\n").encode("ascii"))
    truth, books = {}, []
    with invoke(args.generator.resolve(), request, args.timeout) as generated:
        for i, raw in enumerate(generated):
            entry = obj(raw)
            check(set(entry) == {"truth", "book"} and type(entry["book"]) is dict,
                  "Invalid generator record.")
            check_truth(entry["truth"])
            key = pseudonym(seed, i)
            check(key not in truth, "Pseudonym collision.")
            truth[key] = line({"id": key, "truth": entry["truth"]})
            books.append((derive(seed, b"order", i), key, line(entry["book"])))
    check(books and (args.count is None or len(books) == args.count), "Book count mismatch.")
    books.sort()
    check(len({b[0] for b in books}) == len(books), "Shuffle collision.")
    responses = {}
    with invoke(args.scorer.resolve(), b"".join(b[2] for b in books), args.timeout) as scored:
        for _, key, book in books:
            raw = scored.readline()
            check(raw, "Missing response.")
            responses[key] = line({"id": key, "book_sha256": sha(book), "response": obj(raw)})
        check(not scored.read(1), "Extra response.")
    check(files == inputs(args), "Program changed during execution.")
    answers = b"".join(responses[k] for k in sorted(responses))
    labels = b"".join(truth[k] for k in sorted(truth))
    manifest = dict(files, format="R9-v1", count=len(books), python=sys.version.split()[0],
                    commitment=sha(seed), truth_sha256=sha(labels),
                    predictions_sha256=sha(answers))
    return answers, labels, manifest


def validate(public, seed, labels, digest):
    encoded = (public / "manifest.json").read_bytes()
    manifest = obj(encoded)
    answers = (public / "predictions.jsonl").read_bytes()
    check(line(manifest) == encoded and manifest["format"] == "R9-v1"
          and manifest["commitment"] == sha(seed) and manifest["truth_sha256"] == sha(labels)
          and manifest["predictions_sha256"] == sha(answers) == digest,
          "Commitment, manifest or results mismatch.")
    ids = []
    for a, t in zip(io.BytesIO(answers), io.BytesIO(labels), strict=True):
        x, y = obj(a), obj(t)
        check(a == line(x) and t == line(y) and set(y) == {"id", "truth"}
              and set(x) == {"id", "response", "book_sha256"} and x["id"] == y["id"]
              and type(x["response"]) is dict and re.fullmatch("[0-9a-f]{64}", x["book_sha256"]),
              "Noncanonical or unpaired records.")
        check_truth(y["truth"])
        ids.append(x["id"])
    check(len(ids) == manifest["count"] > 0 and len(set(ids)) == len(ids)
          and ids == sorted(pseudonym(seed, i) for i in range(len(ids))),
          "Count or pseudonym mismatch.")
    return manifest


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("commit", help="One-time secret draw in a fresh directory.")
    for name in ("run", "verify", "release", "replay"):
        p = commands.add_parser(name)
        p.add_argument("--commit", required=True)
        if name in ("run", "replay"):
            for key in ("generator", "scorer", "source"):
                p.add_argument("--" + key, type=Path, required=True)
            p.add_argument("--count", type=int)
            p.add_argument("--timeout", type=int, default=1800, help="Seconds per process.")
        if name == "run":
            p.add_argument("--generator-sha256", required=True)
            p.add_argument("--scorer-sha256", required=True)
        else:
            p.add_argument("--predictions-sha256", required=True)
        if name == "replay":
            p.add_argument("--opened", type=Path, default=OPENED)
            p.add_argument("--public", type=Path, default=PUBLIC)
    args = parser.parse_args()
    if args.cmd == "commit":
        return commit()
    if args.cmd == "replay":
        seed = bytes.fromhex((args.opened / "seed.hex").read_text("ascii").strip())
        check(len(seed) == 32 and sha(seed) == args.commit, "Revealed seed mismatch.")
        labels = (args.opened / "truth.jsonl").read_bytes()
        ref = validate(args.public, seed, labels, args.predictions_sha256)
        expected = {k: ref[k] for k in ("generator_sha256", "scorer_sha256", "keeper_sha256")}
        out, truth, meta = evaluate(args, seed, expected)
        check(truth == labels and out == (args.public / "predictions.jsonl").read_bytes(),
              "Replay mismatch.")
        print(meta["predictions_sha256"])
        return
    seed = private_seed(args.commit)
    hidden = PRIVATE / "truth.jsonl"
    if args.cmd == "run":
        check(not PUBLIC.exists() and not hidden.exists() and not OPENED.exists(),
              "Prior results exist.")
        expected = {"generator_sha256": args.generator_sha256, "scorer_sha256": args.scorer_sha256}
        answers, labels, meta = evaluate(args, seed, expected)
        write(hidden, labels)
        publish(PUBLIC, {"predictions.jsonl": answers, "manifest.json": line(meta)})
        args.predictions_sha256 = meta["predictions_sha256"]
    labels = hidden.read_bytes()
    meta = validate(PUBLIC, seed, labels, args.predictions_sha256)
    if args.cmd == "release":
        publish(OPENED, {"seed.hex": (seed.hex() + "\n").encode("ascii"), "truth.jsonl": labels})
    print(line(meta).decode("ascii"), end="")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # No child data, seed, record or traceback in diagnostics.
        sys.exit("Keeper stopped. Check files, JSON schema, line counts and timeouts.")
