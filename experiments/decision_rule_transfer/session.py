"""Run a fresh local study participant with the same instrument settings."""

import json
import os
from pathlib import Path
import subprocess
import tempfile

MODELS = ("gpt-6.2-sol", "gpt-6.1-terra")


def run_trial(target, assignment, prepare, outputs):
    target.mkdir()
    with tempfile.TemporaryDirectory(prefix="asi-study-") as name:
        work = Path(name)
        prompt = prepare(work, assignment)
        (target / "prompt.txt").write_text(prompt)
        command = [os.environ["CODEX_APP_RUNTIME_CLI_PATH"], "-a", "never",
                   "--enable", "skip_host_skill_discovery", "--enable", "omit_skill_descriptions",
                   "--disable", "skill_search", "exec", "--ephemeral", "--ignore-user-config",
                   "--skip-git-repo-check", "-C", name, "-s", "workspace-write",
                   "--model", assignment["model"], "-c", 'model_reasoning_effort="high"',
                   "-c", "mcp_servers={}", "-c", "sandbox_workspace_write.network_access=false",
                   "--json", prompt]
        log_file = target / "events.jsonl"
        with log_file.open("wb") as log, (target / "stderr").open("wb") as err:
            try:
                status = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=log,
                                        stderr=err, timeout=480).returncode
            except subprocess.TimeoutExpired:
                status = "timeout"
        for filename in (*outputs, "opens.jsonl"):
            artifact = work / filename
            if artifact.is_file() and not artifact.is_symlink():
                (target / filename).write_bytes(artifact.read_bytes())
        events = [json.loads(line) for line in log_file.read_text().splitlines()]
        commands = [row["item"] for row in events if row["type"] == "item.completed"
                    and row.get("item", {}).get("type") == "command_execution"]
        usage = next((row.get("usage") for row in events if row["type"] == "turn.completed"), None)
        record = dict(**assignment, exit=status, commands=len(commands), usage=usage)
    (target / "status.json").write_text(json.dumps(record, indent=2) + "\n")
    print(target.name, status, flush=True)
