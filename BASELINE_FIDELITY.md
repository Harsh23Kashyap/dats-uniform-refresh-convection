# Baseline fidelity

Written on 2026-12-02 before any baseline run. The Verdict section is appended after the run.

## Reported

- Paper: DATS, ICLR 2024, Table D.4 (appendix D.2) and Figure 3 panel B, HyperPINN on the convection equation u_t + beta u_x = 0, 5 training values of beta, 100 residual points per task.
- Uniform task sampling: mean relative L2 error 1.107 ± 0.0177, disparity 0.064 ± 0.048.
- DATS (DATS-rp, uniform-KL): mean relative L2 error 0.057 (+0.002), disparity 0.100 ± 0.011.
- The paper does not state how many seeds sit behind each ±.
- The authors release code but no outputs, logs or checkpoints, so this baseline is a fresh run, not a replay.

## Ours

- Code: a fresh implementation in `src/dats_pinn.py`, written from the paper's equations. The authors' repository has no license and stays in `private/`.
- Same as the paper or the released config `1013.json`: training beta 1, 3, 5, 7, 9; test beta 2, 4, 6; PINN 5 layers of 16 with tanh; hypernetwork 1-32-32-32-16-out with ReLU (from the released code); 5000 initial-condition and 5000 periodic-boundary points; PDE loss weight 0.005; Adam at learning rate 0.001; DATS period 200, eta 10, uniform prior; total residual budget 500 (100 per task).
- Different, to fit a CPU laptop:
  - 2000 iterations instead of 15001 (config) or 10000 (Appendix B.2).
  - 2000 validation residual points instead of 10000.
  - Linear warmup over 300 steps and then a constant learning rate, instead of the authors' cosine schedule.
  - When DATS gives a task more points, we draw exactly the extra count (equation 11). The released code appends a fixed block of `num_train` points instead.
  - The uniform arm uses one fixed set of 100 residual points shared by all tasks, as the released code does with the `fixed` residual sampler.
- Development slice: seeds 900 and 901, 2 seeds per arm, 4 runs in total. These seeds are excluded from the evaluation cohort.

## Tolerance

Fixed before running. The baseline passes if all of the following hold on the development slice:

1. Ordering: DATS mean L2 is lower than uniform mean L2 on both development seeds (2 of 2).
2. Size: the ratio uniform mean L2 / DATS mean L2, averaged over the 2 seeds, is at least 2. The paper's ratio is about 19 (1.107 / 0.057); at 2000 iterations we do not expect the absolute values.
3. Uniform failure: uniform mean L2 is above 0.5 on both seeds, matching the paper's report that uniform at budget 100 does not solve the task.

Absolute L2 values for DATS are not part of the tolerance, since training is cut to 2000 of 15001 iterations. If condition 1 or 2 fails, the discrepancy is recorded and the protocol changes design before the seal.

## Verdict

Run on 2026-12-02 (actual local execution), `scripts/run.py dev --seeds 900 901 --iters 2000 --out results/dev` through `prt heavy`, 139.9 s for 4 runs. Raw outputs: `results/dev/*.json`, `results/dev/progress.jsonl`, `results/dev/run.log`.

| Seed | Uniform mean L2 | DATS mean L2 | Ratio uniform / DATS |
|---|---|---|---|
| 900 | 0.913 | 0.847 | 1.08 |
| 901 | 0.864 | 0.694 | 1.25 |

- Condition 1 (ordering, DATS lower on 2 of 2 seeds): met, 2 of 2.
- Condition 2 (mean ratio at least 2): not met, mean ratio 1.16.
- Condition 3 (uniform above 0.5 on both seeds): met, 2 of 2.

Verdict: outside tolerance. The ordering holds but the size does not: at 2000 of 15001 iterations neither arm solves the high-beta tasks (beta 9: uniform 1.18 and 1.01, DATS 1.08 and 0.98). The DATS sampler moves probability at iteration 0 (for example 0.004 to 0.463 on seed 900) and then sits within 0.19 to 0.22 per task for the rest of the run, because the released weight scales with loss magnitude, which falls below 0.03 after a few hundred iterations, so eta = 10 times w stays under 0.25. Residual counts per task end between 97 and 103.

Discrepancy decision: the 2000-iteration design cannot show the paper's effect size, so the evaluation design changes before the seal (see PROTOCOL.md): evaluation runs use 10000 iterations (Appendix B.2), and a fidelity precondition on the evaluation cohort decides whether the extension result is interpretable. A one-seed 10000-iteration probe (seed 900) was started on the development slice to check the cost and the direction; its outcome is recorded in CONTINUATION.md, not here, if it finished inside this stage.

Code note: after this run, `src/dats_pinn.py` gained the `uniform_refresh` arm and a counter of distinct residual points drawn. Neither change touches the random draws or arithmetic of the `uniform` and `dats` arms; the unit tests check the new arm only.
