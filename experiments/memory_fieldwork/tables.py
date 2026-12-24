"""Reproduce the public result tables from compact receipts."""

import random
from statistics import median
from bench import (
    DOMAINS,
    render,
    serial,
    LABELS,
    VARIANTS,
    COLD,
    MAIN,
    MORE,
    case,
    route,
    risk,
    transfer,
)
from evidence import (
    read,
    verify,
    ensure,
    ALL,
    BASE,
    FAMILIES,
    TREE,
    GATE,
    grade,
    git_gold,
)


def elapsed(z):
    return z["ns"] + z.get("prep", 0)


def seconds(ns):
    return round(ns / 1e9, 3)


def tokens(z):
    return z["tokens"] + 2 * len(z["out"]) - 1


def truth(c):
    return grade(case(*c))


def ok(s, g):
    return [a == b for a, b in zip(s, g, strict=True)]


def changes(old, new, gold):
    before = ok(old, gold)
    after = ok(new, gold)
    return [
        sum(b and not a for a, b in zip(before, after)),
        sum(a and not b for a, b in zip(before, after)),
    ]


def counts(pred, gold):
    hits = ok(pred, gold)
    return [
        sum(hits),
        sum(p != "E" and p != g for p, g in zip(pred, gold)),
        sum(p == "E" and g != "E" for p, g in zip(pred, gold)),
    ]


def summary(records, gold):
    out = "".join(z["out"] for z in records)
    return counts(out, gold) + [
        sum(all(ok(r["out"], gold[4 * i : 4 * i + 4])) for i, r in enumerate(records)),
        sum(tokens(z) for z in records),
        seconds(sum(elapsed(z) for z in records)),
    ]


def rows_for(run, keys, arm):
    return [run[(*c, arm)] for c in keys]


def answers(run, keys, arm):
    return "".join(z["out"] for z in rows_for(run, keys, arm))


def golds(keys):
    return "".join(truth(c) for c in keys)


def visibility(rows):
    """Descriptive split of reference decisions by access to a current record."""
    counts = [0, 0, 0, 0, 0, 0]
    for row, key in zip(rows, BASE, strict=True):
        c = case(*key)
        latest = {
            k: i for i, (k, v, status) in enumerate(c["rows"]) if status == "approved"
        }
        for name, g, p in zip(c["query"], grade(c), row["out"], strict=True):
            bucket = (
                4
                if name not in latest
                else (0 if latest[name] in row["selected"] else 2)
            )
            counts[bucket] += 1
            counts[bucket + 1] += int(g == p)
    ensure(sum(counts[::2]) == 100, "visibility")
    return counts


def interval(v):
    rand = random.Random(941)
    values = sorted(100 * sum(rand.choices(v, k=len(v))) / len(v) for _ in range(5000))
    return [
        round(100 * sum(v) / len(v), 2),
        round(values[125], 2),
        round(values[4874], 2),
    ]


def primary(run, keys):
    rows = {a: rows_for(run, keys, a) for a in MAIN}
    scores = {a: summary(r, golds(keys)) for a, r in rows.items()}
    diff = {}
    for k in keys:
        g = truth(k)
        delta = sum(ok(run[*k, "hybrid"]["out"], g)) - sum(
            ok(run[*k, "structured"]["out"], g)
        )
        diff.setdefault(k[:2], []).append(delta / 4)
    point, lo, hi = interval([sum(v) / len(v) for v in diff.values()])
    hybrid, full = scores["hybrid"], scores["full"]
    good = (
        point >= 5
        and hybrid[1] <= full[1]
        and sum(map(elapsed, rows["hybrid"])) <= sum(map(elapsed, rows["full"]))
    )
    return [
        point,
        lo,
        hi,
        *changes(
            answers(run, keys, "structured"), answers(run, keys, "hybrid"), golds(keys)
        ),
        "pass" if good else "miss",
    ]


def policy(before, after, flags, gold, extra_ns=0):
    selected = [
        (b if flag else a)["out"]
        for a, b, flag in zip(before, after, flags, strict=True)
    ]
    out = "".join(selected)
    costs = sum(elapsed(b) for flag, b in zip(flags, after) if flag) + extra_ns
    gains, losses = changes("".join(z["out"] for z in before), out, gold)
    return [
        sum(flags),
        sum(ok(out, gold)),
        gains,
        losses,
        seconds(sum(map(elapsed, before)) + costs),
        round((gains - losses) * 1e9 / costs, 3) if costs else "—",
    ]


def policies(data, runs):
    q = runs["q4"]
    dev = runs["dev"]
    t = data["experience"]["threshold"]
    m = sorted(risk(z)[1] for k, z in dev.items() if k[-1] == "lexical")[1]
    before = rows_for(q, BASE, "lexical")
    after = rows_for(q, BASE, "full")
    fire = [risk(r)[0] >= t for r in before]
    selected = random.Random(883).sample(range(len(before)), sum(fire))
    flags = {
        "never": [False] * 25,
        "online entropy": fire,
        "random": [i in selected for i in range(25)],
        "small margin": [risk(r)[1] <= m for r in before],
        "unknown": ["E" in r["out"] for r in before],
        "conflict": [],
        "always": [True] * 25,
    }
    for k in BASE:
        c = case(*k)
        flags["conflict"].append(
            any(
                len({v for name, v, _ in c["rows"] if name == q}) > 1
                for q in c["query"]
            )
        )
    check = sum(z["ns"] for z in data["q4"] if "trigger" in z)
    return [
        [
            label,
            *policy(
                before,
                after,
                which,
                golds(BASE),
                check if label == "online entropy" else 0,
            ),
        ]
        for label, which in flags.items()
    ]


def interference(q):
    baseline = rows_for(q, BASE, "full")
    gold = golds(BASE)
    old = "".join(z["out"] for z in baseline)
    items = []
    for v in VARIANTS:
        keys = [(*df, v) for df in FAMILIES]
        new = answers(q, keys, "full")
        target = golds(keys)
        idx = [i * 4 + case(*c)["slot"] for i, c in enumerate(keys)]
        x, y = ok(old, gold), ok(new, target)
        items.append(
            [
                v,
                sum(y),
                sum(y[i] for i in idx),
                sum(new[i] != old[i] for i in idx),
                sum(y[i] and not x[i] for i in idx),
                sum(x[i] and not y[i] for i in idx),
                sum(x[i] and y[i] for i in idx),
                sum(old[i] != new[i] for i in range(len(old)) if i not in idx),
            ]
        )
    return items


def table(labels, items):
    labels = labels.split("|")

    def line(v):
        ensure(len(v) == len(labels), ("columns", v))
        print("| " + " | ".join(map(str, v)) + " |")

    line(labels)
    line(["---"] * len(labels))
    for row in items:
        line(row)
    print()


def report(data):
    runs = verify(data)
    q = runs["q4"]
    fields = "Right|Wrong claim|Abstain on known|All four|Tokens|Seconds"
    print("""# Which change took effect?

**Correction · 24 December 2026.** The original table measures menu choices.
On the same 25 Qwen logs an exploratory direct-value test gave approved
records 96 instead of 44, hybrid 80 instead of 47 and full history 73
instead of 45 per 100. The ordering reversed. The prompt and decoder both
changed. [Follow-up and limits](../december_review/README.md#values).

[Guide and limitations](README.md) · [Prospective design](protocol.md) ·
[Decisions](decisions.md) · [Cache](cache_protocol.md) · [Follow-up](followup.md)

Generated by `python3 -BS tables.py`. Each graded output is a forced
choice. Wrong claim counts any incorrect non-unknown letter. The other
error column counts unknown on an answerable item. All four counts
whole logs solved. Token totals include prompt and fixed separators.
Seconds include construction and model calls, with shared setup below.

## E1 · State over time

Five held-out families per setting, ten related variants per family,
four decisions per variant. No row is an independent sample of 200 users.
The exact interpreter and reverse scan agree on all 1,000 decisions.
""")
    items = []
    for d in range(5):
        keys = [k for k in ALL if k[0] == d]
        items.append([DOMAINS[d][0], *summary(rows_for(q, keys, "full"), golds(keys))])
    table(
        "Setting|" + fields,
        items + [["All", *summary(rows_for(q, ALL, "full"), golds(ALL))]],
    )
    print("""Nine real chapter merges, with four file questions before and
after each patch. Before and After each cover 36 paths. Both requires the same
path right on each side. Changed covers the 18 added or deleted paths.
The initial file list is provided. Repeating it misses the changes.
""")
    items = []
    for name in ("q4", "g12"):
        hits = []
        gs = []
        for j in (0, 1):
            g = "".join(git_gold(i, j) for i in range(len(TREE)))
            gs.append(g)
            hits.append(
                ok(
                    "".join(
                        runs[name][i, j, "git", "paths"]["out"]
                        for i in range(len(TREE))
                    ),
                    g,
                )
            )
        paired = [a and b for a, b in zip(*hits)]
        items.append(
            [
                name,
                *map(sum, hits),
                sum(paired),
                sum(p and a != b for p, a, b in zip(paired, *gs)),
                seconds(
                    sum(elapsed(z) for k, z in runs[name].items() if k[2] == "git")
                ),
            ]
        )
    table("Model|Before|After|Both|Changed both|Seconds", items)
    print("""## E2 and E4 · Which evidence reaches the reader?

Qwen, 25 reference logs and 100 decisions. The write model first
labels all 300 events. Its reader sees the selected raw records and
can reject them again. The semantic row includes encoding time and
padded embedding tokens. Other retrieval uses fields or CPU text.
""")
    items = []
    access = []
    for a in MAIN + MORE + ["semantic"]:
        if a == "semantic":
            rows = [z["semantic"] for z in data["extra"][1:]]
        else:
            rows = rows_for(q, BASE, a)
        result = summary(rows, golds(BASE))
        if a == "writer":
            calls = rows_for(q, BASE, "mask")
            result[-1] = seconds(sum(map(elapsed, rows + calls)))
            result[-2] += sum(map(tokens, calls))
        if a == "semantic":
            result[-2] += sum(z["padded"] for z in rows)
        present = sum(
            len(set(z["selected"]) & set(route(case(*c), "structured", GATE)))
            for z, c in zip(rows, BASE)
        )
        items.append([a, *result, present])
        split = visibility(rows)
        ensure(split[0] == present and sum(split[1::2]) == result[0], "access")
        access.append([a, *split])
    total = sum(len(route(case(*c), "structured", GATE)) for c in BASE)
    table("Route|" + fields + f"|Current included / {total}", items)
    print("""**Where did a right answer come from?** This descriptive split
was added after looking at the first comparisons. The first pair of
columns covers questions with the current approved record in view.
The next pair covers a missing current record. An older copy or a guess
can still give the correct letter. The last pair covers keys with no
approved value in the source. A correct unknown requires no quoted value.
These groups can contain different keys across policies.
""")
    table("Route|In view|Right|Missing|Right|No approval|Right", access)
    print("""Before reading, count admitted proposals and missed approvals
across all events. Direct answer uses the last admitted value, including
any mistakes in admission. The exact table needs no model call.
""")
    gates = []
    for a in ["all", "learned", "writer", "structured"]:
        admitted = missed = right = 0
        for k in BASE:
            c = case(*k)
            state = {}
            for i, (name, v, s) in enumerate(c["rows"]):
                if a == "all":
                    accept = True
                if a == "writer":
                    accept = q[*k, "mask"]["out"][i] == "Y"
                if a == "structured":
                    accept = s == "approved"
                if a == "learned":
                    from bench import features

                    accept = (
                        sum(GATE.get(t, 0) for t in sorted(features(render(c, i)))) > 0
                    )
                admitted += accept and s != "approved"
                missed += not accept and s == "approved"
                if accept:
                    state[name] = v
            chosen = "".join(
                LABELS[c["options"].index(state[key])] if key in state else "E"
                for key in c["query"]
            )
            right += sum(ok(chosen, grade(c)))
        gates.append([a, admitted, missed, right])
    table("Gate|Invalid writes|Missed approvals|Direct right / 100", gates)
    print(
        "Exact lookup and selection over the 25 reference logs took",
        round(sum(z["ns"] for z in data["q4"] if "program" in z) / 1e6, 3),
        "ms total. The structured prompts still pay for a reader.\n",
    )
    print("""## E3 · Post-prefill storage

Qwen only. Default precision applies to the KV cache of a four-bit
model. At 1,024 prefix tokens the rows cover 80 decisions across 20
logs. At each longer length there is one operations log, four decisions.
These lengths exclude the question and response. Change counts compare
to ordinary KV on the same inputs. Changed includes wrong-to-wrong flips.
MiB report median allocated cache
before and after the question. External starts empty and rebuilds from
events. Peak is the largest MLX allocation, including shared buffers.
Process high water is cumulative. Median seconds per log charge the
shared prefix to each internal arm. Suffix time includes the first
choice. Answer time covers the next three two-token steps.
""")
    first = data["kv"][1]
    ordinary = next(z for z in first["arms"] if z["arm"] == "ordinary")
    drift = max(
        abs(x - y)
        for a, b in zip(ordinary["logits"], first["control"]["logits"], strict=True)
        for x, y in zip(a, b, strict=True)
    )
    print(
        f"The first split and unsplit ordinary passes agreed on all four letters. The maximum absolute difference across the 20 recorded menu logits was {drift:g}. A matching decision is a weaker check than numerical equality. All interventions compare against the same split baseline.\n"
    )
    for n in (1024, 2048, 4096, 8192, 16384):
        group = [z for z in data["kv"][1:] if z["size"] == n]
        gold = golds([z["case"] for z in group])
        entries = [
            {r["arm"]: r for r in z["arms"]} | {"external": z["external"]}
            for z in group
        ]
        base = "".join(z["ordinary"]["out"] for z in entries)
        items = []
        for a in ("ordinary", "eight", "four", "rolling", "pins", "mixed", "external"):
            rows = [z[a] for z in entries]
            pred = "".join(z["out"] for z in rows)

            def mids(k):
                return median(z.get(k, 0) for z in rows)

            costs = [
                elapsed(z)
                if a == "external"
                else z["convert"] + z["prefill"] + z["decode"] + h["base_ns"]
                for z, h in zip(rows, group)
            ]
            peak = max(
                max(z["peak"], 0 if a == "external" else h["base_peak"])
                for z, h in zip(rows, group)
            )
            items.append(
                [
                    a,
                    sum(ok(pred, gold)),
                    len(gold) - sum(ok(base, pred)),
                    *changes(base, pred, gold),
                    round(mids("before") / 2**20, 3),
                    round(mids("cache") / 2**20, 3),
                    round(peak / 2**20),
                    seconds(mids("convert")),
                    seconds(mids("prefill")),
                    seconds(mids("decode")),
                    seconds(median(costs)),
                ]
            )
        print(
            f"**{n:,} prefix tokens** · {len(gold)} decisions, median shared prefill {seconds(median(z['base_ns'] for z in group))} s, process high water {max(a['rss'] for z in group for a in z['arms']) / 2**30:.2f} GiB.\n"
        )
        table(
            "Method|Right|Changed|Gained|Lost|MiB before|MiB after|Peak MiB|Convert s|Suffix s|Answer s|Total s",
            items,
        )
    print("""## E5 · One change at a time

Full Qwen. Each row has 100 decisions, 25 about the planted key.
Both counts a correct answer to that key in both versions. Other flips
counts changes on the 75 unaffected questions. Accept and refuse must
change the focal answer. Every other variant preserves it.
""")
    table(
        "Variant|All right|Focal right|Focal flips|Gained|Lost|Both|Other flips",
        interference(q),
    )
    print("""## E6 · Should the reader try again?

Start with lexical retrieval, then replace all four answers on a selected
log with a full-context call. Include the discarded call. Only the
entropy switch ran conditionally in sequence. Other policies replay
the same measured alternatives without pricing the decision itself.
Net per second divides gains minus losses by extra seconds.
""")
    policy_fields = "Policy|Extra calls|Right|Gained|Lost|Seconds|Net per extra s"
    table(policy_fields, policies(data, runs))
    print(
        "Asking only the full question from the outset took",
        seconds(sum(elapsed(z) for z in rows_for(q, BASE, "full"))),
        "s. This fixed comparison avoids the first call.\n",
    )
    keys = transfer()
    before = rows_for(q, keys, "lexical")
    judge = rows_for(runs["g12"], keys, "lexical")
    after = rows_for(runs["g12"], keys, "full")
    disagree = [z["out"] != y["out"] for z, y in zip(before, judge)]
    print("""Escalation replay over 20 matched logs and 80 decisions.
Disagreement requires an extra Gemma 12B lexical opinion on every
log. Extra calls below count those opinions as well as replacements.
Prices exclude model swapping and any overlap between calls.
""")
    row = policy(before, after, disagree, golds(keys), sum(map(elapsed, judge)))
    row[0] += len(judge)
    table(
        policy_fields,
        [
            ["never", *policy(before, after, [False] * 20, golds(keys))],
            ["disagree", *row],
            ["always", *policy(before, after, [True] * 20, golds(keys))],
        ],
    )
    print("""## E7 · What survives a restart?

Cold Qwen, the 25 reference logs recoded for unseen entities relative to the demonstrations. Every policy gets the same codes. All grades
use the original answer key. Direct execution of the rule learned from
signed examples solves all 100 slots. The last row changes layout alone.
""")
    items = [
        [
            a,
            *summary(
                rows_for(runs["cold"], [(*k, "codes") for k in FAMILIES], a),
                golds(BASE),
            ),
        ]
        for a in COLD
    ]
    table(
        "Evidence|" + fields,
        items
        + [
            [
                "procedure reversed",
                *summary([z["rotated"] for z in data["extra"][1:]], golds(BASE)),
            ]
        ],
    )
    code_keys = [(*k, "codes") for k in FAMILIES]
    learned = answers(runs["cold"], code_keys, "procedure")
    print("Switching to the recovered rule on the same logs, scored per decision.\n")
    table(
        "Starting prompt|Gained|Lost",
        (
            [a, *changes(answers(runs["cold"], code_keys, a), learned, golds(BASE))]
            for a in COLD
            if a != "procedure"
        ),
    )
    print(
        f"The stored file including demonstrations, procedure and calibration used {len(serial(data['experience']).encode())} bytes. Building and saving took {data['dev'][-1]['earned_ns'] / 1e6:.3f} ms and cold reading took {data['cold'][1]['read_ns'] / 1e6:.3f} ms. Earlier verified examples were supplied.\n"
    )
    print("""## E8 · Cross-model transfer

Each route covers the same 80 decisions on two variants of ten
families. The 10 reference cases here also contribute to Qwen’s
25-family primary comparison. Rows cannot be pooled as independent.
""")
    names = ["q4", "e2", "e4", "g12"]
    table(
        "Model|Route|" + fields,
        (
            [m, a, *summary(rows_for(runs[m], keys, a), golds(keys))]
            for m in names
            for a in MAIN
        ),
    )
    print("""Hybrid minus structured, in percentage points with a descriptive
95% family bootstrap interval. Gained and lost count individual
decisions. Passing also requires no more false claims or elapsed time
than full history. Recommendation requires every row to pass.
""")
    table(
        "Panel|Δ pp|Low|High|Gained|Lost|Decision",
        [["Qwen reference", *primary(q, BASE)]]
        + [[m, *primary(runs[m], keys)] for m in names],
    )
    old = answers(q, BASE[:4], "full")
    repeat = answers(runs["cold"], BASE[:4], "full")
    print(
        f"The cold restart repeated {sum(ok(repeat, old))} of 16 decisions with identical input token hashes. This is a same-machine repeat.\n"
    )
    print("""## Additional diagnostic · one question at a time

For each reference log, compare the planted answer in a four-slot
response to that same question asked alone. The structured singleton
can request just its key. Selection of five switches is an offline
ranking with a fixed budget. Time includes acquisition of signals.
The motion probe runs a separate forward pass. The paraphrase rule
also pays for 25 alternative reads. Ties break by fixed panel order.
""")
    extras = data["extra"][1:]
    initial = [r["full"] for r in extras]
    second = [r["structured"] for r in extras]
    focal = [case(*k)["slot"] for k in BASE]
    original = "".join(truth(k)[i] for k, i in zip(BASE, focal))
    singles = "".join(z["out"] for z in initial)
    multi = "".join(z["out"][i] for i, z in zip(focal, rows_for(q, BASE, "full")))
    alt = "".join(z["alternate"]["out"] for z in extras)
    table(
        "Reading|Right / 25|Different vs single|Gained vs single|Lost vs single",
        (
            [
                a,
                sum(ok(s, original)),
                25 - sum(ok(s, singles)),
                *changes(singles, s, original),
            ]
            for a, s in [
                ("grouped", multi),
                ("single", singles),
                ("paraphrase", alt),
                ("structured", "".join(z["out"] for z in second)),
            ]
        ),
    )
    costs = {
        "movement": sum(r["motion_ns"] for r in extras),
        "paraphrase": sum(elapsed(r["alternate"]) for r in extras),
    }
    signals = {
        "movement": [r["motion"] for r in extras],
        "paraphrase": [a != b for a, b in zip(alt, singles)],
        "margin": [-risk(r)[1] for r in initial],
    }
    order = random.Random(883).sample(range(25), 25)
    signals["random"] = order
    items = []
    for label, signal in signals.items():
        chosen = sorted(range(25), key=lambda i: signal[i], reverse=True)[:5]
        items.append(
            [
                label,
                *policy(
                    initial,
                    second,
                    [i in chosen for i in range(25)],
                    original,
                    costs.get(label, 0),
                ),
            ]
        )
    table(policy_fields, items)
    print(
        "The paraphrases disagreed on",
        sum(signals["paraphrase"]),
        "of 25. The fixed five switch ranking breaks ties by panel order.\n",
    )
    print(
        f"Full alone took {seconds(sum(map(elapsed, initial)))} s, structured alone {seconds(sum(map(elapsed, second)))} s. Acquiring movement separately added {seconds(costs['movement'])} s before reading any replacement.\n"
    )
    print("""## Cost boundaries

Shared development fitting and process startup are reported separately.
The learned gate and relevance weights are fitted together once per
ordinary run. Inference time includes prompt encoding and execution.
A slower first call can affect comparisons. These measurements do not
predict production throughput or energy. No hardware was reserved.
""")
    table(
        "Run|Checkpoint|Calls|Load and warm s|Gate fit ms|Max MLX GiB",
        (
            [
                m,
                data[m][0]["run"]["model"],
                len(rows),
                seconds(data[m][0]["run"]["warm_ns"]),
                round(data[m][0]["train_ns"] / 1e6, 3),
                round(max(z["peak"] for z in rows.values()) / 2**30, 3),
            ]
            for m, rows in runs.items()
        ),
    )
    print(
        "Additional Qwen loads and warmups took",
        *[seconds(data[k][0]["meta"]["warm_ns"]) for k in ("kv", "extra")],
        "seconds for the cache and extra controls respectively.",
    )


if __name__ == "__main__":
    report(read())
