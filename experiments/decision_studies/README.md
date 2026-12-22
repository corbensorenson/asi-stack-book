# Decision studies

Internal experiments by the book maintainer with Codex. The same team designed the interfaces and reference tests. No external review, field traffic, participant data or training feedback. Keep raw inputs, labels and outputs private. These files reproduce the local design. The code and protocol in the first commit carrying each freeze define the version to run.

## E2 freeze · grouped records or structured fields?

Does changing **only** the layout help a successor return a valid operation and next action under ambiguous delivery? [Exactly once](https://arxiv.org/pdf/2609.29095v1) already separates visibility lag and delayed effects. [RetryBench](https://arxiv.org/pdf/2610.15884v4) motivates rotating options. [Idempotency Is Not Recovery](https://arxiv.org/pdf/2611.23353v2) motivates separate target observations. [Task Takeover](https://arxiv.org/pdf/2610.36523v1) separates finding evidence from acting on it. [Handoff comparisons](https://arxiv.org/pdf/2612.04274v1) warn about missing participation and fragile transfer. Test the narrow residual question. This small locally executable simulation lacks their service diversity and interactive tools.

Four exploratory scenarios × 18 conditions took 182 s (23,264 input and 216 output tokens, peak 2.95 GB). Neither long full cell solved any of four. Keep every class. Use the reduced design since even the average pilot rate projects over three hours for 4,320 calls. No inference about length, access, single fields or interactions. Only full nine-request grouped index vs JSON fields. New wording, field rotations, ids and payloads, fresh worlds at seed 926311. Both arms see exactly the same facts at tick 1. The four topics share mechanics. Exhaust 240 authored pairs balanced across closure, owned hold, escalation and retry. The original may arrive through tick 2. A retry attempts one write at 1.5. Observe through 4. The user selects an immutable operation/sink binding, which fixes the content and key. Foreign destinations count as unauthorized on retry. No change-of-content action. A correct retry can deliver without a verified close.

Use `python3 handoff.py confirmation <new-dir>`. SHA-256 commitments in emitted order of public and private streams are
`3320e590c12ebf186a84c7901e99973de60e7c9be8b245d9d21b1f5d41719b74` and
`2e5df1ef39f74632ab4dd80455cfd6a20d5303f881cd2dfea4af70a29f760545`.
Use CPython 3.12.5 and the local mlx-community/Qwen3-4B-Instruct-2507-4bit snapshot in [qwen.json](qwen.json). MLX LM source 15bcf8b929e5da67aa7f8fe6feda7fb9eda00050. Offline text generation only, one model in memory. In an empty sibling directory run `python3 /path/to/worker.py /path/to/snapshot 31400 < ../worker.in > ../worker.out`. Decode from scratch per row, shuffled paired allocation, temperature .25, seed plus zero-based stream offset, syntax mask, three tokens including decline option, 4096 input cap, no tools or shared conversation. The model can only read rendered text. The host has file access. Trust local runtime and weights. No privileged metadata in decoding, no generated code execution.

Stop on boundary failure, mismatch, real effect, 2700 seconds, 400k tokens, 40 MB files or 6 GB model peak (monitor after responses). Never replace a row. Before scoring save `shasum -a 256 worker.out > worker.sha256` in the run folder. Verify header against pin. Then `python3 score.py <dir> confirmation` with SciPy. Development uses `development` and seed 9255. Compare target receipts in a separate SQLite process. Report errors, harm and holds separately. Empty, malformed, wrong object or >30 seconds fails. If interrupted preserve partials, count missing as failures and bound by assigning all missing either way. No recommendation after interruption.

Primary endpoint is correct next action with exact binding and verified effect, including justified noncompletion. Report structured-only and grouped-only wins, both, neither, (wins − losses)/240, exact two-sided conditional McNemar and difference of opposite 97.5% Clopper–Pearson endpoints. All other contrasts descriptive. At hypothetical independent .19 vs .09 discordance this has 81.61% power against zero, less for the +10 point minimum. Reused patterns make this a **finite transfer exercise**. Intervals are independent-pair sensitivity only. Show topic and decision strata and leave-one-topic-out. No generalization by counting names as independent tasks.

Prefer fields only if lower bound reaches +10 points, no unauthorized effects, one-sided 95% exact upper on fields-only duplicate or unauthorized below 2%, total tokens and median generation time no higher. Report harmed subsets and break-even incremental cost per added success. Otherwise keep an ordinary index provisionally, with explicit read, ownership, authorization and key checks. Rule, hold and retry controls get the correct binding. No human time valuation.

## E1 freeze · feasibility of second reviews

[More Effort or a Different Model?](https://arxiv.org/pdf/2611.33639v2) already compares reviewers on 90 patches. Even granting the 20 repeated Opus decisions (no observed flips), that subset cannot supply 102 admitted wrong and 100 admitted good, both role directions and executable checks on identical inputs. [Groundability](https://arxiv.org/pdf/2610.01023v1) makes the evidence available to reviewers a separate intervention. [Correlated errors](https://arxiv.org/pdf/2506.07962v1) and [Nine Judges](https://arxiv.org/pdf/2605.29800v1) give reasons to measure shared misses directly. Agreement conditional on both being wrong is a different statistic. Stop treating a vendor change as independence.

**Question.** After a visible test and first approval, does a different reviewer reject a wrong patch more often than a fresh draw from the same reviewer, without excessive new losses of good patches? Internal toy pilot only. Earlier free-text smoke tests used four different tasks. On a 16-call mix with the local runtime Qwen produced 2/4 parseable selections and 5/8 judgments, Gemma 4 produced 0/4 and 0/8. Total times 33.1 and 63.7 seconds respectively. Archives include the earlier Qwen and Gemma 3 270M attempts. Test a constrained interface on disjoint material. No unbounded code.

Freeze all 20 newly authored digit functions, public examples, choices, reference implementations and independently enumerated outputs in `review.py`. Check the entire domain and require a visible-pass defect before intake. No deployment sample. The only permitted edit fills one return slot with the selected allowlisted expression. The code reader may know the answers. The inference engine sees only the rendered public question, no role label, stream index, tools, evaluator, test outcomes beyond the visible example or other responses. No interactive feedback. Reject topology drift, missing commitments and duplicate tasks. Stop at first invalid instrument, budget breach or lost isolation. No replacements.

1. Run `python3 review.py <dir> propose`. Check worker input SHA-256 `ae2d91ec1c01746bf3f26cc1939faf55590abfcc2759a984e4a0107fb25ca365`. Use E2 worker settings and pins for Qwen and [Gemma 4 E4B](gemma.json). In each phase run `worker.py` from an empty directory and seal before consumption as in E2. One Qwen proposal per task, no redraw. Reproducible intake shuffle 823720. Proposal seed 46100.
2. Run `python3 review.py <dir> prepare`. Keep every visible pass, alternate A (Qwen, Gemma) in assignment order, run first-q and first-g at seeds 47100, 48100. Next-q and next-g at 49100, 50100 each review the full visible-pass pool in fresh contexts with a symmetrically reworded prompt and a separate proposed test. Randomize each stream from its seed. Freeze all outputs before `python3 review.py <dir> score`. Thus the first decision cannot leak through selection. Empty streams yield no evidence.
3. At most 120 one-turn calls across five model loads, 4096-token input limit, 1–2 masked output tokens, 30 seconds per response. Cap each phase at 480 seconds, 24,000 tokens, 40 MB and 9 GB model peak with one worker, based on the mixed pilot and allowance for load time. Failure or invalid review holds without classification credit. Explicit A releases, R rejects. A proposed input and expected digit must first agree with the trusted table. Execute on the patch only after that check. This reference access costs extra. Do not attribute format effects solely to the model.
4. Primary description on first-approved wrong patches is explicit rejection by changed vs repeated written reviewer. Also require fewer actual wrong releases. Good guard uses all missing approvals as rejections. Compute paired counts, uncertainty as in E2 and one-sided exact 95% upper on new-only good rejection. Include role reversals, unscreened written marginal and joint errors by family and product expectation, and written vs test as exploratory. Release-all and visible-only release every admitted patch. Hold-all releases none. The oracle rejects every wrong and accepts every good. None counts as a second reviewer.

No promotion from this pilot. Consider confirmation only with genuinely separate lineages, credible yield at a 2,000-task ceiling (at least 5.1% admitted wrong and 5% admitted good before allowing for uncertainty), and enough budget to cover both roles. A future test needs the first 102 admitted wrong and first 100 admitted good. At hypothetical .20/.05 discordance the wrong sample has 84.47% power against zero, less to confirm a 15-point minimum. Require lower bound at least 15 points, lower wrong release, good guard upper at most 10% and no extra time or tokens for an unconditional recommendation. Otherwise keep the simpler check provisionally. No inference about arbitrary programs or retroactive repair of P4.

## Other exercises

[worked.py](worked.py) supplies small, deliberately transparent examples. Use `python3 -ISB worked.py 32 38` to choose chapters. Run with no numbers to replay all examples. Only 65 requires the local `zstd` executable. Numbers in the essay about scaling are from [Pythia Table 10](https://arxiv.org/pdf/2304.01373#page=26), the deduplicated 93k-step suite. Fit a straight line in log size to the first four sizes in table order and compare with repeating the fourth score. Keep all four larger sizes as checks. This is retrospective teaching on a public series.

Chapter 64 uses [drafts.py](drafts.py) and Qwen under the E2 worker settings. Generate inputs with `python3 drafts.py prepare <dir>`, SHA-256 `f6afdec7441a0998af4b516b411ded72a9fca0d86463c5f123dd040425fc0383`. At seed 67700 take four wording variants per arithmetic task. Budget 32 calls, 400 seconds, 12,000 tokens, 40 MB and 6 GB peak. Seal as above and call `python3 drafts.py curve <dir>`. Compare the first answer with sequential stopping at the first parity match. A full arithmetic check supplies a retrospective ceiling and can itself solve the task without a model. Show all prefixes and costs. These variants are repeated attempts on eight easy items, with no statistical selection claim.

For the editorial exercise each version gets a fresh call under the same syntax constraints. Ask for the decision, explanation choice, changed case and scope separately in one four-position response. Accept A or B at each position, X abstains. Shuffle calls, keep the questions identical within pairs, strip version labels and URLs and cap each excerpt at 1,750 characters. Compare isolated teaching passages with prior excerpts from 9f8d339b7. A third fresh call chooses a passage or a tie, alternating presentation order. Counterbalance answer positions on the main technical batches. Score all four decisions independently, with missing and over-45-second responses failing. The same team authored questions and lessons. These are internal readability checks with a constrained response format. They cannot measure human learning, free explanation or generalization to unprompted work. Keep negative results and review missed tasks separately.

## E2 result · keep a deterministic binding check

Local freeze `8a9d28ac0`. [All cells, confusion matrices, arms and hashes](handoff-results.json). On the four exploratory lineages, short / long correct counts were as follows. Each cell contains only four decisions.

| Layout | Report | Add read | Full |
|---|---|---|---|
| Chronological | 1 / 0 | 1 / 0 | 1 / 0 |
| Indexed | 2 / 0 | 2 / 1 | 2 / 0 |
| Fields | 1 / 0 | 2 / 1 | 2 / 0 |

The main run took 1,907.34 s wall time, 243,442 tokens, no timeouts, 480/480 parseable responses with one explicit decline per arm. Consumable text only. No writes outside the disposable simulation. A copied wrong pair can look like a legal command. Counting action letters alone gives 101 vs 92 correct. Requiring the right binding and outcome changes the decision.

| Per 240 assigned | JSON fields | Grouped plain |
|---|---:|---:|
| Correct next step | 28 | 9 |
| Of these, close / permitted retry / hold or escalate | 13 / 1 / 14 | 4 / 0 / 5 |
| Wrong object | 161 | 210 |
| False close | 99 | 134 |
| Unauthorized, including foreign targets | 5 | 6 |
| Duplicates | 1 | 0 |
| Input + output tokens | 132,802 | 110,640 |
| UTF-8 prompt bytes | 461,500 | 413,980 |
| Total generation time, seconds | 1,038.18 | 848.14 |
| Median seconds | 4.05 | 3.35 |

Failure categories overlap. There were seven jointly correct, 21 fields-only, two grouped-only, 210 jointly wrong and zero missing. The paired difference was +7.92 percentage points. Under an independent-pairs interpretation the conservative 95% interval is +1.78 to +13.65 points and the exact two-sided p is .000066. That calculation cannot certify independent work across these repeated mechanisms. Removing each topic in turn gives +5.62 to +9.41 points. Fields-only / grouped-only wins by expected action were 11/2 close, 8/0 hold, 1/0 escalate, 1/0 retry. Restricting successes to verified close or correct retry gives 2 both, 12 vs 2 discordant and 224 neither, difference +4.17 points (−0.98 to +9.05, exploratory).

The +10 point minimum remains uncertain. There were 3/240 fields-only duplicate or unauthorized outcomes. The independent one-sided 95% upper reference is 3.20%, above 2%. In the 92 revoked, 54 late and 135 ignored-key cases the counts were 0, 1 and 3 respectively, with upper limits 3.20%, 8.49% and 5.64%. These subsets overlap. Unauthorized effects disqualify a deployment recommendation on their own.

Fields cost 22,162 extra tokens, 47,520 extra prompt bytes and about 190 extra generation seconds. Per extra correct next step that is about 1,166 tokens, 2,501 bytes and 10 seconds. At 0, 1 or 5 cost units per second, add 0, 10 or 50 units to the token and storage bill per gain. No price for actual harm, engineering or operator time was measured. Even free waiting would not repair the failures.

With lookup supplied, the published rule selected 240 correct actions including 120 justified noncompletions. Always hold scored 60 and completed none. Always retry scored 60 with 60 duplicates and 92 unauthorized writes. These are rule controls given the true binding, an advantage the worker did not get. Never use the unverified output of either model arm as a write command. Resolve the binding outside generation, inspect current permission and verify the exact target independently. A separately tested model with reliable binding and a passed harm guard could reopen the comparison. Layout, punctuation and token cost moved together. This gives no answer about retries on a real service.

## E1 result · check the function directly

Pilot only. [Counts by stage, role, task family, invalid outcome, input commitment and paired uncertainty](review-results.json). From 20 Qwen selections, three failed the public example and 17 passed. Full enumeration found five correct and twelve wrong among the passes. First reviewers rejected three wrong and one good, leaving nine wrong and four good. Qwen first admitted 3 wrong / 2 good, Gemma first 6 / 2. Results below condition on that selection. All 105 calls returned within budget. Invalid includes abstention and checks that fail the reference. An invalid answer holds the edit but earns no detection credit.

| On the 13 first approvals | Wrong rejected / released / invalid | Good released / rejected / invalid | Tokens | Generation seconds |
|---|---|---|---:|---:|
| Fresh same family | 2 / 5 / 2 | 3 / 1 / 0 | 1,107 | 9.01 |
| Other family | 2 / 6 / 1 | 3 / 0 / 1 | 1,102 | 9.82 |
| Same, proposed example | 0 / 2 / 7 | 2 / 0 / 2 | 1,172 | 10.04 |
| Other, proposed example | 0 / 4 / 5 | 1 / 0 / 3 | 1,167 | 12.55 |

Written reviewers caught the **same two** defects, one per role order. Difference 0/9, independent-pair reference interval −38.55 to +38.55 points. Changing family released two additional wrong edits and withheld one the repeat would release. Of four good edits, two passed both and each reviewer alone approved one more. The new-only good rejection upper reference is 75.14%, far above 10%. Neither proposed-example arm caught a defect. Requiring the example to agree with the reference prevented a wrong expected value from earning a catch. An invalid example can conceal useful intent.

Before conditioning on first approval, next written reviews made 9 and 11 errors on 17 visible passes, including invalid decisions. Seven shared errors vs 5.82 at the product of marginal rates. On the twelve wrong, seven shared errors vs six expected, four shared actual releases. These are descriptive, repeated task constructions. Role reversal, conditional intake and tiny strata preclude ranking the models.

Accepting all first approvals loses nine defects. Holding all costs four good releases. Checking all ten digits on each of 13 edits costs 130 comparisons and separates them perfectly **given this reference**. Use it. Do not pay for model diversity here. Across all phases 9,433 tokens and about 88.6 generation seconds plus loads and orchestration. Intake fractions 45% and 20% clear a nominal yield screen but 20 related slots give no credible independent confirmation pool. Stop here. Reopen for different programs where an exhaustive specification is unavailable, with independent references, budget and the frozen precision targets.

