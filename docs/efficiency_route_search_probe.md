# How much can a cheaper route omit?

A proposed summary costs 14 units of model work in the second synthetic
example. A checked edit costs 31. The first loses information the task
requires. Even if it passed that check for free, it would still cost
74 units overall against 58. Repair accounts for 46 of the 74.

## Reproduce the selection

From the repository root, with Python and the [pinned Lean toolchain](../lean/lean-toolchain)
available, run the following commands.

```sh
python3 scripts/validate_efficiency_route_search_probe.py
python3 -m unittest discover -s tests -p test_research_denominators.py -k EfficiencySelection -v
```

The first command reads the original traces and runs Lean with a 90-second
timeout. It fails if Lean is unavailable. Add `--write-result` to write
`build/efficiency-route-search-current.json`. The default leaves no result
file. The five tests check the table, reprice review, restore missing
fallbacks in memory, check input types and simulate a selector disagreement.

| Original input | Listed rows | Selected route | Modeled cost |
|---|---:|---|---:|
| Public crosswalk update | 5 | Bounded transformation plus verifier | 48 |
| Shorter summary preserving citations | 3 | Scoped summary with citation check | 58 |
| Six invalid traces | 7 | Reject each trace for its intended defect | — |

The [July 2 result](../experiments/efficiency_route_search/results/2026-07-02-local.json)
reports 14 candidate rows. The code at the time used a constant. On
December 12 we counted 5 + 3 + 2 + 1 + 1 + 1 + 1 + 1 = **15**. Eight
belong to valid traces. Rows can reuse a route and represent neither
independent trials nor distinct designs. The old agreement count also
came from counting valid traces. Preserve that file as history. Use the
new replay for the comparison.

## What crosses the proof boundary?

The [Python validator](../scripts/validate_efficiency_route_search_probe.py)
passes the ordered list to [Lean](../lean/AsiStackProofs/Efficiency.lean).
A one-based position identifies each route. Zero indicates no selection.
Each candidate carries natural numbers for model, context, verification,
repair, human review, regression and rollback costs. Python checks the
declared total. Lean sums the seven entries. Eligibility requires permission,
quality and utility. An open obligation requires a recorded residual.

For each list the implementations must select the same position and
total. The 42 lists comprise the eight original inputs, 32 singletons
covering all five Boolean fields, an empty list and an equal-cost pair.
A tie selects the last eligible minimum in this implementation. The
minimum theorem permits either. On an invalid input a selector may
return a route even though the surrounding record fails. The negative
checks separately require rejection for a cheaper eligible alternative,
incomplete accounting, an erased residual, lost utility, missing permission
or missing controls.

The minimum theorem applies only to the list supplied. Omit a cheaper
eligible option from both inputs and both selectors can agree on the
wrong practical choice. The comparison trusts the translation, Lean
toolchain and authored inputs. It measures no workload, estimates no
real cost and gives no assurance that a summary preserves meaning.
The [efficiency hypothesis](../chapters/the-efficient-asi-hypothesis.qmd#summary)
remains an argument.
