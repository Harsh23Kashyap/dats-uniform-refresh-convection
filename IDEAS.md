# Ideas

## Candidates

1. Refresh control. Add a uniform arm that redraws its 100 random residual points per task every 200 iterations, so it sees fresh locations as DATS-rp does, with no difficulty signal. Tests whether point refresh explains the budget-100 gap.
2. Loss-proportional allocation. Split the 500-point budget in proportion to each task's current training loss, with no gradient alignment term. Tests whether the gradient-agreement weight of equation 8 adds anything over a plain difficulty proxy.
3. Equation 8 against the released weight. Run DATS-rp with w_i as the gradient dot product of equation 8 and compare with the released form (loss magnitudes times cosine). Tests whether the paper's equation and its code give the same allocation and error.

## Novelty check

- Not searched (quick depth).
- Closest paper met in the reading: the DATS paper itself, Section 5.2 and Figure 2, which pairs uniform task sampling with adaptive residual samplers (including RAD). None of those is a plain random refresh at matched per-iteration count on the budget-100 convection cell.

## Chosen hypothesis

Candidate 1.

- Mechanism: at 100 points per task, a PINN trained on one fixed set of residual points can fit the PDE on those points and miss it elsewhere. DATS-rp, as released, keeps replacing part of its points with fresh draws, which acts as resampling. If that is the main driver, a uniform arm with random refresh should recover most of DATS's gain without any task weighting.
- Outcomes that can be told apart, on mean relative L2 over the 5 training betas, paired by seed:
  - Refresh explains the gain: refreshed uniform closes at least 50% of the gap between fixed uniform and DATS.
  - Allocation explains the gain: refreshed uniform closes under 25% of the gap.
  - Between 25% and 50%: partial, reported as such.
- Mechanism check: the number of distinct residual locations each arm trains on over the run, logged per task. If DATS's count is not higher than fixed uniform's, the mechanism is wrong regardless of the error result.
