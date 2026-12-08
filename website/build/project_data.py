"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


METHODS = ("uniform", "dats", "uniform_refresh")


def cells():
    """One record per finished evaluation cell; the 0-byte seed 4 file is not a finished cell and is left out."""
    summary = json.load(open(os.path.join(PKG, "results", "eval-summary.json")))
    out = []
    for seed in summary["seeds_complete"]:
        for method in METHODS:
            rel = f"results/eval/{method}-seed{seed}.json"
            rec = json.load(open(os.path.join(PKG, rel)))
            assert (rec["method"], rec["seed"]) == (method, seed), rel
            out.append({"method": method, "seed": seed, "iters": rec["iters"], "source": rel, "source_sha256": sha256(os.path.join(PKG, rel)),
                        "train_l2": rec["train_l2"], "test_l2": rec["test_l2"], "mean_l2": rec["mean_l2"],
                        "distinct_points_drawn": rec["distinct_points_drawn"]})
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["cells"] = cells()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
