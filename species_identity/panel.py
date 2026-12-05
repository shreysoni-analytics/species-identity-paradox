"""Freeze specimen identities and load only explicitly requested sequences."""

import csv
import gzip
import hashlib
import json
import math
import re
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path


@dataclass(frozen=True)
class Specimen:
    id: str
    latitude: float
    longitude: float
    age: float
    region: str

    def __post_init__(self):
        if not self.id or not self.region or not (
            -90 <= self.latitude <= 90 and -180 <= self.longitude <= 180
            and math.isfinite(self.age) and self.age > 0
        ):
            raise ValueError(f"Missing or invalid selection metadata for {self.id!r}")


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_hash(path: Path, expected: str) -> None:
    if sha256(path) != expected:
        raise ValueError(f"Checksum mismatch for {path}")


def block_map(blocks: dict[str, list[str]]) -> dict[str, str]:
    assignment = {}
    for name, ids in blocks.items():
        if not ids:
            raise ValueError(f"Empty locality block: {name}")
        for id_ in ids:
            if id_ in assignment:
                raise ValueError(f"Specimen occurs in multiple blocks: {id_}")
            assignment[id_] = name
    return assignment


def identity_keys(row: dict) -> set[tuple[str, str]]:
    keys = {("specimen", row["specimen_key"]), ("header", row["fasta_header"])}
    if row["duplicate_group"]:
        keys.add(("duplicate", row["duplicate_group"]))
    for field in ("panel_accession", "primary_accession", "refseq_source_accession"):
        if row[field]:
            keys.add(("accession", re.sub(r"\.\d+$", "", row[field].strip().upper())))
    return keys


def check_unique_specimens(rows: list[dict]) -> None:
    seen = set()
    for row in rows:
        keys = identity_keys(row)
        if seen & keys:
            raise ValueError(f"Duplicate specimen, header or accession: {row['specimen_key']}")
        seen.update(keys)


def eligible_rows(path: Path, config: dict) -> dict[str, list[dict]]:
    discovery_ids = config["discovery_ids"]
    holdout_ids = list(block_map(config["holdout_blocks"]))
    if len(set(discovery_ids + holdout_ids)) != len(discovery_ids) + len(holdout_ids):
        raise ValueError("Duplicate or overlapping specimen IDs in the configured partitions")
    groups = {"discovery": [], "holdout": []}
    lower, *_, upper = config["age_boundaries_cal_bp"]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            region = row["region_code"]
            if region not in {"EU", "RU", "US"} or row["exclude_as_duplicate"].lower() == "true":
                continue
            taxonomy = row["taxonomy_as_published"]
            if taxonomy != "M. primigenius" and (taxonomy or row["genbank_taxon"] != "Mammuthus primigenius"):
                continue
            try:
                age = float(row["intcal20_cal_bp"])
            except ValueError:
                continue
            length = int(row["sequence_length"])
            if not lower <= age < upper or length != config["alignment_length"]:
                continue
            if Decimal(row["called_bases"]) < length * Decimal(str(config["minimum_whole_alignment_call_fraction"])):
                continue
            as_specimen(row)
            groups["holdout" if region == "US" else "discovery"].append(row)
    check_unique_specimens(groups["discovery"] + groups["holdout"])
    for group, ids in (("discovery", discovery_ids), ("holdout", holdout_ids)):
        groups[group].sort(key=lambda row: row["specimen_key"])
        if [row["specimen_key"] for row in groups[group]] != sorted(ids):
            raise ValueError(f"Audited IDs do not match the frozen {group} partition")
    return groups


def as_specimen(row: dict) -> Specimen:
    try:
        return Specimen(row["specimen_key"], float(row["latitude"]), float(row["longitude"]),
                        float(row["intcal20_cal_bp"]), row["region_code"])
    except ValueError as error:
        raise ValueError(f"Invalid numeric metadata for {row['specimen_key']}") from error


def load_sequences(path: Path, allowed: dict[str, str], length: int,
                   reference_accession: str | None = None) -> dict[str, bytes]:
    """Read allowlisted records only. Skip sequence lines of every other record."""
    with path.open("rb") as probe:
        compressed = probe.read(2) == b"\x1f\x8b"
    opening = gzip.open if compressed else open
    sequences: dict[str, bytearray] = {}
    current = None
    with opening(path, "rb") as stream:
        for line in stream:
            if line.startswith(b">"):
                header = line[1:].strip().decode("utf-8")
                current = allowed.get(header)
                if reference_accession and header.split(maxsplit=1)[0] == reference_accession:
                    current = "__reference__"
                if current is not None:
                    if current in sequences:
                        raise ValueError(f"Repeated FASTA record: {current}")
                    sequences[current] = bytearray()
            elif current is not None:
                sequences[current].extend(line.strip().upper())
    expected = set(allowed.values())
    if reference_accession:
        expected.add("__reference__")
    if expected != sequences.keys() or any(len(seq) != length for seq in sequences.values()):
        raise ValueError("Missing allowlisted FASTA records or unexpected alignment length")
    return {id_: bytes(seq) for id_, seq in sequences.items()}


def fasta_labels(rows: list[dict]) -> dict[str, str]:
    return {row["fasta_header"]: row["specimen_key"] for row in rows}


def reference_columns(ref: bytes, config: dict) -> tuple[int, ...]:
    coordinate_columns = tuple(i for i, base in enumerate(ref) if base != ord("-"))
    if len(coordinate_columns) != config["reference_length"]:
        raise ValueError("Unexpected ungapped reference length")
    coords = [pos for start, end in config["reference_intervals_inclusive"] for pos in range(start, end + 1)]
    if not coords or coords != sorted(set(coords)) or not 1 <= coords[0] <= coords[-1] <= len(coordinate_columns):
        raise ValueError("Reference intervals must be non-overlapping, ordered and in bounds")
    return tuple(coordinate_columns[pos - 1] for pos in coords)


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
