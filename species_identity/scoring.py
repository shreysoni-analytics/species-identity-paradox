"""Common callable comparisons and specimen- or block-level summaries."""

import math
import statistics
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, ROUND_CEILING

from .selection import Batch

BASES = frozenset(b"ACGT")


def callable_core(discovery: dict[str, bytes], reference_mask: tuple[int, ...]) -> tuple[int, ...]:
    if not discovery or not reference_mask:
        raise ValueError("A discovery panel and reference mask are required")
    if len({len(sequence) for sequence in discovery.values()}) != 1:
        raise ValueError("Discovery sequences must share the alignment coordinates")
    core = tuple(i for i in reference_mask if all(seq[i] in BASES for seq in discovery.values()))
    if not core:
        raise ValueError("The discovery callable core is empty")
    return core


def project(sequence: bytes, core: tuple[int, ...]) -> bytes:
    return bytes(sequence[i] for i in core)


def overlap_requirement(length: int, minimum: int, fraction: float) -> int:
    if length < 1 or minimum < 1 or not 0 <= fraction <= 1:
        raise ValueError("Invalid overlap thresholds")
    proportional = int((length * Decimal(str(fraction))).to_integral_value(rounding=ROUND_CEILING))
    return max(minimum, proportional)


@dataclass(frozen=True)
class Distances:
    discovery_ids: tuple[str, ...]
    target_ids: tuple[str, ...]
    core_length: int
    overlaps: dict[str, int]
    mismatches: dict[str, dict[str, int]]
    internal: dict[str, dict[str, float]]
    target_haplotypes: dict[str, bytes]


def distance_table(discovery: dict[str, bytes], targets: dict[str, bytes], core: tuple[int, ...]) -> Distances:
    if not targets or discovery.keys() & targets.keys():
        raise ValueError("Discovery and validation must be nonempty and disjoint")
    projected = {key: project(seq, core) for key, seq in sorted(discovery.items())}
    if not projected or not core or any(set(seq) - BASES for seq in projected.values()):
        raise ValueError("The callable core must be unambiguous in every discovery specimen")
    internal = {key: {key: 0.0} for key in projected}
    projected_items = list(projected.items())
    for index, (a, seq_a) in enumerate(projected_items):
        for b, seq_b in projected_items[index + 1:]:
            distance = sum(x != y for x, y in zip(seq_a, seq_b)) / len(core)
            internal[a][b] = internal[b][a] = distance
    target_haplotypes, overlaps, mismatches = {}, {}, {}
    for target, seq in sorted(targets.items()):
        masked = project(seq, core)
        calls = [(i, base) for i, base in enumerate(masked) if base in BASES]
        overlaps[target] = len(calls)
        if len(calls) == len(core):
            target_haplotypes[target] = masked
        mismatches[target] = {
            candidate: sum(candidate_seq[i] != base for i, base in calls)
            for candidate, candidate_seq in projected.items()
        }
    return Distances(tuple(projected), tuple(mismatches), len(core), overlaps, mismatches, internal, target_haplotypes)


def mean_or_none(values) -> float | None:
    observed = [value for value in values if value is not None]
    return statistics.fmean(observed) if observed else None


def evaluate(table: Distances, ids: tuple[str, ...], minimum: int, missing_as_mismatch: bool = False) -> dict:
    if not ids or len(set(ids)) != len(ids) or not set(ids) <= set(table.discovery_ids):
        raise ValueError("Selected specimens must be a unique subset of the discovery pool")
    if minimum < 1:
        raise ValueError("Minimum overlap must be positive")
    nearest, exact_matches = {}, set()
    for target in table.target_ids:
        overlap = table.overlaps[target]
        if overlap < minimum:
            nearest[target] = None
            continue
        mismatches = min(table.mismatches[target][id_] for id_ in ids)
        if target in table.target_haplotypes and mismatches == 0:
            exact_matches.add(target)
        nearest[target] = ((mismatches + table.core_length - overlap) / table.core_length
                           if missing_as_mismatch else mismatches / overlap)
    called = [value for value in nearest.values() if value is not None]
    exact_eligible = set(table.target_haplotypes) & {target for target, value in nearest.items() if value is not None}
    distinct = {table.target_haplotypes[target] for target in exact_eligible}
    return {
        "mean_nearest": mean_or_none(called),
        "median_nearest": statistics.median(called) if called else None,
        "worst_nearest": max(called) if called else None,
        "exact_haplotype_coverage": len(exact_matches) / len(exact_eligible) if exact_eligible else None,
        "distinct_haplotype_coverage": (len({table.target_haplotypes[target] for target in exact_matches}) / len(distinct)
                                        if distinct else None),
        "exact_matches": len(exact_matches),
        "exact_eligible": len(exact_eligible),
        "distinct_exact_eligible": len(distinct),
        "valid_targets": len(called),
        "valid_comparison_coverage": len(called) / len(nearest),
        "within_discovery_mean_nearest": statistics.fmean(min(row[id_] for id_ in ids) for row in table.internal.values()),
        "per_target": nearest,
    }


def weighted_summary(values) -> dict:
    valid = [(value, weight) for value, weight in values if value is not None]
    if not valid:
        return dict(mean=None, sd=None, min=None, max=None)
    total = math.fsum(weight for _, weight in valid)
    mean = math.fsum(value * weight for value, weight in valid) / total
    variance = math.fsum(weight * (value - mean) ** 2 for value, weight in valid) / total
    return dict(mean=mean, sd=math.sqrt(variance), min=min(v for v, _ in valid), max=max(v for v, _ in valid))


def summarize_batches(table: Distances, batches: list[Batch], minimum: int, penalty: bool = False) -> dict:
    by_batch = [[(evaluate(table, draw.ids, minimum, penalty), draw.weight) for draw in batch.draws]
                for batch in batches]
    scored = [(result, weight * batch.weight) for batch, scores in zip(batches, by_batch) for result, weight in scores]
    metrics = {key: weighted_summary((result[key], w) for result, w in scored)
               for key in scored[0][0] if key != "per_target"}
    return {
        "metrics": metrics,
        "per_target_expected": {key: weighted_summary((result["per_target"][key], w) for result, w in scored)["mean"]
                                for key in table.target_ids},
        "batches": [dict(label=batch.label, mode=batch.mode, weight=batch.weight, seed=batch.seed,
                         unique_subsets=len(batch.draws), support_or_draw_count=sum(draw.count for draw in batch.draws),
                         score=weighted_summary((result["mean_nearest"], weight) for result, weight in scores))
                    for batch, scores in zip(batches, by_batch)],
    }


def paired_differences(candidate: dict, comparator: dict, blocks: dict[str, str]) -> dict:
    if candidate.keys() != comparator.keys() or candidate.keys() != blocks.keys():
        raise ValueError("Paired distances must address the same target IDs and blocks")
    deltas = {key: candidate[key] - comparator[key] if candidate[key] is not None and comparator[key] is not None else None
              for key in candidate}
    block_values = defaultdict(list)
    for key, value in deltas.items():
        if value is not None:
            block_values[blocks[key]].append(value)
    block_means = {block: statistics.fmean(values) for block, values in sorted(block_values.items())}
    return {
        "per_specimen": deltas,
        "paired_n": sum(value is not None for value in deltas.values()),
        "specimen_weighted_mean": mean_or_none(deltas.values()),
        "equal_block_mean": mean_or_none(block_means.values()),
        "block_means": block_means,
        "leave_one_block_out": {block: mean_or_none(v for key, v in deltas.items() if blocks[key] != block)
                                for block in block_means},
    }
