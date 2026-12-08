# tests

`test_dats_pinn.py`: 9 tests (7 functions, some parametrized) on the analytic ground truth, the equation 11 reallocation floor, DATS probabilities, a short training run in each of the 3 arms, rejection of an unknown method, and the runner's refusal to overwrite files or use evaluation seeds in development. Sealed.

Run from the package folder: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`. Expected: 9 passed.
