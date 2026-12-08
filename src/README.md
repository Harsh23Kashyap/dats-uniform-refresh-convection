# src

`dats_pinn.py` is a fresh implementation of the convection HyperPINN with three task samplers: fixed uniform, DATS-rp and uniform with refresh every 200 iterations. It follows the DATS paper (ICLR 2024, equations 3, 8, 9 and 11). The task weight uses the form in the authors' released code, which differs from equation 8 (see READ_COVERAGE.json). No upstream code is copied.

This file is sealed (results/freeze.json). Do not edit it; `python3 -m prt check-seal .` must print PASS.
