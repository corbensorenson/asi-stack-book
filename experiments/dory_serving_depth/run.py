"""Run and summarize a fixed-checkpoint Dory serving comparison on loopback."""
from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import file_digest, sha256
from math import ceil
from pathlib import Path
import json
import platform
import random
import re
import socket
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter, sleep
from urllib.error import URLError
from urllib.request import Request, urlopen


MODEL_REVISION = "df53755cb8741843af8e019e088819fbef17e29b"
MODEL_SHA = "96080be49ffd67b916018b7bdef8c484762576fb52780e10ab98ac4978a660e0"
ENGINE_REVISION = "8481bd0fde646c3f0423cd09320fe9b85b5fb0a5"


def questions():
    rng = random.Random(20261129)
    for index in range(12):
        keys = rng.sample(range(100, 999), 16)
        selected, other = rng.sample(keys, 2)
        numbers = {k: (rng.randrange(100000, 999999), rng.randrange(8, 39), rng.randrange(15, 89)) for k in keys}
        lookup = "\n".join(f"K{k} {numbers[k][0]}" for k in keys)
        values = "\n".join(f"K{k} {numbers[k][1]} {numbers[k][2]}" for k in keys)
        pattern = [
            ("lookup", f"Find the six digit code for K{selected}. Return only the six digits.\nKey Code\n{lookup}",
             str(numbers[selected][0])),
            ("reconciliation", f"For each key multiply count by charge. Return K{selected}'s total minus K{other}'s total. "
             f"Return only the signed integer.\nKey Count Charge\n{values}",
             str(numbers[selected][1] * numbers[selected][2] - numbers[other][1] * numbers[other][2])),
        ]
        for workload, prompt, expected in pattern:
            yield dict(id=f"{workload}-{index:02d}", block=index % 2, workload=workload,
                       prompt=prompt, expected=expected)


def request(port, prompt):
    data = json.dumps(dict(model="dory", messages=[dict(role="user", content=prompt)],
                           temperature=0, max_tokens=48, stream=False, cache_prompt=False)).encode()
    req = Request(f"http://127.0.0.1:{port}/v1/chat/completions", data=data,
                  headers={"Content-Type": "application/json"})
    start = perf_counter()
    try:
        with urlopen(req, timeout=90) as response:
            raw = response.read()
        elapsed = perf_counter() - start
        output = json.loads(raw)
        choice = output["choices"][0]
        return dict(seconds=elapsed, answer=choice["message"]["content"],
                    finish_reason=choice["finish_reason"], usage=output["usage"])
    except (URLError, TimeoutError) as error:
        return dict(seconds=perf_counter() - start, answer=None, error=str(error))


def serve(binary, model, depth, block, cases, temp):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    command = [
        str(binary), "-m", str(model), "--alias", "dory", "--host", "127.0.0.1",
        "--port", str(port), "-ngl", "999", "--ctx-size", "4096", "--parallel", "1",
        "--batch-size", "512", "--ubatch-size", "512", "--cache-type-k", "f16",
        "--cache-type-v", "f16", "--flash-attn", "off", "--no-context-shift",
        "--jinja", "--reasoning", "off", "--no-cache-prompt",
        "--log-verbosity", "4",
        "--override-kv", f"dory.num_loops=int:{depth},dory.recurrent_kv_cache_mode=str:per_loop",
    ]
    log_path = temp / f"block-{block}-depth-{depth}.log"
    with log_path.open("w") as stream:
        server = subprocess.Popen(command, stderr=stream, stdout=stream)
        try:
            deadline = perf_counter() + 150
            while True:
                if server.poll() is not None or perf_counter() >= deadline:
                    raise RuntimeError(log_path.read_text(errors="replace")[-5000:])
                try:
                    with urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as health:
                        if health.status == 200:
                            break
                except (URLError, TimeoutError):
                    sleep(.4)
            warmup = request(port, "What is 4 plus 3? Return only the integer.")
            if not warmup["answer"]:
                raise RuntimeError(f"Warm-up failed at depth {depth}: {warmup}")
            log = log_path.read_text(errors="replace")
            sizes = [float(x) for x in re.findall(r"MTL\d+ KV buffer size\s*=\s*([\d.]+) MiB", log)]
            offload = re.search(r"offloaded (\d+)/(\d+) layers to GPU", log)
            if not sizes or not offload or offload.group(1) != offload.group(2):
                raise RuntimeError("The engine must report its Metal KV allocation")
            allocation = dict(peak_reserved_kv_mib=sum(sizes),
                              offloaded_layers=int(offload.group(1)),
                              kv_log=[line for line in log.splitlines() if "KV buffer size" in line])
            rows = [{**case, "depth": depth, **request(port, case["prompt"])} for case in cases]
            return rows, allocation
        finally:
            server.terminate()
            try:
                server.wait(timeout=10)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()


def summarize(rows, allocations):
    by_stratum = defaultdict(list)
    for row in rows:
        row["accepted"] = row["answer"] is not None and row["answer"].strip() == row["expected"]
        by_stratum[row["depth"], row["workload"]].append(row)
    result = []
    for (depth, workload), trials in sorted(by_stratum.items()):
        values = sorted(row["seconds"] for row in trials)
        accepted = sum(row["accepted"] for row in trials)
        result.append(dict(depth=depth, workload=workload, attempted=len(trials), accepted=accepted,
                           median_seconds=median(values), p95_seconds=values[ceil(.95*len(values))-1],
                           seconds_per_accepted=sum(values)/accepted if accepted else None,
                           generated_tokens=sum(r.get("usage", {}).get("completion_tokens", 0) for r in trials),
                           peak_reserved_kv_mib=max(r["peak_reserved_kv_mib"] for r in allocations if r["depth"] == depth)))
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("model", type=Path)
    cli.add_argument("binary", type=Path)
    cli.add_argument("output", type=Path)
    options = cli.parse_args()
    model, binary = options.model.resolve(), options.binary.resolve()
    with model.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != MODEL_SHA:
            raise SystemExit("Checkpoint digest mismatch")
    with binary.open("rb") as stream:
        binary_sha = file_digest(stream, "sha256").hexdigest()
    suite = list(questions())
    rows, allocations = [], []
    with TemporaryDirectory() as scratch:
        for block, order in enumerate(((1, 2, 4), (4, 2, 1))):
            cases = [r for r in suite if r["block"] == block]
            for depth in order:
                print(f"Measuring block {block}, depth {depth}", flush=True)
                sample, allocation = serve(binary, model, depth, block, cases, Path(scratch))
                rows.extend(sample)
                allocations.append(dict(block=block, depth=depth, **allocation))
    result = dict(model_revision=MODEL_REVISION, model_sha256=MODEL_SHA,
                  engine_revision=ENGINE_REVISION, engine_binary_sha256=binary_sha,
                  protocol_sha256=sha256(Path(__file__).with_name("protocol.md").read_bytes()).hexdigest(),
                  host=subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True).strip(),
                  os=platform.platform(), allocations=allocations, summary=summarize(rows, allocations), trials=rows)
    with options.output.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    main()
