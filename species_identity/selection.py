"""Strategy planning uses only discovery specimen IDs, geography and ages."""

import hashlib
import itertools
import math
import random
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass

from .panel import Specimen


@dataclass(frozen=True)
class Draw:
    ids: tuple[str, ...]
    weight: float
    count: int


@dataclass(frozen=True)
class Batch:
    label: str
    weight: float
    mode: str
    seed: int | None
    draws: tuple[Draw, ...]


def great_circle_km(lat_a, lon_a, lat_b, lon_b, radius=6371.0088) -> float:
    phi_a, phi_b = math.radians(lat_a), math.radians(lat_b)
    delta_lon = math.radians((lon_b - lon_a + 180) % 360 - 180)
    hav = math.sin((phi_b - phi_a) / 2) ** 2 + math.cos(phi_a) * math.cos(phi_b) * math.sin(delta_lon / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(min(1.0, max(0.0, hav))))


def cohort_ids(specimens: list[Specimen]) -> tuple[str, ...]:
    ids = tuple(sorted(specimen.id for specimen in specimens))
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("Selection requires a nonempty cohort with unique specimen IDs")
    return ids


def strata(specimens: list[Specimen], config: dict) -> tuple[dict, dict]:
    geo_bounds = config["longitude_boundaries_degrees"]
    age_bounds = config["age_boundaries_cal_bp"]
    geo = {f"longitude_{i}": [] for i in range(len(geo_bounds) + 1)}
    time = {f"age_{start}_{end}": [] for start, end in zip(age_bounds, age_bounds[1:])}
    for specimen in specimens:
        if specimen.region == config["geographic_region_code"]:
            geo[f"longitude_{bisect_right(geo_bounds, specimen.longitude)}"].append(specimen.id)
        i = bisect_right(age_bounds, specimen.age) - 1
        if not 0 <= i < len(age_bounds) - 1:
            raise ValueError(f"Specimen outside the age frame: {specimen.id}")
        time[f"age_{age_bounds[i]}_{age_bounds[i+1]}"].append(specimen.id)
    return geo, time


def feasible_sizes(specimens: list[Specimen], config: dict) -> list[int]:
    ids = cohort_ids(specimens)
    geo, time = strata(specimens, config)
    maximum = min(map(len, (ids, *geo.values(), *time.values())))
    return [size for size in config["candidate_sample_sizes"] if 1 <= size <= maximum]


def stable_seed(master: int, *labels: str) -> int:
    payload = "\x00".join((str(master), *labels)).encode()
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "big")


def sample_batch(label: str, pool, size: int, budget: int, seed: int, weight: float = 1.0) -> Batch:
    pool = tuple(sorted(pool))
    if not 1 <= size <= len(pool) or len(pool) != len(set(pool)) or budget < 1:
        raise ValueError("Infeasible sample size, duplicate pool IDs or invalid draw budget")
    count = math.comb(len(pool), size)
    if count <= budget:
        draws = tuple(Draw(ids, 1 / count, 1) for ids in itertools.combinations(pool, size))
        return Batch(label, weight, "deterministic" if count == 1 else "exact", None, draws)
    rng = random.Random(seed)
    outcomes = Counter(tuple(sorted(rng.sample(pool, size))) for _ in range(budget))
    draws = tuple(Draw(ids, n / budget, n) for ids, n in sorted(outcomes.items()))
    return Batch(label, weight, "monte_carlo", seed, draws)


def metadata_distances(specimens: list[Specimen], geography_weight: float, radius: float) -> dict[str, dict[str, float]]:
    if not 0 <= geography_weight <= 1 or radius <= 0:
        raise ValueError("Invalid geography weight or Earth radius")
    ids = cohort_ids(specimens)
    by_id = {specimen.id: specimen for specimen in specimens}
    geo = {a: {b: great_circle_km(by_id[a].latitude, by_id[a].longitude,
                                  by_id[b].latitude, by_id[b].longitude, radius) for b in ids} for a in ids}
    diameter = max(max(row.values()) for row in geo.values())
    times = [specimen.age for specimen in specimens]
    age_span = max(times) - min(times)
    return {
        a: {b: geography_weight * geo[a][b] / (diameter or 1)
            + (1 - geography_weight) * abs(by_id[a].age - by_id[b].age) / (age_span or 1) for b in ids}
        for a in ids
    }


def medoid(distances: dict[str, dict[str, float]]) -> str:
    return min(distances, key=lambda id_: (round(math.fsum(distances[id_].values()), 12), id_))


def farthest_first(distances: dict[str, dict[str, float]], start: str, size: int) -> tuple[str, ...]:
    if start not in distances or not 1 <= size <= len(distances):
        raise ValueError("Invalid farthest-first starting specimen or sample size")
    selected = [start]
    remaining = set(distances) - {start}
    while len(selected) < size:
        next_id = min(remaining, key=lambda id_: (-round(min(distances[id_][s] for s in selected), 12), id_))
        selected.append(next_id)
        remaining.remove(next_id)
    return tuple(selected)


def deterministic_batch(label: str, ids) -> Batch:
    return Batch(label, 1.0, "deterministic", None, (Draw(tuple(sorted(ids)), 1.0, 1),))


def plan_strategies(specimens: list[Specimen], config: dict, size: int, budget: int, namespace: str) -> dict[str, list[Batch]]:
    if size not in feasible_sizes(specimens, config) or not 1 <= budget <= 1000:
        raise ValueError("Sample size or repetition budget is infeasible for the shared design")
    ids = cohort_ids(specimens)
    geo, time = strata(specimens, config)
    seed = config["master_seed"]
    plans = {"random": [sample_batch("all_discovery", ids, size, budget,
                                     stable_seed(seed, namespace, str(size), "random"))]}
    for strategy, groups in (("geographic", geo), ("chronological", time)):
        if budget < len(groups):
            raise ValueError("Budget must permit a draw in every concentrated stratum")
        share, extra = divmod(budget, len(groups))
        plans[strategy] = [
            sample_batch(label, groups[label], size, share + (index < extra),
                         stable_seed(seed, namespace, str(size), strategy, label), 1 / len(groups))
            for index, label in enumerate(sorted(groups))
        ]
    distances = metadata_distances(specimens, config["geography_weight"], config["earth_radius_km"])
    plans["metadata_maximin"] = [deterministic_batch("medoid", farthest_first(distances, medoid(distances), size))]
    return plans
