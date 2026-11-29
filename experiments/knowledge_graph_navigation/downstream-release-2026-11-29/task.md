You are assessing a proposed release-status gateway for the project in brief.md.
Use inputs.jsonl and the sources available through sources.py. Evidence scope
matters. Use the same policy for computing results in your program and
explaining the decision. Consult the protocol if uncertain.

Tools and outputs are local. Run python3 sources.py to list source names,
python3 sources.py SOURCE to print a source, or python3 sources.py SOURCE FILE
to copy the same bytes into your workspace. Use those commands for source
material and make at most 12 source opens. Do not read other workspaces,
modify inputs, use the network, or inspect scoring fixtures. Test your
program against the supplied trace.

Deliver analysis.py and decision.json in this directory. Use Python 3.11
standard library only. We will run python3 analysis.py TRACE.jsonl from the
same directory. The program must work on new valid traces and reject traces
with unmatched bursts or callers with a nonzero exit. If you reuse a source
program, either put it at analysis.py or keep its helper files beside it.

The program's stdout must be JSON with a "strata" object keyed by stratum.
For each stratum, include "decision" ("direct", "gateway" or "unresolved")
and an "arms" object keyed by "direct" and "gateway". Each arm must report
"calls", "verified", "false_closures", "held", "requests", "http_bytes"
and "p95_ms". Report null for unmeasured work.

In decision.json, report a "by_stratum" object keyed by stratum whose values
are the same placement choices as above. Also include "citation" (the
exact determining protocol or book URL), "scope" (what the supplied and
public runs justify) and "first_test" (one concrete deployment follow-up,
including the data, comparator, stakes, eligibility criteria, and what
would change the decision). Keep the handoff brief. Report only completion
to the caller.
