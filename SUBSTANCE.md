# Substance

## What an expert learns

In a separate CPU reimplementation of the DATS convection HyperPINN at 100 residual points per task, a uniform arm that only redraws its points every 200 iterations reached mean L2 0.169 against 0.451 for DATS and 0.849 for fixed uniform on 4 seeds, which suggests the paper's low-budget baseline may confound task allocation with point refresh, though the sealed protocol calls this run inconclusive.

## Strongest objection

DATS did not reproduce here: its error was 0.451 against the paper's 0.057, and the uniform to DATS ratio was 1.88 against the paper's roughly 19, so the refresh arm may only be beating a weakened DATS. The setup also differs (10000 iterations instead of 15001, the released-code task weight, no authors' code run, 4 seeds), and the refresh arm saw 5000 distinct points per task against DATS's 234, so it does not isolate refresh at matched volume.

## Auditor verdict

Accept. Every headline number traces to results/eval-summary.json, results/eval-validation.json or results/rerun.json (10 of 10 claims checked), the run is labelled inconclusive by its own sealed rule, and the objection above is stated on the site and in FINDINGS.md rather than hidden. The finding is narrow (one cell, 4 of 5 seeds, seed 0 rerun only), not thin: it is a measured, validated result with its limits named.
