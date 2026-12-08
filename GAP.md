# Gap

## Demonstrated

- DATS (ICLR 2024) sets the sampling probability of each PDE configuration in a meta-PINN from a closed form (equation 9), using how well each task's training gradient agrees with the validation gradients. DATS-rp turns those probabilities into a split of a fixed residual-point budget (equation 11).
- On the convection equation with a HyperPINN, 5 training values of beta and 100 residual points per task, Table D.4 reports mean relative L2 error 1.107 for uniform sampling and 0.057 for DATS. At 2000 points per task the gap closes (uniform 0.064, DATS 0.056).
- Assumptions: a discrete task set; an analytic ground truth on a 256 by 100 grid; a number of seeds that the paper does not state; GPU training for 10000 to 15001 iterations.

## Reproducible here

- The convection ground truth is a closed form, so data costs nothing.
- The model is small (PINN 5 by 16, hypernetwork under 4000 parameters). A timing probe of our fresh implementation took 6.9 s for 201 DATS iterations on this laptop's CPU, about 34 ms per iteration, so a 2000-iteration run costs about 70 s.
- The authors' code has no license, so the public implementation is our own (`src/dats_pinn.py`).
- Not reproducible here at quick depth: the full 15001-iteration schedule across all budgets, Navier-Stokes, and the MAD-PINN rows.

## Weakness

- Confound in the budget-100 comparison. In the released code, the uniform arm trains on one fixed set of 100 residual points for the whole run (`residual_sampler.type = fixed`). The DATS arm, when a task's share grows, appends freshly drawn random points and drops the oldest ones when it shrinks (`generate_epoch_dataset`, Convection/model.py). Over a run, DATS therefore sees many more distinct residual locations than uniform does, at the same per-iteration count. The paper attributes the gap to difficulty-aware allocation; point refresh alone could explain part or all of it.
- The paper's disparity at budget 100 is worse for DATS (0.100) than for uniform (0.064) and self-paced (0.063), which the text does not discuss.
- The code's task weight (loss magnitudes times gradient cosine) differs from equation 8 (gradient dot product).
- No seed count is given for any ±.

## Prior work

- Within the paper: Section 5.2 and Figure 2 compare DATS-rp with residual-point samplers (RAD and others) applied to uniform task sampling, which is the closest existing control. Those rows use adaptive residual samplers, not a plain random refresh at matched per-iteration count, and the budget-100 convection cell in Table D.4 compares only against the fixed-point uniform arm.
- Later work: not searched (quick depth).

## Outcomes

- Useful: uniform sampling with random refresh of its 100 points per task (every 200 iterations, same as the DATS period) closes at least half of the uniform-to-DATS gap in mean L2. That would show that much of the reported gain at this budget comes from point refresh.
- Tie: refreshed uniform lands within the equivalence margin of DATS (stated in PROTOCOL.md).
- Failure of the idea: refreshed uniform stays near fixed uniform (closes under a quarter of the gap), which supports the paper's account that allocation, not refresh, drives the gain.
