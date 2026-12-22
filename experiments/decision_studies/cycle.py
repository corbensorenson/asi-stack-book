"""Time the two model calls separately. No changes to the archived course run."""
import json
from pathlib import Path
import platform
from statistics import median
import sys
from time import perf_counter_ns

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inference_lab"))
import itinerary as rail


class Meter:
    def __init__(self, model):
        self.model, self.times = model, []

    def __call__(self, x):
        start = perf_counter_ns()
        answer = self.model(x)
        self.times.append(perf_counter_ns() - start)
        return answer


def run():
    torch = rail.torch
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    target, _ = rail.learn("target")
    draft, _ = rail.learn("draft")
    inputs = rail.inputs("test")
    prompts = torch.tensor(inputs).split(1)
    saved = json.loads((rail.HERE / "cpu_run.json").read_text())["rows"]
    samples = []
    with torch.inference_mode():
        for iteration in range(9):
            row = {}
            for arm in (["full", "pair"] if iteration % 2 else ["pair", "full"]):
                t, d = Meter(target), Meter(draft)
                start = perf_counter_ns()
                if arm == "pair":
                    trials = [rail.speculate(t, d, x) for x in prompts]
                    outputs = [y for y, _ in trials]
                else:
                    outputs = [rail.greedy(target, x, False)[0] for x in prompts]
                row[arm] = perf_counter_ns() - start
                for raw, y, old in zip(inputs, outputs, saved, strict=True):
                    if old["prompt"] != raw or old["outputs"]["full"] != y:
                        raise ValueError("different input or answer")
                if arm == "pair":
                    if [trace for _, trace in trials] != [r["cycles"] for r in saved]:
                        raise ValueError("different proposal or verification")
                    proposed, cycles = len(d.times), len(t.times)
                    row.update(draft=sum(d.times), verify=sum(t.times),
                               overhead=row[arm] - sum(t.times) - sum(d.times))
            if iteration:
                samples.append(row)
    return dict(device=platform.machine(), python=platform.python_version(), torch=str(torch.__version__),
                cases=len(saved), proposed=proposed, cycles=cycles,
                correct=sum(y == rail.rule(x) for x, y in zip(inputs, outputs, strict=True)),
                medians_ms={k: median(r[k] for r in samples) / 1e6 for k in row}, runs_ns=samples)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
