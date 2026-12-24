"""Only the chosen head executes here. No access to labels inside the policy."""

import time
import json
import statistics
import torch
import numpy as np
from core import unit, DT, derivative, ARMS, SEEDS
from task import history, oracle, parse, encode, TEST, DEV
from train import setup, sha, load, guard, ROOT, HERE, stem


def digits(t):
    return "".join(format(int(i), "x") for i in t.tolist())


def panel(length, dev=False):
    rows, q, y, pos = history(DEV if dev else TEST[length], length, 256 if dev else 512)
    return tuple(torch.from_numpy(z) for z in (rows, q, y, pos))


def controls(length):
    rows, q, y, pos = panel(length)
    n = len(q)
    answers = []
    last = []
    wrong = []
    for i, row in enumerate(rows.numpy().tolist()):
        key = int(q[i])
        plain = oracle(row, key)
        assert plain == (y[i], y[i + n])
        for layout in (1, 2):
            decoded = parse(encode(row, layout))
            assert oracle(decoded, key) == plain
        wrong.append(
            oracle([(v, k, a, b) for k, v, a, b in row], key)[0]
            if any(v == key and a == b for k, v, a, b in row)
            else 16
        )
        last.append(dict((k, v) for k, v, a, b in row)[key])
        answers.append(row[-1][1])
    return dict(
        hash=sha(rows.numpy().tobytes() + q.numpy().tobytes()),
        gold=digits(y),
        lag=(length - 1 - pos).tolist(),
        latest=digits(torch.tensor(answers)),
        matching=digits(torch.tensor(last)),
        positional="".join(format(int(a), "x") if a < 16 else "?" for a in wrong),
    )


def step(m, state, d):
    h = (d + m.feedback(state)).tanh()
    if m.kind == "vector":
        return state + 0.25 * (h - state)
    s, z = [v.unflatten(-1, (-1, 3)) for v in (state, h)]
    if m.kind == "damp":
        delta = -0.5 * torch.linalg.cross(s, torch.linalg.cross(s, z))
    else:
        delta = derivative(s, z, 0.0 if m.kind == "precess" else 1.0)
    return unit((s + DT * delta).flatten(-2))


def begin(m, x, kick=False):
    s = unit(m.start(x))
    if kick:
        s = unit(s + 0.1 * s.roll(1, -1))
    return s, m.drive(x)


def trace(m, x):
    s, d = begin(m, x)
    results = {}
    for n in range(1, 10):
        prev = s
        s = step(m, s, d)
        if n in (1, 3, 6, 9):
            results[str(n)] = digits(m.read(s).argmax(1))
        if n == 3:
            three = s
            shift = (s - prev).square().mean(1)
    a, _ = begin(m, x, True)
    dist = (a - begin(m, x)[0]).norm(dim=1)
    for _ in range(3):
        a = step(m, a, d)
    launched = m.read(a).argmax(1)
    ratio = (a - three).norm(dim=1) / dist.clamp_min(1e-12)
    return dict(
        pred=results,
        kick=digits(launched),
        closer=int((ratio < 1).sum()),
        ratio=round(float(ratio.median()), 6),
        mean_shift=round(float(shift.mean()), 8),
    )


def signal(kind, y, s, prev):
    if kind == "movement":
        return (s - prev).square().mean(1)
    if kind == "entropy":
        lp = y.log_softmax(1)
        return -(lp.exp() * lp).sum(1)
    if kind == "margin":
        values = y.topk(2, dim=1).values
        return values[:, 1] - values[:, 0]
    raise ValueError(kind)


POLICIES = ("three", "six", "random", "movement", "entropy", "margin")


def calibration(m, x):
    s, d = begin(m, x)
    for _ in range(3):
        prev = s
        s = step(m, s, d)
    y = m.read(s)
    return {k: float(torch.quantile(signal(k, y, s, prev), 0.75)) for k in POLICIES[3:]}


def route(m, x, kind, limits, rng):
    s, d = begin(m, x)
    for _ in range(3):
        prev = s
        s = step(m, s, d)
    if kind == "six":
        for _ in range(3):
            s = step(m, s, d)
        return m.read(s).argmax(1), torch.ones(len(x), dtype=torch.bool)
    scores = m.read(s)
    if kind == "three":
        return scores.argmax(1), torch.zeros(len(x), dtype=torch.bool)
    if kind == "random":
        mask = torch.rand(len(x), generator=rng) < 0.25
    else:
        mask = signal(kind, scores, s, prev) > limits[kind]
    idx = mask.nonzero().flatten()
    if len(idx):
        s, d = s[idx], d[idx]
        for _ in range(3):
            s = step(m, s, d)
        scores[idx] = m.read(s)
    return scores.argmax(1), mask


def online(m, x, limits, policy):
    rng = torch.Generator().manual_seed(713)
    return tuple(
        torch.cat(z)
        for z in zip(*(route(m, part, policy, limits, rng) for part in x.split(128)))
    )


def interventions(m, e, q):
    answer = {}
    mem, win = m.incremental(e)
    for name in ("memory", "local", "mean", "admit_all", "admit_exact", "flip_gate"):
        if name in ("memory", "local", "mean"):
            z = m.fuse(mem, win, name)[0]
        else:
            if name == "flip_gate":
                bad = e.clone()
                bad[:, :, 3] = 1 - bad[:, :, 3]
                altered = m.incremental(bad)[0]
            else:
                altered = m.incremental(e, "all" if name == "admit_all" else "oracle")[
                    0
                ]
            # Freeze local evidence. Recompute fusion conditional on the modified matrix.
            z = m.fuse(altered, win)[0]
        first = z[torch.arange(len(q)), q]
        answer[name] = digits(m.solve(first)[0].argmax(1))
    return answer


@torch.no_grad()
def evaluate(m, meta):
    dev = panel(96, True)
    limits = calibration(m, m.evidence(*dev[:2], stream=True)[0])
    scores = {}
    for length in TEST:
        e, q, _, _ = panel(length)
        x, w = m.evidence(e, q, stream=True)
        alt = m.evidence(e, q)[0]
        error = float((alt - x).abs().max())
        if error > 2e-4:
            raise ValueError(error)
        record = trace(m, x)
        record.update(
            diff=error,
            recent_weight=float(w[::4].mean()),
            old_weight=float(w[2::4].mean()),
        )
        if length == 96:
            if m.arm in ("fusion", "llg"):
                record["forced"] = interventions(m, e, q)
            if m.arm in ("fusion", "llg", "damp", "precess", "free"):
                record["online"] = {}
                for name in POLICIES:
                    pred, mask = online(m, x, limits, name)
                    record["online"][name] = [digits(pred), digits(mask)]
        scores[str(length)] = record
    return dict(
        meta=meta,
        scores=scores,
        limits=limits,
        beta=m.logits.sigmoid().tolist(),
        scalar=m.scalar.sigmoid().item(),
        evaluation=sha((HERE / "measure.py").read_bytes()),
    )


@torch.no_grad()
def time_routes(m):
    dev = panel(96, True)
    x = m.evidence(*panel(96)[:2], stream=True)[0]
    limits = calibration(m, m.evidence(*dev[:2], stream=True)[0])
    rows = {p: [] for p in POLICIES}
    for i in range(8):
        for policy in np.random.default_rng(101 + i).permutation(POLICIES):
            start = time.perf_counter_ns()
            online(m, x, limits, policy)
            rows[policy].append((time.perf_counter_ns() - start) / 1e6)
    return {
        name: round(statistics.median(values[1:]), 4) for name, values in rows.items()
    }


def run():
    guard()
    setup()
    (ROOT / "cases.json").write_text(json.dumps({k: controls(k) for k in TEST}))
    todo = [(w, a, s) for w in ARMS for a in ARMS[w] for s in SEEDS]
    for _ in range(600):
        for args in todo.copy():
            p = stem(*args)
            if not p.with_suffix(".json").is_file():
                continue
            dest = p.with_suffix(".row")
            guard()
            if not dest.exists():
                dest.write_text(json.dumps(evaluate(*load(*args)), allow_nan=False))
            else:
                if json.loads(dest.read_bytes())["evaluation"] != sha(
                    (HERE / "measure.py").read_bytes()
                ):
                    raise ValueError("stale evaluation")
            todo.remove(args)
            if len(todo) % 5 == 0:
                print("remaining", len(todo), flush=True)
        if not todo:
            return
        time.sleep(2)
    raise RuntimeError(todo)


if __name__ == "__main__":
    run()
