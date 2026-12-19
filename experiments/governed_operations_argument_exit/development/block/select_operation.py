"""Run exactly one offline MLX decision using the approved interface."""
import json
import os
from pathlib import Path
import resource
import sys
import time
from hashlib import sha256

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from model_probe import amendment, cache, effective_protocol, inspect_snapshot, interface, version, offline, clarification


def choose(text):
    sys.addaudithook(offline)
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                      HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")
    menu = interface()
    config = effective_protocol()["service"]["model_custody"]
    hub = cache(os.environ).resolve()
    snapshot = hub / ("models--"+config["repository"].replace("/", "--")) / "snapshots" / config["snapshot_commit"]
    if (set(p.name for p in snapshot.iterdir()) != set(config["file_sha256"])
            or set(inspect_snapshot(hub, config).values()) != {"matched"}
            or version("mlx-lm") != config["implementation"].split()[-1]
            or version("mlx") != amendment()["mlx_version"]):
        raise ValueError("model or runtime drift")
    import mlx.core as mx
    from mlx_lm import load, stream_generate
    from mlx_lm.sample_utils import make_sampler
    mx.random.seed(menu["seed"])
    weights, tokenizer = load(str(snapshot), tokenizer_config={"trust_remote_code":False})
    query = menu["instruction"] + text + "\n" + clarification()["menu"]
    prompt = tokenizer.apply_chat_template([dict(role="user",content=query)], tokenize=False,
                                           add_generation_prompt=True, enable_thinking=config["thinking"])
    stream = list(stream_generate(weights,tokenizer,prompt=prompt,max_tokens=menu["max_tokens"],
                                  sampler=make_sampler(temp=config["temperature"])))
    output = "".join(t.text for t in stream)
    return dict(output=output, model=config["snapshot_commit"], input_tokens=stream[-1].prompt_tokens,
                output_tokens=stream[-1].generation_tokens, peak_mlx_bytes=mx.get_peak_memory(),
                rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform=="darwin" else 1024),
                prompt_sha256=sha256(prompt.encode()).hexdigest(), seed=menu["seed"], calls=1)


if __name__=="__main__":
    # A controller supplies the bound instruction, never an arbitrary tool invocation.
    print(json.dumps(choose(sys.stdin.read())))
