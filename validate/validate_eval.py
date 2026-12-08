"""Independent validator for the sealed evaluation (results/eval/*.json).

Written from PROTOCOL.md and the paper's metric (relative L2 per beta, mean over the 5 training betas).
Uses only the standard library and numpy; never imports src/ or scripts/.

  python validate/validate_eval.py            writes results/eval-validation.json
"""
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVAL = os.path.join(PKG, "results", "eval")
ARMS = ("uniform", "dats", "uniform_refresh")
COHORT = (0, 1, 2, 3, 4)
DEV_SEEDS = (900, 901)
TRAIN_BETAS = ("1.0", "3.0", "5.0", "7.0", "9.0")
TEST_BETAS = ("2.0", "4.0", "6.0")
ITERS = 10000
BUDGET = 100
REFRESH_DISTINCT = 100 + 49 * 100
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776}
TOL = 1e-9


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_cells():
    cells, empty = {}, []
    for name in sorted(os.listdir(EVAL)):
        if not name.endswith(".json"):
            continue
        path = os.path.join(EVAL, name)
        if os.path.getsize(path) == 0:
            empty.append(name)
            continue
        with open(path) as f:
            cells[name] = json.load(f)
    return cells, empty


def summary(cells):
    """Recompute every reported number from per-beta L2 values."""
    by = {(c["method"], c["seed"]): c for c in cells.values()}
    seeds = sorted(s for s in COHORT if all((a, s) in by for a in ARMS))
    m = {a: np.array([np.mean([by[(a, s)]["train_l2"][b] for b in TRAIN_BETAS]) for s in seeds]) for a in ARMS}
    U, D, R = m["uniform"], m["dats"], m["uniform_refresh"]
    C = (U.mean() - R.mean()) / (U.mean() - D.mean())
    rng = np.random.default_rng(0)
    boots = []
    for _ in range(10000):
        i = rng.integers(0, len(seeds), len(seeds))
        den = U[i].mean() - D[i].mean()
        boots.append((U[i].mean() - R[i].mean()) / den if den != 0 else np.nan)
    boots = np.array(boots)
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    gap = U - D
    n = len(seeds)
    half = T975[n - 1] * gap.std(ddof=1) / math.sqrt(n)
    fid_count = int((D < U).sum())
    ratio = U.mean() / D.mean()
    need = 4 if n == 5 else n
    fidelity = bool(fid_count >= need and ratio >= 2)
    floor = bool(half < gap.mean() / 2)
    tie = float(np.mean(np.abs(R - D)))
    covers_both = lo <= 0.25 and hi >= 0.50
    verdict = "inconclusive" if (not fidelity or not floor or covers_both) else (
        "refresh explains" if lo >= 0.50 else "allocation explains" if hi < 0.25 else "partial")
    return {
        "seeds": seeds,
        "per_seed": {a: m[a].tolist() for a in ARMS},
        "mean_l2": {a: float(m[a].mean()) for a in ARMS},
        "C": float(C), "C_bootstrap_95": [float(lo), float(hi)],
        "bootstrap_nan": int(np.isnan(boots).sum()),
        "dats_lower_seeds": fid_count, "ratio_U_over_D": float(ratio), "fidelity_passes": fidelity,
        "mean_gap": float(gap.mean()), "t_half_width": float(half), "floor_passes": floor,
        "R_below_U": int((R < U).sum()), "R_above_D": int((R > D).sum()),
        "mean_abs_R_minus_D": tie, "tie_limit": float(0.25 * gap.mean()),
        "distinct": {a: float(np.mean([np.mean(by[(a, s)]["distinct_points_drawn"]) for s in seeds])) for a in ARMS},
        "test_l2": {a: float(np.mean([np.mean([by[(a, s)]["test_l2"][b] for b in TEST_BETAS]) for s in seeds])) for a in ARMS},
        "disparity": {a: float(np.mean([max(by[(a, s)]["train_l2"][b] for b in TRAIN_BETAS) - min(by[(a, s)]["train_l2"][b] for b in TRAIN_BETAS) for s in seeds])) for a in ARMS},
        "verdict": verdict,
    }


def cell_checks(cells):
    """Identity, split and per-cell recomputation checks. Returns a list of (name, ok, detail)."""
    out = []
    for name, c in sorted(cells.items()):
        try:
            out += one_cell(name, c)
        except (KeyError, TypeError, ValueError) as e:
            out.append((f"{name}: required fields present", False, repr(e)))
    return out


def one_cell(name, c):
    out = []
    ok_id = name == f"{c['method']}-seed{c['seed']}.json" and c["method"] in ARMS
    out.append((f"{name}: filename matches method and seed", ok_id, f"{c['method']} {c['seed']}"))
    out.append((f"{name}: cohort seed, not development", c["seed"] in COHORT and c["seed"] not in DEV_SEEDS, str(c["seed"])))
    out.append((f"{name}: iterations and budget", c["iters"] == ITERS and c["budget_per_task"] == BUDGET, f"{c['iters']} {c['budget_per_task']}"))
    out.append((f"{name}: train and test beta splits", tuple(sorted(c["train_l2"], key=float)) == TRAIN_BETAS
                and tuple(sorted(c["test_l2"], key=float)) == TEST_BETAS, ",".join(c["train_l2"]) + " | " + ",".join(c["test_l2"])))
    tr = [c["train_l2"][b] for b in TRAIN_BETAS]
    te = [c["test_l2"][b] for b in TEST_BETAS]
    finite = all(math.isfinite(v) and v >= 0 for v in tr + te)
    out.append((f"{name}: L2 values finite and non-negative", finite, ""))
    out.append((f"{name}: mean_l2 recomputed", abs(np.mean(tr) - c["mean_l2"]) < TOL, f"{np.mean(tr)} vs {c['mean_l2']}"))
    out.append((f"{name}: disparity recomputed", abs(max(tr) - min(tr) - c["disparity"]) < TOL, ""))
    out.append((f"{name}: mean_test_l2 recomputed", abs(np.mean(te) - c["mean_test_l2"]) < TOL, ""))
    dp, fp = c["distinct_points_drawn"], c["final_points"]
    if c["method"] == "uniform":
        ok = dp == [BUDGET] * 5 and fp == [BUDGET] * 5 and c["sampler_history"] in ([], "[]")
    elif c["method"] == "uniform_refresh":
        ok = dp == [REFRESH_DISTINCT] * 5 and fp == [BUDGET] * 5
    else:
        ok = len(dp) == 5 and all(d >= f >= 10 for d, f in zip(dp, fp)) and abs(sum(fp) - 5 * BUDGET) <= 5
    out.append((f"{name}: point counts consistent with arm", ok, f"distinct {dp} final {fp}"))
    return out


def reported_checks(s, reported):
    out = []
    near = lambda a, b: abs(a - b) < 1e-9
    out.append(("seeds complete match report", s["seeds"] == reported["seeds_complete"], str(s["seeds"])))
    for a in ARMS:
        out.append((f"per-seed mean L2 {a} match report", all(near(v, reported["per_seed_mean_l2"][a][str(k)]) for k, v in zip(s["seeds"], s["per_seed"][a])), ""))
        out.append((f"mean L2 {a} match report", near(s["mean_l2"][a], reported["mean_l2"][a]), f"{s['mean_l2'][a]:.4f}"))
        out.append((f"distinct points {a} match report", near(s["distinct"][a], reported["mean_distinct_points_per_task"][a]), f"{s['distinct'][a]}"))
        out.append((f"test L2 {a} match report", near(s["test_l2"][a], reported["mean_test_l2"][a]), ""))
        out.append((f"disparity {a} match report", near(s["disparity"][a], reported["mean_disparity"][a]), ""))
    out.append(("C match report", near(s["C"], reported["C"]), f"{s['C']:.4f}"))
    out.append(("C bootstrap interval match report", all(abs(x - y) < 1e-6 for x, y in zip(s["C_bootstrap_95"], reported["C_bootstrap_95"])), str([round(x, 4) for x in s["C_bootstrap_95"]])))
    out.append(("fidelity count and ratio match report", s["dats_lower_seeds"] == reported["fidelity"]["dats_lower_seeds"]
                and near(s["ratio_U_over_D"], reported["fidelity"]["ratio_U_over_D"]) and s["fidelity_passes"] == reported["fidelity"]["passes"],
                f"{s['dats_lower_seeds']} of {len(s['seeds'])}, ratio {s['ratio_U_over_D']:.3f}, passes {s['fidelity_passes']}"))
    out.append(("precision floor match report", near(s["t_half_width"], reported["precision_floor"]["t_half_width"])
                and near(s["mean_gap"], reported["precision_floor"]["mean_gap"]) and s["floor_passes"] == reported["precision_floor"]["passes"],
                f"half-width {s['t_half_width']:.3f} vs half gap {s['mean_gap'] / 2:.3f}"))
    out.append(("direction counts match report", s["R_below_U"] == reported["R_below_U_seeds"] and s["R_above_D"] == reported["R_above_D_seeds"],
                f"R<U {s['R_below_U']}, R>D {s['R_above_D']}"))
    out.append(("tie margin match report", near(s["mean_abs_R_minus_D"], reported["tie_margin"]["mean_abs_R_minus_D"]) and near(s["tie_limit"], reported["tie_margin"]["limit"]), ""))
    out.append(("verdict match report", s["verdict"] == reported["verdict"], s["verdict"]))
    return out


def run_all(cells, reported):
    checks = cell_checks(cells)
    try:
        s = summary(cells)
        checks += reported_checks(s, reported)
    except Exception as e:
        s = None
        checks.append(("summary recomputation", False, repr(e)))
    return s, checks


def corruption_tests(cells, reported):
    """Each corruption must make at least one check fail."""
    def mutate(fn):
        c = copy.deepcopy(cells)
        fn(c)
        _, ch = run_all(c, reported)
        return not all(ok for _, ok, _ in ch)

    def reorder(c):
        a, b = c["uniform-seed0.json"], c["uniform-seed1.json"]
        c["uniform-seed0.json"], c["uniform-seed1.json"] = b, a

    def score(c):
        c["dats-seed2.json"]["train_l2"]["5.0"] += 0.05

    def membership(c):
        del c["uniform_refresh-seed3.json"]

    def label(c):
        x = c["dats-seed1.json"]
        x["method"] = "uniform_refresh"
        c["dats-seed1.json"] = x

    def dev_seed(c):
        c["uniform-seed2.json"]["seed"] = 900

    def split(c):
        t = c["dats-seed0.json"]
        t["train_l2"]["2.0"] = t["test_l2"].pop("2.0")
        t["test_l2"]["1.0"] = t["train_l2"].pop("1.0")

    tests = [("reorder: swap two uniform seed files", reorder), ("score change: dats seed 2 beta 5 L2 plus 0.05", score),
             ("membership change: drop uniform_refresh seed 3", membership), ("label flip: dats seed 1 relabelled uniform_refresh", label),
             ("development seed planted in cohort", dev_seed), ("split leak: swap a train and a test beta", split)]
    return [{"name": n, "rejected": mutate(f)} for n, f in tests]


def main():
    cells, empty = load_cells()
    with open(os.path.join(PKG, "results", "eval-summary.json")) as f:
        reported = json.load(f)
    s, checks = run_all(cells, reported)
    expected_missing = sorted(f"{a}-seed4.json" for a in ARMS)
    present = sorted(cells)
    missing = sorted(set(f"{a}-seed{k}.json" for a in ARMS for k in COHORT) - set(present))
    checks.append(("membership: 12 cells on seeds 0 to 3, seed 4 missing", missing == expected_missing and len(present) == 12,
                   f"present {len(present)}, missing {missing}, empty files {empty}"))
    checks.append(("missing runs match report", sorted(m + ".json" for m in reported["missing_runs"]) == expected_missing, str(reported["missing_runs"])))
    checks.append(("partial cohort labelled", reported["partial_cohort"] is True, ""))
    with open(os.path.join(EVAL, "progress.jsonl")) as f:
        prog = [json.loads(line) for line in f if line.strip()]
    last = prog[-1]
    checks.append(("progress log ends inside uniform seed 4", last["method"] == "uniform" and last["seed"] == 4 and last["iter"] < ITERS, f"{last['method']} seed {last['seed']} iter {last['iter']}, {len(prog)} lines"))
    inputs = {os.path.relpath(os.path.join(EVAL, n), PKG): sha256(os.path.join(EVAL, n)) for n in sorted(os.listdir(EVAL))}
    inputs["results/eval-summary.json"] = sha256(os.path.join(PKG, "results", "eval-summary.json"))
    inputs["PROTOCOL.md"] = sha256(os.path.join(PKG, "PROTOCOL.md"))
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)
    sealed = seal.get("files", {}).get("PROTOCOL.md")
    sealed_hash = sealed.get("sha256") if isinstance(sealed, dict) else sealed
    checks.append(("PROTOCOL.md hash equals the sealed hash", sealed_hash == inputs["PROTOCOL.md"], str(sealed_hash)[:16]))
    ct = corruption_tests(cells, reported)
    passed = all(ok for _, ok, _ in checks) and all(t["rejected"] for t in ct)
    rec = {
        "validator": "validate/validate_eval.py",
        "label": "separately implemented local validation",
        "inputs": inputs,
        "passed": passed,
        "checks": [{"name": n, "ok": bool(ok), "detail": d} for n, ok, d in checks],
        "corruption_tests": ct,
        "recomputed": {"primary_endpoint": s["C"] if s else None, **(s or {})},
    }
    out = os.environ.get("VALIDATION_OUT") or os.path.join(PKG, "results", "eval-validation.json")
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    failed = [c["name"] for c in rec["checks"] if not c["ok"]]
    print(f"passed={passed} checks={len(checks)} failed={failed} corruption_rejected={sum(t['rejected'] for t in ct)}/{len(ct)}")
    print(json.dumps({k: rec["recomputed"][k] for k in ("C", "C_bootstrap_95", "ratio_U_over_D", "t_half_width", "verdict")}))
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
