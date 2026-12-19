"""Explain failures of the original one-versus-three certification rule."""

from collections import Counter

OBSERVATIONS = "experiments/scifact_three_papers/observations.json"
STUDY_PATH = "products/evidence-registry/study-citation-retrieval.html"
ANCHOR = "citation-certification-failures"
EXPORT = "agent/passages/" + STUDY_PATH.removesuffix(".html") + "/anchors/" + ANCHOR + ".json"
RECORD = "evidence_passage:scifact-certification-failures"
FOLLOW_UP = (
    "Freeze a fresh paired claim cohort, the release thresholds and the resource cap before opening outcomes. "
    "Independently adjudicate both arms’ selected papers and cited passages, including unjudged papers. "
    "The study’s gate required the lower endpoint of the paired interval to exceed zero extra justified releases "
    "per 100 claims and at most zero additional failed certifications. "
    "Use the project’s prespecified cutoffs for a new decision, including its cap on all model readings, "
    "tokens or reviewer work. Keep the first-paper reference if a required gate fails."
)
CATEGORIES = {
    "unjudged_paper": "Selected paper has no annotation",
    "pooled_agreement": "Verdict agrees with pooled annotation",
    "incomplete_highlights": "Verdict agrees with citation annotation, but highlights are incomplete",
    "label_disagreement": "Verdict differs from available document label",
}


def paired_summary(diagnostics):
    flows = diagnostics["paired_outcomes"]
    released = sum(n for reason, n in flows["held"].items() if reason != "held")
    old = flows["label_disagreement"]
    new = sum(row.get("label_disagreement", 0) for row in flows.values())
    return (
        f'Of {released} releases after a hold, {flows["held"]["justified"]} earned credit. '
        f'Among unjudged first choices, {flows["unjudged_paper"]["justified"]} gained credit. '
        f'Of {sum(old.values())} disagreements, {old.get("label_disagreement", 0)} persisted and '
        f'{old.get("unjudged_paper", 0)} moved to unjudged papers. '
        f'{flows["held"].get("label_disagreement", 0)} new disagreements brought the total to {new}. '
        'Missing labels leave support open.'
    )


def certification_failures(result, observations):
    """Explain the fixed 213-claim cohort without changing either arm's score."""
    observed = {row["id"]: row for row in observations["cases"]}
    ids = {row["id"] for row in result["cases"]}
    arms = {"first": 1, "three": 3}
    if (result["n"] != 213 or len(ids) != 213 or ids != observed.keys()
            or len(result["cases"]) != 213 or len(observations["cases"]) != 213
            or result["totals"].keys() != arms.keys()):
        raise ValueError("Expected the same 213 unique claim IDs and both arms")
    cases = {}
    paired = {}
    flows = {}
    totals = {arm: Counter(dict.fromkeys(CATEGORIES, 0)) for arm in result["totals"]}
    for row in result["cases"]:
        key = str(row["id"])
        candidates = observed[row["id"]]["candidates"]
        if row["arms"].keys() != arms.keys() or len(candidates) != 3:
            raise ValueError(f"Incomplete comparison for case {key}")
        pair = paired[key] = {}
        for arm, scored in row["arms"].items():
            if not 1 <= scored["rank"] <= arms[arm]:
                raise ValueError(f"Invalid selection rank for case {key}")
            candidate = candidates[scored["rank"] - 1]
            if candidate["doc"] != scored["doc"] or candidate["cited"] != scored["cited"]:
                raise ValueError(f"Case {row['id']} does not match its winning reading")
            # An exchange of held and credited rows can preserve both totals.
            # Check every disposition against its selected citation before pairing.
            annotation = candidate["annotation"]
            verdict = scored["verdict"]
            if verdict not in {"CONTRADICT", "SUPPORT", "NEUTRAL"}:
                raise ValueError(f"Unknown verdict for case {key}")
            complete = (annotation and annotation["provenance"] == "citation"
                        and annotation["label"] == verdict and annotation["sentences"]
                        and set(annotation["sentences"]) <= set(candidate["cited"]))
            expected = "held" if verdict == "NEUTRAL" else "justified" if complete else "unsupported"
            if scored["outcome"] != expected:
                raise ValueError(f"Case {key} {arm} outcome disagrees with the selected citation")
            if expected != "unsupported":
                pair[arm] = expected
                continue
            if not annotation:
                reason = "unjudged_paper"
            elif annotation["label"] != scored["verdict"]:
                reason = "label_disagreement"
            elif annotation["provenance"] == "pooling":
                reason = "pooled_agreement"
            elif annotation["provenance"] == "citation" and (
                not annotation["sentences"] or not set(annotation["sentences"]) <= set(scored["cited"])
            ):
                reason = "incomplete_highlights"
            else:
                raise ValueError(f"Unexplained certification failure for case {row['id']}")
            pair[arm] = cases.setdefault(key, {})[arm] = reason
            totals[arm][reason] += 1
        flows.setdefault(pair["first"], Counter())[pair["three"]] += 1
    for arm, values in result["totals"].items():
        outcomes = Counter(row["arms"][arm]["outcome"] for row in result["cases"])
        if (sum(totals[arm].values()) != values["unsupported"]
                or any(outcomes[k] != values[k] for k in ("held", "justified", "unsupported"))):
            raise ValueError("The diagnostic categories do not partition the original endpoint")
    return {"categories": CATEGORIES, "totals": totals, "cases": cases,
            "paired_outcomes": flows, "paired_cases": paired}
