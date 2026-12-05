# Phase 5 publication quality assurance

This document records the pre-release Phase 5 review. The Phase 6 release credits Shrey Kalpen Soni in the report and citation metadata. The [release checksum ledger](RELEASE_SHA256SUMS.txt) covers the authored files and preserved scientific artifacts. This is independent computational research and has not undergone peer review.

## Scientific verification

- The saved-output audit reconstructed 4,981 primary or benchmark selection records and 54,791 associated specimen scores using integer mismatch counts, callable counts, and selection multiplicities. It confirmed all primary means, comparative effect sizes, specimen contrasts, block omissions, secondary endpoint means, weighted primary quantiles and Monte Carlo standard errors. The independent calculation reused no experiment engine code.
- At size five the exact-count reduction versus the uniform random expectation was 8.138913524640545%. Eight of 11 paired differences favored maximin. SEP66 accounted for 88.52474275419216% of the net paired advantage. The comparison stayed favorable after omitting any one locality block. Omitting Yukon reduced it to about 0.035 mismatches per 1,000 in favor of maximin.
- The frozen two-specimen maximin set beat the expectation for five random specimens, while 237 of 999 individual five-specimen random draws beat that set. The preserved size-five pilot contrasts favored random in both folds. A separate check of the source alignment verified that six holdout targets had fully called, distinct core haplotypes and none matched the full discovery pool.
- The statistical interpretation conditions on 11 geographically clustered holdouts and a filtered, linked mitochondrial panel. The 122,032-record nuclear discrepancy remains unresolved and the nuclear experiment remains NO-GO.

## Execution and document checks

| Check | Result |
|---|---|
| Tests | 17 passed, including the 14 frozen tests and three publication audit tests. |
| Prior evidence | All 41 entries in the Phase 4 checksum ledger matched the workspace. |
| Frozen engine and reporting | The regenerated pilot JSON, raw final engine JSON and all four final scientific CSV/JSON outputs matched the original SHA-256 digests. |
| Scientific figures | All 12 regenerated SVG and PNG files matched their Phase 4 SHA-256 digests. |
| Independent publication audit | Repeated execution produced identical audit JSON. The optional source-alignment identity check passed. |
| PDF | Both builds matched by SHA-256. All 15 pages rendered in Poppler at 105 dpi and were visually inspected. Text extraction confirmed all 20 numbered sections, six figure captions and 14 distinct reference hyperlinks. Key results and the four strategy means for each sample size were checked against the numerical audit. |
| Citation metadata | Validated against the official CFF 1.2.0 JSON schema, using PyYAML and jsonschema. |
| Repository contents | All 55 staged candidate files retained identical hashes in a local Git export with automatic line-ending conversion enabled. The archive-free export passed all 17 tests and reproduced the audit JSON. Archived genomic data, source downloads, runtime caches and verification intermediates are excluded. No remote was configured, no software license was chosen, and nothing was published. |

The engine and independent audit used CPython 3.14.6 under Windows. The figure build used CPython 3.13.5, Matplotlib 3.10.0 and NumPy 2.2.5. The PDF build used ReportLab 4.4.9 and DejaVu fonts from the figure environment. PDF verification used Poppler 26.07.0 and pypdf 6.10.0. The exact frozen-engine and report rebuild commands are in [REPRODUCIBILITY.md](REPRODUCIBILITY.md).

## SHA-256 ledger for new publication files

| Artifact | SHA-256 |
|---|---|
| `output/pdf/SPECIES_IDENTITY_PARADOX_REPORT.pdf` | `b98441925ad7dd8b938d6edae63cf427946a4ecb748b1d8c7447adad6c674c34` |
| `INDEPENDENT_AUDIT.json` | `f0c3274b113f8257d7626897e16e95b00663b76a94d662d5fa281470de602b98` |
| `CITATION.cff` | `c2474ab894b92d08805d57e1ef080f636520069e5b054ff832056a92c26814fe` |
| `build_research_report.py` | `a7c22349bd85b69ba7e9384b71c8d58ebca53035b77d24908018ce8f4f9b30a2` |
| `audit_publication.py` | `d065a35170509851e0182e880a8205baffeb7a34d74018ac552ff3c6520a2d63` |
| `requirements-publication.txt` | `1abdc238800dabaa5302b1c2c634d5ca0102fd6a21c762eb4f8a5cc50984854f` |

Earlier scientific artifact digests are in the [Phase 4 hash ledger](REPRODUCIBILITY_REPORT.md#hash-ledger). The archived alignment is independently obtainable and its exact byte length and digest are documented in [DATA_AVAILABILITY.md](DATA_AVAILABILITY.md).
