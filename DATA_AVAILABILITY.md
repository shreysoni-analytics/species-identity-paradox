# Data availability and provenance

## Included in this workspace

The repository contains derived selection and score files, source-linked specimen metadata and duplicate decisions, a frozen partition and mask manifest, and an audit trail. The score tables have counts, distances and specimen IDs. They do not contain aligned nucleotide strings, per-site genotypes or raw sequencing reads. Original article supplements, archive downloads, and private verification intermediates are outside the proposed Git contents. See [SOURCE_MANIFEST.md](SOURCE_MANIFEST.md) for provenance and the distinction between verified downloads and catalogue estimates.

## Retrieve the mitochondrial source for full reproduction

1. Consult the provider’s data access and reuse terms. Obtain the 2021 mitochondrial genome alignment through the Centre for Palaeogenetics’s official page or its linked public download. [CPG data and scripts](https://palaeogenetics.com/data-and-scripts/) · [Official Drive alignment](https://drive.google.com/file/d/1lFVNe_VfgpBCKHFz7bU6p7AeDpp9fbZ6/view?usp=sharing)
2. Store the original compressed attachment under `.audit-inputs/cpg_mito_alignment`. Keep the bytes as downloaded. The engine detects gzip from the file header.
3. Check the original size of **240,323 bytes** and SHA-256 `e7e49192ee42e012fdf3be0a3bea4be2f065a49bcaaf84583b4af685fd470d8f`. A different file version would need provenance review and lies outside the frozen experiment.

The alignment is associated with the 2021 mammoth phylogenomics study. The crosswalk also draws on older mitochondrial work, subsequent curated metadata, and public accession records. [van der Valk et al. 2021](https://doi.org/10.1038/s41586-021-03224-9) · [Chacón-Duque et al. 2025](https://doi.org/10.1093/molbev/msaf065)

## Nuclear source and redistribution

The CPG candidate-derived genotype archive was inspected in earlier phases, and the result remains **NO-GO** for estimating nuclear discovery bias or false fixation. The archive is not needed for the manuscript numerical audit, figures, tests, or mitochondrial reproduction. The 122,032 difference between the published filtered count and the literal released-GT screen remains unresolved. [Nuclear data audit](DATA_AUDIT.md) · [Díez-del-Molino et al. 2023](https://doi.org/10.1016/j.cub.2023.03.084)

Redistribution permissions for the original nuclear and mitochondrial archives were not verified. Keep third-party genomic data and downloads under the ignored `.audit-inputs/` root. Check the candidate Git file list before staging, especially if source files were downloaded to an alternate location. The finished report and figures are derived project outputs.
