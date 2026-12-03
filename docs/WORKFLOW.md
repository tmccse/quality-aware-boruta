# Workflow: Paper 1

*Tree Depth and Sample-Quality-Associated Features: Two Hidden Factors in Boruta Feature Selection for High-Dimensional RNA-Seq Classification*

This document describes how the notebooks fit together: what each one reads and writes, which steps are long, where decisions were fixed before results were seen, and which notebook produces each figure and table of the paper. It was compiled from the notebook code and the logs saved in the notebook outputs.

## 1. Overview

```mermaid
flowchart TD
    GDC[(NCI GDC<br/>TCGA RNA-seq, clinical)] --> N01
    CBIO[(cBioPortal<br/>PAM50 labels)] --> N07

    N01[01 download] -->|data/expr, clinical, manifest| N02[02 cohort, QC, splits]
    N02 -->|data/processed: matrices, samples, splits, genes| N03[03 Boruta depth grid]
    N03 -->|prefilters, runs| N04[04 depth characterisation]
    N03 -->|prefilters, runs| N05[05 quality-aware selector]
    N05 -->|accuracy, candidates| N06[06 final selector + locked test]
    N02 --> N07[07 BRCA PAM50 task + its locked test]
    N03 --> N08[08 robustness checks]
    N07 --> N08
    N03 --> N10[10 sample size and classes]
    N07 --> N10

    N04 --> N09[09 figures and values]
    N05 --> N09
    N06 --> N09
    N07 --> N09
    N08 --> N09
    N06 --> P1S[P1_S supplementary data]
    N07 --> P1S
    N02 --> P1S

    N09 --> F[Figures 2-5]
    N10 --> F6[Figure 6]
    P1S --> S[Supplementary Data]
```

Run the notebooks in numerical order from the repository root, then `P1_S`. Each notebook reads only files that earlier notebooks saved.

## 2. Steps

| Notebook | Purpose | Reads | Writes (main files) | Long steps |
| --- | --- | --- | --- | --- |
| **01** download | TCGA STAR counts and TPM per project, gene annotation, clinical data, GDC release | GDC API | `data/expr/{project}_counts.parquet`, `_tpm.parquet`; `data/manifest_star_counts.csv`, `clinical.csv`, `gene_annotation.csv`, `gdc_release.json` | Download, network-bound |
| **02** cohort, QC, splits | One tumour per patient, QC flags and exclusions, expression matrices, locked test set (20% of patients) and 3 × 5-fold CV | `data/` from 01 | `data/processed/`: `X_tumour.npy`, `X_normal.npy`, `genes.csv`, `tumour_samples.csv`, `normal_samples.csv`, `splits.csv`, `cohort_summary.csv`, `batch_r2.csv`, `early_stage_candidates.csv` | – |
| **03** Boruta decision point | Pre-filter per training fold; Boruta at depths 5, 15 and unlimited (5 folds × 3 depths × 5 seeds = 75 runs), then an extended depth grid (90 runs); stability and the depth decision | `data/processed/` | `results/03_boruta_decision/`: `prefilter_fold{f}.npy`, `runs/`, `runs_summary.csv`, `jaccard_seed_vs_depth.csv`, `nogueira_stability.csv`, `decision.json` | About 4.4 h (main grid) and 6–7 h (extended grid) |
| **04** depth characterisation | Depth curve; LR and LightGBM accuracy by depth; RNA categories and marker coverage by depth; quality association of all candidates | 03 runs and prefilters | `results/04_depth_characterisation/`: `depth_curve.csv`, `accuracy_by_depth.csv`, `gene_properties_by_depth.csv`, `marker_coverage_table.csv`, `quality_association_all_candidates.csv`, … | Accuracy fits |
| **05** quality-aware selector | Quality filter (within-type \|r\| ≤ 0.3) on training folds; 25 Boruta runs; accuracy and quality gap (300 fits); the pre-declared comparisons | `data/processed/`, 03 prefilters and runs | `results/05_quality_aware/`: `candidates_q0.3_fold{f}.npz`, `runs/`, `candidate_sets.csv`, `geneset_properties.csv`, `accuracy.csv` | 25 Boruta runs (about 87 min each, run in parallel) |
| **06** final selector, locked test | Panel size K by the one-standard-error rule; final pre-filter and 6 Boruta runs on all development samples; rankings; **locked test set, opened once** | `results/05_quality_aware/accuracy.csv` | `results/06_final_test/`: `k_choice.json`, `k_selection.csv`, `runs/`, `ranking_final.csv`, `ranking_baseline.csv`, `test_predictions.csv`, `test_results.csv`, `test_per_class_recall.csv`, `test_results_stratified_ci.csv`, `test_set_opened.json` | 6 Boruta runs (about 47 min each) |
| **07** BRCA PAM50 task | PAM50 labels (cBioPortal); folds; 120 Boruta runs over depths and pipelines; depth curve; accuracy; cross-seed comparison; **BRCA locked test, opened once** | `data/processed/`, cBioPortal API | `results/07_brca_pam50/`: `pam50_labels.csv`, `folds.csv`, `candidates_*`, `depth_curve.csv`, `accuracy.csv`, `depth_curve_cross_seed.csv`, `pancancer_depth_curve_cross_seed.csv`; `test/`: `k_choice.json`, `ranking_*.csv`, `test_*.csv`, `test_set_opened.json` | 120 short Boruta runs (about 3 min each) |
| **08** robustness checks | Check C: realised depth of unrestricted trees; Check A: impurity vs permutation importance; Check B: a second CV repeat (75 Boruta runs) | 03 prefilters, 07 folds and labels | `results/08_reviewer_checks/`: `realised_depth.csv`, `check_a_importance.csv`, `check_b_repeat1.csv` | 75 Boruta runs (about 87 min each) |
| **09** figures and values | Figures 2–5 and the numbers quoted in the text (reads saved files only) | 03, 04, 05, 07, 08 | `results/figures_paper1/`: `fig2_depth_curve`, `fig3_depth_gap_realized_depth`, `fig4_quality_associated`, `fig5_test_results` (PDF and PNG), `compute_summary.csv` | – |
| **10** sample size and classes | Realised depth vs training-set size and number of classes; Boruta on 637 samples with all 33 classes; Figure 6 | `data/processed/`, 03, 07 | `results/10_sample_size/check_b_gap_n637.csv`; `results/figures_paper1/figS1_sample_size_classes` (PDF and PNG) | Short Boruta runs (about 5 min each) |
| **P1_S** supplementary data | Supplementary Data workbook and CSVs (reads saved files only) | `data/processed/`, 06, 07 | `results/supplementary_paper1/`: `Supplementary_Data_Paper1.xlsx`, `README.csv`, one CSV per sheet | – |

Times are those recorded in the notebooks' progress logs on a 47-core server; long steps are cached and resume after an interruption.

## 3. Safeguards in the analysis design

| Safeguard | Where | Record |
| --- | --- | --- |
| Locked test sets (20% of patients, both tasks) are never used for selection, panel size or model choice | 02 (split), 06, 07 | `splits.csv` (`set = test`) |
| Each locked test set is opened once, after the rankings and panel size are saved | 06 Cell 5, 07 Cell 8 | `test_set_opened.json` (time of every opening) |
| Gene selection (pre-filter, quality filter, Boruta) runs inside each training fold only | 03, 05, 07, 08 | per-fold `prefilter_fold{f}.npy`, `candidates_*`, `runs/` |
| Panel size chosen from CV results only, by the one-standard-error rule | 06 Cell 2 | `k_choice.json`, `k_selection.csv` |
| Depth decision taken by a rule written in notebook 03; primary comparisons of the quality-aware selector declared in notebook 05 | 03, 05 Cell 6 | `decision.json`; comparisons printed in 05 |
| Replication with an independent CV repeat | 08 Check B | `check_b_repeat1.csv` |

## 4. Where each figure and table comes from

| Paper item | Notebook | File |
| --- | --- | --- |
| Figure 1 (study design) | – (drawn in LaTeX) | – |
| Figure 2 (depth curve, pan-cancer) | 09 | `results/figures_paper1/fig2_depth_curve.pdf` |
| Figure 3 (depth gap and realised depth) | 09 | `fig3_depth_gap_realized_depth.pdf` |
| Figure 4 (quality-associated candidates) | 09 | `fig4_quality_associated.pdf` |
| Figure 5 (locked test sets) | 09 | `fig5_test_results.pdf` |
| Figure 6 (sample size and number of classes) | 10 | `figS1_sample_size_classes.pdf` (saved under its earlier name) |
| Table: cohorts and splits | 02 | `data/processed/cohort_summary.csv` |
| Table: selections by depth | 03, 04 | `results/03_boruta_decision/jaccard_seed_vs_depth.csv`, `nogueira_stability.csv`; `results/04_depth_characterisation/gene_properties_by_depth.csv` |
| Table: locked test balanced accuracy | 06, 07 | `results/06_final_test/test_results*.csv`, `results/07_brca_pam50/test/test_results.csv` |
| Table: two independent CV repeats | 08 | `results/08_reviewer_checks/check_b_repeat1.csv` |
| Supplementary Data (S1–S5) | P1_S | `results/supplementary_paper1/Supplementary_Data_Paper1.xlsx` |

## 5. What is not in the repository

Large or recreatable files are excluded: the expression data (`data/`), Boruta run files (`results/*/runs/`), cached probabilities and candidate arrays (`*.npy`, `*.npz`). Running the notebooks recreates them. The follow-up study (separate repository) needs the outputs of notebooks 01, 02, 05, 06 and 07, including these run files.
