"""Offline tests. Deliberate mismatches stay in memory."""
import csv
import io
import hashlib
import sys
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
