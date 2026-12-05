# Phase 1 source manifest

Accessed 2026-12-04. SHA-256 values refer to downloaded bytes. The downloads and audit intermediates are stored locally under `.audit-inputs/`, excluded by `.gitignore`. A work is listed as inspected only where its content or bytes were retrieved. Redistribution terms for CPG’s separate genotype and alignment attachments were not verified.

## Downloaded and inspected

| ID | Source and local filename under `.audit-inputs/` | Bytes | SHA-256 |
|---|---|---:|---|
| VCF23 | [CPG-linked official genotype archive](https://drive.google.com/file/d/1TDVLSQ04B-TxDMxm9DDxRNthTr_APv7l/view?usp=share_link) · `loxafr3.mammoth_fixed_derived.vcf.gz` | 139,409,118 | `fd840fa34f4f5b1c96123b321c18e459d86bd2552d0a2844a96ca7dbb154ceb5` |
| MT21 | [CPG-linked van der Valk et al. 2021 alignment](https://drive.google.com/file/d/1lFVNe_VfgpBCKHFz7bU6p7AeDpp9fbZ6/view?usp=sharing) · `cpg_mito_alignment` (server filename `Diez-Pecnerova-Valk-etal-2021-mitogenomes.fasta.gz`) | 240,323 | `e7e49192ee42e012fdf3be0a3bea4be2f065a49bcaaf84583b4af685fd470d8f` |
| P22-F | [Van der Valk et al. 2022 Figures S1–S6](https://ars.els-cdn.com/content/image/1-s2.0-S2589004222010987-mmc1.pdf) · `2022_figures.pdf` | 488,942 | `b50880356bb990fdb70208a871218be075b4b9e51e7640c26e89f57ca9672990` |
| P22-T1 | [Van der Valk et al. 2022 Table S1](https://ars.els-cdn.com/content/image/1-s2.0-S2589004222010987-mmc2.xlsx) · `2022_s1.xlsx` | 11,906 | `9bb0e96c6760f1d7c04132753a162784894815d8f5966a1f26944e8fcbdff8dd` |
| P23 | [Díez-del-Molino et al. 2023 full text, Copenhagen](https://curis.ku.dk/ws/files/346578938/1_s2.0_S0960982223004049_main.pdf) · `2023_main.pdf` | 3,398,957 | `1342d0d5a13af5afaa4c5e2209e1a536a1ccc7aac8df12fc39e7a5d7fc20dd70` |
| P23-F | [Díez-del-Molino et al. 2023 Figures S1–S2](https://ars.els-cdn.com/content/image/1-s2.0-S0960982223004049-mmc1.pdf) · `2023_s1.pdf` | 412,427 | `6e9495419e2cf76f8fe643c1ebd006f846bb7c6afa177d0978e97540d44d9aa6` |
| P23-T1 | [Díez-del-Molino et al. 2023 Table S1](https://ars.els-cdn.com/content/image/1-s2.0-S0960982223004049-mmc2.xlsx) · `2023_s1.xlsx` | 130,102 | `6875c192b880bf3d64e6939633dcf3215c55b3ab38da41019dd9f82d56585a78` |
| P23-T2 | [Díez-del-Molino et al. 2023 Table S2](https://ars.els-cdn.com/content/image/1-s2.0-S0960982223004049-mmc3.xlsx) · `2023_s2.xlsx` | 104,779 | `aea1d088acb1be5119d956367e11a8509bc5ec6d5695cc17da667615a596f73d` |
| P24 | [Dehasque et al. 2024 full text, Copenhagen](https://curis.ku.dk/ws/files/401202016/1_s2.0_S0092867424005774_main.pdf) · `2024_main.pdf` | 6,141,718 | `e68ecf0d8ec90db3201e8bcf14a9e108bb2af763067f25abf342d6a2af9d6c34` |
| P24-T1 | [Dehasque et al. 2024 Table S1](https://ars.els-cdn.com/content/image/1-s2.0-S0092867424005774-mmc1.xlsx) · `2024_mmc1.xlsx` | 19,291 | `05be5ba07b86671ee7b6d71eb74900d2d6e38eb6dcffff48c600376a0a058731` |
| P25-HOST | [Guinet et al. 2025 Table S1](https://ars.els-cdn.com/content/image/1-s2.0-S0092867425009171-mmc1.xlsx) · `2025_host_mmc1.xlsx` | 777,798 | `ab3dd90aebe98ddc021b25df5d1b272ddfc1979e163de32207b2f240d2af518f` |

## Additional sources inspected online

| ID | Source | Audit use |
|---|---|---|
| CPG | [Centre for Palaeogenetics data and scripts](https://palaeogenetics.com/data-and-scripts/) | Publisher provenance for both Drive attachments. |
| P22 | [Van der Valk et al. 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9382235/) · [Analysis scripts](https://github.com/tvandervalk/aDNA-deletions) | Primary indel subsampling precedent, data availability and published ascertainment. |
| P23-DOI | [Díez-del-Molino et al. 2023](https://doi.org/10.1016/j.cub.2023.03.084) | Primary article identifier. Results and methods inspected via P23. |
| P24-DOI | [Dehasque et al. 2024](https://doi.org/10.1016/j.cell.2024.05.033) · [Forward simulation archive](https://zenodo.org/records/10985606) | Primary article identifier and code deposit referenced by P24. |
| P21 | [Van der Valk et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7116897/) | Chukochya age estimates, Kanchalan origin, mitogenome provenance and earlier fixed-derived comparison. |
| P26-RNA | [Mármol-Sánchez et al. 2026](https://doi.org/10.1016/j.cell.2025.10.025) | STAR Methods specimen localities for Yuka and Oimyakon. |
| P15/P17 | [Palkopoulou et al. 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4439331/) · [Rogers and Slatkin 2017](https://doi.org/10.1371/journal.pgen.1006601) | Early two-genome comparison and raw-read provenance. |
| P17-MT/P25-MT | [Chang et al. 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5361112/) · [Thorpe et al. 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11980863/) | Context and future crosswalk for geographically broad mitochondrial datasets. |
| P24-MSC | [Nagel et al. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11637557/) · [Dryad mtDNA listing](https://doi.org/10.5061/dryad.4mw6m90h0) | Sampling-time simulations, single-woolly-mammoth nuclear example and alternative mitochondrial FASTA. |
| P25-BC | [Dehasque et al. 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12461089/) · [Zenodo code archive](https://zenodo.org/records/15604652) | Broader geographic context and admixture caveat. |
| ENA22 | [ERS11966670](https://www.ebi.ac.uk/ena/browser/api/xml/ERS11966670) · [ERS11966671](https://www.ebi.ac.uk/ena/browser/api/xml/ERS11966671) | Public XML aliases Wra24.0k and Chu31.9k support the 2022 assignment. |
| P26-SEX | [Moots et al. 2026](https://doi.org/10.1016/j.cub.2026.07.023) | Broad specimen survey with deliberately shallow sex-inference sequence deposits. |

## Access record

- The web DOI resolver did not serve either Cell Press article directly. Institutional PDFs were retrieved and used. The official VCF Drive viewer exposed the filename but showed a sign-in link. The unsigned public download endpoint returned the ordinary Drive confirmation form, followed by a successful one-byte preflight and full attachment download. No account, cookies from a signed-in session, or restricted route was used.
- The CPG mitochondrial Drive viewer did not load via the web reader. The public attachment URL served a 240,323-byte gzip. The compressed alignment was read locally to EOF.
- PMC supplement endpoints for the 2022 PDF and XLSX returned browser-check HTML. Publisher-hosted versions using article PII `S2589004222010987` supplied both files. The initial guessed CDN paths ending in `S2589004222010983` returned 404. For 2024, the attempted `mmc1.pdf` path returned 404 and `mmc1.xlsx` supplied the specimen table. No unavailable source was treated as a verified data file.
- The 2025 host specimen Table S1 supplied all 12 remaining joins. A sibling XLSX exceeded the 2 MB probe cap and another sibling listed other tables. Neither contributed data to the audit. The 2024 simulation record is cited from the paper’s data statement. Direct access through the web reader failed.
- Raw archive accessions identified from the literature include PRJEB59491 (2023), PRJEB52803 (2024), PRJEB52742 (2022), PRJEB42269 (2021), PRJEB75909 (2025 British Columbia) and PRJEB122824 (2026 sex inference). The underlying reads were not downloaded. No broader processed dataset suitable for the stated nuclear endpoint was verified in this search.

## Phase 2 — Downloaded metadata, supplementary files and manifests

The following were read as metadata or study material. Sequence transfers were limited to the existing alignment and small public GenBank records. The ENA endpoint queried `result=read_run` and returned `run_accession,sample_accession,scientific_name,fastq_bytes,submitted_bytes,submitted_format`. For each size field, totals sum the numeric entries after splitting semicolon-delimited file lists. The metadata audit did not download the listed sequencing files.

| ID | Origin and local filename under `.audit-inputs/` | Bytes | SHA-256 |
|---|---|---:|---|
| MT25-Z | [Europe PMC Supplementary Files API](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11980863/supplementaryFiles) · `mt25_epmc_full.zip` | 2,324,558 | `d39c101904d5737abd6ded7d5162af1228c4fd412eb3d288361f79a36b2460fc` |
| MT25-T | Tables workbook inside MT25-Z’s inner supplement ZIP · `mt25_tables.xlsx` | 53,213 | `4c4ce25f7c159b78b50e02690b38ec0b6a4d12b6032003fbe623f824b61aac10` |
| P21-S | [Van der Valk 2021 Methods supplement](https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-021-03224-9/MediaObjects/41586_2021_3224_MOESM1_ESM.pdf) · `mt21_supp.pdf` | 4,815,348 | `7f091131b7fdffabe9298f10b2853a95b3603555363252eb27994384a59a38c5` |
| P21-T | [Van der Valk 2021 supplementary tables](https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-021-03224-9/MediaObjects/41586_2021_3224_MOESM3_ESM.xlsx) · `mt21_supp.xlsx` | 1,054,782 | `56d553eebc17dad4cd3c245279705db2e0ab2e821de6289d30e20e8d2e83cd11` |
| CHANG17-S | [Chang 2017 Supplementary Tables](https://static-content.springer.com/esm/art%3A10.1038%2Fsrep44585/MediaObjects/41598_2017_BFsrep44585_MOESM84_ESM.pdf) · `mt17_chang_supp.pdf` | 654,037 | `79feca89ab314186cc1fe0d6014859c47be226b63fd6f4a1b1498e99f04ba994` |
| MT-GB | [NCBI EFetch](https://www.ncbi.nlm.nih.gov/books/NBK25499/#chapter4.EFetch) for 65 accession-bearing CPG headers · `mt_ncbi.gb` | 2,309,233 | `0dd31803472c0535f3011e5345d87f96a8137b2d20268def45dd002edbc28015` |
| MT-GB | NCBI EFetch for numeric range KX176750–KX176794 · `mt_chang_ncbi.gb` | 1,642,986 | `6f492f500dee338f46211a026379064c03177c066f87d2fb69c8cb5877bfcbad` |
| Z24 | [Zenodo record API](https://zenodo.org/api/records/10985606) · `p2_zenodo_10985606.json` | 3,815 | `05f1f203da66a31b8f5a5f4a6f1df230f1043bc89f14947b8df320a8fd601604` |
| ENA-23 | [PRJEB59491 filereport](https://www.ebi.ac.uk/ena/portal/api/filereport?accession=PRJEB59491&result=read_run&fields=run_accession,sample_accession,scientific_name,fastq_bytes,submitted_bytes,submitted_format&format=tsv&download=false) · `ena_PRJEB59491.tsv` | 25,900 | `69de114c1d841b42c7352e71eb17f4b74938304f22770ef3bf8b75e6b2909e9b` |
| ENA-24 | [PRJEB52803 filereport](https://www.ebi.ac.uk/ena/portal/api/filereport?accession=PRJEB52803&result=read_run&fields=run_accession,sample_accession,scientific_name,fastq_bytes,submitted_bytes,submitted_format&format=tsv&download=false) · `ena_PRJEB52803.tsv` | 47,886 | `5050d5180fc9f498c512998bd96b402c30fc1de5fec5d6e9a0f32afbd9339cb2` |
| ENA-21 | [PRJEB42269 filereport](https://www.ebi.ac.uk/ena/portal/api/filereport?accession=PRJEB42269&result=read_run&fields=run_accession,sample_accession,scientific_name,fastq_bytes,submitted_bytes,submitted_format&format=tsv&download=false) · `ena_PRJEB42269.tsv` | 8,910 | `33d07266a39887282d665f4c3491c930c5a45aa218d6f68c02574b57dec36e01` |
| ENA-25-BC | [PRJEB75909 filereport](https://www.ebi.ac.uk/ena/portal/api/filereport?accession=PRJEB75909&result=read_run&fields=run_accession,sample_accession,scientific_name,fastq_bytes,submitted_bytes,submitted_format&format=tsv&download=false) · `ena_PRJEB75909.tsv` | 6,155 | `70ac807c4fa0a1fc8de1f0a65447dca5095e1ac7822daa3a59d2d8b7b8a52b28` |
| ENA-18 | [PRJEB24361 filereport](https://www.ebi.ac.uk/ena/portal/api/filereport?accession=PRJEB24361&result=read_run&fields=run_accession,sample_accession,scientific_name,fastq_bytes,submitted_bytes,submitted_format&format=tsv&download=false) · `ena_PRJEB24361.tsv` | 1,394 | `a0e7f4f727f14aec67c4b9e861084632ac3bf975bf789b519b18c2c044d72225` |
| ENA-26 | [PRJEB122824 filereport](https://www.ebi.ac.uk/ena/portal/api/filereport?accession=PRJEB122824&result=read_run&fields=run_accession,sample_accession,scientific_name,fastq_bytes,submitted_bytes,submitted_format&format=tsv&download=false) · `ena_PRJEB122824.tsv` | 35,448 | `909e50b51cfb94a3df37c6e85d88b3e9e3ca0e7717bae75d9b8aec607a0d0706` |

### Phase 2 online sources and access notes

- [Palkopoulou et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5856550/) and [Reich Lab alignment catalog](https://reichdata.hms.harvard.edu/pub/datasets/probosc/) establish BAM availability and taxonomic scope. The [2024 NCBI BioProject cross-reference](https://www.ncbi.nlm.nih.gov/bioproject/1126522), [Dryad deposit](https://doi.org/10.5061/dryad.4mw6m90h0), and [2025 British Columbia Zenodo listing](https://zenodo.org/records/15604652) were checked for processed assets. The 2024 Zenodo web view had been inaccessible in Phase 1. Its working record API confirmed the exact contents in Phase 2.
- [Enk et al. 2016](https://doi.org/10.3389/fevo.2016.00042), [Chang et al. 2017](https://doi.org/10.1038/srep44585), [Pečnerová et al. 2017](https://doi.org/10.1002/evl3.33), and [Chacón-Duque and Thomas Thorpe et al. 2025](https://doi.org/10.1093/molbev/msaf065) are the main metadata cross-references. Phase 1 referred to the last work as Thorpe et al. The published order places co-first author Chacón-Duque first. Its Tables S1–S3 and the 2021 35-bp assembly table support the crosswalk. The [mammoth RefSeq](https://www.ncbi.nlm.nih.gov/nuccore/NC_007596.2) supplies the reference D-loop coordinates.
- The first 2025 supplement attempt at PMC returned browser-check HTML. The Oxford article request returned HTTP 403, and the first Europe PMC wrapper timed out before the end of the ZIP. The larger-timeout retry yielded a valid outer ZIP and readable inner workbook. Guessed Springer CDN URLs failed DNS during initial probes. The exact `static-content.springer.com` links from the publisher pages then yielded the 2021 and 2017 supplements. Failed responses were excluded from the evidence tables.
- The Phase 2 literature sources are cited alongside their inspected experiments in [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md). The accession-linked specimen table is [MITOCHONDRIAL_METADATA.csv](MITOCHONDRIAL_METADATA.csv). The original Phase 1 attachments and four Phase 1 deliverables are preserved, with Phase 2 sections appended to the three requested reports.
