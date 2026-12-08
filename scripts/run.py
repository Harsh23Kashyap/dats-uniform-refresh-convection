"""Runner for the development slice and the sealed evaluation cohort.

  run.py dev  --seeds 900 901 --iters 2000 --out results/dev
  run.py eval --out results/eval            (seeds, iterations and arms come from PROTOCOL.md; seal checked)

Every (arm, seed) writes one new JSON file and refuses to overwrite it.
"""
import argparse
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import torch  # noqa: E402

import dats_pinn  # noqa: E402
from prt import integrity  # noqa: E402

EVAL_SEEDS = list(range(0, 5))
EVAL_ITERS = 10000
EVAL_ARMS = ("uniform", "dats", "uniform_refresh")


def run_cell(method, seed, iters, out_dir):
    path = os.path.join(out_dir, f"{method}-seed{seed}.json")
    progress_path = os.path.join(out_dir, "progress.jsonl")
    with integrity.open_new(path) as f:
        result = dats_pinn.train(method, seed, iters, log_every=250,
                                 progress=lambda r: integrity.append_progress(progress_path, r))
        json.dump(result, f, indent=1)
    print(f"{method} seed={seed} mean_l2={result['mean_l2']:.4f} disparity={result['disparity']:.4f} "
          f"seconds={result['seconds']}", flush=True)
    return result


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("dev", "eval"))
    ap.add_argument("--seeds", type=int, nargs="*")
    ap.add_argument("--iters", type=int)
    ap.add_argument("--arms", nargs="*", default=["uniform", "dats"])
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    torch.set_num_threads(4)
    out_dir = os.path.join(PKG, a.out)
    if a.stage == "eval":
        problems = integrity.check_seal(PKG)
        if problems:
            sys.exit(f"seal check failed: {problems}")
        if a.seeds or a.iters:
            sys.exit("eval takes seeds and iterations from the sealed protocol, not the command line")
        seeds, iters, arms = EVAL_SEEDS, EVAL_ITERS, EVAL_ARMS
    else:
        if set(a.seeds or []) & set(EVAL_SEEDS):
            sys.exit("development seeds must not overlap the evaluation cohort")
        seeds, iters, arms = a.seeds, a.iters, a.arms
    os.makedirs(out_dir, exist_ok=True)
    started = time.time()
    for seed in seeds:
        for arm in arms:
            run_cell(arm, seed, iters, out_dir)
    print(f"total_seconds={time.time() - started:.1f}")


if __name__ == "__main__":
    main()
