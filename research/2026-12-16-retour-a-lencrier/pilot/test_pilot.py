"""Software fixtures only. These are rectangles and dummy bytes, never participant results."""
import copy
import csv
import itertools
import json
from pathlib import Path
import random
from tempfile import TemporaryDirectory
import unittest

from PIL import Image, ImageDraw

import optics
import pilot as p


def make_rows(order="ABCD"):
    return [[n+1, act, act, 12000*n+4300, 12000*n+9300, 0]
            for n, act in enumerate(order*4)]


def save_csv(path, rows):
    with path.open("w", newline="") as handle:
        csv.writer(handle, lineterminator="\n").writerows(rows)


def fake_page(slot, dest, keys, n=0, *, offset=0, dpi=600, broken=0, stale=False):
    """Generate a geometric fixture at a known position, with an inert movie placeholder."""
    sc = dpi//600
    im = Image.new("RGB", (380*sc, 66*16*sc), (245, 245, 245))
    im.putpixel((0, 0), (n+1, 0, 4))
    drawer = ImageDraw.Draw(im)
    boxes = [["kind", "index", "x0", "y0", "x1", "y1"]]
    events = make_rows()
    for i in range(16):
        top = i*66+4
        gesture = "ABCD"[(i+i//4+offset) % 4]
        events[i][1] = events[i][2] = gesture
        for word, x, shade in [("luna", 62, 90), ("nova", 205, 40 if gesture == "A" else 90)]:
            coords = [x, top, x+112, top+54]
            boxes.append([word, i+1]+[v*sc for v in coords])
            for dx in (10, 30, 55, 77):
                rect = [x+dx, top+8, x+dx+6, top+41]
                drawer.rectangle(tuple(t*sc for t in rect), fill=(shade,)*3)
    if slot.startswith("D"):
        for k in range(20):
            y = (k % 16)*66 + 4
            for tag, x in (("blank", 2 if k<16 else 325), ("ink", 64 if k<16 else 205)):
                boxes.append([tag, k+1, x*sc, y*sc, (x+48)*sc, (y+48)*sc])
            if k < broken:
                drawer.rectangle((6*sc, y*sc, 18*sc, (y+32)*sc), fill=(0, 0, 0))
    root = dest / slot
    scan = root.with_suffix(".scan")
    im.save(scan, format="PNG")
    film = keys/(slot+".movie")
    film.write_bytes(("dummy film "+slot).encode())
    log = keys/(slot+".log")
    if stale:
        for event in events:
            event[2] = "?"
    save_csv(log, [["line", "drawn", "seen", "luna_end_ms", "nova_start_ms", "dry"], *events])
    p.seal(slot, f"{n+20:012x}", dpi, scan, film, log, keys/(slot+".key.json"),
           dest/(slot+".receipt.json"))
    save_csv(root.with_suffix(".csv"), boxes)
    return boxes


class Thresholds(unittest.TestCase):
    def test_unique_ties_and_nonfinite(self):
        self.assertEqual(p.best([4, 3, 3, -1]), 0)
        self.assertIsNone(p.best([1, 1, 0, 0]))
        self.assertIsNone(p.best([2, 1, -1, None]))
        self.assertIsNone(p.best([None]*4))
        for invalid in (float("nan"), float("inf"), float("-inf"), 0.0, False, "7"):
            with self.assertRaises(ValueError):
                p.best([1, 2, 3, invalid])
        with self.assertRaises(ValueError):
            p.best([1, 2, 3])

    @staticmethod
    def example(vals):
        scores = [dict(dark=x, line=i+1, width=0, pre=None) for i, x in enumerate(vals*4)]
        return {"data": {"scores": scores}, "picks": p.picks(scores)}

    def test_ties_pairwise_and_dry(self):
        rows = make_rows()
        rows[2][-1] = 1
        for vals, outcomes in [([4, 2, 4, 3], (0, 4)), ([4, 4, 3, 3], (0, 0)),
                               ([4, 1, None, 2], (0, 0)), ([4, 3, 3, 2], (4, 4))]:
            got = p.assess(self.example(vals), rows)
            self.assertEqual((got["hits"], got["over_pause"]), outcomes)
            self.assertEqual(got["dry_lines"], 1)
            self.assertEqual(got["time"], 0)
            self.assertEqual(got["abstained_sets"], 4 if None in vals else 0)

    def test_all_orders_against_separate_count(self):
        # Independent reference enumerates all orders and all combinations of losses and ties.
        for perm in itertools.permutations("ABCD"):
            a, b = perm.index("A"), perm.index("B")
            events = make_rows("".join(perm))
            for vals in itertools.product([None, -1, 0, 1], repeat=4):
                got = p.assess(self.example(vals), events)
                target = 0 if None in vals else 4*all(vals[a] > v for j, v in enumerate(vals) if j != a)
                self.assertEqual(got["hits"], target)
                self.assertEqual(got["over_pause"], 0 if None in vals else 4*(vals[a] > vals[b]))

    def test_gate_individual_and_pair_limits(self):
        dev = {s: dict(ink=19, blank=19, hits=3) for s in p.SLOTS["dev"]}
        self.assertEqual(p.decision("dev", dev), "dev_pass")
        for k in ("ink", "blank", "hits"):
            failed = copy.deepcopy(dev)
            failed["D2"][k] -= 1
            self.assertEqual(p.decision("dev", failed), "stop_dev")
        held = {s: dict(hits=3, over_pause=4, time=0) for s in p.SLOTS["held"]}
        held["V6"].update(hits=0, over_pause=0)
        held["V5"]["over_pause"] = 3
        self.assertEqual(p.decision("held", held), "eligible_for_new_modern_test")
        held["V4"]["over_pause"] -= 1
        self.assertEqual(p.decision("held", held), "stop_held")
        held["V4"]["over_pause"] += 1
        held["V2"]["hits"] -= 1
        self.assertEqual(p.decision("held", held), "stop_held")
        held["V2"]["hits"] += 1
        for r in list(held.values())[:5]:
            r["time"] = 3
        self.assertEqual(p.decision("held", held), "timing_confounded")
        del held["V1"]
        with self.assertRaises(ValueError):
            p.decision("held", held)

    def test_fourth_action_diagnostic(self):
        self.assertTrue(p.first_three([3, 1, 0, None], 0))
        self.assertIsNone(p.first_three([1, 2, 3, 5], 3))
        self.assertFalse(p.first_three([0, 2, 2, 1], 2))
        self.assertFalse(p.first_three([0, 2, None, 1], 1))

    def test_time_order_and_allocation(self):
        rows = make_rows()
        for i in range(0, 16, 4):
            rows[i][4] += 1
        self.assertEqual(p.assess(self.example([3, 1, 2, 1]), rows)["time"], 4)
        for col, value in ((0, 8), (1, "B"), (2, "?"), (3, -1),
                           (4, 4300), (4, 16300), (5, 2)):
            bad = copy.deepcopy(rows)
            bad[0][col] = value
            with self.assertRaises(ValueError):
                p.validate(bad)
        rows[0][1:3] = ["B", "B"]
        with self.assertRaises(ValueError):
            p.validate(rows)
        with self.assertRaises(ValueError):
            p.validate(rows[1:])


class Workflow(unittest.TestCase):
    def setUp(self):
        self.t = TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.path = Path(self.t.name)
        self.dev, self.val, self.keys = [self.path/x for x in ("dev", "val", "keys")]
        for d in (self.dev, self.val, self.keys):
            d.mkdir()
        self.lock = self.path/"dev.lock"
        self.report = self.path/"dev.report"

    def dev_pass(self):
        fake_page("D1", self.dev, self.keys, broken=1)
        fake_page("D2", self.dev, self.keys, n=1, dpi=1200)
        signature = p.write_new(self.lock, p.predict("dev", self.dev))
        report = p.evaluate("dev", self.dev, self.lock, signature, self.keys)
        self.assertEqual(report["writers"]["D1"]["blank"], 19)
        self.assertEqual(report["status"], "dev_pass")
        return [self.report, p.write_new(self.report, report)]

    def test_no_keys_for_predictions(self):
        for n, slot in enumerate(p.SLOTS["dev"]):
            fake_page(slot, self.dev, self.keys, n)
        self.keys.rename(self.path/"withheld")
        predictions = p.predict("dev", self.dev)
        self.assertEqual(predictions["pages"]["D1"]["picks"], [1, 8, 11, 14])
        for field in ('"nonce"', '"events"', '"seen"', '"dry"', '"movie"'):
            self.assertNotIn(field, json.dumps(predictions))

    def test_held_and_traceability(self):
        dev = self.dev_pass()
        val_lock = self.path/"val.lock"
        with self.assertRaises(ValueError):
            p.predict("held", self.val)
        for i, slot in enumerate(p.SLOTS["held"]):
            fake_page(slot, self.val, self.keys, n=i+3, offset=i)
        with self.assertRaisesRegex(ValueError, "witness"):
            p.predict("held", self.val, [self.report, "0"*64])
        expected = p.predict("held", self.val, dev)
        signature = p.write_new(val_lock, expected)
        with self.assertRaises(FileExistsError):
            p.write_new(val_lock, expected)
        out = p.evaluate("held", self.val, val_lock, signature, self.keys, dev)
        self.assertEqual(out["totals"]["hits"], 24)
        self.assertEqual(out["totals"]["writers_ge3"]["time"], 0)
        self.assertEqual(out["totals"]["over_pause"], 24)
        self.assertEqual(out["totals"]["dip_on_fourth"], 6)
        self.assertEqual(out["totals"]["first_three_hits"], 18)
        self.assertEqual(out["totals"]["fourth_hits"], 6)
        self.assertEqual(out["status"], "eligible_for_new_modern_test")
        val_lock.write_bytes(val_lock.read_bytes()+b" ")
        with self.assertRaisesRegex(ValueError, "witness"):
            p.evaluate("held", self.val, val_lock, signature, self.keys, dev)
        key = self.keys/"V1.key.json"
        key.write_bytes(p.encoded({**p.read(key), "nonce": "e"*64}))
        val_lock.write_bytes(p.encoded(expected))
        with self.assertRaisesRegex(ValueError, "receipt"):
            p.evaluate("held", self.val, val_lock, signature, self.keys, dev)

    def test_failed_filter_does_not_open_keys(self):
        fake_page("D1", self.dev, self.keys, broken=2)
        fake_page("D2", self.dev, self.keys, n=1)
        locked = p.predict("dev", self.dev)
        self.assertFalse(p.passes_filter(locked["pages"]))
        signature = p.write_new(self.lock, locked)
        with self.assertRaisesRegex(ValueError, "filter"):
            p.evaluate("dev", self.dev, self.lock, signature, self.path/"absent")

    def test_wrong_pages_across_batches_or_rewrapped(self):
        proof = self.dev_pass()
        for i, slot in enumerate(p.SLOTS["held"]):
            fake_page(slot, self.val, self.keys, n=i)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            p.predict("held", self.val, proof)
        src = self.val/"V1.scan"
        dest = self.path/"rewrapped.tif"
        with Image.open(src) as im:
            im.save(dest, format="TIFF", compression="raw")
        self.assertNotEqual(p.file_hash(dest), p.file_hash(src))
        self.assertEqual(optics.pixels(src), optics.pixels(dest))
        a = p.read(self.val/"V1.receipt.json")
        b = p.read(self.val/"V2.receipt.json")
        for field in ("file", "session", "slot", "rgb", "commit"):
            with self.assertRaisesRegex(ValueError, "duplicate"):
                p.unique([a, dict(b, **{field: a[field]})])

    def test_closed_held_stage(self):
        proof = self.dev_pass()
        with self.assertRaises(FileNotFoundError):
            p.predict("held", self.val, proof)
        report = p.read(self.report)
        report["status"] = "stop_dev"
        fail = self.path/"stop"
        with self.assertRaisesRegex(ValueError, "closed"):
            p.predict("held", self.val, [fail, p.write_new(fail, report)])
        report["status"] = "dev_pass"
        report["method"] = "a"*64
        old = self.path/"stale"
        with self.assertRaisesRegex(ValueError, "closed"):
            p.predict("held", self.val, [old, p.write_new(old, report)])

    def test_disclosure_and_changed_boxes(self):
        for n, slot in enumerate(p.SLOTS["dev"]):
            fake_page(slot, self.dev, self.keys, n)
        signature = p.write_new(self.lock, p.predict("dev", self.dev))
        leaked = self.dev/"D1.key.json"
        leaked.write_bytes(b"dummy key")
        with self.assertRaisesRegex(ValueError, "disclosure"):
            p.predict("dev", self.dev)
        leaked.rename(self.path/"removed")
        coords = self.dev/"D1.csv"
        coords.write_bytes(coords.read_bytes().replace(b"luna,1,62,", b"luna,1,63,"))
        with self.assertRaisesRegex(ValueError, "reproducible"):
            p.evaluate("dev", self.dev, self.lock, signature, self.keys)

    def test_corrupt_or_missing_fields(self):
        with self.assertRaisesRegex(ValueError, "gesture"):
            fake_page("D1", self.dev, self.keys, stale=True)
        self.assertFalse((self.dev/"D1.receipt.json").exists())
        fake_page("D2", self.dev, self.keys, n=2)
        f = self.dev/"D2.scan"
        f.write_bytes(f.read_bytes()+b"x")
        with self.assertRaisesRegex(ValueError, "scan"):
            p.page(self.dev, "D2", True)
        with self.assertRaises(ValueError):
            p.seal("D2", "another-name", 600, f, self.keys/"D2.movie",
                   self.keys/"D2.log", self.keys/"q", self.dev/"r")
        with self.assertRaises(ValueError):
            p.seal("D2", "001122334455", 599, f, self.keys/"D2.movie",
                   self.keys/"D2.log", self.keys/"q", self.dev/"r")

    def test_image_names_boxes_and_order(self):
        rows = fake_page("D1", self.dev, self.keys)
        src, rect = self.dev/"D1.scan", self.dev/"D1.csv"
        expected = optics.measure(src, rect, 600, True)
        alt = self.dev/"renamed.scan"
        src.rename(alt)
        newrows = rows[1:]
        random.Random(913).shuffle(newrows)
        save_csv(rect, [rows[0], *newrows])
        self.assertEqual(expected, optics.measure(alt, rect, 600, True))
        for invalid in [rows[:-1], rows+[rows[-1]], [rows[0], rows[2], *rows[2:]],
                        [rows[0], ["luna", 1, 0, 0, 0, 0], *rows[2:]],
                        [rows[0], ["luna", 1, 205, 4, 317, 58], *rows[2:]]]:
            save_csv(rect, invalid)
            with self.assertRaises(ValueError):
                optics.measure(alt, rect, 600, True)
        with self.assertRaises(ValueError):
            optics.measure(alt, rect, 600, False)

    def test_clean_field_and_specks(self):
        plain = Image.new("RGB", (48, 48), (240,)*3)
        self.assertIsNone(optics.features(plain, 600))
        plain.putpixel((10, 10), (0,)*3)
        self.assertIsNone(optics.features(plain, 600))
        ImageDraw.Draw(plain).rectangle([20, 3, 26, 35], fill=(120,)*3)
        self.assertEqual(optics.features(plain, 600)[0], 500000)
        ImageDraw.Draw(plain).rectangle([20, 3, 26, 35], fill=(219,)*3)
        self.assertIsNone(optics.features(plain, 600))

    def test_reproduce_templates(self):
        out = self.path/"blank"
        p.blank_forms(out)
        for f in out.iterdir():
            self.assertEqual(f.read_bytes(), (Path(__file__).parent/"blank"/f.name).read_bytes())
        with self.assertRaises(FileExistsError):
            p.blank_forms(out)


if __name__ == "__main__":
    unittest.main()
