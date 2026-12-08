import json
import os
import subprocess
import sys

import numpy as np
import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))

import dats_pinn as d  # noqa: E402


def test_ground_truth_matches_travelling_wave():
    t, x, u = d.ground_truth(3.0)
    exact = np.sin(x[None, :] - 3.0 * t[:, None])
    assert np.max(np.abs(u - exact)) < 1e-10


def test_reallocate_follows_equation_11_with_floor():
    gen = torch.Generator().manual_seed(0)
    base = d.sample_residual(100, gen)
    points = {b: base for b in d.TRAIN_BETAS}
    d.reallocate(points, [0.5, 0.3, 0.1, 0.1, 0.0], 500, gen)
    assert [points[b][0].shape[0] for b in d.TRAIN_BETAS] == [250, 150, 50, 50, 10]
    assert torch.equal(points[1.0][0][:100], base[0])
    assert torch.equal(points[5.0][0], base[0][50:])


def test_dats_probs_sum_to_one():
    gen = torch.Generator().manual_seed(1)
    torch.manual_seed(1)
    model, problem = d.HyperPINN(), d.Problem(gen, n_ic=50, n_bc=50)
    pts = {b: d.sample_residual(20, gen) for b in d.TRAIN_BETAS}
    probs, w = d.dats_probs(model, problem, pts, d.sample_residual(20, gen), eta=10.0)
    assert len(probs) == 5 and abs(sum(probs) - 1) < 1e-6 and min(probs) > 0


@pytest.mark.parametrize("method", ["uniform", "uniform_refresh", "dats"])
def test_train_short_run_reports_every_task(method):
    r = d.train(method, seed=3, iters=3, period=2, n_val=20)
    assert set(r["train_l2"]) == {str(b) for b in d.TRAIN_BETAS}
    assert set(r["test_l2"]) == {str(b) for b in d.TEST_BETAS}
    assert r["disparity"] >= 0
    if method == "uniform":
        assert r["distinct_points_drawn"] == [100] * 5
    if method == "uniform_refresh":
        assert r["distinct_points_drawn"] == [200] * 5


def test_unknown_method_rejected():
    with pytest.raises(ValueError):
        d.train("self_pace", seed=0, iters=1)


def test_runner_refuses_overwrite(tmp_path):
    sys.path.insert(0, os.path.join(PKG, "scripts"))
    import run
    out = tmp_path / "o"
    out.mkdir()
    (out / "uniform-seed5.json").write_text(json.dumps({}))
    with pytest.raises(FileExistsError):
        run.run_cell("uniform", 5, 1, str(out))


def test_runner_rejects_eval_seeds_in_dev():
    proc = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run.py"), "dev", "--seeds", "0",
                           "--iters", "1", "--out", "results/should-not-exist"], capture_output=True, text=True)
    assert proc.returncode != 0 and "overlap" in proc.stderr
