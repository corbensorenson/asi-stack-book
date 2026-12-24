# Did learning improve the next suggestion?

**Yes, on the final five units of this book.** Retaining examples from
earlier units made 1,309 previously wrong suggestions correct and spoiled
856 previously correct ones. That left **453 more correct first suggestions
in 22,137 tries**. Every unit improved. The smallest gain was 16 words in
Unit 24. There was no prediction advantage to compiling the examples into
a replacement model. The service chose removable memory for this run.

This is a December 15 local E11 result on previously available text.
It measures a two-letter completion task. No one typed into an editor or
rated a suggestion. A wrong word may cost more to correct than a right
one saves. A net gain in matches could still leave a writer worse off.

## Reproduce the decision

Use Python 3.12 and Git at the checkout root with the
[fixed Reader revision](protocol.md#fixed-corpus-and-outcome) in local
history. No package installation, downloads or credentials are required.
The first command stops before qualification. The second replays the
frozen computation and compares every output byte, including input hashes.

```sh
python3 -B experiments/adaptive_completion/run.py --development
python3 -B experiments/adaptive_completion/run.py --score | cmp - experiments/adaptive_completion/result.json
```

The [design](protocol.md) preceded scoring. The [machine record](result.json)
includes the hashes of all three Python files and that design. This local
record has no external timestamp or independent registration. Replaying
the same units gives a reproducibility check. A fresh experiment needs a
different evaluation block.

## Where did the improvement come from?

The fixed predictor learned from 14,984 examples. The learner encountered
31,167 more. Each method tried the same four context thresholds on Units
13–16. All chose to use a preceding word whenever a pair had been seen.
Otherwise the predictor returned the most frequent word with that prefix.
Development accuracy averaged 24.86% for fixed and 28.27% with memory.

| Stage | Opportunities | Fixed correct | Memory correct | Refit correct | Mean paired gain | Range leaving one unit out |
|---|---:|---:|---:|---:|---:|---:|
| Qualification, Units 17–21 | 20,557 | 5,136 | 5,656 | 5,656 | 2.51 pp | 2.03 to 2.88 pp |
| Subsequent use, Units 22–26 | 22,137 | 5,959 | 6,412 | 6,412 | 1.97 pp | 1.52 to 2.36 pp |

Each unit has equal weight. For example, 453 divided by 22,137 gives a
pooled change of 2.05 percentage points. Averaging the five unit changes
gives the prespecified 1.97. The ranges show sensitivity to dropping one
unit. Shared subject matter, wording, author and formatting limit transfer.
The line filter leaves some markup and repeated phrases. The word examples
are correlated. These ranges are not confidence intervals.

The adverse rule chose the least frequent completion. It scored 1,913
correct on qualification, losing 15.68 points on average against fixed.
It received no grant. Both ordinary methods with additional data passed
the one-point rule. Rebuilding from memory and reloading the fitted table
produced identical predictions on every query by construction. The added
training data explains the improvement. This experiment provides no
evidence that the approval procedure improved accuracy.

### Did the preceding word help?

**Keep the word pairs for this task.** Updating just those entries
added 431 correct completions. Updating just the default word for
each two-letter prefix added 33. The pair update helped in both
orders, even when any one of the five units was omitted. The smaller
prefix gain could turn negative under the same check.

For example, after “every” the letters “da” might suggest “day.”
At the beginning of a line the same letters might suggest “data.”
The first answer uses a pair if available. The second uses the
default. We can replace either table separately while keeping the
number of lookups fixed. These words illustrate the rule.

| Updated entries | Correct of 22,137 | Net change | Equal-unit gain in points | Range omitting one unit |
|---|---:|---:|---:|---:|
| Neither | 5,959 | 0 | 0 | 0 |
| Prefix defaults | 5,992 | +33 | 0.12 | −0.08 to 0.37 |
| Pairs | 6,390 | +431 | 1.90 | 1.68 to 2.09 |
| Both | 6,412 | +453 | 1.97 | 1.52 to 2.36 |

Adding pairs after updating defaults gained 420. Adding defaults
after updating pairs gained 22. The two separate gains overlap by
11 because a new pair can displace a changed default. Averaging the
two update orders assigns 425.5 net hits to pairs and 27.5 to defaults.
Those are bookkeeping shares. Each prediction itself was right or wrong.

| Where the full update changed accuracy | Positions | Corrected | Spoiled | Net |
|---|---:|---:|---:|---:|
| Pair already known | 8,353 | 495 | 306 | +189 |
| Pair newly available | 2,613 | 460 | 218 | +242 |
| Still using a default | 11,171 | 354 | 332 | +22 |

**Could a larger table alone explain this?** Shuffling the new words
within each prefix retained the same 21,449 keys, word counts, context
counts and default answers. It changed which words went with which
contexts. All twelve shuffled tables lost to the real pairings, even
under each unit omission. The closest by mean accuracy was seed 9
with 5,571 hits, 3.77 points behind. Even the original fixed route
beat all twelve. Shuffling can create nonsensical phrases. Use the
ordinary refit as the competitor. It ties the full result.

This [retrospective split](mechanism.md) uses the same known text.
The seeds test a specific explanation on those positions. They supply
no new independent samples. The [record](mechanism.json) reports
each seed and unit. Each variant used 44,274 table lookups for
predictions. Training and verification were shared. One analysis
run took 2.14 seconds elapsed and 1.97 user CPU seconds, with 0.13
system seconds. These are analysis costs outside the service timings.
The aggregate record occupies 8,997 bytes. No model was installed,
no qualification decision changed and no natural campaign ran.

```sh
python3 -B -S experiments/adaptive_completion/mechanism.py | cmp - experiments/adaptive_completion/mechanism.json
python3 -I -B tests/test_adaptive_completion_mechanism.py -v
```

## Who could make the change?

1. The [proposal process](learner.py) received only starting examples,
   experience and a context threshold over standard input. The controller
   checked the returned examples and table. Candidate data cannot name
   a new evaluator, choose a cutoff or supply a qualifying score.
2. The [checker](checker.py) reconstructed predictions using sorted groups
   and counted matching positions. The [controller](run.py) compared
   a separate tally of gained and lost hits. Disagreement stops the run.
   Both trust the same corpus preparation, code owner and computer.
   This is implementation separation inside a local test. It offers no
   isolation from hostile code or independent outside review.
3. The controller bound the checked rows to the candidate and installed
   memory, a derived index and a grant limited to Units 22–26. Each use
   checked the grant and both files. Preflight rejected altered examples,
   substituted scores, a failing evaluation, changed grant, memory or index,
   a request outside scope, stale access and attempted reinstallation.
4. After scoring, the controller revoked the grant and deleted all three
   service files. An old handle failed. All 22,137 fallback predictions
   matched the independent reconstruction of the fixed model. The audit
   retained aggregate scores and hashes. The public source remains, and
   copies for scoring and comparison existed until process exit. The
   exercise demonstrates local retirement, with no secure erasure claim.

## What did persistence cost?

The fitted alternative occupied 484,066 bytes. The installed memory,
derived index and grant occupied 1,104,355 bytes. The fixed table took
193,217 bytes and remained available for fallback. Removability was the
prespecified tie-breaker. A storage-constrained service could have a good
reason to choose the smaller fitted table instead. No training or inference
speed advantage was assumed.

The first scored run took 4.21 seconds locally, including development,
checks and retirement. The process group used about 4.25 CPU seconds.
The subsequent replay matched the saved record byte for byte. Both
used local Python 3.12.5 and temporary workspaces. The timings exclude
researcher time and ongoing operations. No operational cost comparison,
broader adaptive architecture claim or claim-state promotion follows.

## Did it travel beyond the Reader?

**Keep the earlier examples as a candidate for the technical book.
Use the ordinary local cache for the Python files.** Both comparisons
on Python gave a positive mean. Neither cleared the
[decision rule](transfer.md#sensitivity-and-stopping). That distinction
matters if the next writer mainly works on filesystem documentation.

We reconstructed the learned table from the original observations after
the service expired. This was a new offline measurement. The old grant
stayed expired. The technical chapters share the Reader's project and
some of its language. The second collection changes subject matter,
authorship and the conventions of the text. It consists of docstrings
extracted locally from 20 CPython 3.12.5 source files.

| New documents | Local cache | Fixed correct | With earlier examples | Mean change in points | Range omitting one family |
|---|---|---:|---:|---:|---:|
| 89 chapters, 296,119 attempts | No | 70,742 | 77,953 | +2.38 | +2.09 to +2.89 |
| Same chapters | Yes | 83,352 | 88,180 | +1.65 | +1.47 to +1.98 |
| 20 Python files, 13,879 attempts | No | 1,939 | 2,111 | +1.27 | +0.93 to +2.04 |
| Same Python files | Yes | 5,122 | 5,223 | +1.03 | +0.77 to +1.30 |

The local cache sees only words already answered in the current document.
For the same preceding word and two-letter prefix it supplies the last
actual completion. On the technical chapters this simple addition to the
fixed model **beat the uncached larger model by 5,399 hits**. Measuring
against the cached baseline reduced the extra benefit of retaining Reader
history to 4,828 hits. Seven chapters still lost accuracy. The largest
cached loss was 36 suggestions in *Fast Generation Architectures*.

| Family | Added examples alone, points | Added examples with cache, points |
|---|---:|---:|
| Book part I | +2.88 | +1.99 |
| Book part II | +3.25 | +2.20 |
| Book part III | +0.84 | +0.67 |
| Book part IV | +2.54 | +1.75 |
| Python text | +2.30 | +1.80 |
| Python numbers and dates | +1.74 | +0.85 |
| Python files | −1.04 | +0.21 |
| Python runtime | +2.08 | +1.26 |

For Python, remove the text family. The uncached mean of the remaining
three falls to +0.93 points. In `pathlib`, the extra examples fixed 12
answers and broke 33 without caching. With caching they fixed nine and
broke nine. The largest cached loss shifted to `contextlib`, four of 228.
The mean of the cached family gains was +1.03 points. Pooling all word
positions instead gives only +0.73. Choosing the weighting after seeing
those two numbers could reverse a decision at one point.

These are exact descriptive results on the named documents. We weighted
documents equally within each family and families equally within each
collection. The omission range varies composition. It is not a confidence
interval for future authors. A one-point gain survived all four omissions
on the book with both baselines. The Python result remains sensitive to
composition. It establishes neither a reliable gain nor a reliable loss.
Neither collection measures human typing effort or the value of governance.

### Verify the transfer comparison

Use the same Git history and **CPython 3.12.5** with the matching 20
standard-library source files. No network or package installation is
required. The first command checks their joint hash, checks the original
inputs and reconstructs E11's training pairs and memory. The second
compares the [complete scored record](transfer.json) byte for byte.

```sh
python3 -B -S experiments/adaptive_completion/transfer.py --check
python3 -B -S experiments/adaptive_completion/transfer.py --score | cmp - experiments/adaptive_completion/transfer.json
```

In the [runner](transfer.py), `cold` and `local` store the counts in this
order — fixed hits, memory hits, gained hits, lost hits, fixed abstentions
and memory abstentions. Each document includes its target count, family,
duplicate lines removed and distinct cache keys. None of the 109 documents
was dropped. The filter removed 462 repeated lines in the book and 493 in
Python, including within-collection repeats. Rewrapped passages and shorter
shared phrases can remain.

The design and code were fixed before target scoring on December 15.
One scored pass, no tuning, repairs or replacements, and one identical
verification replay. The sorted-group checker and the counting model
agreed on every prediction. A second implementation checked the previous
occurrence of each cache key. They share the extraction code and host.
Controls exercised a one-point gain and loss, a tie, concentration in one
family, a harmful repeat, missing data and disagreement. The local record
is hash-bound with no external registration.

The scored pass took 3.11 seconds elapsed and 3.02 CPU seconds including
subprocesses. Checks and fitting took 0.71 seconds, book evaluation 1.93
and Python evaluation 0.42. Peak reported resident memory was about 90 MiB.
The two serialized tables were 193,217 and 484,066 bytes. The largest
document caches held 4,847 and 1,356 keys respectively. This measures a
combined local run. There is no estimate of deployment latency, independent
operator time or long-term maintenance cost.

## Would a smaller refit deliver the same service?

**Yes, on this offline workload.** If disk space is the constraint,
keep the conventional refit. It saved 620,289 installed bytes with the
same 6,412 correct first suggestions. The earlier experiment chose
memory for its removable examples. These are different priorities.
The compact table cannot by itself show which observations to remove
when the owner withdraws one example. Neither route tested selective
removal. Both removed the whole version.

This is a retrospective cost comparison, separate from the earlier
accuracy measurement. The [measurement design](lifecycle.md) fixes the
workload and the quality rule. The first timing attempt failed before
service. The evaluator expected both model representations and received
only one. Its incomplete run cost was unavailable. The first line of
the [record](lifecycle.jsonl) retains that attempt's hashes. In the
second design both methods pay for the same complete four-table review
before installation. The numbers below exclude the failed instrument
attempt. They describe running an already implemented local comparison.
They cannot estimate the cost of building it.

### Count the useful answers first

Each lifecycle starts from the same Git inputs. It fits a fixed fallback,
a conventional refit, removable memory and the adverse candidate.
Each distinct predictor tries four settings and shares its choice across
equivalent representations. Verification reconstructs predictions by
sorting the examples. It covers 20,557 qualification positions per
representation and rejects the adverse proposal. Only the selected
representation supplies answers during service. Both check a digest and
scope on every batch. The governed service also checks the original
examples and its lease. The ordinary service keeps its permission and
digest in the controller.

In every completed run, the five use batches contained 22,137 requests.
There were 6,412 exact hits, 15,722 wrong words and three abstentions.
The whole prediction sequence had the same digest on all eight runs.
Every run refused an out-of-scope call and a call after retirement.
Every fallback answer was checked against the fixed model. No backup,
repair, refusal or fallback check earns extra useful work. No instance
of unauthorized use, prediction disagreement or remaining service file
was observed in these checks.

### Price the whole run

Each range covers two runs with the order of the methods reversed. All times are local measurements on ARM64 macOS with Python
3.12.5. A worst observed batch is the maximum of ten, with no inference
about rare production delays.

| Workload | Method | Wall seconds | CPU seconds | Wall ms per 1,000 correct | Worst batch ms | Largest measured process MiB |
|---|---|---:|---:|---:|---:|---:|
| Ordinary use | Refit | 3.282–3.301 | 3.258–3.277 | 512–515 | 4.20 | 70.9 |
| Ordinary use | Memory | 3.403–3.504 | 3.379–3.390 | 531–546 | 4.36 | 77.3 |
| Changed index | Refit | 3.284–3.293 | 3.259–3.267 | 512–514 | 6.23 | 71.5 |
| Changed index | Memory | 3.393–3.403 | 3.368–3.377 | 529–531 | 7.19 | 76.6 |

Most ordinary elapsed time was spent before service. The search for a
context setting averaged about 1.51 seconds per run. Installation averaged
2.37 ms for refit and 111.70 ms for memory, which rebuilt the index and
bound it to the examples. Serving the five batches averaged 21.58 and
23.05 ms. Independent readback and prediction checks took about 292 ms
and 291 ms. Removing the version and checking all fallback answers
together took about 83 ms per route. These timings include the actual
cost of the evaluator. Two runs do not establish a speed ordering.

The refit kept 484,066 logical bytes in the service directory and
memory kept 1,104,355. From installation checks through the last
observation, ordinary use consumed 150,985–152,895 and 344,671–349,451
byte-seconds respectively. File sizes exclude the shared source tree
and transient files outside that interval. The backup and the fixed
model were in memory. Peak process size is the larger of the process
and child high-water marks, not simultaneous system memory.

In the separate stress runs an injected change preserved the file size.
Both methods refused the third batch, restored the checked table and
retried once. Detection through successful retry took 5.13–5.18 ms
for refit and 5.79–6.30 ms for memory. This exercises one repair and
gives no estimate of how often corruption occurs.

Each run made 28 Git calls and one local proposal subprocess call.
The predictors are frequency tables. There were no remote generation
calls, API tokens, network requests, human interventions or ongoing
service contracts. The run covers installation, observation, a maintenance
incident in the stress condition, rollback checks and retirement. It
does not cover unattended operation over time, researcher labor or
separately administered machines. No P5 task or frozen decision changed.

### Inspect the measurements

The first two lines are attempt headers. The eight rows following them
contain timings in nanoseconds except where labeled, measured memory,
call counts, batch durations and the prediction digest. Recount
them from the project root.

```python
from pathlib import Path
from hashlib import sha256
import json

folder = Path("experiments/adaptive_completion")
failed, design, *runs = map(json.loads, (folder / "lifecycle.jsonl").read_text().splitlines())
for key, name in [("original", "result.json"), ("code", "lifecycle.py"), ("design", "lifecycle.md")]:
    assert design[key] == sha256((folder / name).read_bytes()).hexdigest()
assert design["series"] == 2 and failed["original"] == design["original"]
assert [r["route"] for r in runs] == ["refit", "memory", "memory", "refit"] * 2
assert len({r["outputs"] for r in runs}) == 1
for i, r in enumerate(runs):
    assert (r["requests"], r["accepted"], r["silent"]) == (22137, 6412, 3)
    assert r["fault"] == (i >= 4) and len(r["recovery_ns"]) == int(r["fault"])
    assert len(r["batch_ns"]) == 5 and sum(r["batch_ns"]) <= r["phases_ns"]["serve"]
    live = r["phases_ns"]["serve"] + r["phases_ns"]["observe"]
    assert r["live_byte_seconds"] == r["bytes_installed"] * live / 1e9
    print(r["route"], r["fault"], r["wall_ns"] / 1000 / r["accepted"])
```

Use the same Git revision as E11 and a Unix host. The first command
exercises both service paths on small controls. The second prints a
fresh series to standard output and removes its private service
directories. Timing values will vary. Keep the two original headers
and observations intact.

```sh
python3 -B -S experiments/adaptive_completion/lifecycle.py --check
python3 -B -S experiments/adaptive_completion/lifecycle.py --measure
```

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
