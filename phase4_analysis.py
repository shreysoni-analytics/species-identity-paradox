"""Reconstruct and audit the frozen final outcomes without changing the experiment engine."""

import argparse
import csv
import itertools
import json
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path

from species_identity.experiment import read_inputs
from species_identity.panel import block_map, fasta_labels, load_sequences, verify_hash, write_json
from species_identity.selection import (deterministic_batch, farthest_first, medoid, metadata_distances,
                                        plan_strategies, strata)

STRATEGIES = ("random", "geographic", "chronological", "metadata_maximin")
DISTANCE_FIELDS = ("mean_nearest", "median_nearest", "worst_nearest", "within_discovery_mean_nearest")
OTHER_FIELDS = ("exact_haplotype_coverage", "distinct_haplotype_coverage", "exact_matches", "exact_eligible",
                "distinct_exact_eligible", "valid_targets", "valid_comparison_coverage")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(a, b, label):
    require((a is None and b is None) or (a is not None and b is not None and math.isclose(a, b, abs_tol=2e-13)),
            f"Independent recomputation disagrees for {label}: {a} versus {b}")


def mean(values):
    return statistics.fmean(values) if values else None


def weighted(values):
    values = [(x, w) for x, w in values if x is not None]
    if not values:
        return None
    return math.fsum(x * w for x, w in values) / math.fsum(w for _, w in values)


def weighted_quantile(values, fraction):
    ordered = sorted((x, w) for x, w in values if x is not None)
    threshold = fraction * math.fsum(w for _, w in ordered)
    cumulative = 0.0
    for value, weight in ordered:
        cumulative += weight
        if cumulative >= threshold - 1e-15:
            return value
    return ordered[-1][0] if ordered else None


def scaled(value):
    return None if value is None else 1000 * value


def write_csv(path, rows):
    columns = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


class AuditScores:
    def __init__(self, discovery, holdout, manifest, result):
        self.core = tuple(i for start, end in manifest["discovery_core_alignment_ranges_zero_based_half_open"]
                          for i in range(start, end))
        self.length = len(self.core)
        self.discovery = {key: bytes(seq[i] for i in self.core) for key, seq in sorted(discovery.items())}
        require(all(set(seq) <= set(b"ACGT") for seq in self.discovery.values()), "Noncanonical discovery call in core")
        self.internal = {key: {key: 0} for key in self.discovery}
        for (a, sa), (b, sb) in itertools.combinations(self.discovery.items(), 2):
            self.internal[a][b] = self.internal[b][a] = sum(x != y for x, y in zip(sa, sb, strict=True))
        self.calls, self.target_strings, self.mismatch = {}, {}, {}
        for key, seq in sorted(holdout.items()):
            observed = [seq[i] for i in self.core]
            indices = [j for j, base in enumerate(observed) if base in b"ACGT"]
            self.calls[key] = len(indices)
            if len(indices) == self.length:
                self.target_strings[key] = bytes(observed)
            self.mismatch[key] = {a: sum(discovery_seq[j] != observed[j] for j in indices)
                                  for a, discovery_seq in self.discovery.items()}
        require(self.calls == result["overlap_by_target"], "Holdout overlap differs from engine")

    def score(self, selection, minimum, strict, penalty=False):
        by_target = {}
        for key, counts in self.mismatch.items():
            called = self.calls[key]
            if called < minimum:
                by_target[key] = dict(called_core_bases=called, missing_core_bases=self.length - called,
                                      eligible=0, strict_eligible=int(called >= strict), exact_eligible=0)
                continue
            mismatches = min(counts[k] for k in selection)
            exact = called == self.length
            by_target[key] = {
                "called_core_bases": called, "missing_core_bases": self.length - called,
                "eligible": 1, "strict_eligible": int(called >= strict), "exact_eligible": int(exact),
                "exact_match": int(mismatches == 0) if exact else None,
                "nearest_mismatch_count": mismatches,
                "nearest_discovery_ids": ";".join(a for a in selection if counts[a] == mismatches),
                "nearest_per_1000": 1000 * mismatches / called,
                "penalized_per_1000": 1000 * (mismatches + self.length - called) / self.length,
            }
        outcome_field = "penalized_per_1000" if penalty else "nearest_per_1000"
        values = [row[outcome_field] / 1000 for row in by_target.values() if row["eligible"]]
        exact = {key for key, row in by_target.items() if row["exact_eligible"]}
        matched = {key for key in exact if by_target[key]["exact_match"]}
        distinct = {self.target_strings[k] for k in exact}
        metrics = {
            "mean_nearest": mean(values), "median_nearest": statistics.median(values) if values else None,
            "worst_nearest": max(values, default=None),
            "exact_haplotype_coverage": len(matched) / len(exact) if exact else None,
            "distinct_haplotype_coverage": len({self.target_strings[k] for k in matched}) / len(distinct) if distinct else None,
            "exact_matches": len(matched), "exact_eligible": len(exact), "distinct_exact_eligible": len(distinct),
            "valid_targets": len(values), "valid_comparison_coverage": len(values) / len(by_target),
            "within_discovery_mean_nearest": statistics.fmean(min(d[k] for k in selection) for d in self.internal.values()) / self.length,
        }
        return metrics, by_target


def describe_arm(scored, expected, label, target_rows, blocks):
    summary = {}
    for key in (*DISTANCE_FIELDS, *OTHER_FIELDS):
        values = [(metrics[key], weight) for metrics, _, weight, _, _ in scored]
        center = weighted(values)
        sd = math.sqrt(weighted([((x - center) ** 2, w) for x, w in values if x is not None])) if center is not None else None
        reference = expected["metrics"][key]
        close(center, reference["mean"], f"{label}.{key}.mean")
        close(sd, reference["sd"], f"{label}.{key}.sd")
        close(weighted_quantile(values, 0), reference["min"], f"{label}.{key}.min")
        close(weighted_quantile(values, 1), reference["max"], f"{label}.{key}.max")
        summary[key] = dict(mean=center, spread_sd=sd, **{f"p{p:02}": weighted_quantile(values, p / 100)
                                                        for p in (0, 5, 25, 50, 75, 95, 100)})
    per_target = {}
    for key in sorted(blocks):
        expected_score = weighted([(by_target[key].get("analysis_score_per_1000"), w) for _, by_target, w, _, _ in scored])
        close(expected_score, scaled(expected["per_target_expected"][key]), f"{label}.{key}")
        per_target[key] = expected_score
        target_rows.append(dict(row_kind="strategy_expected", specimen_id=key, locality_block=blocks[key],
                                nearest_per_1000=expected_score, **label))
    batch_variances = []
    for batch in {row[3] for row in scored if row[3].mode == "monte_carlo"}:
        rows = [(m["mean_nearest"], d.count) for m, _, _, b, d in scored if b == batch]
        n = sum(count for _, count in rows)
        center = weighted(rows)
        if center is not None:
            batch_variances.append(batch.weight ** 2 * weighted([((v - center) ** 2, w) for v, w in rows]) / (n - 1))
    return summary, per_target, math.sqrt(math.fsum(batch_variances))


def association(rows, predictor, scale):
    data = [(r[predictor], r["heldout_mean_per_1000"], r["global_weight"]) for r in rows]
    xbar = weighted([(x, w) for x, _, w in data])
    ybar = weighted([(y, w) for _, y, w in data])
    vx = weighted([((x - xbar)**2, w) for x, _, w in data])
    vy = weighted([((y - ybar)**2, w) for _, y, w in data])
    covariance = weighted([((x - xbar) * (y - ybar), w) for x, y, w in data])
    return {
        "weighted_pearson_r": covariance / math.sqrt(vx * vy) if min(vx, vy) > 1e-24 else None,
        "slope_per_predictor_increment": covariance / vx * scale if vx > 1e-24 else None,
        "predictor_increment": scale, "distinct_scored_rows": len(rows),
    }


def block_contrast(a, b, blocks):
    differences = {name: a[name] - b[name] for name in sorted(blocks) if a[name] is not None and b[name] is not None}
    within = {block: mean([d for name, d in differences.items() if blocks[name] == block])
              for block in sorted(set(blocks.values()))}
    return {
        "per_specimen_per_1000": differences,
        "specimen_weighted_per_1000": mean(list(differences.values())),
        "equal_block_per_1000": mean([value for value in within.values() if value is not None]),
        "leave_one_block_out_per_1000": {block: mean([d for name, d in differences.items() if blocks[name] != block])
                                         for block in within},
        "block_per_1000": within,
        "wins_ties_losses": [sum(d < -1e-10 for d in differences.values()),
                             sum(abs(d) <= 1e-10 for d in differences.values()),
                             sum(d > 1e-10 for d in differences.values())],
    }


def export(engine_path, output):
    raw = json.loads(engine_path.read_text(encoding="utf-8"))
    result = raw["results"]
    cfg, manifest, specimens, discovery, _ = read_inputs(Path("EXPERIMENT_CONFIG.json"))
    require(manifest == json.loads(Path("FROZEN_PANEL.json").read_text(encoding="utf-8")), "Frozen manifest drift")
    require(raw["stage"] == "final" and raw["config_sha256"] == manifest["config_sha256"], "Wrong engine output")
    archive = Path(cfg["alignment_path"])
    verify_hash(archive, raw["alignment_sha256"])
    holdout = load_sequences(archive, fasta_labels(manifest["holdout_metadata_only"]), cfg["alignment_length"])
    require(not set(discovery) & set(holdout) and len(discovery) == 38 and len(holdout) == 11, "Partition mismatch")
    audit = AuditScores(discovery, holdout, manifest, result)
    minimum, strict = result["minimum_overlap"], result["strict_overlap"]
    blocks = block_map(cfg["holdout_blocks"])
    size = cfg["primary_sample_size"]
    geo, time = strata(specimens, cfg)
    distances = metadata_distances(specimens, cfg["geography_weight"], cfg["earth_radius_km"])
    plans = {n: plan_strategies(specimens, cfg, n, cfg["draws_per_stochastic_strategy"], "final")
             for n in cfg["expected_retained_sizes"]}
    selections, per_specimen, summaries, primary_expected = [], [], [], {}

    def score_arm(analysis, strategy, n, batches, expected, floor=minimum, penalty=False):
        label = dict(analysis=analysis, strategy=strategy, sample_size=n)
        scored = []
        require(len(batches) == len(expected["batches"]), f"Batch mismatch for {label}")
        for batch, raw_batch in zip(batches, expected["batches"], strict=True):
            require(batch.mode == raw_batch["mode"] and batch.seed == raw_batch["seed"]
                    and batch.label == raw_batch["label"] and len(batch.draws) == raw_batch["unique_subsets"]
                    and sum(d.count for d in batch.draws) == raw_batch["support_or_draw_count"], f"Draw audit failed for {label}")
            pool = geo[batch.label] if strategy == "geographic" else time[batch.label] if strategy == "chronological" else discovery
            draw_indices = defaultdict(list)
            if batch.mode == "monte_carlo":
                generator = random.Random(batch.seed)
                population = sorted(pool)
                for draw_index in range(1, raw_batch["support_or_draw_count"] + 1):
                    key = tuple(sorted(generator.sample(population, n)))
                    draw_indices[key].append(draw_index)
                require({ids: len(indices) for ids, indices in draw_indices.items()}
                        == {d.ids: d.count for d in batch.draws}, f"Draw order replay mismatch for {label}")
            for ordinal, draw in enumerate(batch.draws, 1):
                ids = draw.ids
                require(len(ids) == len(set(ids)) == n and set(ids) <= set(pool), f"Invalid selection for {label}")
                weight = batch.weight * draw.weight
                metrics, by_target = audit.score(ids, floor, strict, penalty)
                if analysis not in ("strict_overlap", "missing_as_mismatch"):
                    sid = f"{analysis}:{strategy}:{n}:{batch.label}:{ordinal:04d}"
                    metadata = mean([distances[a][b] for a, b in itertools.combinations(ids, 2)])
                    selections.append(dict(selection_id=sid, **label, stratum=batch.label, method=batch.mode, seed=batch.seed,
                                           monte_carlo_draw_indices=";".join(map(str, draw_indices.get(ids, ()))),
                                           multiplicity=draw.count, stratum_weight=batch.weight, within_stratum_weight=draw.weight,
                                           global_weight=weight, selected_ids=";".join(ids), metadata_pairwise_mean=metadata,
                                           heldout_mean_per_1000=scaled(metrics["mean_nearest"]),
                                           within_discovery_mean_per_1000=scaled(metrics["within_discovery_mean_nearest"])))
                for key, row in by_target.items():
                    row["analysis_score_per_1000"] = row.get("penalized_per_1000" if penalty else "nearest_per_1000")
                    if analysis not in ("strict_overlap", "missing_as_mismatch"):
                        per_specimen.append(dict(row_kind="scored_selection", selection_id=sid, **label,
                                                 specimen_id=key, locality_block=blocks[key], **row))
                scored.append((metrics, by_target, weight, batch, draw))
        summary, expected_scores, mcse = describe_arm(scored, expected, label, per_specimen, blocks)
        summaries.append(dict(**label, mcse_per_1000=scaled(mcse), metrics=summary,
                              unique_stratum_subsets=sum(len(batch.draws) for batch in batches)))
        return expected_scores

    for n, algorithms in plans.items():
        primary_expected[n] = {name: score_arm("primary", name, n, batches, result["strategies"][str(n)][name])
                               for name, batches in algorithms.items()}
    score_arm("benchmark", "full_discovery", len(discovery), [deterministic_batch("full_discovery", discovery)], result["full_discovery"])
    for label, floor, penalty in (("strict_overlap", strict, False), ("missing_as_mismatch", minimum, True)):
        for name, batches in plans[size].items():
            score_arm(label, name, size, batches, result["sensitivity_at_primary_size"][label]["strategies"][name], floor, penalty)

    def record_alternative(analysis, label, ids, engine_mean):
        actual, by_target = audit.score(ids, minimum, strict)
        close(actual["mean_nearest"], engine_mean, f"{analysis}:{label}")
        sid = f"{analysis}:metadata_maximin:{size}:{label}"
        prefix = dict(selection_id=sid, analysis=analysis, strategy="metadata_maximin", sample_size=size)
        selections.append(dict(**prefix, stratum=label, method="deterministic_sensitivity", multiplicity=1, selected_ids=";".join(ids),
                               metadata_pairwise_mean=mean([distances[a][b] for a, b in itertools.combinations(ids, 2)]),
                               heldout_mean_per_1000=scaled(actual["mean_nearest"]),
                               within_discovery_mean_per_1000=scaled(actual["within_discovery_mean_nearest"])))
        per_specimen.extend(dict(row_kind="scored_selection", **prefix, specimen_id=key, locality_block=blocks[key],
                                 **values, analysis_score_per_1000=values.get("nearest_per_1000")) for key, values in by_target.items())

    start = medoid(distances)
    for label, values in result["alternate_maximin_starts"].items():
        ids = tuple(sorted(farthest_first(distances, label, size)))
        require(label != start and list(ids) == values["selected"], "Alternate start selection differs")
        record_alternative("alternate_start", label, ids, values["mean_nearest"])
    for weight, values in result["alternate_geography_weights"].items():
        alternative = metadata_distances(specimens, float(weight), cfg["earth_radius_km"])
        ids = tuple(sorted(farthest_first(alternative, medoid(alternative), size)))
        require(list(ids) == values["selected"], "Alternate weight selection differs")
        record_alternative("alternate_weight", weight, ids, values["mean_nearest"])

    paired = {}
    for n, expected in primary_expected.items():
        pair_keys = [(name, "random") for name in STRATEGIES if name != "random"]
        pair_keys.extend(("metadata_maximin", name) for name in ("geographic", "chronological"))
        paired[str(n)] = {}
        for a, b in pair_keys:
            contrast = block_contrast(expected[a], expected[b], blocks)
            paired[str(n)][f"{a}_minus_{b}"] = contrast
            if a == "metadata_maximin":
                expected_delta = result["paired_metadata_minus_comparator"][str(n)][b]
                close(contrast["equal_block_per_1000"], scaled(expected_delta["equal_block_mean"]), f"blocks:{a}/{b}")
                for key, score in contrast["per_specimen_per_1000"].items():
                    close(score, scaled(expected_delta["per_specimen"][key]), f"paired:{key}")
            per_specimen.extend(dict(row_kind="paired_expected_difference", analysis="primary", strategy=a, comparator=b,
                                     sample_size=n, specimen_id=key, locality_block=blocks[key], delta_per_1000=value)
                                for key, value in contrast["per_specimen_per_1000"].items())

    predictors = {"metadata_pairwise_mean": 0.1, "within_discovery_mean_per_1000": 1.0}
    exploratory = {}
    for n in plans:
        primary = [r for r in selections if r["analysis"] == "primary" and r["sample_size"] == n]
        exploratory[str(n)] = {"pooled_equal_arm": {x: association(primary, x, scale) for x, scale in predictors.items()}}
        if n == size:
            exploratory[str(n)]["by_strategy"] = {
                name: {x: association([r for r in primary if r["strategy"] == name], x, scale) for x, scale in predictors.items()}
                for name in STRATEGIES
            }

    rows = []
    baseline = {(r["analysis"], r["sample_size"]): r["metrics"]["mean_nearest"]["mean"]
                for r in summaries if r["strategy"] == "random"}
    for payload in summaries:
        metrics = payload["metrics"]
        estimate = metrics["mean_nearest"]["mean"]
        random_ref = baseline.get((payload["analysis"], payload["sample_size"]))
        row = {key: value for key, value in payload.items() if key != "metrics"}
        row.update(delta_vs_random_per_1000=scaled(estimate - random_ref) if random_ref is not None else None,
                   relative_vs_random_percent=100 * (estimate / random_ref - 1) if random_ref else None)
        for field in DISTANCE_FIELDS:
            row.update((f"{field}_{metric}_per_1000", scaled(value)) for metric, value in metrics[field].items())
        row.update((field, metrics[field]["mean"]) for field in OTHER_FIELDS)
        rows.append(row)
    require(len({row["selection_id"] for row in selections}) == len(selections), "Repeated selection record identifiers")
    scored_rows = [row for row in per_specimen if row["row_kind"] == "scored_selection"]
    require(len(scored_rows) == len(selections) * len(holdout), "Incomplete specimen evaluation")
    raw["derived_analysis"] = {
        "units": "Mismatch counts per 1,000 callable core sites unless indicated otherwise",
        "summaries": rows, "paired_contrasts": paired, "exploratory_associations": exploratory,
        "audit": {"selection_records": len(selections), "scored_specimen_records": len(scored_rows),
                  "holdout_missing_core_positions": {key: audit.length - value for key, value in audit.calls.items()},
                  "distinct_fully_called_holdout_haplotypes": len(set(audit.target_strings.values())),
                  "independent_summary_reconciliation": "passed"},
    }
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "FINAL_RESULTS.json", raw)
    write_csv(output / "FINAL_RESULTS.csv", rows)
    write_csv(output / "SPECIMEN_LEVEL_RESULTS.csv", per_specimen)
    write_csv(output / "SELECTION_MANIFEST.csv", selections)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    export(args.engine, args.output)
