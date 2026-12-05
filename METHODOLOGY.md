# Methodology and estimands

The frozen study specification is [RESEARCH_PROTOCOL.md](RESEARCH_PROTOCOL.md). This guide summarizes the implementation and describes the separate publication audit. It adds no selection parameters or model tuning.

## Fixed specimen frame

The input is the audited CPG mitochondrial alignment, with 187 records of 17,151 alignment positions. Two duplicate specimen representations were removed. The final comparison used 38 Eurasian discovery specimens and 11 geographically withheld North American specimens with unqualified woolly mammoth assignments, finite IntCal20 ages from 12,000 to less than 50,000 cal BP, and at least 90% A/C/G/T across the archived alignment. The North American specimens are clustered across five prespecified locality blocks.

## Sampling rules

- Uniform random draws are equiprobable size-n subsets of all 38 discovery specimens.
- Geographic concentration chooses a Russian-coded longitude band with equal one-third probability and draws uniformly within that band. Longitude cut points are 120° and 150° E. European candidates are outside this arm.
- Chronological concentration chooses an age band with equal one-third probability and draws uniformly within it. Boundaries are 12, 20, 35 and 50 ka cal BP.
- Metadata maximin computes Haversine great-circle distances and absolute age differences, dividing each dimension by its discovery-pool maximum spread. The distance is the 50/50 weighted sum. It starts at the metadata medoid and repeatedly picks the candidate farthest from its nearest selected specimen. Ties are resolved by the frozen rounding and specimen-ID rule. No mitochondrial clade, sequence or molecular-clock age enters selection.

All primary arms use sizes 2, 3 and 5. Sizes above five would require dropping at least one predeclared concentration stratum. Exact enumeration replaces simulation when the support fits the assigned budget. Monte Carlo preserves within-subset sampling without replacement and counts repeated subsets through their multiplicities. The full-pool benchmark uses all 38 specimens.

## Scoring and descriptive uncertainty

The reference mask removes the D-loop and anchors the selected columns to NC_007596.2. The 13,299-site core is A/C/G/T in every discovery sequence. For each holdout specimen, its called positions within that fixed core define a common comparison mask for all candidate comparisons. The primary numerator is the smallest nucleotide mismatch count among selected candidates, and the denominator is the holdout’s callable-core count. Primary evaluation requires at least 12,000 calls. The strict sensitivity requires 12,635. The penalty sensitivity additionally treats unknown calls as mismatches over the full core.

Distance is reported per 1,000 callable positions. Primary performance averages the nearest distance over targets, and stochastic-arm summaries average over valid weighted subsets. Median target distance and worst target distance are each computed within a selection before averaging across a strategy. Exact haplotype matching requires complete calls within the core. Discovery coverage includes selected candidates at distance zero. Locality-block means and leave-one-block-out summaries describe sensitivity. Draw spread and Monte Carlo numerical error describe the selector’s distribution and computation. Neither is a population confidence interval.

## Independent audit

[`audit_publication.py`](audit_publication.py) groups the saved selection and specimen records, reconstructs weights from stratum multiplicities, and recomputes observed distances as exact fractions of mismatches and callable bases. It checks the previous summaries, subset expectations, comparative reduction, specimen and geographic influence, penalty sensitivity, proxy associations and pilot sign reversal. The audit has no import from the frozen experiment engine and does not open genomic data by default. With the provider’s archive present, the separate optional check derives the fully callable haplotype identities from the frozen mask without running the selector.
