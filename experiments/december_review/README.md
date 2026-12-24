# When changing one control changes the decision

24 December 2026 · Local follow-ups and teaching experiments. [Design and thresholds](plan.md). The review identified both confounds after seeing the earlier results. The new panels change inputs, with no independent lab or new task family. Keep the original experiments available for comparison.

## Overwrite

**Use an exact table if the sixteen keys are known.** It needs sixteen value bytes with the supplied approval rule. The 8 × 16 matrix would take 512 bytes in single precision before its addresses and working space. It serves here as a controlled source of interference.

[Memory II](../memory_transfer/results.md) trained a gate to vary the amount written, then compared it with a control that always wrote approved values at full strength. Claude’s exploratory adjustment reproduced in all five training seeds at both widths. A matched retrain gives the following numbers of successful pairs. Both answers must be right. Each cell sums five fits on *the same* 512 pairs. Width describes the head. Every matrix uses eight address dimensions.

| Input and width | Learned admission | Binary, full | Exact rejection, 0.4 | Exact rejection, fitted |
|---|---:|---:|---:|---:|
| Original 96 | 857 | 840 | 1,221 | 1,232 |
| Original 384 | 851 | 846 | 1,248 | 1,251 |
| Fresh 96 | 835 | 763 | 1,225 | 1,229 |
| Fresh 384 | 799 | 752 | 1,225 | 1,208 |

The fitted control beat full strength on every fresh comparison by more than five percentage points. It did **not** consistently beat 0.4. Admission also feeds the local branch. To isolate interference, remove that branch and training entirely. With approved strength 0.54 on the 96-event panel, leaking 0.13 on rejected events cut the mean from 233.2 to 177.8. [Corrective writes and finite key capacity](https://arxiv.org/abs/2102.11174) predate this comparison.

### When should we trust an erase?

Let a read be the vector r. Ordinary delta writing adds the outer product of the address with a fraction of (new one-hot − r). Subtraction uses a dual direction from the pseudoinverse and subtracts the **decoded** old one-hot instead. A mistaken subtraction creates an error that can survive subsequent writes. Compare the largest two read coordinates. With a margin of at least 0.1 use subtraction. Otherwise use ordinary delta at 0.4. The first sixteen events initialize distinct keys, so they subtract nothing. The rule knows this detail of the generator.

| Mean successful pairs / 512 | 32 events | 96 | 384 |
|---|---:|---:|---:|
| Full | 232.4 | 171.0 | 139.8 |
| Tuned constant | 375.4 | 249.0 | 188.8 |
| Falling | 362.8 | 255.4 | 190.4 |
| Separate erase | 375.4 | 249.0 | 188.8 |
| Always subtract, tuned scale | 404.8 | 267.6 | 130.4 |
| Subtract on confidence | 436.6 | 365.8 | 217.2 |
| Least squares given final truth | 444.0 | 443.0 | 448.4 |
| Table | 512 | 512 | 512 |

The confidence rule beat the tuned constant by 12.0, 22.8 and 5.55 percentage points at width eight. The last margin is close to the cutoff. This is an observed decision rule, with five fresh panels per length. The fit sees the target table and minimizes squared error, so it cannot certify a maximum number of correct classifications. [All development choices and tests](writers.csv) include widths twelve and sixteen. Changing the key geometry changes the problem. Even a tie on an orthogonal basis tells us little about superposed keys. The numerical study uses double precision. It measures no speedup.

**Triggered readout comparison.** On separate histories, reading the largest coordinate solved 446, 372 and 205 pairs. The three trained heads averaged 454.0–454.6, 360.0–362.6 and 197.6–200.0. Keep direct readout for this task. [Head counts](heads.csv) concern three ticks and width 96. They leave general refinement open. Next remove the initialization guarantee, tune the fallback as carefully as the constant, and try a new key geometry without looking at test margins.

## Values

[Memory III](../memory_fieldwork/results.md) originally graded four forced choices per log. Claude’s exploratory direct-value comparison on 25 Qwen logs changed approved records from 44 to 96, the hybrid from 47 to 80 and full history from 45 to 73 out of 100. An earlier exploratory run still asking for letters after intermediate reasoning improved full logs from 43 to 60 but reduced approved records from 45 to 34. Only the first met that run’s 15-point threshold. These observations motivated the following test.

Our separately specified keyed-value prompt, case folding and greedy decoding gave 100, 80 and 73. All 88 known answers and 12 unknowns were correct with approved records. Four hybrid slots were unreadable and counted wrong. For full history, 19 wrong answers matched earlier approvals. This count allows any earlier matching value and does not identify the cause of a response. Focal approval pairs rose from 0 to 9 of 25 correct on both sides. We changed the prompt, order of alternatives, output contract and decoder together. [Experiments on format constraints](https://arxiv.org/abs/2408.02442) and [a separate intervention study](https://arxiv.org/abs/2509.21791) give reason to measure each setting separately.

## Clock

A one-head attention block predicts the clean next symbol from a corrupted period-eight sequence or recovers the latest item from independent noise. The query attends only to earlier positions. Our MultiCoil operationalization assigns the eight rotary planes frequencies 2πj/8 for j from 1 to 8. The wrong-clock arm draws a period from 10 through 23 per seed. Standard RoPE uses a geometric ladder. Train at 32, select learning rate on different 32-symbol examples, score five paired seeds. [All arms](rotary.csv) have 1,024 test cases per seed.

| Task and length | Standard | Period eight | Random period | Vote by residue or copy last |
|---|---:|---:|---:|---:|
| Periodic 64 | 286.0 | 955.4 | 702.4 | 972.0 |
| Periodic 128 | 286.4 | 1,007.8 | 713.4 | 1,018.4 |
| Recent 64 | 388.8 | 414.6 | 483.2 | 1,024 |
| Recent 128 | 265.2 | 354.8 | 405.2 | 1,024 |

The correct clock supplied useful information. The ordinary clock-aware rule still led. We would not adopt the learned version. A random period can share factors with eight. This miniature tests a frequency choice, leaving winding, adapter training, language extrapolation and published implementations open.

## Selective observation

A neglected group needs a policy switch when its success probability exceeds one half. Half the simulated worlds have probability 0.35 and half 0.65. Keep the incumbent on ties or no observations. After 200 logged outcomes, buy twenty random audits from a balanced population or collect more of the same logs. Outcomes are independent within a group, the observation policy is fixed during each run and sampling is unbiased inside the group.

[Five seeds of 2,000 worlds](audits.csv) give 17% errors with twenty audits against 50% even with 200 more passive logs at zero coverage. At 1% coverage the errors are 14.55% and 28.30%. At 5% the order narrowly reverses, 8.85% versus 8.42%. Count expected informative outcomes. Twenty audits buy ten, so two hundred passive logs catch up at a share of 0.05. Equal expected counts need not yield identical risks. If one audit costs ten logs this is the relevant comparison. Change that price or introduce selection within groups and recompute. This isolates the observation mechanism in a single feedback round.

## History

[100 real changes](changes.jsonl) from the first-parent history include 35 additions, 15 deletions, 15 modifications and 35 absent controls. Each case supplies prior existence and up to eight path operations. [Child tree truth](truth.csv) is separate. Always present, retaining and inverting the last state each got 50. Keyword overlap and a broken delete handler each got 85. [Exact replay](history.csv) got 100. This curated balance does not estimate the frequency of maintenance errors. Use it to check an adapter before asking a model about semantic changes.

## Discovery

A separate AI reader wrote [forty questions and named destinations](questions.tsv). SHA-256 of the sealed panel was `d7976eaf4b8f08ed904b7cd45ebd5462381e273e2b79b4330ac36e1b07d51ae0`. Ranking froze at `1a3aff16e` before opening. On the three published search files of the preceding edition, 19 first, 33 top ten and zero empty. [Every rank and first result](discovery.tsv) includes the seven misses. A single preselected destination can exclude useful alternatives. No blind retest claim follows from later replays. Use `node atlas/tests/blind_search.cjs SITE/explore experiments/december_review/questions.tsv` to check the current index. This tests ranking, separately from exact address resolution.

## Replay

From this directory, Python 3.12. Training uses PyTorch 2.8 and NumPy. The small learning examples and model weights are generated in memory. Record counts in the tables are observations on these inputs.

```sh
python3 retrain.py > /tmp/retrain.jsonl
python3 writers.py | diff - writers.csv
python3 heads.py | diff - heads.csv
python3 rotary.py | diff - rotary.csv
python3 audits.py | diff - audits.csv
python3 replay.py | diff - history.csv
python3 replay.py --git | diff - history.csv
python3 learning.py | diff - learning.csv
python3 systems.py | diff - systems.csv
```

The Git check requires a full checkout. `replay.py --freeze` rebuilds cases and `replay.py --git --truth` emits child labels. Hardware and numerical libraries can change optimization paths. The [training rows](retrain.jsonl) encode direct successes as hexadecimal bitsets. Count with `int(mask,16).bit_count()`.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
