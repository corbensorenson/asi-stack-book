# One request, three machines

Can you tell a faster answer from a changed answer? Try the tests in
order. Reading the saved observations works on an ordinary laptop.
The two reruns have different hardware requirements. There is no
installation, model download or network operation in the examples.

## Start with the records

Use Python 3.11 or later. In a checkout, start in
`experiments/inference_lab`. For individual downloads, keep these files
together. Put the training course's `journeys.py`, `train.py`, `verify.py`,
`protocol.json` and `results.json` in a sibling folder named
`training_journeys`. Keep the original file names and line endings.

```sh
python3 -B ../training_journeys/verify.py
python3 -B audit.py
python3 -B -m unittest -v test_lab.Archive
python3 -B repeat.py
```

The first command checks the original training record. That learner
uses a fixed window of five symbols. In its seed 13 supervised run the
traveller going east three times from zero gets `@2`. Look at the first
row of `cpu_run.json`. It carries that answer alongside the outputs of a
separate causal Transformer. The new task asks for all three intermediate
tickets followed by an end marker. It is a harder output contract. The
difference in accuracy cannot be attributed solely to architecture.

The audit uses a second implementation of the railway that walks a
seven-element ring. It rebuilds each speculative prefix and independently
reads each departure board. It rejects changed order, missing cases,
impossible timing, stale state and damaged scores. It cannot infer logits
or hardware timing from a result file. Rerun to test the implementation.

The last command rebuilds both second runs in memory. The file
`repeat.json` stores only the fields that changed in fresh processes.
The reconstruction checks the SHA-256 digest of each original file
and each reconstructed file, then compares the deterministic outputs
and audits the new measurements. This verifies the recorded replay.
To collect new timings, run the experiments below.

## Reproduce the Transformer on CPU

The reference run uses Python 3.12.5 and PyTorch 2.8.0 on one CPU
thread. No external dataset, checkpoint, compiler or GPU is required.
From a checkout, run the following in the lab directory.

```sh
python3 -B -m unittest -v test_lab.Mechanics
python3 -B itinerary.py my_cpu.json
python3 -B audit.py --only cpu --cpu my_cpu.json
python3 -B compare.py cpu cpu_run.json my_cpu.json
```

The output must be a new path. The comparison keeps the complete
sequences, branch decisions, error traces and training losses. It
separates machine-dependent durations from exact checks. A floating-point
difference on another runtime deserves inspection. Never replace the
reference record to make a test pass.

**Trace one position.** For `ask 0 east east east` the five inputs
are 3, 8, 5, 5, 5. The ideal output is 16, 17, 18, 1. These are
`@1`, `@2`, `@3` and the end marker. The full model recomputes all
known positions. The cached model retains key and value tensors for
each layer and projects one more input at a time. Both choose greedily
from the full vocabulary. The single batch alternatives handle all
27 journeys together.

In `rows[0].errors` each pair gives maximum absolute logit difference
on the same known prefix. The first column uses correct state. The
second reuses the previous position index for each new token. Position
zero in the trace is the ordinary prompt pass for both. Check where
the columns diverge. The deliberate error is a sensitivity control,
never a serving option. The mechanics tests also append a multi-token
chunk to a shared state and change a future input.

**Inspect the draft.** Each cycle stores a small model's guesses
and all corresponding target choices, including a possible bonus.
At the first mismatch keep the target correction and discard later
guesses. At the four-slot limit discard any excess bonus. Full prefix
recomputation and recording the trace are included in the speculative
time. These choices make the lesson easy to inspect and expensive to
run. They cannot price a production implementation.

**Inspect the rounding.** Each linear weight row is rounded onto
15 levels with one scale. We restore float32 before execution.
Embeddings, normalization and biases stay unchanged. The resulting
greedy output changes measure a numerical intervention. The experiment
does not store packed weights or use low-bit kernels.

## Repeat the departure-board trial

Read `board_protocol.json` first. A run needs an existing local
`mlx-community/Qwen3-4B-Instruct-2507-4bit` snapshot with the exact
weight hash in that file. Use an MLX-capable Apple silicon Mac. The
original machine has 16 GiB of shared memory. Check available memory
before loading. The archived record names the runtime versions, including
mlx 0.31.2, mlx-lm 0.31.3 and the tokenizer libraries. Use a Python
environment containing those packages. Use the snapshot directory
itself as `SNAPSHOT`. The script operates offline and refuses mismatched
weights. If those resources are unavailable, use the saved rows.

```sh
python3 -B check_tokens.py "$SNAPSHOT"
python3 -B serve.py "$SNAPSHOT" my_board.json
python3 -B audit.py --only board --board my_board.json
python3 -B check_tokens.py "$SNAPSHOT" my_board.json
python3 -B compare.py board board_run.json my_board.json
```

The optional token audit reads the local tokenizer and verifies snapshot
hashes without loading the model into the inference engine. The Python
standard-library audit needs neither. Each invocation of `serve.py` runs
one profile board, two development boards and four fresh boards, in that
order. A completed run has 25 groups of eight rows. A failed attempt
can leave a `.partial` diagnostic beside the requested result. Keep that
separate and use a different name if correcting the setup.

The prompts are generated service numbers and gate letters. The first
request of each group starts empty. Later requests may retain the longest
**identical prefix of token IDs** from the preceding request. At least
the last input token is evaluated. Only one user and one board share state.
The program synchronizes scores, includes the first argmax in the prefill
clock, and separately records the remaining generation cost. Prompt rendering,
tokenization and answer checks contribute to the total. Model import and
load are separate. Existing OS caches, other processes, thermal conditions
and background power management remain uncontrolled. A deadline miss is
reported even when the request eventually completes. A live server that
cancels work needs its own trial.

**Change one thing.** In a separate exploratory copy replace the repeated
board with a new board per passenger. Re-plan the input and score checks
first. Predict how much of a system prompt is still shared. A result on a
stable shared table offers no direct estimate for this workload. Keep all
variants separate from the original protocol and observations.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
