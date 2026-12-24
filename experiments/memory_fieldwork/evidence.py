"""Verify identities, controls, choice extraction and coverage without MLX."""

import gzip
import json
import math
import sys
from bench import (
    HERE,
    GIT,
    digest,
    serial,
    case,
    request,
    answer,
    render,
    all_families,
    transfer,
    VARIANTS,
    MAIN,
    MORE,
    COLD,
    factory,
    procedure_text,
    git_task,
    write_task,
    risk,
    threshold,
    frozen_book,
    code_answer,
    text,
    LABELS,
)

OUT = HERE.parents[1] / "build/memory_fieldwork"
PACK = HERE / "observations.json.gz"
STAGES = ["dev", "q4", "cold", "e2", "e4", "g12", "kv", "extra"]
SOURCE = ["bench.py", "engine.py", "run.py", "protocol.md", "changes.json"]
TREE = json.loads(GIT.read_bytes())
FAMILIES = all_families()
BASE = [(*df, "base") for df in FAMILIES]
ALL = [(*df, v) for df in FAMILIES for v in VARIANTS]
EXTRA = ["full", "alternate", "structured", "semantic", "rotated"]
GATE = factory()
PRIOR = frozen_book()
ARCHIVE = "b1473fb61de117608c5c81f6170a63c9657e24d69f334b89450b68486dfdbd49"
FILENAMES = SOURCE + [
    "decisions.md",
    "cache_protocol.md",
    "kv.py",
    "followup.md",
    "followup.py",
]


def ensure(ok, info):
    if not ok:
        raise ValueError(info)


def hashes(names):
    return {k: digest((HERE / k).read_bytes()) for k in names}


def expected(phase):
    if phase == "dev":
        return {
            (d, 0, "base", a)
            for d in range(5)
            for a in ("full", "lexical", "structured")
        }
    if phase == "cold":
        return {(*df, "codes", a) for df in FAMILIES for a in COLD} | {
            (*c, "full") for c in BASE[:4]
        }
    s = {(*c, a) for c in transfer() for a in MAIN}
    if phase == "q4":
        s.update((*c, "full") for c in ALL)
        s.update((*c, a) for c in BASE for a in MAIN + MORE + ["mask"])
    if phase in ("q4", "g12"):
        s.update((i, j, "git", "paths") for i in range(len(TREE)) for j in (0, 1))
    return s


def check_meta(meta, name):
    with (HERE.parent / "compression/raw" / f"{name}-test.jsonl").open() as fh:
        pin = json.loads(fh.readline())
    ensure(
        meta["model"] == name
        and meta["rev"] == pin["snapshot"]
        and meta["file_manifest"] == digest(serial(pin["files"])),
        "checkpoint",
    )
    ensure(
        len(set(meta["letters"].values())) == 8
        and set(meta["letters"]) == set("ABCDEYN,"),
        "letter vocabulary",
    )
    ensure(meta["warm_ns"] > 0 and meta["packages"]["mlx-lm"] == "0.32.2", "runtime")


def grade(c):
    # Independent forward scan. Only the event list and ordered questions enter.
    state = {}
    for name, value, status in c["rows"]:
        if status == "approved":
            state[name] = value
    lookup = dict(zip(c["options"], LABELS))
    result = "".join(lookup.get(state.get(k), "E") for k in c["query"])
    ensure(result == answer(c), "oracle disagreement")
    return result


def git_gold(i, j):
    data = TREE[i]
    files = set(data["before"])
    if j:
        for op, f in data["diff"]:
            if op == "A":
                files.add(f)
            if op == "D":
                files.discard(f)
        ensure(files.intersection(data["keys"]) == set(data["after"]), "Git postimage")
    return "".join("Y" if f in files else "N" for f in data["keys"])


def check_logits(z, letters=LABELS, n=4):
    ensure(len(z["logits"]) == n and len(z["out"]) == n, "incomplete response")
    for x, values in zip(z["out"], z["logits"], strict=True):
        ensure(
            len(values) == len(letters) and all(map(math.isfinite, values)),
            "menu length",
        )
        ensure(x == letters[values.index(max(values))], "wrong decoded choice")
    ensure(min(z[k] for k in ["prefill", "cache", "decode"]) > 0, "missing resources")


def check_call(z, prompt, ids=None, menu=LABELS, n=4):
    check_logits(z, menu, n)
    ensure(z["prompt"] == digest(prompt), "wrong input")
    ensure(z.get("selected") == ids, "wrong record")
    ensure(
        z["ns"] >= z["prefill"] + z["decode"]
        and z["tokens"] > 0
        and z["peak"] > 0
        and z.get("prep", 0) >= 0,
        "time or storage",
    )
    ensure(len(z["ids"]) == 64, "missing token hash")


def phase_data(phase, entries, experience, gate=GATE):
    h = entries[0]
    check_meta(h["run"], "q4" if phase in ("q4", "cold", "dev") else phase)
    ensure(
        h["phase"] == phase
        and h["sources"] == hashes(SOURCE)
        and h["gate"] == digest(serial(gate))
        and h["train_ns"] > 0,
        "source or gate drift",
    )
    rows = {}
    actions = {}
    program = {}
    for z in entries[1:]:
        if "experience" in z:
            ensure(z["experience"] == digest(serial(experience)), "experience drift")
            continue
        if "program" in z or "trigger" in z:
            ref = z.get("program", z.get("trigger"))
            d, f, out = ref
            dest = program if "program" in z else actions
            ensure((d, f) not in dest and z["ns"] > 0, "duplicate action")
            dest[d, f] = z
            if dest is program:
                ensure(out == grade(case(d, f, "base")), "exact table")
            else:
                ensure(
                    out
                    == (
                        risk(rows[d, f, "base", "lexical"])[0]
                        >= experience["threshold"]
                    ),
                    "gate readout",
                )
            continue
        key = tuple(z["key"])
        ensure(key not in rows, "duplicate trial")
        rows[key] = z
        d, f, v, a = key
        if v == "git":
            check_call(z, git_task(TREE[d], bool(f)), menu="YN")
            git_gold(d, f)
            continue
        c = case(d, f, "base" if v == "codes" else v)
        grade(c)
        if v == "codes":
            hist = PRIOR[str(d)]
            ensure(code_answer(c, hist["rules"]) == grade(c), "code learning")
            check_call(z, procedure_text(c, a, hist["rules"], hist["demos"]))
        elif a == "mask":
            check_call(z, write_task(c), menu="YN", n=12)
        else:
            mask = rows[d, f, v, "mask"]["out"] if a == "writer" else None
            check_call(z, *request(c, a, gate, mask))
    ensure(set(rows) == expected(phase), "schedule " + phase)
    ensure(
        sum("experience" in z for z in entries) == int(phase in ("dev", "q4", "cold")),
        "missing prior",
    )
    targets = set(FAMILIES) if phase == "q4" else set()
    ensure(set(program) == set(actions) == targets, "program coverage")
    if phase == "q4":
        for i, z in enumerate(entries):
            if "trigger" in z:
                d, f, fire = z["trigger"]
                ensure(
                    entries[i - 1]["key"] == [d, f, "base", "lexical"],
                    "trigger ordering",
                )
                if fire:
                    ensure(
                        entries[i + 1]["key"] == [d, f, "base", "full"],
                        "online execution",
                    )
    return rows


def verify_extra(entries, experience):
    h = entries[0]
    check_meta(h["meta"], "q4")
    ensure(
        h["source"] == hashes(["followup.py"])["followup.py"]
        and h["experience"] == digest(serial(experience)),
        "extra source",
    )
    ensure([(r["d"], r["f"]) for r in entries[1:]] == FAMILIES, "extra rows")
    for z in entries[1:]:
        d, f = z["d"], z["f"]
        c = case(d, f, "base")
        q = dict(c, query=[c["query"][c["slot"]]])
        for arm in EXTRA[:3]:
            prompt, ids = request(
                q, "structured" if arm == "structured" else "full", {}
            )
            prompt = prompt.replace(
                "Give four letters separated by commas.", "Reply with one letter."
            )
            if arm == "alternate":
                prompt = prompt.replace(
                    "Select the current", "After all decisions, give the effective"
                ).replace("for each, in order", "for this item")
            check_call(z[arm], prompt, ids, n=1)
        ensure(0 <= z["motion"] <= 2.001 and z["motion_ns"] > 0, "movement")
        s = z["semantic"]
        ensure(
            len(s["scores"]) == 12
            and all(-1.001 <= x <= 1.001 for x in s["scores"])
            and s["padded"] >= s["encode_tokens"] > 0,
            "bad similarity",
        )
        ids = sorted(sorted(range(12), key=lambda i: (s["scores"][i], i))[-4:])
        check_call(s, text(c, "\n".join(render(c, i) for i in ids)), ids)
        hist = PRIOR[str(d)]
        check_call(
            z["rotated"],
            procedure_text(
                case(d, f, "reverse"), "procedure", hist["rules"], hist["demos"]
            ),
        )


def verify_kv(entries):
    h = entries[0]
    check_meta(h["meta"], "q4")
    ensure(
        h["inputs"] == ARCHIVE
        and h["engine"] == digest((HERE / "engine.py").read_bytes())
        and h["source"] == digest((HERE / "kv.py").read_bytes()),
        "KV code",
    )
    target = (3, 1, "base")
    todo = (
        [(1024, target)]
        + [(1024, t) for t in transfer() if t != target]
        + [(n, target) for n in (2048, 4096, 8192, 16384)]
    )
    ensure([(z["size"], tuple(z["case"])) for z in entries[1:]] == todo, "KV coverage")
    for i, z in enumerate(entries[1:]):
        length = z["size"]
        cost = 36 * 8 * 128 * 2 * 2
        sizes = {
            "ordinary": length * cost,
            "four": length * cost * 9 // 32,
            "eight": length * cost * 17 // 32,
            "rolling": 512 * cost,
            "pins": 512 * cost,
            "mixed": (length - 256) * cost * 9 // 32 + 256 * cost,
        }
        ensure(
            len(z["arms"]) == len(sizes)
            and {r["arm"] for r in z["arms"]} == set(sizes),
            "missing KV",
        )
        ensure(
            len(z["tokens"]) == 64 and z["base_ns"] > 0 and 0 < z["question"] < 240,
            "KV input",
        )
        for r in z["arms"]:
            check_logits(r)
            a = r["arm"]
            # MLX appends in 256-token chunks, except in fixed windows.
            delta = dict(eight=17, four=9, pins=0, rolling=0).get(a, 32)
            ensure(
                r["cache"] == sizes[a] + 256 * cost * delta // 32
                and r["before"] == sizes[a]
                and r["convert"] > 0
                and r["peak"] > 0
                and r["rss"] > 0,
                "KV payload",
            )
            ensure(
                (a == "pins" and 48 <= r["pinned"] <= 256)
                or (a != "pins" and r["pinned"] == 0),
                "retention",
            )
            if i == 0 and a == "ordinary":
                check_logits(z["control"])
                ensure(r["out"] == z["control"]["out"], "KV split")
        check_call(z["external"], *request(case(*z["case"]), "structured", {}))


def verify(data):
    ensure(
        set(data) == set(STAGES + ["experience", "sources", "gate"])
        and data["sources"] == hashes(FILENAMES),
        "archive coverage",
    )
    exp = data["experience"]
    ensure(serial(exp["memory"]) == serial(PRIOR), "incorrect lesson")
    # A different libm can change the last bits of fitted log weights.
    gate = data["gate"]
    ensure(set(gate) == set(GATE), "gate features")
    for k, expected_weight in GATE.items():
        actual, expected_values = (
            (gate[k], expected_weight)
            if k == "_ranking"
            else ([gate[k]], [expected_weight])
        )
        ensure(
            len(actual) == len(expected_values)
            and all(
                math.isclose(x, y, rel_tol=1e-12, abs_tol=1e-12)
                for x, y in zip(actual, expected_values)
            ),
            "gate fit",
        )
    runs = {stage: phase_data(stage, data[stage], exp, gate) for stage in STAGES[:6]}
    ensure(
        math.isclose(
            threshold([z for k, z in runs["dev"].items() if k[-1] == "lexical"]),
            exp["threshold"],
            rel_tol=1e-12,
        ),
        "calibration drift",
    )
    verify_kv(data["kv"])
    verify_extra(data["extra"], exp)
    for k, z in runs["cold"].items():
        if k[-1] == "full":
            ensure(z["ids"] == runs["q4"][k]["ids"], "repeat identity")
    return runs


def collect():
    data = {
        k: [json.loads(s) for s in (OUT / (k + ".jsonl")).read_text().splitlines()]
        for k in STAGES
    }
    data["experience"] = json.loads((OUT / "experience.json").read_bytes())
    data["gate"] = GATE
    data["sources"] = hashes(FILENAMES)
    return data


def read():
    blob = PACK.read_bytes()
    ensure(
        digest(blob) == (HERE / "observations.sha256").read_text().split()[0],
        "checksum",
    )
    return json.loads(gzip.decompress(blob))


def pack():
    ensure(not PACK.exists(), "archive already exists")
    data = collect()
    verify(data)
    blob = gzip.compress(serial(data).encode(), mtime=0)
    ensure(len(blob) < 12 * 2**20, "archive too large")
    PACK.write_bytes(blob)
    (HERE / "observations.sha256").write_text(digest(blob) + "  " + PACK.name + "\n")


if __name__ == "__main__":
    if "--pack" in sys.argv:
        pack()
    data = read()
    runs = verify(data)
    if "--trees" in sys.argv:
        from bench import histories

        ensure(histories() == TREE, "tree provenance")
        import subprocess

        ensure(
            digest(
                subprocess.check_output(
                    ["git", "show", "a68eaa929:products/evidence_passages.json"],
                    cwd=HERE,
                )
            )
            == ARCHIVE,
            "archive provenance",
        )
    print(
        "Verified",
        {k: len(v) for k, v in runs.items()},
        len(data["kv"]) - 1,
        "cache probes and",
        len(data["extra"]) - 1,
        "follow-ups",
    )
