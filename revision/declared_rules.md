# Paper 1 revision: analyses and decision rules declared before any revision run

Declared: 2026-12-03. Every rule below was fixed before the analysis it governs produced any result.
The table gives each analysis in its final form. Every change made after 2026-12-03 is listed in the change
log at the end, with its date and the point in the analysis at which it was made; none was made after the
result it affects had been seen. The commit history of this file records the same sequence.
Revision notebooks: `P1_R01` … `P1_R12` (plus CPTAC, exploratory). Published settings are taken unchanged from
notebooks 03, 05 and 06 via `revision/common.py`: 300 trees, balanced class weights, alpha = 0.05,
two-step correction, seeds 0-2, CV repeat 0, top-500 comparisons, K = 50, 100, 200, 500, 1000.

Depth gap (as published): for each fold, mean top-500 Jaccard between seeds at depth d, minus mean top-500
Jaccard between depth d and unlimited depth for different seeds; averaged over the five folds.
CIs: 2,000 cluster-bootstrap resamples (folds with replacement, then seed pairs within each fold).

| ID | Comment | Analysis | Rule |
| --- | --- | --- | --- |
| R01 | R2.3 | All published pan-cancer depths (3, 5, 8, 10, 15, 20, 25, 30, unlimited), 5 folds x 3 seeds, up to 200 iterations; states recorded at 50, 100, 150, 200 (135 runs; depth 5 and unlimited run first) | 1) Primary: the depth effect persists if the depth-5 gap at 200 iterations is >= 0.05 and its 95% CI excludes 0. 2) Curve: the transition holds if the smallest depth from which the gap stays <= 0.02 at 200 iterations is within one grid step of that at 50. 3) Depth 10 kept as least reproducible only if its seed agreement at 200 iterations is lowest among depths 8, 10, 15. Check: the state at 50 iterations must equal the published runs (same seed) |
| R02 | R2.4 | Core: unlimited depth with min_samples_leaf 5, 25 and max_leaf_nodes 32, 256 (60 runs). Extension: min_samples_leaf 5 and 25 at max_depth 5, 10, 15, 20, 25 (150 runs). 50 iterations, seeds 0-2; references = the published plain runs of notebook 03. Realised depth from 100-tree forests per fold and setting | 1) A setting acts like depth if its gap against plain unlimited trees is >= 0.05 and its CI excludes 0. 2) At min_samples_leaf 5 and 25 the depth-5 gap (vs unlimited at the same leaf size) is >= 0.05 with a CI excluding 0; not applicable if that setting's median realised depth is below 6.6. 3) At each leaf size the gap is <= 0.02 at every tested cap >= 0.76 x its median realised depth and > 0.02 at every cap < 0.60 x it. Accuracy at K = 50, 100: descriptive |
| R03 | R2.5, R3.7 | Four pipelines at unlimited depth, seeds 0-2: A quota (nb 03), B quota + |r_q| <= 0.3 (nb 05), C plain ANOVA top 3,000 without quotas (15 new runs), D plain + |r_q| <= 0.3 (15 new runs). Comparisons: quotas C-A and D-B; filter B-A and D-C. Measures on the top 500: share with |r_q| > 0.3 re-measured on the validation fold (primary), RNA-category shares, ranking shift (seed overlap minus cross-pipeline overlap); balanced accuracy and quality gap (LR, LightGBM, K = 50-1000) | Descriptive. A difference is claimed only if the 95% bootstrap CI of its fold-paired mean (2,000 resamples of the 5 folds) excludes 0. Checks: rebuilt quota candidates equal notebooks 03 and 05; recomputed accuracy of A and B equals notebook 05 |
| R04 | R2.7, R3.4 | SCAN-B (GSE96058, 3,273 tumours, PAM50), selection inside SCAN-B only; 5-fold CV stratified by subtype x platform. Paper 1 pipeline (expression filter, category quotas with TCGA categories by symbol, Boruta 50 iterations, seeds 0-2). Depth grid from the median realised depth D of 100-tree forests: 5 and round(f x D), f = 0.2, 0.35, 0.5, 0.6, 0.76, 0.9, plus unlimited; quality filter |r_q| <= 0.3 at unlimited | 1) Depth effect present at a cap if the top-500 gap vs unlimited is >= 0.05 with a CI excluding 0 (no direction predicted). 2) The cap >= 0.76 x D is safe if the gap is <= 0.02 at every tested cap >= round(0.76 x D). 3) Filter as R03: quality share on validation folds, CI over folds; accuracy with fold counts |
| R05 | R2.6 | BorutaPy (version recorded) vs our implementation, pan-cancer fold 0, depths 3, 5 and unlimited, seeds 0-2; same candidates and settings (300 trees fixed, perc 100, alpha 0.05, two-step, 50 iterations) | Equivalent at a depth if the Jaccard of confirmed sets lies within our seed-to-seed range at that depth. Also reported: tentative counts and the depth effect (depth 5 vs unlimited) in BorutaPy |
| R06 | R2.2 | Final pipeline at depths 5, 8, 10 on all development samples; ONE scoring of the pan-cancer test set (K = 50, 100; LR, LightGBM) | A difference is claimed only if the paired bootstrap 95% CI excludes 0 (exact McNemar reported). Run last, after all other revision results are saved |
| R07 | R2.1 | CIs for the published depth gap and Nogueira's phi; paired fold differences in accuracy; 3 vs 5 seeds | Depth effect claimed if gap >= 0.05 and CI excludes 0; accuracy difference claimed if its CI excludes 0 |
| R08 | R2.3 | Tentative genes per depth at 50 iterations (now reported by R01 for every depth, at 50-200 iterations) | Descriptive |
| R09 | R1.1, R3.1 | QC thresholds from development samples only | Unchanged exclusions: a statement. Changed: report the tumours as a sensitivity check; no pipeline rerun |
| R10 | R1.2, R2.5, R3.2 | What the quality association measures. TCGA (training folds of CV repeat 0, notebook 05's expressed genes and r_q): r_q flagged at |r_q| > 0.3 compared with library size, a coupling-free detected count (genes split at random into halves; each gene correlated with the count in the other half), and partial r_q after adjusting for tumour purity (PanCanAtlas ABSOLUTE) and for a proliferation score (11 PAM50 proliferation genes). SCAN-B (P1_R04 folds): partial r_q on proliferation; within-subtype association of detected genes with proliferation, NHG grade and Ki67 status; proliferation association of the genes the filter removed from the top 500 | Descriptive with 95% CIs (Fisher z, Wilson). Pre-declared readings (mean of five folds): T1 Jaccard of flagged sets (detected vs coupling-free) >= 0.5 means not a coupling artefact; T2 >= 50% of flagged genes keep |partial r_q| > 0.3 after purity means not explained by purity; T3 the same for proliferation, in TCGA and in SCAN-B |
| R11 | R3.7 | Multinomial Elastic Net ranking at equal K | Descriptive, with paired fold differences and CIs |
| R12 | R3.5 | Non-inferiority from the saved test predictions | Margin 0.01 (post hoc): non-inferior if the lower 95% bound of the paired difference is > -0.01 |

## Change log

| Date | Analysis | Change | Made |
| --- | --- | --- | --- |
| 2026-12-03 | R01 | Extended from depth 5 and unlimited to the full published depth grid; checkpoint at 150 iterations; rules 2 and 3 added | Before any R01 run |
| 2026-12-06 | R02 | Extension with min_samples_leaf 5 and 25 at depths 5, 10, 15 and 20; rules 2 and 3 added | Before any R02 run |
| 2026-12-06 | R02 | Depth 25 added to the extension (30 runs): with leaves of 5 the median realised depth is 28, so rule 3's upper threshold is 21.3 and no tested cap lay above it | After the realised depths (cell 2), before any R02 Boruta result |
| 2026-12-06 | R03 | Pipelines, comparisons, primary quality measure and checks written out in full | Before any R03 run |
| 2026-12-06 | R04 | Design, depth-grid formula and rules written out in full | Before any R04 run |
| 2026-12-06 | R04 | Rule 2 judges caps >= round(0.76 x D), so that the grid's own 0.76 x D cap (17 for D = 22.5) is included | After the depth grid, before any R04 result |
| 2026-12-06 | all | `common.py`: validation folds restricted to development samples that passed QC, as in notebooks 03-05 (16 QC-excluded samples had entered); R02 and R03 accuracy and validation measures recomputed | Found by R03's built-in accuracy check; no rule changed |
| 2026-12-07 | R05 | Depth 3, BorutaPy's lowest recommended depth, added (3 runs); same rule | After the 6 planned runs finished, before the comparison was read |
| 2026-12-07 | R10 | Design written out in full: coupling-free count, purity and proliferation adjustments, SCAN-B extension (proliferation, NHG, Ki67) and readings T1-T3 | Before any R10 run |
