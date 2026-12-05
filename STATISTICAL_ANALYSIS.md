# Statistical analysis — frozen mitochondrial holdout

## Strategy estimates

All distance entries use **mismatches per 1,000 callable core positions**. Lower is better. Mean, median and worst nearest distance first summarize the 11 holdout distances for an individual selection. The displayed values then average those summaries over each strategy’s weighted selection distribution. “Within” is the mean nearest mismatch over all 38 discovery candidates, including selected specimens at zero distance. Relative differences use the mean for uniform random at the same sample size as the denominator.

| n | Strategy | Mean nearest | Δ vs. random | Relative Δ | Median nearest | Worst nearest | Within |
|---:|---|---:|---:|---:|---:|---:|---:|
| 2 | Uniform random | 4.954 | 0.000 | 0.00% | 4.638 | 11.353 | 2.711 |
| 2 | Geographic | 4.963 | +0.009 | +0.18% | 4.561 | 12.107 | 2.724 |
| 2 | Chronological | 5.185 | +0.231 | +4.65% | 4.860 | 11.650 | 3.013 |
| 2 | Metadata maximin | 4.289 | −0.665 | −13.42% | 4.229 | 6.993 | 2.028 |
| 3 | Uniform random | 4.696 | 0.000 | 0.00% | 4.428 | 10.577 | 2.234 |
| 3 | Geographic | 4.878 | +0.182 | +3.88% | 4.489 | 11.884 | 2.514 |
| 3 | Chronological | 4.824 | +0.128 | +2.73% | 4.517 | 11.046 | 2.443 |
| 3 | Metadata maximin | 4.289 | −0.406 | −8.65% | 4.229 | 6.993 | 1.690 |
| 5 | Uniform random | 4.528 | 0.000 | 0.00% | 4.321 | 9.830 | 1.834 |
| 5 | Geographic | 4.786 | +0.258 | +5.70% | 4.426 | 11.466 | 2.219 |
| 5 | Chronological | 4.584 | +0.056 | +1.24% | 4.323 | 10.394 | 1.989 |
| 5 | Metadata maximin | 4.160 | −0.369 | −8.14% | 4.229 | 6.241 | 1.516 |
| 38 | Full discovery pool | 3.987 | — | — | 4.153 | 6.241 | 0.000 |

At n = 5, maximin was 0.626 per 1,000 lower than geographic concentration and 0.425 lower than chronological concentration, or 13.09% and 9.27% lower, respectively. The n = 2 geographic strategy was slightly worse than random on the mean while its average median was lower. In specimen-level comparisons it improved on random for 10 of 11 specimens. This matters because the mean, median and fraction of specimens improved can rank strategies differently. Extending maximin from n = 2 to n = 3 improved within-discovery coverage but left its holdout mean unchanged.

Concentration weights were exactly one-third per stratum. At n = 5, the geographic means for western, central and eastern Russian bands were **4.879, 4.642 and 4.837**. The chronological means at 12–20, 20–35 and 35–50 ka were **4.812, 4.612 and 4.330**. The oldest stratum beat the random arm mean under this panel and age window, while the chronological strategy as a whole had higher mean mismatch. The geographic arm used Russian-coded discovery specimens and did not represent all Eurasian candidates.

## Subset distributions and computational variation

Quantiles use the inverse weighted empirical distribution. The interval below spans the 5th and 95th percentiles of draw-level means. It describes the outcome of selecting a subset under the rule. It is not a confidence interval for a population effect. Monte Carlo standard error (MCSE) estimates the numerical uncertainty of the **mean over subsets** arising from simulated strata. For each simulated stratum, the sample variance divided by its draw count is weighted by the square of its stratum mass and summed across strata. Exact enumeration and deterministic choices contribute zero Monte Carlo error. The deterministic maximin arm is one score at each n.

| n | Strategy | P05 | P50 | P95 | Subset SD | MCSE of mean |
|---:|---|---:|---:|---:|---:|---:|
| 2 | Uniform random | 4.373 | 4.802 | 5.200 | 1.024 | 0 |
| 2 | Geographic | 4.643 | 4.989 | 5.217 | 0.347 | 0 |
| 2 | Chronological | 4.352 | 4.824 | 11.043 | 1.545 | 0 |
| 2 | Metadata maximin | 4.289 | 4.289 | 4.289 | 0 | 0 |
| 3 | Uniform random | 4.221 | 4.712 | 5.024 | 0.443 | 0.0140 |
| 3 | Geographic | 4.630 | 4.879 | 5.100 | 0.156 | 0.0019 |
| 3 | Chronological | 4.186 | 4.712 | 5.121 | 0.871 | 0.0039 |
| 3 | Metadata maximin | 4.289 | 4.289 | 4.289 | 0 | 0 |
| 5 | Uniform random | 4.138 | 4.603 | 4.860 | 0.238 | 0.0075 |
| 5 | Geographic | 4.548 | 4.813 | 5.010 | 0.136 | 0.0016 |
| 5 | Chronological | 4.110 | 4.686 | 5.052 | 0.277 | 0.0054 |
| 5 | Metadata maximin | 4.160 | 4.160 | 4.160 | 0 | 0 |

At n = 5, **7.61%** of uniform random draw weight and **9.51%** of chronological draw weight had lower mean mismatch than maximin. No geographically concentrated subset with positive weight beat it at any tested n. At n = 2, random and all concentrated strata were enumerated in full. At n = 3 and 5 the random arm used **999** draws, collapsing repeats to 946 and 998 unique subsets. The primary geographic arm used one deterministic western set, 333 central draws and 21 exact eastern subsets. The primary chronological arm used 21 exact youngest subsets and 333 draws each in the two older bands. [Draw distributions](figures/02_sampling_distributions.svg) · [Selection manifest](SELECTION_MANIFEST.csv)

## Paired specimens and locality-block sensitivity

A paired difference subtracts the comparator’s expected nearest distance from maximin’s distance for the same specimen. Negative values favor maximin. The macro-average gives equal weight to Alaska, Big Bone Lick, Illinois, New York and Yukon. The leave-one-block-out range is a sensitivity analysis for this roster. The focal size of five was specified before the holdout run.

| n | Maximin compared with | Closer / farther specimens | Specimen-weighted Δ | Equal-block Δ | Leave-one-block-out range |
|---:|---|---:|---:|---:|---:|
| 2 | Uniform random | 10 / 1 | −0.665 | −0.561 | −0.794 to −0.282 |
| 2 | Geographic | 10 / 1 | −0.673 | −0.546 | −0.832 to −0.204 |
| 2 | Chronological | 11 / 0 | −0.895 | −0.795 | −1.025 to −0.525 |
| 3 | Uniform random | 10 / 1 | −0.406 | −0.313 | −0.515 to −0.063 |
| 3 | Geographic | 10 / 1 | −0.588 | −0.465 | −0.739 to −0.133 |
| 3 | Chronological | 10 / 1 | −0.534 | −0.434 | −0.655 to −0.166 |
| 5 | Uniform random | 8 / 3 | −0.369 | −0.277 | −0.501 to −0.035 |
| 5 | Geographic | 11 / 0 | −0.626 | −0.499 | −0.810 to −0.159 |
| 5 | Chronological | 8 / 3 | −0.425 | −0.319 | −0.578 to −0.040 |

At n = 5, the random comparison favored random for EID27, SEP06 and SSEP25 by +0.009, +0.057 and +0.023 per 1,000 respectively. SEP66 contributed −3.589 to the sum over 11 specimens. Removing SEP66 alone gave −0.047 per 1,000 as an exploratory influence check. Removing the entire Yukon block gave −0.035. The frozen primary estimate still includes all 11 specimens. These panels are geographically clustered and temporally heterogeneous. No nucleotide-level pseudo-replicates, population confidence intervals, paired p-values or significance claims were used. [Paired figure](figures/03_specimen_paired_differences.svg) · [Specimen-level CSV](SPECIMEN_LEVEL_RESULTS.csv)

## Callability, exact coverage and frozen sensitivities

All strategies and all sizes had **100% valid comparison coverage** at the primary 12,000-position minimum. For each target, the callable denominator was identical across every selected candidate. The 11 denominators ranged from 12,642 to 13,299, totaling **144,607 of 146,289** possible target-by-core calls. The stricter 12,635 floor retained all 11 and gave identical estimates. A score that counts unknown target bases as mismatches increased the n = 5 means to **15.981** random, **16.238** geographic, **16.038** chronological and **15.613** maximin per 1,000 core sites. The maximin-minus-random contrast remained **−0.369** after rounding. Six targets were fully callable and carried six distinct exact haplotypes. Every selection and the full-pool reference had **0/6** exact matches at both specimen and distinct-haplotype levels. The other five targets were ineligible for exact identity.

The 37 alternate starts at n = 5 produced 33 distinct subsets, with observed means **4.117–4.686**. This range spans the random average, so conclusions about the deterministic primary rule do not apply uniformly to all starts. Geography weights 0.25 and 0.75 with their corresponding medoids yielded **4.221** and **4.228**, compared with **4.160** at the frozen 0.50. The primary inference uses the prespecified start and weight. No alternative was selected after viewing the holdout.

## Exploratory proxy associations

The first predictor is the selected subset’s mean pairwise metadata distance using the frozen 50/50 normalized space–time metric. The second is its within-discovery mean nearest mismatch. The response is holdout mean nearest mismatch. Within each size the four primary strategies receive equal total weight, preserving each frozen subset distribution within its strategy. The slope for metadata corresponds to a 0.1-unit increase. The slope for discovery mismatch corresponds to an additional mismatch per 1,000. These are weighted descriptive Pearson correlations and linear slopes. No inferential degrees of freedom are assigned to subset draws.

| n | Metadata r | Δ holdout mismatch per +0.1 metadata | Discovery mismatch r | Δ holdout mismatch per +1 within |
|---:|---:|---:|---:|---:|
| 2 | −0.241 | −0.103 | +0.979 | +0.804 |
| 3 | −0.416 | −0.119 | +0.927 | +0.671 |
| 5 | −0.808 | −0.153 | +0.806 | +0.436 |

At n = 5, within-arm metadata correlations were −0.566 random, −0.388 geographic and −0.606 chronological. Within-arm discovery-mismatch correlations were +0.743, +0.680 and +0.883, respectively. Maximin has one primary selection at each size, so it has no within-arm correlation. The pooled results are consistent with both proxies tracking improved representation in this final panel. They do not isolate the effects of region, age, or the lineages of individual fossils. Training and holdout records are fixed across the analysis, and equal arm weighting is a descriptive choice rather than a sampling model for ancient populations. The unfavorable pilot remains direct evidence that good internal coverage can coexist with worse transfer on another specimen panel. [Exploratory figure](figures/04_proxy_associations.svg)
