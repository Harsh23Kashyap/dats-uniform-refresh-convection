"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    import hashlib
    seen = set()
    for cell in data.get("cells", []):
        path = os.path.join(PKG, cell["source"])
        rec = json.load(open(path))
        if hashlib.sha256(open(path, "rb").read()).hexdigest() != cell["source_sha256"]:
            problems.append(f"{cell['source']} hash differs")
        for key in ("method", "seed", "iters", "train_l2", "test_l2", "mean_l2", "distinct_points_drawn"):
            if rec[key] != cell[key]:
                problems.append(f"{cell['source']} field {key} differs")
        seen.add((cell["method"], cell["seed"]))
    summary = json.load(open(os.path.join(PKG, "results", "eval-summary.json")))
    want = {(m, s) for s in summary["seeds_complete"] for m in summary["mean_l2"]}
    if seen != want:
        problems.append(f"cells {sorted(seen)} differ from the finished cohort {sorted(want)}")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
