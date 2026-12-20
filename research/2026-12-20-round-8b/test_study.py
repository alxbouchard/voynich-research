"""Pre-flight and frozen stop rules, with constructed cases only."""
from decimal import Decimal as D
from pathlib import Path
import unittest
from unittest.mock import patch
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import study
import decide
import develop


def examples(labels=(160, 10, 10, 10)):
    answer = {}
    for arm, n in zip(study.METHODS, labels):
        rows = []
        for i in range(200):
            s = .12 if i < n else (-.1 if arm == "last" else .06)
            r = {k: (lo + hi)/2 for k, (lo, hi) in develop.LIMITS.items()}
            r.update(rep=i, prediction=i < n, zl=s, it=s, S=s, adequate=1)
            for k in ("a_multi", "b_multi", "lines", "same_hand",
                      "a_conc2", "a_conc3", "b_conc2", "b_conc3"):
                r[k] = 1
            rows.append(r)
        answer[arm] = rows
    return answer


class Prospective(unittest.TestCase):
    def test_threshold_from_old_predictions(self):
        self.assertEqual(study.threshold()["threshold"], 0.077346743295)
        self.assertEqual(study.dump(study.threshold()), (study.HERE / "threshold.json").read_bytes())

    def test_overlap_blocks_midpoint(self):
        for high in [D(".07"), D(".08")]:
            with self.assertRaises(ValueError):
                study.midpoint(high, D(".07"))

    def test_equality_is_not_a_hit(self):
        g = examples()
        g["formula"][10]["S"] = float(study.NEW)
        self.assertEqual(study.summary(g)["new"]["alerts"]["formula"], 10)

    def test_old_seeds_cannot_be_recycled(self):
        with self.assertRaises(ValueError):
            study.check_novel(study.old_plan())

    def test_boundaries(self):
        self.assertTrue(decide.decide(examples())["passed"])

    def test_each_failure_blocks_historical_access(self):
        for counts in [(159, 0, 0, 0), (200, 11, 0, 0), (200, 0, 11, 0), (200, 0, 0, 11)]:
            gate = decide.decide(examples(counts))
            with patch.object(decide, "read_raw", side_effect=AssertionError("data read")):
                verdict = decide.real_if_passed(gate, None, None)
                self.assertEqual(verdict, {"scored": False, "decision": "stop_calibration"})

    def test_realism_blocks_transfer(self):
        g = examples()
        for row in g["independent"]:
            row["types"] = 60
        self.assertFalse(decide.decide(g)["passed"])

    def test_audit_disagreement_blocks(self):
        with self.assertRaises(ValueError):
            study.compare_checks(decide.decide(examples()), {"passed": False})

    def test_single_method_compatibility(self):
        g = decide.decide(examples())["families"]
        v = decide.classify(g, float(study.NEW), dict(zl=.06, it=-.1, S=-.1, adequate=1),
                            {"q": dict(adequate=1, S=.03)})
        self.assertEqual(v["decision"], "undecided")

    def test_weak_support_blocks_preference(self):
        g = decide.decide(examples())["families"]
        hist = dict(zl=.12, it=.12, S=.12, adequate=1)
        omission = {"q": dict(adequate=0, S=.02)}
        self.assertEqual(decide.classify(g, float(study.NEW), hist, omission)["decision"], "undecided")
        omission["q"]["adequate"] = 1
        self.assertEqual(decide.classify(g, float(study.NEW), hist, omission)["decision"],
                         "favours_first_in_this_benchmark")


if __name__ == "__main__":
    unittest.main()
