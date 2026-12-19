# Replication package: machine learning analysis strand

**Paper:** Lecoutere, E., Kruseman, G., Muchiri, C., and Singaraju, N. (forthcoming). *Gendered Dreams and Realities: A Machine Learning Analysis of Qualitative Data on Community Gender Climate and Youth Aspirations.* Journal of Development Studies.

This package contains the code and configuration files that reproduce the reported results of the machine learning (ML) analysis strand of the paper: the community-level indices constructed from the classified text fragments, the hypothesis tests H1-H6, the external validation of the text-based indices against the official community scores, the within-community gender contrasts, the pattern-detection exercises (community typology and out-of-country prediction), the robustness checks across coverage variants and compositional transforms, and the reported figures.

## Scope

The package starts from the ML-classified fragment dataset (the study's data deposit). It contains only the analyses reported in the paper and its online supplementary material (OSM). It deliberately does not contain:

- the ML classification pipeline itself (three-step supervised classification; documented in the companion methods article, with its validation in OSM 7 of the paper; its code and artifacts are deposited separately);
- the statistical analysis strand (Stata; OSM 9 of the paper);
- the selection of illustrative qualitative quotes (manual selection, Section 4.4.3 of the paper);
- exploratory analyses that are not reported in the paper or its OSMs.

## Contents

```
code/                          analysis scripts (run from this directory)
  master_table.py              v0.4.1  Step A community master table (per coverage variant)
  build_memo_indices.py        v1.4.1  probability-weighted, EB-shrunk ML strand indices
  coda_transforms.py            v1.2.0  isometric log-ratio (ILR) coordinates per variant
  hypothesis_tests.py          v0.3.0  Spearman tests, bootstrap CIs, BH-FDR, context
                                       control, gender-difference series, paired Wilcoxon
  mediation.py                 v0.1.4  community PROCESS-style path models + fragment arm
  mediation_fragment_gender.py v0.1.0  gender-stratified fragment arm + joint Wald
  typology_ml.py               v0.3.3  k-means stability, adjusted Rand, LOCO prediction
  descriptives.py              v0.1.1  descriptive tables by region and country
  memo_figures.py              v1.3.2  validation correlations + correlation heatmap
  community_scatter_figures.py v0.4.0  community scatter suite (figC03, figC13a/b)
  src/data_engineering/        shared configuration loader and run logbook
config/                        generic configuration files (two-level standard)
  specific_config/             study-specific configuration files
MANIFEST.md                    reported item to script/config/input/output mapping
```

## Software

Python 3.10 or later with: pandas, numpy, scipy, statsmodels, scikit-learn, matplotlib, networkx.

## Inputs required (from the data deposits)

Place the following in `<project>/input_data/` (exact file names are set in the specific configs):

1. the ML-classified fragment dataset, conservative and inclusive coverage variants (flat inference results; the input of every downstream analysis);
2. the official community scores of Lopez, Frelat and Badstue (2022, *PLOS ONE* 17(3): e0263771) - gender climate, opportunity, connectivity - deposited at Zenodo, DOI 10.5281/zenodo.4395535;
3. the indicator context file.

## How to run

All scripts follow the same two-level configuration standard: each reads a generic config (`config/<script>_config.json`) and a specific config (`config/specific_config/<script>_specific.json`) from the project directory, takes the project directory as its only argument, appends a row to the run logbook, and writes to the project's `outputs/` tree. No paths or values are hardcoded in the scripts.

1. Create a project directory (referred to below as `<project>`).
2. Copy the `config/` folder of this package into it.
3. Place the deposited input files into `<project>/input_data/`.
4. From the `code/` directory, run the scripts in this order, each with `--project-dir <project>`:

```
python master_table.py            --project-dir <project>   # 1. Step A master tables
python build_memo_indices.py      --project-dir <project>   # 2. ML strand indices + support
python coda_transforms.py         --project-dir <project>   # 3. ILR coordinates per variant
python hypothesis_tests.py        --project-dir <project>   # 4. H1-H5, gender differences, Wilcoxon
python mediation.py               --project-dir <project>   # 5. H6 community + fragment arm
python mediation_fragment_gender.py --project-dir <project> # 6. H6 gender-stratified arm
python typology_ml.py             --project-dir <project>   # 7. typology + LOCO prediction
python descriptives.py            --project-dir <project>   # 8. descriptive tables
python memo_figures.py            --project-dir <project>   # 9. validation + heatmap figures
python community_scatter_figures.py --project-dir <project> # 10. community scatter figures
```

Step 6 reads the fragment-arm output of step 5 and verifies it with a built-in replication check (`match=True` on both outcomes is the pass criterion). Robustness across coverage variants (conservative, inclusive, floor-5) is obtained by setting the coverage variant in the specific configs and rerunning steps 1-4; the floor-5 variant uses the conservative master variant by configuration. Seeds are fixed (seed 42; 5,000 bootstrap draws; permutation checks 100 repeats), so reruns are bit-for-bit reproducible.

## Notes

- Multiplicity control: Benjamini-Hochberg FDR is applied across the full per-variant test grid; the q-values reported in the paper are grid-wide, not within-table.
- `memo_figures.py` and `community_scatter_figures.py` each produce a full figure suite; only the figures cited in the paper and OSM 10 are part of the reported record (see MANIFEST.md). The calibration figure in the memo suite reads classification-stage agreement tables that ship with the classification deposit (OSM 7), not with this package.
- All scripts carry version headers with change logs; the versions in this package are the exact versions that produced the reported results.
## Citation

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25415914.svg)](https://doi.org/10.5281/zenodo.25415914)

Release v1.0.0 of this repository, which accompanies the paper's online supplementary material, is archived on Zenodo with DOI [10.5281/zenodo.25415914](https://doi.org/10.5281/zenodo.25415914). If you use this code, please cite it as specified in the [CITATION.cff](CITATION.cff) file, and cite the accompanying paper.

## License

This repository (analysis code and configuration files) is licensed under the MIT License; see the [LICENSE](LICENSE) file. Copyright (c) 2026 Gideon Kruseman (Kruseman Foresight and Metrics Consultancy) and the International Food Policy Research Institute (IFPRI).

The input data required by this package (see Inputs above) is not included in the repository and remains governed by the terms and citation requirements of its own deposits.
