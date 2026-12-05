"""Experimental planning, frozen input checks, and separated evaluation entry points."""

import hashlib
import json
from itertools import groupby
from pathlib import Path

from .panel import (as_specimen, block_map, eligible_rows, fasta_labels, load_sequences,
                    reference_columns, sha256, verify_hash)
from .scoring import (callable_core, distance_table, overlap_requirement, paired_differences,
                      summarize_batches)
from .selection import (deterministic_batch, farthest_first, feasible_sizes, medoid,
                        metadata_distances, plan_strategies, strata)


def compact_columns(columns: tuple[int, ...]) -> list[list[int]]:
    spans = []
    for _, group in groupby(enumerate(columns), key=lambda pair: pair[1] - pair[0]):
        positions = [column for _, column in group]
        spans.append([positions[0], positions[-1] + 1])
    return spans


def validate_pilot_folds(config: dict) -> None:
    discovery = set(config["discovery_ids"])
    withheld_before = set()
    if not config["pilot_folds"]:
        raise ValueError("At least one discovery-only pilot fold is required")
    for blocks in config["pilot_folds"].values():
        ids = set(block_map(blocks))
        if not ids < discovery or ids & withheld_before:
            raise ValueError("Pilot validation IDs must be disjoint subsets of the discovery partition")
        withheld_before.update(ids)


def read_inputs(config_path: Path):
    root = config_path.resolve().parent
    config = json.loads(config_path.read_text(encoding="utf-8"))
    for name, digest in config["audit_sha256"].items():
        verify_hash(root / name, digest)
    alignment = root / config["alignment_path"]
    verify_hash(alignment, config["alignment_sha256"])
    validate_pilot_folds(config)
    groups = eligible_rows(root / config["metadata_path"], config)
    sequences = load_sequences(alignment, fasta_labels(groups["discovery"]),
                               config["alignment_length"], config["reference_accession"])
    mask = reference_columns(sequences.pop("__reference__"), config)
    core = callable_core(sequences, mask)
    discovery = [as_specimen(row) for row in groups["discovery"]]
    sizes = feasible_sizes(discovery, config)
    if sizes != config["expected_retained_sizes"] or config["primary_sample_size"] not in sizes:
        raise ValueError("Feasible size results differ from the frozen experiment")
    for name, blocks in config["pilot_folds"].items():
        training = [row for row in discovery if row.id not in block_map(blocks)]
        if not set(sizes) <= set(feasible_sizes(training, config)):
            raise ValueError(f"Pilot fold cannot support the shared final sizes: {name}")
    intervals = compact_columns(core)
    masked_hash = hashlib.sha256(json.dumps(intervals, separators=(",", ":")).encode()).hexdigest()
    manifest = {
        "config_sha256": sha256(config_path),
        "alignment_sha256": config["alignment_sha256"],
        "audit_sha256": config["audit_sha256"],
        "discovery": groups["discovery"],
        "holdout_metadata_only": groups["holdout"],
        "feasible_sizes": sizes,
        "reference_accession": config["reference_accession"],
        "reference_intervals_inclusive": config["reference_intervals_inclusive"],
        "reference_mask_alignment_ranges_zero_based_half_open": compact_columns(mask),
        "reference_mask_bases": len(mask),
        "discovery_core_alignment_ranges_zero_based_half_open": intervals,
        "discovery_core_mask_sha256": masked_hash,
        "discovery_core_bases": len(core),
        "minimum_comparison_overlap": overlap_requirement(len(core), config["minimum_overlap_bases"],
                                                         config["minimum_overlap_fraction"]),
    }
    return config, manifest, discovery, sequences, mask


def assess_split(specimens, discovery, targets, blocks, mask, config, namespace, budget) -> dict:
    if set(discovery) != {s.id for s in specimens} or set(targets) != blocks.keys():
        raise ValueError("Specimen metadata, training sequences and evaluation blocks must agree")
    geo, time = strata(specimens, config)
    # Freeze all selections and the core before any validation sequence enters scoring.
    plans = {size: plan_strategies(specimens, config, size, budget, namespace)
             for size in config["expected_retained_sizes"]}
    core = callable_core(discovery, mask)
    minimum = overlap_requirement(len(core), config["minimum_overlap_bases"], config["minimum_overlap_fraction"])
    strict = overlap_requirement(len(core), config["minimum_overlap_bases"], config["strict_overlap_fraction"])
    if len(core) < strict:
        raise ValueError("Discovery core cannot meet the prespecified overlap thresholds")
    size = config["primary_sample_size"]
    distances = metadata_distances(specimens, config["geography_weight"], config["earth_radius_km"])
    anchor = medoid(distances)
    different_starts = {id_: deterministic_batch(id_, farthest_first(distances, id_, size))
                        for id_ in sorted(distances) if id_ != anchor}
    different_weights = {}
    for weight in config["sensitivity_geography_weights"]:
        alternate = metadata_distances(specimens, weight, config["earth_radius_km"])
        different_weights[str(weight)] = deterministic_batch("medoid", farthest_first(alternate, medoid(alternate), size))
    table = distance_table(discovery, targets, core)
    metrics = {
        str(n): {name: summarize_batches(table, batches, minimum) for name, batches in algorithms.items()}
        for n, algorithms in plans.items()
    }
    paired = {
        n: {name: paired_differences(algorithms["metadata_maximin"]["per_target_expected"],
                                    algorithms[name]["per_target_expected"], blocks)
            for name in ("random", "geographic", "chronological")}
        for n, algorithms in metrics.items()
    }
    sensitivity = {}
    for label, floor, penalty in (("strict_overlap", strict, False), ("missing_as_mismatch", minimum, True)):
        summaries = {name: summarize_batches(table, batches, floor, penalty) for name, batches in plans[size].items()}
        sensitivity[label] = {
            "strategies": summaries,
            "paired_to_random": paired_differences(summaries["metadata_maximin"]["per_target_expected"],
                                                   summaries["random"]["per_target_expected"], blocks),
        }
    return {
        "training_count": len(discovery), "target_count": len(targets), "target_blocks": blocks,
        "core_bases": len(core), "minimum_overlap": minimum, "strict_overlap": strict,
        "overlap_by_target": table.overlaps, "geographic_counts": {name: len(ids) for name, ids in geo.items()},
        "chronological_counts": {name: len(ids) for name, ids in time.items()},
        "primary_maximin_start": anchor,
        "maximin_selections": {str(n): list(plans[n]["metadata_maximin"][0].draws[0].ids) for n in plans},
        "strategies": metrics, "paired_metadata_minus_comparator": paired,
        "full_discovery": summarize_batches(table, [deterministic_batch("full_discovery", discovery)], minimum),
        "sensitivity_at_primary_size": sensitivity,
        "alternate_maximin_starts": {id_: {"selected": batch.draws[0].ids,
                                           "mean_nearest": summarize_batches(table, [batch], minimum)["metrics"]["mean_nearest"]["mean"]}
                                     for id_, batch in different_starts.items()},
        "alternate_geography_weights": {weight: {"selected": batch.draws[0].ids,
                                                 "mean_nearest": summarize_batches(table, [batch], minimum)["metrics"]["mean_nearest"]["mean"]}
                                       for weight, batch in different_weights.items()},
    }


def run_pilot(config: dict, manifest: dict, specimens: list, sequences: dict, mask: tuple[int, ...]) -> dict:
    validate_pilot_folds(config)
    if set(sequences) != set(config["discovery_ids"]) or {r.id for r in specimens} != set(sequences):
        raise ValueError("Pilot accepts only the frozen Eurasian discovery specimens")
    runs = {}
    for name, groups in config["pilot_folds"].items():
        blocks = block_map(groups)
        split_discovery = {key: value for key, value in sequences.items() if key not in blocks}
        split_targets = {key: sequences[key] for key in blocks}
        runs[name] = assess_split([s for s in specimens if s.id in split_discovery], split_discovery,
                                  split_targets, blocks, mask, config, f"pilot:{name}",
                                  config["pilot_draws_per_stochastic_strategy"])
    return {"stage": "discovery_only_pilot", "config_sha256": manifest["config_sha256"],
            "alignment_sha256": manifest["alignment_sha256"], "master_seed": config["master_seed"], "folds": runs}


def run_final(config: dict, manifest: dict, specimens: list, sequences: dict, mask: tuple[int, ...],
              holdout_path: Path) -> dict:
    # This entry point is separate from freeze and pilot. Require the verified source bytes.
    if set(sequences) != set(config["discovery_ids"]) or {r.id for r in specimens} != set(sequences):
        raise ValueError("Final selection accepts only the frozen Eurasian discovery specimens")
    verify_hash(holdout_path, manifest["alignment_sha256"])
    targets = load_sequences(holdout_path, fasta_labels(manifest["holdout_metadata_only"]), config["alignment_length"])
    results = assess_split(specimens, sequences, targets, block_map(config["holdout_blocks"]), mask, config,
                           "final", config["draws_per_stochastic_strategy"])
    return {"stage": "final", "config_sha256": manifest["config_sha256"],
            "alignment_sha256": manifest["alignment_sha256"], "master_seed": config["master_seed"], "results": results}
