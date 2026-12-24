import hashlib
import json
from pathlib import Path
import shutil
import time
import sys
import torch
import numpy as np
from torch.utils.flop_counter import FlopCounterMode
from torch.utils._python_dispatch import TorchDispatchMode
from core import Net, ARMS, SEEDS
from task import history

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/memory_transfer"


def guard():
    ROOT.mkdir(parents=True, exist_ok=True)
    if (
        shutil.disk_usage(ROOT).free < 15 * 2**30
        or sum(p.stat().st_size for p in ROOT.rglob("*") if p.is_file()) > 120 * 2**20
    ):
        raise RuntimeError("Storage guard")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def identity():
    return {
        p: sha((HERE / p).read_bytes())
        for p in ["core.py", "task.py", "train.py", "protocol.md"]
    }


def batch(seed, i):
    return [torch.from_numpy(x) for x in history(1000000 + seed * 1000 + i, 32, 32)[:3]]


class Shapes(TorchDispatchMode):
    def __init__(self):
        self.digest = hashlib.sha256()

    def __torch_dispatch__(self, func, types, args=(), kwargs=None):
        self.digest.update(
            str(
                (str(func), [tuple(a.shape) for a in args if torch.is_tensor(a)])
            ).encode()
        )
        return func(*args, **(kwargs or {}))


def profile(model):
    h = Shapes()
    inputs = batch(17, 0)
    with FlopCounterMode(display=False) as cnt, h:
        model.objective(*inputs).backward()
    model.zero_grad(set_to_none=True)
    return h.digest.hexdigest(), cnt.get_total_flops()


def fit(w, arm, seed, steps=600):
    torch.manual_seed(seed)
    model = Net(w, arm)
    opt = torch.optim.AdamW(model.parameters(), lr=0.003)
    signature, flops = profile(model)
    digest = hashlib.sha256()
    trace = {}
    start = time.perf_counter()
    for i in range(steps):
        inputs = batch(seed, i)
        for x in inputs:
            digest.update(x.numpy().tobytes())
        opt.zero_grad(set_to_none=True)
        loss = model.objective(*inputs)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1, error_if_nonfinite=True)
        opt.step()
        if i == 0 or (i + 1) % 100 == 0:
            trace[str(i + 1)] = round(loss.item(), 6)
    elapsed = round(time.perf_counter() - start, 4)
    weights = sha(b"".join(v.detach().numpy().tobytes() for v in model.parameters()))
    return model.eval(), dict(
        width=w,
        arm=arm,
        seed=seed,
        seconds=elapsed,
        loss=trace,
        weights=weights,
        params=sum(p.numel() for p in model.parameters()),
        batch_hash=digest.hexdigest(),
        profile_flops=flops,
        ops=signature,
        source=identity(),
        torch=str(torch.__version__),
        numpy=np.__version__,
    )


def stem(w, arm, seed):
    return ROOT / f"{w}-{arm}-{seed}"


def load(w, arm, seed):
    p = stem(w, arm, seed)
    meta = json.loads(p.with_suffix(".json").read_text())
    model = Net(w, arm)
    model.load_state_dict(
        torch.load(p.with_suffix(".pt"), weights_only=True, map_location="cpu")
    )
    if meta["source"] != identity() or meta["weights"] != sha(
        b"".join(v.detach().numpy().tobytes() for v in model.parameters())
    ):
        raise ValueError("model provenance")
    return model.eval(), meta


def setup():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)


if __name__ == "__main__":
    setup()
    for w in ARMS:
        for seed in map(int, sys.argv[1:]):
            assert seed in SEEDS
            for arm in ARMS[w]:
                guard()
                path = stem(w, arm, seed)
                if path.with_suffix(".json").exists():
                    load(w, arm, seed)
                    continue
                model, meta = fit(w, arm, seed)
                torch.save(model.state_dict(), path.with_suffix(".pt"))
                path.with_suffix(".json").write_text(json.dumps(meta, allow_nan=False))
                print(
                    w,
                    arm,
                    seed,
                    meta["seconds"],
                    meta["profile_flops"],
                    meta["ops"][:10],
                    flush=True,
                )
