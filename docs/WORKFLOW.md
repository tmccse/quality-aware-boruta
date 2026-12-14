# Workflow: Paper 1

*Tree Depth and Sample-Quality-Associated Features: Two Hidden Factors in Boruta Selection for RNA-Seq Data Classification*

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
    N06 --> REV[P1_R01-P1_R14 revision analyses<br/>rules in revision/declared_rules.md]
    N05 --> REV
    N07 --> REV
    GEO[(GEO<br/>SCAN-B GSE96058)] --> REV
    GDC2[(NCI GDC<br/>CPTAC RNA-seq, ABSOLUTE purity)] --> REV
    N06 --> P1S[P1_Supplementary_tables]
    N07 --> P1S
    N02 --> P1S
    REV --> P1S

    N09 --> F[Figures 2, 3, 5, 6]
    N10 --> F6[Figure 4]
    REV --> T[Tables 4, 6, 7 and intervals throughout]
    P1S --> S[Supplementary Data]
```

Run the main notebooks in numerical order from the repository root, then the revision notebooks in the order of Section 2b, then `P1_Supplementary_tables`. Each notebook reads only files that earlier notebooks saved.

## 2. Steps

### 2a. Main analyses

| Notebook | Purpose | Reads | Writes (main files) | Long steps |
| --- | --- | --- | --- | --- |
| **01** download | TCGA STAR counts and TPM per project, gene annotation, clinical data, GDC release | GDC API | `data/expr/{project}_counts.parquet`, `_tpm.parquet`; `data/manifest_star_counts.csv`, `clinical.csv`, `gene_annotation.csv`, `gdc_release.json` | Download, network-bound |
| **02** cohort, QC, splits | One tumour per patient, QC flags and exclusions, expression matrices, locked test set (20% of patients) and 3 × 5-fold CV | `data/` from 01 | `data/processed/`: `X_tumour.npy`, `X_normal.npy`, `genes.csv`, `tumour_samples.csv`, `normal_samples.csv`, `splits.csv`, `cohort_summary.csv`, `batch_r2.csv`, `early_stage_candidates.csv` | – |
| **03** Boruta decision point | Pre-filter per training fold; Boruta at depths 5, 15 and unlimited (5 folds × 3 depths × 5 seeds = 75 runs), then an extended depth grid (90 runs); stability and the depth decision | `data/processed/` | `results/03_boruta_decision/`: `prefilter_fold{f}.npy`, `runs/`, `runs_summary.csv`, `jaccard_seed_vs_depth.csv`, `nogueira_stability.csv`, `decision.json` | About 4.4 h (main grid) and 6–7 h (extended grid) |
| **04** depth characterisation | Depth curve; LR and LightGBM accuracy by depth; RNA categories and marker coverage by depth; quality association of all candidates | 03 runs and prefilters | `results/04_depth_characterisation/`: `depth_curve.csv`, `accuracy_by_depth.csv`, `gene_properties_by_depth.csv`, `marker_coverage_table.csv`, `quality_association_all_candidates.csv`, … | Accuracy fits |
| **05** quality-aware selector | Quality filter (within-type \|r\| ≤ 0.3) on training folds; 25 Boruta runs; accuracy and quality gap (300 fits); the pre-declared comparisons | `data/processed/`, 03 prefilters and runs | `results/05_quality_aware/`: `candidates_q0.3_fold{f}.npz`, `runs/`, `candidate_sets.csv`, `geneset_properties.csv`, `accuracy.csv` | 25 Boruta runs (about 87 min each, run in parallel) |
| **06** final selector, locked test | Panel size K by the one-standard-error rule; final pre-filter and 6 Boruta runs on all development samples; rankings; **locked test set, first scoring** | `results/05_quality_aware/accuracy.csv` | `results/06_final_test/`: `k_choice.json`, `k_selection.csv`, `runs/`, `ranking_final.csv`, `ranking_baseline.csv`, `test_predictions.csv`, `test_results.csv`, `test_per_class_recall.csv`, `test_results_stratified_ci.csv`, `test_set_opened.json` | 6 Boruta runs (about 47 min each) |
| **07** BRCA PAM50 task | PAM50 labels (cBioPortal); folds; 120 Boruta runs over depths and pipelines; depth curve; accuracy; cross-seed comparison; **BRCA locked test, scored once** | `data/processed/`, cBioPortal API | `results/07_brca_pam50/`: `pam50_labels.csv`, `folds.csv`, `candidates_*`, `depth_curve.csv`, `accuracy.csv`, `depth_curve_cross_seed.csv`, `pancancer_depth_curve_cross_seed.csv`; `test/`: `k_choice.json`, `ranking_*.csv`, `test_*.csv`, `test_set_opened.json` | 120 short Boruta runs (about 3 min each) |
| **08** robustness checks | Check C: realised depth of unrestricted trees; Check A: impurity vs permutation importance; Check B: a second CV repeat (75 Boruta runs) | 03 prefilters, 07 folds and labels | `results/08_reviewer_checks/`: `realised_depth.csv`, `check_a_importance.csv`, `check_b_repeat1.csv` | 75 Boruta runs (about 87 min each) |
| **09** figures and values | Figures 2–5 and the numbers quoted in the text (reads saved files only) | 03, 04, 05, 07, 08 | `results/figures_paper1/`: `fig2_depth_curve`, `fig3_depth_gap_realized_depth`, `fig4_quality_associated`, `fig5_test_results` (PDF and PNG), `compute_summary.csv` | – |
| **10** sample size and classes | Realised depth vs training-set size and number of classes; Boruta on 637 samples with all 33 classes; Figure 6 | `data/processed/`, 03, 07 | `results/10_sample_size/check_b_gap_n637.csv`; `results/figures_paper1/figS1_sample_size_classes` (PDF and PNG) | Short Boruta runs (about 5 min each) |

### 2b. Revision analyses

Each revision notebook starts with its design as declared in `revision/declared_rules.md`, written before the notebook was run; later changes are listed in that file's change log with their dates. Shared settings and the Boruta implementation are in `revision/common.py`, copied from notebooks 03, 05 and 06.

| Notebook | Purpose | Reads | Writes (main files) | Long steps |
| --- | --- | --- | --- | --- |
| **P1_R01** iterations | Pan-cancer depth grid to 200 iterations; states at 50, 100, 150 and 200 | 03 prefilters | `results/P1_R01_iterations/` | 135 Boruta runs |
| **P1_R02** tree complexity | Minimum leaf size and maximum leaf nodes against depth; realized depth per setting | 03 prefilters and runs | `results/P1_R02_complexity/` | 210 Boruta runs |
| **P1_R03** quota ablation | Category quotas and the quality filter in four pipelines | 03, 05 | `results/P1_R03_quota_ablation/` | 30 Boruta runs |
| **P1_R04** SCAN-B | Downloads GSE96058; depth grid and quality filter rerun inside the cohort | GEO | `data/external/GSE96058/`; `results/P1_R04_scanb_depth/` (incl. `X_scanb.npy`, `folds.csv`) | Download; Boruta runs |
| **P1_R05** BorutaPy | BorutaPy against our implementation (fold 0, depths 3, 5, unlimited) | 03 prefilters and runs | `results/P1_R05_borutapy/` | 9 BorutaPy runs |
| **P1_R09** QC rule | QC rule with development-only and pooled references; cut-offs 60-80%; the 19 excluded tumours classified | 06 | `results/P1_R09_qc_dev_only/` | – |
| **P1_R10** quality measure | Library size, coupling-free count, purity, proliferation, plate and tissue source site; decompositions R10b-R10d | 05, R04; purity file from the GDC | `results/P1_R10_quality_covariates/` | – |
| **P1_R11** Elastic Net | Multinomial Elastic Net and ANOVA F rankings against Boruta | 03, 05, R03 | `results/P1_R11_elastic_net/` | Inner CV fits |
| **P1_R07** intervals | Confidence intervals for the depth gap, stability and accuracy differences; 3 vs 5 seeds; audit of earlier claims | 03-05, 07, R03, R04, R10, R11 | `results/P1_R07_confidence_intervals/` | Bootstrap only |
| **P1_R12** non-inferiority | Quality filter on the locked test sets, from saved predictions | 06, 07 | `results/P1_R12_noninferiority/` | – |
| **P1_R06** test depth | Depths 5, 8, 10 on the pan-cancer locked test set (**second scoring**, comparisons declared before it) | 06 | `results/P1_R06_test_depth/` (incl. `test_set_opened.json`) | 9 Boruta runs |
| **P1_R13** CPTAC | Downloads CPTAC-2/3 from the GDC; TCGA-trained pipelines applied once | 06, R06 | `data/external/CPTAC/`; `results/P1_R13_cptac/` | Download |
| **P1_R14** QC retained | Final pipelines rerun with the 19 QC-excluded tumours retained (**third scoring**, a sensitivity check) | 06, R09 | `results/P1_R14_qc_retained/` (incl. `test_set_opened.json`) | 6 Boruta runs (about 47 min each) |
| **P1_Supplementary_tables** | Supplementary Data, Tables S1-S17 (reads saved files only) | all of the above | `results/supplementary_rev1/`: `Supplementary_Data.xlsx`, `README.csv`, one CSV per table, `Supplementary_Data.zip` | – |

Times are those recorded in the notebooks' progress logs on a 47-core server; long steps are cached and resume after an interruption.

## 3. Safeguards in the analysis design

| Safeguard | Where | Record |
| --- | --- | --- |
| Locked test sets (20% of patients, both tasks) are never used for selection, panel size or model choice | 02 (split), 06, 07 | `splits.csv` (`set = test`) |
| Each locked test set is first opened after the rankings and panel size are saved. The PAM50 test set was scored once; the pan-cancer test set was scored three times: by 06, by P1_R06 (depth comparison declared in advance) and by P1_R14 (QC sensitivity check) | 06 Cell 5, 07 Cell 8, P1_R06, P1_R14 | `test_set_opened.json` in each folder (time of every opening) |
| Gene selection (pre-filter, quality filter, Boruta) runs inside each training fold only | 03, 05, 07, 08 | per-fold `prefilter_fold{f}.npy`, `candidates_*`, `runs/` |
| Panel size chosen from CV results only, by the one-standard-error rule | 06 Cell 2 | `k_choice.json`, `k_selection.csv` |
| Depth decision taken by a rule written in notebook 03; primary comparisons of the quality-aware selector declared in notebook 05 | 03, 05 Cell 6 | `decision.json`; comparisons printed in 05 |
| Replication with an independent CV repeat | 08 Check B | `check_b_repeat1.csv` |
| Every revision analysis declared (design, primary comparison, decision rule, checks) before it was run; later changes logged with dates | P1_R01-P1_R14 | `revision/declared_rules.md` and its commit history |
| Built-in checks that revision code reproduces the published candidates, rankings and accuracies | P1_R* Cell 1 | assertions in each notebook |

## 4. Where each figure and table comes from

| Paper item | Notebook | File |
| --- | --- | --- |
| Figure 1 (study design) | – (drawn in LaTeX) | – |
| Figure 2 (depth curve, pan-cancer) | 09 | `results/figures_paper1/fig2_depth_curve.pdf` |
| Figure 3 (depth gap and realized depth) | 09 | `fig3_depth_gap_realized_depth.pdf` |
| Figure 4 (sample size and number of classes) | 10 | `figS1_sample_size_classes.pdf` (saved under its earlier name) |
| Figure 5 (quality-associated candidates) | 09 | `fig4_quality_associated.pdf` |
| Figure 6 (locked test sets) | 09 | `fig5_test_results.pdf` |
| Table 1 (cohorts and splits) | 02, 07 | `data/processed/cohort_summary.csv`, `results/07_brca_pam50/folds.csv` |
| Table 2 (selections by depth) | 03, 04; intervals P1_R07 | `results/03_boruta_decision/`, `results/04_depth_characterisation/gene_properties_by_depth.csv`, `results/P1_R07_confidence_intervals/` |
| Table 3 (two independent CV repeats) | 08 | `results/08_reviewer_checks/check_b_repeat1.csv` |
| Table 4 (SCAN-B) | P1_R04 | `results/P1_R04_scanb_depth/` |
| Table 5 (locked test balanced accuracy) | 06, 07 | `results/06_final_test/test_results*.csv`, `results/07_brca_pam50/test/test_results.csv` |
| Table 6 (test-set depth and CPTAC) | P1_R06, P1_R13 | `results/P1_R06_test_depth/`, `results/P1_R13_cptac/` |
| Table 7 (realized depth guide) | 08, 10, P1_R02, P1_R04 | realized-depth files of these notebooks |
| Supplementary Data (S1-S17) | P1_Supplementary_tables | `results/supplementary_rev1/Supplementary_Data.xlsx`; described in `docs/Supplementary_Data_Description.pdf` |

## 5. What is not in the repository

Large or recreatable files are excluded: the expression data (`data/`), Boruta run files (`results/*/runs/`), cached probabilities and candidate arrays (`*.npy`, `*.npz`). Running the notebooks recreates them.
