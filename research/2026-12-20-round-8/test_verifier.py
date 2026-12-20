"""Vérifications sur exemples fictifs dont les résultats se calculent à la main."""

from copy import deepcopy
import unittest

from verifier import measure


def row(sheet, words, line="one", hand="h"):
    return [sheet, hand, line, [None if w == "_" else w for w in words.split()]]


def book(*lines):
    return [list(lines), deepcopy(list(lines))]


EMPTY = dict(pairs=0, types=0, lines=0, sheets=0, scores=[None, None])


class TestVerifier(unittest.TestCase):
    def test_signs_and_offsets(self):
        first = [row("a", "qokchiiieee p q r x"), row("b", "okchiiit p q r y")]
        second = [row("b", "_ _ ka p q r shab"), row("a", "_ qoka p q r shaa")]
        before = deepcopy([first, second])
        result = measure([first, second])
        self.assertEqual(result, dict(pairs=1, types=1, lines=2, sheets=2,
                                      scores=[3/4, -2/3]))
        self.assertEqual(measure([second, first])["scores"], [-2/3, 3/4])
        self.assertEqual([first, second], before)

    def test_normalization_and_prefix(self):
        for x, y, expected in (
            ("qoka", "oka", 0.0), ("qota", "ta", 0.0), ("ola", "la", 0.0),
            ("qok", "qot", 2/3), ("qoxa", "qoxb", 3/4), ("oqa", "qa", 0.0),
            ("o", "ot", 1.0), ("qa", "qab", 1.0), ("ka", "ka", 0.0),
            ("a", "b", 0.0), ("qoqoka", "qoqokb", 5/6),
        ):
            with self.subTest(x=x, y=y):
                readings = book(row("a", f"{x} p q r z"), row("b", f"{y} p q r z"))
                self.assertEqual(measure(readings)["scores"], [expected, expected])

    def test_greedy_units(self):
        core = "cthckhcphcfhchshiiiiieeeee"
        for x, y, expected in ((core + "x", core + "y", 10/11),
                               ("iiii", "iiix", 1/2), ("eeee", "eeex", 1/2),
                               ("iii", "ii", 0.0), ("eee", "ee", 0.0),
                               ("ch", "ca", 0.0), ("sh", "sa", 0.0)):
            with self.subTest(x=x, y=y):
                readings = book(row("a", f"{x} p q r z"), row("b", f"{y} p q r z"))
                self.assertEqual(measure(readings)["scores"], [expected, expected])

    def test_neutral_balanced(self):
        readings = book(row("a", "ab p q r cd"), row("b", "ac p q r ce"))
        self.assertEqual(measure(readings), dict(pairs=1, types=1, lines=2, sheets=2,
                                                 scores=[0.0, 0.0]))

    def test_ambiguous_even_with_equal_flanks(self):
        first = [row("a", "a p q r z"), row("b", "ab p q r z")]
        for words in ("a p q r z _ a p q r z", "a p q r z _ b p q r y _ c p q r w"):
            second = [row("a", words), first[1]]
            self.assertEqual(measure([first, second]), EMPTY)
            self.assertEqual(measure([second, first]), EMPTY)

    def test_overlapping_ambiguity(self):
        readings = book(row("a", "x a a a a y"), row("b", "x a a a y"))
        self.assertEqual(measure(readings), EMPTY)

    def test_ambiguity_local_to_one_address(self):
        readings = book(row("a", "x p q r z _ y p q r z"),
                        row("b", "ab p q r z"), row("c", "ad p q r z"))
        self.assertEqual(measure(readings), dict(pairs=1, types=1, lines=2, sheets=2,
                                                 scores=[0.5, 0.5]))

    def test_invalid_second_window_does_not_disqualify_first(self):
        readings = book(row("a", "a p q r z _ p q r y _ x p q r"),
                        row("b", "ab p q r z"))
        self.assertEqual(measure(readings)["scores"], [1.0, 1.0])

    def test_all_five_words_required(self):
        for position in range(5):
            readings = book(row("a", "ax p q r y"), row("b", "ay p q r z"))
            readings[1][1][3][position] = None
            self.assertEqual(measure(readings), EMPTY)
        self.assertEqual(measure(book(row("a", "ax p q r"), row("a", "y z"),
                                      row("b", "ay p q r z"))), EMPTY)

    def test_all_address_fields_and_exact_middle_required(self):
        a = row("a", "x oka p q y")
        b = row("b", "x oka p q y")
        for other in (row("c", "x oka p q y"), row("a", "x oka p q y", hand="g"),
                      row("a", "x oka p q y", line="two"), row("a", "x ka p q y")):
            self.assertEqual(measure([[a, b], [other, b]]), EMPTY)
        self.assertEqual(measure(book(a, row("b", "x ka p q y"))), EMPTY)

    def test_same_sheet_and_unused_lines(self):
        readings = book(row("a", "a p q r z"), row("a", "b p q r z", line="two"),
                        row("b", "ac p q r z", hand="g"), row("c", "s u v w t"))
        self.assertEqual(measure(readings), dict(pairs=2, types=1, lines=3, sheets=2,
                                                 scores=[0.5, 0.5]))
        self.assertEqual(measure([edition[:2] for edition in readings]), EMPTY)

    def test_dependency_and_equal_weight_per_type(self):
        # Six paires à +1 et une à -1, sur quatre lignes au total.
        readings = book(row("a", "a p q r x _ y d e f a"),
                        row("b", "aa p q r x _ y d e f ab"),
                        row("c", "aaa p q r x"), row("d", "aaaa p q r x"))
        self.assertEqual(measure(readings), dict(pairs=7, types=2, lines=4, sheets=4,
                                                 scores=[0.0, 0.0]))

    def test_global_exclusion(self):
        readings = book(*(row(sheet, "x otedy qokedy qokedy z") for sheet in "abcd"))
        self.assertEqual(measure(readings), EMPTY)
        self.assertEqual(measure(book()), EMPTY)


if __name__ == "__main__":
    unittest.main()
