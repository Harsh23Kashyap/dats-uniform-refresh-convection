# Paper selection

Checked 2026-12-02. Quick depth: the card allowed 2 candidates, then up to 2 more if neither passed. The first 2 failed the gate, so 4 were examined. Candidates came from the lab publication list (https://www.rit.edu/cblwang/publications). No paper was named or offered by the professor.

Gate used for every candidate: authorship verified on the paper itself; open-access paper; code that installs with pip; public or computable data; primary experiment under about 15 minutes per run on a CPU-only Apple laptop (30 minutes with the clean rerun); a reduced scale at which the reported effect should still show. Licenses were read from the repository root after a shallow clone.

Chosen paper: DATS: Difficulty-Aware Task Sampler for Meta-Learning Physics-Informed Neural Networks (ICLR 2024), candidate 4 below.

## Candidate 1: Gradient-based active learning for intelligent discovery of colloidal phase diagrams

- Venue and year: Molecular Systems Design & Engineering 11(6):552-565, 2026. DOI https://doi.org/10.1039/d5me00233h
- Authors: Sumeet Vadhavkar, Pradeep Bajracharya, Md Shakil Zaman, Poornima Padmanabhan, Linwei Wang (last author). All five list RIT affiliations in the Crossref record.
- Open access: not confirmed in this check.
- Code: no public repository found. Data: molecular dynamics results, which the data availability statement (as summarised by a public review page, https://www.nabu.science/paper/10.1039%2Fd5me00233h) says are available on reasonable request.
- Gate: fails on artifact and data. The reference boundary comes from a dense MD grid that is not public, and producing it means running MD simulations.
- Substance (of 100): scientific value 20/30, centrality 18/25, headroom 14/20, scale invariance 8/15, fit 6/10. Total 66. Not chosen because it failed the gate.

## Candidate 2: Continual Slow-and-Fast Adaptation of Latent Neural Dynamics (CoSFan)

- Venue and year: ICLR 2025. https://openreview.net/forum?id=Dl3MsjaIdp
- Authors: Ryan Missel, Linwei Wang (last author), both Rochester Institute of Technology per the paper header.
- Code: https://github.com/qu-gg/CoSFan at commit fe4d256085a5ab07d5fb083723f322f2631ad27a. No LICENSE file in the repository root (checked after clone). Pins torch 1.13.1 and pytorch-lightning 1.9.0.
- Data: not in the repository (`data/put_your_data_here.txt`); the high-dimensional Hamiltonian image sequences must be generated first.
- Gate: fails on compute fit. Training latent dynamics meta-models over image sequences across a stream of tasks will not fit in 15 minutes on a CPU, and the old torch pin is a setup risk.
- Substance: scientific value 24/30, centrality 22/25, headroom 14/20, scale invariance 6/15, fit 7/10. Total 73. Not chosen because it failed the gate.

## Candidate 3: Sequential Latent Variable Models for Few-Shot High-Dimensional Time-Series Forecasting

- Venue and year: ICLR 2023. https://openreview.net/forum?id=7C9aRX2nBf2
- Authors: Xiajun Jiang, Ryan Missel (equal contribution), Zhiyuan Li, Linwei Wang (last author).
- Code: https://github.com/john-x-jiang/meta_ssm at commit e8fdd5ff9da2927220748766eb18cb472e81279c. No LICENSE file in the repository root.
- Data: bouncing-ball and mixed-physics image sequences produced with generators from earlier papers.
- Gate: fails on compute fit, for the same reason as candidate 2: image-sequence meta-training across many dynamics is a GPU-scale job.
- Substance: scientific value 23/30, centrality 22/25, headroom 13/20, scale invariance 6/15, fit 7/10. Total 71. Not chosen because it failed the gate.

## Candidate 4 (chosen): DATS: Difficulty-Aware Task Sampler for Meta-Learning Physics-Informed Neural Networks

- Venue and year: ICLR 2024. Proceedings PDF https://proceedings.iclr.cc/paper_files/paper/2024/file/56dcc5a7b91a63f81bbcf91ba8699c74-Paper-Conference.pdf ; OpenReview https://openreview.net/forum?id=EvyYFSxdgB
- Authors: Maryam Toloubidokhti (equal contribution, RIT), Yubo Ye (equal contribution, Zhejiang University), Ryan Missel (RIT), Xiajun Jiang (RIT), Nilesh Kumar (RIT), Ruby Shrestha (RIT), Linwei Wang (last author, RIT), per the paper header.
- Code: https://github.com/maryamTolou/DATS_ICLR2024 at commit af2b641b416e5899f40cc42493c8df0b9f9f1c61, named as the source code in footnote 1 of the paper. No LICENSE file in the repository root. The clone stays in `private/`; public files must reimplement the mechanism (the task probability update of equation 9 and the residual-point allocation of equation 11) rather than copy code.
- Data: none to download. The convection equation u_t + beta u_x = 0 has a closed-form solution, which the repository computes by FFT (`Convection/Convection.py`, `Load_ground_truth`). Training points are sampled at random.
- Dependencies: torch, numpy, pandas, matplotlib, seaborn, tqdm, all from pip. No compile step.
- Gate result:
  - Authorship: pass.
  - Access: pass (proceedings PDF is open).
  - Artifact: pass for private use; no license, so nothing from it goes public.
  - Data: pass (analytic ground truth, no clinical or credentialed data, no participants).
  - Compute fit: pass at reduced scale, estimated and not yet timed. The convection HyperPINN is small (paper Appendix B.2: 5 layers of 16 for the PINN, 5 layers of 32 for the hypernetwork; 5 training values of beta). The repository configs run 15001 iterations on CUDA. A CPU run with fewer iterations should fit in about 15 minutes, but this is an estimate: a timing probe is the first execution step, and the iteration count gets cut if the probe is slow.
  - Scale: the target is the low-budget end of the convection panel. At 100 residual points per task, Table D.4 reports L2 error 1.107 for uniform sampling against 0.057 for DATS. A gap that large should still be visible after fewer iterations; whether it survives the cut is the main risk.
- Ethics: the PDE benchmark is synthetic. No human data, no participants, no clinical records.
- Substance: scientific value 22/30, centrality 22/25 (her group's meta-learning line; she is last author), headroom 16/20 (the paper reports no seed count, the code's task weight differs from equation 8, and the uniform baseline's disparity looks odd at a budget of 100), scale invariance 12/15, fit 8/10. Total 80.
- Why it won: it is the only one of the 4 that passes the gate. It also has the largest reported effect, at the cheapest setting, on a PDE whose exact solution costs nothing to compute.
