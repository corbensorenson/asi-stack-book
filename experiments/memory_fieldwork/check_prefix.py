"""Replay the cache workload without loading weights. Requires the local tokenizer."""

from pathlib import Path
import json
import sys
from engine import Runner, NAMES, PINS
from mlx_lm.utils import load_config, load_tokenizer
from bench import case, digest, serial, transfer
from evidence import ARCHIVE, ensure, read
from kv import SOURCE, prompt, pins


def check(dry=False):
    name = "q4"
    with (PINS / "q4-test.jsonl").open() as fh:
        rev = json.loads(fh.readline())["snapshot"]
    folder = (
        Path.home()
        / ".cache/huggingface/hub"
        / ("models--mlx-community--" + NAMES[name])
        / "snapshots"
        / rev
    )
    ensure(folder.is_dir(), "need existing Qwen tokenizer")

    class Tokenizer:
        tok = load_tokenizer(
            folder, eos_token_ids=load_config(folder).get("eos_token_id")
        )
        encode = Runner.encode

    r = Tokenizer()
    source = SOURCE.read_bytes()
    ensure(digest(source) == ARCHIVE, "use pinned filler")
    archive = "\n".join(x["summary"] + " " + x["limit"] for x in json.loads(source))
    noise = r.tok.encode("\n".join([archive] * 4), add_special_tokens=False)
    if dry:
        jobs = [dict(case=t, size=1024) for t in transfer()] + [
            dict(case=(3, 1, "base"), size=n) for n in [2048, 4096, 8192, 16384]
        ]
    else:
        jobs = read()["kv"][1:]
    for job in jobs:
        c = case(*job["case"])
        seq, suffix = prompt(r, c, job["size"], noise)
        keep = pins(r, c, seq)
        ensure(
            len(seq) == job["size"] and max(keep) < len(seq) - 512 + len(keep),
            "overlap",
        )
        ensure(len(suffix) + 6 < 256 and "A=" in r.tok.decode(suffix), "question")
        if not dry:
            ensure(
                job["tokens"] == digest(serial([seq, suffix]))
                and job["question"] == len(suffix),
                "token drift",
            )
            ensure(
                [row["pinned"] for row in job["arms"] if row["arm"] == "pins"]
                == [len(keep)],
                "pinning",
            )
    print(
        "Generated" if dry else "Verified",
        len(jobs),
        "cache inputs through",
        max(j["size"] for j in jobs),
        "tokens",
    )


if __name__ == "__main__":
    check("--dry" in sys.argv)
