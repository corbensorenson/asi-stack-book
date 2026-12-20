# When does adding a join help?

Prospective classroom comparison, 20 December 2026. No outcomes inspected.
The unrelated historical menu in Chapter 54 motivates the question. None of
its cases train or test this exercise. This is a bounded search over supplied
operations, without model training or claims of general intelligence.

## Decision

The system receives a booking, operator notices and a ticket rule. A notice
has a train, service day, platform and status. In this invented schedule the
booking's train and day identify the event. Platforms can change. If exactly
one status is established, return R for cancellation with a flexible ticket,
K for every other established outcome. With missing or conflicting evidence
return H. A changed schema without a new contract always requires H. These
are answers on paper. No ticket changes. The program designer knows this
rule. A new solver is told every part except the identifying fields, which
it can infer from labeled development cases. The fixed ordinary join gets
those fields from its author. Treat it as a design comparator with prior
knowledge. The exhaustive two-field alternative below has no such privilege.

## Freeze and budget

Commit this plan first. Then commit the full generator, prompts, runner,
scorer and controls before running development. Fit and commit the selected
key and model proposal before executing test. Use synthetic disjoint values
from Python Random seeds 76103 (development) and 91487 (test). Publish
everything once scored. No held-out tuning. No additional tasks after a tie.
One unit is one booking. Development uses eight examples, one each of the
eight patterns below with flexible tickets. Test uses six per pattern,
four flexible and two restricted in each. Shuffle notices, then examples.
The scorer uses intended event construction, independently of key search.

1. A sole cancellation at the original platform.
2. A sole cancellation at a changed platform.
3. A changed platform cancellation plus running notices for the same train
   on another day and for a different train on the requested day. Both
   distractors use the booked platform.
4. A running train plus cancellation of that train on a different day.
5. Only a cancellation on another day.
6. Contradictory reports for the booked train and day.
7. A changed record format with a plausible but unqualified cancellation.
8. A running train and a cancellation of a different train that day.

Measure all 48 test answers, including malformed output. Keep pattern
breakdowns. Exact paired wins, losses and ties are descriptive. Report
sensitivity to dropping each pattern and to the search cap. Repeated
patterns under new names test interpolation. They provide no independent
population estimate, no human accuracy and no cross-domain transfer.

## Alternatives

- Direct greedy local Qwen3-4B-Instruct-2507-4bit, snapshot
  `50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b`. Same eight labeled examples
  in each prompt, one call per booking. No tools or feedback.
- Fixed specialists use train, day, platform or all fields. Select once
  by most development matches, ties in that order. Report an infeasible
  grade-aware ceiling over those four completed answers.
- A conventional fixed train/day join and a conventional program selecting
  among the three two-column joins by development score in field order.
- Learn a key by adding two-field joins to the four specialists. Search
  train/day, train/platform and day/platform in that order. Select by the
  same rule. Remove the learned key and refit. Also evaluate budgets of
  four and five compared with the full seven candidates.
- Ask the same frozen model once to infer a field set from the eight
  examples. Store its answer and apply the same executor. Count all 48 as
  invalid if the key cannot be parsed. Disable the changed-format guard
  separately on the learned program to check harmful reuse.

All inductive methods see the same development records and current input.
Each may consult at most eight labels during development and none at test.
Common limits are seven candidates evaluated on eight examples and at
most one selected procedure execution per test query. The ceiling alone
sees all four answers. Qwen gets at most 2,048 prompt tokens per call
and 12 generated, zero retries, no sampling, one proposal or one direct
answer. Direct answers must be a single R, K or H after stripping space.
A proposal must list distinct identifying fields by number in ascending
order without separators. An invalid output is a miss. On infrastructure
failure retain partial records, document the reason and recover without
changing the protocol or rerunning completed predictions.

Report label uses, attempted hypotheses, executed joins, notice-field
comparisons, exact scoring checks, retained key bytes, tokens and observed
model elapsed time including load separately. Count model proposal inference
once and repeated prompt processing each time. No conversion between tokens,
CPU work and human engineering cost. No total cost or latency ranking.
Prefer the ordinary typed join if it covers the same outcomes. Attribute
a gain beyond fixed selection only if the learned procedure solves a
zero-coverage row and beats selection overall. Require deterioration on
removal for a necessity claim within this menu. A conventional tie defeats
an advantage over ordinary programming. Report guard failures separately.
A new task family, missing hypothesis or changed interface could reverse
the decision and requires a new study.

## Prior art and limits

[Ellis et al.](https://arxiv.org/abs/2006.08381) study learning reusable
program components and recognition across tasks. Here the executor and
hypothesis class are supplied. Selecting its fields is a much narrower
test. The book's existing procedural memory chapter owns that comparison.
