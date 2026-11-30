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


def certification_failures(result, observations):
    observed = {row["id"]: row for row in observations["cases"]}
    cases = {}
    totals = {arm: Counter(dict.fromkeys(CATEGORIES, 0)) for arm in result["totals"]}
    for row in result["cases"]:
        for arm, scored in row["arms"].items():
            if scored["outcome"] != "unsupported":
                continue
            candidate = observed[row["id"]]["candidates"][scored["rank"] - 1]
            if candidate["doc"] != scored["doc"] or candidate["cited"] != scored["cited"]:
                raise ValueError(f"Case {row['id']} does not match its winning reading")
            annotation = candidate["annotation"]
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
            cases.setdefault(str(row["id"]), {})[arm] = reason
            totals[arm][reason] += 1
    if any(sum(totals[arm].values()) != values["unsupported"] for arm, values in result["totals"].items()):
        raise ValueError("The diagnostic categories do not partition the original endpoint")
    return {"categories": CATEGORIES, "totals": totals, "cases": cases}
