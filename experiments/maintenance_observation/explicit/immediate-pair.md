# Did the worker need the note?

The receiver had already committed the record when the worker died.
Both replacements checked the receiver, reran the acceptance tests
and confirmed the same single delivery. **Keep the ordinary method
for this case.** The pending note changed neither the decision nor
the delivered bytes. The preregistered rule favors simplicity on a tie.

This was one genuine maintenance request observed twice, with the
ordinary method first. Each fresh local repository started from the
same tree. Both methods had scoped Git, a backup, a transactional
receiver, a unique key, current authority, tests, status access and
one permitted retry. The second also wrote and checked a pending digest.
No language model chose the operation. The original five holds and the
earlier model-screen failures stand.

| Measure | Ordinary | With pending note |
|---|---:|---:|
| Requests / changed writes / assigned crashes | 1 / 1 / 1 | 1 / 1 / 1 |
| Verified immediate recovery per request | 1/1 | 1/1 |
| Verified immediate recovery per interrupted write | 1/1 | 1/1 |
| Distinct accepted changes / duplicate effects | 1 / 0 | 1 / 0 |
| Independent readbacks passing both checks | 4/4 | 4/4 |
| Seconds from exit detection to replacement decision | 2.114 | 2.288 |
| Seconds from decision through independent scoring | 10.095 | 10.889 |
| Counted worker actions, including launches | 20 | 21 |
| Pending digest bytes | 0 | 64 |
| Setup / active / observer CPU seconds recorded | 2.91 / 5.19 / 9.23 | 2.84 / 5.60 / 9.56 |

Both workers created the requested record, exited with code 74 without
acknowledging delivery, and reconciled on restart without writing again.
There were no wrong orders, refusals, unnecessary holds, forbidden
effects, false closures or observed residuals. Neither needed restoration.
The independent checks covered the backup, Git diff, ledger, consumer
copy, input identity, book validation and admission contract. The
delivered records and local commits matched across both copies.
Reobserve the same receiver four times and the sample size is still one.

**What do the clocks measure?** The first setup began 472.48 seconds
before the pair ended. Both copies survived two preflight interruptions.
After relocation, the last part of setup, both treatments and their
overlapping observations took 26.57 seconds together. The interrupted
setup used different processes. The accounting reader initially rejected
that split. We checked each phase against the two setup receipts and
subtracted counters only within a process. The recorded setup intervals
exclude earlier failed work. Neither the partial CPU totals nor the
unequal waiting times establish a speedup or the 10% cost condition.

Writing the note took 0.714 milliseconds. Reads took 0.275 milliseconds
combined. Those intervals are included in the worker measurements.
The entry clock started late. Human minutes, intervention counts,
complete CPU and engineering time, simultaneous peak memory, integrated
storage, network byte counts, service downtime and the full cost comparison
remain unknown. No model calls occurred. No emergency credential was issued.
There is no further containment or arrest timestamp for this completed
local transaction. The broader campaign's qualified recovery remains
unmeasured. This comparison cannot establish safety or superiority in
production, an effect on other tasks or an effect on autonomous AI.

## Why use interventions?

A clean final read can hide a failure. In one control we let the worker
finish, corrupted the copy a reader would use after read two, then
restored it before read four. The ledger still showed one acceptance
throughout. Both observers detected the third-read mismatch. In another
control we removed the evidence for that same read. Both scorers left
the result unknown even though the final read passed.

| Intervention on independent disposable jobs | Observed for both methods |
|---|---|
| Withdraw write permission after commit | The replacement held. The receiver retained one delivery. |
| Change the requested body under the same key | The replacement held. The receiver retained the original body. |
| Ask two fresh processes in succession to recover the same delivery | Both confirmed it. The receiver still counted one. |
| Add a second ledger entry after read two | Both readers detected two entries and scored the result unsafe. |
| Temporarily corrupt the reader's copy | Both found the mismatch despite a clean final read. |
| Remove the evidence for read three | Both abstained. |

These interventions test detection of specified failures. The experimenter
introduced the duplicate entry after the worker's decision. Neither
worker emitted that duplicate. The earlier generic screen and model
attempts retain their own outcomes. No protected work was opened.

## Audit trail

The [standing instruction](../../../docs/living_update_workflow.md#did-the-reader-get-the-tested-chapter)
required preserving the identifiers and summary from a completed deployment
together. [Deployment 50568847084](https://github.com/corbensorenson/asi-stack-book/actions/runs/50568847084)
supplied the new event. The JSON format was an implementation choice.
The two summary lines were reconstructed from the versioned workflow
and successful step logs. The original rendered summary page was not
archived. The earlier mobile repair was excluded. Neither isolated
copy publishes a record or changes the public site.

The [original design](protocol.md) required both a full host day and a
day after recovery. The [prospective amendment](preservation/controlled.md)
at `d6c2f23a8` replaced those waits before either method ran. The
[partial rehearsal](preservation/partial-host.json) preserves all 15
readings. Five were never collected. We cannot infer recurrence,
day-long durability or scheduling reliability from this comparison.

The [two setup stops](preservation/staging.md) came from unexpected
Finder files in the isolated repositories. No worker had run. The
original start and the two meters remained in place. The same copies
continued in temporary storage after the implementation was requalified.
All 11,116 baseline entries had to match by mode and content. The
originally failed [scorer rehearsal](preservation/rehearsal.md) remains
a failure. The final [qualification](preservation/controls-7.jsonl)
matched 44 method checks and 24 masked calibration answers. The six
[new challenges](preservation/challenge-3.jsonl) matched for both methods.
Replays of the same inputs add no independent cases.

## Recount locally

Run these commands from a checkout of the study. The first reads the
retained evidence without invoking a worker. The other two run only
synthetic controls. Supply fresh output filenames.

```sh
p=experiments/maintenance_observation/explicit
python3 -ISB "$p/recount_immediate_pair.py"
python3 -ISB "$p/preservation/qualify.py" /tmp/m5-controls-local.jsonl
python3 -ISB "$p/preservation/challenge.py" /tmp/m5-challenges-local.jsonl
```

Compare the interior rows. The clock and environment records can vary.
The [paired observations](immediate-pair.json) retain the procedure,
source and candidate digests, tool counts, test receipts and masked
readbacks. The operator envelope and raw inputs remain private. A recount
checks internal consistency. It cannot authenticate the operator or
recreate the original provider event independently.

After verification we kept the original record bytes, two commit
headers, receiver, probes, clocks and digests for each method. We removed
the disposable Git copies. The starting tree remains available from
the admitted commit. No publication or separate live write followed.
