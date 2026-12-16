"""Offline regressions on published evidence and deliberately invalid requests."""
import hashlib
import io
import json
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import guide, recover, verify_sources
    from .catalogue import ROOT, data, rows
else:
    import guide
    import recover
    import verify_sources
    from catalogue import ROOT, data, rows


class Navigation(unittest.TestCase):
    def test_different_series_and_shared_reports(self):
        self.assertNotEqual(guide.by_id("p1")["report"], guide.by_id("S1")["report"])
        self.assertIn("64", guide.by_id("P26")["observation"])
        self.assertIn("2", guide.by_id("P22")["links"]["Code"])
        self.assertIn(guide.by_id("P51-extension")["report"], guide.by_id("p51")["supplements"])
        self.assertEqual(len({guide.by_id("S" + str(n))["report"] for n in (158, 159, 160)}), 1)
        self.assertIn(guide.by_id("S161-model-followup")["report"], guide.by_id("s161")["supplements"])
        with self.assertRaises(ValueError):
            guide.by_id("P99999")

    def test_source_filter(self):
        result = guide.sources("s146")
        self.assertTrue(any(d["path"].endswith("/PROTOCOLE.md") for d in result["documents"]))
        self.assertTrue(any(c["domain"] == "collections.library.yale.edu" for c in result["citations"]))
        by_domain = guide.sources("voynich.nu")
        self.assertTrue(by_domain["citations"])
        self.assertTrue(all("voynich.nu" in (c["url"] + c["cited_in"]).lower()
                            for c in by_domain["citations"]))
        with self.assertRaises(ValueError):
            guide.sources("S1460")

    def test_search_and_cli(self):
        self.assertEqual(guide.search("LEGENDE"), guide.search("légende"))
        self.assertIn("P14", [r["id"] for r in guide.search("legende")])
        with self.assertRaises(ValueError):
            guide.search("  ")
        with redirect_stdout(io.StringIO()) as stream:
            guide.main(["study", "146", "--json"])
        self.assertEqual(json.loads(stream.getvalue()), guide.by_id("S146"))

    def test_locus_and_nearby_disagreement(self):
        result = guide.folio("F82V.44")
        self.assertEqual([r["oid"] for r in result["yale"]], ["1006223"])
        for edition, line in (("ZL", 4912), ("IT", 3265)):
            self.assertEqual(result["transcriptions"][edition]["readings"],
                             [{"line": line, "raw": "<f82v.44,~Ln>     okol"}])
        self.assertEqual(result["regions"][0]["row"], "9")
        self.assertIn("non-blind", result["regions"][0]["audit"]["status"])
        self.assertEqual([r["readings"][0]["raw"].split()[-1]
                          for r in guide.folio("f82v.45")["transcriptions"].values()],
                         ["okoldy", "otoldy"])

    def test_foldout_and_bad_localizations(self):
        views = guide.folio("f70v1.16")["yale"]
        self.assertEqual({v["oid"]: v["association"] for v in views},
                         {"1006200": "label_candidate", "1006201": "page_in_audit"})
        for query in ("f70v1.16", "f71r.13", "f71r.17"):
            boxes = guide.folio(query)["regions"]
            self.assertEqual([r["use"] for r in boxes],
                             ["wrong_region_do_not_read", "exploratory_after_comparison"])
            self.assertFalse(boxes[0]["iiif_preview"])
        for query in ("f70v.16", "f70v3", "f999r", "f82v.440", "f82v/.."):
            with self.subTest(query=query), self.assertRaises(ValueError):
                guide.folio(query)

    def test_absent_reading_stays_empty(self):
        self.assertFalse(guide.folio("f116v")["transcriptions"]["IT"]["readings"])
        self.assertEqual(guide.folio("fros")["yale"][0]["oid"], "1006231")
        self.assertIn("f116v.margin", [r["label"] for r in guide.folio("f116v.margin")["regions"]])

    def test_corrupt_edition(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "CD2a-n.txt").write_bytes(b"wrong release")
            with self.assertRaisesRegex(ValueError, "edition"):
                guide.folio("f2r", d)


class Acquisition(unittest.TestCase):
    def test_omitted_ledger(self):
        entries = data("artifacts/omitted_binary_assets.json")
        wanted = [e for e in entries if not e["path"].endswith(".log")]
        self.assertEqual((len(entries), len(wanted)), (148, 133))
        refs = recover.selected([], True)
        self.assertEqual(set(refs), {r["path"] for r in wanted})
        self.assertEqual((len(refs), len({r["sha256"] for r in refs.values()})), (128, 119))
        plan = list(recover.source_plan(refs))
        self.assertNotIn("unavailable", [row[1] for row in plan])
        self.assertEqual(len({i[2] for i in plan if i[1] in ("archive", "supplement")}), 6)

    def test_ivtff_plan_and_network_opt_in(self):
        refs = recover.selected([], False, True)
        self.assertEqual(Counter(r[1] for r in recover.source_plan(refs)), {"external": 6, "file": 2})
        with patch.object(recover, "fetch", side_effect=AssertionError("unexpected download")):
            with redirect_stdout(io.StringIO()) as out:
                recover.recover(refs, None, False, None)
                with self.assertRaisesRegex(ValueError, "Missing local"):
                    recover.recover(refs, ROOT, False, None)
            self.assertIn("Plan only", out.getvalue())
        for url in ("file:///example", "https://www.voynich.nu.invalid/file",
                    "https://voynich.nu/path?x=1", "http://voynich.nu/path"):
            with self.assertRaisesRegex(ValueError, "Unexpected public source"):
                recover.fetch({"url": url})

    def test_no_substitute_or_partial_guess(self):
        for name in ("../README.md", "/tmp/private", "madeup"):
            with self.assertRaises(ValueError):
                recover.selected([name], False)
        refs = recover.selected(["voynich_phase26/data/atlas_regions.json"], False)
        with self.assertRaisesRegex(ValueError, "No verified"):
            recover.recover(refs, None, False, None)

    def test_valid_export_and_exclusive_paths(self):
        paths = ["voynich_phase29/sources/manzoni.txt", "voynich_phase27/sources/source_inputs.json",
                 "voynich_phase38/results/PROPOSED_WORDS.json"]
        refs = recover.selected(paths, False)
        self.assertEqual({r[1] for r in recover.source_plan(refs)}, {"copy", "gzip", "packed"})
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            out = Path(tmp) / "new"
            recover.recover(refs, None, False, out)
            with self.assertRaises(FileExistsError):
                recover.recover(refs, None, False, out)
            for path, ref in refs.items():
                self.assertEqual(hashlib.sha256((out / path).read_bytes()).hexdigest(), ref["sha256"])
            with self.assertRaisesRegex(ValueError, "outside"):
                recover.recover(refs, None, False, ROOT / "never-create")
            refs[paths[0]]["sha256"] = "0" * 64
            with self.assertRaises(ValueError):
                recover.recover(refs, None, False, Path(tmp) / "bad")
            self.assertFalse((Path(tmp) / "bad" / paths[0]).exists())

    def test_complete_zip_references_and_editions(self):
        catalog = verify_sources.Catalog(ROOT)
        self.assertEqual(len(catalog.members), 9)
        self.assertEqual(sum(map(len, catalog.members.values())), 391)
        for r in rows("ivtff"):
            self.assertIn("ivtff/" + r["name"], catalog.by_hash[(int(r["bytes"]), r["sha256"])])


if __name__ == "__main__":
    unittest.main()
