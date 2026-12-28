"""MS.626. Unit, inventory, control of exact values and sensitivity to T038."""
import json
import unittest

from readings import HERE, Item
from score import score_series
from simples import addresses, attribution, combine, evaluate


def reduced():
    """Leave T038 in place, remove its contextual match. No new matching."""
    data, _ = combine()
    out = {}
    for expand in (False, True):
        for side in (False, True):
            name = ("side" if side else "leaf") + ("_expanded" if expand else "_numeric")
            marks = addresses((r["field"] for r in data), expand=expand, side=side)
            items = []
            for r, m in zip(data, marks):
                target = None if r["entry"] == "T038" else r["text"]
                if target and not side:
                    target = target[:-1]
                items.append(Item(r["entry"], m or "", "", target))
            result, _ = score_series(items)
            result["correct_value"] = sum(x.target == x.raw for x in items if x.target)
            out[name] = result
    return out


class HerbalControl(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.files = evaluate()

    def test_gap_breaks_inheritance(self):
        v = ["idem", "195", "idemv", "idem", "-", "idemv", "204v", "idem"]
        self.assertEqual(list(addresses(v, expand=True, side=True)),
                         [None, "195r", "195v", "195v", None, None, "204v", "204v"])
        self.assertEqual(list(addresses(v, expand=False, side=False)),
                         [None, "195", None, None, None, None, "204", None])
        with self.assertRaises(ValueError):
            list(addresses(["195?"], expand=True, side=True))

    def test_inventory(self):
        j = self.data["inventory"]
        self.assertEqual(j["unassigned"], ["T007", "T030", "T037"])
        self.assertEqual(j["shared_starts"], [])
        self.assertEqual(j["body"], {"image": 41, "text": 43, "none": 8})
        self.assertEqual(j["image_link"], {"preceding": 38, "multiple": 1, "none": 4})
        self.assertEqual([j[k] for k in ("explicit", "repeated", "blank")], [23, 16, 1])
        self.assertEqual(j["face_separations"], ["T006", "T017", "T033", "T040"])

    def test_two_same_boundaries_cannot_make_two_votes(self):
        rows = [dict(entry="a", image="12v", text="13r", m="13"),
                dict(entry="b", image="12v", text="13r", m="12")]
        x = attribution(rows, "m")
        self.assertEqual((x["n"], x["counts"]), (1, {"unresolved": 1}))
        self.assertEqual(attribution(rows * 7, "m")["decision"], "insufficient")

    def test_leaf_crossings(self):
        for r in self.data["attribution"].values():
            self.assertEqual(r["counts"], {"text": 2})
            self.assertEqual(r["decision"], "insufficient")
            self.assertEqual([g["boundary"] for g in r["groups"]], ["202/203", "210/211"])

    def test_four_readings(self):
        for name, result in self.data["versions"].items():
            expanded, face = name.endswith("expanded"), name.startswith("side")
            self.assertEqual(result["known"], 37)
            self.assertEqual(result["simple"], 39 if expanded else 23)
            self.assertEqual(result["exact"]["wrong"], ["T016", "T036"] if face else [])
            self.assertEqual(result["pairs"]["matched"], (8 if face else 25) if expanded else (0 if face else 4))
            self.assertEqual(result["pairs"]["same"], 10 if face else 25)
            self.assertEqual(result["decision"], "pass" if expanded else "insufficient")
            self.assertEqual(result["score"], 1 if expanded else (1/16 if face else 1/11))
        self.assertEqual(self.data["versions"]["side_expanded"]["errors"],
                         [["T036", "T038", "split"], ["T036", "T039", "split"]])

    def test_sensitivity(self):
        reduced_data = reduced()
        self.assertEqual(reduced_data,
                         json.loads((HERE / "simples_without_T038.json").read_text(encoding="utf-8")))
        self.assertEqual(reduced_data["side_expanded"]["adjacent"]["same_runs"], [5, 5])
        self.assertEqual(reduced_data["side_expanded"]["decision"], "insufficient")
        self.assertEqual(reduced_data["leaf_expanded"]["correct_value"], 36)
        self.assertEqual(reduced_data["leaf_expanded"]["decision"], "pass")


if __name__ == "__main__":
    unittest.main()
