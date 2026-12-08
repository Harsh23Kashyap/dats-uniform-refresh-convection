"""Accept a case export only if every value in it equals the site's data file and the provenance matches. Run from the package folder."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
METHODS = {"uniform", "dats", "uniform_refresh"}


def data_file():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(HERE, "..", rel)
        if os.path.exists(path):
            return path
    sys.exit("FAIL no data.json in website/dist or website/public")


def main(path):
    exp = json.load(open(path))
    data = json.load(open(data_file()))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data file does not match its own data_sha256")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from the data file")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= ids:
        problems.append("claim_ids missing or unknown")
    case = exp.get("case", {})
    seed, a, b = case.get("seed"), case.get("arm_a"), case.get("arm_b")
    if a not in METHODS or b not in METHODS:
        sys.exit("FAIL unknown arm in case")
    cells = {(c["method"], c["seed"]): c for c in data["cells"]}
    ca, cb = cells.get((a, seed)), cells.get((b, seed))
    if not ca or not cb:
        sys.exit(f"FAIL no stored cell for seed {seed}")
    expected = {}
    for split, key in (("train", "train_l2"), ("test", "test_l2")):
        for beta in ca[key]:
            expected[beta] = (split, ca[key][beta], cb[key][beta])
    rows = exp.get("rows", [])
    if sorted(r["beta"] for r in rows) != sorted(expected):
        problems.append("rows do not cover the stored betas exactly")
    for r in rows:
        want = expected.get(r["beta"])
        if not want:
            continue
        split, va, vb = want
        if r["split"] != split or r["a"] != va or r["b"] != vb or abs(r["difference"] - (vb - va)) > 1e-12:
            problems.append(f"row beta {r['beta']} differs from the stored cells")
    if exp.get("mean_l2") != {"arm_a": ca["mean_l2"], "arm_b": cb["mean_l2"]}:
        problems.append("mean_l2 differs from the stored cells")
    if exp.get("sources") != [{"file": ca["source"], "sha256": ca["source_sha256"]}, {"file": cb["source"], "sha256": cb["source_sha256"]}]:
        problems.append("sources differ from the stored cells")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"seed {seed}, {a} vs {b}, {len(rows)} rows")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main(sys.argv[1])
