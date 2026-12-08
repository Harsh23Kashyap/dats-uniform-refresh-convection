# Findings

Question: on the convection HyperPINN with 100 residual points per task (DATS, ICLR 2024, Table D.4), how much of the error gap between fixed-point uniform task sampling and DATS-rp does a uniform arm that redraws its 100 points every 200 iterations close?

## Primary result

- Verdict by the sealed protocol: inconclusive. Two of its checks failed (see What failed), so C is reported but no direction is called.
- Gap closed, C = (U minus R) / (U minus D) on mean relative L2 over the 5 training betas: 1.71, bootstrap 95% interval 1.29 to 2.89, on 4 seeds (seeds 0 to 3 of the planned 5). Label: actual local execution.
- Mean relative L2 over 4 seeds: fixed uniform 0.849, DATS 0.451, uniform with refresh 0.169.
- Uniform with refresh was below fixed uniform on 4 of 4 seeds and below DATS on 4 of 4 seeds.

## Control beside it

- The control for the refresh account is the uniform refresh arm itself: same 100 points per task per iteration, same 200-iteration refresh period as DATS, same random distribution, no task difficulty signal.
- Fixed uniform is the paper's baseline. DATS was lower than fixed uniform on 4 of 4 seeds.

## What failed

- Fidelity precondition: the protocol needs DATS lower on at least 4 of 5 seeds and a uniform to DATS error ratio of at least 2. The ratio was 1.88 (0.849 / 0.451). The paper's ratio is about 19 (1.107 / 0.057).
- Precision floor: the 95% t half-width on the mean uniform minus DATS gap (0.398) had to be under 0.199. It was 0.307.
- Seed 4 is missing in all 3 arms. The evaluation run ended at 78.6 minutes during uniform seed 4 (iteration 3250 of 10000), and the protocol's 90-minute rule was applied: C is computed on seeds 0 to 3 and labelled a partial cohort. Seed 4 was not replaced.
- No run receipt exists for the evaluation: the wrapper writes it only at exit, and the process ended without exiting cleanly.

## Mechanism check

- Mean distinct residual points each task trained on over 10000 iterations: fixed uniform 100, DATS 234, uniform with refresh 5000. DATS draws more distinct locations than fixed uniform (2.3 times), which the refresh account requires.
- Mean relative L2 on test betas 2, 4, 6: fixed uniform 0.817, DATS 0.387, uniform with refresh 0.142.

## Difference from the paper (a difference in setup)

The paper reports 1.107 for uniform and 0.057 for DATS in this cell. Here DATS reached 0.451, and the refresh arm, which has no difficulty signal, reached 0.169. The setup differs in ways that could explain this: a separate reimplementation (the authors' code has no license and was not run), 10000 iterations on CPU instead of 15001, the task weight as written in the released code rather than equation 8, and 4 seeds. These results do not show that the paper's numbers are wrong.

## Checks

- Separately implemented local validation: a validator that imports nothing from the study code recomputed C, its interval, the fidelity ratio, the precision floor and the verdict from the raw per-seed files. 136 of 136 checks passed, and 6 of 6 planted corruptions were rejected.
- Clean rerun: seed 0, all 3 arms, reran in the same locked environment. Mean L2 matched on 3 of 3 cells with absolute difference 0.0 (tolerance 0.01). The cohort-level C rule was not checked, because only seed 0 of seeds 0 to 3 was rerun.

## Limits

- 4 seeds, one PDE, one budget (100 points per task), one architecture.
- DATS did not reproduce the paper's size of gain at this scale, so C compares against a weaker DATS than the paper's.
- The refresh arm draws far more distinct points (5000 per task) than DATS (234), so it tests refresh at a much higher refresh volume, not at matched distinct-point count.

## Unrun

- Seed 4 in all 3 arms.
- Clean rerun of seeds 1 to 3: cd <workspace>/toolkit && PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 XDG_CACHE_HOME=$(mktemp -d) python3 -m prt heavy -- ./environment/.venv/bin/python -B ./rerun/rerun_cells.py --seeds 1 2 3 --out results/rerun-3
- The authors' released code, 15001 iterations, other budgets, other PDEs, equation 8's gradient form.
