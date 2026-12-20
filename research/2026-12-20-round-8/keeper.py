#!/usr/bin/env python3
"""Gardien local R8, Python standard. Voir PROTOCOLE.md."""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import secrets
import selectors
import stat
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
COUNT = 200
FAMILIES = ("first", "independent", "formula", "last")
FORMAT = "R8-plan-v1"
MAX_REPLY = 1 << 20
HEX128 = re.compile(r"[0-9a-f]{32}")
HEX256 = re.compile(r"[0-9a-f]{64}")


class Refusal(Exception):
    """Un message de rejet ne doit contenir aucune valeur tirée ou calculée."""


def require(test, message):
    if not test:
        raise Refusal(message)


def line(value):
    """JSON canonique local, UTF-8 sans BOM, un LF final compris dans l'empreinte."""
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def unique_keys(items):
    result = dict(items)
    require(len(items) == len(result), "Champ JSON en double.")
    return result


def reject_constant(_):
    raise Refusal("Nombre non fini.")


def decode(raw):
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys,
                          parse_constant=reject_constant)
    except (ValueError, UnicodeError, RecursionError):
        raise Refusal("JSON UTF-8 invalide.") from None


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def exclusive_write(path, raw):
    """Écriture privée, sans écrasement, par lien atomique dans le même dossier."""
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".en-cours-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.link(name, path)
        except FileExistsError:
            raise Refusal("Sortie déjà présente. Aucun remplacement.") from None
    finally:
        os.unlink(name)


def fresh_hex(used):
    while True:
        identifier = secrets.token_hex(16)
        if identifier not in used:
            used.add(identifier)
            return identifier


def draw_plan():
    used = set()
    seeds = [fresh_hex(used) for _ in range(COUNT)]
    rows = [{"id": fresh_hex(used), "rep": rep, "mechanism": mechanism}
            for rep in range(COUNT) for mechanism in FAMILIES]
    secrets.SystemRandom().shuffle(rows)
    return {"format": FORMAT, "seeds": seeds, "rows": rows}


def is_hex128(value):
    return type(value) is str and HEX128.fullmatch(value) is not None


def valid_plan(plan):
    require(type(plan) is dict and set(plan) == {"format", "rows", "seeds"}
            and plan["format"] == FORMAT, "Format du plan invalide.")
    seeds, rows = plan["seeds"], plan["rows"]
    require(type(seeds) is list and len(seeds) == COUNT
            and all(map(is_hex128, seeds)) and len(set(seeds)) == COUNT,
            "Graines du plan invalides.")
    require(type(rows) is list and len(rows) == COUNT * len(FAMILIES),
            "Effectif du plan invalide.")
    used = set(seeds)
    pairs = set()
    for row in rows:
        require(type(row) is dict and set(row) == {"id", "rep", "mechanism"}
                and is_hex128(row["id"]) and row["id"] not in used
                and type(row["rep"]) is int and 0 <= row["rep"] < COUNT
                and row["mechanism"] in FAMILIES, "Entrée de plan invalide.")
        used.add(row["id"])
        pairs.add((row["rep"], row["mechanism"]))
    require(len(pairs) == len(rows), "Appariement incomplet.")


def private_folder(root):
    folder = root / ".prive"
    folder.mkdir(mode=0o700, exist_ok=True)
    info = folder.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid()
            and (info.st_mode & 0o077) == 0, "Dossier privé non protégé.")
    return folder


def parse_plan(raw, commitment):
    require(HEX256.fullmatch(commitment) and digest(raw) == commitment,
            "Empreinte du plan incorrecte.")
    plan = decode(raw)
    valid_plan(plan)
    require(raw == line(plan), "Sérialisation du plan invalide.")
    return plan


def read_plan(root, commitment):
    path = private_folder(root) / "plan.json"
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid()
            and (info.st_mode & 0o077) == 0 and info.st_nlink == 1,
            "Fichier privé non protégé.")
    require((root / "engagement.sha256").read_bytes() == (commitment + "\n").encode(),
            "Engagement public différent.")
    return parse_plan(path.read_bytes(), commitment)


def commit(root):
    folder = private_folder(root)
    path = folder / "plan.json"
    public = root / "engagement.sha256"
    require(not path.exists() and not public.exists(), "Engagement déjà réalisé.")
    raw = line(draw_plan())
    commitment = digest(raw)
    parse_plan(raw, commitment)
    exclusive_write(path, raw)
    exclusive_write(public, (commitment + "\n").encode("ascii"))
    read_plan(root, commitment)
    return commitment


def check_answer(row, expected=None):
    require(type(row) is dict and is_hex128(row.get("id"))
            and type(row.get("prediction")) is bool,
            "Réponse invalide. Identifiant ou booléen attendu.")
    require(expected is None or row["id"] == expected,
            "Réponse décalée ou identifiant inconnu.")
    for name, value in row.items():
        if name in ("id", "prediction"):
            continue
        require(name and (type(value) is int
                          or (type(value) is float and math.isfinite(value))),
                "Champ auxiliaire non numérique ou non fini.")


def canonical_answers(rows, plan):
    known = {row["id"] for row in plan["rows"]}
    answers = {}
    schema = None
    for row in rows:
        check_answer(row)
        identifier = row["id"]
        require(identifier in known and identifier not in answers,
                "Réponse étrangère ou multiple.")
        if schema is None:
            schema = set(row)
        require(set(row) == schema, "Champs de réponse incohérents.")
        encoded = line(row)
        require(len(encoded) <= MAX_REPLY, "Réponse trop volumineuse.")
        answers[identifier] = encoded
    require(set(answers) == known, "Réponses incomplètes.")
    return b"".join(answers[k] for k in sorted(answers))


def read_answers(path, plan):
    def responses():
        with path.open("rb") as stream:
            while True:
                raw = stream.readline(MAX_REPLY + 1)
                if not raw:
                    return
                require(len(raw) <= MAX_REPLY and raw.endswith(b"\n"),
                        "Ligne de réponse trop longue ou incomplète.")
                yield decode(raw)
    return canonical_answers(responses(), plan)


def source_bundle(generator, scorer, support):
    files = {}
    for path in (generator, scorer, *support):
        require(path.is_file() and not path.is_symlink()
                and path.name not in files and path.name != "keeper.py",
                "Source absente, lien ou nom de fichier ambigu.")
        files[path.name] = path.read_bytes()
    require(generator.suffix == scorer.suffix == ".py", "Deux scripts Python requis.")
    spec = {"format": "R8-sources-v1", "generator": generator.name,
            "scorer": scorer.name, "keeper_sha256": digest(Path(__file__).read_bytes()),
            "files": {k: digest(v) for k, v in files.items()}}
    return spec, files


def clean_env():
    return {"PATH": os.defpath, "LC_ALL": "C", "PYTHONHASHSEED": "0"}


PYTHON = [sys.executable, "-S", "-B", "-u", "-X", "utf8"]


def score_book(generate, scorer, job):
    # Le générateur ne reçoit pas le pseudonyme. Le lecteur ne reçoit que id, a, b.
    with contextlib.redirect_stdout(sys.stderr):
        views = generate(int(job["seed"], 16), job["mechanism"])
    require(type(views) is tuple and len(views) == 2, "Deux lectures attendues.")
    payload = line({"id": job["id"], "a": views[0], "b": views[1]})
    del views
    fingerprint = digest(payload)
    scorer.stdin.write(payload)
    scorer.stdin.flush()
    del payload
    raw = scorer.stdout.readline(MAX_REPLY + 1)
    require(len(raw) <= MAX_REPLY and raw.endswith(b"\n"), "Réponse incomplète.")
    answer = decode(raw)
    check_answer(answer, job["id"])
    return {"answer": answer, "source": fingerprint}


def worker(generator, scorer):
    # Sous-processus interne. Ne lit pas le plan, ne reçoit qu'un travail à la fois.
    base = Path.cwd()
    sys.path.insert(0, str(base))
    with contextlib.redirect_stdout(sys.stderr):
        spec = importlib.util.spec_from_file_location("generate", base / generator)
        module = importlib.util.module_from_spec(spec)
        sys.modules["generate"] = module
        spec.loader.exec_module(module)
    with subprocess.Popen([*PYTHON, str(base / scorer)], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          cwd=base, env=clean_env(), close_fds=True) as child:
        try:
            for raw in sys.stdin.buffer:
                result = score_book(module.generate, child, decode(raw))
                sys.stdout.buffer.write(line(result))
                sys.stdout.buffer.flush()
            child.stdin.close()
            require(child.stdout.read(1) == b"" and child.wait() == 0,
                    "Fin de flux du lecteur invalide.")
        finally:
            if child.poll() is None:
                child.kill()


def next_job(pipe, pending, seeds, deadline):
    task = next(pending, None)
    pipe["expected"] = task and task["id"]
    pipe["deadline"] = deadline
    if task is None:
        pipe["process"].stdin.close()
    else:
        job = {"id": task["id"], "mechanism": task["mechanism"],
               "seed": seeds[task["rep"]]}
        pipe["process"].stdin.write(line(job))
        pipe["process"].stdin.flush()


def collect(plan, stage, spec, workers, timeout):
    """Un travail en vol par paire de processus, sans file d'attente de livres."""
    import signal
    require(1 <= workers <= 4 and math.isfinite(timeout) and timeout > 0,
            "Paramètres de flux invalides.")
    answers, sources, processes = [], {}, []
    with selectors.DefaultSelector() as watch:
        try:
            for lane in range(workers):
                cmd = [*PYTHON, str(Path(__file__).resolve()), "_worker",
                       spec["generator"], spec["scorer"]]
                process = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                           cwd=stage, env=clean_env(), close_fds=True,
                                           start_new_session=True)
                processes.append(process)
                pipe = {"process": process, "buf": bytearray(),
                        "pending": iter(plan["rows"][lane::workers])}
                watch.register(process.stdout, selectors.EVENT_READ, pipe)
                next_job(pipe, pipe["pending"], plan["seeds"], time.monotonic() + timeout)
            while watch.get_map():
                left = min(k.data["deadline"] for k in watch.get_map().values()) - time.monotonic()
                require(left > 0, "Délai dépassé pour un livre ou une fin de flux.")
                for key, _ in watch.select(left):
                    pipe = key.data
                    process = pipe["process"]
                    chunk = os.read(key.fd, 65536)
                    if not chunk:
                        watch.unregister(key.fileobj)
                        require(pipe["expected"] is None and not pipe["buf"]
                                and process.wait(timeout=timeout) == 0,
                                "Échec d'un processus ou arrêt prématuré.")
                        continue
                    pipe["buf"].extend(chunk)
                    buf = pipe["buf"]
                    require(len(buf) <= MAX_REPLY + 256, "Réponse trop longue.")
                    if b"\n" not in buf:
                        continue
                    require(buf.count(b"\n") == 1 and buf.endswith(b"\n")
                            and pipe["expected"] is not None, "Réponse surnuméraire.")
                    result = decode(bytes(buf))
                    buf.clear()
                    check_answer(result["answer"], pipe["expected"])
                    require(HEX256.fullmatch(result["source"]), "Empreinte de livre invalide.")
                    sources[pipe["expected"]] = result["source"]
                    answers.append(result["answer"])
                    next_job(pipe, pipe["pending"], plan["seeds"], time.monotonic() + timeout)
        finally:
            for process in processes:
                if process.returncode is None:
                    with contextlib.suppress(ProcessLookupError):
                        os.killpg(process.pid, signal.SIGKILL)
                process.wait()
                process.stdin.close()
                process.stdout.close()
    return canonical_answers(answers, plan), digest(line(sources))


def run_blind(root, plan, bundle, args):
    spec, files = source_bundle(args.generator, args.scorer, args.support)
    require(digest(line(spec)) == bundle, "Les fichiers divergent de l'inventaire signé.")
    with tempfile.TemporaryDirectory(prefix=".code-", dir=root) as directory:
        stage = Path(directory)
        for name, raw in files.items():
            exclusive_write(stage / name, raw)
        raw, inputs = collect(plan, stage, spec, args.workers, args.timeout)
        require(all((stage / k).read_bytes() == v for k, v in files.items())
                and {p.name for p in stage.iterdir()} == set(files)
                and spec == source_bundle(args.generator, args.scorer, args.support)[0],
                "Fichiers modifiés en cours d'exécution.")
    return raw, {"mode": "stream", "bundle": bundle, "sources": spec,
                 "workers": args.workers, "python": sys.version.split()[0],
                 "inputs_sha256": inputs}


def seal(root, commitment, raw, metadata):
    path = root / "resultats"
    require(not path.exists(), "Les réponses ont déjà été scellées.")
    receipt = dict(metadata, format="R8-receipt-v1", commitment=commitment,
                   count=COUNT * len(FAMILIES), predictions_sha256=digest(raw))
    with tempfile.TemporaryDirectory(dir=root, prefix=".scellement-") as name:
        stage = Path(name)
        exclusive_write(stage / "predictions.jsonl", raw)
        exclusive_write(stage / "manifeste.json", line(receipt))
        stage.rename(path)
    return verify(root, commitment, receipt["predictions_sha256"])


def verify(root, commitment, expected):
    plan = read_plan(root, commitment)
    path = root / "resultats"
    encoded = (path / "manifeste.json").read_bytes()
    receipt = decode(encoded)
    require(encoded == line(receipt) and receipt["format"] == "R8-receipt-v1"
            and receipt["commitment"] == commitment
            and receipt["count"] == len(plan["rows"]), "Manifeste incorrect.")
    if receipt["mode"] == "stream":
        require(digest(line(receipt["sources"])) == receipt["bundle"]
                and HEX256.fullmatch(receipt["inputs_sha256"])
                and receipt["workers"] in (1, 2, 3, 4), "Inventaire incorrect.")
    else:
        require(receipt["mode"] == "import", "Origine des réponses inconnue.")
    path = path / "predictions.jsonl"
    raw = read_answers(path, plan)
    require(path.read_bytes() == raw and HEX256.fullmatch(expected)
            and digest(raw) == expected == receipt["predictions_sha256"],
            "Prédictions non canoniques ou empreinte différente.")
    return expected


def actual_run(root, args):
    plan = read_plan(root, args.commit)
    require(not (root / "resultats").exists(), "Résultats déjà scellés.")
    if args.command == "run":
        raw, metadata = run_blind(root, plan, args.bundle, args)
    else:
        raw = read_answers(args.file, plan)
        metadata = {"mode": "import"}
    read_plan(root, args.commit)
    return seal(root, args.commit, raw, metadata)


def release(root, commitment, expected):
    verify(root, commitment, expected)
    raw = line(read_plan(root, commitment))
    exclusive_write(root / "plan-ouvert.json", raw)
    return digest(raw)


def cli():
    parser = argparse.ArgumentParser(description="Gardien R8, empreintes SHA-256.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("commit", help="tirage unique du plan")
    for name in ("inventory", "run", "import", "verify", "release", "replay"):
        cmd = commands.add_parser(name)
        if name != "inventory":
            cmd.add_argument("--commit", required=True)
        if name in ("inventory", "run", "replay"):
            cmd.add_argument("--generator", required=True, type=Path)
            cmd.add_argument("--scorer", required=True, type=Path)
            cmd.add_argument("--support", action="append", default=[], type=Path)
        if name in ("run", "replay"):
            cmd.add_argument("--bundle", required=True)
            cmd.add_argument("--workers", type=int, choices=range(1, 5), default=4)
            cmd.add_argument("--timeout", type=float, default=300)
        if name in ("verify", "release", "replay"):
            cmd.add_argument("--sha256", required=True, help="empreinte externe des prédictions")
        if name == "import":
            cmd.add_argument("--file", required=True, type=Path)
        if name == "replay":
            cmd.add_argument("--plan", required=True, type=Path)
            cmd.add_argument("--inputs-sha256")
    return parser.parse_args()


def main():
    os.umask(0o077)
    if len(sys.argv) == 4 and sys.argv[1] == "_worker":
        worker(sys.argv[2], sys.argv[3])
        return
    args = cli()
    if args.command == "commit":
        print(commit(ROOT))
    elif args.command == "inventory":
        spec = source_bundle(args.generator, args.scorer, args.support)[0]
        print(line({"bundle": digest(line(spec)), "sources": spec}).decode(), end="")
    elif args.command in ("run", "import"):
        print(actual_run(ROOT, args))
    elif args.command == "verify":
        print(verify(ROOT, args.commit, args.sha256))
    elif args.command == "release":
        print(release(ROOT, args.commit, args.sha256))
    elif args.command == "replay":
        plan = parse_plan(args.plan.read_bytes(), args.commit)
        raw, meta = run_blind(ROOT, plan, args.bundle, args)
        require(digest(raw) == args.sha256
                and (args.inputs_sha256 is None or args.inputs_sha256 == meta["inputs_sha256"]),
                "Relecture différente.")
        print(digest(raw))


if __name__ == "__main__":
    try:
        main()
    except Refusal as exc:
        sys.exit(str(exc))
    except Exception:
        # Aucune trace de pile, donnée, graine ou étiquette dans les diagnostics.
        sys.exit("Arrêt du gardien. Erreur de fichier, de programme ou de format.")
