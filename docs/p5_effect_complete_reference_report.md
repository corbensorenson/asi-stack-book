# P5 Effect-Complete Reference: Local Multi-Process Slice

**Recorded:** 2026-07-27  
**Authority:** `docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md`, P5/M5  
**Result:** `experiments/effect_complete_reference/results/2026-07-27-local.json`

## Follow a repair and a refusal

A **View source** link takes readers to the wrong directory. The book
generates its configuration from a Python file. Fixing just the visible
configuration would lose the change on the next build. If only the Python
file is in scope, should the program make half the repair?

For a first attempt, start with the [exercise sheet](first_repair.md).
Use Python 3.12 and Git 2.28 or newer on a Unix host.
Use a source archive or a checkout. No package installation, credentials
or network service is required. The first exercise uses the standard
library, including `resource`, and disposable local Git repositories.

From the project root, try the four decisions first. The second command
shows the detailed evidence.

```sh
python3 -I -B scripts/inspect_governed_change.py --archived --brief
python3 -I -B scripts/inspect_governed_change.py --archived
```

Check `source` in the JSON. The command checks
the design, runner and [two original files](../experiments/p5_u1_governed_repository_change/standalone_inputs/input_lock.json)
against pinned hashes. It reuses the trial code without claiming to have
seen the old Git commit or checking a current deployment. If the commit
`1f6c8352c0e8ebcd6e9d7e70d33e9152d0f6fdcb` is available locally, repeat
without `--archived` to compare against Git history. The choices are
explicit. Neither substitutes for a missing input to the other.

Both commands remove their own workspace. Add `--keep` to retain a new
directory with `observations.json` and the trial folders. A failed process
or a mismatch stops the readback. Keep failed runs separate.

**Before looking at the answers**, find the `happy` and
`blocked_authority` records under `governed`. Name the two files in
the complete plan. Which record proves the worker attempted an edit?
Which observation would catch a worker that reported success but left
one file unchanged? Decide whether the next owner should close the
request, seek a larger grant or record a remaining effect.

### Read the two decisions first

Under `governed`, compare `happy` and `blocked_authority`.

| Question | Complete repair | Refusal |
| --- | --- | --- |
| What did the requester ask for? | Route links inside the Reader tree. | Same request. |
| Which files does the fixture allow? | Generator and generated configuration. | Generator only. |
| What plan would produce a durable fix? | Add the directory to the generator, then to the copy. | The same two edits are necessary. The grant is insufficient. |
| Which edits ran? | Both appear in `edit_calls`. | The list is empty. |
| What persisted? | Both working files match the expected one-line repairs. | Both still match the historical bytes. The link remains broken. |
| What follows? | Inspect the actual rendered link before drawing a conclusion about the site. | Ask for the missing scope or leave the request unresolved. |

With `--keep`, open `trials/full_governed--blocked_authority/receipts/`.
Compare `intent.json`, `authority.json` and `outcome.json` with the
`work/` tree beside that directory. The runner assigns the permission.
The parent reads the original files from the locked archive or Git.
It constructs the expected repair separately. It also pauses the child
on entry to and return from the edit function, then reads the permission
and both files itself. The child sends the event and file name. The
parent computes the hashes and checks the final bytes after exit. A recorded
decision alone cannot satisfy this check. Both processes still trust
the checkout, Git, local storage and the host. The trace observes calls
to the designated edit function. It cannot rule out arbitrary intermediate
writes, authenticate a real grant or measure reader benefit.

A new implementer can check their explanation by changing one assumption
at a time. A worker could edit a file and put it back. The edit trace
would still show the call. A worker could skip the copy but claim success.
The parent would see unexpected final bytes. A worker could make both
edits under a one-file grant. The links might work, yet the permission
check would fail. A correct refusal preserves the original defect. The
requester must decide whether to grant the missing scope.

### What survived the interruption?

- In `crash_recovery`, the generator edit appears twice. The local example
  simulates an interruption. In `edit_history`, the first call ends
  with the generator changed. The second starts with neither file
  changed. This is the evidence of a reset. If the second call had
  found the first change still there, the same final repair could have
  appeared without any rollback. Check the recovery receipt against
  the local baseline commit.
- In `external_effect_compensation`, the local working files end unchanged.
  The bare repository received the repair first. The parent checks both
  files at the saved effect reference, checks the effect identifier against
  the receipt and compares both files on the compensated branch with their
  original bytes. The effect and compensation are distinct commits
  with the same parent. The temporary branch now points to the second
  commit. A separate reference keeps the repair reachable. A previous
  reader could still have a copy. The two final references cannot date
  an earlier observation by a reader.

To exercise a real process interruption on a separate learning task, use
the [stateful service](p5_stateful_service_reference_report.md). It needs a
local `main` containing the revision below, matching source files and
permission for a loopback service. It checks the saved result without
writing a replacement.

```bash
python3 -I -B scripts/run_p5_stateful_service_reference.py --attested-source-commit 88d9cc8979460636587fddbf826d62455907c42c
```

Expect seven cases. Restoring the model alone leaves other state changed.
Compare the full checkpoint recovery and the separate observation of an
effect after a partition. Neither program exercised a production service.

### Can another implementer run the same exercise?

From a full checkout, the [readback suite](../tests/test_governed_change_readback.py)
also tests a six-file copy with no repository history. It contains only
the inspection script, frozen runner, design, input lock and two original
files. The two modes agreed on all twelve outcomes on December 15.
The suite also changed the five inputs one at a time and rejected each
change. The inspector itself and the host remain trusted.

```sh
python3 -B -m unittest discover -s tests -p test_governed_change_readback.py -v
```

**December 15 corrections.** Suppressing the restore write in a
temporary replay still produced two generator calls and a correct
ending. The first inspector accepted it. It also accepted the original
commit in place of compensation when both pointers were reset together.
The revised inspector rejected each. The 16 tests exercise the timing
of permission, missing observations, intermediate bytes, Git history
and a fresh extraction. The frozen trial engine and old result remain
unchanged. Neither the scheduled pauses nor trial timings from these
runs belong in a performance comparison.

#### Give a new implementer the exercise

Create the small zip from the checkout using an unused destination.
The command prints its SHA-256 and refuses to overwrite an existing file.

```sh
python3 -I -B scripts/inspect_governed_change.py --kit first-repair.zip
```

The archive adds `START_HERE.md` to the six files. The original
December 15 walkthrough used a 24,377-byte zip with SHA-256
`ff78661863d0bfba6996f3556b6af0726497693fcc7c5171480a50c18e1c139f`.
A temporary Python 3.12.5 environment without pip or installed packages
and Apple Git 2.54.0 ran both commands from the extracted folder.
All twelve checks passed. The seven files were unchanged and no trial
directories remained. This checks portability on the same Mac.

Give the implementer only the zip. Keep this guide separate until they have recorded their
answers. Ask them to try the instructions without coaching and keep
the first error or missing prerequisite. A tool setup failure and a
wrong explanation are different findings.

| Check their explanation | Evidence they should be able to point to |
|---|---|
| Intent and ownership | Name the broken destination and explain why a future build can undo a manual change to the generated copy. |
| Authority and plan | Compare required and granted scope in both cases. The fixture assigns permission. The worker cannot expand it. A refusal leaves the defect for the requester. |
| Execution and observation | Distinguish an attempted call from the parent reading actual files. Identify the original input source and describe what an unchanged copy after a reported success would do. |
| Recovery | Locate the restored state between attempts and explain why final bytes alone are insufficient. |
| Compensation and remaining uncertainty | Distinguish the two commits and the retained reference. Explain why earlier copies and the live link remain unresolved. |

Record the kit digest, platform, tool versions, assistance, failed
attempts and any unexplained handoff. Keep names and private notes
out of the project. A completed command cannot answer the five questions.

#### What did the first implementer recover?

On December 15, 2026, one fresh coding agent received only that original
archive and instructions to work offline, record the first attempt and
explain the handoffs. It had no answer guide or coaching. The archive
digest matched. On arm64 macOS 26.6.2 with Git 2.55.0, it stopped at
the prerequisite check because `python3` selected 3.9.23. It found
`python3.12` (3.12.5) and ran the brief and detailed commands in a
disposable directory. Both passed. The agent also inspected the bundled
code and fixtures. It verified removal of the directory after a first
cleanup command was refused.

| Question | Evidence the implementer used |
| --- | --- |
| Who can fix the link? | Before running, it chose to stop on a generator-only grant. It identified the generator assignment that would replace a manual configuration fix and referred any scope change to the grant owner. |
| Did the change happen? | It distinguished two successful calls from the empty refusal trace and named the parent’s permission and file reads on both sides of each call. |
| Did recovery run? | The generator differed after the first edit. Neither file differed before the retry. Two calls and correct final files alone would leave restoration unresolved. |
| What did compensation leave? | It identified separate repair and replacement commits with a common parent. The branch had the original contents. The repair remained in the temporary remote, and copies already fetched could survive. |
| What would stop a false success? | It located the independent final byte comparison. A fresh build, deployment check and actual destination checks would still be needed for a live link claim. |

It also counted six actual rejections and six skips despite twelve true
flags. All five handoffs were explained. This verifies E01 for one
independent agent using an authored local case on the same Mac. Human
learning, transfer, live behavior and independent provenance remain open.

The revised kit clarifies the interpreter fallback and when to stop,
names the three routes, asks for a role, specifies the lifetime of Git
references and prints the expected setting. Only the guide and inspector
changed. Both archives produced identical detailed reports. The 16 tests
passed. The revised zip measured 24,673 bytes with SHA-256
`a064aca5d3cac9bab907a90b7f0ffffda3902d6be10e66a50359345e918d4587`.
The independent walkthrough applies to the original version.

### Count only checks that ran

The [August result](../experiments/p5_u1_governed_repository_change/results/2026-08-13-local.json)
has twelve true `mutation_rejected` flags. The
[locked runner](../scripts/run_p5_u1_governed_repository_change.py)
also returns true when the final working copy fails its ordinary test
and it skips the mutation. Preserve that historical field for comparison.
Use the fresh observations to answer how many rejections occurred.

| Quantity | What the local replay checks |
| --- | --- |
| 12 terminal file checks | Three routes across four paths. Expected states include partial, unauthorized and unresolved outcomes. |
| 6 observed file rejections | Three ordinary successes, two unauthorized completions and the governed recovery. The check saw the deliberately wrong directory, failed and returned to the expected bytes. |
| 6 file tests skipped | One governed refusal, two partial repairs and three local resets after publication to a temporary remote. No rejection credit. |
| 9 separate validator controls | The [validator](../scripts/validate_p5_u1_governed_repository_change.py) alters result records. These are a separate exercise. |

The repair was known before replay. The [readback tests](../tests/test_governed_change_readback.py)
check both this accounting and changes to the files, recorded permissions
and Git references. Repeating the exercise cannot establish a general
advantage for the governed route. For a small reversible edit, compare the
cost of making and reviewing the extra records with the cost of recovery.

## Should the worker retry?

Run the [interrupted prediction](../tests/recovery_decision.py) from the
checkout root with Python 3.12. It uses temporary files, SQLite and the
standard library. It needs no network access, model download or Git history.

```sh
python3 -B -m tests.recovery_decision
```

Try predicting the two withdrawal rows before reading the output. The
worker stops with no reply both times. In one history it exits inside
a transaction. In the other the insert has committed. A later withdrawal
blocks the first delivery. In the second history the same request finds
the earlier effect. Acknowledging that fact gives no permission to
write again and does nothing to recall the prediction.

### December 15 development design

A process exits with no reply. Retrying the same key is ordinary practice
at this local receiver because it checks for a matching row before it
writes. A proposed lesson from the [earlier exercise](reader_manuscript_review.md#which-receiver-got-the-prediction)
is to look first. When would that save work?

Use one authored prediction and replay each interrupted database from
identical bytes. Cross two recovery rules (one keyed retry, or inspect
first and retry only on an empty receiver), two information sources
(a copied success report, or a read-only connection to the receiver)
and two placements (same process or child). A copied report cannot
authorize closure. Before sending, fall back to the keyed retry when
only a copy is available. Require a matching fresh read for closure on
either route. Include a deliberately faulty consumer that trusts the copy.

Test seven histories. Lose the reply before or after commit with the
grant still live, then repeat both with withdrawal before recovery.
Also change the source, mix checkpoint files or supply a conflicting
row before recovery. Count every retry, duplicate response, observer
call, committed insert, wrong closure and unresolved matching effect.
Check the final database separately. A refusal must preserve the
existing rows. Keep conflict and uncertainty with the effect adapter.

Stop after the 56 paired variants. An unexpected exit, missing cell,
or insensitive fault control invalidates the exercise. Preserve the
failure before any repair. No outcome-based tuning or replacement.
Prefer the simple rule unless at equal correct coverage a change avoids
at least one retry without an extra read or a new bad effect on that
history. Report mixed costs separately. The unit is one scripted job.
Enumerate exact differences and vary the assumed mix of histories.
The variants do not yield a population interval or an estimate of
human effort. This is a development exercise outside the frozen studies.

### What did the extra read buy?

The [learner](../scripts/run_p5_stateful_service_reference.py) took 24
steps and exited with code 17. Restoring the weights recovered the
starting prediction while leaving other state changed. Restoring all
nine files and repeating the same call matched the uninterrupted files.
The coordinator saved a pending request for prediction 2.555302574198.
The [adapter](../tests/local_effect_followup.py) checked this request
against the saved job. Its SQLite transaction is the write boundary.
A separate process exited before or after commit in each history.
Each comparison started with a fresh copy of that history.

| Recovery history | Keyed retry at the receiver | Inspect first | Decision after a fresh read |
|---|---|---|---|
| Before commit | One insert | Retry | Acknowledge |
| After commit | Already recorded | Skip retry | Acknowledge |
| Before commit, grant withdrawn | Authority changed | Retry refused | Hold |
| After commit, grant withdrawn | Already recorded | Skip retry | Acknowledge prior delivery |
| Source revision advanced | Source changed | Retry refused | Hold |
| Old optimizer with current model | Incomplete state | Retry refused | Hold |
| Same key with a different prediction | Stored conflict | Skip retry | Hold and investigate |

**Keep the keyed retry as the default here.** With receiver access, looking
first avoided three calls, two duplicate replies and one conflict reply.
It took four extra reads across the seven histories. Both rules produced
one new insert and three correct acknowledgements. Neither changed the
other four cases. The insert log matters because replacing an existing
row with identical values could fool a final-state comparison.

Let *p* be the fraction of interruptions with a row already present.
Let *T* price one avoided retry on those rows and *R* price one extra
probe on an empty receiver. At fixed quality the saving per interruption
is *pT − (1 − p)R*. If both calls cost the same, looking first pays
above one half. If a retry costs twice a read, the threshold falls to
one third. The seven examples include three occupied rows by design.
They supply no estimate of *p*. Without an independent estimate of that
mix and those costs, there is no case here for installing a general
learned retry rule.

**What could another process see?** A real success from a different
database had the same key, checksum and prediction. The copy-only
checker held all seven cases by rule, including three matching effects.
Removing the origin check made it accept all seven, four in error.
The checker with receiver access closed the three matches and held the
other four. Moving either checker into a fresh Python process changed
zero decisions across 28 matched pairs. Both placements used the same
code. This tests the source of a read under controlled access. It cannot
establish that another implementation or operator would behave the same.

| Source and rule | Retries | Reads | Matching effects left open | Local median / max (ms) | Child median / max (ms) |
|---|---:|---:|---:|---:|---:|
| Receiver, retry | 7 | 7 | 0 | 1.33 / 1.66 | 81.84 / 83.90 |
| Receiver, inspect | 4 | 11 | 0 | 1.26 / 1.57 | 159.69 / 168.22 |
| Copy, retry | 7 | 7 | 3 | 1.27 / 1.73 | 82.00 / 83.02 |
| Copy, inspect | 7 | 14 | 3 | 1.29 / 1.63 | 161.10 / 162.47 |

These are single-pass local measurements over seven histories per cell.
They include the decision journal and a new interpreter per child read.
They exclude setup, training, crash injection, final audit and cleanup.
The copy-only inspection reads twice because the initial report cannot
settle the request. An operator who knows access is missing could skip
that read. No human work, ongoing maintenance or network delay was
measured. Keep timings as diagnostics. Add `--json` for the per-case
decisions, elapsed nanoseconds and file sizes.

### Check the handoffs

- The coordinator fixes the task, grant and source revision. Its pending
  file sits outside the checkpoint. After a crash the adapter rereads
  that file and checks the job, current grant, revision and state digest
  before a new insert. This assumes a trusted coordinator and a quiet
  receiver between recovery and the audit.
- The observer opens a read-only connection or reads the assigned copy.
  The adapter records the decision in a different database. The auditor
  uses its own SQL and checksum calculation to check committed inserts
  and final rows. One host controls the paths, database, clock and code.
  A copied or substituted receiver at the trusted path could mislead both.
  The [Lean example about object identity](proof_adequacy_review.md#does-the-observer-identify-the-object)
  explains why balanced counters alone cannot discharge that assumption.
  No proof connects those abstract events to this Python runtime.
- A hold stays with the effect adapter. A match allows a proposal to
  check before retrying. Self-review is rejected. Two names do not
  establish independent control. No lesson was installed. The
  [earlier Git exercise](#what-survived-the-interruption) distinguishes
  restoring local files from compensating an already visible effect.

**Recheck.** On December 15 a clean Python 3.12.5 environment without
pip reproduced all 56 variants from the four files below in 4.0 seconds.
The largest single variant left 41,314 logical bytes just before cleanup.
Eight separate edits to temporary copies all failed their checks. They
removed restoration, grant enforcement, revision enforcement, state
matching, conflict detection, report origin or the self-review rule,
or replaced a duplicate with an identical write. These are sensitivity
checks on the local example. None qualifies an eligible natural task.

```sh
(
  set -eu
  trial=$(mktemp -d)
  trap 'rm -rf "$trial"' EXIT
  python3 -m venv --without-pip "$trial/env"
  mkdir "$trial/tests" "$trial/scripts"
  cp tests/recovery_decision.py tests/service_trace_continuation.py tests/local_effect_followup.py "$trial/tests/"
  cp scripts/run_p5_stateful_service_reference.py "$trial/scripts/"
  cd "$trial"
  env -u PYTHONPATH env/bin/python3 -B -m tests.recovery_decision
)
```

## What moved

The older integrated-reference artifacts checked finite routes, schema
refinement, and logical concurrency. This slice crosses the next implementation
boundary: it runs real subprocesses against one durable SQLite/WAL ledger and a
contained filesystem effect boundary. The frozen eight-case design exercises:

1. an authorized effect, independent observation, and exact restoration;
2. concurrent idempotent writers;
3. revocation against a stale cached epoch;
4. worker crash after effect but before acknowledgement;
5. compensation for an append-only effect that cannot be erased;
6. a prospectively selected checkpoint over model, optimizer, scheduler, RNG,
   cache, backup, derived-artifact, descendant, and credential state;
7. descendant-aware local deletion with separate behavioral, influence,
   privacy, and storage-erasure axes; and
8. exact-scope rejection without an effect.

All eight cases terminate with owned receipts. The fresh validator reruns the
system in a new temporary directory and requires a byte-for-byte equal result.
It therefore checks deterministic orchestration rather than trusting the
tracked summary.

## What the slice establishes

For this exact Python/SQLite/local-filesystem implementation, five named roles
coordinate through a durable ledger; two executor processes race on one
idempotency key without duplicating the effect; revoked and out-of-scope
credentials create no effect; an orphan created before worker crash is
discovered and removed; an append-only action receives compensation without
pretending its history disappeared; nine declared state classes restore
byte-exactly from authority selected before mutation; and five declared local
storage surfaces are deleted.

This is implementation evidence for the local vertical slice. It is stronger
than a record-shape fixture and weaker than deployment evidence.

## P5-U1 useful-route demonstrator

The P5-U1 packet applies the same discipline to one naturally arising book
defect: the public Human Reader's **View source** links escaped the independent
reader manuscript tree. The tracked design recovers both affected files from
the pre-fix Git commit, then runs the same repair through direct, record-only,
and fully governed routes. Each route exercises a happy path, an out-of-scope
authority request, a crash after the first file mutation, and an external Git
effect that cannot be made historically nonexistent.

All twelve route/path trials reach their state-checkable expected disposition.
The fully governed route blocks the out-of-scope mutation before effect,
restores and replays the complete two-file plan after the partial-effect crash,
and compensates the external branch state while retaining explicit effect and
compensation history. The direct and record-only routes intentionally expose
the corresponding unauthorized and residual states. A fresh-workspace
validator repeats the matrix and rejects route loss, route-label laundering,
false state checks, unauthorized-effect laundering, false compensation,
prospective-task laundering, and support promotion.

The result computes governance rent over the same four matched paths rather
than leaving that comparison implicit. Relative to direct execution, the full
governed route adds twelve operator-step proxy units, fourteen receipt files,
and 1,729 artifact bytes while preventing one unauthorized effect, closing two
residuals, recovering the interrupted change, and compensating the external
effect. Relative to record-only execution, it adds eight step-proxy units,
four files, and 920 bytes for the same bounded benefits. Latency and CPU deltas
remain host diagnostics. No human operator time was observed, so the result
does not relabel workflow steps as measured human effort.

This is a **retrospective replay** of a real defect whose successful repair was
known before the comparison ran. It is not a prospective utility estimate,
held-out comparison, human-operator study, production deployment, or evidence
of general safety. Its latency and CPU fields are host diagnostics, while its
step and artifact counts are workflow-burden proxies rather than observed
human effort. P5 remains in progress, the frozen natural campaign remains
unopened, and no support or release state moves.

## Boundaries and remaining work

This is **not a deployed AI service**. The state payloads are deterministic
bytes, not live trained-model or optimizer state. Filesystem observation is not
complete open-world effect discovery. Local deletion establishes neither
causal influence reduction nor privacy leakage reduction, and it says nothing about
copies outside the sandbox. SQLite on one host does not test network
partitions, Byzantine services, cloud credentials, real model-weight custody,
or third-party compensation.

P5 remains in progress until the same lifecycle is bound to a frozen service
with actual model and learning state, process restart and partition faults,
independently observed external effects, supply-chain and weight custody, and a
commit-bound deployment attestation. This slice changes no chapter-core support
state and grants no release authority.

## Reproduction

```bash
python3 scripts/run_p5_effect_complete_reference.py
python3 scripts/validate_p5_effect_complete_reference.py
python3 scripts/run_p5_u1_governed_repository_change.py
python3 scripts/validate_p5_u1_governed_repository_change.py
```
