"""Print the checked Markdown report. Uses the Python standard library."""

from statistics import median, mean
from audit import read, compare, SEEDS, ARMS, POLICIES


def table(labels, records, last=False):
    def line(row):
        assert len(row) == len(labels)
        print("| " + " | ".join(map(str, row)) + " |")

    line(labels)
    line(["---"] * len(labels))
    for r in records:
        line(r)
    if not last:
        print()


def total(rows):
    return list(map(sum, zip(*rows, strict=True)))


def main():
    d = read()
    rows = d["rows"]
    widths = (96, 384)

    def group(w, a):
        return [rows[f"{w}-{a}-{s}"] for s in SEEDS]

    arms = [(w, a, group(w, a)) for w in widths for a in ARMS if f"{w}-{a}-19" in rows]
    print("""# Which writes survive?

**Correction · 24 December 2026.** The original binary control wrote with
strength 1. On the same 96-event panel exact rejection with one learned
strength solved 1,232 and 1,251 pairs at widths 96 and 384. Full strength
solved 840 and 846, learned admission 857 and 851. On a new panel the
matched controls solved 1,229 and 1,208 against 763 and 752 at full strength.
Each total counts five fits on the same 512 pairs. The head comparison
depended on what survived the store. [New controls and limits](../december_review/README.md#overwrite).

[Study guide and limits](README.md) · [Design fixed in advance](protocol.md)

Generated from the archived decisions by `python3 -BS tables.py`.
The same 512 pairs per length recur across five training seeds.
A pair succeeds only if both versions are right. All results below
use 96 events and three steps unless labeled otherwise.

## Decisions

Differences in successful direct pairs per seed, then the mean change
in percentage points. The rule requires at least five points on average
and four positive seeds at **each** width. Only the first comparison
is primary. The last is an additional mechanism check.
""")
    items = []
    for a, b in [
        ("fusion", "memory"),
        ("fusion", "all"),
        ("llg", "fusion"),
        ("llg", "damp"),
    ]:
        c = compare(rows, a, b)
        for i, w in enumerate(widths):
            items.append(
                [
                    a + " minus " + b,
                    w,
                    *c["differences"][i],
                    c["mean_pp"][i],
                    "yes" if c["passes"] else "no",
                ]
            )
    table(["Contrast", "Width", *SEEDS, "Mean pp", "Both widths pass?"], items)
    print("""## Shortcut controls

Single answers out of 1,024 and pairs out of 512. Positional swaps
key and value when reading a value-first layout. A missing key fails.
The forward array agreed with the backward lookup on both questions
in every history, including two alternative layouts.
""")
    table(
        ["Events", "Control", "Singles", "Pairs"],
        (
            [length, k, *v]
            for length, p in d["controls"].items()
            for k, v in p.items()
            if isinstance(v, list)
        ),
    )
    print("""## Direct pairs

Seed columns give individual counts out of 512. The pooled columns
count 2,560 pairs at each length. Recent and older divide the long
panel into equal halves, with 1,280 pairs in each.
""")
    items = []
    for w, a, g in arms:
        items.append(
            [
                w,
                a,
                *[r["96"]["pairs"] for r in g],
                *[
                    sum(r[length][k] for r in g)
                    for length, k in [
                        ("32", "pairs"),
                        ("96", "pairs"),
                        ("96", "recent"),
                        ("96", "old"),
                    ]
                ],
            ]
        )
    table(["Width", "Arm", *SEEDS, "32 events", "96 events", "Recent", "Older"], items)
    print("""## Follow the value to a second key

Each single column is out of 5,120. Chain pairs split into those
whose two gold answers differ and those where the answers coincide.
The split guards against credit for a second lookup that never has to
change. Denominators appear in the column names.
""")
    for length in ["32", "96"]:
        n = 5 * d["controls"][length]["changed_links"]
        items = []
        for w, a, g in arms:
            x, y, t, z = total(
                [
                    r[length][k]
                    for k in ("first", "second", "chain_pairs", "changing_chain")
                ]
                for r in g
            )
            items.append([w, a, x, y, t, z, t - z])
        table(
            [
                length + " events · width",
                "Arm",
                "Direct",
                "Chain",
                "Chain pairs",
                f"Different / {n}",
                f"Same / {2560 - n}",
            ],
            items,
        )
    print("""## Two different interventions

First retrain with the named alternative and compare moving **from
that alternative to fusion**. Then hold weights fixed and move **from
the fitted hybrid to the forced setting**. Recovered and lost counts
refer to direct pairs. The write interventions change matrix admission
while keeping local evidence unchanged. The mixer can still respond.
""")
    for kind in ["retrained", "forced"]:
        items = []
        for w, a, g in arms:
            if kind in g[0]:
                for k in g[0][kind]:
                    items.append([w, a, k, *total(r[kind][k] for r in g)])
        table(
            [
                "Width",
                "Hybrid",
                "From trained alternative"
                if kind == "retrained"
                else "To forced setting",
                "Final / 2,560",
                "Recovered",
                "Lost",
            ],
            items,
        )
    print("""Average learned write strengths by bit pattern. Local mixing
weights refer to the queried key on the accepting member of each pair.
""")
    table(
        ["Width", "Arm", "00", "01", "10", "11", "Local recent", "Local older"],
        (
            [
                w,
                a,
                *[
                    f"{mean(col):.5f}"
                    for col in zip(*(r["beta"] + r["mix"] for r in g))
                ],
            ]
            for w, a, g in arms
            if a in ("fusion", "llg")
        ),
    )
    print("""## Refinement and perturbation

Correct individual decisions out of 10,240 across both questions.
The distance ratio is the median of seed medians after three steps
divided by initial separation per input. Closer counts ratios below
one. The last columns measure changes in correctness under the kick.
""")
    table(
        [
            "Width",
            "Arm",
            "Step 1",
            "3",
            "6",
            "9",
            "Ratio",
            "Closer",
            "Kicked",
            "Gained",
            "Lost",
        ],
        (
            [
                w,
                a,
                sum(r["k1"][0] for r in g),
                sum(r["96"]["first"] + r["96"]["second"] for r in g),
                sum(r["k6"][0] for r in g),
                sum(r["k9"][0] for r in g),
                round(median(r["ratio"] for r in g), 4),
                sum(r["closer"] for r in g),
                *total(r["kick"] for r in g),
            ]
            for w, a, g in arms
            if "route" in g[0]
        ),
    )
    print("""## Online continuation

Changes relative to stopping at three. Executed steps equal 30,720
plus three times the continued count. Median milliseconds per 2,048
decisions, first across seven timed sweeps and then across seeds.
Only the two main heads were timed. Each continuation rule uses its
own observed workload.
""")
    items = []
    for w, a, g in arms:
        if "route" not in g[0]:
            continue
        for p in POLICIES:
            n, t, win, loss = total(r["route"][p] for r in g)
            ms = (
                round(median(r["timing"][p] for r in g), 3) if "timing" in g[0] else "—"
            )
            items.append([w, a, p, n, 30720 + 3 * n, t, win, loss, ms])
    table(
        [
            "Width",
            "Head",
            "Policy",
            "Continued",
            "Steps",
            "Right",
            "Repaired",
            "Spoiled",
            "ms",
        ],
        items,
    )
    print("""## Native CPU projections

Seed 19. Ten serial sweeps of 2,048 decisions. Head payload and
sampled process footprint in bytes. Median time per input and its
reciprocal in decisions per second. Energy is the mean process estimate
per input including zero deltas, with their count shown. These short
intervals do not establish device energy savings. Flips, gains and losses
compare to the original float decoder. Agreement uses a separate
implementation at **the same precision**.
""")
    items = []
    for k, h in d["hardware"].items():
        items.append(
            [
                k,
                h["bytes"],
                int(h["footprint"]),
                round(h["us"], 3),
                round(1e6 / h["us"]),
                round(h["microjoules"], 2),
                h["zero_deltas"],
                h["correct"],
                h["flips"],
                h["repairs"],
                h["losses"],
                h["match"],
            ]
        )
    table(
        [
            "Width / head / bits",
            "Payload",
            "Footprint",
            "µs",
            "Per s",
            "µJ",
            "Zeros",
            "Right",
            "Flips",
            "Gained",
            "Lost",
            "Agree",
        ],
        items,
    )
    print("""## Resource accounting

Profiled forward and backward FLOPs per update, parameters in the
shared graph, median training seconds for 600 updates and range over
five runs. Concurrent workers shared the machine. Stream time includes
the incremental memory pass and the shared three-step graph for 1,024
histories with two questions each. It is separate from the head timings.
""")
    items = []
    for w, a, g in arms:
        train = [r["seconds"] for r in g]
        ms = (
            round(median(r["timing"]["stream"] for r in g), 3)
            if "timing" in g[0]
            else "—"
        )
        items.append(
            [
                w,
                a,
                *d["budgets"][w][1:],
                round(median(train), 3),
                round(min(train), 3),
                round(max(train), 3),
                ms,
            ]
        )
    table(
        [
            "Width",
            "Arm",
            "FLOPs",
            "Parameters",
            "Median s",
            "Min s",
            "Max s",
            "Stream ms",
        ],
        items,
        last=True,
    )


if __name__ == "__main__":
    main()
