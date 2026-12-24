# When a good-looking ticket goes to the wrong stop

Take seven stops in a circle, numbered 0 through 6. East adds one, west
subtracts one, and stay leaves the traveller in place. After stop 6 comes
stop 0. A ticket machine must return a single token such as `@3`.

    ask 0 east east east

Before looking at the results, predict what a machine can learn if its
instructions always end in a ticket and never in a sentence. How would
you tell whether it learned to navigate?

## Ten-minute investigation

Use this folder from the project. The quick check requires only Python 3.9+
and the files next to this guide. It reads a small record and checks the
program identities, exact answers, budgets, split and fixed competitors.
It does not run the model or prove the recorded logits.

```sh
cd experiments/training_journeys
python3 -B verify.py
python3 -B positions.py
python3 -B steps.py
python3 -B -m unittest -v test_lab.Data test_lab.Lessons
```

Open [results.json](results.json) at `runs → 13 → sft → metrics → answers`.
The first three test journeys are shown below. Each has a different start.

| Journey | Correct ticket | SFT response for seed 13 |
|---|---|---|
| 0 east east east | @3 | @2 |
| 1 east east stay | @3 | @2 |
| 2 east east west | @3 | @2 |

The machine gets the format exactly right on all 27 journeys. Only five
tickets take the traveller to the right place. The same distinction
matters when a tool call parses successfully and then edits the wrong file.

## Reproduce the experiment

Use a CPU environment with PyTorch and NumPy already available. Training
and the audits make no network requests. The measured environment was
CPython 3.9.23, PyTorch 2.7.1 and NumPy 1.26.4 on Apple silicon, macOS
arm64. The trainer uses NumPy to read the bytes of each tensor for
checkpoint identity and the Unix `resource` module for memory usage.
On the tested platform
the code uses CPU tensors throughout. No accelerator, model files or
corpus are required. To check the actual environment first, run

```sh
python3 -c 'import sys, resource, torch, numpy; print(sys.version, torch.__version__, numpy.__version__); print(torch.ones(1).device)'
```

If the import fails, use a Unix environment with those packages available.
The quick check still works without it. Run the following from this
folder using the same interpreter for each command.

```sh
python3 -B -m unittest -v test_lab
run_dir=$(mktemp -d)
python3 -B train.py "$run_dir/replay.json"
python3 -B verify.py "$run_dir/replay.json"
```

The trainer accepts a new output path outside the lab. After a match,
remove that one copy with `rm "$run_dir/replay.json"` and
`rmdir "$run_dir"`. Keep a mismatch and check the platform, package
versions, seed, stage and first changed answer. A different architecture
or math library can change floating-point results. A different hash
does not tell you whether a particular prediction changed.

The measured training loop including evaluation took 2.42 seconds for
all three seeds, excluding Python startup and imports. Process high water
was 277,348,352 bytes. A clean directory with just the design, generator,
trainer and tests, an empty home and the same installed interpreter gave
2.47 seconds and 278,085,632 bytes. All deterministic fields matched,
including predictions, parameter hashes, metrics and recorded losses.
These are two runs on one host. They establish local repeatability.
The ten files together occupy under 100 kB of file content. Allow about
40 kB more for the replay JSON, excluding the installed environment.
The file stores no checkpoint. One full set of weights would require
27,864 bytes of float32 values before serialization overhead.

## Follow a single model

Read [the fixed design](protocol.json) before the [generator](journeys.py)
and [training loop](train.py). The corpus is an original enumeration
of seven starts and 27 three-move sequences. For each sequence reserve
one start for test and the next for validation. The other five train.
Templates derived from a journey stay with it. This tests combinations
of familiar parts. The split is systematic, so test performance can
depend on the particular combinations held back.

| Stage or branch | Parent | What changes | Exact tickets in 27 tests, seeds 13 / 37 / 73 |
|---|---|---|---|
| Random | None | Initial weights | 3 / 0 / 2 |
| Pretraining | Random | Predict route tokens including plain numbers | 0 / 0 / 0 |
| SFT | Pretraining | Imitate the tagged answer | 5 / 2 / 6 |
| Adapter | Pretraining | Same supervision, update only 344 parameters | 5 / 5 / 2 |
| Preference | SFT | Prefer the correct ticket to its clockwise neighbor | 1 / 1 / 1 |
| Imitation | SFT | Continue fitting the correct answer on the same prompts | 5 / 6 / 11 |
| RL | Preference | Sample one answer per prompt, check it by traversal | 8 / 4 / 9 |
| New only | RL | Learn reverse directions under a new tag | 4 / 5 / 7 |
| Replay | RL | Use one third of that budget for old prompts | 9 / 6 / 9 |

Every row scores the same original `ask` task, including both final
branches. On **detour** instead, new-only scores 10 / 6 / 11 and replay
scores 14 / 8 / 7. Replay performed better on the original task for
all three seeds and lost four detour answers in the last seed. That
tradeoff disappears if we report only an average over both tasks.

For a cheap comparison, the most common training destination gets 3 of
27. Conditioning that guess on the start gets 2. Arithmetic gets 27.
A machine that must always give correct directions should use the rule.
The learning question is how a specified update changes generalization.

## Check a tempting conclusion

For seed 13, preference loss on three sampled training batches fell from
0.693 to 0.450 to 0.352. On the test journeys the model still ranked the
correct ticket above its one specified rival on 18 of 27, exactly as before.
Exact answers fell from five to one. A third ticket can outrank both.
The alternative imitation branch got five correct. The comparison gives
the methods the same prompts and steps. The preference method also scores
a rejected answer and a frozen reference. Compute was unequal.

A second comparison starts from the preference branch. RL increased exact
answers in all three runs. The design has no additional 60-step imitation
branch starting from those same weights. It cannot separate the effect of
RL from the opportunity to keep training. Design that control before
trying a different optimizer.

The [tests](test_lab.py) challenge overlap, answer format, masking, a
gradient sign error, unequal microbatches, missing optimizer state, adapter
initialization and a batch with no reward variation. Each test has a
specific scope. See [verify.py](verify.py) for what can be recomputed
without loading PyTorch. Predictions are saved for the primary task.
To challenge derived metrics such as pair wins or detour accuracy, rerun
the trainer. Only three seeds and a single constructed task were measured.
There is no estimate here of human preferences, language understanding,
or the relative quality of methods at larger scale.

## Is the loss hiding an easy prediction?

After inspecting the original scores, we separated all six route
positions. This is a follow-up analysis. [positions.py](positions.py)
checks the mean losses and destination counts in [positions.json](positions.json)
against the original records without a training dependency. With
PyTorch installed, run `python3 -B positions.py --replay` to train the
three pretraining checkpoints, require their original weight hashes
and compare the whole position record. The simple grammar comparator
assumes a uniform distribution over allowed tokens at each position.
It uses no information about the moves. Its mean of 1.198 nats beats
the three pretrained means on this fixed split.

[steps.py](steps.py) works through the scalar optimization examples
and classifies each joint success, loss and gain. The paired analysis
uses the saved answers. These additional diagnostics did not determine
the original budget, checkpoint choice or outcome definitions.

For a fresh run on Apple silicon, use the same commands and let the
model remain on CPU. For a larger experiment, first choose what must
remain fixed, such as scored tokens, wall time or memory. Changing
hardware, context length or architecture creates a new comparison.
Keep its protocol, costs and results separate from the saved lab.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
