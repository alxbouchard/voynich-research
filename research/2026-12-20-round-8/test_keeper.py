"""Essais isolés du gardien. Aucune lecture du vrai plan, aucun vrai livre."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import keeper as k

HELPER = 'def motif(n):\n    return ["mot"] * n\n'
GEN = '''from aide import motif

def generate(base_seed, mechanism):
    assert type(base_seed) is int and 0 <= base_seed < 2**128
    return motif(1 + base_seed % 7), [motif(len(mechanism))]
'''
SCORER = '''import json, sys
from aide import motif

for raw in sys.stdin.buffer:
    data = json.loads(raw)
    assert set(data) == {"id", "a", "b"}
    assert len(data["id"]) == 32 and data["a"] == motif(len(data["a"]))
    n = len(data["a"]) + len(data["b"][0])
    print(json.dumps({"id": data["id"], "prediction": n % 2 == 0,
                      "pairs": n, "score": n / 3}))
'''


class Checks(unittest.TestCase):
    def test_plan(self):
        plan = k.draw_plan()
        raw = k.line(plan)
        k.parse_plan(raw, k.digest(raw))
        self.assertEqual(len(plan["rows"]), 800)
        self.assertEqual(len(plan["seeds"]), 200)
        self.assertEqual(len({r["id"] for r in plan["rows"]}), 800)
        self.assertEqual(len({(r["rep"], r["mechanism"]) for r in plan["rows"]}), 800)
        for mutation in ("seed", "id", "pair", "repeat", "count", "extra"):
            bad = copy.deepcopy(plan)
            a, b = bad["rows"][:2]
            if mutation == "seed":
                bad["seeds"][0] = bad["seeds"][1]
            elif mutation == "id":
                a["id"] = b["id"]
            elif mutation == "pair":
                a.update(rep=b["rep"], mechanism=b["mechanism"])
            elif mutation == "repeat":
                a["rep"] = False
            elif mutation == "count":
                bad["rows"].pop()
            elif mutation == "extra":
                a["extra"] = 2
            with self.assertRaises(k.Refusal):
                k.valid_plan(bad)
        with self.assertRaises(k.Refusal):
            k.parse_plan(raw + b" ", k.digest(raw))
        with self.assertRaises(k.Refusal):
            k.parse_plan(raw + b" ", k.digest(raw + b" "))

    def test_answers(self):
        plan = k.draw_plan()
        good = [{"id": row["id"], "prediction": False, "score": -1} for row in plan["rows"]]
        raw = k.canonical_answers(good, plan)
        self.assertEqual(k.canonical_answers(reversed(good), plan), raw)
        for bad in [good[:-1], good + [good[0]], [dict(good[0], id="x")],
                    [dict(good[0], id=k.fresh_hex({v["id"] for v in good}))],
                    [dict(good[0], prediction=1)], [dict(good[0], score=True)],
                    [dict(good[0], score=float("nan"))], [dict(good[0], score=float("inf"))],
                    [dict(good[0], score="1")], [dict(good[0], score=None)],
                    [dict(good[0], other=1)] + good[1:]]:
            with self.assertRaises(k.Refusal):
                k.canonical_answers(bad, plan)
        for data in [b'{"id":1,"id":2}', b'{"bad":NaN}', b'{"q":Infinity}', b'\xff']:
            with self.assertRaises(k.Refusal):
                k.decode(data)


class EndToEnd(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix=".essai-", dir=k.ROOT)
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        shutil.copyfile(k.ROOT / "keeper.py", self.base / "keeper.py")
        for name, content in [("generate.py", GEN), ("score.py", SCORER), ("aide.py", HELPER)]:
            (self.base / name).write_text(content)
        self.src = ["--generator", "generate.py", "--scorer", "score.py", "--support", "aide.py"]
        self.commit = self.call("commit")
        self.c = ["--commit", self.commit]

    def call(self, *args, fail=False):
        proc = subprocess.run([*k.PYTHON, "keeper.py", *args], cwd=self.base, env=k.clean_env(),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        if fail:
            self.assertNotEqual(proc.returncode, 0)
            self.assertFalse(proc.stdout)
            self.assertNotIn(b"Traceback", proc.stderr)
        elif proc.returncode:
            self.fail("La commande d'essai a échoué. " + proc.stderr.decode())
        return proc.stdout.decode().strip()

    def options(self):
        bundle = json.loads(self.call("inventory", *self.src))["bundle"]
        return [*self.src, *self.c, "--bundle", bundle]

    def test_stream_check_release_replay(self):
        self.call("commit", fail=True)
        opts = self.options()
        (self.base / "aide.py").write_text(HELPER + "\n")
        self.call("run", *opts, fail=True)
        (self.base / "aide.py").write_text(HELPER)
        receipt = self.call("run", *opts, "--workers", "4")
        folder = self.base / "resultats"
        raw = (folder / "predictions.jsonl").read_bytes()
        manifest = json.loads((folder / "manifeste.json").read_bytes())
        self.assertEqual(k.digest(raw), receipt)
        self.assertEqual(len(raw.splitlines()), 800)
        plan = k.read_plan(self.base, self.commit)
        hash_by_id = {}
        for entry in plan["rows"]:
            seed = int(plan["seeds"][entry["rep"]], 16)
            simulated = {"id": entry["id"], "a": ["mot"] * (1 + seed % 7),
                         "b": [["mot"] * len(entry["mechanism"])]}
            hash_by_id[entry["id"]] = k.digest(k.line(simulated))
        self.assertEqual(k.digest(k.line(hash_by_id)), manifest["inputs_sha256"])
        self.assertEqual({p.name for p in folder.iterdir()}, {"predictions.jsonl", "manifeste.json"})
        self.assertFalse(list(self.base.glob(".code-*")))
        self.assertFalse((self.base / "plan-ouvert.json").exists())
        self.call("release", *self.c, "--sha256", "0" * 64, fail=True)
        self.assertFalse((self.base / "plan-ouvert.json").exists())
        self.call("run", *opts, fail=True)
        sha = ["--sha256", receipt]
        self.assertEqual(self.call("verify", *self.c, *sha), receipt)
        self.assertEqual(self.call("release", *self.c, *sha), self.commit)
        self.assertEqual(k.digest((self.base / "plan-ouvert.json").read_bytes()), self.commit)
        self.assertEqual(self.call("replay", *opts, *sha, "--plan", "plan-ouvert.json",
                                   "--inputs-sha256", manifest["inputs_sha256"],
                                   "--workers", "3"), receipt)
        (folder / "predictions.jsonl").write_bytes(raw[:-1])
        self.call("verify", *self.c, *sha, fail=True)

    def test_import(self):
        plan = k.read_plan(self.base, self.commit)
        answers = [{"id": v["id"], "prediction": True} for v in plan["rows"]]
        path = self.base / "in.jsonl"
        path.write_bytes(b"".join(map(k.line, answers[:-1])))
        self.call("import", *self.c, "--file", path.name, fail=True)
        path.write_bytes(b"".join(map(k.line, answers)))
        got = self.call("import", *self.c, "--file", path.name)
        self.assertEqual(got, k.digest(k.canonical_answers(answers, plan)))
        self.assertEqual(self.call("verify", *self.c, "--sha256", got), got)

    def test_large_views(self):
        gen = GEN.replace("def generate", "seen = False\ndef generate").replace(
            "    return motif", "    global seen\n    if not seen:\n"
            "        seen = True\n        return motif(60000), [motif(1)]\n    return motif")
        (self.base / "generate.py").write_text(gen)
        got = self.call("run", *self.options(), "--workers", "4")
        self.assertEqual(self.call("verify", *self.c, "--sha256", got), got)

    def test_reader_faults(self):
        for code in ("raise Exception('erreur factice')", "import time; time.sleep(10)",
                     SCORER.replace('data["id"], "prediction"', '"mauvais", "prediction"'),
                     SCORER + '\nprint("excès")'):
            (self.base / "score.py").write_text(code)
            self.call("run", *self.options(), "--workers", "2", "--timeout",
                      "0.5" if "sleep" in code else "5", fail=True)
            self.assertFalse((self.base / "resultats").exists())
            self.assertFalse(list(self.base.glob(".code-*")))


if __name__ == "__main__":
    unittest.main()
