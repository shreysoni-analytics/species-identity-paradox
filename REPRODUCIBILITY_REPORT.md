# Reproducibility report — Phase 4

## Approval and preflight

The Phase 3 engine, tests, configuration, reports, and prior research files were preserved. Before the first final invocation, the alignment, six prior audit artifacts, frozen manifest, configuration and saved pilot results were checked against their Phase 3 SHA-256 values. The protocol, design, pilot report, dependency manifest, engine source and tests were hashed as a pre-execution baseline and inspected against the approved design. Those baseline files had no independently recorded Phase 3 digest in the workspace, so the digest comparison checks preservation across Phase 4. The regenerated frozen manifest matched the approved one exactly.

The preflight reran the original **14-test suite**, which passed. It reproduced the discovery-only pilot JSON byte for byte and checked that every pilot validation ID was Eurasian. The saved pilot retains unfavorable n = 5 contrasts in both folds. The approved engine and input files have no Phase 4 changes. The first use of North American genetic outcomes in this workflow was the explicit final invocation. Phase 2 quality-control counts and source metadata were already known and do not constitute performance scores. The exploratory predictor and weighting plan was recorded before the first final invocation and did not feed back into the engine.

## Execution and environment

Both engine runs used Windows 11 build 26300 on AMD64 with 12 logical CPUs, CPython **3.14.6**, and zlib **1.3.1.zlib-ng**. The engine and scientific CSV/JSON postprocessing require only Python’s standard library. The fixed master seed was **20261204**, with SHA-256-derived stratum seeds recorded on Monte Carlo rows in `SELECTION_MANIFEST.csv`. Final stochastic budgets were 999 per strategy and size and up to 333 per concentration stratum. Exact strata and the deterministic maximin selections used no random seed. The 13,299-position discovery core and the primary 12,000 and strict 12,635 overlap floors matched the approved configuration.

The two runs used `PYTHONHASHSEED=0` and `42`, respectively, to test ordering robustness. The configuration, experimental seed and all biological inputs were identical. Engine elapsed times were **1.124 s** and **1.135 s**. Each run was independently postprocessed from its own engine output and reproduced all four scientific data files. The figure renderer used Anaconda CPython **3.13.5**, Matplotlib **3.10.0**, NumPy **2.2.5**, Pillow **11.1.0**, contourpy **1.3.1**, cycler **0.11.0**, fonttools **4.55.3**, kiwisolver **1.4.8**, packaging **24.2**, pyparsing **3.2.0**, python-dateutil **2.9.0.post0** and six **1.17.0**. Figures use the Agg raster backend, bundled DejaVu Sans typography, 320-dpi PNGs and SVGs. All 12 figure files reproduced byte for byte and the final rendered panels were visually inspected.

```powershell
python -B -m unittest discover -s tests -v
$env:PYTHONHASHSEED = '0'
python -B -m species_identity final --holdout-fasta '.audit-inputs/cpg_mito_alignment' --output '.audit-inputs/phase4_engine_run1.json'
$env:PYTHONHASHSEED = '42'
python -B -m species_identity final --holdout-fasta '.audit-inputs/cpg_mito_alignment' --output '.audit-inputs/phase4_engine_run2.json'
python -B phase4_analysis.py --engine '.audit-inputs/phase4_engine_run1.json' --output '.audit-inputs/phase4_run1'
python -B phase4_analysis.py --engine '.audit-inputs/phase4_engine_run2.json' --output '.audit-inputs/phase4_run2'
$env:MPLCONFIGDIR = Join-Path (Get-Location) '.audit-inputs/phase4_mpl'
python -B phase4_figures.py --input '.audit-inputs/phase4_run1' --output figures
python -B phase4_figures.py --input '.audit-inputs/phase4_run2' --output '.audit-inputs/phase4_repeat_figures'
```

`phase4_analysis.py` is a separate reporting audit. It replays the frozen selector, reconstructs Monte Carlo draw order from recorded seeds, recomputes nucleotide comparisons independently and checks the resulting means, spread, limits and specimen expectations against the unchanged engine. `phase4_figures.py` reads the result files and the preserved Phase 3 pilot. Neither script changes the experimental implementation. All unchanged input and code hashes were rechecked after execution. The 25 preceding source-manifest files also matched their archived byte sizes and checksums.

## Audit findings

| Audit | Verification |
|---|---|
| Sample sizes and partition leakage | All primary records had exactly 2, 3 or 5 unique discovery IDs. Each scored selection used only Eurasian IDs. The full-pool benchmark was labeled separately with 38 IDs. Repeat identifiers and accession aliases were screened across the entire frozen roster. |
| Repeat subsets and draw order | The selection manifest contains **5,020** records, including 4,980 primary subset-by-stratum records, the full-pool benchmark and 39 alternate maximin records. Each Monte Carlo draw index occurs exactly once in its stratum, including draws whose subsets repeat. Exact strata and deterministic choices carry the appropriate weights without invented repetitions. Each primary arm’s weights sum to one. |
| Specimen metrics and callability | The report contains **55,220** scored selection-by-specimen records plus expected and paired-contrast rows. Recomputed overlaps matched the engine. Discovery calls were A/C/G/T throughout the core and every selected candidate used the same callable positions for a given target. All target rows passed both thresholds. Strict overlap and missing-as-mismatch sensitivities were evaluated against the same selection roster. |
| Aggregation | Independent raw-base and record-weighted calculations matched the engine’s mean, median and worst-case summaries, exact-coverage denominators, within-discovery coverage and each target’s expected mean. Paired maximin differences and equal-block aggregates reconciled against the engine. |
| Uncertainty | P05–P95 and subset SD describe the selection distribution. MCSE measures numeric sampling variation in the weighted means. Specimen and locality-block contrasts capture descriptive biological sensitivity. No nucleotide or repeated draw was treated as an independent biological observation. |
| Result reproducibility | Both raw engine outputs, the four delivered data files and all 12 figure files have matching SHA-256 hashes across their two corresponding runs. Execution time is recorded separately. |

## Hash ledger

The “Phase 3 pinned” entries were independently checked against known digests. “Phase 4 before holdout” entries were hashed before opening the holdout and matched after both runs. All figures below matched regenerated files from the second run.

| Artifact | Verification point | SHA-256 |
|---|---|---|
| `.audit-inputs/cpg_mito_alignment` | Phase 3 pinned | `e7e49192ee42e012fdf3be0a3bea4be2f065a49bcaaf84583b4af685fd470d8f` |
| `DATA_AUDIT.md` | Phase 3 pinned | `9d1f06b3132711703435023331e5cc3236d7db630857e1f668d7d2ed54902f68` |
| `EXPERIMENT_CONFIG.json` | Phase 3 pinned | `e06c0ea233a4c72574e61dbef332955e29b1c9a3be34bd63961786a385d47d37` |
| `FROZEN_PANEL.json` | Phase 3 pinned | `5e8b56a9a2552b7edd23161aad93e4949f8ce3314a1432c1bc32e102aabd1ad4` |
| `LITERATURE_REVIEW.md` | Phase 3 pinned | `42960f48c1f866a27e652d92482c31a3c2f2de3ea0cd9add723472c0f81e435a` |
| `MITOCHONDRIAL_METADATA.csv` | Phase 3 pinned | `b5e56a1497fada141ff6f98512d037c98e4de681772a628f5af334755e05daf8` |
| `PHASE2_DECISION.md` | Phase 3 pinned | `f7bbc666dfee03cf3081511ba08c03b4c0276f7aa150f67d55d99f630b9babd8` |
| `PILOT_RESULTS.json` | Phase 3 pinned | `94beda571b2a53031e8f7344b62fa50673ea8dd535624df47ad6db83fd1d3cc4` |
| `SOURCE_MANIFEST.md` | Phase 3 pinned | `d3ab5c3d07de30e150a9960693cb89eae9066fe3f0663ed7f769848209d7f6a8` |
| `SPECIMEN_METADATA.csv` | Phase 3 pinned | `ac660351f1dd4e44daa5c3f7c5ec9dd6cd5c28de678e5990bf31215db7e75434` |
| `.gitignore` | Phase 4 before holdout | `ff97b9b80ae19948c24d81d0189896792d1bc6d7dda14dc8792cd74edb0a1be2` |
| `EXPERIMENT_DESIGN.md` | Phase 4 before holdout | `afacc7cf02179e5421ec0f491b535b7a32e1387136847c42875b730fcb7deb06` |
| `PILOT_REPORT.md` | Phase 4 before holdout | `a284c0868d6885fbbd28a5b618d2edc59db2d393fe60244f9bc18b5e3b5051b7` |
| `RESEARCH_PROTOCOL.md` | Phase 4 before holdout | `43f0c26474cea857220d163e92f1eb3ae930ed7c443eac6af9bfd1c390a380fa` |
| `requirements.txt` | Phase 4 before holdout | `02f6ea5563448d53053d771c134f0d7bb096aa60a5dd54f2cb345626d36db038` |
| `species_identity/__init__.py` | Phase 4 before holdout | `b9c2593233d0e77c4355dd20726fbf94539667c24890935924a50784ae92b91b` |
| `species_identity/__main__.py` | Phase 4 before holdout | `58729fb5d98e2481d3ec4ae7b57b86376267b6408bf5ca12dd393b1c5439cbc5` |
| `species_identity/experiment.py` | Phase 4 before holdout | `c1443af969c9b5870f1e9039df465a6509e5619413cfa68e24828920ff090a04` |
| `species_identity/panel.py` | Phase 4 before holdout | `3f8ac0d7454f9d79a96a7ba056d49990b5467302d14cf377eb0e2c7b1620d521` |
| `species_identity/scoring.py` | Phase 4 before holdout | `16d415a1325399f2ca47adf3e5522b03aa8a9ea6779704ced1ae28007fbe2399` |
| `species_identity/selection.py` | Phase 4 before holdout | `1ca56e0af38ad51d075a8036a5f0a8636a1e17e97f3098e01a8bde39e2eef268` |
| `tests/test_experiment.py` | Phase 4 before holdout | `c93e9386fb708a8abbdc1230e5c05f90f5c6f4d1c88101ace301a83f8d4178ea` |
| `.audit-inputs/phase4_engine_run1.json` | Both final engine runs | `c71c880b058b65cb1227880757a219ef9f4866d9769d6eac44cf165249a920e5` |
| `FINAL_RESULTS.json` | Both final reporting runs | `1f55477335e10d0d311b22c49ade512990770942308b76be79f6627735b2be5f` |
| `FINAL_RESULTS.csv` | Both final reporting runs | `a241079939d67bb38d07648ed32b86f2e57912ee2f7b12deffe274f55982e591` |
| `SPECIMEN_LEVEL_RESULTS.csv` | Both final reporting runs | `b7816d04b7b2c0578f77b4b73d49b7ffec9cc9e545991cbb30552f7b5bd64b7f` |
| `SELECTION_MANIFEST.csv` | Both final reporting runs | `17cdec1c2544a6e419268617fd51825045215b3755a2c140277b85b14abcd7fa` |
| `phase4_analysis.py` | Phase 4 reporting code | `54cc3a53cdb207818c583d24c2533552fbde836e3b851a8b41a9d32222fd7cfc` |
| `phase4_figures.py` | Phase 4 reporting code | `6026f40b660739101232a7b0eb3277b009730324456e39ea2db3e6b6f8292fd7` |
| `figures/01_strategy_by_size.png` | Both figure builds | `62fc9d05549181968da75654873dc3399899a1e64c28d81e5537a1673d8eefdb` |
| `figures/01_strategy_by_size.svg` | Both figure builds | `2604bfd43869b619c463cddd48653ad7b8d327bc974135310e043899f99f0c16` |
| `figures/02_sampling_distributions.png` | Both figure builds | `ac2bedfd5e028a2e8d2dac7fb1f8977ed1d9ab3bf6d18cbdcc0654d5bd5893a9` |
| `figures/02_sampling_distributions.svg` | Both figure builds | `bce506660d65ce716326bb572809c56cd26b7d2d9c853c838af6e7f403ed0b2b` |
| `figures/03_specimen_paired_differences.png` | Both figure builds | `09b811adee1831bafa251f053c6272acd263c1bc5080c610293f1793dc675c41` |
| `figures/03_specimen_paired_differences.svg` | Both figure builds | `9766f76592bddb62b3b9e84925f901606faadebaaf3eab21221a123531200cc6` |
| `figures/04_proxy_associations.png` | Both figure builds | `6e1a3ff08fb166131689c135bfac545e145c125ccd1a2ce6d857007b8dfd41bb` |
| `figures/04_proxy_associations.svg` | Both figure builds | `cb7e292d4807aacf84f2c99b99e18309f3d134ee26f45d425bc2928b225f5550` |
| `figures/05_full_pool_benchmark.png` | Both figure builds | `22fa865e93aa59bb7be132a4273522340428cc0e5300cf39239ca35b7298851c` |
| `figures/05_full_pool_benchmark.svg` | Both figure builds | `2b969ef56d779cd2b63086bdd2a2ae014c7f7021e3d89ae100b46b2d2e194c46` |
| `figures/06_pilot_vs_final_holdout.png` | Both figure builds | `f2a6406b0ba0e23698edab08da86d809104959ef46c4955e13fac3df77d136db` |
| `figures/06_pilot_vs_final_holdout.svg` | Both figure builds | `84147eeed3d3ddef6b7391c260bb037839a04ce69b4bacb751af3c9b0e039f3d` |
