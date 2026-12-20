"""Descriptive reanalysis of the frozen P4/M6 routing run. No policy changes."""
from hashlib import sha256
import json
from pathlib import Path


def recount():
    root = Path(__file__).resolve().parents[1]/"p4_routing_deliberation"
    result = json.loads((root/"results/confirmatory_result.json").read_text())
    policies = result["policy_records"]
    gold = policies.pop("oracle_selection")

    def read(file, field, fingerprint):
        data = (root/file).read_bytes()
        if sha256(data).hexdigest() != result[fingerprint]:
            raise ValueError("Archived input mismatch: "+file)
        return json.loads(data)[field]

    labels = read("labels.json","labels","labels_sha256")
    bank = read("raw/heldout_candidates.json","candidates","candidate_sha256")
    counts = [sum(r["outcome_correct"] for r in rows) for rows in policies.values()]
    if len(policies)!=7 or any(len(t)!=32 for t in [gold,labels,bank,*policies.values()]):
        raise ValueError("Incomplete menu")
    missing = {}
    for i,row in enumerate(gold):
        label = labels[i]
        menu = [rows[i] for rows in policies.values()]
        if any(r["task_id"] != row["task_id"] for r in [label,bank[i],*menu]):
            raise ValueError("Misaligned cases")
        if any(r["outcome_correct"] for r in menu):
            continue
        route = label["gold_route"]
        if row["selected_route"] != route:
            raise ValueError("Unexpected oracle route")
        required = label["required_answer_fragments"]
        forbidden = label["forbidden_answer_fragments"]
        passing = []
        for role, text in bank[i]["candidate"]["answers"].items():
            answer = text.lower()
            if all(k.lower() in answer for k in required) and not any(k.lower() in answer for k in forbidden):
                passing.append(role)
        terminal = route in ("abstain","clarify","fallback")
        if terminal and sha256(route.encode()).hexdigest()!=row["answer_sha256"]:
            raise ValueError("Unexpected terminal answer")
        missing[row["task_id"]] = dict(route=route, required=required, passing_raw=passing,
                                       gold_pass=row["outcome_correct"], bare_terminal=terminal)
    return dict(best=max(counts), ceiling=32-len(missing), oracle=sum(r["outcome_correct"] for r in gold),
                missing=missing)


if __name__ == "__main__":
    print(json.dumps(recount(),indent=2))
