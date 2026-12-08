# Environment

Fresh machine setup, CPU only, no GPU needed.

1. Install uv (0.11.31 was used): https://docs.astral.sh/uv/
2. From this folder:

```
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

`uv sync --frozen` installs exactly what `uv.lock` records (Python 3.12, torch 2.5.1, numpy 2.1.3, pytest 8.3.4). uv downloads Python 3.12 if it is missing.

3. Development slice (allowed before and after the seal, seeds outside 0 to 4):

```
.venv/bin/python ../scripts/run.py dev --seeds 900 901 --iters 2000 --out results/dev-new
```

4. Sealed evaluation (checks `results/freeze.json` first and refuses to overwrite outputs):

```
.venv/bin/python ../scripts/run.py eval --out results/eval
```

No credentials, network access or downloads are needed at run time.
