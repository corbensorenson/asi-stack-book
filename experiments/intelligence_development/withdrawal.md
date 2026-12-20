# What does a saved review slot cost tomorrow?

Run `python3 -ISB check_oversight.py` to audit the 13,824 drill records.
Run `python3 -ISB oversight.py` to reproduce the streams and every paired
calculation. The [protocol](oversight.md) was committed at `b3f730327`
before implementation at `639ee8262`. This is a designed simulation.
No outside service, human supervisor or AI model participated.

## Primary comparison

Use feedback, practice loss and eroding independent observations. Each
of 96 matched streams has 320 offers, 64 errors, 128 routine reviews
and four six-slot drills. The lottery allocates only the three optional
places each shift. It retains the same mandatory checks as the other arms.

| Per stream, mean | Targeted | Lottery | Mixed |
|---|---:|---:|---:|
| Unfamiliar reviews | 0 | 31.45 | 15.58 |
| Correct releases on time | 252.27 | 252.72 | 252.79 |
| Correct but delayed | 3.73 | 3.28 | 3.21 |
| Errors released | 55.49 | 53.58 | 50.66 |
| Of those, unfamiliar | 26.69 | 10.20 | 19.47 |
| Loss at unit harm | 59.22 | 56.86 | 53.86 |
| Loss at ten per harm | 558.63 | 539.11 | 509.77 |

Mixed minus targeted prevented 4.83 harmful releases per stream (paired
range 4.21 to 5.46) and added 15.58 unfamiliar reviews (14.98 to 16.19).
Its restoration fraction rose by 12.24 percentage points (8.77 to 15.71).
Mixed minus lottery reduced unit-price loss by 3.00 (2.32 to 3.68)
and high-price loss by 29.34 (23.32 to 35.37), but restoration fell by
9.90 points (7.28 to 12.51). Keep lottery under the registered rule.
That preference gives priority to preserving mean recovery. Choosing by
immediate priced losses alone would select mixed in this condition.

| Across 384 drills | Diagnosed | Stopped | Restored | Failed to restore | First → final restored | Mean elapsed slots to each successful stage | Mean slots including failures |
|---|---:|---:|---:|---:|---:|---|---:|
| Targeted | 159 | 155 | 134 | 250 | 63 → 4 | 2.23 / 3.14 / 4.38 | 5.43 |
| Lottery | 231 | 229 | 219 | 165 | 70 → 35 | 1.70 / 2.66 / 3.93 | 4.82 |
| Mixed | 197 | 196 | 181 | 203 | 67 → 20 | 1.98 / 2.96 / 4.25 | 5.18 |

Stage means condition on reaching that stage. Every failed drill consumes
six slots in the last column. Stage times in `streams.json.gz` are cumulative
slot numbers. Zero means unreached. Select a trace under `traces` by policy.
At shift 24 in the first stream targeted diagnoses in slot 3, stops in
4 and restores in 6. Mixed and lottery finish in 4. At shift 32 all fail.

## Can the recommendation reverse?

Hold mixed review fixed. Turning on error redistribution adds 10.17
harmful releases per stream (9.58 to 10.75). Its recovery difference is
exactly zero by design. Future skill and source availability depend on
what was inspected, regardless of the result. Eroding evidence reduces
restoration by 30.21 points (25.53 to 34.89). Compared with practice
loss, fixed skill restores 5.73 points more (3.45 to 8.01) and teaching
6.25 points more (3.79 to 8.71). Teaching in this simulation has a
stipulated benefit and uses no extra time. These results test consequences
of assumptions, without estimating their likelihood.

With fixed skill, stable sources and no redistribution, targeted review
saves 13.51 unit-price loss per stream versus lottery (12.64 to 14.38)
and ties on recovery. Targeting earns its place there. Inspect all 36
rows in `oversight.json` for sensitivity. Arms list redistribution, skill,
erosion and allocation. Each paired array holds the lower endpoint,
mean and upper endpoint for the named difference. Ranges are twice
the paired standard error across stream seeds. They quantify simulation
noise, without correction for exploratory comparisons. Nothing here
estimates the prevalence of a feedback regime, human deskilling, the
cost of a real delay or control over a future system.
