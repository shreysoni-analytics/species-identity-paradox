import unittest
from pathlib import Path

from audit_publication import audit


class PublicationAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = audit(Path(__file__).resolve().parents[1])

    def test_primary_effect_and_direction(self):
        for arms in self.result["per_size"].values():
            maximin = arms["metadata_maximin"]["mean"]
            self.assertTrue(all(maximin < arms[arm]["mean"]
                                for arm in ("random", "geographic", "chronological")))
        self.assertAlmostEqual(self.result["per_size"]["5"]["metadata_maximin"]["percent_vs_comparator"],
                               -8.138913524640545, places=10)

    def test_random_expectation_and_draw_mass(self):
        comparison = self.result["two_maximin_versus_five_random"]
        self.assertLess(comparison["maximin"], comparison["random_expected"])
        self.assertEqual(comparison["random_draw_mass"], {
            "better": 237 / 999, "equal": 1 / 999, "worse": 761 / 999,
        })

    def test_influence_pilot_and_exact_eligibility(self):
        paired = self.result["paired_maximin_random"]["5"]
        self.assertEqual(paired["wins"], 8)
        self.assertAlmostEqual(self.result["n5_sep66_share_percent"], 88.52474275419216)
        self.assertAlmostEqual(paired["omission"]["Yukon"], -0.03480563594)
        self.assertTrue(all(fold["5"]["maximin_minus_random"] > 0
                            for fold in self.result["internal_pilot"].values()))
        self.assertEqual(self.result["exact_eligible_specimens"],
                         ["EID27", "SEP53", "SEP63", "SEP66", "SEP68", "SEP69"])
        self.assertEqual(self.result["benchmark"]["exact_matches"], 0)
