"""Small causal comparisons. Row vectors use S[key, value]."""

import math
import torch
from torch import nn
from torch.nn import functional as F

ARMS = (
    "gpt",
    "window",
    "loop",
    "sphere",
    "delta",
    "relax",
    "spin",
    "integrated",
    "vector",
    "select",
    "local",
    "add",
)
SEEDS = (17, 41, 73)
D, H, V = 64, 4, 288
GEOM = ("relax", "spin", "integrated", "select", "local")
REFINE = GEOM + ("vector",)


def stream(q, k, v, g, b, erase=True):
    s = q.new_zeros(*k.shape[:-2], k.size(-1), v.size(-1))
    ys = []
    for i in range(q.shape[-2]):
        key = k[..., i : i + 1, :]
        s = s * g[..., i : i + 1, :]
        value = v[..., i : i + 1, :]
        if erase:
            value = value - key @ s
        s = s + key.transpose(-1, -2) @ (b[..., i : i + 1, :] * value)
        ys.append(q[..., i : i + 1, :] @ s)
    return torch.cat(ys, -2)


def parallel(q, k, v, g, b, erase=True):
    # Each residual removes contributions of earlier writes after decay.
    # A whole-block solve is convenient here. It uses quadratic workspace.
    p = g.log().cumsum(-2)
    decay = (p - p.transpose(-1, -2)).tril().exp().tril()
    writes = b * v
    if erase:
        lower = (b * decay * (k @ k.transpose(-1, -2))).tril(-1)
        writes = torch.linalg.solve_triangular(
            lower, writes, upper=False, unitriangular=True
        )
    return (decay * (q @ k.transpose(-1, -2))) @ writes


def rotor(q, h, precess):
    # Unit quaternions. v is the imaginary part of h * conjugate(q).
    w, x = q[..., :1], q[..., 1:]
    a, y = h[..., :1], h[..., 1:]
    v = w * y - a * x + torch.linalg.cross(x, y)
    if precess:
        i, j, k = v.unbind(-1)
        v = v + 0.5 * torch.stack((-j, i, torch.zeros_like(k)), -1)
    # Retract tangent step (0,v)*q onto S^3.
    tangent = torch.cat(
        (-(v * x).sum(-1, keepdim=True), w * v + torch.linalg.cross(v, x)), -1
    )
    return F.normalize(q + 0.45 * tangent, dim=-1)


def rope(x):
    p = torch.arange(x.size(-2), device=x.device)[:, None] * 10000.0 ** (
        -torch.arange(0, x.size(-1), 2, device=x.device) / x.size(-1)
    )
    a, b = x.chunk(2, -1)
    return torch.cat((a * p.cos() - b * p.sin(), a * p.sin() + b * p.cos()), -1)


def attention(q, k, v, window):
    if not window:
        return F.scaled_dot_product_attention(q, k, v, is_causal=True)
    t = q.size(-2)
    mask = torch.ones(t, t, device=q.device, dtype=torch.bool).tril().triu(-7)
    return F.scaled_dot_product_attention(q, k, v, attn_mask=mask)


class Block(nn.Module):
    def __init__(self, arm):
        super().__init__()
        self.arm = arm
        self.norm = nn.LayerNorm(D)
        self.project = nn.Linear(D, 3 * D)
        self.out = nn.Linear(D, D)
        self.ff = nn.Sequential(
            nn.LayerNorm(D), nn.Linear(D, D * 2), nn.GELU(), nn.Linear(D * 2, D)
        )
        self.recurrent = arm not in ARMS[:4]
        if self.recurrent:
            self.gates = nn.Linear(D, 2 * H)
        self.streaming = False

    def forward(self, x):
        n, t, _ = x.shape
        z = self.norm(x)
        q, k, v = (
            self.project(z).view(n, t, 3, H, D // H).permute(2, 0, 3, 1, 4).unbind()
        )
        if self.recurrent:
            g, b = self.gates(z).view(n, t, 2, H, 1).permute(2, 0, 3, 1, 4).unbind()
            g = (g + 4).sigmoid()
            b = b.sigmoid()
            if self.arm in ("select", "integrated"):
                # Cheap background writes. Fixed inference threshold, straight-through training.
                active = (b >= 0.5).to(b.dtype)
                if self.training:
                    active = active + (b - b.detach())
                b = b * (0.05 + 0.95 * active)
            update = stream if self.streaming else parallel
            y = update(
                F.normalize(q, dim=-1),
                F.normalize(k, dim=-1),
                v,
                g,
                b,
                self.arm != "add",
            )
            if self.arm in ("local", "integrated"):
                y = (y + attention(rope(q), rope(k), v, True)) / math.sqrt(2)
        else:
            if self.arm == "sphere":
                q, k = [F.normalize(a, dim=-1) * math.sqrt(D // H) for a in (q, k)]
            y = attention(rope(q), rope(k), v, self.arm == "window")
        x = x + self.out(y.transpose(1, 2).reshape(n, t, D))
        if self.arm == "sphere":
            x = F.normalize(x, dim=-1) * math.sqrt(D)
        x = x + self.ff(x)
        return F.normalize(x, dim=-1) * math.sqrt(D) if self.arm == "sphere" else x


class Model(nn.Module):
    def __init__(self, arm):
        super().__init__()
        assert arm in ARMS
        self.arm = arm
        self.embed = nn.Embedding(V, D)
        self.prev = nn.Linear(D, D, bias=False)
        first = Block(arm)
        self.blocks = nn.ModuleList([first, first if arm == "loop" else Block(arm)])
        self.norm = nn.LayerNorm(D)
        self.read = nn.Linear(D, V)
        if arm in REFINE:
            self.field = nn.Linear(D, D)

    def forward(self, ids, ticks=3, kick=False, probe=False, return_hidden=False):
        x = self.embed(ids)
        x = x + F.pad(self.prev(x[:, :-1]), (0, 0, 1, 0))
        if self.arm == "sphere":
            x = F.normalize(x, dim=-1) * math.sqrt(D)
        for block in self.blocks:
            x = block(x)
        z = self.norm(x)
        if self.arm in REFINE:
            q = z.unflatten(-1, (-1, 4))
            h = self.field(z).unflatten(-1, (-1, 4))
            if self.arm in GEOM:
                q, h = F.normalize(q, dim=-1), F.normalize(h, dim=-1)
            if kick:
                q = q + 0.1 * q.roll(1, -1)
                if self.arm in GEOM:
                    q = F.normalize(q, dim=-1)
            init = q
            for _ in range(ticks):
                prev = q
                q = (
                    q + 0.45 * (h - q)
                    if self.arm == "vector"
                    else rotor(q, h, self.arm != "relax")
                )
            z = q.flatten(-2) * (2 if self.arm in GEOM else 1)
            if probe:
                return (
                    self.read(z[:, -1]),
                    (prev[:, -1] - q[:, -1]).square().mean((-1, -2)),
                    init[:, -1],
                    q[:, -1],
                )
        if return_hidden:
            return z
        return self.read(z)
