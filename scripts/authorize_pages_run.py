"""Check the run behind an explicit manual promotion before artifact download."""
import json
import os
import re
import subprocess

REPO = "corbensorenson/asi-stack-book"
BUILD = ".github/workflows/build-pages-artifact.yml"


def authorize(env, run):
    return (
        env["GITHUB_REPOSITORY"] == REPO
        and env["GITHUB_EVENT_NAME"] == "workflow_dispatch"
        and env["GITHUB_RUN_ATTEMPT"] == "1"
        and env["GITHUB_REF"] == "refs/heads/main"
        and env["APPROVED_SHA"] == env["GITHUB_SHA"] == run["head_sha"]
        and re.fullmatch("[a-f0-9]{40}", run["head_sha"]) is not None
        and str(run["id"]) == env["TESTED_RUN"]
        and run["repository"]["full_name"] == run["head_repository"]["full_name"] == REPO
        and run["head_branch"] == "main" and run["path"] == BUILD
        and run["status"] == "completed" and run["conclusion"] == "success"
        and run["event"] in {"push", "workflow_dispatch"} and run["run_attempt"] == 1
    )


if __name__ == "__main__":
    selected = os.environ["TESTED_RUN"]
    if not re.fullmatch("[1-9][0-9]{0,19}", selected):
        raise SystemExit("Expected one exact build run ID")
    record = json.loads(subprocess.check_output(
        ["gh", "api", f"repos/{REPO}/actions/runs/{selected}"], timeout=30))
    if not authorize(os.environ, record):
        raise SystemExit("Selected build does not match the approved successful main run")
    print("Verified tested run", selected, record["head_sha"])
