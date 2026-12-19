"""CPU replay for the frozen typed reader experiment."""
import argparse
import hashlib
import json
import math
import platform
import time
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F

HERE = Path(__file__).resolve().parent
MISSING = 8


def batches(generator, rows, length, fields):
    keys = torch.randint(4, (rows, length), generator=generator)
    values = torch.randint(8, (rows, length), generator=generator)
    kinds = torch.randint(2, (rows, length), generator=generator)
    query_keys = torch.randint(4, (rows,), generator=generator)
    tokens = 1 + keys * 16 + kinds * 8 + values
    query = query_keys * 2 + fields
    index = selected_record(tokens, query)
    expected = torch.where(index[:, 0] > 0, (index[:, 0] - 1) % 8, MISSING)
    return tokens, index, query, expected


def selected_record(events, query):
    codes = events - 1
    key_matches = codes // 16 == query[:, None] // 2
    updates = ((query[:, None] % 2) == 1) | ((codes % 16) >= 8)
    latest = ((torch.arange(events.shape[1]) + 1) * (key_matches & updates)).amax(1)
    rows = torch.arange(len(events))
    return torch.where(latest > 0, events[rows, (latest - 1).clamp_min(0)], 0)[:, None]


class Reader(nn.Module):
    def __init__(self, width):
        super().__init__()
        self.embedding = nn.Embedding(65, width)
        self.query = nn.Embedding(8, width)
        self.read = nn.GRU(width, width, batch_first=True)
        self.answer = nn.Linear(width * 2, 9)

    def forward(self, events, query):
        _, last = self.read(self.embedding(events) + self.query(query)[:, None])
        return self.answer(torch.cat((last[0], self.query(query)), 1))


def p95(milliseconds):
    warm = sorted(milliseconds[1:])
    return round(warm[math.ceil(.95 * len(warm)) - 1], 3)


@torch.inference_mode()
def evaluate(model, data, indexed, batch_size):
    result = {}
    for (length, field), (events, _, query, expected) in data.items():
        output, durations, route_times = [], [], []
        for batch, key in zip(events.split(batch_size), query.split(batch_size)):
            route_start = time.perf_counter()
            evidence = selected_record(batch, key) if indexed else batch
            started = time.perf_counter()
            output.append(model(evidence, key).argmax(1))
            finished = time.perf_counter()
            durations.append((finished - started) * 1000)
            route_times.append((finished - route_start) * 1000)
        predicted = torch.cat(output)
        missing = expected == MISSING
        result[f"{length}/{field}"] = {
            "rows": len(expected),
            "present": int((~missing).sum()),
            "missing": int(missing.sum()),
            "exact": int((predicted == expected).sum()),
            "wrong_value": int(((predicted != expected) & (predicted != MISSING) & ~missing).sum()),
            "false_answer": int((missing & (predicted != MISSING)).sum()),
            "false_hold": int((~missing & (predicted == MISSING)).sum()),
            "model_only_p95_ms": p95(durations),
            "route_p95_ms": p95(route_times),
        }
    return result


def run(spec):
    torch.set_num_threads(1)
    train, test = spec["training"], spec["evaluation"]
    batch = train["batch"]
    generator = torch.Generator().manual_seed(test["test_seed"])
    panels = {}
    for length in test["test_lengths"]:
        for field in (0, 1):
            rows = test["rows_per_field_and_length"]
            panels[length, field] = batches(generator, rows, length, torch.full((rows,), field))
    for events, _, query, expected in panels.values():
        independent = []
        for journal, question in zip(events.tolist(), query.tolist()):
            key, field = divmod(question, 2)
            value = MISSING
            for code in journal:
                event_key, rest = divmod(code - 1, 16)
                kind, proposal = divmod(rest, 8)
                if event_key == key and (field or kind):
                    value = proposal
            independent.append(value)
        assert independent == expected.tolist()
    results = []
    for seed in train["seeds"]:
        generator = torch.Generator().manual_seed(seed)
        events = []
        for step in range(train["updates"]):
            length = train["train_lengths"][step % len(train["train_lengths"])]
            fields = torch.full((batch,), int(step >= 600))
            events.append(batches(generator, batch, length, fields))
        permutation = torch.randperm(len(events), generator=generator).tolist()
        for name, indexed, order in (
            ("journal-staged", False, range(len(events))),
            ("journal-interleaved", False, permutation),
            ("indexed-interleaved", True, permutation),
        ):
            torch.manual_seed(seed)
            model = Reader(train["state_width"])
            optimizer = torch.optim.Adam(model.parameters(), lr=train["learning_rate"])
            midpoint = None
            evaluation_seconds = 0.0
            start = time.perf_counter()
            for step, item in enumerate(order, 1):
                journal, index, query, target = events[item]
                optimizer.zero_grad(set_to_none=True)
                loss = F.cross_entropy(model(index if indexed else journal, query), target)
                loss.backward()
                optimizer.step()
                if name == "journal-staged" and step == 600:
                    evaluation_start = time.perf_counter()
                    midpoint = evaluate(model, panels, indexed, batch)
                    evaluation_seconds = time.perf_counter() - evaluation_start
            # Earlier results included the staged-only evaluation in this interval.
            seconds = time.perf_counter() - start - evaluation_seconds
            weights = sum(parameter.numel() for parameter in model.parameters())
            results.append(dict(arm=name, seed=seed, parameters=weights, fp32_tensor_bytes=weights * 4,
                                active_training_seconds=round(seconds, 3),
                                midpoint_evaluation_seconds=round(evaluation_seconds, 6), midpoint=midpoint,
                                final=evaluate(model, panels, indexed, batch)))
            print(seed, name, results[-1]["final"]["24/0"]["exact"], flush=True)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    protocol = (HERE / "protocol.json").read_bytes()
    runs = run(json.loads(protocol))
    args.out.write_text(json.dumps(dict(protocol_sha256=hashlib.sha256(protocol).hexdigest(),
                                       torch=torch.__version__, python=platform.python_version(),
                                       platform=platform.platform(), runs=runs), indent=2) + "\n")
