"""Regression checks for the 21 December 2026 bibliographic snapshot."""

import csv
from collections import Counter
import io
from pathlib import Path
import shutil
import tempfile
import unittest

import reproduire


ROOT = Path(__file__).parent


class InventoryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.inputs = Path(tmp.name) / "inputs"
        shutil.copytree(ROOT / "inputs", self.inputs)

    def test_exact_replay_without_reference_in_input(self):
        actual = reproduire.render(self.inputs)
        self.assertEqual(actual, (ROOT / "NOTICES.csv").read_bytes())
        rows = list(csv.DictReader(io.StringIO(actual.decode("utf-8"))))
        self.assertEqual(len({r["id"] for r in rows}), 366)
        self.assertEqual(Counter(r["classe"] for r in rows), {
            "couple": 53, "repere": 10, "extrait": 9, "ancien": 6,
            "cite": 17, "plage": 16, "revision": 1, "inconnu": 254,
        })
        self.assertEqual(sum(int(r["nb_passages_dic"]) for r in rows), 79)
        self.assertEqual({r["admissible"] for r in rows}, {"0"})

    def test_overlapping_evidence_and_version_changes(self):
        data = reproduire.render(self.inputs).decode("utf-8")
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(data))}
        self.assertEqual(rows["b1.4.096"]["nb_passages_dic"], "1")  # Five files.
        self.assertEqual(rows["b1.1.001"]["nb_passages_dic"], "3")
        self.assertEqual(rows["b1.2.070"]["ligne_decembre"], "296")
        self.assertEqual(rows["b1.2.023"]["classe"], "ancien")  # Also in May.
        self.assertEqual(rows["b1.2.024"]["classe"], "plage")
        self.assertEqual(rows["b3.3.080"]["archive_junk"], "1")
        self.assertEqual(rows["b3.3.579"]["classe"], "revision")

    def test_input_changes_affect_classification(self):
        with (self.inputs / "index.txt").open("a") as out:
            out.write("by-hand/b1.2.024.txt\n")
        data = reproduire.render(self.inputs).decode("utf-8")
        row = next(r for r in csv.DictReader(io.StringIO(data)) if r["id"] == "b1.2.024")
        self.assertEqual((row["classe"], row["plage_mai"]), ("ancien", "1"))

    def test_bad_evidence_is_not_silently_discarded(self):
        for name, line in [
            ("registre.txt", "9999 b1.1.001"),
            ("index.txt", "cribs/XXXX.cribs"),
            ("index.txt", "by-hand/b3.2.999.txt"),
            ("index.txt", "bencao/clean/wh/ROOS-b1.2.024.utf"),
            ("index.txt", "dics/unreadable.dic"),
        ]:
            with self.subTest(line=line):
                path = self.inputs / name
                original = path.read_text()
                path.write_text(original + line + "\n")
                with self.assertRaises(ValueError):
                    reproduire.render(self.inputs)
                path.write_text(original)

    def test_lost_variant_even_when_distinct_count_would_stay_equal(self):
        path = self.inputs / "index.txt"
        path.write_text(path.read_text().replace("dics/ROOS_f105v.32_0.dic\n", ""))
        with self.assertRaises(ValueError):
            reproduire.render(self.inputs)
