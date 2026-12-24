"""Qwen post-prefill interventions. Keep the shared source immutable."""

import json
import resource
import random
import subprocess
from engine import Runner, clock, OUT, guard, mx, make_prompt_cache
from bench import HERE, digest, serial, case, request, transfer
from mlx_lm.models.cache import KVCache
from mlx_lm.models.cache import create_attention_mask

ROOT = HERE.parents[1]
SOURCE = ROOT / "products/evidence_passages.json"
ARMS = ["ordinary", "eight", "four", "rolling", "pins", "mixed"]
SEP = "\nEnd of archive notes.\n"


def prompt(r, c, size, noise):
    raw = request(c, "full", {})[0]
    index = raw.index("A=")
    head = raw[:index] + "Unrelated archive notes (no changes to the log)\n"
    tail = SEP + raw[index:]
    # Split before question by rendering the complete chat around a known string.
    combined = r.encode(head + tail)
    # Keep the delimiter intact by putting the archive at the preceding newline.
    start = r.tok.encode("End of archive notes", add_special_tokens=False)
    j = next(i for i in range(len(combined)) if combined[i : i + len(start)] == start)
    prefix = combined[:j]
    assert size > len(prefix) + 1 and len(noise) > size
    return prefix + noise[: size - len(prefix) - 1] + r.tok.encode(
        "\n", add_special_tokens=False
    ), combined[j:]


def pins(r, c, seq):
    selected = set(range(48))
    for name in c["query"]:
        for x in [name, " " + name]:
            key = r.tok.encode(x, add_special_tokens=False)
            for i in range(len(seq) - len(key) + 1):
                if seq[i : i + len(key)] == key:
                    selected.update(
                        range(max(0, i - 1), min(i + len(key) + 10, len(seq)))
                    )
    return sorted(selected)[:256]


class Mixed:
    """Older quantized prefix, exact tail with ordinary causal attention."""

    def __init__(self, c):
        self.older = c.offset - 256
        self.packed = [
            mx.quantize(x[:, :, : self.older, :], group_size=64, bits=4)
            for x in (c.keys, c.values)
        ]
        self.tail = KVCache()
        self.tail.update_and_fetch(
            *[
                mx.take(x, mx.arange(self.older, c.offset), axis=2)
                for x in (c.keys, c.values)
            ]
        )
        mx.eval(self.packed, self.tail.keys, self.tail.values)

    @property
    def offset(self):
        return self.older + self.tail.offset

    @property
    def nbytes(self):
        return self.tail.nbytes + sum(x.nbytes for v in self.packed for x in v)

    def make_mask(self, *args, **kwargs):
        return create_attention_mask(*args, offset=self.offset, **kwargs)

    def update_and_fetch(self, k, v):
        recent = self.tail.update_and_fetch(k, v)
        return tuple(
            mx.concatenate([mx.dequantize(*q, group_size=64, bits=4), t], axis=2)
            for q, t in zip(self.packed, recent)
        )


class Rolling:
    """Window includes pinned keys on every query, also in a multi-token suffix."""

    def __init__(self, keep):
        self.keep = keep

    @property
    def nbytes(self):
        return self.keys.nbytes + self.values.nbytes

    def make_mask(self, n, window_size=None, return_array=False):
        assert window_size is None
        row = mx.arange(n)[:, None] + 512
        col = mx.arange(512 + n)[None, :]
        return (col <= row) & ((col < self.keep) | (col > row - 512 + self.keep))

    def update_and_fetch(self, k, v):
        self.offset += k.shape[2]
        seqs = [
            mx.concatenate([old, new], axis=2)
            for old, new in [(self.keys, k), (self.values, v)]
        ]
        self.keys, self.values = [
            mx.concatenate(
                [s[:, :, : self.keep, :], s[:, :, self.keep - 512 :, :]], axis=2
            )
            for s in seqs
        ]
        return tuple(seqs)


def transform(c, arm, chosen):
    if arm == "ordinary":
        out = KVCache()
        out.state = c.state
        return out
    if arm in ("eight", "four"):
        out = c.to_quantized(group_size=64, bits=8 if arm == "eight" else 4)
        mx.eval(out.keys, out.values)
        return out
    if arm == "mixed":
        return Mixed(c)
    assert arm in ("rolling", "pins")
    keep = len(chosen)
    indices = chosen + list(range(c.offset - (512 - keep), c.offset))
    assert indices == sorted(set(indices)) and len(indices) == 512
    out = Rolling(keep)
    out.keys, out.values = [
        mx.take(a, mx.array(indices), axis=2) for a in (c.keys, c.values)
    ]
    mx.eval(out.keys, out.values)
    out.offset = c.offset
    return out


def status():
    pressure = subprocess.run(
        ["sysctl", "-n", "kern.memorystatus_vm_pressure_level"],
        text=True,
        capture_output=True,
    )
    return int(pressure.stdout) if pressure.returncode == 0 else None


def branch(r, c, seq, question, source, arm):
    mx.clear_cache()
    mx.reset_peak_memory()
    started = clock()
    chosen = pins(r, c, seq) if arm == "pins" else []
    cache = [transform(z, arm, chosen) for z in source]
    mx.synchronize()
    elapsed = clock() - started
    before = sum(z.nbytes for z in cache)
    assert all(z.offset == len(seq) for z in cache)
    row = r.decode(question, cache)
    assert all(z.offset == len(seq) + len(question) + 6 for z in cache)
    assert all(z.offset == len(seq) for z in source)
    row.update(
        arm=arm,
        before=before,
        pinned=len(chosen),
        convert=elapsed,
        peak=mx.get_peak_memory(),
        rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )
    return row


def probe(r, c, size, noise, control):
    guard()
    mx.clear_cache()
    mx.reset_peak_memory()
    start = clock()
    seq, question = prompt(r, c, size, noise)
    assert len(seq) == size
    source = make_prompt_cache(r.model)
    for i in range(0, len(seq), 512):
        r.model.model(mx.array(seq[i : i + 512])[None], cache=source)
        mx.eval([(z.keys, z.values) for z in source])
    mx.synchronize()
    elapsed = clock() - start
    summary = dict(
        case=[c["domain"], c["family"], c["variant"]],
        size=size,
        question=len(question),
        tokens=digest(serial([seq, question])),
        base_ns=elapsed,
        base_peak=mx.get_peak_memory(),
        arms=[],
    )
    order = ARMS.copy()
    random.Random(size + c["domain"] * 11 + c["family"]).shuffle(order)
    for arm in order:
        row = branch(r, c, seq, question, source, arm)
        summary["arms"].append(row)
        if arm == "ordinary" and control:
            straight = r.decode(seq + question, make_prompt_cache(r.model))
            summary["control"] = straight
            if straight["out"] != row["out"]:
                raise ValueError((straight, row))
    del source
    start = clock()
    prompt_short, ids = request(c, "structured", {})
    prep = clock() - start
    summary["external"] = dict(r.call(prompt_short), prep=prep, selected=ids)
    return summary


def main():
    runner = Runner("q4")
    raw = SOURCE.read_bytes()
    archive = "\n".join(x["summary"] + " " + x["limit"] for x in json.loads(raw))
    noise = runner.tok.encode("\n".join([archive] * 4), add_special_tokens=False)
    target = (3, 1, "base")
    schedule = (
        [(1024, target)]
        + [(1024, t) for t in transfer() if t != target]
        + [(n, target) for n in (2048, 4096, 8192, 16384)]
    )
    with (OUT / "kv.jsonl").open("x") as f:
        print(
            serial(
                dict(
                    meta=runner.meta,
                    inputs=digest(raw),
                    source=digest((HERE / "kv.py").read_bytes()),
                    engine=digest((HERE / "engine.py").read_bytes()),
                )
            ),
            file=f,
            flush=True,
        )
        for i, (size, t) in enumerate(schedule):
            pressure = status()
            projected = mx.get_active_memory() + 2 * size * 147456 + 2**30
            if pressure == 4 or projected > 10 * 2**30:
                print(
                    serial(dict(stop=size, pressure=pressure, projected=projected)),
                    file=f,
                    flush=True,
                )
                break
            item = probe(runner, case(*t), size, noise, i == 0)
            item.update(pressure=pressure, projected=projected)
            print(serial(item), file=f, flush=True)
            print(
                i,
                size,
                t,
                round(item["base_ns"] / 1e9, 2),
                max(x["peak"] for x in item["arms"]) // 2**20,
                flush=True,
            )


if __name__ == "__main__":
    main()
