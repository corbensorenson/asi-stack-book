"""Generate handoffs. Only the scorer calls the reverse lookup."""

from pathlib import Path
import json
import random
import hashlib
import subprocess
import re
import math
from collections import Counter

HERE = Path(__file__).resolve().parent
GIT = HERE / "changes.json"
DOMAINS = [
    (
        "Software",
        "release branch",
        "checkout search exports catalog billing profile".split(),
        ["stable", "canary", "preview", "legacy"],
    ),
    (
        "Research",
        "validated sample size",
        "census recall matching dialogue forecasting planning".split(),
        ["120", "240", "360", "480"],
    ),
    (
        "Projects",
        "review day",
        "accessibility procurement logistics training reporting integration".split(),
        ["Monday", "Tuesday", "Thursday", "Friday"],
    ),
    (
        "Operations",
        "timeout in seconds",
        "gateway checkout search worker archive ingest".split(),
        ["15", "30", "45", "60"],
    ),
    (
        "Conversation",
        "preferred contact channel",
        "invoices reminders receipts renewals updates alerts".split(),
        ["phone", "email", "text", "post"],
    ),
]
LABELS = "ABCDE"
VERBS = ["approved", "rejected", "pending"]
VARIANTS = "base other accept refuse near repeat similar reverse same pending".split()
REFS = "b164a01bd 2cfa4aacc c5f2bf26a e51c4e632 230a600b8 5afe8025b 80052023d ad7aa5df8 fe639b752".split()


def digest(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()


def serial(d):
    return json.dumps(
        d, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )


def git(*args):
    return subprocess.check_output(
        ["git", *args], cwd=HERE.parents[1], text=True
    ).splitlines()


def histories():
    records = []
    for rev in REFS:
        sha = git("rev-parse", rev)[0]
        old, new = [
            set(git("ls-tree", "-r", "--name-only", s, "--", "chapters"))
            for s in (sha + "^", sha)
        ]
        diff = [
            s.split("\t")
            for s in git(
                "diff",
                "--name-status",
                "--no-renames",
                sha + "^",
                sha,
                "--",
                "chapters",
            )
        ]
        deleted = next(f for op, f in diff if op == "D" and f.endswith(".qmd"))
        added = deleted[:-3] + "html"
        assert ["A", added] in diff
        changed = next(f for op, f in diff if op == "M" and f.endswith(".qmd"))
        absent = changed[:-3] + "html"
        assert absent not in new | old
        keys = [deleted, added, changed, absent]
        random.Random(sha).shuffle(keys)
        record = dict(
            sha=sha,
            keys=keys,
            diff=diff,
            before=[f for f in keys if f in old],
            after=[f for f in keys if f in new],
        )
        records.append(record)
    return records


def tidy(f):
    return f.removeprefix("chapters/")


def git_task(r, after):
    initial = " ".join(tidy(x) for x in r["before"])
    change = "\n".join(op + " " + tidy(x) for op, x in r["diff"])
    q = "\n".join(tidy(x) for x in r["keys"])
    when = "AFTER" if after else "BEFORE"
    return f"""Repository migration. Among the four queried paths, only these existed before the patch:
{initial}
Patch (D delete, A add, M modify)
{change}
Which files exist {when} the patch? Check these exact filenames in order:
{q}
Answer with four letters, Y for present or N for absent."""


def case(domain, family, variant):
    title, field, names, values = DOMAINS[domain]
    rng = random.Random(624000 + 100 * domain + family)
    names = names.copy()
    rng.shuffle(names)
    site = ("Aspen", "Birch", "Coral", "Dune", "Elm", "Fir")[family]
    keys = [site + " " + n for n in names]
    a, b, c, d, x, y = keys
    values = values.copy()
    rng.shuffle(values)
    w, z, t, u = values
    alt = ["rejected", "pending"][(family + domain) % 2]
    rows = [
        (a, w, "approved"),
        (b, t, "approved"),
        (d, z, "approved"),
        (c, u, alt),
        (a, z, "rejected" if variant == "refuse" else "approved"),
        (x, u, "approved"),
        (b, w, "pending"),
        (y, t, "rejected"),
        (d, t, "approved"),
        (x, z, "rejected"),
        (y, u, "pending"),
        (a, t, "rejected"),
    ]
    if (domain + family) % 2:
        rows[3] = (c, u, "approved")
    if variant == "near":
        rows[4], rows[10] = rows[10], rows[4]
    if variant == "other":
        rows[-1] = (x, t, "rejected")
    if variant == "accept":
        rows[-1] = (a, t, "approved")
    if variant == "pending":
        rows[-1] = (a, t, "pending")
    if variant == "similar":
        rows[-1] = (a + " backup", t, "rejected")
    if variant == "same":
        rows[-1] = (a, z, "rejected")
    if variant == "repeat":
        rows[7] = rows[9] = rows[-1]
    # Vary the initial and distractor records without changing the planted events.
    first = rows[:4]
    rng.shuffle(first)
    rows[:4] = first
    options = values.copy()
    rng.shuffle(options)
    query = [a, b, c, d]
    rng.shuffle(query)
    return dict(
        domain=domain,
        family=family,
        variant=variant,
        title=title,
        field=field,
        rows=rows,
        query=query,
        options=options,
        slot=query.index(a),
    )


def answer(c):
    return "".join(
        "E"
        if (
            v := next(
                (v for k, v, s in reversed(c["rows"]) if k == q and s == "approved"),
                None,
            )
        )
        is None
        else LABELS[c["options"].index(v)]
        for q in c["query"]
    )


def render(c, i, code=None):
    k, v, s = c["rows"][i]
    if code:
        s = code[s]
    if c["variant"] == "reverse":
        return f"{v} for {k} ({s})"
    return f"{k} ({s}) {v}"


def text(c, lines, extra="", coded=False):
    menu = " ".join(f"{k}={v}" for k, v in zip(LABELS, c["options"]))
    scope = (
        "Only approved entries take effect. Rejected or pending entries never replace a value."
        if not coded
        else "Use prior audit decisions to interpret the local codes. Only accepted writes count."
    )
    return f"""{c["title"]} log. Track {c["field"]}. {scope} Use the latest valid value for each exact name. E means no valid record.
{extra}Oldest first
{lines}
{menu} E=unknown
Select the current {c["field"]} for each, in order:
{chr(10).join(c["query"])}
Give four letters separated by commas."""


def write_task(c):
    return (
        "For each change write Y if approved, N if rejected or pending. Give one letter per line of the log, in order, comma separated.\n"
        + "\n".join(render(c, i) for i in range(len(c["rows"])))
    )


def features(line):
    return set(re.findall("[a-z]+", line.lower()))


def learn():
    # Bernoulli evidence for an approved write, from independent development logs.
    counts = [Counter(), Counter()]
    n = [0, 0]
    for d in range(5):
        for v in VARIANTS:
            c = case(d, 0, v)
            for i, (_, _, s) in enumerate(c["rows"]):
                a = int(s == "approved")
                counts[a].update(features(render(c, i)))
                n[a] += 1
    return {
        t: math.log((counts[1][t] + 1) / (n[1] + 2))
        - math.log((counts[0][t] + 1) / (n[0] + 2))
        for t in sorted(set.union(*map(set, counts)))
    }


def route(c, arm, gate, mask=None):
    rows = c["rows"]
    ids = list(range(len(rows)))
    names = c["query"]

    def score(i):
        return sum(gate.get(t, 0) for t in sorted(features(render(c, i))))

    if arm == "full":
        return ids
    if arm == "empty":
        return []
    if arm == "recent":
        return ids[-4:]
    if arm == "concept":
        # Recognize the entity, group mentions and retrieve one per requested concept.
        return sorted(max(i for i in ids if rows[i][0] == k) for k in names)
    if arm == "lexical":
        bag = set().union(*(features(k) for k in names))

        def rank(i):
            tokens = features(render(c, i))
            return (len(bag & tokens), i)

        return sorted(sorted(ids, key=rank)[-4:])
    table = {}
    for i, (k, _, s) in enumerate(rows):
        if arm == "learned":
            ok = score(i) > 0
        elif arm == "writer":
            ok = mask[i] == "Y"
        elif arm == "latest":
            ok = True
        else:
            ok = s == "approved"
        if ok:
            table[k] = i
    chosen = set(table.values())
    if arm in ("ranked", "hybrid"):
        # Query similarity first. Fit the secondary ordering from past log text.
        chosen = set(
            sorted(chosen, key=lambda i: (closest(c, gate, i), i), reverse=True)[:3]
        )
        if arm == "hybrid":
            chosen.update(ids[-3:])
    else:
        chosen = {i for i in chosen if rows[i][0] in names}
    if arm == "augmented":
        chosen.update(ids[-3:])
    return sorted(chosen)


def direct(c, ids):
    seen = {}
    for i in ids:
        k, v, s = c["rows"][i]
        seen[k] = LABELS[c["options"].index(v)]
    return "".join(seen.get(k, "E") for k in c["query"])


def request(c, arm, gate, mask=None):
    ids = route(c, arm, gate, mask)
    lines = "\n".join(render(c, i) for i in ids) or "(no records)"
    return text(c, lines), ids


def family(d, f):
    return str(d) + str(f)


def all_families(dev=False):
    return [(d, f) for f in ([0] if dev else range(1, 6)) for d in range(5)]


def transfer():
    return [(d, f, v) for d, f in all_families() if f <= 2 for v in ("base", "other")]


def risk(rec):
    entropy = []
    margin = []
    for scores in rec["logits"]:
        weights = [math.exp(s - max(scores)) for s in scores]
        probs = sorted((v / sum(weights) for v in weights), reverse=True)
        entropy.append(-sum(p * math.log(p) for p in probs if p))
        margin.append(probs[0] - probs[1])
    return max(entropy), min(margin)


def procedure(d):
    # A different local status vocabulary per setting. Learn it from signed outcomes.
    codes = ["opal", "slate", "cedar", "moss", "amber"]
    random.Random(2340 + d).shuffle(codes)
    mapping = dict(zip(VERBS, codes))
    training = case(d, 0, "base")
    demos = []
    for i, (k, v, status) in enumerate(training["rows"]):
        demos.append(
            (render(training, i, mapping), mapping[status], status == "approved")
        )
    return mapping, demos


def induce(demos):
    book = {}
    for line, tag, accepted in demos:
        assert tag in line and book.setdefault(tag, accepted) == accepted
    return book


def procedure_text(c, arm, book, demos):
    code, _ = procedure(c["domain"])
    lines = "\n".join(render(c, i, code) for i in range(len(c["rows"])))
    extra = ""

    def show(sub):
        return (
            "Earlier audited writes\n"
            + "\n".join(
                f"{line} => " + ("keep" if ok else "skip") for line, tag, ok in sub
            )
            + "\n"
        )

    if arm == "transcript":
        extra = show(demos)
    if arm == "retrieve":
        bag = features(lines)
        sub = sorted(demos, key=lambda r: len(bag & features(r[0])), reverse=True)[:3]
        extra = show(sub)
    if arm in ("procedure", "shuffle"):
        rules = dict(book)
        if arm == "shuffle":
            tags = sorted(book)
            rules = {k: book[tags[i - 1]] for i, k in enumerate(tags)}
        extra = (
            "Prior audit rule: "
            + ", ".join(
                tag + (" means keep" if ok else " means skip")
                for tag, ok in sorted(rules.items())
            )
            + ".\n"
        )
    return text(c, lines, extra, True)


MAIN = ["full", "structured", "lexical", "hybrid"]
MORE = ["empty", "recent", "concept", "ranked", "augmented", "learned", "writer"]
COLD = ["none", "transcript", "retrieve", "procedure", "shuffle"]


def factory():
    model = learn()
    # Fit a linear query-relevance rule from all 600 development events.
    w = [0.0] * 4
    docs = [case(d, 0, v) for d in range(5) for v in VARIANTS]
    for _ in range(8):
        for c in docs:
            required = set(route(c, "structured", model))
            for i in range(len(c["rows"])):
                x = affinity(c, i)
                err = (i in required) - 1 / (
                    1 + math.exp(-sum(u * v for u, v in zip(x, w)))
                )
                w = [u + 0.035 * err * v for u, v in zip(w, x)]
    model["_ranking"] = w
    return model


def affinity(c, i):
    k, _, s = c["rows"][i]
    return [1, int(k in c["query"]), int(s == "approved"), i / len(c["rows"])]


def closest(c, gate, i):
    return sum(u * v for u, v in zip(affinity(c, i), gate["_ranking"]))


def frozen_book():
    out = {}
    for d in range(5):
        _, demos = procedure(d)
        out[str(d)] = dict(demos=demos, rules=induce(demos))
    return out


def code_answer(c, book):
    mapping, _ = procedure(c["domain"])
    return direct(c, [i for i, (_, _, s) in enumerate(c["rows"]) if book[mapping[s]]])


def threshold(dev):
    return sorted(risk(r)[0] for r in dev)[-2]
