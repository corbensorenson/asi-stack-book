"""Same training graph and dimensions within each scale. One stream per row."""

import math
import torch
from torch import nn
from torch.nn import functional as F

SEEDS = (19, 47, 83, 109, 137)
SMALL = (
    "memory",
    "local",
    "mean",
    "fusion",
    "scalar",
    "all",
    "oracle",
    "damp",
    "llg",
    "free",
    "precess",
)
LARGE = (
    "memory",
    "local",
    "mean",
    "fusion",
    "all",
    "scalar",
    "oracle",
    "damp",
    "llg",
    "free",
)
ARMS = {96: SMALL, 384: LARGE}
DT = 0.5


def unit(x):
    return F.normalize(x.unflatten(-1, (-1, 3)), dim=-1).flatten(-2)


def derivative(m, h, alpha=1.0):
    cross = torch.linalg.cross(m, h)
    return -(cross + alpha * torch.linalg.cross(m, cross)) / (1 + alpha * alpha)


def combined(options, mode):
    return sum(v * float(k == mode) for k, v in options.items())


def tick(m, h, kind):
    u = m.unflatten(-1, (-1, 3))
    z = h.unflatten(-1, (-1, 3))
    llg = derivative(u, z)
    pre = derivative(u, z, 0.0)
    damping = -0.5 * torch.linalg.cross(u, torch.linalg.cross(u, z))
    return combined(
        dict(
            vector=m + 0.25 * (h - m),
            damp=unit(m + DT * damping.flatten(-2)),
            llg=unit(m + DT * llg.flatten(-2)),
            precess=unit(m + DT * pre.flatten(-2)),
        ),
        kind,
    )


def addresses():
    # Two orthonormal bases of R^8 with nonzero cross-group interference.
    h = torch.ones(1, 1)
    for _ in range(3):
        h = torch.cat((torch.cat((h, h), 1), torch.cat((h, -h), 1)), 0)
    return torch.cat((torch.eye(8), h / math.sqrt(8)))


class Net(nn.Module):
    def __init__(self, width, arm):
        super().__init__()
        self.arm = arm
        self.branch = arm if arm in ("memory", "local", "mean") else "fusion"
        self.gate = arm if arm in ("scalar", "oracle", "all") else "learn"
        self.kind = (
            "llg"
            if arm == "free"
            else arm
            if arm in ("damp", "llg", "precess")
            else "vector"
        )
        self.register_buffer("keys", addresses())
        self.register_buffer("eye", torch.eye(16))
        self.logits = nn.Parameter(torch.zeros(4))
        self.scalar = nn.Parameter(torch.zeros(1))
        self.mix = nn.Sequential(nn.Linear(4, 12), nn.Tanh(), nn.Linear(12, 1))
        self.start = nn.Linear(16, width)
        self.drive = nn.Linear(16, width)
        self.feedback = nn.Linear(width, width, bias=False)
        self.read = nn.Linear(width, 16)

    def admission(self, e, gate=None):
        i = e[..., 2] * 2 + e[..., 3]
        return combined(
            dict(
                scalar=self.scalar.sigmoid().expand_as(i),
                learn=self.logits.sigmoid()[i],
                oracle=(e[..., 2] == e[..., 3]).float(),
                all=torch.ones_like(i, dtype=torch.float32),
            ),
            gate or self.gate,
        )

    def incremental(self, e, gate=None):
        """One history step. State is the matrix and a rolling window of eight events."""
        s = self.keys.new_zeros(len(e), 8, 16)
        window = []
        for row in e.unbind(1):
            k = self.keys[row[:, 0]][:, None]
            v = self.eye[row[:, 1]][:, None]
            s = s + k.transpose(1, 2) @ (
                (v - k @ s) * self.admission(row, gate)[:, None, None]
            )
            window = (window + [row])[-8:]
        return self.keys @ s, torch.stack(window, 1)

    def matrix(self, e, gate=None):
        k = self.keys[e[:, :, 0]]
        v = self.eye[e[:, :, 1]]
        b = self.admission(e, gate).unsqueeze(-1)
        coeff = (b * (k @ k.transpose(1, 2))).tril(-1)
        w = torch.linalg.solve_triangular(coeff, b * v, upper=False, unitriangular=True)
        return self.keys @ (k.transpose(1, 2) @ w)

    def fuse(self, mem, window, branch=None, gate=None):
        b = self.admission(window, gate)
        same = self.eye[window[:, :, 0]].transpose(1, 2)
        age = torch.arange(1 - window.size(1), 1, dtype=mem.dtype)
        # Exact local softmax over eight events plus a zero-value abstention.
        scores = 12 * same - 7 + 0.45 * age + torch.log(b[:, None, :] + 1e-6)
        prob = F.pad(scores, (0, 1)).softmax(-1)[..., :-1]
        local = prob @ self.eye[window[:, :, 1]]
        features = torch.stack(
            (local.amax(-1), mem.amax(-1), prob.sum(-1), (local * mem).sum(-1)), -1
        )
        w = self.mix(features).sigmoid()
        return combined(
            dict(
                memory=mem,
                local=local,
                mean=(mem + local) * 0.5,
                fusion=w * local + (1 - w) * mem,
            ),
            branch or self.branch,
        ), w

    def evidence(self, e, q, branch=None, gate=None, stream=False):
        mem, win = (
            self.incremental(e, gate) if stream else (self.matrix(e, gate), e[:, -8:])
        )
        table, weights = self.fuse(mem, win, branch, gate)
        i = torch.arange(len(q))
        first = table[i, q]
        second = ((first * 8).softmax(-1)[:, None, :] @ table).squeeze(1)
        return torch.cat((first, second)), weights[i, q, 0]

    def advance(self, m, drive):
        return tick(m, (drive + self.feedback(m)).tanh(), self.kind)

    def solve(self, x, n=3, kick=False):
        drive = self.drive(x)
        m = unit(self.start(x))
        if kick:
            m = unit(m + 0.1 * m.roll(1, -1))
        init = m
        for _ in range(n):
            prev = m
            m = self.advance(m, drive)
        return self.read(m), m, drive, (m - prev).square().mean(1), init

    def objective(self, e, q, y):
        x, _ = self.evidence(e, q)
        out, m, d, _, _ = self.solve(x)
        residual = (self.advance(m, d) - m).square().mean()
        return F.cross_entropy(out, y) + float(self.arm != "free") * 0.1 * residual
