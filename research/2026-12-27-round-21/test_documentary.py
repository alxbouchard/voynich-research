"""Photographic provenance and documentary checks. No new images are fetched."""
from collections import Counter
from csv import DictReader
from math import comb
from random import Random
import unittest

from identity import counterexample
from margins import compare
from readings import HERE, florence, read


class Documents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (HERE / "sources.csv").open(encoding="utf-8", newline="") as f:
            cls.sources = {r["file"]: r for r in DictReader(f)}

    def test_main_mask_orders_and_manifest(self):
        expected = set()
        for stem, series, seq, seed in (
            ("w7022_body", "w7022", range(70, 146), 24339),
            ("w213_body", "w213", range(26, 96), 24339),
            ("w1825_body", "w1825", range(45, 116), 24339),
            ("w702_body", "w702", range(26, 126), 24339),
            ("pavia_a", "pavia_a", range(92, 126), 19277),
            ("pavia_b", "pavia_b", range(92, 126), 87901),
            ("w626_body_a", "w626", range(386, 427), 210626),
            ("florence_corners", "corners", range(106, 137, 2), 271213)
        ):
            order = list(seq)
            Random(seed).shuffle(order)
            records = read(stem)
            self.assertEqual({int(r.get("view", r.get("index"))) for r in records}, set(order))
            for row in records:
                key = row["mask"]
                self.assertEqual(int(row.get("view", row.get("index"))), order[int(key[1:])-1])
                expected.add((series, key))
                if series == "w1825":
                    expected.add((series, "top" + key))
        rows = read("florence_table")
        order = [int(r["index"]) for r in rows if r["label"]]
        Random(71232).shuffle(order)
        self.assertEqual(order, [int(r["index"]) for r in sorted(
            (r for r in rows if r["label"]), key=lambda r: int(r["label"]))])
        for prefix in ("AS", "BS", "AL", "BL"):
            expected.update(("oxford", f"{prefix}{j:02d}") for j in range(1, 12))
        expected.update(("trinity", k + side) for k in "ABCDEFGH" for side in "01")
        expected.update(("florence", "plate" + str(k)) for k in range(4))
        expected.update(("w702_turns", f"V{j:03d}") for j in range(1, 41))
        expected.update(("w626_table", str(j)) for j in range(1, 4))
        actual = read("mask_hashes")
        self.assertEqual(len(actual), 620)
        self.assertEqual(len(actual), len(expected))
        self.assertEqual(expected, {(r["series"], r["mask"]) for r in actual})
        for r in actual:
            self.assertRegex(r["rgb_sha256"], "^[a-f0-9]{64}$")

    def test_oxford_same_nine_images(self):
        rows = read("oxford_archive")
        self.assertEqual([r["key"] for r in rows], [f"ox-{k:04d}" for k in range(82, 91)])
        for r in rows:
            first = self.sources[r["key"] + ".jpg"]
            second = self.sources["zoom-" + r["key"][3:] + ".jpg"]
            for key in ("sha256", "bytes", "url"):
                self.assertEqual(r[key], first[key])
            self.assertEqual(first["url"].replace("/512,/", "/2200,/"), second["url"])

    def test_crops_and_random_orders(self):
        coords = ("x1", "y1", "x2", "y2")
        for ab, seed in (("a", 521), ("b", 529)):
            for version, wide in (("small", False), ("high", True)):
                inputs = read("oxford_" + version + "_" + ab)
                reference = read("oxford_small_a")
                sequence = list(range(1, 12))
                Random(seed + wide).shuffle(sequence)
                self.assertEqual([int(r["field"]) for r in sorted(inputs, key=lambda x: x["mask"])],
                                 sequence)
                self.assertEqual([r["index"] for r in inputs], [r["index"] for r in reference])
                for ref, row in zip(reference, inputs):
                    self.assertEqual(ref["field"], row["field"])
                    for key in coords:
                        self.assertEqual(int(row[key]), round(int(ref[key]) * (2200 if wide else 512) / 512))

    def test_oxford_readings(self):
        for version in ("small", "high"):
            a, b = (read("oxford_" + version + "_" + x) for x in ("a", "b"))
            self.assertEqual([r["extra"] for r in a], [r["extra"] for r in b])
            self.assertEqual(sum(bool(x["value"]) and x["value"] == y["value"]
                                 for x, y in zip(a, b)), 6 if version == "small" else 11)
            if version == "small":
                self.assertEqual((a[1]["value"], b[1]["value"]), ("110", ""))
                self.assertEqual((a[9]["value"], b[9]["value"]), ("", "110"))
                continue
            for rows in (a, b):
                self.assertEqual([int(r["value"]) for r in rows],
                                 [110, 110, 110, 111, 111, 111, 111, 140, 111, 110, 111])
                self.assertEqual([r["reading"] for r in rows if r["extra"] == "Y"], ["a tergo"] * 5)
                self.assertEqual([int(r["field"]) for r in rows if r["extra"] == "Y"], [1, 2, 3, 8, 10])
                self.assertEqual({v for v, n in Counter(r["index"] for r in rows).items() if n > 1},
                                 {"84", "87"})

    def test_margins_do_not_repair_lost_keys(self):
        result, _ = compare()
        self.assertEqual((result["roman_read"], result["arabic_read"]), (11, 16))
        self.assertEqual(result["offsets_when_both_read"], {"1": 11})
        self.assertEqual(result["direct"], dict(compared=52, agrees=52, differences=[]))
        self.assertEqual(result["model"], dict(compared=80, agrees=79, differences=["I013"]))
        for masked in (False, True):
            entry = next(e for e in florence(blind=masked) if e.ref == "I104")
            self.assertIsNone(entry.target)
            self.assertEqual(entry.raw, "63r" if masked else "64r")

    def test_herbal_photos(self):
        views = Counter((r["collection"], int(r["view_or_index"]))
                        for r in self.sources.values() if r["view_or_index"].isdecimal()
                        and r["file"].endswith(".jpg"))
        self.assertTrue(all(views["W626", v] for v in range(385, 427)))
        for letter in ("a", "b"):
            self.assertEqual({int(r["view"]) for r in read("w626_body_" + letter)}, set(range(386, 427)))
        self.assertEqual([(int(r["view"]), int(r["number"])) for r in read("w626_foliation")],
                         [(2 * n + 3, n) for n in range(191, 212)])
        for name, indexes in (("W551", [64, 140]), ("W458", [86, 87])):
            self.assertTrue(all(views[name, v] for v in indexes))

    def test_swapping_chapter_identities_preserves_the_pages(self):
        result, _ = counterexample()
        body = {c: r["view"] for r in read("w7022_body") for c in r["chapters"].split()
                if c.isdecimal()}
        with (HERE / "identity.csv").open(encoding="utf-8", newline="") as f:
            rows = [r for r in DictReader(f) if r["view"]]
        self.assertEqual(len(rows), 80)
        self.assertTrue(all(body[r["true_chapter"]] == body[r["false_assignment"]] == r["view"]
                            for r in rows))
        self.assertEqual(sum(r["true_chapter"] != r["false_assignment"] for r in rows), 68)
        self.assertEqual(result["original_score"], 51/52)
        self.assertEqual(result["altered_score"], result["original_score"])
        self.assertEqual(result["original_pairs"], result["altered_pairs"])
        self.assertEqual(result["possible_assignments"], 2**13 * 6**10 * 24**3)
        self.assertEqual(result["expected_correct_in_mutable_under_uniform_permutation"], 26)

    def test_negative_herbal_examples(self):
        a = read("w551")
        self.assertEqual({r["body_view"] for r in a}, {"140"})
        self.assertEqual(len(set(r["chapter"] for r in a)), len(a))
        self.assertEqual(comb(len(a), 2), 28)
        b = read("w458")
        self.assertEqual(sum(int(r["entries"]) for r in b), 77)
        self.assertEqual(sum(int(r["numeric_addresses"]) for r in b), 0)


if __name__ == "__main__":
    unittest.main()
