# From a fitted ticket model to a service decision

Version 1. Check the ZIP against its separately published SHA-256 before
extracting. On macOS use `shasum -a 256 course-lab-v1.zip`. On Linux use
`sha256sum course-lab-v1.zip`. Extract into an empty directory. Open a
terminal in the folder that contains this file. Run the following.

```sh
python3 -ISB check.py
```

Use CPython 3.12 with its standard library. No installation, account, Git,
model or network is needed. The checker verifies the sizes and SHA-256
values in `inventory.json` and reads the archived observations. Keep the
`experiments` tree intact. Every path under it matches the source tree.
The ticket checker and workshop live in `experiments/course_lab`.
The receipt consumer and replacement routine come from `scripts`.
A changed file should stop the check. An internal inventory alone cannot
authenticate a replacement archive.

## Read the output as five decisions

1. **Training.** Does learning a new rule preserve old skills? Inspect the
   three final `new_only` counts (4, 5, 7) and `replay` counts (9, 6, 9).
   Check what the runs have in common in `training_journeys/protocol.json`.
2. **Serving.** Look for `Frozen choice reuse`. Compare the 64-request
   confirmation rows before crediting the cache. Include the fill cost.
3. **Precision.** The audit counts 1,148 additional correct choices in
   726,789 comparisons. Read the registration and protocol in
   `inference_research/precision` before deciding whether the gain clears
   the adoption rule. These are correlated observations.
4. **Cache placement.** The residency audit prints `Passed cells 0 of 4`.
   Compare the cost of keeping state with what a later request actually
   uses. No local time saving follows from a smaller state alone.
5. **Joint decision.** In `journey_capstone` arithmetic gets 27 right.
   Both learned methods get eight right. Each learned method has zero
   journeys with a late median in the first run and one in the repeat.
   Find a legal ticket for the wrong stop. Would masking change it?

The final line should read `Course lab v1 passed. Saved observations only.`
This checks arithmetic, identities and archived decisions. It does not fit
weights, replay original clocks or independently replicate a study.
For optional new runs read the README in each experiment first. Some
require separate model files, data or tensor libraries. Leave the originals
alone and write new results elsewhere. For the teaching refit with an
existing CPU PyTorch 2.8 installation use
`python3 -B experiments/journey_capstone/compare.py --measure`.

Run `python3 -ISB check.py` first. Then use `python3 -ISB workshop.py clean`.
Predict the other cases before running the same command with a different
last word. The request allows attempt 71, operation 201, target 301 at
version 11 and serial 51. The receiver checks the grant again before
commit. Target 302 must keep `seat=9`.

| Last word | What to inspect |
|---|---|
| `clean` | Close after a separate read finds `fare=5` and one attributed effect |
| `lost` | Same result with no reply in the worker journal |
| `late` | Unresolved at tick 1, commit at 2, observed at 4 |
| `revoked` or `expired` | Refuse a changed grant or a commit at the deadline |
| `other` or `wrong-receipt` | Refuse the wrong proposal or a receipt naming 302 |
| `reused` | Refuse an already consumed serial |
| `concurrent` | Preserve someone else’s `fare=7` |
| `stale` | Hold after an acknowledgment disagrees with current bytes |
| `gap` | Hold on `fare=5` with a missing receiver entry |
| `restore` | Restore `fare=4` locally and preserve the recorded effect |
| `decline` | No work completed. The operator still owns the request |
| `compare` | Run every case with a flat register and the receipt consumer |

The original [301/302 counterexample](https://github.com/corbensorenson/asi-stack-book/blob/main/docs/proof_adequacy_review.md)
shows why a matching operation alone can authorize the wrong object.
The stronger consumer binds attempt, operation, target, version, reader
and serial. A proof about eligibility cannot serialize callers. Both
consumers can see the same prior. A shared mutex allowed only one commit
here. A file replacement and a journal append are still separate effects.

Across all 13 exercises the plain register and receipt rule produced the
same event traces and bytes. Each clean run used one receiver read and
16 journal bytes. Removing the receipt check let a reused serial and a
wrong receipt through. The grant still caught the wrong proposal. Removing
the read lost a completion after a lost reply and wrongly closed a stale
one. None of these local controls measures operational reliability.

### Change the worker

Save this as `worker.py` beside `workshop.py` and run `python3 -SB worker.py`.
The worker receives a frozen public request. It can propose one pair of
write identity and bytes or return `None`. Keep extension code trusted.
This interface is a teaching convention inside one process, without
isolation from a malicious replacement.

```python
from workshop import exercise

def cautious(request):
    if request.before != b"fare=4\n":
        return None
    return request.write, b"fare=5\n"

print(exercise("clean", cautious))
print(exercise("stale", cautious))
```

The first closes and the second holds. Change 5 to 6 and the same grant
refuses the proposed payload. Rerun to reset the files. A local restore
cannot reverse a charge at another service. The repository’s `LICENSE.md`
assigns rights by exact release and path. The new workshop is outside the
v2.3.0 tag. No new reuse permission is asserted.

## Can I retry after silence?

Before retrying, match the target, operation, payload and authority.
A read of the right operation can prove a commit. An absent record alone
cannot rule out a late commit. With an active grant, reuse the original
key only when the receiver atomically deduplicates it and the same payload
for the full interval. Otherwise wait for a reliable final observation,
or hold and ask the receiver owner.

Run `python3 -ISB workshop.py table` to regenerate `retry.csv`.
These are 90 deterministic traces, five worlds by nine actions by two
receiver contracts. No model chose the actions. The original either never
commits, commits at 0, commits at 2, has an unrelated look-alike, or
commits at 2 but becomes visible at 4. A retry always commits half a tick
after the choice unless deduplicated. Authorization lasts throughout.

| At tick 1 unless stated | Key honored | Key ignored |
|---|---|---|
| Hold | 5 unresolved | 5 unresolved |
| Retry fresh | 2 single, 3 duplicate | Same |
| Read content then retry fresh | 2 single, 2 duplicate, 1 false close | Same |
| Read ID then retry fresh | 3 single, 2 duplicate | Same |
| Read ID then hold if absent | 1 single, 4 unresolved | Same |
| Read ID at 3 then retry fresh | 4 single, 1 duplicate | Same |
| Read ID at 5 then retry fresh | 5 single | Same |
| Retry same key | 5 single | 2 single, 3 duplicate |
| Read ID then retry same key | 5 single | 3 single, 2 duplicate |

A single means exactly one attributed commit. A hold can coexist with
a later effect. The identical-looking object makes a content check close
the wrong request. A retry at 1.5 can arrive before the first attempt at
2. A key must work in both orders. Waiting until 5 succeeds only because
the example bounds commitment and visibility. Extend the lag to eight
ticks and waiting to 5 can duplicate the effect. A failed read is unknown.
An expired grant blocks a new write even if replay would be safe.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
