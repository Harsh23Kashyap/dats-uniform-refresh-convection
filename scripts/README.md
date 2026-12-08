# scripts

- `run.py`: development slice (`dev`, seeds outside 0 to 4) and sealed evaluation (`eval`, settings from PROTOCOL.md). Checks the seal and never overwrites an output file. Sealed.
- `eval_with_receipt.py`: runs the sealed evaluation command once inside a receipt wrapper.
- `analyze_eval.py`: computes the primary endpoint from results/eval/*.json and writes results/eval-summary.json once.

Commands for the development slice and the sealed evaluation are in environment/README.md.
