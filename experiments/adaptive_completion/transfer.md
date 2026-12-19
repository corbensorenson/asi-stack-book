# Would Reader vocabulary help complete a different document?

December 15, 2026 · local transfer design before target scoring · H05, H06, H09

## Decision

[E11](README.md) improved first suggestions on all five subsequent Reader
units. Its 1.97 percentage point mean gain cleared the one-point floor.
The approved service has expired. Reconstruct the two estimators offline.
Does adding the **same** earlier examples clear that floor in other writing?
Retaining book-specific phrases could help a technical author but could
also displace common words in unrelated prose. Extra context from the
current document could make the historical examples redundant.

The proxy for `adjudicated-persistence-and-the-adaptive-commit-boundary.core`
is exact word recovery in these named texts. No service authority, judgment
about teaching, causal claim about writers, general architectural conclusion
or support change travels with it. New material here means unscored by
these predictors in E11. The public files already existed and some have
been read by the investigator. This is an internal prospective measurement
on fixed corpora, without external registration or blind human review.

## Two target collections

1. Take all 89 technical chapters in manifest order at the E11 Git commit.
   Group by the four parts, with 29, 24, 18 and 18 chapters. Use QMD body
   text after front matter, ignoring fenced blocks. This is a change of
   register within the same project. Related ideas and phrases recur.
2. Take the module, class and function docstrings in source order from
   these CPython 3.12.5 standard library files. Use AST extraction without
   importing target modules for data, include async functions, and keep
   original line breaks. Pin source hashes before scoring. Each row is
   one family of five files, chosen for topic coverage and local availability.

| Family | Modules |
|---|---|
| Text | difflib, string, textwrap, pprint, csv |
| Numbers and dates | calendar, fractions, statistics, _pydecimal, random |
| Files | pathlib, shutil, tempfile, tarfile, zipfile/__init__ |
| Runtime | contextlib, functools, inspect, enum, dataclasses |

Use only local copies for computation. Retain hashes, counts and decisions.
The Reader and technical texts remain under the project's rights terms.
The Python distribution retains its own license. No target text is bundled.

Use the original line filter and word task. Remove duplicates after stripping,
case folding and collapsing whitespace, excluding matches to **any** of the
26 Reader units. Reset the exclusion set to that Reader set at the start of
each collection. Within a collection keep the first occurrence. Report
removed lines. Exact-line filtering cannot remove paraphrases or fragments
that span different line breaks. A missing, altered, empty or unparseable
document stops the measurement. Never drop a difficult family.

## What stays fixed

Use E11 Units 1–4 for the fixed model and 1–12 for memory. Require identical
training pairs, settings and learned table digest to the original run.
Reuse the single preceding word when possible, prefix otherwise, breaking
count ties alphabetically. Every target word has at least four letters.
Inputs are the preceding word and the first two letters. Score top-one
accuracy over all targets, counting silence as an error. Compare both
frozen predictors and repeat with a conventional local cache on each.
The cache remembers the **last** actual word for the same preceding word
and prefix, including line starts. It overrides only after the first
occurrence, updates after answering and resets between documents. No
other target-derived learning. Audit all predictions with a second
implementation. Report gains and losses separately, including changes
after the cache is added. A cache can improve both models or hurt both.

## Sensitivity and stopping

Treat each collection separately. It is a census of the specified files.
Average paired percentage-point differences within each document, then
give each document equal weight within its family and each family equal
weight. A family with many words cannot decide the result on its own.
Use all four family means and the minimum and maximum after omitting
one family. Also report the worst document, pooled counts and workload.
The two implementations and repeated predictions of a word do not supply
extra samples. No population confidence intervals, random seeds or
independent-observation claim. The omission range is a stress test for
family mix. It says nothing about an unseen fifth family.

Use exact fractions. Apply these rules separately to memory minus fixed,
with and without local caching. No pooled or best-of-two decision.

- If every three-family mean is at least +1 point and no family loses
  more than 1 point, the bounded gain survives.
- If every three-family mean is at most −1 point and no family gains
  more than 1 point, the bounded loss survives.
- If all four family means lie strictly between −1 and +1, no family
  reaches the useful margin here. An average close to zero alone cannot
  establish that result.
- Otherwise report sensitivity to the mix, including a strong result
  driven by one family. Do not infer equivalence or harm.

Keep the earlier examples as a candidate for that collection only when
both comparisons clear the gain rule. Otherwise keep the conventional
alternative and identify which comparisons failed. Timing is diagnostic.
Report fit and scoring costs, answers and abstentions, active cache entries
and model bytes. Do not price reader time from elapsed CPU time.

Freeze the task, files, scoring and code before measuring targets.
Zero model searches, extra seeds, post-opening fixes or retries. One
pre-opening implementation repair allowed on controls only. Test a
known gain and loss at the exact threshold, a tie, one-family dependence,
missing cases, a favorable repeated context, a misleading repeat and
first-occurrence leakage. Require both implementations to agree on the
training example reconstruction and predictions. Any parser, coverage
or evaluator failure ends this attempt as N0. A broken learner ends it
as N1. A corpus mismatch for a broader use is N2. Valid adverse numbers
stay confined to these exact predictors and files. A different model,
cache rule, language or use case requires a fresh design and denominator.
Repeating a frozen run only verifies reproducibility.
