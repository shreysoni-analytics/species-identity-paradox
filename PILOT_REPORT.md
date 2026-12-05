# Phase 3 pilot report

**Readiness decision: ready for the separate mitochondrial holdout run under the frozen protocol.** At the primary sample size of five, metadata maximin had higher mean nearest-sequence mismatch than all three comparators in both internal folds. It had lower within-discovery distance in those same comparisons. This is a negative result for transfer at n = 5 in the internal pilot and a positive result for representation within its training pools. Neither result estimates North American performance. No North American sequence was loaded into the Phase 3 evaluator. The nuclear experiment remains NO-GO.

## Frozen inputs and verification

- Verified the original alignment and all six Phase 1 and 2 audit artifacts by SHA-256. The exact metadata roster has 38 Eurasian candidates and 11 North American holdout specimens. Duplicate specimen, header and accession keys are checked across the combined roster.
- The full discovery-only core contains **13,299** of 15,421 reference-mask positions, represented as 88 alignment intervals. The primary final overlap floor is 12,000 and the strict sensitivity floor is 12,635. The core mask SHA-256 is `38b9a5e24d9512cce42cf26f5960026ce137d115ba9bfb9df7cccf622ccecebd`.
- The frozen manifest SHA-256 is `5e8b56a9a2552b7edd23161aad93e4949f8ce3314a1432c1bc32e102aabd1ad4`. Two separate pilot invocations, one with `PYTHONHASHSEED=42`, produced identical results with SHA-256 `94beda571b2a53031e8f7344b62fa50673ea8dd535624df47ad6db83fd1d3cc4`.
- **14 automated tests passed.** Coverage included no replacement, exact sample-size equality, seeds and deterministic modes, duplicate aliases, great-circle calculations, missing calls and overlap, hand-calculated metric examples, invalid designs, and disjoint validation. The synthetic integration test changed validation sequences and verified that core size and metadata selections stayed the same.

## Discovery-only validation results

Values below are **mean nearest mismatches per 1,000 callable positions**, lower is better. Stochastic and exhaustive strategy results are weighted over their subset distributions. Maximin and full training pool are deterministic. The reference pool is larger than any size-matched arm.

| Internal validation fold | n | Random | Geographic | Chronological | Metadata maximin | Full training pool |
|---|---:|---:|---:|---:|---:|---:|
| Bykovsky Peninsula | 2 | 1.543 | 0.987 | 1.777 | **0.892** | 0.233 |
| Bykovsky Peninsula | 3 | 0.888 | **0.831** | 0.976 | 0.892 | 0.233 |
| Bykovsky Peninsula | 5 | 0.620 | 0.693 | **0.599** | 0.892 | 0.233 |
| Pineyveem–Lyakhovsky | 2 | 3.029 | **2.731** | 3.258 | 2.936 | 0.775 |
| Pineyveem–Lyakhovsky | 3 | **2.375** | 2.453 | 2.438 | 2.752 | 0.775 |
| Pineyveem–Lyakhovsky | 5 | **2.055** | 2.120 | 2.156 | 2.620 | 0.775 |

The Bykovsky fold used 29 training specimens, nine validation specimens and a 13,332-base core. The Pineyveem–Lyakhovsky fold used 32 training specimens, six validation specimens and a 13,878-base core. All 15 validation specimens met their fold’s primary and stricter overlap requirements. Eight Bykovsky and four Pineyveem–Lyakhovsky specimens were eligible for exact haplotype matching. At n = 5 maximin matched none of those eligible specimens in either fold. The random arm in Bykovsky matched an average of 0.256 of eight specimens per draw, corresponding to about 3.2% coverage. All four arms had zero exact matches in Pineyveem–Lyakhovsky at size five. The partial-call primary endpoint and the exact-match endpoint answer different questions.

At n = 5, maximin’s mean within-discovery distance was **1.834** per 1,000 bases in Bykovsky and **1.259** in Pineyveem–Lyakhovsky. Random selection yielded **2.006** and **1.630**, respectively. At the same size, the median and worst-case validation distances for maximin were higher than those for all three comparators in both folds. The random-arm draw-level standard deviations were **0.184** and **0.691** per 1,000. These describe variation over subsets. They do not describe biological sampling uncertainty or provide independent observations. [Complete metric and draw summaries](PILOT_RESULTS.json)

### Paired specimen results at n = 5

Entries are maximin minus comparator, in mismatches per 1,000 callable positions. Positive values favor the comparator for that validation specimen.

| Fold | Specimen | vs. random | vs. geographic | vs. chronological |
|---|---|---:|---:|---:|
| Bykovsky | 10236 | −0.243 | −0.360 | −0.365 |
| Bykovsky | 10244 | +0.225 | +0.160 | +0.260 |
| Bykovsky | 10247 | +0.738 | +0.657 | +0.838 |
| Bykovsky | 10261 | +0.225 | +0.160 | +0.260 |
| Bykovsky | 10264 | +0.751 | +0.660 | +0.879 |
| Bykovsky | GM13 | +0.319 | +0.303 | +0.410 |
| Bykovsky | SP1021 | +0.226 | +0.161 | +0.261 |
| Bykovsky | SP1022 | −0.204 | −0.310 | −0.348 |
| Bykovsky | SP1421 | +0.415 | +0.359 | +0.444 |
| Pineyveem–Lyakhovsky | 10659 | +0.195 | +0.195 | +0.219 |
| Pineyveem–Lyakhovsky | 10703 | −0.238 | −0.375 | −0.420 |
| Pineyveem–Lyakhovsky | 10717 | +2.045 | +1.885 | +1.527 |
| Pineyveem–Lyakhovsky | 11028 | +0.446 | +0.420 | +0.472 |
| Pineyveem–Lyakhovsky | L158 | +0.458 | +0.431 | +0.485 |
| Pineyveem–Lyakhovsky | L164 | +0.485 | +0.440 | +0.501 |

Maximin minus random averaged **+0.272** in Bykovsky and **+0.565** in Pineyveem–Lyakhovsky. The latter equal-block mean was **+0.542**. Removing either of its two blocks gave **+0.471** or **+0.612**. Bykovsky has one withheld locality block, so leave-one-block-out is undefined. The folds share training specimens. Neither provides population-wide inferential replication.

### Sensitivity at n = 5

- Stricter overlap kept all validation specimens and left the rankings unchanged. Counting missing validation bases as mismatches increased absolute distances and retained maximin’s disadvantage against all three comparators in both folds.
- Bykovsky’s **28** alternative starting points produced **25** distinct subsets, with means from **0.608 to 1.150** per 1,000. Pineyveem–Lyakhovsky’s **31** alternatives produced **27** distinct subsets, with means from **1.200 to 2.823**. Some alternatives beat the random mean. These are deterministic start sensitivities with overlapping subsets. The primary medoid start was retained.
- Giving geography weight 0.25 or 0.75 yielded Bykovsky means of **1.150** and **0.834**. In Pineyveem–Lyakhovsky the corresponding means were **1.251** and **2.740**. The 0.25 variant improved the latter fold in hindsight. The frozen 0.50 primary weight remains the basis for the final comparison.

## Runtime and limits

Both real discovery-only folds ran in about **1 second total** on the workspace machine. A synthetic run with 38 discovery and 11 artificial validation records, a 13,299-base core and the full configured draw budget took **1.08 seconds** for the analysis function. Including input verification and reporting, the real final computation should take a few seconds on comparable hardware. No real final-run timing was measured. The implementation has no third-party dependencies.

The 11 North American specimens are only one geographic test region and are clustered by locality. This pilot does not isolate geography from time or establish that metadata dispersion tracks maternal genetic diversity. The main comparison is conditional on successfully sequenced, taxonomically eligible specimens and the frozen callable core. Proceed with the separate holdout run using the unchanged protocol, with full reporting of failures, abstentions and block sensitivity. Do not promote the pilot rankings to conclusions about the North American panel.
