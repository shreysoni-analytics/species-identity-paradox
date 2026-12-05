# Reproducibility

Run from the repository root. Python 3.11 or later supports the standard-library engine, tests and numerical audit. The original Phase 4 environment was CPython 3.14.6 on Windows 11. Byte-level comparisons have been verified in that environment. The figure and PDF tools use the pinned [publication dependencies](requirements-publication.txt).

## Verify directly from the checked-in results

```text
python -B -m unittest discover -s tests -v
python -B audit_publication.py --output INDEPENDENT_AUDIT.json
```

The independent report reads results, selection multiplicities, specimen mismatch counts and the preserved pilot. It requires no downloaded archive. The optional `--verify-alignment` also checks that the six fully called North American haplotypes are distinct and absent from the full discovery pool, using only the verified source and immutable mask.

## Regenerate the scientific results and manuscript

Follow [data availability](DATA_AVAILABILITY.md) to place the original alignment at `.audit-inputs/cpg_mito_alignment`. Regenerate into the ignored verification directory to preserve the delivered originals.

```text
python -B -m species_identity pilot --output .audit-inputs/reproduced_pilot.json
python -B -m species_identity final --holdout-fasta .audit-inputs/cpg_mito_alignment --output .audit-inputs/reproduced_engine.json
python -B phase4_analysis.py --engine .audit-inputs/reproduced_engine.json --output .audit-inputs/reproduced
python -B audit_publication.py --verify-alignment --output .audit-inputs/reproduced_audit.json
python -B phase4_figures.py --input .audit-inputs/reproduced --output .audit-inputs/reproduced/figures
python -B build_research_report.py --output .audit-inputs/reproduced/SPECIES_IDENTITY_PARADOX_REPORT.pdf
```

Install the publication dependencies in a separate environment when building figures or the PDF. Set `MPLCONFIGDIR` to a writable workspace directory for headless rendering as needed. The PDF builder uses Matplotlib’s DejaVu fonts by default and accepts `--font-dir` to use an already installed copy of those fonts. Poppler can render the PDF with `pdftoppm -r 120 -png`. The manuscript reads the delivered audit JSON and figure files. In a reproduction, first compare the regenerated JSON and figures before replacing any production inputs in a separate copy.

Compare file digests against [REPRODUCIBILITY_REPORT.md](REPRODUCIBILITY_REPORT.md) for the frozen Phase 4 outputs and [PUBLICATION_QA.md](PUBLICATION_QA.md) for Phase 5. On Windows, use `Get-FileHash -Algorithm SHA256 <path>`. On Linux or macOS, use `sha256sum` or `shasum -a 256`. The expected phase configuration digest is `e06c0ea233a4c72574e61dbef332955e29b1c9a3be34bd63961786a385d47d37`. The final engine uses master seed **20261204**. Git attributes preserve the stored line endings. Reproduced files can still differ in line endings across platforms, and runtime, file timestamps and rendering-library changes can affect presentation artifacts.

The [project citation](CITATION.cff) credits Shrey Kalpen Soni. For the authored release PDF and the rest of the release tree, use the [release checksum ledger](RELEASE_SHA256SUMS.txt).
