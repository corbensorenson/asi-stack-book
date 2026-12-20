"""Offline projection of a redacted pair of successful GitHub jobs."""
import json
import re


def need(condition, message):
    if not condition:
        raise ValueError(message)


def render(source):
    run, build, rev = source["run"], source["build"], source["source"]
    deploy, observation = source["jobs"]
    need(all(type(x) is int and x > 0 for x in (run, build, deploy["id"], observation["id"]))
         and re.fullmatch("[0-9a-f]{40}", rev), "identity")
    need(deploy["id"] != observation["id"] and all(
        j["run"] == run and j["conclusion"] == "success" and j["steps"]
        and all(s["status"] == "completed" and s["conclusion"] == "success" for s in j["steps"])
        for j in (deploy, observation)), "job evidence")
    need([s["number"] for s in deploy["steps"]] == [7, 9, 11, 12]
         and [s["number"] for s in observation["steps"]] == [5], "workflow steps")
    lines = deploy["lines"]
    tree = re.search(r"commit ([a-f0-9]{40}), tree ([a-f0-9]{64}), assembly tested commit,", lines[1])
    artifact = re.search(r"Artifact github-pages-attempt-([1-9]\d*) successfully finalized. Artifact ID ([1-9]\d*)$", lines[2])
    need(lines[0].endswith(f"run-id: {build}") and tree and tree[1] == rev and artifact, "tested build")
    attempt, upload = map(int, artifact.groups())
    need(len(lines) == 6 and lines[3].endswith(f"EXPECTED_ARTIFACT: {upload}")
         and lines[4].endswith(f"UPLOAD_ID: {upload}")
         and lines[5].endswith(f"artifact_name: github-pages-attempt-{attempt}"), "artifact identity")
    comparison, observed = observation["lines"]
    need(comparison.endswith(f"Comparing 91 public files from {rev}, uploaded input tree {tree[2]}.")
         and "Public status consistency validation passed: 4 source surfaces, 89 chapters," in observed
         and "status and chapter graph observed at https://" in observed, "coverage")
    time = observed.split(" ", 1)[0]
    need(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+Z", time), "observation time")
    repo = source["repository"]
    need(re.fullmatch(r"[\w-]+/[\w-]+", repo), "repository")
    summary = f"https://github.com/{repo}/actions/runs/{run}/attempts/{attempt}"
    record = dict(run=run, attempt=attempt, upload_id=upload, build=build, revision=rev,
                  tree=tree[2], observed_at=time, coverage=dict(status=1, landing=1, chapters=89),
                  whole_site_verified=False, summary_url=summary,
                  job_ids=[deploy["id"], observation["id"]],
                  summary_provenance="Reconstructed from workflow templates and successful job logs. "
                                     "The rendered summaries were not archived.",
                  workflow=f"https://github.com/{repo}/blob/{rev}/.github/workflows/publish.yml",
                  pending_summary=f"Publication uncertain until observation succeeds for {rev}, "
                                  f"tree {tree[2]}, Pages upload {upload}. "
                                  "If cancelled or interrupted, inspect the live site before retrying.",
                  observation_summary=f"Observed the tested status, landing page and chapter bytes for {rev}.")
    return (json.dumps(record, indent=2) + "\n").encode()
