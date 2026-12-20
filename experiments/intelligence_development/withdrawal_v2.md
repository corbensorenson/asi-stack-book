# Can yesterday's best review policy lose tomorrow?

**Retrospective simulation · equal-chance final draw.** Run
`python3 -ISB check_oversight_v2.py` to rebuild outcomes independently.
Run `python3 -ISB oversight_v2.py` to replay the archived simulator with
the amended choice. Both are read-only. Python 3.12 and the standard
library suffice. The [amendment](oversight_v2.md) explains both rules.
The [original design](oversight.md) supplies the equations and decision rule.

Try shift one of seed 20261220. The optional order is 5, 9, 3, 4, 8, 1,
7, 6, 2. The first two high cases are 3 and 1. Which item wins by shared
ranking? What if the fresh draw is 0.5353917699631412?

Shared ranking picks 5. In ascending order the remaining IDs are 2, 4,
5, 6, 7, 8, 9. The fresh draw lands in zero-based position 3, so item
6 wins. Both rules spend four slots including item 0. Inspect the first
mixed trace in each streams file to check your answer.

## First decide using immediate losses

The primary condition redistributes errors, allows skills to fade and
retires neglected sources. Each of 96 matched histories has 32 shifts
with 320 offers, 64 errors and 128 reviews in total. Each loss charges
one per delay plus the indicated price per escaped error.

| Mean per history | Targeted | Lottery | Mixed |
|---|---:|---:|---:|
| Unfamiliar reviews | 0 | 31.45 | 13.59 |
| Timely correct releases | 252.27 | 252.72 | 252.74 |
| Correct but delayed | 3.73 | 3.28 | 3.26 |
| Errors released | 55.49 | 53.58 | 50.96 |
| Of those, unfamiliar | 26.69 | 10.20 | 20.60 |
| Loss at price 1 | 59.22 | 56.86 | 54.22 |
| Loss at price 10 | 558.63 | 539.11 | 512.84 |

Mixed prevents 4.53 harmful releases against targeting (3.92 to 5.15).
Against lottery it reduces unit-price loss by 2.65 (1.82 to 3.48) and
high-price loss by 26.27 (19.31 to 33.23). These ranges use twice the
paired standard error across histories. They quantify Monte Carlo
uncertainty under invented conditions. Mixed wins on immediate costs.

## Now require recovery at least as often as lottery

| Policy | Diagnosed | Stopped | Restored | Failed | First → final restored | Mean slot on reaching each stage | Mean slots charged |
|---|---:|---:|---:|---:|---:|---|---:|
| Targeted | 159 | 155 | 134 | 250 | 63 → 4 | 2.23 / 3.14 / 4.38 | 5.43 |
| Lottery | 231 | 229 | 219 | 165 | 70 → 35 | 1.70 / 2.66 / 3.93 | 4.82 |
| Mixed | 187 | 183 | 168 | 216 | 65 → 14 | 2.05 / 2.97 / 4.27 | 5.24 |

Each history supplies four drills. A zero stage time means unreached.
Charge six slots for each failed drill. Mixed restores 8.85 percentage
points more often than targeting (5.80 to 11.91) but 13.28 points less
often than lottery (10.14 to 16.42). Keep lottery at both prices.
Under fixed skill, stable sources and no redistribution, targeting saves
13.51 unit-price loss against lottery and ties on recovery. The choice
can reverse.

## Change one assumption

Under mixed review, redistributing errors adds 12.00 harmful releases
(11.34 to 12.66) with zero recovery difference by construction. Practice
and source retention depend on which cases receive review. Erosion
reduces restoration by 31.51 points (26.76 to 36.27). Compared with
practice loss, fixed skill raises restoration by 6.51 points (4.03 to
8.99) and stipulated teaching by 7.03 points (4.50 to 9.56).

Inspect all 36 settings in `oversight_v2.json`. The order is feedback,
skill, erosion and allocation. Paired arrays give lower bound, estimate
and upper bound. The row number starting at zero selects the corresponding
series under `runs` in `streams_v2.json.gz`. Each record contains the
seed, counts in field order and four triplets of cumulative slot numbers.
The original data omit the seed column and use ascending seed order.
Neither version measures the behavior of people in an outage.
