"""Rebuild the reader tables from the scored indicators."""

import gzip
import json
from statistics import mean
from audit import PACK, audit


def table(header, entries):
    def line(items):
        print("| " + " | ".join(map(str, items)) + " |")

    line(header)
    line(["---"] + ["---:"] * (len(header) - 1))
    for e in entries:
        line(e)


def main():
    rows = audit(json.loads(gzip.decompress(PACK.read_bytes())))
    print("""# Three seeds, twelve small models

Rebuild with `python3 tables.py`. See [methods and limits](README.md)
and [all per-seed counts](scores.json). Rows reuse 512 questions across
seeds. Percentages average the three runs. No independent-task confidence
interval is implied. Screen the extremes before using the mean.

## Can the model keep the correction and preserve the neighbor?

Percent correct at 128 symbols. Pair columns count **both right** out
of 512 in each seed. Reverse swaps each record’s key and value on ordinary
lookup. No correction is present in that transfer test.
""")

    def pct(group, key):
        return f"{mean(r[key] for r in group) * 100 / 512:.1f}"

    table(
        [
            "Model",
            "Lookup",
            "Edit",
            "Preserve",
            "Pairs 17",
            "Pairs 41",
            "Pairs 73",
            "Reverse",
        ],
        (
            [
                a,
                pct(g, "recall128"),
                pct(g, "overwrite128"),
                pct(g, "preserve128"),
                *[r["both128"] for r in g],
                pct(g, "reverse128"),
            ]
            for a, g in rows.items()
        ),
    )
    print("""
## Byte prediction and expression transfer

Bits per byte (lower is better) on identical final targets. Swap rotates
the first 96 bytes across windows. The next columns give percent correct
on 32-symbol lookup, both sides of a correction, and prefix arithmetic
with 1–3 operations, 7–10 operations, or a left chain of ten. Chance on
single answers is 20%. A guess that always copies the fifth value gets
every edit and no preservation cases right.
""")
    table(
        ["Model", "32 B", "128 B", "Swap", "Lookup", "Both", "1–3", "7–10", "Chain"],
        (
            [
                a,
                *[
                    f"{mean(r[k] for r in g):.5f}"
                    for k in ("short_bpb", "long_bpb", "swap_bpb")
                ],
                *[pct(g, k) for k in ("recall32", "both32", "short", "deep", "chain")],
            ]
            for a, g in rows.items()
        ),
    )
    print("""
## Would another two steps pay?

On short lookup, totals out of 1,536 run–item decisions. The kick column
counts changed choices after perturbing the initial state. Closer counts
reduced distance between perturbed and original trajectories at step three.
For each routing rule, + and − count recovered and lost answers relative
to three steps. Both rules continue 256 cases per seed. Correctness at
one, three and five steps uses the whole panel.
""")
    table(
        [
            "Head",
            "One",
            "Three",
            "Five",
            "Kick",
            "Closer",
            "Movement +",
            "Movement −",
            "Random +",
            "Random −",
        ],
        (
            [
                a,
                *[
                    sum(r[k] for r in g)
                    for k in (
                        "one",
                        "recall32",
                        "five",
                        "kick_flips",
                        "closer",
                        "tension_gain",
                        "tension_loss",
                        "random_gain",
                        "random_loss",
                    )
                ],
            ]
            for a, g in rows.items()
            if "one" in g[0]
        ),
    )
    print("""
## What does it cost?

Short lookup accuracy in percent under simulated linear-layer quantization.
Peak/RMS measures the representation immediately before the readout across
all prompt positions. Last columns give mean training seconds per seed
and mean of per-seed CPU median milliseconds per batch of 16 prompts.
The longer input uses the same batch size. Timing includes concurrent
work and quadratic training-style attention or triangular solves. No
incremental decoder or integer kernels were timed.
""")
    table(
        [
            "Model",
            "Params",
            "Float",
            "W8A8",
            "W4A8",
            "Peak/RMS",
            "Train s",
            "32 ms",
            "128 ms",
        ],
        (
            [
                a,
                g[0]["params"],
                *[pct(g, k) for k in ("recall32", "w8", "w4")],
                *[
                    f"{mean(r[k] for r in g):.2f}"
                    for k in ("peak_rms", "seconds", "ms32", "ms128")
                ],
            ]
            for a, g in rows.items()
        ),
    )


if __name__ == "__main__":
    main()
