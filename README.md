# The Species Identity Paradox

**Metadata-driven specimen selection and geographic generalization in ancient mammoth mitochondrial genomics**

Independent computational research by **Shrey Kalpen Soni**. This research has not undergone peer review.

[Research report (PDF)](output/pdf/SPECIES_IDENTITY_PARADOX_REPORT.pdf) · [Independent numerical audit](INDEPENDENT_AUDIT.json) · [Reproduction instructions](REPRODUCIBILITY.md) · [Data availability](DATA_AVAILABILITY.md)

## Findings

The frozen comparison used 38 Eurasian discovery specimens and 11 North American holdout specimens. At the primary sample size of five, metadata-only maximin reduced mean nearest mitochondrial mismatch from **4.528** to **4.160** per 1,000 callable sites, an **8.14%** reduction versus expected uniform-random performance. Maximin improved the distance for eight of 11 specimens. One Yukon specimen, SEP66, contributed **88.5%** of the net paired reduction. Omitting Yukon reduced the difference from **−0.369** to **−0.035** per 1,000. Both discovery-only pilot folds favored random over maximin at size five. Exact haplotype coverage was **0/6** even with the full discovery pool.

The two-specimen maximin result was lower than the average result for five random specimens, but **237 of 999** five-specimen random draws beat that two-specimen set. The outcome measures observed maternal-lineage representation in this panel. The original nuclear false-fixation experiment remains **NO-GO**.

The project contributed the frozen sampling comparison, the held-out evaluation, and the reproducibility audit. The Centre for Palaeogenetics supplied the archival alignment. Earlier publications and accession records supplied specimen metadata and methodological precedents. [Data provenance](DATA_AVAILABILITY.md) · [Literature review](LITERATURE_REVIEW.md)

![Four selection strategies across the frozen sample sizes](figures/01_strategy_by_size.png)

## Repository map

| Path | Contents |
|---|---|
| [`output/pdf/`](output/pdf/) | Manuscript PDF |
| [`figures/`](figures/) | Six manuscript figures in SVG and PNG |
| [`species_identity/`](species_identity/) and [`tests/`](tests/) | Frozen engine and automated tests |
| [`audit_publication.py`](audit_publication.py), [`INDEPENDENT_AUDIT.json`](INDEPENDENT_AUDIT.json) | Independent published-output recomputation |
| [`build_research_report.py`](build_research_report.py), [`requirements-publication.txt`](requirements-publication.txt) | Manuscript builder and publication dependencies |
| [`FINAL_RESULTS.json`](FINAL_RESULTS.json), [`FINAL_RESULTS.csv`](FINAL_RESULTS.csv) | Machine-readable final results |
| [`SPECIMEN_LEVEL_RESULTS.csv`](SPECIMEN_LEVEL_RESULTS.csv), [`SELECTION_MANIFEST.csv`](SELECTION_MANIFEST.csv) | Specimen-level results, selections, weights and draw indices |
| [`RESEARCH_PROTOCOL.md`](RESEARCH_PROTOCOL.md), [`EXPERIMENT_CONFIG.json`](EXPERIMENT_CONFIG.json), [`FROZEN_PANEL.json`](FROZEN_PANEL.json) | Frozen study rules, configuration and mask |
| [`PILOT_REPORT.md`](PILOT_REPORT.md), [`PILOT_RESULTS.json`](PILOT_RESULTS.json) | Preserved discovery-only pilot |
| [`DATA_AUDIT.md`](DATA_AUDIT.md), [`LITERATURE_REVIEW.md`](LITERATURE_REVIEW.md), [`SOURCE_MANIFEST.md`](SOURCE_MANIFEST.md), [`PHASE2_DECISION.md`](PHASE2_DECISION.md) | Earlier scientific and provenance audits |

## Quick verification

```text
python -B -m unittest discover -s tests -v
python -B audit_publication.py --output INDEPENDENT_AUDIT.json
```

The numerical audit works from tracked results and uses no archived sequences. The full experiment requires a separately acquired, checksum-verified mitochondrial alignment. See [data availability](DATA_AVAILABILITY.md) for the official provider, [reproducibility](REPRODUCIBILITY.md) for commands, [release checksums](RELEASE_SHA256SUMS.txt) for artifact integrity, and [CITATION.cff](CITATION.cff) for citation metadata.
