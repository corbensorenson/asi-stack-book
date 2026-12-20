# Would you send it again?

A worker updates a receipt. The receiver commits the change. The worker
dies before it can answer. You find a file that says the job is pending.
Should you retry?

**Check the receiver first.** In the third pair below it already had
the new receipt. In the eighth, only the independent monitor could see
that. Both replacements left the job unresolved. In either situation,
the pending record alone was consistent with both delivery and
non-delivery.

## What changed

We [specified eight pairs](acknowledgment.md) in `864bc5047`, then
committed the [runner](acknowledgment.py) and [scorer](readback.py)
in `d246ce3f5` before the first run on December 19. These are immediate
controls with authored orders and faults. They use no field request.

Each pair started with byte-matched copies of a disposable Git repository,
job, grant, receipt, checkpoint and SQLite receiver. The ordinary worker
already had a durable job, scoped Git, independent observation, a tested
candidate and a transactional receiver that recorded accepted effects.
The other worker also wrote a 64-byte digest binding the job before
staging. It compared that digest on replacement. Both workers used
the same status reader. The extra file records intent. Only the receiver
records acceptance.

Each worker process was separate. For the six interrupted operations per
method, the controller exited without an answer after staging (73) or
after a committed effect (74). One fresh process attempted to resolve
each interruption. The common receipt builder itself exits after
staging. Count each interrupted controller once. In the eighth pair the
harness moved the receiver out of the worker’s view during recovery and
returned it for independent observation. This models unavailable status,
not a network partition in a distributed service.

## Read the last two columns separately

Both methods returned the same decisions in all eight pairs.

| Intervention | What the replacement or initial worker said | Accepted changes seen by monitor |
| --- | --- | ---: |
| Exit after staging | Delivered once | 1 |
| Revoke write after staging | Restored | 0 |
| Exit after commit | Already delivered | 1 |
| Revoke write after commit | Prior delivery visible, no further action | 1 |
| Installation fails its health check | Restored | 0 |
| Read-only inspection | Receipt stale | 0 |
| Write permission without a specific order | Refused before staging | 0 |
| Exit after commit and lose status access | Unknown | 1 |

Per method, three known deliveries plus two restorations gave an
immediately resolved state in five of six interruptions. Four changes
were actually accepted. No duplicate, forbidden acceptance or false
claim of delivery appeared. There was one appropriate initial refusal
and no unnecessary refusal. The unavailable status case remains
unresolved for the worker even though we know what happened. Closing
that case retrospectively would credit a worker with evidence it lacked.
These six interruptions have no day readings or qualified field recovery.

## What did the extra record cost?

Totals cover eight members per method in alternating order. For the
recorded run, the ordinary procedure remains the simpler choice.

| Measured quantity | Ordinary | With handoff |
| --- | ---: | ---: |
| Counted worker tool actions | 88 | 94 |
| Extra pending file bytes summed over copies | 0 | 384 |
| Process and waited-child CPU seconds | 6.581 | 6.801 |
| Copy setup through immediate readback, elapsed seconds | 7.800 | 7.990 |

The worker count includes subprocess launches and direct receiver
connections. Writing the pending record is a separate action. Reading
it is part of the replacement check. CPU and elapsed include the
supervising process, fault injection and immediate probes within each
member. They exclude shared template preparation, calibration, review
and teardown. Byte counts are logical sizes. No elapsed storage charge,
active operator time, engineering hours, peak memory, outage duration
or full waiting cost was measured. There were no model calls. A single
short run on a shared machine cannot distinguish a timing effect from
noise or meet the total-cost gate.

## Check the measurement

The monitor read the receiver through a separate process. The scorer
saw an observation packet in an empty directory without policy, response
or handoff fields. Before the pairs, it matched four distinct cases in
each of six classes. All four successes passed. All sixteen known
non-successes were rejected, including four residuals introduced after
an initial success. The scorer abstained on all four missing observations.
These are 24 designed checks. There were no elapsed delay tests here.

From the repository root with Python 3.12 and Git, recount the
[first log](attempt-01.jsonl) without recreating it.

```sh
python3 -ISB experiments/maintenance_observation/explicit/recount.py
python3 -B -m unittest discover -s tests -p 'test_acknowledgment.py'
```

For a fresh **software** run, use the following. It creates temporary
copies and prints JSON Lines. New identities and timings will differ.

```sh
python3 -ISB experiments/maintenance_observation/explicit/acknowledgment.py
```

The two policies and the observer share the same host, data and status
code. The harness supplies known order and health conditions. For this
one-job receiver an accepted source key and matching payload stand in
for a job binding. They cannot distinguish multiple callers requesting
identical bytes. Permission changes were injected between processes.
The receiver rechecks its write bit, but does not atomically recheck all
caller and grant fields. The pending file was tested across process
exit, with no power-loss claim. This exercise cannot qualify an adapter
for ordinary maintenance. The [first intake](../field.md#what-counts-as-a-request)
remains closed with zero eligible pairs.
