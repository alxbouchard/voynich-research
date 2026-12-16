"""Offline checks on public references and isolated, temporary fixtures."""
import csv
import io
import hashlib
import sys
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

if __package__:
    from . import recovery as ledger
else:
    import recovery as ledger


class Recovery(unittest.TestCase):
    def test_reference_scope(self):
        rows = list(ledger.references())
        self.assertEqual(len(rows), 588)
        self.assertEqual(len({r["reference"] for r in rows}), 588)
        self.assertEqual(len({r["sha256"] for r in rows if r["sha256"]}), 517)
        self.assertEqual(sum(not r["sha256"] for r in rows), 5)
        self.assertEqual(sum("source_member" in r for r in rows), 148)
        self.assertIn("voynich_visual_atlas/sources/IT2a-n.txt",
                      [r["path"] for r in rows if r["reference"].startswith("voynich_phase24/")])
        self.assertEqual(sum(r["path"].startswith("voynich_phase25/") for r in rows[358:]), 86)

    def test_clean_zip_equivalent(self):
        with patch.object(ledger.Path, "exists", return_value=False):
            rows = ledger.register()
        self.assertEqual(ledger.encode(rows).encode("utf-8"), ledger.local(ledger.OUTPUT).read_bytes())

    def test_changed_path_retains_independent_copy(self):
        dest = "voynich_phase24/PROTOCOL.json"
        other = "voynich_20261028/data/IT2a-n.txt"
        sha = hashlib.sha256(ledger.local(other).read_bytes()).hexdigest()
        rows = [dict(reference="test", path=dest, sha256=sha)]
        rows.extend(dict(reference=str(i), path=f"research/dir{i}", sha256="") for i in range(5))
        with patch.object(ledger, "references", return_value=rows):
            result = ledger.register({dest, other})[0]
        self.assertEqual((result["status"], result["storage"], result["location"]),
                         ("different", "copy", other))
        self.assertNotEqual(result["observed_sha256"], result["sha256"])

    def test_unavailable_routes_are_not_evidence(self):
        rows = ledger.register(set())
        self.assertFalse(any(r["location"] or r["storage"] for r in rows))
        self.assertTrue(any("packed,unavailable" in r["reproduction"] for r in rows))
        self.assertTrue(any("remote,declared" in r["reproduction"] for r in rows))
        self.assertTrue(any(r["zip_declared"] and r["lazarus_declared"] for r in rows))

    def test_bad_payload(self):
        entry = next(r for r in ledger.read_csv("reproduction/files.csv") if r["storage"] == "packed")
        with patch.object(ledger.gzip, "open", return_value=io.BytesIO(b"wrong")):
            _, packed, routes = ledger.embedded({entry["source"]}, {entry["sha256"]}, {})
        self.assertFalse(packed)
        self.assertIn("packed,different", " ".join(routes[entry["sha256"]]))

    def test_no_private_path(self):
        for value in ["", ".git/config", "../file", "x/../../file", "/absolute", "C:/f", "~/secret"]:
            with self.assertRaises(ValueError):
                ledger.safe(value)

    def test_missing_list_keeps_references(self):
        requests = ledger.read_csv("sources/missing.csv")
        self.assertEqual(len(requests), len({(r["path"], r["sha256"]) for r in requests}))
        self.assertEqual(sum(len(r["references"].split(" | ")) for r in requests),
                         ledger.read_json("sources/acquisition.json")["ledger"]["without_route"])
        for r in requests:
            self.assertTrue(r["ids"])
            self.assertEqual(r["path"].endswith(".log"), r["review"] == "private_log")
            for report in r["reports"].split(" | "):
                self.assertTrue(ledger.local(report).is_file())

    def test_an_exact_recovery_removes_all_affected_requests(self):
        before = ledger.read_csv(ledger.OUTPUT)
        atlas = next(row for row in before if row["path"] == "voynich_phase26/data/atlas_regions.json")
        # Model duplicated references in memory, without relying on any real file being absent.
        first = dict(atlas, location="", external_url="", zip_declared="", supplement_url="")
        second = dict(first, reference="test#other")
        index = ledger.read_json("sources/research.json")
        requests = list(ledger.source_requests([first, second], index))
        self.assertEqual(len(requests), 1)
        self.assertEqual(requests[0]["ids"], "P26")
        self.assertEqual(len(requests[0]["references"].split(" | ")), 2)
        first["location"] = second["location"] = first["path"]
        self.assertEqual(list(ledger.source_requests([first, second], index)), [])

    def test_identify_renamed_and_unknown(self):
        src = ledger.local("voynich_phase24/sources/austen_1342.txt")
        with tempfile.TemporaryDirectory() as folder:
            copy = ledger.Path(folder) / "private-personal-name.txt"
            for content, status in [(src.read_bytes(), 0), (b"unknown copy", 1)]:
                copy.write_bytes(content)
                output = io.StringIO()
                with patch.object(sys, "argv", ["recovery.py", "identify", str(copy)]), redirect_stdout(output):
                    self.assertEqual(ledger.main(), status)
                result = json.loads(output.getvalue())
                self.assertNotIn(copy.name, output.getvalue())
                self.assertNotIn(folder, output.getvalue())
                self.assertEqual(result["matched"], status == 0)
                if status == 0:
                    self.assertEqual(result["references"][0]["path"], src.relative_to(ledger.ROOT).as_posix())
                    self.assertTrue(result["references"][0]["has_route"])
                else:
                    self.assertEqual(result, {"matched": False, "references": []})
                    self.assertNotIn(hashlib.sha256(content).hexdigest(), output.getvalue())
                self.assertEqual(copy.read_bytes(), content)

    def test_identify_missing_and_private(self):
        # Pretend one digest is sought by two different historical references.
        src = ledger.local("voynich_phase29/sources/PHASE28_NOTICE.md")
        sha = hashlib.sha256(src.read_bytes()).hexdigest()
        records = [dict(path="a/" + name, reference=name, sha256=sha, location="",
                        zip_declared="", supplement_url="", external_url="")
                   for name in ("source.txt", "run.log")]
        with patch.object(ledger, "read_csv", return_value=records):
            hits = ledger.identify(src)["references"]
        self.assertEqual([hit["private_log"] for hit in hits], [False, True])
        self.assertFalse(any(hit["has_route"] for hit in hits))

    def test_identify_no_directory_or_symlinks(self):
        with tempfile.TemporaryDirectory() as folder:
            root = ledger.Path(folder)
            with self.assertRaises(ValueError):
                ledger.identify(root)
            link = root / "ref"
            try:
                link.symlink_to(ledger.local("README.md"))
            except (OSError, NotImplementedError):
                self.skipTest("symlinks unavailable")
            with self.assertRaises(ValueError):
                ledger.identify(link)

    def test_find_without_scan(self):
        with patch.object(ledger, "register", side_effect=AssertionError("rescan")):
            for query in ["atlas_regions.json", "f0f24a39b480", "piece-d0f992cefc94b1"]:
                output = io.StringIO()
                with patch.object(sys, "argv", ["recovery.py", "find", query]), redirect_stdout(output):
                    self.assertEqual(ledger.main(), 0)
                self.assertEqual([r["path"] for r in csv.DictReader(io.StringIO(output.getvalue()))],
                                 ["voynich_phase26/data/atlas_regions.json"])


if __name__ == "__main__":
    unittest.main()
