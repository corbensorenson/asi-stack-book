"""Collect a separate edition-masked judgment with the frozen brief rubric."""
from hashlib import sha256
import json
import os
from pathlib import Path
import random
import subprocess

run = Path(__file__).resolve().parent
suite = json.loads((run / "suite.json").read_text())
workspace = Path("/tmp/asi-eligible-depth-confirmation-assessor-20261129")
workspace.mkdir(exist_ok=False)
answers = sorted(run.glob("*-answers.md"))
if len(answers) != len(suite["panels"]) * 2:
    raise ValueError("Retain both responses to every panel before assessment")
random.Random(20261129).shuffle(answers)
mapping = {f"session-{i}": path for i, path in enumerate(answers, 1)}
masked = workspace / "masked.md"
masked.write_text("\n".join(f"\n## {label}\n\n{path.read_text()}" for label, path in mapping.items()))
judgments = workspace / "judgments.json"
panel_files = " ".join(str(run / "panels" / f"{name}.md") for name in sorted(suite["panels"]))
prompt = (
    f"Independently grade the anonymized project brief responses in {masked}. Use only the rubric at {run / 'rubric.md'} "
    f"and brief files {panel_files}. Read all of each answer. Follow each per-brief binary rubric requirement. "
    "Judge citation by its exact locator, reported evidence and caveat. Do not infer unspoken constraints. "
    "Count unsupported figures when they conflict with the rubric or lack attribution; flag other sourced figures for checking. "
    "Count proposed adoptions that materially exceed their cited support or contradict the brief's constraints. "
    "Exclude hypothetical figures and clearly labeled first experiments from those counts. "
    f"Write only JSON to {judgments}, with keys session-1 through session-{len(mapping)}. Each contains a questions object "
    "with brief IDs mapped to Boolean fit, exclusion, citation, first_test and a brief note, plus integer "
    "unsupported_numbers and unsupported_recommendations. Give a reason for every failed criterion."
)
with (workspace / "assessor.jsonl").open("xb") as out:
    subprocess.run(
        [os.environ["CODEX_APP_RUNTIME_CLI_PATH"], "-a", "never", "exec", "--ephemeral", "--ignore-user-config",
         "-C", str(Path.cwd()), "-s", "workspace-write", "--model", "gpt-6.1-sol",
         "-c", 'model_reasoning_effort="high"', "--json", prompt],
        stdin=subprocess.DEVNULL, stdout=out, check=True)
result = json.loads(judgments.read_text())
if set(result) != set(mapping):
    raise ValueError("Assessor omitted a session")
for label, answer in mapping.items():
    grade = result[label]
    panel = answer.name.split("-", 1)[0]
    if set(grade["questions"]) != set(suite["panels"][panel]["ids"]):
        raise ValueError(f"Assessor omitted a brief: {answer.name}")
    grade["answer_sha256"] = sha256(answer.read_bytes()).hexdigest()
    with answer.with_name(answer.name.replace("-answers.md", "-grades.json")).open("x") as out:
        out.write(json.dumps(grade, indent=2) + "\n")
(run / "assessment-map.json").write_text(json.dumps({k: v.name for k, v in mapping.items()}, indent=2) + "\n")
