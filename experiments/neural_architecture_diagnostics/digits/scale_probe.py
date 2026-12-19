"""Post hoc teaching control. Fit and compare only within the original training split."""
import hashlib
import json
import platform
from pathlib import Path
from statistics import mean

import sklearn
import torch
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from torch import nn
from torch.nn import functional as F

from replay import Classifier, fit


HERE = Path(__file__).resolve().parent


def first_batch_norms(student, adapter, x, labels, signal, batch):
    """Unweighted losses, same student trunk and first batch, before any update."""
    scores, hidden = student(x[batch])
    parameters = tuple(student.features.parameters())

    def norm(loss):
        grads = torch.autograd.grad(loss, parameters, retain_graph=True)
        return float(torch.cat([g.flatten() for g in grads]).norm())

    hard = norm(F.cross_entropy(scores, labels[batch]))
    auxiliary = norm(F.mse_loss(adapter(hidden), signal[batch]))
    return dict(labels=hard, hidden=auxiliary, ratio=auxiliary / hard)


def probe():
    torch.set_num_threads(1)
    protocol = json.loads((HERE / "protocol.json").read_bytes())
    spec = protocol["training"]
    data = load_digits()
    original, _ = train_test_split(range(len(data.target)), train_size=.70,
                                    random_state=protocol["split_seed"], stratify=data.target)
    train, compare = train_test_split(original, test_size=.20, random_state=411,
                                      stratify=data.target[original])
    if (len(train) != 1005 or len(compare) != 252 or set(train).intersection(compare)
            or set(train).union(compare) != set(original)):
        raise ValueError("Unexpected inner split")
    x = torch.tensor(data.data[train], dtype=torch.float32) / 16
    y = torch.tensor(data.target[train])
    xp = torch.tensor(data.data[compare], dtype=torch.float32) / 16
    yp = torch.tensor(data.target[compare])
    inputs = {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
              for name in ("protocol.json", "replay.py", "scale_probe.py")}
    inputs["indices"] = hashlib.sha256(json.dumps([train, compare]).encode()).hexdigest()
    inputs["inner_tensors"] = hashlib.sha256(b"".join(
        v.numpy().tobytes() for v in (x, y, xp, yp))).hexdigest()
    runs = []
    for seed in protocol["seeds"]:
        rng = torch.Generator().manual_seed(seed)
        batches = [b for _ in range(spec["epochs"])
                   for b in torch.randperm(len(train), generator=rng).split(spec["batch"])]
        torch.manual_seed(seed)
        guide = Classifier(True)
        with torch.no_grad():
            random = guide(x)[1].clone()
        fit(guide, torch.optim.Adam(guide.parameters(), lr=spec["learning_rate"]), batches, x, y, spec)
        with torch.no_grad():
            trained = guide(x)[1].clone()
        factor = trained.square().mean().sqrt() / random.square().mean().sqrt()
        row = dict(seed=seed, factor=float(factor), correct={}, gradient_norms={}, target_rms={})
        signals = {"labels": None, "trained_high": trained, "trained_low": trained / factor,
                   "random_low": random, "random_high": random * factor}
        for arm, signal in signals.items():
            torch.manual_seed(seed + 1000)
            student = Classifier(False)
            params = list(student.parameters())
            kwargs = {}
            if signal is not None:
                adapter = nn.Linear(16, 32)
                params.extend(adapter.parameters())
                kwargs = dict(teacher=(None, signal), arm="hidden", adapter=adapter)
                row["target_rms"][arm] = float(signal.square().mean().sqrt())
                row["gradient_norms"][arm] = first_batch_norms(student, adapter, x, y, signal, batches[0])
            fit(student, torch.optim.Adam(params, lr=spec["learning_rate"]), batches, x, y, spec, **kwargs)
            with torch.no_grad():
                row["correct"][arm] = int((student(xp)[0].argmax(1) == yp).sum())
        runs.append(row)
    return dict(scope="Exploratory inner split only. Shared images across seeds. No independent confirmation.",
                python=platform.python_version(), machine=platform.machine(), torch=torch.__version__,
                sklearn=sklearn.__version__, sha256=inputs, split_seed=411, train=len(train), compare=len(compare),
                runs=runs, mean_pct={k: 100 * mean(r["correct"][k] for r in runs) / len(compare) for k in runs[0]["correct"]})


if __name__ == "__main__":
    print(json.dumps(probe(), indent=2, allow_nan=False))
