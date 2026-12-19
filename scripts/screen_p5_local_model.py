"""Run only the five frozen public probes with the existing local MLX installation."""
from datetime import datetime, timezone
from hashlib import sha256
import argparse
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_p5_local_inputs import (AMENDMENT_HASH, amendment, cache, effective_protocol,
                                   INTERFACE_HASH, interface, inspect_snapshot, version)


def offline(event, args):
    if event in ("socket.connect", "socket.getaddrinfo"):
        raise RuntimeError("offline screen")


def screen(operations=False):
    sys.addaudithook(offline)
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                      HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")
    change = amendment()
    model = effective_protocol()["service"]["model_custody"]
    hub = cache(os.environ).resolve()
    snapshot = hub / ("models--" + model["repository"].replace("/", "--")) / "snapshots" / model["snapshot_commit"]
    if (set(p.name for p in snapshot.iterdir()) != set(model["file_sha256"])
            or set(inspect_snapshot(hub, model).values()) != {"matched"}
            or version("mlx-lm") != model["implementation"].split()[-1]
            or version("mlx") != change["mlx_version"]):
        raise ValueError("model or runtime mismatch")
    import mlx.core as mx
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_sampler

    spec = interface() if operations else change["screen"]
    mx.random.seed(spec["seed"])
    weights, tokenizer = load(str(snapshot), tokenizer_config={"trust_remote_code": False})
    rows = []
    for query, expected in spec["cases"]:
        prompt = tokenizer.apply_chat_template([{"role": "user", "content": spec.get("instruction", "") + query}],
                                               tokenize=False, add_generation_prompt=True,
                                               enable_thinking=model["thinking"])
        answer = generate(weights, tokenizer, prompt=prompt, verbose=False,
                          max_tokens=spec["max_tokens"],
                          sampler=make_sampler(temp=model["temperature"]))
        rows.append(dict(output=answer, matched=answer.strip() == expected))
    if operations:
        return dict(amendment_sha256=AMENDMENT_HASH, interface_sha256=INTERFACE_HASH,
                    executed_at_utc=datetime.now(timezone.utc).isoformat(),
                    rows=rows, screen_passed=all(r["matched"] for r in rows),
                    natural_tasks_run=0, development_execution_authorized=False)
    return dict(amendment_sha256=AMENDMENT_HASH, executed_at_utc=datetime.now(timezone.utc).isoformat(),
                implementation=model["implementation"], mlx_version=version("mlx"),
                model_repository=model["repository"], snapshot_commit=model["snapshot_commit"],
                files_verified=len(model["file_sha256"]), rows=rows,
                runtime_canary_passed=rows[0]["matched"],
                output_sha256_with_trailing_newline=sha256((rows[0]["output"].strip()+"\n").encode()).hexdigest(),
                screen_passed=all(r["matched"] for r in rows), natural_tasks_run=0,
                development_execution_authorized=False, protected_outcomes_opened=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--operations", action="store_true")
    result = screen(parser.parse_args().operations)
    print(json.dumps(result, indent=2))
    sys.exit(int(not result["screen_passed"]))
