# Uniform task sampling with point refresh on the DATS convection HyperPINN

[Open the interactive study](https://harsh23kashyap.github.io/dats-uniform-refresh-convection/)

A small local study of one cell of DATS (Toloubidokhti et al., "DATS: Difficulty-Aware Task Sampler for Meta-Learning Physics-Informed Neural Networks", ICLR 2024): the convection HyperPINN with 100 residual points per task, where the paper's Table D.4 reports a mean relative L2 error of 1.107 for uniform task sampling and 0.057 for DATS.

## Question

In the released code, the uniform arm trains on one fixed set of 100 residual points per task, while DATS-rp draws fresh points when a task's share grows. How much of the error gap between fixed uniform sampling and DATS does a uniform arm close if it redraws its 100 points every 200 iterations, with no difficulty signal?

Hypothesis (sealed before the evaluation ran): the refresh arm closes at least half of the gap.

## Finding

- Verdict by the sealed protocol: inconclusive. Two checks failed, so a gap-closed value is reported but no direction is called.
- Gap closed, C = (U minus R) / (U minus D): 1.71, bootstrap 95% interval 1.29 to 2.89, on 4 seeds (seeds 0 to 3 of the 5 planned).
- Mean relative L2 over the 5 training betas, 4 seeds: fixed uniform 0.849, DATS 0.451, uniform with refresh 0.169.
- Uniform with refresh was below fixed uniform on 4 of 4 seeds and below DATS on 4 of 4 seeds.
- Control: the refresh arm uses the same 100 points per task per iteration, the same 200-iteration period as DATS and the same random distribution, with no difficulty signal. Fixed uniform is the paper's baseline; DATS was below it on 4 of 4 seeds.

Why inconclusive: the protocol required a uniform to DATS error ratio of at least 2 before the extension is read. It was 1.88 (the paper's is about 19). The 95% t half-width on the uniform minus DATS gap was 0.307 against a required 0.199. Seed 4 is missing in all 3 arms: the evaluation stopped at 78.6 minutes and the protocol's 90-minute rule limited the cohort to seeds 0 to 3.

The difference from the paper is a difference in setup: a separate reimplementation (the authors' code has no license and was not run), 10000 iterations on CPU instead of 15001, the task weight as written in the released code rather than equation 8, and 4 seeds. These results do not show that the paper's numbers are wrong.

## What was done

- Reproduced: the paper's fixed uniform and DATS-rp arms on this one cell, in a fresh implementation (src/dats_pinn.py).
- Extended and measured: a third arm, uniform with refresh every 200 iterations. Mean distinct points per task over 10000 iterations: fixed uniform 100, DATS 234, uniform with refresh 5000. The refresh arm therefore sees far more distinct points than DATS; it is not matched on distinct-point count.
- Application: a static site that shows the result, a case explorer (seed 0 to 3, two arms, per-beta errors and a JSON export) and the checks below.

## Install and run

CPU only. Install uv, then from the package folder:

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests          # 9 passed
VALIDATION_OUT="$(mktemp -d)/v.json" environment/.venv/bin/python -B validate/validate_eval.py
```

The validator prints `passed=True checks=136 failed=[] corruption_rejected=6/6`. The sealed evaluation (`environment/.venv/bin/python -B scripts/run.py eval --out <new folder>`) took 78.6 minutes for 12 of 15 cells on one laptop CPU. Clean rerun of one seed: `environment/.venv/bin/python -B rerun/rerun_cells.py --seeds 0 --out results/<new folder>`, then `python3 -B rerun/compare_rerun.py --rerun results/<new folder> --seeds 0 --command "<the command>"`. Both scripts refuse to overwrite existing outputs.

Site:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

## Evidence labels

- actual local execution: the evaluation numbers above (results/eval, results/eval-summary.json).
- separately implemented local validation: a validator that imports nothing from the study code recomputed C, its interval, the fidelity ratio, the precision floor and the verdict; 136 of 136 checks passed and 6 of 6 planted corruptions were rejected (results/eval-validation.json).
- clean rerun: seed 0 in all 3 arms reran in the same locked environment and matched mean L2 on 3 of 3 cells with absolute difference 0.0 (tolerance 0.01). Seeds 1 to 3 were not rerun, so the cohort-level C rule was not checked (results/rerun.json).
- locally QA checked: the site passed 39 of 39 local QA checks (qa/qa-report.json).
- awaiting deployment: the site has not been deployed.

## Limits

- 4 seeds, one PDE, one budget of 100 points per task, one architecture.
- DATS did not reach the paper's size of gain here, so C compares against a weaker DATS than the paper's.
- The refresh arm tests refresh at a much higher distinct-point volume (5000 per task) than DATS (234).
- Not run: seed 4, the authors' released code, 15001 iterations, other budgets and PDEs, equation 8's gradient form.

## Licenses and credits

Our code is MIT (LICENSE). Paper, upstream code and dependency licenses are in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. The method is from Toloubidokhti, Ye, Missel, Jiang, Kumar, Shrestha and Wang (ICLR 2024).

## Assistance and affiliation

Written with AI assistance and checked by the author. This is an independent study, not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
