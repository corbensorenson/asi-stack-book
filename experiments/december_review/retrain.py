"""Matched control in the existing training graph, without saving weights."""

import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "memory_transfer"))
import torch
from train import batch
from task import history, TEST
from core import Net, SEEDS


class Controlled(Net):
    def admission(self, e, gate=None):
        if self.mode == "fusion":
            return super().admission(e, gate)
        good = (e[..., 2] == e[..., 3]).float()
        return good * (
            self.scalar.sigmoid() if self.mode == "fit" else float(self.mode)
        )


def fit(w, mode, seed):
    torch.manual_seed(seed)
    m = Controlled(w, "fusion" if mode == "fusion" else "oracle")
    m.mode = mode
    opt = torch.optim.AdamW(m.parameters(), lr=0.003)
    for t in range(600):
        opt.zero_grad(set_to_none=True)
        m.objective(*batch(seed, t)).backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1, error_if_nonfinite=True)
        opt.step()
    m.eval()
    with torch.no_grad():
        data = dict(
            width=w,
            mode=mode,
            seed=seed,
            scalar=m.scalar.sigmoid().item() if mode == "fit" else None,
        )
        for name, s in [("original", TEST[96]), ("new", 241230)]:
            e, q, y = map(torch.from_numpy, history(s, 96, 512)[:3])
            pred = m.solve(m.evidence(e, q)[0])[0].argmax(1)
            data[name] = sum(
                int(v) << j
                for j, v in enumerate((pred == y)[:1024].view(-1, 2).all(1).tolist())
            )
            data[name] = f"{data[name]:0128x}"
        return data


if __name__ == "__main__":
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(1)
    for w in (96, 384):
        for mode in ["1", "fit", "0.4", "fusion"]:
            for seed in SEEDS:
                row = fit(w, mode, seed)
                print(json.dumps(row), flush=True)
