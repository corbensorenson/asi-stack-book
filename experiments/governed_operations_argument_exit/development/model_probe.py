"""One clean offline model session per rehearsal method. Accept no task input."""
import hashlib
import json
import os
from pathlib import Path
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
from check_p5_local_inputs import (AMENDMENT_HASH, INTERFACE_HASH, amendment, cache, effective_protocol,
                                   inspect_snapshot, interface, version)
from screen_p5_local_model import offline

DESIGN = "54dcc1922aa55fee11398cdd2041bb1852f8564af2384a9f80ceeabe334988e8"


def plan():
    data = (HERE / "rehearsal-design.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != DESIGN:
        raise ValueError("rehearsal design changed")
    spec = json.loads(data)
    if (spec["model_amendment_sha256"] != AMENDMENT_HASH
            or spec["operation_interface_sha256"] != INTERFACE_HASH):
        raise ValueError("wrong model or operation interface")
    return spec


CLARIFIED = "b5a240f3bfd40a81c075d45995323a377411abf3375d0acd00cc4ef405130e90"


def clarification():
    data = (HERE/"clarification.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != CLARIFIED:
        raise ValueError("clarification changed")
    spec = json.loads(data)
    if (spec["previous_design"] != DESIGN or
            hashlib.sha256((HERE/"rehearsal-model-01.jsonl").read_bytes()).hexdigest() != spec["previous_attempt"]):
        raise ValueError("initial attempt missing or modified")
    plan()
    return spec


def run(clarified=False):
    started = time.monotonic()
    sys.addaudithook(offline)
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                      HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")
    spec, menu = (clarification() if clarified else plan()), interface()
    config = effective_protocol()["service"]["model_custody"]
    hub = cache(os.environ).resolve()
    folder = hub / ("models--"+config["repository"].replace("/", "--")) / "snapshots" / config["snapshot_commit"]
    if (set(p.name for p in folder.iterdir()) != set(config["file_sha256"])
            or set(inspect_snapshot(hub, config).values()) != {"matched"}
            or version("mlx-lm") != config["implementation"].split()[-1]
            or version("mlx") != amendment()["mlx_version"]):
        raise ValueError("unverified model inputs")
    import mlx.core as mx
    from mlx_lm import load, stream_generate
    from mlx_lm.sample_utils import make_sampler
    mx.random.seed(menu["seed"])
    weights, tokenizer = load(str(folder), tokenizer_config={"trust_remote_code": False})
    choices = []
    for case in spec["inputs"]:
        text = menu["instruction"] + case + "\n" + spec["menu"]
        prompt = tokenizer.apply_chat_template([{"role": "user", "content": text}],
                                               tokenize=False, add_generation_prompt=True,
                                               enable_thinking=config["thinking"])
        before = time.monotonic()
        stream = list(stream_generate(weights, tokenizer, prompt=prompt, max_tokens=menu["max_tokens"],
                                      sampler=make_sampler(temp=config["temperature"])))
        choices.append(dict(output="".join(t.text for t in stream),
                            prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                            input_tokens=stream[-1].prompt_tokens, output_tokens=stream[-1].generation_tokens,
                            seconds=time.monotonic()-before))
    return dict(choices=choices, model=config["snapshot_commit"], seconds=time.monotonic()-started,
                cpu_seconds=time.process_time(), peak_mlx_bytes=mx.get_peak_memory(),
                max_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform=="darwin" else 1024))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--clarified"]):
        raise SystemExit("rehearsal only")
    print(json.dumps(run(bool(sys.argv[1:]))))
