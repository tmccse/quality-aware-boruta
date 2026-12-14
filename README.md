# quality-aware-boruta

Quality-aware hybrid Boruta gene selection, ensemble classification and cancer-specific gene signatures for TCGA RNA-seq data. This repository holds the code and the derived results of two papers:

| Paper | Notebooks | Release |
| --- | --- | --- |
| **Paper 1.** T. M. Chowdhury and A. R. M. Kamal, "Tree Depth and Sample-Quality-Associated Features: Two Hidden Factors in Boruta Selection for RNA-Seq Data Classification." Preprint: arXiv:[identifier]. | 01–10 | v1.0 |
| **Paper 2.** T. M. Chowdhury and A. R. M. Kamal, "Ensemble Classification and Cancer-Specific Gene Signatures from Quality-Aware Hybrid Gene Selection in TCGA RNA-Seq." Manuscript for *Genes* (MDPI); notebooks added in release v2.0. | 11–15 | v2.0 |

Paper 2 builds on the cohort, splits and gene rankings created by notebooks 01–10, so both papers share one repository. Each release is archived on Zenodo with its own DOI.

## The selector

The quality-aware hybrid selector runs inside every training fold:

1. Expression filter: keep genes with TPM > 1 in at least 20 training samples.
2. Quality filter: drop genes whose within-class correlation with log10(detected genes) exceeds 0.3 in absolute value.
3. Category-aware ANOVA F pre-filter: 3,000 candidates, with quotas for protein-coding, lncRNA, miRNA and other genes.
4. Boruta with 300 trees of unlimited depth, at most 50 iterations, alpha = 0.05, three seeds; genes ranked by seed-averaged hit rate.
5. Panel size by the one-standard-error rule.

The Boruta implementation follows BorutaPy and is written out in the notebooks.

## Notebooks

Run the notebooks in order from the repository root: each one reads what the previous ones saved.

<!-- NOTEBOOK-TABLE:START -->
| No. | Notebook | Paper | What it does | Writes to |
| --- | --- | --- | --- | --- |
| 01 | `01_*.ipynb` | 1, 2 | Downloads TCGA RNA-seq (STAR–Counts, GENCODE v36) for 33 projects from the GDC API and checks MD5 sums | `data/` |
| 02 | `02_*.ipynb` | 1, 2 | Builds the cohort (one sample per patient), gene categories, QC flags, the locked 20% test set and 3 × 5-fold CV splits | `data/processed/` |
| 03 | `03_*.ipynb` | 1 | Runs the Boruta depth grid on the pan-cancer task (9 depths, 5 folds, 3–5 seeds) | `results/03_boruta_decision/` |
| 04 | `04_*.ipynb` | 1 | Characterises selections by depth: gene properties, marker coverage, accuracy | `results/04_depth_characterisation/` |
| 05 | `05_*.ipynb` | 1 | Quality association of candidate genes and the quality-aware pipeline in CV | `results/05_quality_aware/` |
| 06 | `06_*.ipynb` | 1, 2 | Final pipelines on the full development set; locked test set, opened once | `results/06_final_test/` |
| 07 | `07_*.ipynb` | 1, 2 | Second task: TCGA-BRCA PAM50 subtypes (labels from cBioPortal) | `results/07_brca_pam50/` |
| 08 | `08_*.ipynb` | 1 | Robustness checks: realized depth, permutation importance, second CV repeat | `results/08_reviewer_checks/` |
| 09 | `09_*.ipynb` | 1 | Figures and values for Paper 1 | `results/` |
| 10 | `10_*.ipynb` | 1 | Sample size vs number of classes as the driver of the depth effect | `results/10_sample_size/` |
| 11 | `11_*.ipynb` | 2 | Five learners, voting, stacking and a hierarchical model under pre-declared rules; second, declared test-set use | `results/11_ensemble/` |
| 12 | `12_*.ipynb` | 2 | Site-grouped CV with the selector rerun in each fold; SKCM and QC checks | `results/12_robustness/` |
| 13 | `13_*.ipynb` | 2 | Stage I tumour vs adjacent normal: PyDESeq2, GO/KEGG enrichment, five-gene panels, held-out patients | `results/13_early_stage/` |
| 14 | `14_*.ipynb` | 2 | External transfer of the PAM50 panel to SCAN-B (GEO GSE96058) | `results/14_external/` |
| 15 | `15_*.ipynb` | 2 | Figures, values and supplementary tables for Paper 2 | `results/figures_paper2/`, `results/supplementary_paper2/` |
<!-- NOTEBOOK-TABLE:END -->

## Repository layout

```
quality-aware-boruta/
├── 01_*.ipynb … 15_*.ipynb   notebooks, run from this folder
├── requirements.txt          exact package versions
├── results/                  small derived outputs: rankings, decisions, metrics, figures
├── supplementary_data/       sample lists, splits, QC flags and gene categories
├── fonts/                    Liberation fonts used in the figures (SIL Open Font License)
├── collect_requirements.py   rebuilds requirements.txt from the notebooks' imports
└── prepare_repo.py           copies notebooks and results from a working folder into this layout
```

Not included, because they are large and can be recreated: the downloaded expression data and matrices in `data/`, the cached model probabilities and the per-run Boruta files.

## Setup

```bash
git clone https://github.com/tmccse/quality-aware-boruta.git
cd quality-aware-boruta
python3.10 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt jupyter
```

The analyses were run with Python 3.10.12 on a 47-core server with 500 GB RAM, 15 Boruta runs in parallel with 3 threads each. The full pan-cancer Boruta workload is about 840 CPU-hours; the expression matrices need about 3 GB of RAM to load.

## Data

- TCGA RNA-seq and clinical data: NCI Genomic Data Commons, open-access tier (https://portal.gdc.cancer.gov; Data Release 46.0), downloaded by notebook 01.
- PAM50 labels: TCGA PanCancer Atlas via cBioPortal (study `brca_tcga_pan_can_atlas_2018`), downloaded by notebook 07.
- SCAN-B: GEO accession GSE96058, downloaded by notebook 14.

The data remain subject to the terms of their providers.

## Citation

Please cite the paper whose analyses you use (see `CITATION.cff`). The archived release of this repository can be cited by its Zenodo DOI: [Zenodo DOI].

## Licence

Code: MIT licence (see `LICENSE`). Fonts: SIL Open Font License 1.1.
