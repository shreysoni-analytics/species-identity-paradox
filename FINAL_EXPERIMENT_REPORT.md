# The Species Identity Paradox — final mitochondrial holdout experiment

**Metadata-only maximin had the lowest mean mismatch at all three frozen sample sizes.** At the primary size of five, its mean was **4.160 mismatches per 1,000 callable sites**, compared with **4.528** for uniform random, **4.786** for geographically concentrated sampling and **4.584** for chronologically concentrated sampling. The reduction versus random was **0.369 per 1,000 sites, or 8.14%**. These figures describe the sampled Late Pleistocene maternal-lineage panel.

## Frozen experiment and main results

The approved engine used 38 Eurasian discovery specimens, 11 North American holdout specimens, a 13,299-position discovery-defined callable core and equal sample sizes of 2, 3 and 5. Maximin used only specimen coordinates and calibrated ages. The predeclared medoid, normalization, weights, thresholds, endpoints and seed were unchanged. The full pool of 38 discovery specimens was scored as a separate reference benchmark.

| Selected specimens | Uniform random | Geographic | Chronological | Metadata maximin | Maximin versus random |
|---:|---:|---:|---:|---:|---:|
| 2 | 4.954 | 4.963 | 5.185 | **4.289** | −13.42% |
| 3 | 4.696 | 4.878 | 4.824 | **4.289** | −8.65% |
| 5 | 4.528 | 4.786 | 4.584 | **4.160** | −8.14% |

At n = 5, maximin was closer than random for **eight of 11** specimens and farther for three. Yukon specimen **SEP66** accounted for **88.5%** of the net paired advantage. Equal weighting of the five geographic blocks gave −0.277 per 1,000. Excluding Yukon reduced the contrast to **−0.035 per 1,000**, among leave-one-block-out results ranging from −0.501 to −0.035. The point estimate depends heavily on who is in the validation panel. A subset of random and chronological outcomes also scored better than the deterministic maximin selection. [Statistical analysis](STATISTICAL_ANALYSIS.md)

The result reverses the **unfavorable n = 5 pilot**. Maximin was farther from the withheld specimens than random by **0.272** and **0.565** per 1,000 in the two discovery-only folds. The pilot folds withheld Eurasian localities and used smaller, overlapping training pools. The final result measures transfer to North America under a different specimen distribution. Both outcomes are retained. [Preserved pilot report](PILOT_REPORT.md) · [Pilot versus final figure](figures/06_pilot_vs_final_holdout.svg)

## Coverage and benchmark

All 11 holdout specimens met both overlap thresholds. Comparable positions ranged from **12,642 to 13,299**, with five specimens missing at least one core call. Exact identity was evaluable for **six** specimens representing **six distinct haplotypes**. Every strategy and the full discovery pool matched **zero of six** exactly. The favorable nearest-distance result therefore comes from closer sequences without exact identity. The full-pool mean was **3.987 per 1,000**, and its worst nearest distance was **6.241**, equal to maximin’s worst nearest distance at n = 5. Maximin’s mean still exceeded the full-pool mean by **0.173** per 1,000.

## Exploratory proxy mismatch analysis

At n = 5, more dispersed metadata and better within-discovery genetic coverage both tracked better holdout representation. Equal-arm weighted Pearson correlations were **−0.808** for mean pairwise metadata distance and **+0.806** for within-discovery mean mismatch. For the latter, lower discovery mismatch went with lower holdout mismatch. The final-panel associations do not support a general separation between these proxies and holdout performance. The opposing pilot rankings and the concentration of the final effect in one specimen limit transfer of that interpretation. The same fossil records and holdout were reused across subsets, so these are descriptive associations with no causal or population-wide inference.

## Figures and evidence

| Figure | Vector SVG | PNG |
|---|---|---|
| 1. Strategies by sample size | [SVG](figures/01_strategy_by_size.svg) | [PNG](figures/01_strategy_by_size.png) |
| 2. Weighted sampling distributions | [SVG](figures/02_sampling_distributions.svg) | [PNG](figures/02_sampling_distributions.png) |
| 3. Paired specimen contrasts | [SVG](figures/03_specimen_paired_differences.svg) | [PNG](figures/03_specimen_paired_differences.png) |
| 4. Discovery coverage and metadata proxies | [SVG](figures/04_proxy_associations.svg) | [PNG](figures/04_proxy_associations.png) |
| 5. Full-pool benchmark | [SVG](figures/05_full_pool_benchmark.svg) | [PNG](figures/05_full_pool_benchmark.png) |
| 6. Pilot versus final holdout | [SVG](figures/06_pilot_vs_final_holdout.svg) | [PNG](figures/06_pilot_vs_final_holdout.png) |

The 14 original tests passed. Two final executions produced byte-identical scientific results, selection and specimen CSVs, and figure files. The complete evidence includes [final JSON](FINAL_RESULTS.json), [summary CSV](FINAL_RESULTS.csv), [specimen-level scores](SPECIMEN_LEVEL_RESULTS.csv), [selection manifest](SELECTION_MANIFEST.csv) and [reproducibility report](REPRODUCIBILITY_REPORT.md).

The cohort is archival, geographically clustered and limited to surviving sampled mitochondrial lineages. A linked maternal genome and 11 validation specimens cannot establish species-wide sampling performance, nuclear fixation or whole-genome reconstruction suitability. The experiment applies the reviewed sampling methods to this specific panel. The nuclear experiment remains NO-GO. No repository or result was published.
