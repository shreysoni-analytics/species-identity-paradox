"""Run from the workspace with `python -m species_identity`."""

import argparse
import json
from pathlib import Path

from .experiment import read_inputs, run_final, run_pilot
from .panel import write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("freeze", "pilot", "final"))
    parser.add_argument("--config", type=Path, default=Path("EXPERIMENT_CONFIG.json"))
    parser.add_argument("--manifest", type=Path, default=Path("FROZEN_PANEL.json"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--holdout-fasta", type=Path, help="Required only for the separate final run")
    args = parser.parse_args()
    if args.mode == "final" and (args.holdout_fasta is None or args.output is None):
        parser.error("final requires --holdout-fasta and --output")
    if args.mode != "final" and args.holdout_fasta is not None:
        parser.error("freeze and pilot cannot accept a holdout FASTA")
    if args.mode == "freeze" and args.output is not None:
        parser.error("freeze writes to --manifest")
    if args.output is not None and args.output.resolve() == args.manifest.resolve():
        parser.error("evaluation output must be separate from the frozen manifest")
    config, manifest, specimens, sequences, mask = read_inputs(args.config)
    root = args.config.resolve().parent
    destination = args.manifest if args.mode == "freeze" else (args.output or Path("PILOT_RESULTS.json"))
    input_paths = {args.config.resolve(), *((root / name).resolve() for name in config["audit_sha256"]),
                   (root / config["alignment_path"]).resolve()}
    if args.holdout_fasta is not None:
        input_paths.add(args.holdout_fasta.resolve())
    if destination.resolve() in input_paths:
        parser.error("output cannot replace an input or preserved audit file")
    if args.mode == "freeze":
        if args.manifest.exists() and json.loads(args.manifest.read_text(encoding="utf-8")) != manifest:
            raise ValueError("Existing frozen manifest differs from the current inputs")
        write_json(args.manifest, manifest)
        print(f"Frozen panel: {len(specimens)} discovery, {len(manifest['holdout_metadata_only'])} holdout metadata rows, "
              f"{manifest['discovery_core_bases']} callable positions")
        return
    if json.loads(args.manifest.read_text(encoding="utf-8")) != manifest:
        raise ValueError("Live inputs do not match the frozen manifest")
    if args.mode == "pilot":
        report = run_pilot(config, manifest, specimens, sequences, mask)
    else:
        report = run_final(config, manifest, specimens, sequences, mask, args.holdout_fasta)
    write_json(destination, report)
    print(f"{report['stage']}: wrote {destination}")


if __name__ == "__main__":
    main()
