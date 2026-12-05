"""Audit the saved Phase 4 results without loading sequences or the frozen engine."""

import argparse
import csv
import gzip
import hashlib
import json
import math
import statistics
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path


ARMS = ("random", "geographic", "chronological", "metadata_maximin")


def records(root, name):
    with (root / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def checked(actual, expected, context):
    if not math.isclose(float(actual), float(expected), rel_tol=1e-11, abs_tol=2e-11):
        raise ValueError(f"{context} differs: {actual} vs {expected}")


def average(values):
    values = list(values)
    return sum(values) / len(values)


def contrast(a, b):
    return {"absolute_per_1000": float(a - b), "percent_vs_comparator": float(100 * (a / b - 1))}


def weighted_association(rows, x_index, increment):
    total = math.fsum(x[0] for x in rows)
    avg_x = math.fsum(r[0] * r[x_index] for r in rows) / total
    avg_y = math.fsum(r[0] * r[1] for r in rows) / total
    xx = math.fsum(r[0] * (r[x_index] - avg_x) ** 2 for r in rows)
    yy = math.fsum(r[0] * (r[1] - avg_y) ** 2 for r in rows)
    xy = math.fsum(r[0] * (r[x_index] - avg_x) * (r[1] - avg_y) for r in rows)
    return {"r": xy / math.sqrt(xx * yy) if xx and yy else None,
            "slope_per_increment": increment * xy / xx if xx else None}


def score_distribution(values, mean, monte_carlo, stratum_count):
    ordered = sorted((score, weight) for weight, score, *_ in values)
    quantiles = {}
    for percentile in (0, 5, 25, 50, 75, 95, 100):
        accumulated = F(0)
        for score, weight in ordered:
            accumulated += weight
            if accumulated >= F(percentile, 100):
                quantiles[f"p{percentile:02}"] = float(score)
                break
    variance = math.fsum(float(weight * (score - mean)**2) for score, weight in ordered)
    mc_variance = 0.0
    for draws in monte_carlo.values():
        count = sum(multiplicity for _, multiplicity in draws)
        center = sum(score * multiplicity for score, multiplicity in draws) / count
        sample_variance = sum(multiplicity * (score - center)**2 for score, multiplicity in draws) / (count - 1)
        mc_variance += float(sample_variance / (count * stratum_count**2))
    return {**quantiles, "sd": math.sqrt(variance), "mcse": math.sqrt(mc_variance)}


def audit(root):
    manifest = records(root, "SELECTION_MANIFEST.csv")
    specimen_rows = records(root, "SPECIMEN_LEVEL_RESULTS.csv")
    final = json.loads((root / "FINAL_RESULTS.json").read_text(encoding="utf-8"))
    pilot = json.loads((root / "PILOT_RESULTS.json").read_text(encoding="utf-8"))
    cfg = json.loads((root / "EXPERIMENT_CONFIG.json").read_text(encoding="utf-8"))
    final_csv = {(r["analysis"], int(r["sample_size"]), r["strategy"]): r for r in records(root, "FINAL_RESULTS.csv")}
    blocks = {specimen: block for block, ids in cfg["holdout_blocks"].items() for specimen in ids}
    primary = {r["selection_id"]: r for r in manifest if r["analysis"] in ("primary", "benchmark")}
    group_size, group_weights, scores, exact, overlaps = defaultdict(int), defaultdict(set), defaultdict(dict), defaultdict(dict), {}
    for r in primary.values():
        group = (r["analysis"], int(r["sample_size"]), r["strategy"])
        ids = r["selected_ids"].split(";")
        if len(ids) != group[1] or len(set(ids)) != group[1] or set(ids) - set(cfg["discovery_ids"]):
            raise ValueError(f"Invalid selection {r['selection_id']}")
        group_size[group, r["stratum"]] += int(r["multiplicity"])
        group_weights[group].add(r["stratum"])
    for row in specimen_rows:
        sid, target = row["selection_id"], row["specimen_id"]
        if row["row_kind"] != "scored_selection" or sid not in primary:
            continue
        called = int(row["called_core_bases"])
        if (target in scores[sid] or row["locality_block"] != blocks[target]
                or called + int(row["missing_core_bases"]) != 13299 or not 12635 <= called <= 13299
                or row["eligible"] != "1" or row["strict_eligible"] != "1"):
            raise ValueError(f"Invalid scoring row {sid}/{target}")
        if overlaps.setdefault(target, called) != called:
            raise ValueError(f"Inconsistent denominator for {target}")
        scores[sid][target] = F(1000 * int(row["nearest_mismatch_count"]), called)
        checked(scores[sid][target], row["nearest_per_1000"], f"{sid}/{target}")
        if (row["exact_eligible"] == "1") != (called == 13299):
            raise ValueError("Exact-match eligibility differs from callability")
        if called == 13299:
            exact[sid][target] = scores[sid][target] == 0
            if exact[sid][target] != (row["exact_match"] == "1"):
                raise ValueError("Stored exact-match result differs from mismatch count")
    arms, vectors, pools = defaultdict(list), defaultdict(lambda: defaultdict(F)), defaultdict(list)
    monte_carlo = defaultdict(lambda: defaultdict(list))
    penalties = defaultdict(F)
    for sid, r in primary.items():
        if set(scores[sid]) != set(blocks):
            raise ValueError(f"Incomplete specimen coverage for {sid}")
        group = (r["analysis"], int(r["sample_size"]), r["strategy"])
        w = F(int(r["multiplicity"]), group_size[group, r["stratum"]] * len(group_weights[group]))
        checked(w, r["global_weight"], f"{sid} weight")
        vector = scores[sid]
        central = average(vector.values())
        checked(central, r["heldout_mean_per_1000"], sid)
        if r["method"] == "monte_carlo":
            monte_carlo[group][r["stratum"]].append((central, int(r["multiplicity"])))
        arms[group].append((w, central, statistics.median(vector.values()), max(vector.values()), sum(exact[sid].values()),
                            F(r["within_discovery_mean_per_1000"])))
        pools[group].append((float(w), float(central), float(r["metadata_pairwise_mean"]),
                             float(r["within_discovery_mean_per_1000"])))
        if group[:2] == ("primary", 5):
            penalties[group[2]] += w * average((value * overlaps[k] + 1000 * (13299 - overlaps[k])) / 13299
                                               for k, value in vector.items())
        for key, value in vector.items():
            vectors[group][key] += w * value
    metrics, distributions = {}, {}
    for group, rows in arms.items():
        if sum(row[0] for row in rows) != 1:
            raise ValueError(f"Weights do not sum to one for {group}")
        values = [sum(row[0] * row[i] for row in rows) for i in range(1, 6)]
        metrics[group] = values
        cols = ("mean_nearest_mean_per_1000", "median_nearest_mean_per_1000", "worst_nearest_mean_per_1000",
                "exact_matches", "within_discovery_mean_nearest_mean_per_1000")
        for col, value in zip(cols, values, strict=True):
            checked(value, final_csv[group][col], f"{group} {col}")
        if group[0] == "primary":
            distribution = score_distribution(rows, values[0], monte_carlo[group], len(group_weights[group]))
            for name, value in distribution.items():
                column = {"mcse": "mcse_per_1000", "sd": "mean_nearest_spread_sd_per_1000"}.get(
                    name, f"mean_nearest_{name}_per_1000")
                checked(value, final_csv[group][column], f"{group} {column}")
            distributions.setdefault(str(group[1]), {})[group[2]] = distribution
    for name, penalty in penalties.items():
        checked(penalty, final_csv["missing_as_mismatch", 5, name]["mean_nearest_mean_per_1000"], f"penalty {name}")
        checked(metrics["primary", 5, name][0], final_csv["strict_overlap", 5, name]["mean_nearest_mean_per_1000"],
                f"strict overlap {name}")
    # Verify the archives' specimen-level and block-level estimands independently.
    per_size, paired, probabilities, proxies = {}, {}, {}, {}
    for size in (2, 3, 5):
        key = lambda strategy: ("primary", size, strategy)
        ref = metrics[key("random")][0]
        per_size[str(size)] = {a: dict(zip(("mean", "median", "worst", "exact_matches", "within"),
                                          map(float, metrics[key(a)]), strict=True),
                                      **contrast(metrics[key(a)][0], ref)) for a in ARMS}
        for a in ARMS:
            checked(per_size[str(size)][a]["percent_vs_comparator"],
                    final_csv[key(a)]["relative_vs_random_percent"], f"relative {size}/{a}")
        delta = {name: vectors[key("metadata_maximin")][name] - vectors[key("random")][name] for name in blocks}
        by_block = {b: average(d for k, d in delta.items() if blocks[k] == b) for b in sorted(set(blocks.values()))}
        omission = {b: float(average(d for k, d in delta.items() if blocks[k] != b)) for b in by_block}
        expected = final["derived_analysis"]["paired_contrasts"][str(size)]["metadata_maximin_minus_random"]
        for name, value in delta.items():
            checked(value, expected["per_specimen_per_1000"][name], f"paired {size}/{name}")
        for b, value in omission.items():
            checked(value, expected["leave_one_block_out_per_1000"][b], f"omission {size}/{b}")
        paired[str(size)] = {"wins": sum(x < 0 for x in delta.values()), "ties": sum(x == 0 for x in delta.values()),
                             "losses": sum(x > 0 for x in delta.values()), "equal_block": float(average(by_block.values())),
                             "omission": omission, "per_specimen": {k: float(v) for k, v in delta.items()}}
        point = metrics[key("metadata_maximin")][0]
        probabilities[str(size)] = {a: float(sum(w for w, y, *_ in arms[key(a)] if y < point)) for a in ARMS[:-1]}
        pooled = [r for a in ARMS for r in pools[key(a)]]
        proxies[str(size)] = {"metadata": weighted_association(pooled, 2, .1), "within": weighted_association(pooled, 3, 1)}
        for predictor, label in (("metadata", "metadata_pairwise_mean"), ("within", "within_discovery_mean_per_1000")):
            saved = final["derived_analysis"]["exploratory_associations"][str(size)]["pooled_equal_arm"][label]
            checked(proxies[str(size)][predictor]["r"], saved["weighted_pearson_r"], f"association {size}/{predictor}")
            checked(proxies[str(size)][predictor]["slope_per_increment"], saved["slope_per_predictor_increment"], f"slope {size}/{predictor}")
    first = metrics[("primary", 2, "metadata_maximin")][0]
    random_five = arms[("primary", 5, "random")]
    distribution = {relation: float(sum(w for w, y, *_ in random_five if compare(y, first)))
                    for relation, compare in (("better", lambda a, b: a < b), ("equal", lambda a, b: a == b),
                                              ("worse", lambda a, b: a > b))}
    delta5 = paired["5"]["per_specimen"]
    internal = {}
    for fold, data in pilot["folds"].items():
        internal[fold] = {}
        for size in (2, 3, 5):
            strategies = data["strategies"][str(size)]
            estimates = {a: 1000 * average(strategies[a]["per_target_expected"].values()) for a in ARMS}
            for a, value in estimates.items():
                checked(value, 1000 * strategies[a]["metrics"]["mean_nearest"]["mean"], f"pilot {fold}/{size}/{a}")
            internal[fold][str(size)] = {**estimates, "maximin_minus_random": estimates["metadata_maximin"] - estimates["random"]}
    complete = sorted(k for k, v in overlaps.items() if v == 13299)
    eligible_distinct = final["derived_analysis"]["audit"]["distinct_fully_called_holdout_haplotypes"]
    if not all(d["metadata_maximin"]["mean"] < min(d[a]["mean"] for a in ARMS[:-1]) for d in per_size.values()):
        raise ValueError("Expected direction across all sizes did not reproduce")
    return {
        "method": "Exact rational recomputation from saved mismatch counts, callability and subset multiplicities; no sequence data or experiment engine",
        "per_size": per_size, "primary_distributions": distributions, "paired_maximin_random": paired,
        "n5_sep66_share_percent": 100 * delta5["SEP66"] / math.fsum(delta5.values()),
        "n5_without_sep66": average(v for k, v in delta5.items() if k != "SEP66"),
        "two_maximin_versus_five_random": {"maximin": float(first), "random_expected": per_size["5"]["random"]["mean"],
                                            **contrast(first, metrics[("primary", 5, "random")][0]), "random_draw_mass": distribution},
        "comparator_draw_mass_beating_maximin": probabilities,
        "benchmark": dict(zip(("mean", "median", "worst", "exact_matches", "within"),
                                map(float, metrics[("benchmark", 38, "full_discovery")]), strict=True)),
        "overlap_by_specimen": overlaps, "exact_eligible_specimens": complete,
        "missing_as_mismatch_n5": {arm: float(value) for arm, value in penalties.items()},
        "distinct_exact_eligible_haplotypes_reported_by_engine": eligible_distinct,
        "distinct_haplotype_note": "Distinct identities cannot be reconstructed from mismatch counts; eligible specimen IDs and exact matches are independently checked.",
        "internal_pilot": internal, "proxy_correlations": proxies, "audited_primary_and_benchmark_subsets": len(primary),
        "audited_specimen_scores": sum(map(len, scores.values())),
        "file_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in (
            "FINAL_RESULTS.json", "FINAL_RESULTS.csv", "SELECTION_MANIFEST.csv", "SPECIMEN_LEVEL_RESULTS.csv", "PILOT_RESULTS.json", "EXPERIMENT_CONFIG.json")},
    }


def verify_alignment(root, audit_result):
    """Confirm exact haplotype eligibility and identity against the frozen archive."""
    config = json.loads((root / "EXPERIMENT_CONFIG.json").read_text(encoding="utf-8"))
    panel = json.loads((root / "FROZEN_PANEL.json").read_text(encoding="utf-8"))
    archive = root / config["alignment_path"]
    with archive.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    if digest != config["alignment_sha256"] or digest != panel["alignment_sha256"]:
        raise ValueError("The alignment digest does not match the frozen inputs")

    discovery = panel["discovery"]
    holdout = panel["holdout_metadata_only"]
    headers = {row["fasta_header"]: row["specimen_key"] for row in discovery + holdout}
    sequences = {}
    current = None
    with gzip.open(archive, "rt", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line.startswith(">"):
                current = headers.get(line[1:])
                if current is not None:
                    if current in sequences:
                        raise ValueError(f"Repeated alignment header for {current}")
                    sequences[current] = []
            elif current is not None:
                sequences[current].append(line)
    if set(sequences) != set(headers.values()):
        raise ValueError("Alignment headers do not match the frozen specimen roster")

    ranges = panel["discovery_core_alignment_ranges_zero_based_half_open"]
    core = {}
    for name, lines in sequences.items():
        sequence = "".join(lines).upper()
        if len(sequence) != config["alignment_length"]:
            raise ValueError(f"Invalid alignment length for {name}")
        core[name] = "".join(sequence[start:end] for start, end in ranges)
    if any(len(sequence) != panel["discovery_core_bases"] for sequence in core.values()):
        raise ValueError("Extracted core differs from the frozen length")
    calls = set("ACGT")
    discovery_haplotypes = {core[row["specimen_key"]] for row in discovery}
    if any(set(sequence) - calls for sequence in discovery_haplotypes):
        raise ValueError("A discovery haplotype is incomplete on the callable core")
    eligible = {row["specimen_key"]: core[row["specimen_key"]] for row in holdout
                if set(core[row["specimen_key"]]) <= calls}
    distinct = set(eligible.values())
    matches = sum(sequence in discovery_haplotypes for sequence in eligible.values())
    if sorted(eligible) != audit_result["exact_eligible_specimens"]:
        raise ValueError("Exact identity eligibility differs between the archive and outcomes")
    checked(len(distinct), audit_result["distinct_exact_eligible_haplotypes_reported_by_engine"],
            "distinct eligible haplotypes")
    checked(matches, audit_result["benchmark"]["exact_matches"], "exact matches to discovery")
    return len(eligible), len(distinct), matches


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--output", type=Path, default=Path("INDEPENDENT_AUDIT.json"))
    parser.add_argument("--verify-alignment", action="store_true",
                        help="Also verify exact haplotype identities from the frozen archive")
    args = parser.parse_args()
    payload = audit(args.root)
    if args.verify_alignment:
        eligible, distinct, matches = verify_alignment(args.root, payload)
        print(f"Alignment confirms {eligible} exact-eligible specimens, {distinct} distinct haplotypes, and {matches} matches")
    args.output.write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Audited {payload['audited_specimen_scores']:,} observed scores and wrote {args.output}")
