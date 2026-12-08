"""Fresh implementation of a convection HyperPINN trained with uniform task sampling or DATS-rp.

Written from the DATS paper (ICLR 2024, equations 3, 8, 9 and 11). The weight w_i follows the
authors' released form (sqrt(L_tr,i * L_val,j) * cosine(g_tr,i, g_val,j), summed over j), which
differs from equation 8; see READ_COVERAGE.json open questions.
"""
import math
import time

import numpy as np
import torch
import torch.nn as nn

TRAIN_BETAS = (1.0, 3.0, 5.0, 7.0, 9.0)
TEST_BETAS = (2.0, 4.0, 6.0)
TWO_PI = 2 * math.pi


def ground_truth(beta, nx=256, nt=100):
    """FFT solution of u_t + beta u_x = 0, u(x, 0) = sin(x), periodic on [0, 2 pi)."""
    x = np.arange(nx) * (TWO_PI / nx)
    t = np.linspace(0, 1, nt).reshape(-1, 1)
    k = np.concatenate((np.arange(0, nx // 2 + 1), np.arange(-nx // 2 + 1, 0)))
    uhat0 = np.fft.fft(np.sin(x))
    u = np.real(np.fft.ifft(uhat0 * np.exp(-1j * beta * k * t)))
    return t.ravel(), x, u


class HyperPINN(nn.Module):
    """Hypernetwork beta -> weights of a tanh PINN with `layers` linear layers of width `width`."""

    def __init__(self, layers=5, width=16):
        super().__init__()
        shapes = [(width, 2)] + [(width, width)] * (layers - 2) + [(1, width)]
        self.shapes = shapes
        n_out = sum(o * i + o for o, i in shapes)
        self.hyper = nn.Sequential(
            nn.Linear(1, 32), nn.ReLU(), nn.Linear(32, 32), nn.ReLU(),
            nn.Linear(32, 32), nn.ReLU(), nn.Linear(32, 16), nn.ReLU(), nn.Linear(16, n_out),
        )

    def weights(self, beta):
        flat = self.hyper(torch.tensor([float(beta)]))
        out, k = [], 0
        for o, i in self.shapes:
            w = flat[k:k + o * i].view(o, i); k += o * i
            b = flat[k:k + o]; k += o
            out.append((w, b))
        return out

    @staticmethod
    def u(params, t, x):
        h = torch.cat([t * 2 - 1, (x - math.pi) / math.pi], dim=1)
        for w, b in params[:-1]:
            h = torch.tanh(h @ w.T + b)
        w, b = params[-1]
        return h @ w.T + b


def sample_residual(n, gen):
    t = torch.rand(n, 1, generator=gen)
    x = torch.rand(n, 1, generator=gen) * TWO_PI
    return t, x


class Problem:
    def __init__(self, gen, n_ic=5000, n_bc=5000, f_scale=0.005):
        self.f_scale = f_scale
        self.x_ic = torch.rand(n_ic, 1, generator=gen) * TWO_PI
        self.t_ic = torch.zeros_like(self.x_ic)
        self.u_ic = torch.sin(self.x_ic)
        self.t_bc = torch.rand(n_bc, 1, generator=gen)

    def loss(self, model, beta, t_f, x_f):
        params = model.weights(beta)
        t = t_f.clone().requires_grad_(True)
        x = x_f.clone().requires_grad_(True)
        u = model.u(params, t, x)
        u_t, u_x = torch.autograd.grad(u, (t, x), torch.ones_like(u), create_graph=True)
        loss_f = torch.mean((u_t + beta * u_x) ** 2)
        loss_u = torch.mean((model.u(params, self.t_ic, self.x_ic) - self.u_ic) ** 2)
        loss_b = torch.mean((model.u(params, self.t_bc, torch.full_like(self.t_bc, TWO_PI))
                             - model.u(params, self.t_bc, torch.zeros_like(self.t_bc))) ** 2)
        return loss_u + loss_b + self.f_scale * loss_f


def rel_l2(model, beta):
    t, x, u_gt = ground_truth(beta)
    tt, xx = np.meshgrid(t, x, indexing="ij")
    with torch.no_grad():
        pred = model.u(model.weights(beta), torch.tensor(tt.reshape(-1, 1), dtype=torch.float32),
                       torch.tensor(xx.reshape(-1, 1), dtype=torch.float32)).numpy().reshape(u_gt.shape)
    return float(np.linalg.norm(u_gt - pred) / np.linalg.norm(u_gt))


def flat_grad(loss, model):
    g = torch.autograd.grad(loss, list(model.parameters()), retain_graph=False)
    return torch.cat([x.reshape(-1) for x in g])


def dats_probs(model, problem, points, val_points, eta):
    """Task probabilities with a uniform prior: p_i proportional to exp(eta * w_i)."""
    g_tr, l_tr, g_val, l_val = [], [], [], []
    for beta in TRAIN_BETAS:
        lt = problem.loss(model, beta, *points[beta])
        g_tr.append(flat_grad(lt, model)); l_tr.append(lt.detach())
        lv = problem.loss(model, beta, *val_points)
        g_val.append(flat_grad(lv, model)); l_val.append(lv.detach())
    w = torch.stack([
        sum(torch.sqrt(l_tr[i] * l_val[j]) * torch.nn.functional.cosine_similarity(g_tr[i], g_val[j], dim=0)
            for j in range(len(TRAIN_BETAS)))
        for i in range(len(TRAIN_BETAS))])
    p = torch.exp(eta * (w - w.max()))
    return (p / p.sum()).tolist(), w.tolist()


def reallocate(points, probs, total, gen, floor=10):
    """Equation 11: task i keeps p_i * total residual points. Growth draws fresh points; shrinkage drops the oldest."""
    for beta, p in zip(TRAIN_BETAS, probs):
        t, x = points[beta]
        want = max(floor, int(p * total))
        if want > t.shape[0]:
            tn, xn = sample_residual(want - t.shape[0], gen)
            points[beta] = (torch.cat([t, tn]), torch.cat([x, xn]))
        elif want < t.shape[0]:
            points[beta] = (t[t.shape[0] - want:], x[x.shape[0] - want:])


def train(method, seed, iters, budget=100, period=200, eta=10.0, n_val=2000, lr=1e-3, warmup=300,
          log_every=0, progress=None):
    """method: 'uniform' (one fixed point set), 'uniform_refresh' (point set redrawn every `period`
    iterations) or 'dats' (DATS-rp, uniform-KL)."""
    if method not in ("uniform", "uniform_refresh", "dats"):
        raise ValueError(method)
    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    model = HyperPINN()
    problem = Problem(gen)
    shared = sample_residual(budget, gen)
    points = {b: shared for b in TRAIN_BETAS}
    drawn = {b: budget for b in TRAIN_BETAS}
    val_points = sample_residual(n_val, gen)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda k: min(1.0, (k + 1) / warmup))
    probs = [1 / len(TRAIN_BETAS)] * len(TRAIN_BETAS)
    history = []
    started = time.time()
    for it in range(iters):
        if method == "dats" and it % period == 0:
            probs, w = dats_probs(model, problem, points, val_points, eta)
            before = {b: points[b][0].shape[0] for b in TRAIN_BETAS}
            reallocate(points, probs, budget * len(TRAIN_BETAS), gen)
            for b in TRAIN_BETAS:
                drawn[b] += max(0, points[b][0].shape[0] - before[b])
            history.append({"iter": it, "probs": probs, "w": w,
                            "points": [int(points[b][0].shape[0]) for b in TRAIN_BETAS]})
        if method == "uniform_refresh" and it % period == 0 and it > 0:
            shared = sample_residual(budget, gen)
            points = {b: shared for b in TRAIN_BETAS}
            drawn = {b: drawn[b] + budget for b in TRAIN_BETAS}
        opt.zero_grad()
        total = sum(problem.loss(model, b, *points[b]) for b in TRAIN_BETAS)
        total.backward()
        opt.step(); sched.step()
        if progress and log_every and (it % log_every == 0 or it == iters - 1):
            progress({"method": method, "seed": seed, "iter": it, "train_loss": float(total.detach()),
                      "seconds": round(time.time() - started, 2)})
    train_l2 = {b: rel_l2(model, b) for b in TRAIN_BETAS}
    test_l2 = {b: rel_l2(model, b) for b in TEST_BETAS}
    vals = list(train_l2.values())
    return {
        "method": method, "seed": seed, "iters": iters, "budget_per_task": budget,
        "train_l2": {str(k): v for k, v in train_l2.items()},
        "test_l2": {str(k): v for k, v in test_l2.items()},
        "mean_l2": float(np.mean(vals)), "disparity": float(max(vals) - min(vals)),
        "mean_test_l2": float(np.mean(list(test_l2.values()))),
        "final_points": [int(points[b][0].shape[0]) for b in TRAIN_BETAS],
        "distinct_points_drawn": [int(drawn[b]) for b in TRAIN_BETAS],
        "sampler_history": history, "seconds": round(time.time() - started, 2),
    }
