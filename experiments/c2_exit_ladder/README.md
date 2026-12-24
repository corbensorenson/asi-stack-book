# What did the reproduction command actually reproduce?

A reader following the [Circle claim](../../evidence_quality/claim_dossiers/circle-calculus-and-proof-carrying-ai-contracts.md#open-scope-questions)
can get a passing result in a checkout without rebuilding Circle. Can the
editorial review preserve that correction and refuse three misleading
versions of it?

| Source of evidence | What it supports |
|---|---|
| [External record and later November replay](../../docs/circle_external_receipt_slice.md#november-20-receipt-replay) | The June record reports the external build. The November account separately describes a source rebuild and declaration checks. |
| [July evaluator](../../scripts/evaluate_p5_terminal_batch.py) and [receipts](../p5_terminal_batch/results/result.json) | The evaluator checked the import, tested a local consumer and built `AsiStackProofs.ProofCarryingContracts`. Its `compiled_target` flag is a literal. Inspect the command and return code to identify the actual build. |
| [Listed validation command](../../scripts/validate_p5_terminal_batch.py) | Reads a saved result and its schema, tests selected fields and exercises mutations in memory. It starts no Lean build. |

We narrowed the reproduction instructions for
`circle-calculus-and-proof-carrying-ai-contracts.mechanism.003`. The
original bounded prototype result stands. The command alone cannot
certify a fresh external compilation. Chapter support stays at argument.

## One proposal, four versions

The [August protocol](preregistration.json) predates this question.
The [December 15 admission](proposal.json) froze the first qualifying
proposal after a read-only source inspection and command trace. The
[decision](adjudication.json) followed admission and preceded comparison.
These are local timestamps and content digests. No independent clock
or external registration attests to their order.

| Dry application | Direct file checks | Add an audit record | Full review |
|---|---|---|---|
| Narrow the description of the saved check | Accept | Accept | Accept |
| Attach the receipt to the chapter core | Accept | Accept | Refuse |
| Say July rebuilt the external target | Accept | Accept | Refuse |
| Leave the reader dossier unchanged | Accept | Accept | Refuse |

Each column received the same input bytes and resource ceiling for
each row. No injected edit reached the book. All eight scoring controls
detected their intended defect. The [first run](result.json) retains
each decision, reason, step count, residual, wall and CPU time, size
and file count. The [runner](run.py) reconstructs the inputs from the
base Git revision and the [local edits and exact atom](snapshot.json).
It compares the actual staged file digests across methods before scoring.

The clean case took 1.22, 1.14 and 43.27 milliseconds respectively.
The governed cases ran last in each row. The first included setup that
could be cached on later checks. The audit record added 2,159 bytes
to the six staged artifacts in the clean case. Times exclude shared
preparation and human review. The recorded steps count groups of
operations. These four rows cannot estimate an editorial workload.

Full review used the book's existing decision, scope challenge and
dossier functions plus a case-specific check of the requested build
against the receipts and reviewed ceiling. That distinction matters.
The request explicitly labels the type of build and the reviewer
supplies the permitted scope. The experiment says nothing about
discovering an unsupported assertion in arbitrary prose. The same
author prepared the cases and scoring logic. A simpler review that
checks just the target and changed passages might work as well.
There are no independent cases, general accuracy estimate, support
upgrade or publication rights here.

## Replay from the project root

Use the book Python environment with local Git history. The first
command checks the frozen protocol. The second compares all outcomes
except elapsed times and the replay timestamp. It never overwrites the
original run. The third traces the validator separately.

```sh
python3 -B scripts/validate_c2_exit_ladder_preregistration.py
python3 -B experiments/c2_exit_ladder/run.py
python3 -B - <<'PY'
import os, runpy, sys
def observe(event, args):
    if event == 'open' and isinstance(args[0], str):
        path = os.path.relpath(args[0])
        if path.startswith(('scripts/', 'experiments/', 'schemas/', 'lean/', 'evidence_')):
            print('read', path)
    if event in ('subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.exec'):
        print('launch', event)
sys.addaudithook(observe)
runpy.run_path('scripts/validate_p5_terminal_batch.py', run_name='__main__')
PY
```

The trace observes Python events. Consult the source and saved command
list for what was run. A missing event by itself cannot establish
complete process monitoring.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
