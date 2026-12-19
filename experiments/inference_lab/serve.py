"""Local teaching experiment. Call with a snapshot directory and a NEW output path."""
import os
os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                  TOKENIZERS_PARALLELISM="false")
import gc
import hashlib
from importlib.metadata import version
import json
import math
from pathlib import Path
import platform
import resource
import sys
from time import perf_counter_ns as now

from board import REVISION, WEIGHTS, config, fixtures, identities, order, decision, digest

PLAN = config()


def fingerprint(snapshot):
    rows = {}
    for p in sorted(snapshot.iterdir()):
        if p.is_file():
            with p.open("rb") as stream:
                rows[p.name] = hashlib.file_digest(stream, "sha256").hexdigest()
    if rows.get("model.safetensors") != WEIGHTS or PLAN["weights_sha256"] != WEIGHTS:
        raise ValueError("Wrong local weights")
    if PLAN["revision"] != REVISION or any(k not in rows for k in
            ("config.json", "tokenizer_config.json", "tokenizer.json", "chat_template.jinja")):
        raise ValueError("Incomplete snapshot")
    return rows


def common(left, right):
    # Always process at least the final prompt token to produce its logits.
    limit = min(len(left), len(right)-1)
    n = 0
    while n < limit and left[n] == right[n]:
        n += 1
    return n


def rewind(cache, n):
    for layer in cache:
        if n > layer.offset or layer.trim(layer.offset-n) is None or layer.offset != n:
            raise RuntimeError("Cache boundary mismatch")


def serve_arm(mx, make_cache, model, tokenizer, board, arm, repeat, phase):
    cases = fixtures(board)
    gc.collect()
    mx.synchronize()
    mx.reset_peak_memory()
    rows = []
    old_ids, cache = [], None
    for i, (sheet, query, expected) in enumerate(cases):
        start = now()
        prompt = tokenizer.apply_chat_template(
            [{"role": "user", "content": sheet + query}],
            tokenize=False, add_generation_prompt=True)
        ids = tokenizer.encode(prompt, add_special_tokens=False)
        if not ids:
            raise RuntimeError("Empty input")
        used = 0
        if arm == "reuse" and old_ids:
            used = common(old_ids, ids)
            if used == 0 or ids[:used] != old_ids[:used]:
                raise RuntimeError("Prefix mismatch")
            rewind(cache, used)
        else:
            cache = make_cache(model)
        x = mx.array([ids[used:]])
        ready = now()
        tokens = []
        stop = "cap"
        for step in range(PLAN["max_tokens"]):
            logits = model(x, cache=cache)[:, -1, :]
            chosen = mx.argmax(logits, axis=-1)
            valid = mx.all(mx.isfinite(logits))
            mx.eval(chosen, valid)
            if not valid.item():
                raise ArithmeticError("Nonfinite scores")
            token = chosen.item()
            if step == 0:
                first = now()
            tokens.append(token)
            if token in tokenizer.eos_token_ids:
                stop = "end"
                break
            x = chosen[:,None]
        mx.synchronize()
        generated = now()
        answer = tokenizer.decode(tokens[:-1] if stop == "end" else tokens)
        correct = answer.strip() == expected and stop == "end"
        if any(c.offset != len(ids)+len(tokens)-1 for c in cache):
            raise RuntimeError("Uncommitted cache")
        if arm == "reuse":
            rewind(cache, len(ids))
            old_ids = ids
        if arm == "fresh" or i == len(cases)-1:
            cache = None
        end = now()
        rows.append(dict(board=board, phase=phase, arm=arm, repeat=repeat, index=i,
                         prompt=prompt, prompt_sha256=digest(prompt.encode()),
                         ids_sha256=digest(json.dumps(ids).encode()), prompt_tokens=len(ids),
                         reused=used, tokens=tokens, answer=answer, expected=expected,
                         stop=stop, correct=correct, late=end-start > PLAN["deadline_ms"]*10**6,
                         prepare_ns=ready-start, prefill_ns=first-ready,
                         decode_ns=generated-first, finish_ns=end-generated, total_ns=end-start))
    return dict(phase=phase, board=board, repeat=repeat, arm=arm,
                peak_active_bytes=mx.get_peak_memory(), rows=rows)


def run(snapshot, path):
    if path.exists() or path.with_suffix(".partial").exists():
        raise FileExistsError("Use an unused results path")
    state = dict(inputs=fingerprint(snapshot),
                 source=identities("serve.py","board.py","board_protocol.json"),
                 runtime={pkg:version(pkg) for pkg in ("mlx","mlx-lm","transformers","tokenizers")},
                 system=platform.system()+" "+platform.release()+" "+platform.machine(),
                 cpu=platform.processor(), python=platform.python_version(), arms=[])
    # Keep a small append-only progress record if execution is interrupted.
    with path.with_suffix(".partial").open("x") as partial:
        def checkpoint(item):
            partial.write(json.dumps(item)+"\n")
            partial.flush()
        start = now()
        import mlx.core as mx
        from mlx_lm import load
        from mlx_lm.models.cache import make_prompt_cache
        state["import_ns"] = now()-start
        start = now()
        model, tokenizer = load(str(snapshot), lazy=False)
        mx.eval(model.parameters())
        mx.synchronize()
        state["load_ns"] = now()-start
        state["device"] = str(mx.default_device())
        state["eos"] = sorted(tokenizer.eos_token_ids)
        checkpoint(state)
        def observe(number, arm, repeat, phase):
            result = serve_arm(mx, make_prompt_cache, model, tokenizer, number, arm, repeat, phase)
            state["arms"].append(result)
            checkpoint(result)
            print(phase, number, repeat, arm, sum(r["correct"] for r in result["rows"]),
                  "of 8,", round(sum(r["total_ns"] for r in result["rows"])/1e6), "ms", flush=True)
        observe(PLAN["initial_board"], "fresh", 0, "profile")
        for phase in ("development","confirmation"):
            for num in PLAN[phase]:
                for rep in range(PLAN["repeats"]):
                    for arm in order(num,rep):
                        observe(num,arm,rep,phase)
            if phase == "development":
                state["selected"] = decision([r for a in state["arms"]
                                              if a["phase"] == phase for r in a["rows"]])
                checkpoint({"selected":state["selected"]})
                print("Frozen selection",state["selected"],flush=True)
        state["process_peak_rss_bytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
            1 if sys.platform=="darwin" else 1024)
    with path.open("x") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
        f.write("\n")
    path.with_suffix(".partial").unlink()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 -B serve.py LOCAL_SNAPSHOT NEW_RESULT.json")
    run(Path(sys.argv[1]).absolute(), Path(sys.argv[2]))

