"""Offline single-model inference. No fallback to a hub identifier."""
# ruff: noqa: E402 -- offline flags precede all model imports

import os

for k in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE", "HF_HUB_DISABLE_TELEMETRY"):
    os.environ[k] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
import json
import hashlib
import shutil
import platform
from pathlib import Path
from importlib.metadata import version
from time import perf_counter_ns as clock
from bench import HERE, digest, serial, LABELS
import mlx.core as mx
import mlx_lm
from mlx_lm.models.cache import make_prompt_cache

OUT = HERE.parents[1] / "build/memory_fieldwork"
PINS = HERE.parent / "compression/raw"
NAMES = dict(
    q4="Qwen3-4B-Instruct-2507-4bit",
    g12="gemma-4-12B-it-4bit",
    e2="gemma-4-e2b-it-4bit",
    e4="gemma-4-e4b-it-4bit",
)


def guard():
    OUT.mkdir(exist_ok=True, parents=True)
    if (
        shutil.disk_usage(OUT).free < 20 * 2**30
        or sum(f.stat().st_size for f in OUT.glob("*") if f.is_file()) + LIB_BYTES
        > 500 * 2**20
    ):
        raise RuntimeError("storage guard")


LIB_BYTES = sum(f.stat().st_size for f in OUT.glob("**/*") if f.is_file())


class Runner:
    def __init__(self, name):
        guard()
        pin = json.loads((PINS / f"{name}-test.jsonl").open().readline())
        path = (
            Path.home()
            / ".cache/huggingface/hub"
            / ("models--mlx-community--" + NAMES[name])
            / "snapshots"
            / pin["snapshot"]
        )
        for k, v in pin["files"].items():
            with (path / k).open("rb") as fd:
                if hashlib.file_digest(fd, "sha256").hexdigest() != v:
                    raise ValueError(k)
        mx.set_cache_limit(128 * 2**20)
        self.meta = dict(
            model=name,
            rev=pin["snapshot"],
            file_manifest=digest(serial(pin["files"])),
            packages={
                p: version(p) for p in ["mlx", "mlx-lm", "transformers", "tokenizers"]
            },
            python=platform.python_version(),
            system=platform.mac_ver()[0],
        )
        start = clock()
        self.model, self.tok = mlx_lm.load(str(path))
        self.ids = {}
        for k in LABELS + "YN,":
            seq = self.tok.encode(k, add_special_tokens=False)
            if len(seq) != 1 or self.tok.decode(seq) != k:
                raise ValueError((k, seq))
            self.ids[k] = seq[0]
        self.call("Reply with A.", n=1)
        self.meta.update(warm_ns=clock() - start, letters=self.ids)
        print("ready", self.meta, flush=True)

    def encode(self, prompt):
        return self.tok.apply_chat_template(
            [dict(role="user", content=prompt)],
            add_generation_prompt=True,
            enable_thinking=False,
            tokenize=True,
        )

    def call(self, prompt, n=4, menu=LABELS):
        guard()
        mx.reset_peak_memory()
        t = clock()
        seq = self.encode(prompt)
        if not isinstance(seq, list):
            seq = seq["input_ids"]
        cache = make_prompt_cache(self.model)
        result = self.decode(seq, cache, n, menu)
        result.update(
            ns=clock() - t,
            prompt=digest(prompt),
            tokens=len(seq),
            ids=digest(serial(seq)),
            peak=mx.get_peak_memory(),
        )
        return result

    def decode(self, seq, cache, n=4, menu=LABELS):
        selected = mx.array([self.ids[k] for k in menu])
        output = ""
        scores = []
        t = clock()
        for i in range(n):
            logits = self.model(mx.array(seq)[None], cache=cache)[
                0, -1, selected
            ].astype(mx.float32)
            vals = logits.tolist()
            if i == 0:
                prefill = clock() - t
            scores.append(vals)
            letter = menu[vals.index(max(vals))]
            output += letter
            seq = [self.ids[letter], self.ids[","]]
        mx.synchronize()
        return dict(
            out=output,
            logits=scores,
            cache=sum(c.nbytes for c in cache),
            prefill=prefill,
            decode=clock() - t - prefill,
        )
