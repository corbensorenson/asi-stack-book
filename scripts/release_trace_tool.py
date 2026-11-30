"""Publish the release-trace analyzer and its citable research guidance."""

import ast
import hashlib
from html import escape
from pathlib import Path
from textwrap import fill

PUBLIC_ROOT = "https://corbensorenson.github.io/asi-stack-book/"
FILENAME = "release-trace.py"
TOOL_PATH = "products/evidence-registry/" + FILENAME
STUDY_PATH = "products/evidence-registry/study-matched-release.html"
ANCHOR = "compare-your-release-trace"
CITATION = PUBLIC_ROOT + STUDY_PATH + "#" + ANCHOR
RESULT_ANCHOR = "release-crossover-decision"
RESULT_PAGE = "products/evidence-registry/release-crossover-result.html"
RESULT_EXPORT = "agent/passages/" + STUDY_PATH.removesuffix(".html") + "/anchors/" + RESULT_ANCHOR + ".json"
POLICY_EXPORT = "agent/passages/" + STUDY_PATH.removesuffix(".html") + "/anchors/" + ANCHOR + ".json"
SOURCE = "experiments/matched_publication_boundary/crossover/analyze.py"
EXTENSION = "scripts/release_trace_provenance.py"
RIGHTS = (
    "All rights reserved for this living revision under the repository rights policy. "
    "Obtain a written grant before redistributing or adapting these exact bytes."
)
PROVENANCE = (
    "Supply --ledger LEDGER.json from the scheduler and authoritative commit store. "
    "The analyzer compares every scheduled caller with the trace and derives the expected "
    "digest at decision time. With trace-only inputs it reports a descriptive choice and "
    "leaves placement unresolved. Ledger checking requires trustworthy source exports, "
    "a common timebase within each burst, and complete history through the decision window."
)
METHOD = (
    "Pair bursts under matched authority, observations, deadlines and freshness. Score every "
    "attempt, including holds. Charge all HTTP requests and bytes on both hops, including "
    "start lines, headers and bodies. Use null for an unmeasured total."
)
RULE = (
    "Apply the gates per workload stratum. Both arms need zero false closures and the candidate "
    "must verify at least as many callers per paired burst. Neither HTTP work total can rise "
    "and at least one must fall. All-attempt nearest-rank p95 from scheduled arrival must be "
    "at most 3 ms above the rival by default. Set any deployment margin before seeing outcomes."
)
RECIPROCAL = (
    "Apply the same gates in both directions. If neither arm qualifies, keep placement "
    "unresolved. For example, direct uses eight requests and 7,200 bytes. Gateway uses six "
    "requests with bytes missing. Keep placement unresolved until all work is measured. "
    "If the gateway's recovered total exceeds 7,200 bytes and other gates stay fixed, "
    "neither qualifies: direct uses more requests and gateway uses more bytes."
)
FIRST_TEST = (
    "Reserve untouched release lineages and freeze separate strata for caller overlap, "
    "direct cache sharing and revision timing. Compare the gateway in shadow with direct "
    "single-flight and shared bounded caching wherever feasible. Capture the roster and "
    "commit history outside both arms. Hold rollout on missing hop costs, incomplete coverage "
    "or stale acceptance. Apply all work, closure and latency gates in each stratum before pooling."
)
SCOPE = (
    "The published crossover covers eight repeated synthetic lineages on one host. "
    "The analyzer checks supplied records. It depends on the operator for source independence, "
    "history completeness, clock alignment, matched conditions and HTTP counter integrity."
)
FIELDS = (
    "Trace JSONL rows have pair, stratum, lineage, arm, requests, http_bytes, calls. Calls "
    "carry id, observed_digest (null for hold), and decision_ns with ledger mode. "
    "For trace-only mode provide expected_digest and decision_ms. A ledger JSON object has "
    "sources (schedule and commits labels), and bursts. Each burst has pair, arm, stratum, "
    "lineage, scheduled_ns (caller ID to timestamp), commit_timeline (ordered [ns, digest] "
    "pairs), and decision_window_ns ([start, end]). Use one timebase per burst and arm."
)


def analyzable_script(source: bytes, extension: bytes) -> bytes:
    """Use the pinned study's arithmetic with the public provenance CLI."""
    lines = source.decode().splitlines(keepends=True)
    tree = ast.parse(source)
    if ast.get_docstring(tree, clean=False) is None:
        raise ValueError("The pinned release analyzer must start with a module docstring")
    statement = tree.body[0]
    cli, = (node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    doc = "\n\n".join((
        "Compare release traces. Run: python3 release-trace.py TRACE.jsonl --ledger LEDGER.json",
        f"Exact citation for this analysis policy and first test\n{CITATION}",
        *(fill(paragraph, width=88) for paragraph in (PROVENANCE, METHOD, RULE, RECIPROCAL, FIRST_TEST, SCOPE, FIELDS, RIGHTS)),
    ))
    core = "".join(lines[statement.end_lineno:cli.lineno - 1])
    core = core.replace("def compare(rows):", "def compare(rows, latency_margin_ms=LATENCY_MARGIN_MS):")
    if core.count("LATENCY_MARGIN_MS") != 4:
        raise ValueError("The pinned analyzer's latency policy changed")
    core = core.replace("<= LATENCY_MARGIN_MS", "<= latency_margin_ms")
    core = core.replace('"latency_margin_ms": LATENCY_MARGIN_MS', '"latency_margin_ms": latency_margin_ms')
    public_cli = extension.decode().split("\n", 1)[1]
    # Keep imports together in the standalone artifact.
    core = core.replace("import argparse\n", "import argparse\nimport hashlib\n")
    public_cli = public_cli.replace("import hashlib\n", "", 1).lstrip()
    return ("".join(lines[:statement.lineno - 1]) + '"""' + doc + '\n"""\n'
            + core + public_cli).encode()


def artifact(read, revision):
    body = analyzable_script(read(Path(SOURCE)), read(Path(EXTENSION)))
    return body, {
        "url": PUBLIC_ROOT + TOOL_PATH,
        "citation": CITATION,
        "source_commit": revision,
        "sha256": hashlib.sha256(body).hexdigest(),
        "reuse": RIGHTS,
        "rights_url": f"https://github.com/corbensorenson/asi-stack-book/blob/{revision}/LICENSE.md",
        "use": "Use --ledger with scheduler and commit exports. Without it, the descriptive choice leaves placement unresolved.",
    }


def policy_html(metadata) -> str:
    return "".join(f"<p>{escape(paragraph)}</p>" for paragraph in (PROVENANCE, METHOD, RULE, RECIPROCAL, FIRST_TEST, SCOPE)) + (
        f'<p data-agent-verification>{escape(FIELDS)}</p>'
        f'<p data-agent-verification>{escape(metadata["reuse"])} <a href="{escape(metadata["rights_url"])}">Rights and source revision</a>. '
        f'SHA-256 <code>{metadata["sha256"]}</code>.</p>'
    )
