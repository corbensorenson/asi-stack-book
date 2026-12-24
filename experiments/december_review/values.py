"""Rebuild prompts, run offline batched completions and grade by keyed value."""

import sys, json, random, re, time, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "memory_fieldwork"))
from bench import (
    case,
    request,
    procedure_text,
    factory,
    frozen_book,
    serial,
    digest,
    MAIN,
    COLD,
)
from evidence import BASE, grade, transfer


def log(k):
    d, f, v = k
    c = case(d, f, "base" if v in ["fresh", "code"] else v)
    if v == "fresh":
        rand = random.Random(8871 + d + 100 * f)
        rename = lambda n: "Nova" + str(f) + " " + n.split(" ", 1)[1]
        vs = c["options"]
        mapping = dict(zip(vs, vs[1:] + vs[:1]))
        c["rows"] = [(rename(name), mapping[value], s) for name, value, s in c["rows"]]
        c["query"] = list(map(rename, c["query"]))
        rand.shuffle(c["query"])
    return c


GATE = factory()
PRIOR = frozen_book()


def natural(prompt, c):
    menu = " ".join(f"{k}={v}" for k, v in zip("ABCD", c["options"])) + " E=unknown"
    for a, b in [
        (menu, "Possible answers: " + ", ".join(sorted(c["options"])) + ", unknown"),
        ("E means no valid record.", "Answer unknown if there is no valid record."),
        (
            "Give four letters separated by commas.",
            "Reply with four lines, each exactly: name = value",
        ),
    ]:
        assert a in prompt
        prompt = prompt.replace(a, b)
    return prompt


def prompt(key):
    d, f, v, a = key
    c = log(key[:3])
    if v == "code":
        hist = PRIOR[str(d)]
        p = procedure_text(c, a, hist["rules"], hist["demos"])
    else:
        p = request(c, a, GATE)[0]
    return natural(p, c)


def canon(s):
    return " ".join(s.strip().casefold().split())


def grade_values(c, raw):
    got = []
    for key in c["query"]:
        hits = []
        for line in raw.splitlines():
            left, sep, right = line.partition("=")
            if canon(left) == canon(key) and sep:
                hits.append(canon(right))
        valid = [canon(v) for v in c["options"]] + ["unknown"]
        got.append(
            "ABCDE"[valid.index(hits[0])]
            if len(hits) == 1 and hits[0] in valid
            else "?"
        )
    return "".join(got)


def schedule(name):
    jobs = [(*k, a) for k in transfer() for a in MAIN]
    if name == "q4":
        jobs.extend((*k, a) for k in BASE if k not in transfer() for a in MAIN)
        jobs.extend((d, f, "accept", "full") for d, f, v in BASE)
        jobs.extend((d, f, "code", a) for d, f, v in BASE for a in COLD)
    jobs.extend(
        (d, f, "fresh", a) for d, f, v in BASE for a in ["full", "structured", "hybrid"]
    )
    return jobs


def guard():
    folder = HERE.parents[1] / "build/dec24-work"
    folder.mkdir(exist_ok=True, parents=True)
    assert shutil.disk_usage(folder).free > 20 * 2**30
    assert sum(p.stat().st_size for p in folder.rglob("*") if p.is_file()) < 400 * 2**20
    return folder


def run(name):
    import engine
    from mlx_lm import batch_generate, generate

    engine.OUT = guard()
    r = engine.Runner(name)

    def encode(k):
        seq = r.encode(prompt(k))
        return seq if isinstance(seq, list) else seq["input_ids"]

    dest = guard() / (name + ".jsonl")
    keys = sorted(schedule(name), key=lambda k: len(encode(k)))
    previous = []
    if dest.exists():
        previous = [json.loads(t) for t in dest.read_text().splitlines()]
        assert [tuple(z["key"]) for z in previous[1:]] == keys[: len(previous) - 1]
        assert previous[0]["source"] == digest(Path(__file__).read_bytes())
    step = 6 if name == "g12" else 10
    with dest.open("a") as file:
        if not previous:
            print(
                serial(dict(meta=r.meta, source=digest(Path(__file__).read_bytes()))),
                file=file,
                flush=True,
            )
        for i in range(max(0, len(previous) - 1), len(keys), step):
            guard()
            group = keys[i : i + step]
            ids = [encode(k) for k in group]
            tic = time.perf_counter()
            mode = "batch"
            try:
                res = batch_generate(
                    r.model, r.tok, ids, max_tokens=120, return_token_ids=True
                )
                raw = res.texts
                tokens = list(map(len, res.token_ids))
            except (ValueError, TypeError, AttributeError, NotImplementedError) as exc:
                print(type(exc).__name__, str(exc)[:136], flush=True)
                mode = "single"
                raw = [
                    generate(r.model, r.tok, prompt=s, max_tokens=120, verbose=False)
                    for s in ids
                ]
                tokens = [len(r.tok.encode(t, add_special_tokens=False)) for t in raw]
            dt = time.perf_counter() - tic
            for k, reply, n in zip(group, raw, tokens, strict=True):
                print(
                    serial(
                        dict(
                            key=k,
                            raw=reply,
                            tokens=n,
                            mode=mode,
                            batch=i,
                            seconds=round(dt, 5),
                            input=digest(prompt(k)),
                        )
                    ),
                    file=file,
                    flush=True,
                )
            print(name, i + len(group), len(keys), mode, round(dt, 1), flush=True)


if __name__ == "__main__":
    run(sys.argv[1])
