# Paper 1 revision: analyses and decision rules declared before any revision run

Declared: 2026-12-03. Every rule below is fixed before the analysis it governs is run.
Revision notebooks: `P1_R01` … `P1_R12` (plus CPTAC, exploratory). Published settings are taken unchanged from
notebooks 03, 05 and 06 via `revision/common.py`: 300 trees, balanced class weights, alpha = 0.05,
two-step correction, seeds 0-2, CV repeat 0, top-500 comparisons, K = 50, 100, 200, 500, 1000.

Depth gap (as published): for each fold, mean top-500 Jaccard between seeds at depth d, minus mean top-500
Jaccard between depth d and unlimited depth for different seeds; averaged over the five folds.
CIs: 2,000 cluster-bootstrap resamples (folds with replacement, then seed pairs within each fold).

| ID | Comment | Analysis | Rule |
| --- | --- | --- | --- |
| R01 | R2.3 | All published pan-cancer depths (3, 5, 8, 10, 15, 20, 25, 30, unlimited), 5 folds x 3 seeds, up to 200 iterations; states recorded at 50, 100, 150, 200 (135 runs; depth 5 and unlimited run first) | 1) Primary: the depth effect persists if the depth-5 gap at 200 iterations is >= 0.05 and its 95% CI excludes 0. 2) Curve: the transition holds if the smallest depth from which the gap stays <= 0.02 at 200 iterations is within one grid step of that at 50. 3) Depth 10 kept as least reproducible only if its seed agreement at 200 iterations is lowest among depths 8, 10, 15. Check: the state at 50 iterations must equal the published runs (same seed) |
| R02 | R2.4 | Core: unlimited depth with min_samples_leaf 5, 25 and max_leaf_nodes 32, 256 (60 runs). Extension: min_samples_leaf 5 and 25 at max_depth 5, 10, 15, 20 (120 runs). 50 iterations, seeds 0-2; references = the published plain runs of notebook 03. Realised depth from 100-tree forests per fold and setting | 1) A setting acts like depth if its gap against plain unlimited trees is >= 0.05 and its CI excludes 0. 2) At min_samples_leaf 5 and 25 the depth-5 gap (vs unlimited at the same leaf size) is >= 0.05 with a CI excluding 0; not applicable if that setting's median realised depth is below 6.6. 3) At each leaf size the gap is <= 0.02 at every tested cap >= 0.76 x its median realised depth and > 0.02 at every cap < 0.60 x it. Accuracy at K = 50, 100: descriptive |
| R03 | R2.5, R3.7 | Plain ANOVA top 3,000 (no quotas), with and without the quality filter | Descriptive: share of quality-associated genes and RNA categories in the top 500, accuracy at each K; a difference is claimed only if its bootstrap CI excludes 0 |
| R04 | R2.7, R3.4 | Depth grid inside SCAN-B (PAM50, 5-fold CV stratified by subtype and platform) | The depth effect replicates if the depth-5 gap is >= 0.05 with a CI excluding 0. The 75% heuristic holds if every cap >= 75% of the median realised depth has a gap < 0.05 |
| R05 | R2.6 | BorutaPy vs our implementation, fold 0, depths 5 and unlimited | Equivalent if the Jaccard of confirmed sets lies within our seed-to-seed range at that depth |
| R06 | R2.2 | Final pipeline at depths 5, 8, 10 on all development samples; ONE scoring of the pan-cancer test set (K = 50, 100; LR, LightGBM) | A difference is claimed only if the paired bootstrap 95% CI excludes 0 (exact McNemar reported). Run last, after all other revision results are saved |
| R07 | R2.1 | CIs for the published depth gap and Nogueira's phi; paired fold differences in accuracy; 3 vs 5 seeds | Depth effect claimed if gap >= 0.05 and CI excludes 0; accuracy difference claimed if its CI excludes 0 |
| R08 | R2.3 | Tentative genes per depth at 50 iterations (now reported by R01 for every depth, at 50-200 iterations) | Descriptive |
| R09 | R1.1, R3.1 | QC thresholds from development samples only | Unchanged exclusions: a statement. Changed: report the tumours as a sensitivity check; no pipeline rerun |
| R10 | R2.5, R3.2 | Quality association vs library size, tumour purity and a coupling-free detected-gene count | Descriptive, with CIs |
| R11 | R3.7 | Multinomial Elastic Net ranking at equal K | Descriptive, with paired fold differences and CIs |
| R12 | R3.5 | Non-inferiority from the saved test predictions | Margin 0.01 (post hoc): non-inferior if the lower 95% bound of the paired difference is > -0.01 |

Amendment, 2026-12-03 (before any R01 run): R01 extended from depth 5 and unlimited to the full published depth grid, with a checkpoint at 150 iterations and rules 2 and 3 added, so that every depth result of the paper is tested at 200 iterations.

Amendment, 2026-12-06 (before any R02 run): R02 extended with min_samples_leaf 5 and 25 at depths 5, 10, 15 and 20, and rules 2 and 3 added, to test whether the depth effect depends on leaf size and whether the transition follows the realised depth.

Amendment, 2026-12-06 (after the realised depths of R02 cell 2, before any R02 Boruta result): depth 25 added to the R02 extension (min_samples_leaf 5 and 25; 30 runs). With leaves of 5 the median realised depth is 28, so rule 3's upper threshold is 21.3; without depth 25 no tested cap would lie above it and only one side of rule 3 could be judged.
