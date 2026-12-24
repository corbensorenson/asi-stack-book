"""Direct offline calls, one checkpoint at a time. No score is used to route."""

import sys
import json
import random
from engine import Runner, guard, OUT, clock
from bench import (
    HERE,
    GIT,
    serial,
    digest,
    case,
    request,
    write_task,
    git_task,
    procedure_text,
    all_families,
    transfer,
    MAIN,
    MORE,
    COLD,
    VARIANTS,
    threshold,
    risk,
    factory,
    frozen_book,
    route,
    direct,
)

SOURCES = ["bench.py", "engine.py", "run.py", "protocol.md", "changes.json"]


def run(phase):
    name = "q4" if phase in ("cold", "dev") else phase
    dest = OUT / (phase + ".jsonl")
    guard()
    if dest.exists():
        raise FileExistsError(dest)
    r = Runner(name)
    start = clock()
    gate = factory()
    train_ns = clock() - start
    meta = dict(
        phase=phase,
        run=r.meta,
        train_ns=train_ns,
        gate=digest(serial(gate)),
        sources={k: digest((HERE / k).read_bytes()) for k in SOURCES},
    )
    with dest.open("x") as f:

        def record(data):
            print(serial(data), file=f, flush=True)

        record(meta)
        count = 0

        def call(key, prompt, prep=0, ids=None, n=4, menu="ABCDE"):
            nonlocal count
            result = r.call(prompt, n=n, menu=menu)
            result.update(key=key, prep=prep, selected=ids)
            record(result)
            count += 1
            if count % 10 == 0:
                print(phase, count, key, round(result["ns"] / 1e9, 2), flush=True)
            return result

        def ask(c, arm, mask=None):
            tick = clock()
            prompt, ids = request(c, arm, gate, mask)
            return call(
                [c["domain"], c["family"], c["variant"], arm],
                prompt,
                clock() - tick,
                ids,
            )

        if phase == "dev":
            dev = []
            for d, _ in all_families(True):
                c = case(d, 0, "base")
                dev.append(ask(c, "lexical"))
                ask(c, "structured")
                ask(c, "full")
            start = clock()
            memory = frozen_book()
            (OUT / "experience.json").write_text(
                serial(dict(threshold=threshold(dev), memory=memory))
            )
            record(
                dict(
                    earned_ns=clock() - start,
                    experience=digest((OUT / "experience.json").read_bytes()),
                )
            )
            return
        if phase in ("cold", "q4"):
            tick = clock()
            raw = (OUT / "experience.json").read_bytes()
            prior = json.loads(raw)
            record(dict(read_ns=clock() - tick, experience=digest(raw)))
        if phase == "cold":
            for d, fam in all_families()[:4]:
                ask(case(d, fam, "base"), "full")
            for d, fam in all_families():
                c = case(d, fam, "base")
                history = prior["memory"][str(d)]
                order = COLD.copy()
                random.Random(42 * d + fam).shuffle(order)
                for arm in order:
                    tick = clock()
                    prompt = procedure_text(c, arm, history["rules"], history["demos"])
                    call([d, fam, "codes", arm], prompt, clock() - tick)
            return
        if phase == "q4":
            for d, fam in all_families():
                c = case(d, fam, "base")
                tick = clock()
                program = direct(c, route(c, "structured", gate))
                record(dict(program=[d, fam, program], ns=clock() - tick))
                first = ask(c, "lexical")
                tick = clock()
                expand = risk(first)[0] >= prior["threshold"]
                record(dict(trigger=[d, fam, expand], ns=clock() - tick))
                if expand:
                    ask(c, "full")
                order = [
                    k
                    for k in MAIN + MORE
                    if k != "lexical" and not (expand and k == "full")
                ]
                random.Random(201 + d * 10 + fam).shuffle(order)
                for arm in order:
                    mask = None
                    if arm == "writer":
                        tick = clock()
                        prompt = write_task(c)
                        mask = call(
                            [d, fam, "base", "mask"],
                            prompt,
                            clock() - tick,
                            n=len(c["rows"]),
                            menu="YN",
                        )["out"]
                    ask(c, arm, mask)
            for d, fam in all_families():
                for v in VARIANTS[1:]:
                    c = case(d, fam, v)
                    ask(c, "full")
                    if v == "other" and fam <= 2:
                        for arm in MAIN[1:]:
                            ask(c, arm)
        else:
            for d, fam, v in transfer():
                c = case(d, fam, v)
                order = MAIN.copy()
                random.Random(201 + d * 10 + fam).shuffle(order)
                for arm in order:
                    ask(c, arm)
        if phase in ("q4", "g12"):
            for i, recording in enumerate(json.loads(GIT.read_text())):
                for after in (False, True):
                    call(
                        [i, int(after), "git", "paths"],
                        git_task(recording, after),
                        menu="YN",
                    )
        print(phase, count, "done", flush=True)


if __name__ == "__main__":
    run(sys.argv[1])
