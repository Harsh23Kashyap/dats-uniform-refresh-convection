# Claims

Every sentence and number for the site or the email. Evidence paths are relative to the package root.

## C1

On 4 seeds, uniform sampling with points redrawn every 200 iterations closed 1.71 of the gap between fixed uniform sampling and DATS (bootstrap 95% interval 1.29 to 2.89).

- Label: actual local execution
- Evidence: results/eval-summary.json#/C, results/eval-summary.json#/C_bootstrap_95, results/eval-summary.json#/seeds_complete
- Display values: 4, 200, 1.71, 1.29, 2.89

## C2

Mean relative L2 error over the 5 training betas: fixed uniform 0.849, DATS 0.451, uniform with refresh 0.169.

- Label: actual local execution
- Evidence: results/eval-summary.json#/mean_l2
- Display values: 5, 0.849, 0.451, 0.169

## C3

Uniform with refresh was below fixed uniform on 4 of 4 seeds and below DATS on 4 of 4 seeds.

- Label: actual local execution
- Evidence: results/eval-summary.json#/R_below_U_seeds, results/eval-summary.json#/R_above_D_seeds
- Display values: 4

## C4

By the sealed protocol the result is inconclusive: the uniform to DATS error ratio was 1.88 against a required 2, and the 95% t half-width on the gap was 0.307 against a required 0.199.

- Label: actual local execution
- Evidence: results/eval-summary.json#/verdict, results/eval-summary.json#/fidelity/ratio_U_over_D, results/eval-summary.json#/precision_floor, PROTOCOL.md
- Display values: 95, 1.88, 2, 0.307, 0.199

## C5

The paper reports 1.107 for uniform sampling and 0.057 for DATS in this cell, a ratio of about 19.

- Label: proposed
- Evidence: BASELINE_FIDELITY.md, SOURCES.md
- Display values: 1.107, 0.057, 19

## C6

Seed 4 is missing in all 3 arms: the evaluation stopped at 78.6 minutes, and the protocol's 90-minute rule limited the cohort to seeds 0 to 3.

- Label: actual local execution
- Evidence: results/extension-run.json#/failure, results/eval-summary.json#/missing_runs
- Display values: 4, 3, 78.6, 90, 0

## C7

Distinct residual points per task over 10000 iterations: fixed uniform 100, DATS 234, uniform with refresh 5000.

- Label: actual local execution
- Evidence: results/eval-summary.json#/mean_distinct_points_per_task
- Display values: 10000, 100, 234, 5000

## C8

An independent validator recomputed every reported number from the raw files: 136 of 136 checks passed and 6 of 6 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: results/eval-validation.json#/checks, results/eval-validation.json#/corruption_tests
- Display values: 136, 6

## C9

A clean rerun of seed 0 in all 3 arms matched mean L2 on 3 of 3 cells with absolute difference 0.0; seeds 1 to 3 were not rerun.

- Label: clean rerun
- Evidence: results/rerun.json#/cells, results/rerun.json#/matched
- Display values: 0, 3, 0.0, 1

## C10

This was a separate reimplementation at 10000 iterations on CPU, not the authors' code at 15001 iterations, so the difference from the paper is a difference in setup.

- Label: actual local execution
- Evidence: PROTOCOL.md, READ_COVERAGE.json
- Display values: 10000, 15001
