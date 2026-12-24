"""Triggered comparison, width eight. Share frozen writer outputs across readouts."""

import csv, sys
from writers import HERE, history, np, addresses, E
from core import Net, SEEDS
import torch


def evidence(seed, length, n):
    rows, q, y, _ = history(seed, length, n)
    K = addresses(8)
    G = np.linalg.pinv(K).T
    S = np.zeros((2 * n, 8, 16))
    for t, (k, v, x, z) in enumerate(rows.transpose(1, 2, 0)):
        a = np.flatnonzero(x == z)
        u = K[k[a]]
        r = np.einsum("nd,ndv->nv", u, S[a])
        top = np.partition(r, -2, axis=1)
        swap = (top[:, -1] - top[:, -2] >= 0.1) | (t < 16)
        u[swap] = G[k[a[swap]]]
        target = E[v[a]]
        delta = np.where(
            swap[:, None],
            target - (E[r.argmax(1)] if t >= 16 else 0.0),
            0.4 * (target - r),
        )
        S[a] += u[:, :, None] * delta[:, None, :]
    table = torch.tensor(K @ S, dtype=torch.float32)
    first = table[torch.arange(2 * n), q]
    second = ((first * 8).softmax(-1)[:, None, :] @ table).squeeze(1)
    return torch.cat((first, second)), torch.from_numpy(y)


def run():
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["seed", "method", "events", "correct"])
    tests = {l: evidence(241237, l, 512) for l in (32, 96, 384)}

    def score(z, y):
        return (z[:1024].argmax(1) == y[:1024]).view(-1, 2).all(1).sum().item()

    for l, (x, y) in tests.items():
        w.writerow([0, "direct", l, score(x, y)])
    for seed in SEEDS:
        batches = [evidence(1000000 + seed * 1000 + i, 32, 32) for i in range(600)]
        for kind in ("memory", "damp", "llg"):
            torch.manual_seed(seed)
            m = Net(96, kind)
            opt = torch.optim.AdamW(m.parameters(), lr=0.003)
            for x, y in batches:
                opt.zero_grad()
                out, s, d, _, _ = m.solve(x)
                loss = (
                    torch.nn.functional.cross_entropy(out, y)
                    + 0.1 * (m.advance(s, d) - s).square().mean()
                )
                loss.backward()
                torch.nn.utils.clip_grad_norm_(
                    m.parameters(), 1, error_if_nonfinite=True
                )
                opt.step()
            with torch.no_grad():
                for l, (x, y) in tests.items():
                    w.writerow([seed, m.kind, l, score(m.solve(x)[0], y)])
            sys.stdout.flush()


if __name__ == "__main__":
    torch.set_num_threads(1)
    run()
