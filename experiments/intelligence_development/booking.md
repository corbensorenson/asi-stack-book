# Can you recover the rule?

From the unpacked directory, run `python3 -ISB check_acquisition.py` with
Python 3.9 or later. The check compares the supplied digests and groups
notices by key independently of the original nested loop. It reuses the
case generator and the captured responses. That tests scoring, without
generating a new answer or estimating variation between model runs.
Run `python3 -ISB acquisition.py` to see every disposition. The order in
the JSON lines is shuffled. Use the zero-based booking identifier to align
the direct answer with its case. Numbers for days are ordinal indices.

Read [the prospective plan](acquisition.md) first. Development used eight
labels. Four fixed specialists got the first chance. The seven-key search
adds the three possible pairs. A competing conventional search tries the
three pairs directly. Each sees the same eight examples. A fourth comparator
gets the key from the designer. That is privileged knowledge.

To see the exact model input without installing MLX, run the following
from the unpacked directory.

```sh
python3 -B -c 'import acquisition as a; print(a.prompt(a.tasks()[0]))'
```

For a new generation on a compatible Apple machine with the specified
snapshot already cached, copy the script and plan alone into an empty
directory. Match the versions in the first line of each log. Run
`python3 acquisition.py fit`, preserve the resulting file, then
`python3 acquisition.py test`. The two generation commands refuse to
overwrite existing logs. Recount the new pair with `python3 acquisition.py`.
The recorded prompt hashes check input identity. Inference timing varies.
The files supplied here describe one local run.

## Findings on 48 invented bookings

The registered plan is at `ff2aed6df`, code at `0290e8b55` and retained
development choices at `7afed1512`. Each symbolic fit consulted the
same eight labels. Scores use exact matches. Each eligible join scans
all notices and compares every selected field. The format guard returns
before a scan on six cases. Storage counts UTF-8 bytes of the field key
alone. Shared executor, examples, prompts and log storage are separate.

| Rule | Fit candidates × labels | Fit field comparisons | Key | Test joins invoked | Test field comparisons | Correct | Wins / losses / ties for seven-key search against row |
|---|---:|---:|---|---:|---:|---:|---|
| Four specialists | 4 × 8 | 72 | 2 | 48 | 72 | 36 | 12 / 0 / 36 |
| First five | 5 × 8 | 96 | 12 | 48 | 144 | 48 | 0 / 0 / 48 |
| All seven | 7 × 8 | 144 | 12 | 48 | 144 | 48 | 0 / 0 / 48 |
| Exclude 12, refit | 6 × 8 | 120 | 2 | 48 | 72 | 36 | 12 / 0 / 36 |
| Ordinary pair search | 3 × 8 | 72 | 12 | 48 | 144 | 48 | 0 / 0 / 48 |
| Designer-specified | 0 | 0 | 12 | 48 | 144 | 48 | 0 / 0 / 48 |
| Ignore changed format | reuse seven | 0 additional | 12 | 48 | 156 | 42 | 6 / 0 / 42 |
| Proposed by model | one prompt | unobserved | invalid | 0 | 0 | 0 | 48 / 0 / 0 |
| Direct model | examples per query | unobserved | none | 0 | 0 | 0 | 48 / 0 / 0 |

Each candidate-label pair invokes one join and one label check. Each
test row receives one final score per arm, including invalids. The
separate hindsight diagnostic considers 192 specialist outputs (432
field comparisons if fully materialized). The replay short-circuits
once any passes. It finds no passing answer on IDs 2, 10, 18 and 26.
All four involve a moved platform, two conflicting distractors and a
flexible ticket. Two restricted versions receive K from the platform
specialist for the wrong reason. It matches only the running distractors.
The partial menu can succeed by accident. Search adds twelve correct
answers over the day-only fit. Drop pattern 3 or 8 and six gains remain.
Drop any other pattern and twelve remain. The fifth key happens to be
the right one by the registered order. The experimenter designed that
space. The discovery is a parameter choice within it.

One invalid key proposal accounts for 48 downstream misses. The 48
direct calls are separate. All 49 model replies began explanations and
ran to the 12-token limit. None had the required form. The proposal
consumed 357 input tokens and 12 output tokens in 3.906 seconds after
1.485 seconds of load. Direct calls took 18,444 input tokens and 576
output tokens in 171.836 seconds after 0.972 seconds of load. Intervals
include prompt preparation and device synchronization. No retry, model
training, human labor measurement or uniform compute price follows.
This cap left the model's reasoning accuracy unmeasured.

Use the conventional join on this schedule. A search over the ordinary
pairs finds the same answer with fewer development checks. A different
key space, changed authority or unreliable status requires a new test.
