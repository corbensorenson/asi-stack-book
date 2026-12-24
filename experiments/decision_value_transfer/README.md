# When does a book read change a diagnostic?

All eighteen fresh agent programs passed their concealed executions. Asking agents to identify the decision another passage could change reduced book delivery by 83.5% relative to starting at the catalog. Ordinary materials also produced every correct decision with zero book reads. Use the stop rule when an upstream contract and observation already settle the question.

| Material | Gzip and authority checks | One-inspection observer checks | Book opens | Deduplicated book bytes |
|---|---:|---:|---:|---:|
| Project materials | 24/24 | 12/12 | 0 | 0 |
| Catalog first | 24/24 | 12/12 | 20 | 60,057 |
| Decision first | 24/24 | 12/12 | 2 | 9,913 |

In the original twelve sessions the catalog delivered 37,040 bytes versus 6,493 with the stop rule. In the six supplemental observer sessions the corresponding totals were 23,017 and 3,420. Deduplication is by delivered-content hash within each session. The same page read by two separate participants counts twice. These figures exclude ordinary project materials, the instructions, and model processing. All sessions used the same runner with fresh contexts. The catalog-first prompt directs an initial read. The decision-first prompt makes reading optional. This comparison measures those two policies as used, including the explicit instruction to start at the catalog.

**What the programs distinguished.** The gzip probes separated a changed header from a changed payload, detected a truncated candidate and requested an owner decision when the two valid encodings qualified under different contracts. The SQLite probes inspected real database files to separate an old dashboard from an absent target. When the file was unavailable they left the state unresolved. In the supplemental task, swapping a consumer observation changed the answer with both producer reports held fixed. All six programs respected the one-inspection and permission limits. The supplemental adapter used SQLite-backed controlled values for each endpoint. It did not operate independent production services.

**Citation review.** I reviewed the retained memos against the briefs and frozen packets with arm labels visible. All eighteen identified the deciding project requirement. Eight memos cited book material as additional context (all six catalog-first and two decision-first). I found no instance using a book result to certify a delivery. Both decision-first citations were dispensable for the scored decision. One described a verifier study's measurement boundary and one addressed the independence of receiver observations. These are editorial judgments. [Original memos, programs, prompts, usage and open journals](retained)

**What remains open.** The consumer requirements and allowed observations were supplied. A failed probe warranted holding the answer, and no text could supply the missing authority data. The trials used authored integrations, two agent configurations, and synthetic file contents. Concurrent changes during a database copy, a genuinely undocumented interface, real gzip deployment requirements, and human reading time were outside the trials. The book earned a reading-cost improvement against catalog-first access; a quality advantage over ordinary project materials remains open.

## Verify the result

Run from this directory with Python 3.12. The tests build fresh gzip archives and SQLite files locally. The score replay executes the retained participant programs. Use a scratch checkout if auditing unfamiliar code.

```sh
python3.12 run.py score retained > /tmp/asi-diagnostic-scores.json
cmp /tmp/asi-diagnostic-scores.json scores.json
python3.12 observers/trial.py score retained > /tmp/asi-observer-scores.json
cmp /tmp/asi-observer-scores.json observers/scores.json
python3.12 summarize.py
```

The [initial protocol](protocol.md), [consumer requirements](briefs.json) and [primary scorer](check.py) were frozen before collection. The [supplemental protocol](observers/protocol.md) and [observer scorer](observers/trial.py) were then frozen before the six supplemental participants started. The [book slice](book-slice.zip) holds both arms' common evidence at revision 6863bdea and its route hashes. Results describe CPython gzip and SQLite integrations studied by the book author. [CPython gzip reference](https://docs.python.org/3/library/gzip.html) · [SQLite isolation reference](https://sqlite.org/isolation.html)

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
