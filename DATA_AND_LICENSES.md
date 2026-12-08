# Data and licenses

## Data

- No dataset was downloaded. Ground truth for the convection equation u_t + beta u_x = 0 with u(x, 0) = sin(x) and a periodic boundary is computed in closed form by FFT inside src/dats_pinn.py.
- Training betas 1, 3, 5, 7, 9; test betas 2, 4, 6. Results in results/ are outputs of local runs and carry the MIT license of this package.

## Paper

- Toloubidokhti et al., "DATS: Difficulty-Aware Task Sampler for Meta-Learning Physics-Informed Neural Networks", ICLR 2024. PDF: https://proceedings.iclr.cc/paper_files/paper/2024/file/56dcc5a7b91a63f81bbcf91ba8699c74-Paper-Conference.pdf (sha256 00371f809edbc3467ed683f918fd8ec7762e11b160f1d283164dd968c14c9fb7). No license is stated on the PDF, so the PDF is not included in public files. The site and README cite its reported numbers (Table D.4) with attribution.

## Upstream code

- https://github.com/maryamTolou/DATS_ICLR2024 at af2b641b416e5899f40cc42493c8df0b9f9f1c61 has no license file. It was read for the method only and is not included. src/dats_pinn.py is a separate implementation written from the paper's equations.

## Our code

- Everything in src/, scripts/, tests/, validate/, rerun/, website/ (excluding node_modules/) and environment/ is MIT licensed (see LICENSE).

## Dependencies (installed, not shipped in the package)

| Package | Version | License |
|---|---|---|
| torch | 2.5.1 | BSD 3-Clause |
| numpy | 2.1.3 | BSD 3-Clause |
| pytest | 8.3.4 | MIT |
| vite | ^7.2.0 (npm) | MIT |
| typescript | ^5.9.0 (npm) | Apache 2.0 |

Exact Python pins are in environment/uv.lock; npm pins are in website/package-lock.json.
