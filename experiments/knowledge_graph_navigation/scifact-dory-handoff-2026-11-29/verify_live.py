"""Match the deployed passages and replay bytes to the tested Pages artifact."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import agent_reading as agent
import research_studies as dory
import scifact_certification as sci


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(archive, baseline, revision):
    sources = {}
    study_paths = [sci.STUDY_PATH, dory.DORY_POLICY.split("#")[0], dory.DORY_OBSERVATIONS.split("#")[0]]
    replays = [dory.SITE_REGISTRY + "/" + name for name in
               ("three-paper-selection-replay.zip", "dory-serving-depth-replay.zip")]
    routes = [
        "index.html", "llms.txt", "agent-index.json", sci.EXPORT, dory.DORY_POLICY_EXPORT,
        dory.DORY_OBSERVATIONS_EXPORT, "agent/findings/price-wider-citation-search.json", *study_paths, *replays,
    ]
    with ZipFile(archive) as tested, ZipFile(baseline) as prior:
        for route in routes:
            body = subprocess.check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "20",
                                            agent.BOOK + route + "?verify=" + revision])
            require(body == tested.read("site/" + route), "Live bytes differ from tested artifact: " + route)
            if route in replays:
                require(body == prior.read("site/" + route), "Previously retained experiment replay changed: " + route)
            sources[route] = body

    lookup = json.loads(sources["agent-index.json"])
    sci_packet = json.loads(sources[sci.EXPORT])
    policy = json.loads(sources[dory.DORY_POLICY_EXPORT])
    observations = json.loads(sources[dory.DORY_OBSERVATIONS_EXPORT])
    finding = json.loads(sources["agent/findings/price-wider-citation-search.json"])
    require(all(packet["source_commit"] == revision for packet in
                (lookup, sci_packet, policy, observations, finding)), "A live route has the wrong revision")
    for route in (sci.EXPORT, dory.DORY_POLICY_EXPORT):
        require(route.encode() in sources["index.html"] and route.encode() in sources["llms.txt"],
                "Missing exact compact entry route: " + route)
    for route in (sci.EXPORT, dory.DORY_POLICY_EXPORT, dory.DORY_OBSERVATIONS_EXPORT):
        require(len(sources[route]) <= agent.COMPACT_READ_BYTES, "Compact budget exceeded: " + route)
    require(sci.FOLLOW_UP in sci_packet["text"], "Missing SciFact follow-up gate")
    require(sci_packet["url"] == agent.BOOK + sci.STUDY_PATH + "#" + sci.ANCHOR, "Wrong SciFact citation")
    require(all(f'id="{target}"'.encode() in sources[route] for route, target in
                zip(study_paths, (sci.ANCHOR, dory.DORY_POLICY.split("#")[1], dory.DORY_OBSERVATIONS.split("#")[1]))),
            "A canonical passage anchor is missing")
    roles = dict(selection=agent.BOOK + dory.DORY_POLICY, observations=agent.BOOK + dory.DORY_OBSERVATIONS)
    require(policy["url"] == roles["selection"] and observations["url"] == roles["observations"]
            and policy["citation_roles"] == observations["citation_roles"] == roles,
            "Missing or incorrect Dory citation roles")
    require(observations["reading"]["selection_section_url"] == agent.BOOK + dory.DORY_POLICY_EXPORT,
            "Missing direct link from observations to selection")
    result = json.loads(subprocess.check_output(
        ["git", "show", f"{revision}:{dory.DORY_STUDY}/results.json"], cwd=ROOT))
    checkpoint = policy["fixed_checkpoint"]
    columns = ("workload", "depth", "accepted", "attempted", "p95_seconds", "peak_reserved_kv_mib", "seconds_per_accepted")
    require(checkpoint["columns"] == list(columns) and checkpoint["rows"] ==
            [[row[key] for key in columns] for row in result["summary"]], "Dory rows differ from retained evidence")
    return dict(revision=revision, routes={route: hashlib.sha256(body).hexdigest() for route, body in sources.items()},
                bytes={route: len(body) for route, body in sources.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("revision")
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    result = verify(args.archive, args.baseline, args.revision)
    staged = args.receipt.with_suffix(".tmp")
    staged.write_text(json.dumps(result, indent=2) + "\n")
    staged.replace(args.receipt)
    print(f"Verified {len(result['routes'])} exact live files at {args.revision}")


if __name__ == "__main__":
    main()
