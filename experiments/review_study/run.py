"""Run one frozen split on one local MLX snapshot. Refuses overwritten results."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import time
from importlib.metadata import version

from cases import MODELS, digest, packet, route, schedule

HERE = Path(__file__).resolve().parent
FROZEN = ("cases.py", "protocol.md", "run.py")
for key in ("TRANSFORMERS_OFFLINE", "HF_HUB_OFFLINE", "HF_HUB_DISABLE_TELEMETRY"):
    os.environ[key] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def hashes():
    return {key: digest((HERE / key).read_bytes()) for key in FROZEN}


def identity(root):
    evidence = {}
    for file in sorted(root.iterdir()):
        if file.suffix in (".json", ".safetensors", ".jinja", ".txt"):
            with file.open("rb") as stream:
                evidence[file.name] = hashlib.file_digest(stream, "sha256").hexdigest()
    return evidence


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", choices=MODELS)
    p.add_argument("split", choices=["dev", "test"])
    p.add_argument("output", type=Path)
    p.add_argument("--hub", type=Path, default=Path.home()/".cache/huggingface/hub")
    a = p.parse_args()
    seal = (HERE/"freeze.json").read_bytes()
    if hashes() != json.loads(seal)["files"]:
        raise ValueError("protocol or experiment code changed")
    name, commit = MODELS[a.model]
    snapshot = a.hub / ("models--mlx-community--" + name) / "snapshots" / commit
    target = a.output / f"{a.model}-{a.split}.jsonl"
    target.parent.mkdir(exist_ok=True, parents=True)
    if target.exists():
        raise FileExistsError(target)
    import mlx.core as mx
    import mlx_lm
    from mlx_lm.sample_utils import make_sampler
    print(now(), name, a.split, flush=True)
    meta = dict(model=a.model, split=a.split, repository="mlx-community/"+name,
                snapshot=commit, freeze=digest(seal), python=sys.version.split()[0],
                platform=platform.platform(), packages={k: version(k) for k in
                ("mlx", "mlx-lm", "transformers", "tokenizers")}, files=identity(snapshot))
    mx.set_cache_limit(256 * 1024**2)
    model, tok = mlx_lm.load(str(snapshot))
    sampler = make_sampler(temp=0.0)

    def infer(text):
        rendered = tok.apply_chat_template([{"role": "user", "content": text}],
            tokenize=False, add_generation_prompt=True, enable_thinking=False)
        responses = list(mlx_lm.stream_generate(model, tok, rendered, max_tokens=5, sampler=sampler))
        last = responses[-1]
        return dict(text="".join(r.text for r in responses), prompt=digest(text.encode()),
                    rendered=digest(rendered.encode()), inputs=last.prompt_tokens,
                    outputs=last.generation_tokens, stop=last.finish_reason)

    infer("Reply with A.")
    mx.synchronize()
    meta["started"] = now()
    with target.open("x", encoding="utf-8") as out:
        def emit(row):
            print(json.dumps(row, separators=(",", ":"), ensure_ascii=False), file=out, flush=True)
        emit(meta)
        for i, (case, arm, text) in enumerate(schedule(a.split)):
            data = packet(case)
            mx.reset_peak_memory()
            start = time.perf_counter_ns()
            if text is None:
                text = route(case, data, "full" if arm == "fallback" else arm)
            record = infer(text)
            mx.synchronize()
            elapsed = time.perf_counter_ns() - start
            check_ns = 0
            if arm == "compact":
                tick = time.perf_counter_ns()
                stale = data[1] != data[2][1]
                check_ns = time.perf_counter_ns() - tick
                assert stale == (case["revision"] < 2)
            emit(dict(case=case["id"], arm=arm, **record, ns=elapsed,
                      check_ns=check_ns, peak=mx.get_peak_memory()))
            if (i+1) % 29 == 0:
                print(now(), a.model, a.split, i+1, flush=True)
        emit({"finished": now()})


if __name__ == "__main__":
    main()

