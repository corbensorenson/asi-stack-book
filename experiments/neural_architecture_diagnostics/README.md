# Which part of a model comparison did the work?

The [original typed reader](results.json) and [original digits study](digits/results.json)
come from [revision 77cf530f8](https://github.com/corbensorenson/asi-stack-book/tree/77cf530f8aa80a93157ff55e20dd8213e5ce7846/experiments/neural_architecture_diagnostics).
The December 11 teaching revision adds an exploratory scale comparison and
separates an evaluation timer. [File digests](teaching_inputs.json) identify
the exact local revision of each input, including the new code. Run these
commands at the checkout root with those files present.

## Check the counts before training

```sh
d=experiments/neural_architecture_diagnostics
python3 -B "$d/verify.py"
python3 -B -m unittest -v tests.test_neural_teaching_replay
```

This path reads the retained JSON and checks the file digests, seed/arm
coverage and calculations with the Python standard library. It requires no
model weights, network access or private data. The commands print results to
the terminal. They cannot independently verify the original predictions.

## Repeat the CPU comparison

The original runs used PyTorch 2.7.1. The inner probe used Python 3.9.23,
PyTorch 2.7.1 and scikit-learn 1.6.1 on Apple silicon with one PyTorch
thread. On December 12 I repeated all three comparisons with
Python 3.12.9. This is the exact package set I used on macOS ARM64.
Use a separate environment from the publication checks. The setup
requires `uv` and may download wheels. If a wheel is unavailable,
record the missing package and platform before trying another profile.

```sh
out=$(mktemp -d)
echo "$out"
uv venv --no-project --python 3.12.9 "$out/venv"
py="$out/venv/bin/python"
uv pip install --only-binary :all: --python "$py" \
  filelock==4.5.3 fsspec==2026.9.0 jinja2==3.1.6 \
  joblib==1.5.1 markupsafe==3.0.4 mpmath==1.3.0 \
  networkx==3.7 numpy==2.2.6 scikit-learn==1.6.1 \
  scipy==1.15.3 setuptools==84.2.1 sympy==1.14.0 \
  threadpoolctl==3.6.0 torch==2.7.1 typing-extensions==4.16.0
uv pip freeze --python "$py" > "$out/versions.txt"
"$py" -I -B -c 'import platform,sys,sklearn,numpy,torch;print(sys.version,platform.platform(),sklearn.__version__,numpy.__version__,torch.__version__)'
```

Run the following in that terminal from the checkout root. Stop on
any error. The probe imports the adjacent digit trainer. Check the
retained inputs before spending time on training.

```sh
d=experiments/neural_architecture_diagnostics
"$py" -EBs "$d/verify.py"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
"$py" -EBs "$d/digits/replay.py" --out "$out/digits.json"
"$py" -EBs "$d/digits/scale_probe.py" > "$out/scale.json"
"$py" -EBs "$d/replay.py" --out "$out/journal.json"
"$py" -EBs "$d/verify.py" --journal "$out/journal.json" --digits "$out/digits.json" --scale "$out/scale.json"
```

Expect 15 typed-reader fits, 25 original digit-network fits plus one
logistic model, and 30 inner fits including five guides. No GPU or model
download is needed. Typed traces are generated locally. The digit scripts
read scikit-learn’s packaged [8×8 images](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html).
No source images or personal inputs are included here. Use the dataset's
own terms for reuse. Keep outputs outside the manuscript and record your
Python, package and processor versions alongside any differences. The
first probe packaging attempt used a Python 3.10-only argument on 3.9 and
stopped before producing results. The version here runs on 3.9.

Replays require identical counts, seeds, splits and input hashes. The
exploratory norms allow relative error 0.00001 or absolute error 0.0000001.
Report drift instead of selecting a new seed. Timing is machine-specific
and excluded from score equality. The corrected journal replay on Python
3.12.5 and PyTorch 2.8.0 matched all 15 non-timing records. That comparison
uses the same implementation and evidence.

### What matched on December 12?

The three training commands took 17.8, 10.2 and 16.9 seconds in the
order above, excluding setup and the final comparison. Allow about
500 MB for the installed environment plus space for the checkout and
package cache. These are local observations on one machine.

Every digit count, class error and split matched, including the
logistic baseline. For the scale probe the only changed field in the
parsed JSON was the Python version. In the typed study, all 15 runs
matched on scores and denominators. Each staged midpoint took 60–64 ms
on this run. The other arms recorded zero for that field. The earlier
records keep their original times.

The checker rejected a copy with seed 71 missing from the scale
comparison, a changed digit count and a staged run reporting no
midpoint time. Repeating these fits tests the recipe on known data.
Estimating transfer requires new cases.

| Rehearsal file | SHA-256 |
|---|---|
| [Input list](teaching_inputs.json) | `60154fd7a595ca0d2481fbe2b44392c292a7e1d3237215417e8a26e7ca914c44` |
| [Comparison code](verify.py) | `cb675ad5efe620629836db39d6a5b254fb6c0a7f049065570590c61774787e09` |

### Can the reader remember, or was it given the answer?

[Protocol](protocol.json) · [Trainer](replay.py) · [Per-seed panels](results.json)

Compare only the two journal arms for the effect of training order.
The 24-event committed score averages 33.9% staged and 60.4% interleaved.
Both receive the same 900 batches per seed. Compare the interleaved arms
for the change in input. A direct keyed lookup already solves these typed
requests by construction. The indexed reader sees the selected record,
so its 100% cannot establish better unaided recall. Charge index creation
separately. Timings in the original staged arm include the update-600
evaluation. The revised trainer records that evaluation separately in
`midpoint_evaluation_seconds`. Never subtract a new duration from an old run.

### Did the teacher's knowledge hurt the student?

[Recipe](digits/protocol.json) · [Original trainer](digits/replay.py) ·
[Scale control](digits/scale_probe.py) · [All counts and norms](digits/scale_probe_results.json)

The original test has 270 images. Logistic regression got 266 right in one
fit. Five student fits averaged 96.3% with labels, 87.4% with trained hidden
targets and 96.7% with random ones. These are results for one split.

For the exploratory check use only the original 1,257 training images.
The stratified inner split uses seed 411. Fit on 1,005 and compare on 252.
The five training seeds are 17, 29, 43, 59 and 71. For each seed, use the
same guide before and after training, compute the ratio of its two hidden
target root mean squares on the fitting images, then divide the trained
targets or multiply the random ones by that ratio. This preserves target
directions. Reset student initialization, adapter and batch order across
conditions. Run 25 epochs at the original loss weights. The gradient
diagnostic compares the two unweighted loss gradients on the shared
student features before update one. Both losses receive weight 0.5.

| Inner comparison | Original scale | Other guide's scale |
|---|---:|---:|
| Trained features | 88.17% | 96.75% |
| Random features | 96.67% | 83.41% |

Labels alone averaged 96.83%. Lowering the trained target scale helped on
all five seeds. Raising the random scale hurt on all five. The larger
targets exerted more initial gradient pressure. The intervention changes
the optimization problem and leaves several possible mechanisms open.
Five runs reuse the same 252 images. They cannot establish a general
distillation effect, a result on unseen writers, or an independent
confirmation. A new question needs its own untouched evaluation.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
