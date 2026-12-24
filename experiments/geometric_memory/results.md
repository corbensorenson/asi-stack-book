# Three seeds, twelve small models

Rebuild with `python3 tables.py`. See [methods and limits](README.md)
and [all per-seed counts](scores.json). Rows reuse 512 questions across
seeds. Percentages average the three runs. No independent-task confidence
interval is implied. Screen the extremes before using the mean.

## Can the model keep the correction and preserve the neighbor?

Percent correct at 128 symbols. Pair columns count **both right** out
of 512 in each seed. Reverse swaps each record’s key and value on ordinary
lookup. No correction is present in that transfer test.

| Model | Lookup | Edit | Preserve | Pairs 17 | Pairs 41 | Pairs 73 | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt | 33.1 | 26.8 | 34.0 | 56 | 62 | 37 | 17.6 |
| window | 17.8 | 19.9 | 20.6 | 0 | 0 | 0 | 17.8 |
| loop | 51.0 | 48.7 | 48.4 | 157 | 106 | 140 | 15.6 |
| sphere | 36.4 | 31.5 | 34.3 | 75 | 48 | 23 | 16.9 |
| delta | 74.4 | 89.3 | 68.4 | 512 | 3 | 512 | 9.5 |
| relax | 100.0 | 100.0 | 99.9 | 511 | 511 | 512 | 3.4 |
| spin | 94.4 | 93.6 | 91.6 | 303 | 512 | 512 | 4.2 |
| integrated | 79.7 | 79.4 | 78.1 | 38 | 512 | 512 | 7.9 |
| vector | 100.0 | 100.0 | 100.0 | 512 | 512 | 512 | 2.3 |
| select | 100.0 | 100.0 | 100.0 | 512 | 512 | 512 | 3.1 |
| local | 20.3 | 20.0 | 20.4 | 6 | 1 | 0 | 19.6 |
| add | 71.9 | 64.5 | 72.3 | 362 | 0 | 507 | 9.2 |

## Byte prediction and expression transfer

Bits per byte (lower is better) on identical final targets. Swap rotates
the first 96 bytes across windows. The next columns give percent correct
on 32-symbol lookup, both sides of a correction, and prefix arithmetic
with 1–3 operations, 7–10 operations, or a left chain of ten. Chance on
single answers is 20%. A guess that always copies the fifth value gets
every edit and no preservation cases right.

| Model | 32 B | 128 B | Swap | Lookup | Both | 1–3 | 7–10 | Chain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt | 3.18184 | 3.35804 | 3.33922 | 99.6 | 98.0 | 25.0 | 21.4 | 19.2 |
| window | 3.12178 | 3.12178 | 3.12178 | 21.5 | 0.0 | 21.5 | 21.4 | 19.3 |
| loop | 3.20572 | 3.38805 | 3.37036 | 99.8 | 97.5 | 25.3 | 19.8 | 19.5 |
| sphere | 3.21186 | 3.29694 | 3.29894 | 99.6 | 98.0 | 27.9 | 20.6 | 19.7 |
| delta | 3.11743 | 3.11743 | 3.11747 | 74.4 | 67.1 | 30.5 | 19.1 | 21.1 |
| relax | 3.14700 | 3.14700 | 3.14701 | 99.7 | 99.7 | 28.3 | 20.8 | 19.6 |
| spin | 3.15601 | 3.15600 | 3.15599 | 95.8 | 90.1 | 26.6 | 19.0 | 18.8 |
| integrated | 3.15485 | 3.15493 | 3.15483 | 80.7 | 68.9 | 26.5 | 20.2 | 19.1 |
| vector | 3.12231 | 3.12230 | 3.12232 | 100.0 | 100.0 | 29.7 | 19.7 | 18.9 |
| select | 3.13797 | 3.13800 | 3.13797 | 100.0 | 100.0 | 28.2 | 19.1 | 19.3 |
| local | 3.13362 | 3.13361 | 3.13362 | 21.2 | 0.2 | 27.1 | 21.4 | 19.0 |
| add | 3.13483 | 3.13478 | 3.13487 | 73.5 | 57.8 | 24.9 | 19.5 | 19.8 |

## Would another two steps pay?

On short lookup, totals out of 1,536 run–item decisions. The kick column
counts changed choices after perturbing the initial state. Closer counts
reduced distance between perturbed and original trajectories at step three.
For each routing rule, + and − count recovered and lost answers relative
to three steps. Both rules continue 256 cases per seed. Correctness at
one, three and five steps uses the whole panel.

| Head | One | Three | Five | Kick | Closer | Movement + | Movement − | Random + | Random − |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| relax | 1533 | 1532 | 1532 | 0 | 1526 | 1 | 0 | 1 | 0 |
| spin | 1471 | 1472 | 1455 | 3 | 1491 | 2 | 9 | 2 | 11 |
| integrated | 1210 | 1239 | 1234 | 8 | 1520 | 9 | 7 | 18 | 22 |
| vector | 1536 | 1536 | 1536 | 0 | 1536 | 0 | 0 | 0 | 0 |
| select | 1536 | 1536 | 1536 | 0 | 1528 | 0 | 0 | 0 | 0 |
| local | 318 | 325 | 298 | 67 | 1536 | 32 | 44 | 52 | 62 |

## What does it cost?

Short lookup accuracy in percent under simulated linear-layer quantization.
Peak/RMS measures the representation immediately before the readout across
all prompt positions. Last columns give mean training seconds per seed
and mean of per-seed CPU median milliseconds per batch of 16 prompts.
The longer input uses the same batch size. Timing includes concurrent
work and quadratic training-style attention or triangular solves. No
incremental decoder or integer kernels were timed.

| Model | Params | Float | W8A8 | W4A8 | Peak/RMS | Train s | 32 ms | 128 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt | 108320 | 99.6 | 99.5 | 99.2 | 4.48 | 6.85 | 2.50 | 12.17 |
| window | 108320 | 21.5 | 22.1 | 20.9 | 4.44 | 6.97 | 2.41 | 14.69 |
| loop | 74848 | 99.8 | 99.8 | 99.9 | 4.78 | 6.89 | 2.51 | 13.93 |
| sphere | 108320 | 99.6 | 99.6 | 99.7 | 4.80 | 9.15 | 3.58 | 14.72 |
| delta | 109360 | 74.4 | 74.3 | 75.6 | 5.01 | 11.74 | 4.35 | 38.69 |
| relax | 113520 | 99.7 | 99.7 | 99.7 | 2.00 | 18.32 | 6.27 | 52.81 |
| spin | 113520 | 95.8 | 95.8 | 96.4 | 2.00 | 22.32 | 8.12 | 48.53 |
| integrated | 113520 | 80.7 | 80.5 | 80.6 | 2.00 | 23.32 | 9.53 | 63.66 |
| vector | 113520 | 100.0 | 100.0 | 100.0 | 4.97 | 14.35 | 3.76 | 35.35 |
| select | 113520 | 100.0 | 100.0 | 100.0 | 2.00 | 18.75 | 5.60 | 42.42 |
| local | 113520 | 21.2 | 22.1 | 20.3 | 2.00 | 27.26 | 6.83 | 50.58 |
| add | 109360 | 73.5 | 73.5 | 73.3 | 4.87 | 9.71 | 3.51 | 20.76 |
