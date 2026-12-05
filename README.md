# quality-aware-boruta

Code and derived results for the paper:

> T. M. Chowdhury and A. R. M. Kamal, "Tree Depth and Sample-Quality-Associated Features: Two Hidden Factors in Boruta Feature Selection for High-Dimensional RNA-Seq Classification." Preprint: arXiv:2610.33307.

The paper shows that the Random Forest depth used inside Boruta changes which genes are selected in large multi-class RNA-seq data, and that about a third of pre-filtered candidate genes track sample quality within class. It proposes a quality-aware hybrid selector and evaluates it on TCGA pan-cancer classification (33 cancer types) and breast cancer PAM50 subtyping, each with a locked test set.

## The selector

The quality-aware hybrid selector runs inside every training fold:

1. Expression filter: keep genes with TPM > 1 in at least 20 training samples.
2. Quality filter: drop genes whose within-class correlation with log10(detected genes) exceeds 0.3 in absolute value.
3. Category-aware ANOVA F pre-filter: 3,000 candidates, with quotas for protein-coding, lncRNA, miRNA and other genes.
4. Boruta with 300 trees of unlimited depth, at most 50 iterations, alpha = 0.05, three seeds; genes ranked by seed-averaged hit rate.
5. Panel size by the one-standard-error rule.

The Boruta implementation follows BorutaPy and is written out in the notebooks.

## Notebooks

Run the notebooks in order from the repository root: each one reads what the previous ones saved. `P1_S` runs last.

<!-- NOTEBOOK-TABLE:START -->
| No. | Notebook | What it does | Writes to |
| --- | --- | --- | --- |
| 01 | [`01_tcga_download_v2.ipynb`](01_tcga_download_v2.ipynb) | Downloads TCGA RNA-seq (STAR–Counts, GENCODE v36) for 33 projects from the GDC API and checks MD5 sums | `data/` |
| 02 | [`02_cohort_qc_splits.ipynb`](02_cohort_qc_splits.ipynb) | Builds the cohort (one sample per patient), gene categories, QC flags, the locked 20% test set and 3 × 5-fold CV splits | `data/processed/` |
| 03 | [`03_boruta_decision_point.ipynb`](03_boruta_decision_point.ipynb) | Runs the Boruta depth grid on the pan-cancer task (9 depths, 5 folds, 3–5 seeds) | `results/03_boruta_decision/` |
| 04 | [`04_characterization.ipynb`](04_characterization.ipynb) | Characterises selections by depth: gene properties, marker coverage, accuracy | `results/04_depth_characterisation/` |
| 05 | [`05_quality-aware_hybrid_selector.ipynb`](05_quality-aware_hybrid_selector.ipynb) | Quality association of candidate genes and the quality-aware pipeline in CV | `results/05_quality_aware/` |
| 06 | [`06_final_hybrid_selector.ipynb`](06_final_hybrid_selector.ipynb) | Final pipelines on the full development set; locked test set, opened once | `results/06_final_test/` |
| 07 | [`07_second_dataset_brca_pam50.ipynb`](07_second_dataset_brca_pam50.ipynb) | Second task: TCGA-BRCA PAM50 subtypes (labels from cBioPortal) | `results/07_brca_pam50/` |
| 08 | [`08_Permutation-importance_second_cross_validation.ipynb`](08_Permutation-importance_second_cross_validation.ipynb) | Robustness checks: realized depth, permutation importance, second CV repeat | `results/08_reviewer_checks/` |
| 09 | [`09_Figures_and_results.ipynb`](09_Figures_and_results.ipynb) | Figures and values for the paper | `results/figures_paper1/` |
| 10 | [`10_boruta_depth_effect_sample_size.ipynb`](10_boruta_depth_effect_sample_size.ipynb) | Sample size vs number of classes as the driver of the depth effect | `results/10_sample_size/` |
| S | [`P1_S_supplementary_tables.ipynb`](P1_S_supplementary_tables.ipynb) | Builds the supplementary data of the paper (one workbook, README sheet first, plus CSVs) from saved results only | `results/supplementary_paper1/` |
<!-- NOTEBOOK-TABLE:END -->

A step-by-step description of the workflow (data flow diagram, inputs and outputs of every notebook, run times, safeguards, and the notebook behind each figure and table) is in [`docs/WORKFLOW.md`](docs/WORKFLOW.md).

## Repository layout

```
quality-aware-boruta/
├── 01_*.ipynb … 10_*.ipynb   notebooks, run from this folder
├── P1_S_*.ipynb              supplementary data of the paper
├── requirements.txt          exact package versions
├── results/                  small derived outputs: rankings, decisions, metrics, figures
├── supplementary_data/       sample lists, splits, QC flags and gene categories
├── docs/WORKFLOW.md          workflow: data flow, inputs and outputs, safeguards, figure map
└── fonts/                    Liberation fonts used in the figures (SIL Open Font License)
```

Not included, because they are large and can be recreated: the downloaded expression data and matrices in `data/`, and the per-run Boruta files.

## Setup

```bash
git clone https://github.com/tmccse/quality-aware-boruta.git
cd quality-aware-boruta
python3.10 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt jupyter
```

The analyses were run with Python 3.10.12 on a 47-core server with 500 GB RAM, 15 Boruta runs in parallel with 3 threads each. The full Boruta workload of the paper is about 840 CPU-hours; the expression matrices need about 3 GB of RAM to load.

## Data

- TCGA RNA-seq and clinical data: NCI Genomic Data Commons, open-access tier (https://portal.gdc.cancer.gov; Data Release 46.0), downloaded by notebook 01.
- PAM50 labels: TCGA PanCancer Atlas via cBioPortal (study `brca_tcga_pan_can_atlas_2018`), downloaded by notebook 07.

The data remain subject to the terms of their providers.

## Citation

Please cite the paper (see `CITATION.cff`). The archived release of this repository can be cited by its Zenodo DOI: [10.5281/zenodo.24868917](https://doi.org/10.5281/zenodo.24868917).

## Related repository

A follow-up study (ensemble classification, site-grouped validation, external transfer and stage I tumour versus adjacent-normal gene signatures) builds on the cohort, splits and gene rankings produced here; its code will be released in a separate repository.

## Licence

Code: MIT licence (see `LICENSE`). Fonts: SIL Open Font License 1.1.
