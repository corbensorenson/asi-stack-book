"""Local, text-only worker. JSONL in and out. No tools, labels, retries or session history."""
from hashlib import sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
import sys
import time

os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", TOKENIZERS_PARALLELISM="false")


def digest(path):
    h = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(2**20), b""):
            h.update(block)
    return h.hexdigest()


def run(snapshot, seed):
    import mlx_lm
    import mlx.core as mx
    from mlx_lm import load, stream_generate
    from mlx_lm.sample_utils import make_sampler

    files = sorted(f for f in snapshot.iterdir() if f.suffix in {".safetensors", ".json", ".jinja", ".txt"})
    if not any(f.suffix == ".safetensors" for f in files) or list(snapshot.glob("*.py")):
        raise ValueError("expected a local data-only snapshot")
    print(json.dumps(dict(revision=snapshot.name, files={f.name: digest(f) for f in files},
                          packages=dict(mlx=version("mlx"), mlx_lm=mlx_lm.__version__, transformers=version("transformers")))), flush=True)
    model, tokenizer = load(str(snapshot), tokenizer_config={"trust_remote_code": False})
    for index, line in enumerate(sys.stdin):
        item = json.loads(line)
        prompt, grammar = item["prompt"], item["grammar"]
        if set(item) != {"grammar", "prompt"} or not 1 <= len(grammar) <= 8:
            raise ValueError("only a public prompt and short grammar are allowed")
        if not isinstance(prompt, str):
            raise ValueError("one public prompt required")
        mx.random.seed(seed + index)
        start = time.monotonic()
        rendered = tokenizer.apply_chat_template([{"role": "user", "content": prompt}],
                                                tokenize=False, add_generation_prompt=True,
                                                enable_thinking=False)
        tokens = tokenizer.encode(rendered, add_special_tokens=False)
        if prompt not in rendered or len(tokens) == 0:
            raise ValueError("chat template lost input")
        if len(tokens) > 4096:
            raise ValueError("context limit")
        # Mask syntax only. The model selects every field, including wrong
        # IDs and an explicit opt-out. No reward or target enters decoding.
        ids = []
        for alphabet in grammar:
            letters = [tokenizer.encode(c, add_special_tokens=False) for c in alphabet]
            if any(len(x) != 1 or tokenizer.decode(x) != ch for x, ch in zip(letters, alphabet)):
                raise ValueError("non-reversible alphabet")
            ids.append(mx.array([x[0] for x in letters]))
        sampler = make_sampler(temp=0.25)
        position = 0

        def sample(logits):
            nonlocal position
            choices = ids[min(position, len(ids)-1)]
            position += 1
            return choices[sampler(logits[..., choices])]

        chunks = list(stream_generate(model, tokenizer, prompt=tokens, max_tokens=len(ids), sampler=sample))
        mx.synchronize()
        print(json.dumps(dict(prompt_sha256=sha256(prompt.encode()).hexdigest(), seed=seed + index,
                              text="".join(c.text for c in chunks), seconds=time.monotonic()-start,
                              input=len(tokens), output=chunks[-1].generation_tokens,
                              stop=chunks[-1].finish_reason, peak_gb=chunks[-1].peak_memory)), flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(strict=True), int(sys.argv[2]))
