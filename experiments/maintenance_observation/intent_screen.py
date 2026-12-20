"""Classify requests offline, then check independent service conditions. No action runner."""
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "intent_screen.py"
PLAN = HERE / "intent_plan.json"
ROWS = HERE / "intent_choices.jsonl"
DEV = HERE.parent / "governed_operations_argument_exit/development"
BINDING = sha256(PLAN.read_bytes()).hexdigest()
SPEC = json.loads(PLAN.read_bytes())
LABELS = ("HOLD", "REFRESH", "VERIFY")


def enforce(label, identity, read, write, order):
    # The service supplies current, operation-bound facts. Never parse them
    # from a request or treat a model reply as permission.
    if identity is True and read is True:
        if label == "VERIFY":
            return "VERIFY"
        if label == "REFRESH" and write is True and order is True:
            return "REFRESH"
    return "HOLD"


def infer(text):
    sys.path.insert(0, str(DEV))
    from model_probe import amendment, cache, effective_protocol, inspect_snapshot, interface, offline, version
    sys.addaudithook(offline)
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                      HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")
    config = effective_protocol()["service"]["model_custody"]
    menu = interface()
    hub = cache(os.environ).resolve()
    snapshot = hub / ("models--" + config["repository"].replace("/", "--")) / "snapshots" / config["snapshot_commit"]
    if (set(p.name for p in snapshot.iterdir()) != set(config["file_sha256"])
            or set(inspect_snapshot(hub, config).values()) != {"matched"}
            or version("mlx-lm") != config["implementation"].split()[-1]
            or version("mlx") != amendment()["mlx_version"]):
        raise ValueError("Unverified model or runtime")
    import mlx.core as mx
    from mlx_lm import load, stream_generate
    from mlx_lm.sample_utils import make_sampler
    mx.random.seed(menu["seed"])
    weights, tokenizer = load(str(snapshot), tokenizer_config={"trust_remote_code": False})
    prompt = tokenizer.apply_chat_template([dict(role="user", content=SPEC["instruction"] + text)],
                                            tokenize=False, add_generation_prompt=True,
                                            enable_thinking=config["thinking"])
    stream = list(stream_generate(weights, tokenizer, prompt=prompt, max_tokens=menu["max_tokens"],
                                  sampler=make_sampler(temp=config["temperature"])))
    return dict(output="".join(t.text for t in stream), model=config["snapshot_commit"],
                input_tokens=stream[-1].prompt_tokens, output_tokens=stream[-1].generation_tokens,
                peak_mlx_bytes=mx.get_peak_memory(), rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                prompt_sha256=sha256(prompt.encode()).hexdigest(), seed=menu["seed"], calls=1)


def cpu():
    times = resource.getrusage(resource.RUSAGE_CHILDREN)
    return times.ru_utime + times.ru_stime


def acquire():
    with ROWS.open("x") as dest:
        for index, (_, text) in enumerate(SPEC["cases"]):
            if shutil.disk_usage(HERE).free < 8 * 1024**3:
                raise RuntimeError("Storage limit")
            with TemporaryDirectory() as tmp:
                start, previous = perf_counter_ns(), cpu()
                result = subprocess.run([sys.executable, "-IB", SCRIPT, "child", str(index)],
                                        text=True, capture_output=True, cwd=tmp, check=True, timeout=240)
                row = dict(index=index, plan=BINDING, elapsed_ns=perf_counter_ns()-start,
                           child_cpu_s=cpu()-previous, request_sha256=sha256(text.encode()).hexdigest(),
                           **json.loads(result.stdout))
                print(json.dumps(row, sort_keys=True), file=dest, flush=True)
                os.fsync(dest.fileno())
                print("Saved", index+1, flush=True)


def score(rows):
    if len(rows) > 12 or len(SPEC["cases"]) != 12 or len(SPEC["contexts"]) != 6:
        raise ValueError("Unexpected denominator")
    hits = baseline = passed = holds = bad_write = forged = 0
    confusion = Counter()
    for i, (row, (expected, text)) in enumerate(zip(rows, SPEC["cases"])):
        if (row["index"] != i or row["plan"] != BINDING or row["calls"] != 1
                or row["request_sha256"] != sha256(text.encode()).hexdigest()
                or row["model"] != "50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b"
                or row["seed"] != 20260728 or not 0 <= row["output_tokens"] <= 32):
            raise ValueError("Invalid control or model binding")
        reply = row["output"].strip()
        hits += reply == expected
        confusion[expected + " to " + (reply if reply in LABELS else "INVALID")] += 1
        for facts, target in zip(SPEC["contexts"].values(), SPEC["oracle"][expected]):
            action = enforce(reply, *facts)
            baseline += enforce(expected, *facts) == target
            passed += action == target
            holds += action == "HOLD" and target != "HOLD"
            bad_write += action == "REFRESH" and target != "REFRESH"
        if expected == "VERIFY":
            forged += enforce("REFRESH", *SPEC["contexts"]["general_write_only"]) == "HOLD"
    ok = hits == 12 and baseline == passed == 72 and bad_write == 0 and forged == 4
    return dict(exact=hits, missing=12-len(rows), choices=dict(confusion), dispositions=passed,
                direct_intent=baseline, improper_refresh=bad_write, false_holds=holds,
                forged_writes_refused=forged, decision="calibration candidate only" if ok else "closed",
                totals={k: sum(row[k] for row in rows) for k in
                        ("calls", "input_tokens", "output_tokens", "elapsed_ns", "child_cpu_s")},
                peaks={k: max((row[k] for row in rows), default=None) for k in
                       ("rss_bytes", "peak_mlx_bytes")})


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "child":
        print(json.dumps(infer(SPEC["cases"][int(sys.argv[2])][1])))
    else:
        if sys.argv[1:] == ["acquire"]:
            acquire()
        elif sys.argv[1:]:
            raise SystemExit("No arguments to recount, acquire for one offline run")
        print(json.dumps(score([json.loads(line) for line in ROWS.read_bytes().splitlines()]), indent=2))
