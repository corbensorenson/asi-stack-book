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

### Would you give every model the same prompt?

Give each model the same twenty histories from ten related families. In each cell read **letter → value**, out of eighty questions. Approved means the latest approved record for each key. The hybrid mixes a capped selection with recent events.

| Four-bit model | Full log | Approved | Lexical | Hybrid |
|---|---:|---:|---:|---:|
| Qwen3 4B Instruct 2507 | 31 → 64 | 36 → 80 | 31 → 56 | 40 → 69 |
| Gemma 4 E2B | 18 → 0 | 34 → 0 | 27 → 0 | 23 → 0 |
| Gemma 4 E4B | 25 → 69 | 48 → 80 | 44 → 54 | 30 → 66 |
| Gemma 4 12B | 39 → 79 | 46 → 80 | 32 → 55 | 43 → 70 |

Every E2B slot was unreadable under the specified grammar. All other slots in this table were readable. We accept case and space differences in a unique binding for the requested key. A repeated key or unrecognized value costs the slot. After inspecting E2B replies we allowed explicit fields such as `name = Coral search, value = legacy` in a [second parser](labels.py). The E2B scores become 56, 60, 44 and 60 with 2, 20, 16 and 13 unreadable. Treat this as sensitivity analysis. A rejected format gives us little information about whether the model tracked a change.

Rotate the values, rename the entities and reorder the questions on all 25 reference histories. Keep event order, approvals and family membership. The entries give **correct / unreadable** out of 100. These are transformations of existing problems. They cannot establish generalization to new domains.

| By value | Full log | Approved | Hybrid |
|---|---:|---:|---:|
| Qwen3 4B | 78 / 0 | 100 / 0 | 86 / 0 |
| Gemma 4 E2B | 0 / 100 | 0 / 100 | 0 / 100 |
| Gemma 4 E2B, second parser | 66 / 22 | 32 / 68 | 58 / 34 |
| Gemma 4 E4B | 89 / 0 | 100 / 0 | 85 / 0 |
| Gemma 4 12B | 95 / 0 | 100 / 0 | 87 / 0 |

The predeclared advantage of at least five points over both alternatives held on three of four models. **Withhold the cross-model recommendation.** If the service can apply the approval rule directly, use an exact table. It solves these tasks. To study reading, next freeze the parser using separate development replies, cross the decoder with the display format and include tasks where the approval has to be inferred.

### Which decisions survive?

* **E1 and E5, changed.** The paired result shows some sensitivity to approval under direct answers. Withdraw the inference that zero successes under the letter test implied inability to track the update. The original 451/1,000 ledger remains a forced-choice observation. The value panels cover a subset of its perturbations. The Git questions used binary path decisions and retain that scope. [Independent tree checks](#history) test the state directly.
* **E2 and E4, changed.** The Qwen advantage for the hybrid reversed. Approved records went from 34/88 known and 10/12 unknown to 88/88 and 12/12. This removes the case for blaming retrieval or reading alone. Keep the decision against hybrid adoption. Neither its full cost gate nor the old binary write classifier was retested under a new contract.
* **E3, changed.** At 1,024 prefix tokens the apparent lead for pinning shrank from eight slots to one. See the table below. The ordinary cache and each transformed cache start from one shared prefill per history. A compact cache can lose points through unreadable generation. Keep memory allocation separate from accuracy and wall time. Withdraw any general ranking at longer prefixes. External reconstruction uses a different input and is outside this cache-only comparison.
* **E6, changed.** The original eleven second reads reduced the letter score from 39 to 37. Reuse those eleven decisions with value replies and the score rises from 63 to 69, fixing 14 and losing eight. Asking for full history directly gets 73. Generated token totals are 657 for lexical alone, 966 with the eleven retries and 688 for full alone. Always running both costs 1,345. These counts omit the prompt. The old trigger requires menu logits. Withdraw any speed or deployable routing inference for the new interface.
* **E7, changed.** With a recoded vocabulary, no help, transcript, retrieved examples, procedure and shuffled layout scored 27, 30, 31, 29 and 24 by letter. By value they scored 49, 57, 50, 51 and 32 with 8, 0, 4, 0 and 4 unreadable. The transcript now leads among prompts. Executing the learned rule still solves 100. Keep the executable baseline.
* **E8, confirmed at decision level.** The hybrid still fails its adoption test. Withdraw transfer of the old escalation estimates to free generation. On the shared panel the largest model already got 79/80 from the full history.

The [strict rows](value.csv) and [sensitivity rows](labels.csv) include known answers, unknowns, stale matches, gains and losses. A gain or loss compares the same slot. Related variants and four answers from one response are dependent. No significance test treats them as independent trials.

### What did the smaller cache preserve?

On twenty Qwen histories, with four questions each, these are [the six matched cache arms](cache.jsonl.gz). Memory counts allocated cache bytes just before asking the question, expressed in MiB. The comparison changes generation and prompt wording between formats. Keep timing specific to the original letter test.

| Cache | MiB | Letter correct | Value correct | Unreadable by value |
|---|---:|---:|---:|---:|
| Ordinary | 144 | 32 | 56 | 1 |
| Eight bit | 76.5 | 19 | 57 | 0 |
| Four bit | 40.5 | 22 | 7 | 64 |
| Rolling | 72 | 14 | 0 | 80 |
| Pinned | 72 | 40 | 57 | 0 |
| Mixed | 66.375 | 30 | 58 | 0 |

**Exercise.** Eight-bit and pinned each gained one point over ordinary. Would you treat them as interchangeable? Count the paired changes against the ordinary answer.

**Answer.** Eight-bit retained all 56 correct and recovered one. Pinning retained 53, lost three and recovered four. The two totals imply different risks when an existing success must survive. The mixed cache lost one and recovered three. Twenty related histories give no guarantee on new work.

### Can a router still help?

On the 12B transformed panel, choose the approved view when at least one queried key has conflicting approved values. All 25 logs trigger this Octopus-inspired rule. It scores 100 but exercises only one branch. A Regret Engine variant starts with the full log and reuses the best route so far within each domain, with feedback on **all** prior routes. It gets 97. Both parsers agree. The best fixed answer source and hindsight selection each score 100. There is no remaining accuracy gain here. [Inspect every choice](routes.csv) before proposing another selector. These small operationalizations test specific decisions, leaving the larger architectures open.

### One tool call you can inspect

In a [single Qwen trace](agent.json) the model asked to read the schedule, then returned the approved room. The gateway delivered it once. Change the trace to read only the draft while keeping the same correct final string. Should it pass? No. An approved source is part of the contract. [The controls](test_followups.py) remove the source check, scope check, revision check and duplicate protection one at a time. The gateway is an in-memory illustration. Its retry test retains the seen set and cannot establish recovery from losing that set.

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

## Which turn is current?

The weekly change request asks about the new rule. Yesterday’s conversation uses almost exactly the same words. Would you search every turn or restrict the search to the newer conversation first?

In the [LongMemEval oracle split](https://huggingface.co/datasets/xiaowu0162/longmemeval/tree/2ec2a557f339b6c0369619b1ed5793734cc87533), all 78 knowledge-update items supply two dated sessions. On the 72 with evidence marked in the newer session, taking the last user turn found zero marked turns. Plain BM25 over both sessions found 23 at rank one. Restrict the same scores to the newer session and the count rises to 50. The newer session was supplied. Some questions require both facts. These are [turn retrieval counts](update_search.csv), with no official answer score or claim of finding the correct session in a full archive.

Could a small extra check prevent unsupported offers? On six questions without a marked recent turn, BM25 always offered something. Requiring positive lexical overlap still made six offers. That veto failed its target. A shared word provides weak grounds for saying a passage supports an answer. This tests one prospective condition inspired by QCSA. It leaves the broader design open.

For the exact diagnostic, provide the pinned 15,388,478-byte `longmemeval_oracle` file to `python3 -BS update_search.py FILE | diff - update_search.csv`. The script checks the file hash. The [dataset card](https://huggingface.co/datasets/xiaowu0162/longmemeval) lists MIT terms. Retrieve it separately from the authors. Only the local method and aggregate counts are included here.

## Where else could the interface matter?

[Decision studies](../decision_studies/README.md) E1 measures selections from expressions and bounded reviews. E2 needs two binding digits and an action letter. Its action-only recount gives 101 versus 92, yet can accept a wrong binding. E3 randomizes plan letters identically across arms and constrains the output. Retain these as comparisons of those interfaces. Withdraw any inference to free-form plan creation or open-ended transfer. In a follow-up, ask for an expression, the actual operation and sink, or a plain plan description. Check behavior against the same hidden grading key. The [four-item scoring exercise](../decision_lab/reader_lab.py) tests the parser with invented replies. It supplies no model evidence.

## Discovery

A separate AI reader wrote [forty questions and named destinations](questions.tsv). SHA-256 of the sealed panel was `d7976eaf4b8f08ed904b7cd45ebd5462381e273e2b79b4330ac36e1b07d51ae0`. Ranking froze at `1a3aff16e` before opening. On the three published search files of the preceding edition, 19 first, 33 top ten and zero empty. [Every rank and first result](discovery.tsv) includes the seven misses. A single preselected destination can exclude useful alternatives. No blind retest claim follows from later replays. Use `node atlas/tests/blind_search.cjs SITE/explore experiments/december_review/questions.tsv` to check the current index. This tests ranking, separately from exact address resolution.

## Replay

From this directory, Python 3.12. Training uses PyTorch 2.8 and NumPy. The small learning examples and model weights are generated in memory. Record counts in the tables are observations on these inputs.

```sh
python3 retrain.py > /tmp/retrain.jsonl
python3 writers.py | diff - writers.csv
python3 -BS recount.py | diff - value.csv
python3 -BS recount.py --labelled | diff - labels.csv
python3 -BS route_test.py | diff - routes.csv
python3 -BS test_followups.py
python3 heads.py | diff - heads.csv
python3 rotary.py | diff - rotary.csv
python3 audits.py | diff - audits.csv
python3 replay.py | diff - history.csv
python3 replay.py --git | diff - history.csv
python3 learning.py | diff - learning.csv
python3 systems.py | diff - systems.csv
```

The four model archives are compressed JSON lines. The first row records the checkpoint revision, model file manifest digest, runner digest and packages. See [offline setup and pins](../memory_fieldwork/README.md). With those cached checkpoints available, run `python3 values.py q4`, then repeat with `e2`, `e4` and `g12` one at a time. Finish with `python3 follow.py`. Use an empty build/dec24-work directory for new outputs. Pass that directory to recount.py to compare fresh output. Hardware and batching may change replies. Never execute model text.

The Git check requires a full checkout. `replay.py --freeze` rebuilds cases and `replay.py --git --truth` emits child labels. Hardware and numerical libraries can change optimization paths. The [training rows](retrain.jsonl) encode direct successes as hexadecimal bitsets. Count with `int(mask,16).bit_count()`.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
