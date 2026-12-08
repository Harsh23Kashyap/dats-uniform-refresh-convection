# Protocol: does point refresh explain DATS's gain at 100 residual points per task?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal`. No evaluation seed (0 to 4) has been run in any arm. Development data seen before the seal: seeds 900 and 901 at 2000 iterations (uniform, DATS), listed in `results/exposure-ledger.md`. A 10000-iteration probe on development seed 900 was running at the seal; its result was not seen before sealing. The refresh arm has not been run beyond a 3-iteration unit test.

## Question

On the convection HyperPINN at 100 residual points per task, how much of the error gap between fixed-point uniform task sampling and DATS-rp is closed by a uniform arm that redraws its residual points every 200 iterations?

## Hypothesis

DATS-rp, as released, replaces part of each task's residual points with fresh random draws when its share changes, so it trains on more distinct locations than the fixed uniform arm. If that resampling drives the gain, uniform with random refresh (no task weighting) closes at least 50% of the gap. If the difficulty-aware allocation drives it, the refresh arm closes under 25%.

## Data

Synthetic. Convection u_t + beta u_x = 0 on t in [0, 1], x in [0, 2 pi), u(x, 0) = sin(x), periodic boundary. Ground truth is the closed-form FFT solution on a 256 by 100 grid (`src/dats_pinn.py`, `ground_truth`). Training beta 1, 3, 5, 7, 9; test beta 2, 4, 6. All points are drawn from torch generators seeded by the run seed.

## Evaluation cohort

- Seeds 0, 1, 2, 3, 4 (5 seeds), each run once in each of 3 arms: 15 runs. Fixed in `scripts/run.py` (`EVAL_SEEDS`) and sealed.
- Development slice used before the seal: seeds 900 and 901. Development seeds never enter the cohort; the runner refuses a development call with a cohort seed.
- Why 5: the discriminating-power check below. With the development spread, 5 seeds clear the precision floor once the gap reaches 0.184 in mean L2 (4 seeds would need 0.236, from t = 3.182); 15 runs at an estimated 2.5 to 4 minutes each fit in about an hour.

## Methods

- Model: HyperPINN, PINN 5 linear layers of width 16 with tanh, hypernetwork 1-32-32-32-16-out with ReLU. Loss per task: initial-condition MSE on 5000 points + periodic-boundary MSE on 5000 points + 0.005 times the PDE residual MSE. Sum over the 5 tasks. Adam, learning rate 0.001, linear warmup over 300 steps, then constant. 10000 iterations (Appendix B.2). 4 torch threads.
- Arm `uniform`: one set of 100 random residual points shared by all 5 tasks, fixed for the run.
- Arm `dats`: DATS-rp with uniform-KL prior. Every 200 iterations, w_i = sum_j sqrt(L_tr,i L_val,j) cos(g_tr,i, g_val,j) over hypernetwork gradients (the released form), p_i proportional to exp(10 w_i), and task i gets max(10, floor(p_i * 500)) points: growth draws fresh points, shrinkage drops the oldest (equation 11). 2000 validation residual points.
- Arm `uniform_refresh` (the extension): as `uniform`, but the shared 100-point set is redrawn every 200 iterations.
- Command: `cd toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run.py eval --out results/eval`.

## Control

Fixed `uniform` is the paper's baseline. `dats` is the method. The strongest equally informed control for the refresh claim is `uniform_refresh`: same per-iteration point count (100 per task), same refresh period as DATS (200), same random distribution, and no task difficulty signal.

## Primary endpoint

Per seed s, mean relative L2 over the 5 training betas for each arm: U_s, D_s, R_s. Primary endpoint: gap closed, C = (mean_s U_s - mean_s R_s) / (mean_s U_s - mean_s D_s), with a 95% percentile bootstrap interval over seeds (10000 resamples of the 5 seeds, numpy seed 0). Numerical targets: C at least 0.50 means refresh explains the gain; C under 0.25 means allocation explains it; between, partial.

## Analysis plan

- Independent unit: the seed (one training run per arm per seed); arms are paired by seed. No clustering beyond the pairing.
- Fidelity precondition, checked first: DATS lower than fixed uniform on at least 4 of 5 seeds and mean_s U_s / mean_s D_s at least 2. If it fails, the baseline is not reproduced at this scale and the primary endpoint is reported as inconclusive (C is still computed and shown).
- Discriminating-power check (development slice, 2000 iterations): paired difference U - D was 0.065 and 0.170, mean 0.118, standard deviation 0.074. With 5 seeds, the 95% t half-width on the mean paired difference is 2.776 times 0.074 / sqrt(5) = 0.092. Precision floor: the half-width of the 95% t interval on mean_s (U_s - D_s) must be under half of that mean. At the development spread, this needs a gap of at least 0.184; at 2000 iterations the gap (0.118) did not clear it, which is why the protocol moved to 10000 iterations before the seal. If the evaluation gap fails the floor, the result is inconclusive.
- Minimum detectable effect: with the floor met, the bootstrap interval on C has to exclude one of the two thresholds (0.25 or 0.50) to call a direction; an interval covering both is inconclusive.
- Discordant-pair floor: the direction R_s < U_s must hold on at least 4 of 5 seeds for "refresh explains the gain", and R_s > D_s on at least 4 of 5 seeds for "allocation explains the gain".
- Equivalence margin for a tie between `uniform_refresh` and `dats`: mean_s |R_s - D_s| under 0.25 times mean_s (U_s - D_s).
- Seeds 0 to 4 only. No run is repeated or dropped; a crashed run is reported as missing, not replaced.
- Inconclusive: fidelity precondition fails, precision floor fails, or the C interval covers both thresholds.

## Secondary measures

- Mechanism check: `distinct_points_drawn` per task per arm (the number of distinct residual locations each task trained on). The refresh account requires DATS's count to exceed fixed uniform's 100 per task. `uniform_refresh` draws 100 + 49 times 100 = 5000 per task over 10000 iterations. If DATS draws fewer than 2 times the fixed arm's 100 per task on average, the mechanism is too weak to explain a large gain, whatever C says.
- Disparity (max minus min training-beta L2) per arm.
- Mean relative L2 on test betas 2, 4, 6.
- DATS probability trajectory (`sampler_history`).
- Wall-clock seconds per run.

## Costs

15 runs at an estimated 2.5 to 4 minutes each on CPU (about 40 to 60 minutes), one heavy slot. No GPU, no network, no paid service.

## Rerun tolerance

A clean rerun of any cell on the same machine and lockfile should reproduce mean L2 to within 0.01 absolute (torch CPU kernels with 4 threads may not be bitwise deterministic). A clean rerun of the whole cohort should give C within 0.10 and the same verdict category.

## Failure handling

- The runner refuses to start if the seal check fails and refuses to overwrite any result file.
- A crashed or timed-out run keeps its log and partial progress; it is reported as missing. Any fix goes into `AMENDMENT-<n>.md` with a new run directory; the original directory stays.
- If total runtime would exceed 90 minutes, stop after the last complete seed and report the seeds completed; C is then computed on those seeds only and labelled as a partial cohort.

## Validation scope

- Covered: relative L2 against the analytic solution for the 5 training and 3 test betas; the 3 arms above; budget 100 per task; HyperPINN; 10000 iterations.
- Not covered: the authors' code (no license; not run), 15001 iterations, other budgets, self-paced sampling, MAD-PINN, other PDEs, consecutive-KL, equation 8's gradient dot product.
- An independent validator recomputes C, the fidelity precondition and the precision floor from the raw JSON files without importing `src/` or `scripts/`.

## Unrun

- The evaluation cohort (all 15 runs): `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run.py eval --out results/eval`
- The analysis script that computes C and the bootstrap interval (to be written by the validator from this protocol).
- The authors' released code on CPU (would need a config edit from cuda:0; kept private, not run).
