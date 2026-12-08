# Exposure ledger

Every look at outcome data before and after the seal, in order.

| Date | Data looked at | Seeds | Arms | Iterations | Purpose | Changed the design |
|---|---|---|---|---|---|---|
| 2026-12-02 | timing probe, mean L2 printed | 1 | uniform (100 it), dats (201 it) | 100, 201 | cost per iteration | yes: set dev iterations to 2000 |
| 2026-12-02 | development slice, all metrics and sampler history | 900, 901 | uniform, dats | 2000 | baseline fidelity | yes: evaluation iterations raised to 10000, fidelity precondition added |
| 2026-12-02 | development probe started | 900 | dats, uniform | 10000 | cost and direction at the paper's schedule; finished after the seal (279.1 s), so it changed nothing | no |

| 2026-12-02 to 2026-12-05 | sealed evaluation, all 12 finished cells and progress.jsonl | 0, 1, 2, 3 (seed 4 missing) | uniform, dats, uniform_refresh | 10000 | primary endpoint, one sealed run started 08:41:33, ended at 10:00:11 during uniform seed 4 when its session ended; read by the resumed stage on 2026-12-05 | no: not rerun, seed 4 reported missing as PROTOCOL.md says |
| 2026-12-05 | sealed evaluation, 12 finished cells, progress.jsonl, eval-summary.json | 0, 1, 2, 3 | uniform, dats, uniform_refresh | 10000 | independent validation (validate/validate_eval.py) | no |
| 2026-12-05 | clean rerun attempt results/rerun-1, uniform seed 0 progress to iteration 500 (train loss only, no L2 endpoint) | 0 | uniform | 500 of 10000 | clean rerun, stopped: under 4-slot heavy contention iteration 500 took 129.6 s against 5.58 s in the sealed run | no |
| 2026-12-05 | clean rerun results/rerun-2, all 3 cells for seed 0 | 0 | uniform, dats, uniform_refresh | 10000 | clean rerun, compared by rerun/compare_rerun.py into results/rerun.json; mean L2 equal to the sealed cells to every stored digit on 3 of 3 | no |

Statement at the seal (kept): evaluation seeds 0 to 4 had not been run by anyone. The refresh arm (`uniform_refresh`) has not been run on any seed beyond the 3-iteration unit test.
