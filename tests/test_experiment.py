import json
import math
import tempfile
import unittest
from pathlib import Path

from species_identity.experiment import assess_split, compact_columns, run_pilot, validate_pilot_folds
from species_identity.panel import Specimen, block_map, check_unique_specimens, load_sequences, reference_columns, verify_hash
from species_identity.scoring import (callable_core, distance_table, evaluate, overlap_requirement,
                                      paired_differences, summarize_batches, weighted_summary)
from species_identity.selection import (deterministic_batch, farthest_first, feasible_sizes, great_circle_km,
                                        metadata_distances, plan_strategies, sample_batch, stable_seed)


CONFIG = {
    "age_boundaries_cal_bp": [12000, 20000, 35000, 50000],
    "geographic_region_code": "RU", "longitude_boundaries_degrees": [120, 150],
    "master_seed": 17, "geography_weight": 0.5, "earth_radius_km": 6371.0088,
    "candidate_sample_sizes": [2, 3, 5], "expected_retained_sizes": [2, 3],
    "primary_sample_size": 3, "sensitivity_geography_weights": [0.25, 0.75],
    "minimum_overlap_bases": 2, "minimum_overlap_fraction": 0.5,
    "strict_overlap_fraction": 0.75,
}


def cohort():
    return [Specimen(f"d{g}{t}", 60 + t, lon, age, "RU")
            for g, lon in enumerate((110, 135, 170)) for t, age in enumerate((17000, 27000, 40000))]


class SelectionTests(unittest.TestCase):
    def test_sampling_without_replacement_exact_size_and_membership(self):
        specimens = cohort()
        ids = {s.id for s in specimens}
        for size in feasible_sizes(specimens, CONFIG):
            plans = plan_strategies(specimens, CONFIG, size, 21, "test")
            self.assertEqual(set(plans), {"random", "geographic", "chronological", "metadata_maximin"})
            for batches in plans.values():
                self.assertAlmostEqual(sum(b.weight for b in batches), 1)
                for batch in batches:
                    self.assertAlmostEqual(sum(d.weight for d in batch.draws), 1)
                    for draw in batch.draws:
                        self.assertEqual(len(draw.ids), size)
                        self.assertEqual(len(set(draw.ids)), size)
                        self.assertLessEqual(set(draw.ids), ids)

    def test_reproducibility_and_order_independence(self):
        specimens = cohort()
        self.assertEqual(plan_strategies(specimens, CONFIG, 2, 9, "f"),
                         plan_strategies(list(reversed(specimens)), CONFIG, 2, 9, "f"))
        self.assertNotEqual(stable_seed(17, "f", "2"), stable_seed(17, "f", "3"))

    def test_infeasible_designs(self):
        self.assertEqual(feasible_sizes(cohort(), CONFIG), [2, 3])
        for size, budget in ((5, 30), (2, 2), (2, 1001)):
            with self.assertRaises(ValueError):
                plan_strategies(cohort(), CONFIG, size, budget, "f")
        with self.assertRaises(ValueError):
            sample_batch("bad", ("a", "a"), 2, 10, 123)

    def test_deterministic_mode_is_one_evaluation(self):
        plans = plan_strategies(cohort(), CONFIG, 3, 999, "test")
        self.assertEqual(len(plans["metadata_maximin"]), 1)
        for batch in plans["metadata_maximin"] + plans["geographic"] + plans["chronological"]:
            self.assertEqual(batch.mode, "deterministic")
            self.assertIsNone(batch.seed)
            self.assertEqual(len(batch.draws), 1)
            self.assertEqual(batch.draws[0].count, 1)
        exact = sample_batch("exact", ("a", "b", "c"), 2, 3, 1)
        self.assertEqual(exact.mode, "exact")
        self.assertEqual(len(exact.draws), 3)

    def test_geographic_choices_and_ties(self):
        dist = {"a": {"a": 0, "b": 1, "c": 1},
                "b": {"a": 1, "b": 0, "c": 1}, "c": {"a": 1, "b": 1, "c": 0}}
        self.assertEqual(farthest_first(dist, "c", 3), ("c", "a", "b"))
        self.assertAlmostEqual(great_circle_km(0, 0, 0, 90), 6371.0088 * math.pi / 2)
        self.assertAlmostEqual(great_circle_km(0, 179, 0, -179), 6371.0088 * math.radians(2))
        self.assertAlmostEqual(great_circle_km(90, -120, 90, 75), 0)
        pair = [Specimen("a", 0, 0, 20000, "RU"), Specimen("b", 0, 90, 20000, "RU")]
        self.assertEqual(metadata_distances(pair, 0.5, 6371)["a"]["b"], 0.5)
        with self.assertRaises(ValueError):
            Specimen("missing", float("nan"), 20, 20000, "RU")


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.training = {"a": b"AAAAG", "b": b"ATTTN"}
        self.core = callable_core(self.training, tuple(range(5)))
        self.targets = {"complete": b"ATATG", "missing": b"A?NT?", "empty": b"-RY??", "exact": b"AAAAG"}
        self.table = distance_table(self.training, self.targets, self.core)

    def test_missing_handling_and_overlap_enforcement(self):
        self.assertEqual(self.core, (0, 1, 2, 3))
        self.assertEqual(self.table.overlaps, {"complete": 4, "empty": 0, "exact": 4, "missing": 2})
        two_bases = evaluate(self.table, ("a",), 2)
        self.assertEqual(two_bases["per_target"], {"complete": 0.5, "empty": None, "exact": 0, "missing": 0.5})
        self.assertIsNone(evaluate(self.table, ("a",), 3)["per_target"]["missing"])
        self.assertEqual(evaluate(self.table, ("a",), 2, True)["per_target"]["missing"], 0.75)
        self.assertEqual(overlap_requirement(10, 2, 0.9), 9)
        self.assertEqual(overlap_requirement(11, 2, 0.9), 10)

    def test_hand_calculated_metrics_and_full_pool(self):
        scored = evaluate(self.table, ("a", "b"), 2)
        self.assertAlmostEqual(scored["mean_nearest"], 1 / 12)
        self.assertEqual(scored["median_nearest"], 0)
        self.assertEqual(scored["worst_nearest"], 0.25)
        self.assertEqual(scored["valid_comparison_coverage"], 0.75)
        self.assertEqual(scored["exact_haplotype_coverage"], 0.5)
        self.assertEqual(scored["distinct_haplotype_coverage"], 0.5)
        self.assertEqual(scored["exact_eligible"], 2)
        self.assertEqual(scored["within_discovery_mean_nearest"], 0)
        self.assertEqual(evaluate(self.table, ("a",), 2)["within_discovery_mean_nearest"], 0.375)
        self.assertIsNone(evaluate(self.table, ("a",), 5)["mean_nearest"])

    def test_aggregation_weights_and_block_sensitivity(self):
        self.assertEqual(weighted_summary([(0, 0.75), (4, 0.25)]),
                         {"mean": 1, "sd": math.sqrt(3), "min": 0, "max": 4})
        batches = [deterministic_batch("a", ("a",))]
        summary = summarize_batches(self.table, batches, 2)
        self.assertEqual(summary["metrics"]["mean_nearest"]["sd"], 0)
        d = paired_differences({"x": 0.125, "y": 0.25, "z": 0.5, "absent": None},
                               {"x": 0.25, "y": 0.375, "z": 0.25, "absent": 0},
                               {"x": "a", "y": "a", "z": "b", "absent": "c"})
        self.assertEqual(d["paired_n"], 3)
        self.assertEqual(d["specimen_weighted_mean"], 0)
        self.assertEqual(d["equal_block_mean"], 0.0625)
        self.assertEqual(d["leave_one_block_out"], {"a": 0.25, "b": -0.125})

    def test_reject_non_discovery_or_duplicate_selection(self):
        for ids in (("a", "a"), ("complete",)):
            with self.assertRaises(ValueError):
                evaluate(self.table, ids, 2)
        with self.assertRaises(ValueError):
            distance_table(self.training, {"a": b"TTTTT"}, self.core)


class IsolationTests(unittest.TestCase):
    def test_allowlist_excludes_unrequested_sequence_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.fa"
            path.write_bytes(b">training\nACTG\n>holdout\n\xff\xff\n>training2\nAAAA\n")
            self.assertEqual(load_sequences(path, {"training": "a", "training2": "b"}, 4),
                             {"a": b"ACTG", "b": b"AAAA"})
            with self.assertRaises(ValueError):
                verify_hash(path, "0" * 64)

    def test_pilot_rejects_external_targets_and_loaded_holdout(self):
        config = {"discovery_ids": ["a", "b"], "pilot_folds": {"bad": {"block": ["north"]}}}
        with self.assertRaises(ValueError):
            validate_pilot_folds(config)
        config["pilot_folds"] = {"ok": {"block": ["a"]}}
        with self.assertRaisesRegex(ValueError, "only the frozen Eurasian"):
            run_pilot(config, {}, [], {"a": b"AA", "b": b"AA", "north": b"AA"}, (0,))

    def test_synthetic_end_to_end_altered_targets_do_not_change_selection_or_core(self):
        training = {s.id: b"AAAA" if s.id.endswith("0") else b"ACGA" for s in cohort()}
        blocks = {"target": "site"}
        outputs = [assess_split(cohort(), training, {"target": seq}, blocks, (0, 1, 2, 3), CONFIG, "synthetic", 9)
                   for seq in (b"AAAA", b"TTTN")]
        self.assertEqual(outputs[0]["core_bases"], outputs[1]["core_bases"])
        self.assertEqual(outputs[0]["maximin_selections"], outputs[1]["maximin_selections"])
        self.assertEqual(outputs[0]["primary_maximin_start"], outputs[1]["primary_maximin_start"])
        for result in outputs:
            self.assertEqual(len(result["strategies"]["3"]), 4)
        self.assertNotEqual(outputs[0]["full_discovery"], outputs[1]["full_discovery"])
        json.dumps(outputs, allow_nan=False)

    def test_duplicate_specimens_and_accession_versions(self):
        def row(key, accession, duplicate=""):
            return {"specimen_key": key, "fasta_header": key, "duplicate_group": duplicate,
                    "panel_accession": accession, "primary_accession": "", "refseq_source_accession": ""}
        with self.assertRaises(ValueError):
            check_unique_specimens([row("first", "ABC.1"), row("other", "ABC.2")])
        with self.assertRaises(ValueError):
            check_unique_specimens([row("first", "A.1", "alias"), row("other", "B.1", "alias")])
        with self.assertRaises(ValueError):
            block_map({"site1": ["same"], "site2": ["same"]})

    def test_reference_mask_preserves_alignment_coordinates(self):
        columns = reference_columns(b"AT--GA", {"reference_length": 4, "reference_intervals_inclusive": [[1, 3]]})
        self.assertEqual(columns, (0, 1, 4))
        self.assertEqual(compact_columns(columns), [[0, 2], [4, 5]])
