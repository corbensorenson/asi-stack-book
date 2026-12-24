"""Optional costs of a single question, agreement and an embedding index."""

import json
from bench import (
    HERE,
    request,
    all_families,
    case,
    render,
    text,
    digest,
    serial,
    procedure_text,
)
from engine import Runner, OUT, clock, guard, mx
from mlx_lm.models.base import create_attention_mask


def unit(x):
    z = x.astype(mx.float32)
    return z / mx.maximum(mx.linalg.norm(z, axis=-1, keepdims=True), 1e-10)


def movement(r, prompt):
    seq = r.encode(prompt)
    body = r.model.model
    h = body.embed_tokens(mx.array(seq)[None])
    mask = create_attention_mask(h)
    for layer in body.layers:
        previous = h
        h = layer(h, mask, None)
    a, b = [unit(body.norm(s[:, -1])) for s in (previous, h)]
    return float(mx.linalg.norm(b - a).item())


def retrieve(r, c):
    rows = [render(c, i) for i in range(len(c["rows"]))]
    inputs = rows + c["query"]
    seqs = [r.tok.encode(x, add_special_tokens=False) for x in inputs]
    longest = max(map(len, seqs))
    padded = mx.array([s + [0] * (longest - len(s)) for s in seqs])
    mask = mx.arange(longest)[None, :] < mx.array(list(map(len, seqs)))[:, None]
    vectors = unit(r.model.model(padded))
    pooled = unit((vectors * mask[:, :, None]).sum(axis=1))
    scores = (pooled[: len(rows)] @ pooled[len(rows) :].T).max(axis=1).tolist()
    ids = sorted(sorted(range(len(rows)), key=lambda i: (scores[i], i))[-4:])
    return ids, scores, sum(map(len, seqs)), int(padded.size)


def single(c, arm, alt=False):
    c = dict(c, query=[c["query"][c["slot"]]])
    prompt, ids = request(c, arm, {})
    prompt = prompt.replace(
        "Give four letters separated by commas.", "Reply with one letter."
    )
    if alt:
        prompt = prompt.replace(
            "Select the current", "After all decisions, give the effective"
        ).replace("for each, in order", "for this item")
    return prompt, ids


def main():
    r = Runner("q4")
    prior = (OUT / "experience.json").read_bytes()
    with (OUT / "extra.jsonl").open("x") as f:
        print(
            serial(
                dict(
                    meta=r.meta,
                    source=digest((HERE / "followup.py").read_bytes()),
                    experience=digest(prior),
                )
            ),
            file=f,
            flush=True,
        )
        for d, fam in all_families():
            guard()
            c = case(d, fam, "base")
            row = dict(d=d, f=fam)
            for arm in ["full", "structured", "alternate"]:
                start = clock()
                prompt, ids = single(
                    c, "full" if arm == "alternate" else arm, arm == "alternate"
                )
                prep = clock() - start
                row[arm] = dict(r.call(prompt, n=1), prep=prep, selected=ids)
                if arm == "full":
                    start = clock()
                    row["motion"] = movement(r, prompt)
                    row["motion_ns"] = clock() - start
            start = clock()
            ids, scores, tokens, padded = retrieve(r, c)
            prompt = text(c, "\n".join(render(c, i) for i in ids))
            prep = clock() - start
            row["semantic"] = dict(
                r.call(prompt),
                prep=prep,
                selected=ids,
                scores=scores,
                encode_tokens=tokens,
                padded=padded,
            )
            start = clock()
            data = json.loads(prior)["memory"][str(d)]
            prompt = procedure_text(
                case(d, fam, "reverse"), "procedure", data["rules"], data["demos"]
            )
            prep = clock() - start
            row["rotated"] = dict(r.call(prompt), prep=prep)
            print(serial(row), file=f, flush=True)
            print(d, fam, "ok", flush=True)


if __name__ == "__main__":
    main()
