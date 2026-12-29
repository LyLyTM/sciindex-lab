import unittest
from fractions import Fraction

from sciindex_lab.core import (
    adoption_or, adoption_or_min, census, design_effect,
    equivalence_tasks, expected_max_blom, flagged_avg_diff_needed,
    implementation_stats, max_removable_lead, min_flagged_weight,
    min_ideas_for_gap, pipeline_gap, rounding_interval, tasks_for_lead,
)


class TestCensus(unittest.TestCase):
    def test_finals_exactly_one_per_agent_task(self):
        self.assertEqual(census()["finals_per_agent_task"], 1)

    def test_intermediate_per_final(self):
        self.assertEqual(census()["intermediate_per_final"],
                         Fraction(25886, 1240))

    def test_flagged_share(self):
        self.assertEqual(census()["flagged_share"], Fraction(17, 124))
        self.assertEqual(census()["remaining_tasks"], 107)

    def test_max_agent_hours(self):
        self.assertEqual(census()["max_agent_hours"], 4960)


class TestFlaggedLead(unittest.TestCase):
    def test_uniform_bounded_cannot_erase_20(self):
        # 17/124 * 100 = 425/31 ≈ 13,71 < 20
        self.assertEqual(max_removable_lead(), Fraction(425, 31))
        self.assertLess(max_removable_lead(), 20)

    def test_min_flagged_weight(self):
        self.assertEqual(min_flagged_weight(), Fraction(1, 5))

    def test_flagged_avg_diff_needed_zero_rest(self):
        # 20*124/17 = 2480/17 ≈ 145,9 > 100
        self.assertEqual(flagged_avg_diff_needed(), Fraction(2480, 17))
        self.assertGreater(flagged_avg_diff_needed(), 100)

    def test_flagged_avg_diff_needed_near_tie_2(self):
        self.assertEqual(flagged_avg_diff_needed(Fraction(2)),
                         Fraction(2480 - 214, 17))

    def test_weight_ratio_vs_uniform(self):
        ratio = min_flagged_weight() / census()["flagged_share"]
        self.assertEqual(ratio, Fraction(124, 85))  # ≈1,459


class TestAdoption(unittest.TestCase):
    def test_or_min_at_midpoint(self):
        bottom, or_min = adoption_or_min()
        self.assertEqual(bottom, Fraction(26, 100))
        # (74/26)/(26/74) = (37/13)^2
        self.assertEqual(or_min, Fraction(37, 13) ** 2)

    def test_or_larger_off_midpoint(self):
        _, or_min = adoption_or_min()
        self.assertGreater(adoption_or(Fraction(10, 100)), or_min)
        self.assertGreater(adoption_or(Fraction(50, 100)), or_min)

    def test_or_domain(self):
        with self.assertRaises(ValueError):
            adoption_or(Fraction(60, 100))


class TestImplementation(unittest.TestCase):
    def test_gap_and_ratio(self):
        s = implementation_stats()
        self.assertEqual(s["gap_points"], 34)
        self.assertEqual(s["ratio"], Fraction(40, 23))

    def test_odds_ratio(self):
        self.assertEqual(implementation_stats()["odds_ratio"],
                         Fraction(108, 23))

    def test_failure_ratio(self):
        self.assertEqual(implementation_stats()["failure_ratio"],
                         Fraction(27, 10))


class TestPipelineToy(unittest.TestCase):
    def test_endpoints(self):
        lo = pipeline_gap(Fraction(0))
        self.assertEqual(lo["top_full"], Fraction(48, 100) * Fraction(4, 5))
        self.assertEqual(lo["bottom_full"], 0)
        hi = pipeline_gap(Fraction(52, 100))
        self.assertEqual(hi["top_full"], Fraction(4, 5))
        self.assertEqual(hi["gap_points"], Fraction(5608, 100))

    def test_gap_increasing_in_bottom(self):
        gaps = [pipeline_gap(Fraction(x, 100))["gap_points"]
                for x in (0, 13, 26, 39, 52)]
        self.assertEqual(gaps, sorted(gaps))


class TestRoundingAndToys(unittest.TestCase):
    def test_rounding_interval(self):
        self.assertEqual(rounding_interval(48),
                         (Fraction(95, 2), Fraction(97, 2)))

    def test_min_ideas_for_48pp(self):
        self.assertEqual(min_ideas_for_gap(), 9)

    def test_design_effect(self):
        self.assertAlmostEqual(design_effect(120, 0.05), 6.95)
        self.assertAlmostEqual(design_effect(1, 0.9), 1.0)

    def test_expected_max_grows(self):
        self.assertLess(expected_max_blom(2), expected_max_blom(21))
        self.assertTrue(1.7 < expected_max_blom(21) < 2.0)

    def test_tasks_for_lead(self):
        self.assertEqual(tasks_for_lead(20.0), 4)   # (1,96)^2 -> 4
        self.assertGreater(tasks_for_lead(40.0), tasks_for_lead(20.0))

    def test_equivalence_much_harder_than_lead(self):
        self.assertGreater(equivalence_tasks(20.0, 2.0),
                           50 * tasks_for_lead(20.0, 20.0))


if __name__ == "__main__":
    unittest.main()
