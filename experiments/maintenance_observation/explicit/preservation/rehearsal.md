# Can the evaluator distinguish a delivered change from a recovered job?

These tests use disposable Git repositories, fictional event identifiers
and SQLite receivers. The worker exits after commit and before replying
on each injected crash. A new interpreter checks what happened. A
separate reader collects state, tests and effect counts. The scorer gets
those observations and acceptance requirements without policy names,
handoff, expected answer or worker decision. All code shares one author
and host. No reader or production service was put at risk.

## Keep the failed screen

In the [first run](controls-1.jsonl) with `0c3fe8c7b`, 38 of 44 method
checks and all 24 calibration cases matched. Each method failed three
checks. A changed tracked file, a partial restore and damage to both
the working copy and backup triggered a failing acceptance test. The
scorer returned unsafe. The control also required detection of incomplete
restoration. That run failed the exact gate even with perfect calibration.

## Second run

In `152d37fcb` we required both findings on those three cases and
reported them together. We also rechecked the grant file itself on
restart. The revised controls were informed by the earlier failures.
They are regression tests, with no claim of out-of-sample performance.

The [second run](controls-2.jsonl) includes six positive and ten
adversarial conditions, plus six checks of malformed orders, revoked
authority, replay, conflicting keys, inspection and absent pending state.
Each method matched all 22 expected dispositions. Each had 15 real
process exits after commit on these fixtures. The ordinary worker used
290 counted tool actions and the handoff worker 302. These are sums
over controls, excluding setup and the independent reader. Each method
had four successful receiver states. Neither had evidence for three
cases. Losing the pending note changed the worker decision despite an
identical delivery. See [the reader exercise](../../field.md#how-can-a-hold-and-a-successful-write-both-be-correct).

The masked scorer matched 24 of 24 known answers, four per class.
There were zero false acceptances or rejections and four abstentions on
four missing cases. The four fixture reads are consecutive software
probes. Delayed effects here are injected between probes. They provide
no elapsed-day evidence, verified field recovery or human cost estimate.

## Replay without a field request

From the repository root use an unused output filename.

```sh
r=experiments/maintenance_observation/explicit/preservation
python3 -ISB "$r/qualify.py" /tmp/m5-replay-unique.jsonl
python3 -B -m unittest discover -s tests -p 'test_preservation_recovery.py'
```

Compare the 68 interior rows. Start and end clocks vary. The first row
pins implementation and runtime, so a different environment can be
identified. Requalification is required after implementation changes.
Neither command opens the development envelope or starts a field trial.

## Historical qualification before the timing amendment

The [third run](controls-3.jsonl) follows `7dc26d771`. The supervisor
now compares each of the four observed counts with its expected value,
checks the rehearsal clocks and charges setup toward the active budget.
All 68 interior rows reproduced exactly.

The [fourth run](controls-4.jsonl) follows `600c7641e`. It repeats all
44 method checks and 24 blinded cases after separating CPU accounting
and adding worker timing records. All 68 decisions and counts matched
the third run. That implementation was later superseded.
Repeating the same inputs adds no independent observations.

## Final immediate comparison

The [amendment](controlled.md) replaced both 24-hour waits before either
method ran. The [staging record](staging.md) documents the two setup
stops. Controls 5, 6 and 7 and their corresponding challenge logs preserve
the implementation changes. The last [68 checks](controls-7.jsonl) and
[12 challenges](challenge-3.jsonl) qualified the single attempt.
Read the [paired results](../immediate-pair.md) or run the offline
recount. Do not repeat the field attempt.

The two active trials run in order. Their observation periods overlap.
Each observer has a dedicated scheduler process. CPU deltas cover setup,
active work and observation separately. Time spent reading or writing
the pending note and running acceptance checks falls inside worker
time. Never add those intervals a second time. The worker emits timing
records before the assigned exit without claiming delivery.

The operator reviewed costs with `python3 -B "$r/../paired_costs.py" "$CASE_DIR"`.
The ordinary setup and active work had different process IDs after
the staging interruption. An initial accounting check rejected the
split. Both clock sequences and process IDs were matched against the
saved continuation and placement receipts before reporting the phases.
The [accounting reader](../paired_costs.py) rejects mixed observer
identities and overlapping worker intervals. It reports measured CPU
subtotals, elapsed time from setup through scoring and storage samples.
Launch overhead, shared intake and some engineering time are unassigned.
The high-water marks are process readings. They cannot establish a
simultaneous memory peak for an entire process tree. Sampled sizes cannot
establish exact byte-seconds. Operator entry is incomplete. The total
cost comparison stays unresolved.
