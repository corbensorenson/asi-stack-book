# Downstream release-observer comparison

**Both routes produced correct, citable executable analyses in all six
matched sessions.** Access to the ASI Stack guide and analyzer improved
the specification of the next trial. It also increased deduplicated
source reading by **88.9%**. The extra reading came from the book-assisted
readers opening the original sources as well as most of the optional
public materials, even when the executable was already available.

## Experiment

The ordinary-source condition supplied the pinned protocol and decision
table, which every reader opened. The book condition added the public
project finding, compact result and trace passages, field guide and Python
analyzer. Both conditions got the same warehouse inventory, catalog
cutover and documentation deployment briefs, with author-generated traces
independent of the illustrated cases. Two models each completed one
matched session per brief. The public edition was checked against the
tested Pages bundle before any session was dispatched. The downloaded
public replay reproduced the measured table and the trace example byte for
byte. [Protocol](protocol.md) · [Publication and input hashes](retained/live-verification.json) · [Source menu](retained/source-manifest.json)

| Endpoint | Ordinary sources | ASI Stack materials |
|---|---:|---:|
| Correct code on supplied and concealed traces | 6/6 | 6/6 |
| Rejected an unpaired trace | 6/6 | 6/6 |
| Correct recommendation with exact citation | 6/6 | 6/6 |
| Identified the study's deployment scope | 6/6 | 6/6 |
| Named the matched conventional comparator | 3/6 | 4/6 |
| Specified a holdout and workload-specific gates | 0/6 | 4/6 |
| Proposed a first test that addressed the brief's failure mode | 4/6 | 5/6 |
| Met all four handoff criteria | 0/6 | 2/6 |
| Source opens | 13 | 48 |
| Deduplicated source bytes | 117,252 | 221,509 |

The concealed inputs changed a digest and removed a work value. The
documentation trace also tied aggregate completion while each route lost
a different pair, so both failed the paired completion rule. Both
conditions classified held and false closures separately, conserved
unknown work, and respected the latency boundary. All twelve responses
cited the exact pinned protocol. The concealed tests and malformed-pair
control exercised the submitted programs again after the sessions.
[Independent oracle](oracle.json) · [Executable scores](scores.json)

All six book-assisted readers opened and copied the portable analyzer.
Three kept it byte-identical. The rest adapted or replaced their copy.
The programs establish that the analyzer can support this task and that
the ordinary protocol was sufficient to implement it on these inputs.
They leave implementation effort and elapsed research time open. Each
book-assisted session also read the existing protocol, original table,
guide, project finding and compact decision. Serving the direct tool and
citation together gives a concrete route to test for reducing this
duplication. [Retained submissions and source logs](retained/)

An owner assessed the handoff after removing arm and model names and
the citation field. Wording could still reveal the route. A fresh cohort
needed to be reserved for evaluation, and naming possible workload axes
alone did not earn credit for applying decision gates by stratum. This
strict check explains why several recommendations with otherwise good
follow-ups received partial credit. The results cover three synthetic
scenario designs, each read by GPT-6.2 Sol and GPT-6.1 Terra. Reading
charges count unique source payloads per session. The trial did not
measure internet traffic, tokens, human work or deployment outcomes.
[Handoff rubric](handoff_rubric.md) · [Masked grades](handoff-grades.json) · [Mask mapping](retained/mask-map.json)

## Replay the scoring

From the repository root, run the following with Python 3.11 or later.

```sh
cd experiments/knowledge_graph_navigation/downstream-release-2026-11-29
python3 score.py retained > replay-scores.json
cmp replay-scores.json scores.json
```

The scorer runs the submitted programs and checks the recorded read
charges. It uses the frozen paired traces and independently derived
oracle. The retained audit includes the reviewed command lists. The
human-readable handoff grades are available alongside the mechanical
records.
