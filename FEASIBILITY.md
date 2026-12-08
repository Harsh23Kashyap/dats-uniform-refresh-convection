# Feasibility

Checked 2026-12-02 on this laptop (Apple silicon, macOS 25.6, CPU only).

## Tools

- uv 0.11.31 (Homebrew). Python 3.12.13 picked by uv for the project (system Python is 3.14.6, for which torch 2.5.1 has no wheel).
- Pinned in `environment/pyproject.toml` and locked in `environment/uv.lock` (sha256 95957ef2936794d9b7239aac824ae9c81ae89128d4bdb56c5a0987290bb836bc): torch 2.5.1, numpy 2.1.3, pytest 8.3.4, 30 packages resolved in total.
- No npm packages and no release binaries.

## Install commands used

```
cd environment
uv lock
uv sync
.venv/bin/python -c "import torch, numpy; print(torch.__version__, numpy.__version__)"   # 2.5.1 2.1.3
```

## Inputs

- Paper PDF: cache/papers/dats-iclr2024.pdf, sha256 00371f809edbc3467ed683f918fd8ec7762e11b160f1d283164dd968c14c9fb7.
- Authors' code (read only, no license, private): github.com/maryamTolou/DATS_ICLR2024 at af2b641b416e5899f40cc42493c8df0b9f9f1c61. Nothing from it is imported or copied; `src/dats_pinn.py` is a fresh implementation.
- Data: none. Ground truth is the closed-form FFT solution, checked in `tests/test_dats_pinn.py` against sin(x - beta t) to 1e-10.

## Preflight

- Unit tests: `environment/.venv/bin/python -m pytest -q tests`, 9 of 9 passed in 3.33 s.
- Timing probe: 201 DATS iterations in 6.9 s. Development slice at 2000 iterations: 4 runs in 139.9 s (uniform 36.5 to 45.1 s, DATS 28.2 to 29.3 s per run) with 4 torch threads.
- Estimated evaluation cost at 10000 iterations: about 2.5 to 4 minutes per run from the 2000-iteration timings (linear scaling assumed, not timed). 3 arms by 5 seeds is 15 runs, about 40 to 60 minutes.
- Disk: under 5 MB of outputs per run set; the virtual environment is outside the package manifest (`.venv` is skipped).
