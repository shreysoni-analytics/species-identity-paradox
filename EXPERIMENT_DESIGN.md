# Implementation and validation design

## Reproducible workspace layout

| File or module | Role |
|---|---|
| `EXPERIMENT_CONFIG.json` | Prespecified cohorts, seeds, strata, masks, weights, thresholds and expected feasible sizes. |
| `FROZEN_PANEL.json` | Verified source hashes, every included metadata row, coordinate intervals and exact discovery-only callable mask. Alignment offsets are zero-based half-open ranges. The mask SHA-256 hashes the compact JSON array of discovery-core intervals. |
| `species_identity/panel.py` | Validates audited eligibility and identity uniqueness across both partitions, verifies bytes and loads allowlisted FASTA records. |
| `species_identity/selection.py` | Plans weighted subsets using a restricted metadata type. Geographic and chronological concentrations retain one-third weight per fixed stratum. |
| `species_identity/scoring.py` | Builds a common-core distance table and aggregates strategy metrics, paired differences and locality-block sensitivity. |
| `species_identity/experiment.py` | Defines disjoint evaluation splits, runs the two discovery-only pilot folds, and provides a separate final entry point. |
| `tests/test_experiment.py` | Synthetic numerical, design, safety and end-to-end tests using Python `unittest`. |
| `PILOT_RESULTS.json` | Machine-readable internal results, including actual draw counts, seeds, supports, paired per-specimen differences and sensitivity output. |

Run from the workspace with Python 3.11 or newer. The runtime and tests use the standard library.

```powershell
python -B -m unittest discover -s tests -v
python -B -m species_identity freeze
python -B -m species_identity pilot
```

`freeze` verifies the SHA-256 of the original alignment and all six Phase 1 and 2 artifacts. It loads the reference and Eurasian sequences by exact FASTA header, then writes the audited North American metadata and a discovery-defined core. `pilot` checks the regenerated manifest against the frozen copy. It rejects any panel containing a North American sequence ID. The allowlist skips sequence payloads of unrequested records during the compressed file scan. Both modes leave the original files in place. No third-party tool or network access is needed once the audited inputs exist.

The final entry point exists for a separate run with an explicit `--holdout-fasta` path to the checksum-verified archive and an explicit `--output` path. It loads North American sequences into a separate evaluation mapping. The command was not run in Phase 3.

## Internal validation design

The pilot deliberately withholds two disjoint sets of Eurasian specimens by locality. The Bykovsky fold reserves nine specimens from the Bykovsky Peninsula and has 29 training specimens. The Pineyveem–Lyakhovsky fold reserves two Pineyveem River and four Bolshoy Lyakhovsky Island specimens, leaving 32 training specimens. These folds share training specimens. Report results by fold without treating the folds as independent studies. The 90-draw pilot budget allocates up to 30 per concentration band. All feasible sample sizes, all four strategies, the full-training-pool benchmark, and the n = 5 numerical and design sensitivities are evaluated in both folds. Cores and metadata normalizations are recomputed from each fold’s training specimens.

Primary metrics are averaged with the assigned subset weights. A concentrated strategy’s scored batch summary reports whether its outcomes were exhaustive, Monte Carlo, or a single deterministic subset. Draw-level standard deviations describe variation over the defined sampling strategy. Paired differences subtract the comparator’s expected target distance from maximin’s target distance. The code reports target-specific differences, a specimen-weighted average, an equal-block average and the results after leaving each block out. When the only block is omitted the result is undefined and is stored as JSON `null`.

The North American holdout has a different geographic distribution from either pilot fold. Pilot signs and effect sizes are workflow validation findings. They do not determine the final headline, thresholds or strategy choices. The final size-5 comparison will use the primary medoid start and the frozen 50/50 normalized weighting. All-start and alternate-weight outcomes are separately labeled and will not be used to select the most favorable variant.
