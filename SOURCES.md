# Sources

All sources were accessed on 2026-12-02.

## Paper reproduced

- Toloubidokhti M, Ye Y, Missel R, Jiang X, Kumar N, Shrestha R, Wang L. "DATS: Difficulty-Aware Task Sampler for Meta-Learning Physics-Informed Neural Networks." ICLR 2024.
  - PDF: https://proceedings.iclr.cc/paper_files/paper/2024/file/56dcc5a7b91a63f81bbcf91ba8699c74-Paper-Conference.pdf
  - sha256: 00371f809edbc3467ed683f918fd8ec7762e11b160f1d283164dd968c14c9fb7
  - 21 pages.
  - OpenReview: https://openreview.net/forum?id=EvyYFSxdgB
  - License: no license stated on the PDF.
  - Used for: method, evaluation, reported numbers (Table D.4, Figure 3), limitations.

## Code

- https://github.com/maryamTolou/DATS_ICLR2024
  - Commit: af2b641b416e5899f40cc42493c8df0b9f9f1c61 (shallow clone).
  - License: none (no LICENSE file in the repository root). Kept in private/ for reading and local runs only. Public code in this package will be a fresh implementation of the published equations, not a copy.
  - Used for: the convection HyperPINN code path (PDE residual, analytic ground truth, task sampler, configs).

## Data

- None downloaded. The convection equation's ground truth is computed in closed form (FFT solution of u_t + beta u_x = 0 with u(x, 0) = sin(x), periodic boundary), following the formulation in the paper and code above.

## Papers screened but not chosen

- Vadhavkar S, Bajracharya P, Zaman MS, Padmanabhan P, Wang L. "Gradient-based active learning for intelligent discovery of colloidal phase diagrams." Mol. Syst. Des. Eng. 11(6):552-565, 2026.
  - DOI: https://doi.org/10.1039/d5me00233h
  - Public review page used only to confirm that no public code or data exists: https://www.nabu.science/paper/10.1039%2Fd5me00233h
- Missel R, Wang L. "Continual Slow-and-Fast Adaptation of Latent Neural Dynamics (CoSFan)." ICLR 2025.
  - Paper: https://openreview.net/forum?id=Dl3MsjaIdp
  - Code: https://github.com/qu-gg/CoSFan at commit fe4d256085a5ab07d5fb083723f322f2631ad27a. No license.
- Jiang X, Missel R, Li Z, Wang L. "Sequential Latent Variable Models for Few-Shot High-Dimensional Time-Series Forecasting." ICLR 2023.
  - Paper: https://openreview.net/forum?id=7C9aRX2nBf2
  - Code: https://github.com/john-x-jiang/meta_ssm at commit e8fdd5ff9da2927220748766eb18cb472e81279c. No license.

## Professor and lab pages

- https://www.rit.edu/directory/lxwast-linwei-wang (title, department, email)
- https://www.rit.edu/cblwang/ and https://www.rit.edu/cblwang/directory (lab, openings)
- https://www.rit.edu/cblwang/publications (candidate list)
