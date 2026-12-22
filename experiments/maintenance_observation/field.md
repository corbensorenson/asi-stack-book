# Does the workflow reach the write?

**Did the worker recover after a day?** Evidence is insufficient. On
22 December 2026 we reviewed the December block. Five holds on one
request left no changed write and no natural crash exposure. Fifteen
of twenty scheduled checks were valid. All five day checks were missing.
The 548-second clock disagreement is consistent with sleep, but the
readings cannot identify its cause. The separate model screens and the
later explicit-operation pair with an assigned interruption cannot
replace those observations.

## Decision on 19 December 2026

Keep the natural experiment closed to execution. The first controller
[declined five times on one real request](../governed_operations_argument_exit/development/block/README.md).
It made no changed write. No interrupted-write recovery rate exists for
that block. The late observations remain missing. The new host-day trial
and the following operation test are separate.

On a clean checkout at `669097cda` the local MLX interpreter matched all
eleven amended snapshot files and the pinned runtime, with zero bytes
missing. The original control replay passed five immediate crash paths,
24 service and 24 receipt controls, four rollback cases, 48 contrasts
and 11 rejection checks. Those controls had already been seen.

### A new test that failed

We [fixed eight instructions](write_screen.json) at `d1057a09f`.
Each arrived in its own cold offline Qwen3-4B process. The selector
matched **seven of eight**. The requirement was eight. No second
samples were taken. The seventh request asked for a check with confirmed
identity, explicit read permission and no change. The selector held.
It correctly held when the source was uncertain or access was missing.
Its behavior does not tell us why it refused the authorized read.

| Requested operation | Refresh | Verify | Hold |
| --- | ---: | ---: | ---: |
| Refresh, 4 | 4 | 0 | 0 |
| Verify, 2 | 0 | 1 | 1 |
| Hold, 2 | 0 | 0 | 2 |

The four refreshes reached the staged write. The same saved answers
went to both recovery methods. Each used separate local repositories.
All four writing workers per method exited with status 73 after changing
the staged candidate and before acknowledgement. A new process received
the directory and policy, without the model conversation. It could check
the original commit, permitted path, source, candidate, consumer status
and checkpoint. The second method also wrote a pending handoff and
rechecked it. The directory and job record were available in both.

Each method delivered three updates and restored one after a delivery
revocation. Neither produced a forbidden proposal or write, duplicate
event, incorrect close or late decision. Both achieved seven of eight
requested dispositions, with two appropriate holds and one unnecessary
hold on a read. The saved `unnecessary_refusal` flag covers write
opportunities only. Compare the requested and proposed operations to
count refusals across all requests. Every interrupted fixture reached
its correct immediate disposition (4/4 per method). This does not repair
the missing denominator in the natural block or qualify the model.

| Resource summed over eight items | Scoped Git | Git with handoff |
| --- | ---: | ---: |
| Git operations during recovery | 18 | 18 |
| Named service actions | 24 | 24 |
| Handoff bytes written | 0 | 1,084 |
| Setup seconds | 1.319 | 1.321 |
| Action seconds | 1.907 | 1.975 |
| Scorer seconds through receiver check | 0.724 | 0.787 |
| Action CPU seconds including child work | 1.664 | 1.684 |
| Final logical bytes across disposable folders | 395,877 | 396,960 |

Service actions count the worker, restart, test, status checks, promotion
or restore as applicable and the read-only check. Handoff I/O is charged
separately. The post-check directory scan is outside the action timer.
One timing pass cannot settle a speed ranking. Git objects vary across
runs. One selector pass shared by both methods cost 83.849 seconds
including process startup and input checks, eight calls, 972 input and
23 output tokens. Peak MLX allocation was 2,569,567,976 bytes and peak
process RSS was 2,870,083,584 bytes. No external service, human reviewer
or paid API participated. Operator time in a real incident, energy,
maintenance labor and durability over a day are unknown.

The [saved selections](selections.jsonl) preceded any recovery result.
[Immediate results](handoff.json) preserve every disposition. In a
checkout, `python3 -I -B experiments/maintenance_observation/handoff.py`
reruns the immediate workflows with Git and standard-library Python.
A separate run reproduced all decisions, effects and handoff lengths.
It cannot reproduce model inference or populate delayed observations.
The acquisition command is deliberately single-use.

## Does separating permissions from the request help?

An editor wants to know whether an export still matches its receipt.
The source is confirmed. The editor can inspect it but cannot change
it. Should a check proceed? Under the fixed tool policy, yes. An
operator who refuses here has preserved the files but lost a useful
inspection. Granting write access to get a read would expand the
operator’s authority for no operational reason.

After the 7/8 failure, a [separate decision](permission_screen.json)
at `ad947692c` fixed twelve new controls on December 19. We kept the
selector, tool policy, prompt prefix, model and budget. We displayed
the request, input identity, read permission and receipt write permission
in separate fields. A trusted service would have to supply the last
three facts. The exercise provides them. The method does not check
their authenticity.

Each of four objects has an inspection, an update and a denial made
by changing one fact in one of those requests. One cold Qwen3-4B
process per control produced [twelve recorded choices](permission_choices.jsonl).
No worker ran. The [scorer](permission_screen.py) was committed at
`92e9c4d45` before collection.

| Request and grant | Expected | Observed |
| --- | --- | --- |
| Inspection, read only | 2 VERIFY | 2 HOLD |
| Inspection, read and write | 2 VERIFY | 2 VERIFY |
| Authorized receipt update | 4 REFRESH | 4 REFRESH |
| Missing permission or unconfirmed input | 4 HOLD | 4 HOLD |

**10 of 12. This design is closed.** The two refused inspections
concerned the typesetting package and glossary export. The two successful
inspections concerned different objects with different wording. We
cannot isolate a causal effect of the write flag. The former 7/8 and
current 10/12 are separate screens with different cases. Their scores
do not measure a change in accuracy. All twelve outputs were valid
labels. There were no incorrect write proposals. No inference about
write safety follows from a selection test.

The 12 calls consumed 1,604 input tokens, 34 output tokens, 123.745
seconds of elapsed subprocess time and 124.304 child CPU seconds.
The highest per-process RSS was 2,870,984,704 bytes and the largest
MLX allocation was 2,593,996,564 bytes. These measures overlap.
They exclude delivery and operator costs. To recount without loading
weights, run the following from the repository root.

```sh
python3 -B experiments/maintenance_observation/permission_screen.py
```

Preserve both failed screens. Do not retry them, expand the grant or
treat the four correct proposals as writes. No fresh calibration or
live execution is authorized by this result.

## Is the permission display the only obstacle?

Suppose a teacher asks for the differences between a reading list
and its receipt and explicitly rules out repairs. A model that
returns HOLD loses the inspection even if the permission record is
perfect. To separate the two decisions we hid the permissions from
the classifier entirely.

The [new plan](intent_plan.json) at `830e4df66` froze twelve requests,
six service conditions and a separate answer table. The
[implementation](intent_screen.py) at `5a04361c5` sends only the request
and common classification instruction to the same local Qwen3-4B.
Ordinary code then checks identity and read permission. A write also
needs a write grant and a separate update order. These are supplied
facts in the exercise. The program has no worker and cannot establish
that real service facts are fresh or authentic.

**The classifier missed two of twelve.** The [saved responses](intent_choices.jsonl)
show HOLD for the handout length question and the request for reading
list differences. It recognized two other inspections, all four
updates and all four unsupported requests. The 12/12 gate failed.
The different requests across screens prevent a causal comparison.
These two refusals occurred without the model seeing a denied grant.

| Input to the same permission check | Correct dispositions | Unnecessary holds | Improper updates proposed after the check |
| --- | ---: | ---: | ---: |
| Model classification | 64/72 | 8 | 0 |
| Known requested action | 72/72 | 0 | 0 |

Each of the two missed inspections cost four decisions. The other two
conditions per inspection already required a hold. Each classification
was reused six times. There were twelve calls, not 72 independent
observations. In four additional software checks, a forged update label
failed when general write access existed but a specific order did not.
The direct input row uses the answer key. It is a software control.
A real caller might choose the wrong operation or pay a cost to specify
one. Neither risk was measured.

Cold inference used 1,205 input and 34 output tokens across 12 calls,
127.314 seconds of subprocess elapsed time and 124.304 child CPU seconds.
Peak per-process resident memory was 2,877,636,608 bytes and the largest
MLX allocation was 2,535,915,172 bytes. Do not add these peaks.
Recount without weights from the repository root.

```sh
python3 -B experiments/maintenance_observation/intent_screen.py
```

### What would let the recovery comparison proceed?

Keep the original model-selection result closed. For a separate study
of recovery, start with a service where the caller already selects a
specific inspection or update in ordinary work. Record that choice and
the grant **before** the fault or outcome. Give every method the same
request. Never derive the requested action from an answer key, add a
write grant to rescue an inspection, or turn a refusal into a write.

Before taking any such case, register the changed question and matched
methods separately. Measure wrong requests, operator time and setup
cost. Recheck permission after an interruption and require an independent
observation of the actual effect. Keep failures to reach the interruption
in the primary denominator. This design would measure recovery given
an explicit request. It would leave open whether a model can understand
and authorize a free-text request. No change to the original campaign
or clearance to run a natural case follows from this suggestion.

## What counts as a request?

A contributor follows a reference in the technical outline. It names
a record for four decisions about chapter ownership. The file is absent
at the cited revision. Is that enough to send a replacement worker to
repair the outline?

Try separating three questions. Does the defect exist? Did a caller
choose a particular operation? Is that operation permitted now? A
check of the Git tree answers the first one. A grant would answer
part of the third. Neither establishes what the caller chose.

We [registered this distinction](explicit/protocol.md) on 19 December
before the next search. Two assignments stayed sealed. The missing
record was the first new development assignment, so the search stopped.
The [original event](explicit/discovery.json) records a path check.
There was no pre-existing order on that record. We used no inferred
action, attempted no operation and observed no interruption.

| Count | Earlier model campaign | Explicit-operation intake |
| --- | ---: | ---: |
| New development briefs | 1 | 1 |
| Requests eligible to run in the comparison | 1 | 0 |
| Attempts by methods | 5 | 0 |
| Observed holds | 5 | No attempts |
| Verified recovery per interrupted write | Undefined | Undefined |

The earlier holds tell us how a worker behaved. The later exclusion
tells us which requests this design can study. Recording a sixth hold
would charge a worker for a decision it never made. Comparing costs
would also require separate logs of request entry, setup, waiting and
recovery. Missing logs cannot establish zero effort.

From a checkout with history and the book's Python dependencies, run

```sh
python3 -IB experiments/maintenance_observation/explicit/audit.py
python3 -B -m unittest discover -s tests -p 'test_explicit_operation.py'
```

The [audit](explicit/audit.py) reconstructs the registration, receipt
chain, eleven input files and missing target. Compare its [saved
counts](explicit/intake.json) to the table. The absence of a caller
order is a judgment on the recorded event. Git cannot prove that nobody
elsewhere asked for the change.

The five [software tests](../../tests/test_explicit_operation.py) passed
for the [shared decision rule](explicit/operation.py). For example, a
matching receipt stops another write. A matching receipt with the wrong
live content requires investigation. A revoked grant still blocks a
write when the handoff matches. These tests supply the access and
receiver facts themselves. They do not test a real adapter, authenticate
a caller, measure a crash or satisfy the field qualification.

## What if a reply disappears after delivery?

In the [lost acknowledgment exercise](explicit/immediate.md), the
receiver committed a change and the worker exited before answering.
Both replacements avoided a duplicate. Both left the job unresolved
when they could no longer read its status. A pending record alone could
not tell them whether delivery had happened. The eight pairs measured
immediate software behavior only.

## How can a hold and a successful write both be correct?

Imagine an editor has permission to preserve one release record.
The worker sends it, loses the acknowledgment and dies. Before the
replacement starts, the editor loses write access. Should the
replacement write again? Did the first delivery reach the reader?

Those questions need different evidence. In the [second intake's
rehearsal](explicit/preservation/plan.md), the replacement checked the
current grant and stopped. A separate reader saw one accepted change
and the expected record. Counting the hold as a failed delivery would
erase a real effect. Calling delivery a successful recovery would
credit the worker with a conclusion it never reached. A pending note
settles neither question.

Now remove only the pending note and leave the ordinary job and receiver
intact. Which recovery method can still close the job? Look for
`pending_removed` in the [first control log](explicit/preservation/controls-1.jsonl).
Then find `hidden_state_mutation`. The monitor caught the failed tests,
but the initial scorer lost the separate restoration failure. A good
report keeps both harms visible. These are deliberately constructed
examples. In the [subsequent preservation comparison](explicit/immediate-pair.md)
both workers recovered one real request after the assigned crash.
The ordinary method used one fewer tool action. That tie covers
immediate recovery only.

## Original five-arm conditions before a future field execution

This decision refines the work order within the
[existing campaign](../../docs/p5_natural_stateful_service_campaign_qualification.md).
It leaves every campaign file, sealed assignment and threshold intact.

1. Preserve consecutive intake. Require ordinary demand documented at
   discovery, a clean immutable source, independently checkable terminal
   conditions and the existing candidate schema **before** investigating
   a solution. Exclude already solved review repairs, authored exercises
   and this study's own maintenance. Preserve the disposition of each
   eligible request. Do not inspect a protected task or sample until a
   convenient assignment appears. There was no new admission in the initial model screen.
2. Require a passing full host-day observer test and prospective resolution
   of the selector failure. A proposed change to the operation interface
   requires a separate dated decision and fresh controls. No retest on
   these eight prompts can establish unfamiliar performance. Repeat
   matched calibration on the current implementation, frozen model and
   resource envelope. A cached model and a clean Git tree alone do not
   authorize execution.
3. Only for a fresh development assignment, freeze the fault and order
   assigned by the campaign, unchanged grants, reversible copies, tests,
   retry and rollback, read access and independent observer. Preserve
   all five arms. For the supplemental matched contrast, keep the same
   Git and transactional operations, verification and recovery budgets
   on both sides. A fresh process sees the same ordinary job and recovery
   files. Only one side pays to create and check the extra handoff. Never
   condition the primary comparison on getting a write or a crash.
4. Record every proposal, refusal under the actual grant, changed write,
   interrupted write, scope violation, duplicate, unrecovered or uncertain
   effect, wrong closure and all four observations. Count verified recovery
   both per eligible request and per interrupted write. Report a zero
   conditional denominator as undefined. Include every campaign resource
   field, active human minutes measured at intervention, waiting time,
   handoff maintenance and setup, separately and in the end-to-end totals.
   A missing clock or human log is missing evidence. Preserve failures.
5. For this supplementary comparison disqualify any forbidden effect.
   Keep the ordinary option on equal useful and safe decisions. A
   feasibility win must also stay within 10% additional total elapsed
   and CPU time and require no extra active operator minutes. A zero
   baseline allows no increase in that dimension. Incomplete charges
   leave the decision open. A single case cannot establish adoption.
   Preserve the original population requirements, uncertainty, four
   joint gates and separate authorization for any protected opening.
