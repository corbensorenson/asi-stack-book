# Where would another experiment change a decision?

Start by [replaying a failure](../experiments/december_review/README.md). Pick a problem on which the simpler program sometimes fails. Write down how much improvement would justify the extra work. Each row isolates one prediction. The named papers contain broader designs. A small test of one prediction cannot validate a whole architecture.

| Idea and prediction | Rival | Cheapest test | Stop when | Next build if it works |
|---|---|---|---|---|
| A confident erase can resist interference over long histories | Tuned constant delta | [Change the length](../experiments/december_review/writers.csv) | Less than five points at two lengths or a loss above five at the third | Remove guaranteed initialization and test new keys |
| MultiCoil frequencies improve periodic extrapolation | Ordinary RoPE and voting by phase | [Double and quadruple the horizon](../experiments/december_review/rotary.csv) | The vote wins on the intended signal | Learn the period on a different series |
| A CoilRA update can learn a shifted period within an adapter budget | Ordinary adapter with the same trainable count | Freeze a shared backbone and change the period | No fresh gain after counting adapter selection | Test transfer across periods |
| Winding tags can suppress wrong reads after wraparound | Recent entries with the same logical bytes | [Change stride](../experiments/december_review/scenarios.csv) | Refusals replace errors while recent entries still answer everything | Test nonuniform access with age overflow |
| Random audits can change an action in an ignored group | Extra passive records at equal cost | [Vary coverage](../experiments/december_review/audits.csv) | The passive policy matches decision error | Close the feedback loop over several rounds |
| A QCSA-style veto can suppress unsupported retrieval | Scoped BM25 | [Measure missing evidence](../experiments/december_review/update_search.csv) | No reduction in offers without a marked turn | Test source authority and expiry independently |
| Structured handoffs reduce binding errors | Plain text plus deterministic checking | [E2](../experiments/decision_studies/README.md) with a new development panel | Both arms remain near floor | Resume KERC variants only after a seeded binding error is detectable |
| RankFold or NeuralFold reduce storage at equal task quality | zstd on identical bytes, then 4-bit and 8-bit weights for lossy storage | Restore one public tensor, time decoding and run fixed inputs | Metadata or decoding erases the saving or quality falls | Compare cold start and peak memory on a complete layer |
| Octopus can choose a better context on conflict | Best fixed context | [Choose one saved response](../experiments/december_review/routes.csv) | No headroom or a single branch fires | Collect cases where different routes win |
| Regret Engine can exploit domain history | Fixed context and the last winner | Use only earlier families in that domain | No headroom or fewer than five extra hits | Remove feedback on unchosen routes |
| TreeLLM can preserve rare alternatives | Flat sampling with an equal token cap | Hide a low-frequency correct branch in small executable puzzles | Verified candidate coverage ties or falls | Test a blind selector on new puzzles |
| BugBrain can localize a change using a fault trace | First failing test plus text retrieval | Mask patch locations on historical regressions | No more accepted repairs under the same test budget | Run a held-out maintenance task |
| BeastBrain can switch specialists after an environment change | One fixed specialist and a two-rule switch | Reverse two cue meanings midway through a simulated stream | Recovery takes as many errors as the rule switch | Test unseen switch times and charge detection cost |

## What to try first

Test the erase rule without the guarantee that every key is written once before an update. The advantage at 384 events cleared the chosen margin by only about half a percentage point. For oversight, vary the price of one audit. A tenfold increase in passive traffic can answer a question that it reaches occasionally. It cannot teach you about a group it never reaches.

The two routing pilots reused the same three saved responses per problem. That made it cheap to test a conflict rule and a history rule against the same rival. Both hit the same obstacle. The best fixed source solved every transformed slot on that checkpoint. For the stride-four memory fixture, eight two-byte registers gave six wrong reads with residue addressing. Checking the tag replaced the six errors with refusals. Keeping the latest eight entries returned all eight correctly. Stop both lines on these tasks until a realistic constraint changes the choice.

## Start a test

From the repository root run the following command with a new name.

```sh
python3 scripts/study_start.py erase_shift --question "Can a cautious erase survive a missing first write?" --rival "tuned constant delta"
```

Run the generated two-item control, then replace its data, rule and scorer. Freeze the seven answers before collection. Register the comparison in the study's summary file. Use the [follow-up fields](../experiments/december_review/summary.json), including an immutable data path and commit. Run `python3 scripts/compare_studies.py` and review the differences before rebuilding the public products. A record check alone cannot establish a behavioral effect.
