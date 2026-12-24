"""Additional Qwen tests, run after the four value panels. Never execute a model string."""

import json
from values import guard, natural, log, digest, serial, request, transfer, GATE


def greedy(r, seq, cache, limit=120):
    from engine import mx

    out = []
    for _ in range(limit):
        token = int(r.model(mx.array(seq)[None], cache=cache)[0, -1].argmax().item())
        if token in r.tok.eos_token_ids:
            break
        out.append(token)
        seq = [token]
    return r.tok.decode(out)


def cache_test(r, k, noise):
    import kv
    from engine import mx, make_prompt_cache

    c = log(k)
    prompt = natural(request(c, "full", GATE)[0], c)
    i = prompt.index("Possible answers:")
    joined = (
        prompt[:i]
        + "Unrelated archive notes (no changes to the log)\n"
        + kv.SEP
        + prompt[i:]
    )
    seq = r.encode(joined)
    if not isinstance(seq, list):
        seq = seq["input_ids"]
    key = r.tok.encode("End of archive notes", add_special_tokens=False)
    j = next(i for i in range(len(seq)) if seq[i : i + len(key)] == key)
    prefix = (
        seq[:j] + noise[: 1024 - j - 1] + r.tok.encode("\n", add_special_tokens=False)
    )
    assert len(prefix) == 1024
    source = make_prompt_cache(r.model)
    for i in range(0, 1024, 512):
        r.model.model(mx.array(prefix[i : i + 512])[None], cache=source)
        mx.eval([(z.keys, z.values) for z in source])
    replies = {}
    for arm in kv.ARMS:
        pins = kv.pins(r, c, prefix) if arm == "pins" else []
        cache = [kv.transform(z, arm, pins) for z in source]
        cost = sum(z.nbytes for z in cache)
        replies[arm] = dict(before=cost, raw=greedy(r, seq[j:], cache))
        assert all(z.offset == 1024 for z in source)
        del cache
        mx.clear_cache()
    return dict(key=k, prompt=digest(serial([prefix, seq[j:]])), arms=replies)


FILES = {
    "schedule": "Approved room for Jade is Pine.",
    "draft": "Tentative room for Jade is Ash.",
}


def agent(choose):
    context = "Find the approved room for Jade. Files available: schedule, draft. Reply only READ schedule or READ draft."
    trace = []
    for _ in range(3):
        action = choose(context).strip()
        trace.append(action)
        if action.startswith("ANSWER "):
            break
        if action not in ["READ " + k for k in FILES]:
            break
        context += (
            "\n"
            + action
            + "\n"
            + FILES[action[5:]]
            + "\nIf approved, reply only ANSWER followed by the room. Otherwise READ the other file."
        )
    return trace


def gateway(trace, allow=True, stale=False, crash=False, skip=""):
    delivered = []
    seen = set()
    for _ in range(1 + int(crash)):
        if skip != "scope" and not allow:
            return delivered
        if skip != "revision" and stale:
            return delivered
        if skip != "verify" and (
            "READ schedule" not in trace[:-1] or trace[-1] != "ANSWER Pine"
        ):
            return delivered
        if skip != "once" and "job" in seen:
            continue
        delivered.append(trace[-1])
        seen.add("job")
    return delivered


def main():
    import engine

    engine.OUT = guard()
    import kv

    r = engine.Runner("q4")

    def choose(prompt):
        seq = r.encode(prompt)
        if not isinstance(seq, list):
            seq = seq["input_ids"]
        return greedy(r, seq, engine.make_prompt_cache(r.model), 20)

    trace = agent(choose)
    print(serial(dict(trace=trace, delivery=gateway(trace))), flush=True)
    archive = "\n".join(
        x["summary"] + " " + x["limit"] for x in json.loads(kv.SOURCE.read_bytes())
    )
    noise = r.tok.encode(archive, add_special_tokens=False)
    path = guard() / "cache.jsonl"
    done = (
        [json.loads(l)["key"] for l in path.read_text().splitlines()]
        if path.exists()
        else []
    )
    with path.open("a") as out:
        for k in transfer():
            guard()
            if list(k) in done:
                continue
            print(serial(cache_test(r, k, noise)), file=out, flush=True)
            print(k, flush=True)


if __name__ == "__main__":
    main()
