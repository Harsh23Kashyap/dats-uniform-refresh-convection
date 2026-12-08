# validate

`validate_eval.py` recomputes the primary endpoint, its bootstrap interval, the fidelity ratio, the precision floor and the verdict from results/eval/*.json. It uses numpy and the standard library only and imports nothing from src/ or scripts/. It also plants 6 corruptions and checks that each is rejected.

The file results/eval-validation.json is write-once. To check it again without overwriting it:

```
VALIDATION_OUT="$(mktemp -d)/v.json" environment/.venv/bin/python -B validate/validate_eval.py
```

Expected: `passed=True checks=136 failed=[] corruption_rejected=6/6`.
