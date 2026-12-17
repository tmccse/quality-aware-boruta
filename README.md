# quality-aware-boruta

Code and derived results for the paper:

> T. M. Chowdhury and A. R. M. Kamal, "Tree Depth and Sample-Quality-Associated Features: Two Hidden Factors in Boruta Selection for RNA-Seq Data Classification." Preprint of the first version: arXiv:2610.33307.

The paper measures how Boruta, a widely used feature selector, behaves in large multi-class RNA-seq data. The Random Forest depth used inside Boruta changes which genes are selected: in TCGA pan-cancer data, depth 5, within the range BorutaPy recommends, overlapped the unlimited-depth selection by Jaccard 0.37 against 0.84–0.93 between seeds, and gave less accurate small panels in cross-validation, on the locked test set and in the independent CPTAC cohort. The effect follows the depth that unrestricted trees reach (the realized depth). About a third of the candidate genes track sample quality within class; a within-class quality filter removes them before selection without measurable change in TCGA test accuracy but improved balanced accuracy in CPTAC by 6 to 17 percentage points. The analyses cover TCGA pan-cancer classification (33 cancer types) and breast cancer PAM50 subtyping, each with a locked test set, and two independent cohorts: SCAN-B (selection repeated inside the cohort) and CPTAC (TCGA-trained panels applied unchanged).

## The selector

The quality-aware pipeline runs inside every training fold:

1. Expression filter: keep genes with TPM > 1 in at least 20 training samples.
2. Quality filter: drop genes whose within-class correlation with log10(detected genes) exceeds 0.3 in absolute value.
3. Category-aware ANOVA F pre-filter: 3,000 candidates, with quotas for protein-coding, lncRNA, miRNA and other genes.
4. Boruta with 300 trees of unlimited depth, at most 50 iterations, alpha = 0.05, three seeds; genes ranked by seed-averaged hit rate.
5. Panel size by the one-standard-error rule.

The Boruta implementation follows BorutaPy and is written out in the notebooks (and in `revision/common.py` for the revision notebooks); `P1_R05` compares it with BorutaPy.

## Notebooks

Run all notebooks from the repository root: each one reads only what earlier ones saved.

<!-- NOTEBOOK-TABLE:START -->
**Main analyses** (run in numerical order)

| No. | Notebook | What it does | Writes to |
| --- | --- | --- | --- |
| 01 | [`01_tcga_download_v2.ipynb`](01_tcga_download_v2.ipynb) | Downloads TCGA RNA-seq (STAR–Counts, GENCODE v36) for 33 projects from the GDC API and checks MD5 sums | `data/` |
| 02 | [`02_cohort_qc_splits.ipynb`](02_cohort_qc_splits.ipynb) | Builds the cohort (one sample per patient), gene categories, QC flags, the locked 20% test set and 3 × 5-fold CV splits | `data/processed/` |
| 03 | [`03_boruta_decision_point.ipynb`](03_boruta_decision_point.ipynb) | Runs the Boruta depth grid on the pan-cancer task (9 depths, 5 folds, 3–5 seeds) | `results/03_boruta_decision/` |
| 04 | [`04_characterization.ipynb`](04_characterization.ipynb) | Characterises selections by depth: gene properties, marker coverage, accuracy | `results/04_depth_characterisation/` |
| 05 | [`05_quality-aware_hybrid_selector.ipynb`](05_quality-aware_hybrid_selector.ipynb) | Quality association of candidate genes and the quality-aware pipeline in CV | `results/05_quality_aware/` |
| 06 | [`06_final_hybrid_selector.ipynb`](06_final_hybrid_selector.ipynb) | Final pipelines on the full development set; locked test set | `results/06_final_test/` |
| 07 | [`07_second_dataset_brca_pam50.ipynb`](07_second_dataset_brca_pam50.ipynb) | Second task: TCGA-BRCA PAM50 subtypes (labels from cBioPortal) | `results/07_brca_pam50/` |
| 08 | [`08_Permutation-importance_second_cross_validation.ipynb`](08_Permutation-importance_second_cross_validation.ipynb) | Robustness checks: realized depth, permutation importance, second CV repeat | `results/08_reviewer_checks/` |
| 09 | [`09_Figures_and_results.ipynb`](09_Figures_and_results.ipynb) | Figures and values for the paper | `results/figures_paper1/` |
| 10 | [`10_boruta_depth_effect_sample_size.ipynb`](10_boruta_depth_effect_sample_size.ipynb) | Sample size vs number of classes as the driver of the depth effect | `results/10_sample_size/` |

**Revision analyses** (`P1_R*`; most use `revision/common.py`, and their designs and decision rules are recorded in [`revision/declared_rules.md`](revision/declared_rules.md) before each was run)

| No. | Notebook | What it does | Needs | Writes to |
| --- | --- | --- | --- | --- |
| R01 | [`P1_R01_iterations.ipynb`](P1_R01_iterations.ipynb) | Boruta convergence: the pan-cancer depth grid run to 200 iterations | 03 | `results/P1_R01_iterations/` |
| R02 | [`P1_R02_complexity.ipynb`](P1_R02_complexity.ipynb) | Depth against other limits on tree complexity (minimum leaf size, maximum leaf nodes) | 03 | `results/P1_R02_complexity/` |
| R03 | [`P1_R03_quota_ablation.ipynb`](P1_R03_quota_ablation.ipynb) | Category quotas and the quality filter, with and without each other | 03, 05 | `results/P1_R03_quota_ablation/` |
| R04 | [`P1_R04_scanb_depth.ipynb`](P1_R04_scanb_depth.ipynb) | SCAN-B (GEO GSE96058): downloads the data and reruns the depth grid and the quality filter inside the cohort | network | `results/P1_R04_scanb_depth/` |
| R05 | [`P1_R05_borutapy.ipynb`](P1_R05_borutapy.ipynb) | Our Boruta implementation against BorutaPy | 03 | `results/P1_R05_borutapy/` |
| R09 | [`P1_R09_qc_dev_only.ipynb`](P1_R09_qc_dev_only.ipynb) | The QC exclusion rule with development-only and label-free references; the excluded tumours classified | 06 | `results/P1_R09_qc_dev_only/` |
| R10 | [`P1_R10_quality_covariates.ipynb`](P1_R10_quality_covariates.ipynb) | What the quality measure captures: library size, a coupling-free count, purity (downloaded), proliferation, plate and tissue source site | 05, R04 | `results/P1_R10_quality_covariates/` |
| R11 | [`P1_R11_elastic_net.ipynb`](P1_R11_elastic_net.ipynb) | Boruta against multinomial Elastic Net and ANOVA F rankings | 03, 05, R03 | `results/P1_R11_elastic_net/` |
| R07 | [`P1_R07_confidence_intervals.ipynb`](P1_R07_confidence_intervals.ipynb) | Confidence intervals for the depth gap, stability and accuracy differences; 3 vs 5 seeds; audit of earlier claims | 03–05, 07, R03, R04, R10, R11 | `results/P1_R07_confidence_intervals/` |
| R12 | [`P1_R12_noninferiority.ipynb`](P1_R12_noninferiority.ipynb) | Non-inferiority of the quality filter on the locked test sets (saved predictions only) | 06, 07 | `results/P1_R12_noninferiority/` |
| R06 | [`P1_R06_test_depth.ipynb`](P1_R06_test_depth.ipynb) | Depths 5, 8 and 10 on the pan-cancer locked test set (its second scoring) | 06 | `results/P1_R06_test_depth/` |
| R13 | [`P1_R13_cptac.ipynb`](P1_R13_cptac.ipynb) | CPTAC: downloads the data and applies the TCGA-trained pipelines once | 06, R06, network | `results/P1_R13_cptac/` |
| R14 | [`P1_R14_qc_retained.ipynb`](P1_R14_qc_retained.ipynb) | Final pipelines rerun with the 19 QC-excluded tumours retained (third scoring of the pan-cancer test set, a sensitivity check) | 06, R09 | `results/P1_R14_qc_retained/` |
| R15 | [`P1_R15_permutation_importance.ipynb`](P1_R15_permutation_importance.ipynb) | Exports notebook 08's importance-measure check (impurity vs permutation importance) for the Supplementary Data; nothing refitted | 03, 08 | `results/P1_R15_permutation_importance/` |

The table lists the revision notebooks in an order that respects these dependencies. There is no `P1_R08`: that analysis (tentative genes by depth) is reported by `P1_R01`. `P1_R15` only reads files saved by notebook 08 and does not use `revision/common.py`.

**Supplementary Data** (runs last)

| No. | Notebook | What it does | Writes to |
| --- | --- | --- | --- |
| S | [`P1_Supplementary_tables.ipynb`](P1_Supplementary_tables.ipynb) | Builds the Supplementary Data of the paper (Tables S1–S17: one workbook with a README sheet, the same tables as CSVs, and a zip with the description) from saved results only | `results/supplementary_rev1/` |
<!-- NOTEBOOK-TABLE:END -->

A step-by-step description of the workflow (data flow, inputs and outputs of every notebook, run times, safeguards, and the notebook behind each figure and table) is in [`docs/WORKFLOW.md`](docs/WORKFLOW.md). The Supplementary Data tables are described in [`docs/Supplementary_Data_Description.pdf`](docs/Supplementary_Data_Description.pdf).

## Repository layout

```
quality-aware-boruta/
├── 01_*.ipynb … 10_*.ipynb   main notebooks, run from this folder
├── P1_R*.ipynb               revision analyses
├── P1_Supplementary_tables.ipynb   Supplementary Data of the paper
├── revision/                 common.py (shared settings) and declared_rules.md (rules declared before each analysis)
├── requirements.txt          exact package versions
├── results/                  small derived outputs: rankings, decisions, metrics, figures
├── supplementary_data/       sample lists, splits, QC flags and gene categories
├── docs/                     WORKFLOW.md and the description of the Supplementary Data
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

The analyses were run with Python 3.10.12 on a 47-core server with 500 GB RAM, with up to 15 Boruta runs in parallel. The 400 Boruta runs of the main experiments took about 840 CPU-hours; the expression matrices need about 3 GB of RAM to load.

## Data

- TCGA RNA-seq and clinical data: NCI Genomic Data Commons, open-access tier (https://portal.gdc.cancer.gov; Data Release 46.0), downloaded by notebook 01.
- PAM50 labels: TCGA PanCancer Atlas via cBioPortal (study `brca_tcga_pan_can_atlas_2018`), downloaded by notebook 07.
- SCAN-B: GEO series GSE96058, downloaded by `P1_R04`.
- CPTAC-2 and CPTAC-3 RNA-seq: NCI Genomic Data Commons, open-access tier (same STAR–Counts pipeline as TCGA), downloaded by `P1_R13`.
- Tumour purity: TCGA PanCanAtlas ABSOLUTE calls (GDC file 4f277128-f793-4354-a13d-30cc7fe9f6b5), downloaded by `P1_R10`.

The data remain subject to the terms of their providers.

## Citation

Please cite the paper (see `CITATION.cff`). The archived release of this repository can be cited by its Zenodo DOI: [10.5281/zenodo.24868917](https://doi.org/10.5281/zenodo.24868917).

## Licence

Code: MIT licence (see `LICENSE`). Fonts: SIL Open Font License 1.1.
