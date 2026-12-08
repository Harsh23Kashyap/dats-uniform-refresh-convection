"""Run the sealed evaluation command once, inside a gzip receipt.

The sealed runner (scripts/run.py) writes per-cell JSON and progress.jsonl but no receipt.
This wrapper adds one receipt for the one expensive call; it does not change the command.
"""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402

CMD = [os.path.join(PKG, "environment/.venv/bin/python"), os.path.join(PKG, "scripts/run.py"),
       "eval", "--out", "results/eval"]
INPUTS = [os.path.join(PKG, p) for p in ("PROTOCOL.md", "scripts/run.py", "src/dats_pinn.py", "environment/uv.lock")]

if __name__ == "__main__":
    os.makedirs(os.path.join(PKG, "results/receipts"), exist_ok=True)
    rec = integrity.run_with_receipt(CMD, os.path.join(PKG, "results/receipts/eval.json.gz"), cwd=PKG,
                                     timeout=5700, inputs=INPUTS)
    sys.stdout.write(rec["stdout"])
    sys.stderr.write(rec["stderr"])
    print(f"returncode={rec['returncode']} timed_out={rec['timed_out']} seconds={rec['seconds']}")
    sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)
