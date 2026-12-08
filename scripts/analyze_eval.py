"""Primary endpoint from the raw evaluation JSON, as PROTOCOL.md defines it.

Reads results/eval/<arm>-seed<s>.json only; writes results/eval-summary.json (write-once).
The independent validator recomputes all of this without importing this file.
"""
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

SEEDS = [0, 1, 2, 3, 4]
ARMS = ("uniform", "dats", "uniform_refresh")
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776}


def load(arm, s):
    p = os.path.join(PKG, "results/eval", f"{arm}-seed{s}.json")
    if not os.path.exists(p) or os.path.getsize(p) == 0:
        return None
    return json.load(open(p))


def gap_closed(U, D, R):
    den = U.mean() - D.mean()
    return float("nan") if den == 0 else float((U.mean() - R.mean()) / den)


def main():
    runs = {a: {s: load(a, s) for s in SEEDS} for a in ARMS}
    seeds = [s for s in SEEDS if all(runs[a][s] for a in ARMS)]
    missing = [f"{a}-seed{s}" for a in ARMS for s in SEEDS if not runs[a][s]]
    U = np.array([runs["uniform"][s]["mean_l2"] for s in seeds])
    D = np.array([runs["dats"][s]["mean_l2"] for s in seeds])
    R = np.array([runs["uniform_refresh"][s]["mean_l2"] for s in seeds])
    n = len(seeds)
    C = gap_closed(U, D, R)
    rng = np.random.default_rng(0)
    boot = []
    for _ in range(10000):
        idx = rng.integers(0, n, n)
        boot.append(gap_closed(U[idx], D[idx], R[idx]))
    boot = np.array(boot)
    finite = boot[np.isfinite(boot)]
    lo, hi = (float(np.percentile(finite, 2.5)), float(np.percentile(finite, 97.5))) if finite.size else (None, None)
    diff = U - D
    half = T975[n - 1] * diff.std(ddof=1) / math.sqrt(n) if n > 1 else float("inf")
    fid_wins = int((D < U).sum())
    ratio = float(U.mean() / D.mean())
    fidelity_ok = fid_wins >= 4 and ratio >= 2
    floor_ok = bool(half < 0.5 * diff.mean())
    covers_both = lo is None or (lo <= 0.25 and hi >= 0.50)
    if not fidelity_ok or not floor_ok or covers_both:
        verdict = "inconclusive"
    elif lo >= 0.50 and int((R < U).sum()) >= 4:
        verdict = "refresh explains the gain"
    elif hi < 0.25 and int((R > D).sum()) >= 4:
        verdict = "allocation explains the gain"
    else:
        verdict = "partial or undirected"
    distinct = {a: float(np.mean([np.mean(runs[a][s]["distinct_points_drawn"]) if isinstance(
        runs[a][s]["distinct_points_drawn"], list) else np.mean(list(runs[a][s]["distinct_points_drawn"].values()))
        for s in seeds])) for a in ARMS}
    out = {
        "seeds_complete": seeds, "missing_runs": missing, "partial_cohort": n < 5,
        "per_seed_mean_l2": {a: {str(s): runs[a][s]["mean_l2"] for s in seeds} for a in ARMS},
        "mean_l2": {"uniform": float(U.mean()), "dats": float(D.mean()), "uniform_refresh": float(R.mean())},
        "C": C, "C_bootstrap_95": [lo, hi], "bootstrap_nan_resamples": int(boot.size - finite.size),
        "fidelity": {"dats_lower_seeds": fid_wins, "of": n, "ratio_U_over_D": ratio, "passes": fidelity_ok},
        "precision_floor": {"mean_gap": float(diff.mean()), "t_half_width": float(half), "passes": floor_ok},
        "R_below_U_seeds": int((R < U).sum()), "R_above_D_seeds": int((R > D).sum()),
        "tie_margin": {"mean_abs_R_minus_D": float(np.abs(R - D).mean()), "limit": float(0.25 * diff.mean())},
        "mean_distinct_points_per_task": distinct,
        "mean_test_l2": {a: float(np.mean([runs[a][s]["mean_test_l2"] for s in seeds])) for a in ARMS},
        "mean_disparity": {a: float(np.mean([runs[a][s]["disparity"] for s in seeds])) for a in ARMS},
        "verdict": verdict,
    }
    with integrity.open_new(os.path.join(PKG, "results/eval-summary.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
