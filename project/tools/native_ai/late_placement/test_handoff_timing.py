import unittest

from handoff_timing import compare


class HandoffSample(unittest.TestCase):
    def test_intersection_drops_one_sided_popup_and_incomplete_neighbour_pair(self):
        a = {t: 1 for t in range(2, 30) if t % 5}
        a.update({4: 5, 9: 7, 24: 30})
        b = a.copy()
        del b[6]
        result = compare({"a": a, "b": b})
        self.assertEqual(result["a"], result["b"])
        row = result["a"]
        self.assertEqual(row["interior"]["mean"], 1)
        self.assertEqual(row["return_with_census"]["mean"], 30)
        self.assertEqual(row["return_without_census"]["n"], 5)
        # T4 lost its following neighbour. T29 is the end of the run.
        # T24 has a census. Only T9, T14 and T19 qualify for the contrast.
        self.assertEqual(row["return_minus_neighbours"]["n"], 3)
        self.assertEqual(row["return_minus_neighbours"]["positive"], 1)
        self.assertEqual(row["return_minus_neighbours"]["mean"], 2)

    def test_bounds_and_empty_categories(self):
        row = compare({"a": {3: 1, 4: 4, 6: 1}}, 4, 6)["a"]
        self.assertEqual(row["return_minus_neighbours"], {"n": 0, "positive": 0})
        self.assertEqual(row["return_with_census"], {"n": 0})
        self.assertEqual(row["published"]["mean"], 2.5)

    def test_requires_existing_five_turn_exclusions(self):
        with self.assertRaises(ValueError):
            compare({"a": {4: 1, 5: 1}})
        with self.assertRaises(ValueError):
            compare({"a": {3: 1}, "b": {4: 1}})
