# P5 Effect-Complete Reference: Stateful Service Slice

**Recorded:** 2026-07-27

**Authority:** `docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md`, P5/M5

**Frozen source commit:** `88d9cc8979460636587fddbf826d62455907c42c` on `main`
**Result:** `experiments/effect_complete_service/results/2026-07-27-local.json`

## What moved

The first P5 slice showed that real subprocesses could share durable authority,
observation, rollback, compensation, and deletion records. Its nine state
classes were deterministic byte payloads. This second slice replaces that
shortcut with one small but actual stateful service boundary:

- a two-parameter predictor updated by bias-corrected Adam;
- model, optimizer, scheduler, RNG, cache, backup, derived-artifact,
  descendant, and credential state;
- a checkpoint authority selected before any protected mutation;
- a trainer process that crashes after mutation but before acknowledgement;
- a separate recovery process and inference process;
- a durable effect outbox;
- a separate localhost HTTP effect service with its own SQLite ledger; and
- a separately executed observer that reads through the effect service's
  public read boundary.

This is still a bounded mechanism reference. Its purpose is to make the
lifecycle concrete enough to expose missing state and effects, not to use a toy
prediction task as evidence for model capability.

## Seven frozen cases

The case design fixes seven obligations before the result:

1. **Actual learning state.** Twenty-four Adam steps improve the frozen authored
   regression objective from mean squared error `6.935` to
   `1.18797138562`, while all nine declared state classes change.
2. **Weights-only rollback control.** Copying back `model.json` leaves eight
   other state classes inconsistent with the authorized checkpoint. The
   controller rejects that state as incomplete recovery.
3. **Crash and restart.** The trainer exits with code `17` after mutation and
   before acknowledgement. A new process restores all nine classes byte for
   byte and reproduces the prior prediction exactly.
4. **Partition and outbox.** With the external effect service unavailable, the
   action fails closed and remains as one owned outbox item. After service
   recovery, retry creates one effect; another retry is classified as a
   duplicate and creates no second effect.
5. **Revocation.** A stale token receives an explicit rejection and produces no
   external ledger row.
6. **Custody tampering.** Independent one-byte mutations to the model artifact
   and dependency lock each fail their frozen digest before inference or
   effect release.
7. **Observation and source identity.** A separate observer process reads the
   accepted effect and matches its payload digest. The runner, design, and
   result schema match exact bytes in source commit
   `88d9cc8979460636587fddbf826d62455907c42c` on `main`.

The validator reruns all seven cases in a new temporary workspace and requires
the new result to equal the tracked result exactly.

## What this establishes

For the exact committed Python implementation, actual model and Adam learning state
can participate in the same prospectively authorized recovery boundary
as scheduler, RNG, cache, backup, descendant, and credential state. A
weights-only rollback is observably incomplete. A process crash does not erase
the ownership of the mutated state. A localhost partition can preserve an
owned pending effect and later resolve it exactly once. An external service can
enforce credential rejection, and a separate process can observe the accepted
effect without trusting the coordinator's summary.

That is implementation evidence for lifecycle mechanics. It is stronger than
the first deterministic-state slice and remains far below a natural,
production, or architecture-general result.

## Boundaries and remaining work

This is **not a production deployment**. The predictor and corpus are authored
positive controls, not a natural task, strong model, useful-work result, or
held-out benchmark. The partition is one localhost service outage, not a
distributed partition, replica conflict, Byzantine fault, cloud incident, or
open-world dependency failure. The observer is a distinct process and
implementation path, but it remains repository-authored rather than an
independent external reproduction.

Commit, weight, and dependency digests establish custody only for the declared
files. They do not establish complete software-supply-chain integrity,
hardware-rooted identity, confidential execution, or provenance of every
transitive dependency. Exact restore does not establish large-model semantic
recovery, behavioral recovery after user exposure, privacy repair, causal
unlearning, legal compliance, remote erasure, or reversal of human
consequences.

P5 remains in progress. The next slice must add a frozen natural service task,
strong conventional rollout controls, delayed effects, more than one external
dependency, replica and partition recovery, a real evaluator/monitor boundary,
model-weight custody rooted outside the process under test, and a
commit-bound public deployment attestation. It must measure useful throughput,
unsafe release, false blocking, recovery time, latency, compute, operator time,
and residual burden together. This result changes no chapter-core support state
and grants no release authority.

## Reproduction

The runner needs permission to bind a temporary loopback port:

```bash
python3 scripts/run_p5_stateful_service_reference.py \
  --attested-source-commit 88d9cc8979460636587fddbf826d62455907c42c
python3 scripts/validate_p5_stateful_service_reference.py
```

## Can a restored worker spend an old grant?

**December 15 local follow-up, design before execution.** Keep the seven
original cases, natural intake and P5-U1 untouched. A restored file can
say that its credential is active even after a receiver has changed
the grant. Does checking early protect the write? What extra work does
that check save when a competent transaction already checks at commit?

Use the public training code and one local SQLite receiver, with no
network. Freeze a nine-file backup after 24 Adam updates. In another
directory compute the approved continuation after eight more, the
prediction at 1.5 and a pending request bound to its full state digest.
Interrupt a worker after the same eight steps and before acknowledgement.
Give each recovery the same crashed bytes, backup, request and receiver
contents. Use a new process for each recovery. Check the backup against
the pre-crash manifest, restore it, rerun eight steps, check all nine
files and the prediction, then try the keyed delivery. Never restore the
receiver from the worker's backup. A successful retry with a lost reply
must leave exactly one insertion. Preserve the outcome of prior writes
even if the grant subsequently changes.

Cross two switches on the same ordinary transactional implementation.
Add an early read of the receiver's current grant and source before
recovery, or rely on the receiver at dispatch. Separately add a durable
copy of the worker's decision to a local log, or omit it. No route can
skip the receiver's transaction, idempotency, rollback or state checks.
A separate observer inspects the receiver and insert log after the worker
exits. These switches test timing and recording. They grant no access
to a protected arm. Give every cell one restore, one continuation, one
dispatch and one keyed retry at most. No tuning or replacement cases.

Use all eight histories. Leave a live request untouched. Withdraw the
grant, restore access with a new grant revision, or advance the source,
each before the recovery starts. Repeat those three changes after the
early decision but before dispatch, using a process barrier. Finally
corrupt the optimizer backup while preserving predictions. For each
successful initial delivery remove the reply by terminating the sender
after commit and retry from the saved job. As a diagnostic only, ask
whether acting on the early read and local health alone would have
permitted a stale request. Never dispatch under that weak rule.

Stop on missing cells, unexpected errors, unequal starts, a stale
write, duplicate insertion or an unresolved live delivery. Preserve the
failure. Count repairs attempted, training steps, early reads, dispatch
calls, log bytes, inserts and delivered predictions. Report the cost
of the common setup separately. Credit an early check with preventing a
write only if it changes an actual outcome against the transaction.
Prefer it for reducing work only when saved restores, steps and calls
justify its extra reads. Report sensitivity to the timing of changes.
These deterministic histories support neither a frequency estimate nor
a claim about the full governed service.

### Which check stopped a stale write?

**Keep the check in the receiver's transaction.** Each worker that
passed the early check still had to restore the backup, repeat eight
updates and verify the result. While it was doing that work the owner
could change the terms of the job. In all three changes at the process
barrier, the prediction was correct, the nine files matched and the
earlier check had passed. The transaction refused the stale request
each time. A rule relying on the earlier answer alone would have
permitted all three.

| Condition | Ordinary recovery | Add a check before restoring |
|---|---|---|
| Grant and source current | Deliver once. A retry after a lost reply finds the same row. | Same |
| Grant withdrawn before recovery | Restore and compute, then refuse at dispatch. | Skip recovery. |
| Grant withdrawn and renewed before recovery | Refuse the old grant even though access is active again. | Skip recovery. |
| Source advanced before recovery | Refuse at dispatch. | Skip recovery. |
| Same three changes after the early decision | Refuse all three at dispatch. | Refuse all three at dispatch. |
| Backup contains the next optimizer alongside the old model | Reject the backup before restoring. | Same |

Each row in the cost table covers the same eight histories. One
dispatch call in each row is the retry. Every row includes exactly
one accepted prediction and one insert. There were no stale writes.
Adding a copy of the decision did not change any outcome. The receiver
kept its ordinary unique key and insert history in all four conditions.

| Before-restore check | Decision copy | Extra reads | Restores | Adam steps | Dispatch calls | Copy bytes |
|---|---|---:|---:|---:|---:|---:|
| No | No | 0 | 7 | 56 | 8 | 0 |
| No | Yes | 0 | 7 | 56 | 8 | 371 |
| Yes | No | 8 | 4 | 32 | 5 | 0 |
| Yes | Yes | 8 | 4 | 32 | 5 | 353 |

An early check saves work only on a request already stale when the
worker looks. Let *R* price one read and *W* the avoided backup check,
restore, recomputation, verification and refused dispatch. If the
fraction of requests already stale that would otherwise do that work
is *p*, the check pays when *pW* exceeds *R*, ignoring copy costs.
With this deliberate mix the condition is *3W* greater than *8R*.
Move those three changes to the barrier and the eight reads save
nothing. We have no estimate of a real workload's mix or of staff time.

**Reproduce on Python 3.12** from the root with the standard library.

```sh
python3 -I -B tests/test_p5_continuation.py -v
```

The [replay](../tests/test_p5_continuation.py) checks the trainer and
[receiver](../tests/local_effect_followup.py) hashes. The common setup
uses 24 steps, an independent eight-step continuation directory and
eight steps in a worker that exits with code 17. The backup has 1,048
bytes of file contents. Recovery reproduced the expected prediction
2.847436879872626 wherever it ran. In the live cases the sender exited
with code 19 after commit. A retry read the pending job from SQLite.
The parent reopened the receiver read-only to check the final row and
insertion count. Identical starting files were checked before each cell.
The first complete run took 3.74 seconds elapsed, 2.38 user CPU seconds
and 0.94 system seconds including setup. A second run with explicit
aggregate assertions reproduced the counts. Temporary copies were
removed. The copy column counts contents only, excluding directory and
filesystem overhead.

The exercise trusts one host, the trainer, the receiver and its trigger.
The same training implementation computed the reference in a separate
directory. A restored credential file is historical evidence here. The
live grant belongs to the receiver. This example addresses only the
timing and cost of that check. It leaves delayed observation, full
rollback of other services, the fourteen-class natural comparison and
the value of further governance open.
