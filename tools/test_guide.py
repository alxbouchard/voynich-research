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
    from .catalogue import ROOT, data, public_url, rows
else:
    import guide
    import recover
    import verify_sources
    from catalogue import ROOT, data, public_url, rows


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

    def test_round7_record_and_frozen_inputs(self):
        row = guide.by_id("R7")
        self.assertEqual(row["report"], "research/2026-12-20-round-7/README.md")
        self.assertIn("R7", {r["id"] for r in guide.search("round 7")})
        self.assertFalse(row["unresolved_programs"])
        self.assertEqual(hashlib.sha256((ROOT / row["report"]).read_bytes()).hexdigest(),
                         row["report_sha256"])
        directory = ROOT / row["folder"]
        self.assertIn(row["folder"] + "/PROTOCOL.md", row["documents"])
        pin = data(row["folder"] + "/sources.json")["research.json"]
        self.assertIn("816e49d80f5451d258511b551060feb070ea9d41", pin[0])
        self.assertEqual(pin[1], "41646a2c342a9917ac32d9194ee6e371b0926f8cb47911871c31c222d420f8ed")
        self.assertEqual(hashlib.sha256((directory / "PROTOCOL.md").read_bytes()).hexdigest(),
                         "01e6af6ae03aa99fe8e55b754efaefdb749e309fdc10f5c4970018fbb369abeb")

    def test_round8_stop_and_sealed_records(self):
        row = guide.by_id("R8")
        self.assertEqual(row["report"], "research/2026-12-20-round-8/README.md")
        self.assertIn("R8", {r["id"] for r in guide.search("round 8")})
        self.assertFalse(row["unresolved_programs"])
        self.assertIn(row["folder"] + "/PROTOCOL.md", row["documents"])
        directory = ROOT / row["folder"]
        for rel, expected in [
                ("README.md", row["report_sha256"]),
                ("PROTOCOL.md", "4f398d7fd2beb016e39e4c8ef2b5f78c2f4f61bceba54a3a2b07009023412056"),
                ("blind/plan-ouvert.json", "b6e9f34907bb538af504e6da6493304c90e25fc4af333b9d46cd756ddcc81157"),
                ("blind/predictions.jsonl", "016d41d2a6c27310e788cabaaab2a2a28d9180f6f05a8c4062878476f2d670cf"),
                ("development/threshold.json", "ff65b533c16588047dee511051a59b8d9febebb8e98541f042cdf5db85b8c33e")]:
            self.assertEqual(hashlib.sha256((directory / rel).read_bytes()).hexdigest(), expected)
        report = data(row["folder"] + "/results/controls.json")
        self.assertFalse(report["passed"])
        self.assertEqual([report["families"][key]["positive"]
                          for key in ("first", "independent", "formula", "last")], [200, 15, 14, 0])
        self.assertEqual(data(row["folder"] + "/results/verdict.json"),
                         {"decision": "stop_calibration", "scored": False})
        package = ROOT / "sources/Voynich-Round-8-2026-12-20.zip"
        self.assertEqual(hashlib.sha256(package.read_bytes()).hexdigest(),
                         "789c9352b1ed8f1c4e1bc4c9a54f5e0b433714abae0c74556bc9ee5336d2442a")

    def test_round11_ascii_restart_and_limits(self):
        row = guide.by_id("R11")
        self.assertIn("R11", {r["id"] for r in guide.search("round 11")})
        folder = row["folder"]
        self.assertEqual(folder, "research/2026-12-20-round-11")
        self.assertFalse(row["unresolved_programs"])
        self.assertIn(folder + "/PROTOCOL.md", row["documents"])
        self.assertEqual(data(folder + "/results/observed/decision.json"),
                         {"Y": True, "Q": True, "location": True})
        inventory = data(folder + "/results/observed/inventory.json")
        loc = data(folder + "/results/observed/location.json")
        mix = data(folder + "/results/three/diagnostic.json")
        short = data(folder + "/results/short/observed.json")
        self.assertTrue(short["both"])
        for ed, count, hits, baseline, passed in (("ZL", 599, 134, 43, 1),
                                                   ("IT", 621, 139, 42, 0)):
            inv = inventory[ed]
            self.assertEqual(inv["continued_D"] - inv["continued_D_unknown_initial"], count)
            self.assertEqual((inv["continued_D_bare"], inv["opening_D_bare"]), (0, 2))
            self.assertEqual(loc[ed]["primary"]["D"]["hits"], hits)
            paired = loc[ed]["sensitivity"]["same_candidates"]
            self.assertEqual((paired["lines"], paired["D"]["hits"], paired["L"]["hits"]),
                             (104, 40, baseline))
            self.assertEqual(mix[ed]["base"]["score"]["decision"], passed)
            self.assertEqual(short[ed]["primary"]["positive"], 5)
        manifest = ROOT / folder / "MANIFEST.sha256"
        self.assertEqual(hashlib.sha256(manifest.read_bytes()).hexdigest(),
                         "a7936a1c8bb74dbac0b5116dd23d2d044a287b83eb9ba7050ab4e31657c5c96a")
        for line in manifest.read_text().splitlines():
            value, rel = line.split(maxsplit=1)
            self.assertEqual(hashlib.sha256((ROOT / folder / rel).read_bytes()).hexdigest(), value)
        package = ROOT / "sources/Voynich-Round-11-2026-12-20.zip"
        self.assertEqual(hashlib.sha256(package.read_bytes()).hexdigest(),
                         "6ef33dbf2f0818da931e62f9f4b683f94f4d79628501ce719b531b467c69995f")

    def test_round8b_disjoint_sets_and_decision(self):
        row = guide.by_id("R8B")
        self.assertIn("R8B", {r["id"] for r in guide.search("round 8 bis")})
        self.assertFalse(row["unresolved_programs"])
        self.assertEqual(row["folder"], "research/2026-12-20-round-8b")
        original = guide.by_id("R8")["folder"]
        folder = row["folder"]
        self.assertNotEqual(data(folder + "/threshold.json")["threshold"],
                            data(original + "/development/threshold.json")["threshold"])
        old = data(original + "/blind/plan-ouvert.json")
        new = data(folder + "/blind/plan-ouvert.json")
        self.assertTrue(set(old["seeds"]).isdisjoint(new["seeds"]))
        self.assertEqual(len(set(new["seeds"])), 200)
        self.assertTrue(data(folder + "/results/controls.json")["passed"])
        result = data(folder + "/results/verdict.json")
        self.assertTrue(result["scored"])
        self.assertEqual(result["decision"], "reject_this_setting")
        self.assertEqual((result["full"]["pairs"], result["full"]["types"]), (43, 33))
        for rel, h in [
                ("README.md", row["report_sha256"]),
                ("PROTOCOL.md", "9ad96b6cea41df26e8d8e8bf0e1482f5c2ddeadc799ad291802389ccfa59566b"),
                ("threshold.json", "e4a7caef35712b5da95b1f378e5a69ec99a0ef7d018c351b01879f6a2cb494c4"),
                ("blind/plan-ouvert.json", "8c7cc2e784632eb7ec1ab0497523d4f65ac9ee2a43667930ec5aba192ce37c73"),
                ("blind/predictions.jsonl", "4017be3419dc6610e97e7517e86c57ce6b652d4057bc158bd2bafb59c39964a5")]:
            self.assertEqual(hashlib.sha256((ROOT / folder / rel).read_bytes()).hexdigest(), h)
        self.assertEqual(hashlib.sha256((ROOT / "sources/Voynich-Round-8b-2026-12-20.zip").read_bytes()).hexdigest(),
                         "b119ea30dfc99362b1d874e8c9e6b4fad1bfd97209e9e3cf44db1bf29e21724b")

    def test_bindings_are_lookups_only(self):
        self.assertIn("S150", {e["id"] for e in guide.search("ordre des pages")})
        item = guide.opening("f78v-f81r")
        self.assertEqual((item["line"], item["orders_per_model"]), (38, 120))
        self.assertEqual([p["original"]["oid"] for p in item["pages"]], ["1006215", "1006220"])
        self.assertEqual([item["row"][k] for k in ("now", "table14", "table15", "n_sequence", "n_nested")],
                         ["0", "1", "1", "120", "24"])
        self.assertEqual(guide.opening("82v–78r")["row"]["table15"], "0")
        self.assertEqual(guide.opening("83v-77r")["row"]["table15"], "1")
        self.assertEqual(guide.opening("79v-80r")["row"]["now"], "1")
        self.assertEqual(guide.opening("75v-75r")["row"]["relation"], "same-leaf")
        for invalid in ("74v-76r", "../78v-81r", "78r-81v", "79v-85r"):
            with self.assertRaises(ValueError):
                guide.opening(invalid)

    def test_research_scripts(self):
        self.assertEqual(guide.by_id("S1")["unresolved_programs"], [])
        self.assertEqual(guide.by_id("S7")["unresolved_programs"], ["check_circle.py", "render_sheet.py"])
        self.assertIn("blob/main/", guide.by_id("S146")["report_url"])
        sources = guide.sources("S132")
        upstream = [r for r in sources["commands"] if r["lookup"] == "upstream"]
        self.assertEqual(len(upstream), 5)
        self.assertTrue(all(r["program"].startswith("scripts/") for r in upstream))
        self.assertTrue(all(r["lookup"] == "in_tree" for r in guide.sources("S82")["commands"]))
        self.assertTrue(any(r["path"].endswith("atlas_regions.json") for r in guide.sources("P26")["recovery"]))

    def test_structured_sources(self):
        self.assertTrue(any(r["cited_in"].endswith("ou-m8-audit.json")
                            for r in guide.sources("S1")["references"]))
        for phase in ("P38", "P40"):
            rows_for_phase = guide.sources(phase)["references"]
            self.assertTrue(any(r["domain"] == "pure.mpg.de" and r["first"].startswith("R")
                                for r in rows_for_phase))
        for url in ["https://user@example.com/a", "https://127.0.0.1/a", "http://host.internal/",
                    "https://drive.google.com/file/d/123", "https://example.com/a?access_token=b",
                    "https://example.com/a?%6Bey=1", "file:///hello", "https://host.local/a"]:
            self.assertIsNone(public_url(url))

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
    def test_exposed_controls_are_not_new_answers(self):
        selected = recover.selected([], False, available=True)
        for case in ("c012", "c013", "c017", "c035"):
            folder = f"voynich_phase29/sources/regressions/{case}/"
            files = {folder + f"{kind}_{part}.txt" for kind in ("plain", "cipher")
                     for part in ("fit", "transfer")}
            self.assertTrue(files.issubset(selected))
            for p in files:
                self.assertEqual(hashlib.sha256((ROOT / p).read_bytes()).hexdigest(),
                                 selected[p]["sha256"])
            # Only an exact recovery can remove the four omissions in a future revision.
            truth = next(r for r in rows("recovery") if r["path"] == folder + "truth.json")
            if recover.routed(truth):
                self.assertEqual(selected[truth["path"]]["sha256"], truth["sha256"])

    def test_handoff_exports(self):
        ledger = rows("recovery")
        eligible = [r for r in ledger if recover.routed(r)]
        unavailable = [r for r in ledger if r["sha256"] and not recover.routed(r)]
        # Permit exact additional recoveries without weakening the prior coverage floor.
        self.assertGreaterEqual(len(eligible), 363)
        self.assertEqual(len(eligible) + len(unavailable), 583)
        refs = recover.selected([], False, available=True)
        self.assertEqual({p: r["sha256"] for p, r in refs.items()},
                         {r["path"]: r["sha256"] for r in eligible})
        self.assertGreaterEqual(len(refs), 353)
        self.assertGreaterEqual(len({r["sha256"] for r in refs.values()}), 305)
        plan = list(recover.source_plan(refs))
        self.assertFalse(any(kind == "unavailable" for _, kind, *_ in plan))
        for path, kind, where, member, item in plan:
            if where.startswith("Voynich_planches_"):
                self.assertEqual(member, path)
        self.assertIn("caspari-faccini.pdf", {job[2] for job in plan})
        self.assertEqual(len(recover.selected([], False, ivtff=True, available=True)), len(refs) + 8)
        self.assertEqual(len(recover.replay_sources()), 3)

    def test_machine_plan(self):
        with patch.object(recover, "fetch", side_effect=AssertionError("no network")):
            plan = recover.manifest(recover.selected([], False, True, True))
            gaps = sum(len(r["references"].split(" | ")) for r in rows("missing"))
            self.assertEqual(plan["ledger"], {"path": "sources/recovery.csv", "file_references": 583,
                                              "selected_references": 583 - gaps, "directory_references": 5,
                                              "without_route": gaps})
            self.assertEqual(plan["missing"], "sources/missing.csv")
            self.assertEqual(len(plan["outputs"]), len(recover.selected([], False, available=True)) + 8)
            self.assertEqual(plan["input_bytes"], sum(s["bytes"] for s in plan["sources"]))
            self.assertEqual({i["acquisition"] for i in plan["sources"]}, {"supply_locally", "opt_in_https"})
            self.assertEqual(len({s["name"] for s in plan["sources"]}), len(plan["sources"]))
            self.assertTrue(all(i["url"].startswith("https://") for i in plan["sources"]))
            unavailable = recover.manifest(self.unavailable_fixture())
            self.assertEqual(unavailable["outputs"][0]["kind"], "unavailable")
            self.assertEqual(unavailable["sources"], [])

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

    @staticmethod
    def unavailable_fixture():
        # Keep testing refusal to guess when any specific file is eventually found.
        return {"absent.txt": dict(sha256="0" * 64, location="", supplement_url="",
                                   zip_declared="", external_url="")}

    def test_no_substitute_or_partial_guess(self):
        for name in ("../README.md", "/tmp/private", "madeup"):
            with self.assertRaises(ValueError):
                recover.selected([name], False)
        refs = self.unavailable_fixture()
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
        self.assertEqual(len(catalog.members), 11)
        self.assertEqual(sum(map(len, catalog.members.values())), 462)
        for r in rows("ivtff"):
            self.assertIn("ivtff/" + r["name"], catalog.by_hash[(int(r["bytes"]), r["sha256"])])


if __name__ == "__main__":
    unittest.main()
