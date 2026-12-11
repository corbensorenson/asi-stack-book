"""Compare teacher signals at fixed student size on the sklearn digits fixture."""
import argparse
import hashlib
import json
import time
from pathlib import Path

import sklearn
import torch
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from torch import nn
from torch.nn import functional as F

HERE = Path(__file__).resolve().parent
ARMS = ("direct", "logits", "hidden", "random-hidden")


class Classifier(nn.Module):
    def __init__(self, convolution):
        super().__init__()
        if convolution:
            self.features = nn.Sequential(nn.Unflatten(1, (1, 8, 8)), nn.Conv2d(1, 16, 3, padding=1),
                                          nn.ReLU(), nn.MaxPool2d(2), nn.Flatten(), nn.Linear(256, 32), nn.ReLU())
            width = 32
        else:
            self.features = nn.Sequential(nn.Linear(64, 16), nn.ReLU())
            width = 16
        self.head = nn.Linear(width, 10)

    def forward(self, x):
        features = self.features(x)
        return self.head(features), features


def fit(model, optimizer, batches, x, y, spec, teacher=None, arm="direct", adapter=None):
    start = time.perf_counter()
    for batch in batches:
        logits, hidden = model(x[batch])
        loss = F.cross_entropy(logits, y[batch])
        if teacher is not None:
            guide_logits, guide_hidden = teacher
            if arm == "logits":
                temperature = spec["temperature"]
                auxiliary = F.kl_div(F.log_softmax(logits / temperature, 1),
                                     F.softmax(guide_logits[batch] / temperature, 1), reduction="batchmean")
                auxiliary = auxiliary * temperature ** 2
            else:
                auxiliary = F.mse_loss(adapter(hidden), guide_hidden[batch])
            loss = (1 - spec["weight"]) * loss + spec["weight"] * auxiliary
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        optimizer.step()
    return round(time.perf_counter() - start, 4)


def score(predicted, y, test):
    misses = predicted != y[test]
    return dict(test=len(test), correct=int((~misses).sum()),
                class_counts=torch.bincount(y[test], minlength=10).tolist(),
                class_errors=torch.bincount(y[test][misses], minlength=10).tolist())


def replay(protocol):
    torch.set_num_threads(1)
    data = load_digits()
    x = torch.tensor(data.data, dtype=torch.float32) / 16
    y = torch.tensor(data.target)
    seed = protocol["split_seed"]
    train, rest = train_test_split(range(len(y)), train_size=.70, random_state=seed, stratify=data.target)
    validation, test = train_test_split(rest, test_size=.50, random_state=seed, stratify=data.target[rest])
    train = torch.tensor(train)
    test = torch.tensor(test)
    linear = LogisticRegression(max_iter=300).fit(x[train].numpy(), y[train].numpy())
    arms, spec = [], protocol["training"]
    for seed in protocol["seeds"]:
        generator = torch.Generator().manual_seed(seed)
        batches = [batch for _ in range(spec["epochs"])
                   for batch in train[torch.randperm(len(train), generator=generator)].split(spec["batch"])]
        torch.manual_seed(seed)
        guide = Classifier(convolution=True)
        with torch.no_grad():
            random_targets = guide(x)
        guide_time = fit(guide, torch.optim.Adam(guide.parameters(), lr=spec["learning_rate"]), batches, x, y, spec)
        with torch.no_grad():
            trained_targets = guide(x)
        arms.append(dict(arm="guide", seed=seed, training_seconds=guide_time,
                         **score(trained_targets[0][test].argmax(1), y, test)))
        for arm in ARMS:
            torch.manual_seed(seed + 1000)
            student = Classifier(convolution=False)
            adapter = nn.Linear(16, 32) if arm in ("hidden", "random-hidden") else None
            parameters = list(student.parameters()) + (list(adapter.parameters()) if adapter else [])
            teacher = random_targets if arm == "random-hidden" else trained_targets if arm != "direct" else None
            seconds = fit(student, torch.optim.Adam(parameters, lr=spec["learning_rate"]), batches, x, y, spec,
                          teacher, arm, adapter)
            with torch.no_grad():
                result = score(student(x[test])[0].argmax(1), y, test)
            arms.append(dict(arm=arm, seed=seed, training_seconds=seconds,
                             deployed_parameters=sum(p.numel() for p in student.parameters()),
                             adapter_parameters=sum(p.numel() for p in adapter.parameters()) if adapter else 0, **result))
    return dict(train=len(train), unused_validation=len(validation),
                split_sha256=hashlib.sha256(json.dumps([train.tolist(), validation, test.tolist()]).encode()).hexdigest(),
                linear=score(torch.tensor(linear.predict(x[test].numpy())), y, test), runs=arms)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    raw = (HERE / "protocol.json").read_bytes()
    result = replay(json.loads(raw))
    args.out.write_text(json.dumps(dict(protocol_sha256=hashlib.sha256(raw).hexdigest(),
                                        sklearn=sklearn.__version__, torch=torch.__version__, **result),
                                   indent=2) + "\n")
