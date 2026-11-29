"""Publish the release-trace analyzer and its citable research guidance."""

import ast
from html import escape
from textwrap import fill

PUBLIC_ROOT = "https://corbensorenson.github.io/asi-stack-book/"
FILENAME = "release-trace.py"
TOOL_PATH = "products/evidence-registry/" + FILENAME
STUDY_PATH = "products/evidence-registry/study-matched-release.html"
ANCHOR = "compare-your-release-trace"
CITATION = PUBLIC_ROOT + STUDY_PATH + "#" + ANCHOR

METHOD = (
    "Pair the same bursts and caller IDs under matched authority, observations, deadlines and freshness. "
    "Score every attempt, including holds. Compare accepted SHA-256 digests with the independently "
    "recorded commit at decision time. Charge all HTTP requests and bytes on both hops, including start "
    "lines, headers and bodies. Use null for an unmeasured total. Recover authoritative commit history "
    "before grading a trace that lacks expected digests."
)
RULE = (
    "Apply the gates separately in each workload stratum. Both arms need zero false closures, and the "
    "candidate must verify at least as many callers in every paired burst. Neither HTTP work total can "
    "rise and at least one must fall. All-attempt nearest-rank p95 from scheduled arrival must be at "
    "most 3 ms above the rival. Keep placement unresolved if a gate fails or total work is unknown."
)
FIRST_TEST = (
    "Before tuning or opening outcomes, reserve untouched release lineages and freeze separate strata "
    "for caller overlap, direct cache sharing and revision timing. On those held-out bursts, compare "
    "the gateway with direct single-flight checking and a shared bounded cache wherever feasible. "
    "Run in shadow and hold rollout if the expected digest cannot be established or a stale digest is "
    "accepted. Recover missing inner-hop telemetry before comparing work. Check all gates in each "
    "prespecified stratum before reporting pooled totals, including paired verified outcomes and "
    "queue-inclusive p95. Deploy only within an eligible stratum."
)
SCOPE = (
    "The public crossover used eight repeated synthetic lineages and separately addressed HTTP "
    "processes on one host. A new trace supports only its own comparisons. The published 3 ms "
    "allowance is a study choice. Freeze and report any different deployment margin."
)


def analyzable_script(source: bytes) -> bytes:
    """Preserve the audited decisions and add help with an unbroken citation URL."""
    text = source.decode()
    tree = ast.parse(text)
    if ast.get_docstring(tree, clean=False) is None:
        raise ValueError("The pinned release analyzer must start with a module docstring")
    statement = tree.body[0]
    lines = text.splitlines(keepends=True)
    doc = "\n\n".join((
        "Compare paired release-observer traces. Run: python3 release-trace.py TRACE.jsonl",
        f"Exact citation for this analysis policy and first test\n{CITATION}",
        *(fill(paragraph, width=88) for paragraph in (METHOD, RULE, FIRST_TEST, SCOPE)),
        "Input: one JSON Lines object per arm and burst. Fields: pair, stratum, lineage, arm, "
        "requests, http_bytes, calls. Each call has id, expected_digest, observed_digest "
        "(null on a hold), decision_ms. Use one direct and one gateway row per pair.",
        "Use this executable and cite the policy above once it answers the question. "
        "Open the pinned protocol or replay from that citation for a measurement or provenance audit.",
    ))
    body = "".join(lines[statement.end_lineno:])
    original = "argparse.ArgumentParser(description=__doc__)"
    if body.count(original) != 1:
        raise ValueError("The pinned analyzer's CLI help signature changed")
    formatter = "argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)"
    return ("".join(lines[:statement.lineno-1]) + '"""' + doc + '\n"""\n' +
            body.replace(original, formatter, 1)).encode()


def policy_html() -> str:
    return "".join(f"<p>{escape(paragraph)}</p>" for paragraph in (METHOD, RULE, FIRST_TEST, SCOPE))
