"""Run from this directory. CPU only. No saved checkpoints."""

import argparse
import hashlib
import json
import platform
import shutil
import time
from pathlib import Path

import torch
from torch.nn import functional as F
from models import ARMS, SEEDS, Model
from panels import VALUE, batches
from corpus import ROOT, HASH

STEPS = 480


def sources():
    return {
        name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
        for name in (
            "protocol.md",
            "models.py",
            "corpus.py",
            "panels.py",
            "study.py",
            "evaluate.py",
        )
    }


def train(arm, seed, steps):
    torch.manual_seed(seed)
    model = Model(arm)
    opt = torch.optim.AdamW(model.parameters(), lr=0.003, weight_decay=0.01)
    trace = {}
    digest = hashlib.sha256()
    it = batches(seed)
    start = time.perf_counter()
    for i in range(1, steps + 1):
        x, y, z = next(it)
        for tensor in (x, y, z):
            digest.update(tensor.numpy().tobytes())
        opt.zero_grad(set_to_none=True)
        logits = model(x)
        losses = [F.cross_entropy(logits[:8, :, :256].flatten(0, 1), y.flatten())]
        choices = logits[8:, -1, VALUE : VALUE + 5]
        losses.extend(
            F.cross_entropy(choices[s], z[s] - VALUE)
            for s in [slice(16), slice(16, None)]
        )
        loss = sum(losses) / 3
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1, error_if_nonfinite=True)
        opt.step()
        if i == 1 or i % 80 == 0:
            trace[i] = [round(float(a.detach()), 6) for a in losses]
    seconds = time.perf_counter() - start
    return model.eval(), dict(
        train_hash=digest.hexdigest(),
        loss=trace,
        train_s=round(seconds, 3),
        parameters=sum(p.numel() for p in model.parameters()),
        weights=hashlib.sha256(
            b"".join(p.detach().numpy().tobytes() for p in model.parameters())
        ).hexdigest(),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("seed", type=int, choices=SEEDS)
    parser.add_argument("arms", nargs="*")
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--dest", choices=["runs", "repeat"], default="runs")
    args = parser.parse_args()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    path = ROOT / args.dest
    path.mkdir(parents=True, exist_ok=True)
    for arm in args.arms or ARMS:
        assert arm in ARMS
        if (
            shutil.disk_usage(ROOT).free < 15 * 2**30
            or sum(f.stat().st_size for f in ROOT.rglob("*") if f.is_file())
            > 120 * 2**20
        ):
            raise RuntimeError("Storage guard")
        out = path / f"{arm}-{args.seed}.json"
        if not args.smoke:
            from evaluate import evaluate

            code = sources()
            if out.exists():
                if json.loads(out.read_text())["code"] != code:
                    raise RuntimeError("Existing run with different code")
                continue
        model, row = train(arm, args.seed, 8 if args.smoke else STEPS)
        print(arm, args.seed, row["train_s"], row["loss"][1], flush=True)
        if args.smoke:
            continue
        row.update(
            arm=arm,
            seed=args.seed,
            code=code,
            corpus=HASH,
            torch=torch.__version__,
            python=platform.python_version(),
            machine=platform.machine(),
            scores=evaluate(model),
        )
        assert code == sources()
        tmp = out.with_suffix(".tmp")
        tmp.write_text(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
        tmp.replace(out)
        print("Recorded", out.name, flush=True)


if __name__ == "__main__":
    main()
