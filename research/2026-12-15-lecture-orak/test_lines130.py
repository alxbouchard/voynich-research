"""Linguistically blind regression tests for lines130.py.

The optional integration tests require LINES130_PDF_DIR to name a directory
containing the three source PDFs. No line of source prose is written.
"""
import json
import os
from pathlib import Path
import unittest
import unicodedata

import lines130 as corpus


class NormalizationTests(unittest.TestCase):
    def test_contrasts(self):
        distinct = ("a", "ā", "e", "ė", "ē", "k", "ḳ", "ķ", "ı", "i", "ī", "į")
        for c in distinct:
            self.assertEqual(corpus.normalize_word(c), c)
        self.assertEqual(corpus.normalize_word("AĀEĖĒKḲĶIİĪĮ!"), "".join(distinct))

    def test_decomposed_forms_and_joins(self):
        self.assertEqual(corpus.normalize_word("A\u0304K\u0323"), "āḳ")
        self.assertEqual(corpus.normalize_word("I\u0307K\u0327"), "iķ")
        self.assertEqual(corpus.normalize_word("Ġa-Ḥa’İ."), "ġa-ḥa'i")
        self.assertEqual(corpus.normalize_word("'Āʿİ"), "'āʿi")
        self.assertEqual(corpus.normalize_word("ǾaʾI"), "ǿaʾı")

    def test_refuse_ambiguous_tokens(self):
        for t in ("", ".", "-a", "a-", "a’", "a--b", "a''b", "a b", "a3",
                  "a(b)", "a...b", "a<b>", "a…", "a,b", "a–b", "a“b"):
            with self.subTest(sample=t), self.assertRaises(ValueError):
                corpus.normalize_word(t)
        with self.assertRaises(ValueError):
            corpus._words("A ā b3 c")
        with self.assertRaises(ValueError):
            corpus._words(" .  ,  ")

    def test_marked_split_vetoes_both_sides_across_faces(self):
        rows = [corpus._Raw("9b", 14, 10, 10, 10, "a"),
                corpus._Raw("9b", 15, 10, 10, 11, "a-"),
                corpus._Raw("10a", 1, 11, 11, 11, "b"),
                corpus._Raw("10a", 2, 11, 11, 11, "a-b"),
                corpus._Raw("10a", 3, 11, 11, 11, "b"),
                corpus._Raw("10a", 4, 11, 11, 11, "-b")]
        self.assertEqual(corpus._cut_rows(rows), {1, 2, 4, 5})

    def test_face_order(self):
        self.assertEqual(corpus._faces("9b", "11a"), ["9b", "10a", "10b", "11a"])
        self.assertEqual(corpus._coordinates("10a:2-3 10b:5"),
                         {("10a", 2), ("10a", 3), ("10b", 5)})

    def test_printed_footer_guard(self):
        src = corpus._SOURCES[0]
        self.assertEqual(corpus._body(src, 95, "(3) a\n45\nX\n81\n"), ("(3) a\n", [45]))
        with self.assertRaises(ValueError):
            corpus._body(src, 95, "(3) a\n45\nX\n83\n")


@unittest.skipUnless(os.environ.get("LINES130_PDF_DIR"), "Set LINES130_PDF_DIR for PDFs")
class PDFTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = Path(os.environ["LINES130_PDF_DIR"])
        cls.rows = list(corpus.iter_lines(directory))
        cls.by_key = {(r.author, r.face, r.line): r for r in cls.rows}
        cls.sources = corpus.audit(directory)["sources"]

    def test_audit_matches_pinned_manifest(self):
        manifest = Path(__file__).parent / "resultats" / "audit130.json"
        expected = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(self.sources, expected["sources"])

    def test_denominators_and_coordinates(self):
        self.assertEqual(len(self.rows), len(self.by_key))
        expected = {"okun": (405, 6069, 325, 3840, 78, 483),
                    "tosun": (60, 898, 37, 278, 3, 50),
                    "simsek": (60, 899, 54, 429, 8, 9)}
        for author, values in expected.items():
            meta = self.sources[author]
            group = [r for r in self.rows if r.author == author]
            with self.subTest(author=author):
                self.assertEqual((meta["faces_seen"], meta["numbered_lines_seen"],
                                  len({r.face for r in group}), len(group),
                                  sum(r.pdf_page != r.pdf_end for r in group),
                                  sum(r.face_has_image for r in group)), values)
                self.assertEqual(meta["numbered_lines_seen"], len(group)
                                 + sum(meta["exclusions_first_reason"].values()))
                reported = [(f, n) for f, ns in meta["retained_line_numbers_by_face"].items()
                            for n in ns]
                self.assertEqual(reported, [(r.face, r.line) for r in group])

    def test_exclusions_and_provenance(self):
        excluded = {}
        for author, meta in self.sources.items():
            excluded[author] = set().union(
                *(corpus._coordinates(mask[author]) for mask in
                  (corpus._VERSE, corpus._QUOTED, corpus._LISTS, corpus._UNSURE)))
        self.assertEqual({r.witness for r in self.rows}, {"medical", "history"})
        for r in self.rows:
            key = r.author, r.face, r.line
            meta = self.sources[r.author]
            lo, hi = meta["pdf_pages_inclusive"]
            self.assertTrue(lo <= r.pdf_page <= r.pdf_end <= hi, key)
            self.assertEqual(r.witness, "medical" if r.author == "okun" else "history", key)
            self.assertTrue(set(meta["pdf_pages_with_rasters"]).isdisjoint(
                range(r.pdf_page, r.pdf_end + 1)), key)
            self.assertTrue(1 <= r.line <= 15, key)
            self.assertNotIn(r.face, meta["irregular_faces_observed"], key)
            self.assertNotIn((r.face, r.line), excluded[r.author], key)
            self.assertTrue(bool(r.words), key)
            self.assertTrue(all(unicodedata.is_normalized("NFC", w)
                                and corpus.normalize_word(w) == w for w in r.words), key)

    def test_visual_sample_of_retained_lines(self):
        # PDF range, number of whitespace tokens and other-page raster flag.
        # No transcription is stored in the fixtures.
        examples = {("okun", "6b", 8): (95, 96, 9, False),
                    ("okun", "9a", 8): (98, 98, 10, False),
                    ("tosun", "141a", 6): (102, 103, 8, False),
                    ("tosun", "141a", 11): (103, 103, 9, False),
                    ("simsek", "242b", 12): (97, 98, 11, False),
                    ("simsek", "242b", 13): (98, 98, 10, False)}
        for key, values in examples.items():
            r = self.by_key[key]
            self.assertEqual((r.pdf_page, r.pdf_end, len(r.words), r.face_has_image),
                             values, key)

    def test_rejected_examples(self):
        keys = [
            ("okun", "9a", 6), ("okun", "9a", 7),        # manuscript split
            ("okun", "73a", 13), ("okun", "93b", 12),    # numbering
            ("okun", "11b", 7), ("okun", "53a", 10),     # verse, inventory
            ("okun", "2a", 15), ("okun", "3b", 1),       # enters/leaves raster page
            ("okun", "67b", 6),                          # next marker on raster page
            ("tosun", "130b", 5), ("tosun", "143a", 14),
            ("tosun", "151a", 14),                       # verse on image-free page
            ("tosun", "126a", 6),                        # inside quotation mask
            ("simsek", "241b", 3), ("simsek", "261a", 5),
            ("simsek", "242b", 14), ("simsek", "271a", 15),
        ]
        for key in keys:
            self.assertNotIn(key, self.by_key.keys())


if __name__ == "__main__":
    unittest.main()
