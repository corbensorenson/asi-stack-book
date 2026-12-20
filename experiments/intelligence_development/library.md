# How many questions are worth asking?

Run `python3 -ISB check_transfer.py` in the extracted directory. This
checks the archive members, repeats the grid and uses set intersection
to score the two decisions. It shares the chosen keys with the experiment.
Use `python3 -ISB transfer.py` to recompute the comparison alone.
The prior learned train and day in the [preceding study](acquisition.md).
Its development log is supplied. The target family, three correspondences,
equality operation and two-desk conjunction are hand-designed.

## Identify a rule or get lucky

Change just the branch. If the verdict stays positive, under the
two-field assumption both other roles are essential. Otherwise the
branch matters and either title or day could complete the key. One
more single-field intervention separates them. This reasoning breaks
if all three fields matter or the records are unreliable.

Each block fixes one role pair, layout and order. Paper design at
`783391cb1`, runner at `0cc059b9a`. Budgets evaluate the first zero,
one, two or three answers. In the active arms the first question tests
the omitted role in the first candidate. Probe the remaining two in
their original order. These permutations include duplicated question
orders after reordering. They are sensitivity cases, not replications.

| Rule and group | Identified after one question | Needed two | Questions to identification | Incorrect approvals after one question |
|---|---:|---:|---:|---:|
| Inherited active, preserved | 36 | 0 | 36 | 0 |
| Ordinary active, preserved | 12 | 24 | 60 | 36 |
| Inherited active, changed | 0 | 72 | 144 | 108 |
| Ordinary active, changed | 24 | 48 | 120 | 72 |

There are 64 joint decisions per block. Each first probe checks three
candidates. A second probe needed for identification checks the surviving
two. Both active designs therefore use 468 checks if they stop on unique
identification (108 × 3 + 72 × 2). Both ask 180 questions in this grid.
With all three probes retained, ignore neither the final answer nor the
extra comparisons. The recorded work at each budget includes them.
A role mapping requires three supplied correspondences. No human cost
for producing these or original training cost is folded into the probe count.

A blind title/day rule gets every decision right in the preserved group
before asking anything. It has identified nothing from target evidence.
The ordinary schema rule and frozen mapped rule coincide. Keeping the
first two positions is correct on two of six layouts per contract. With
one label and changed contracts, preferring the old key on the original
question order loses 72 decisions and wins zero against refitting.
After two labels every eliminating learner identifies the key. Retrieval
alone never answers a new combination in full generality. Even with all
three examples it gets 29 of 64 joint decisions per block from recognized
mismatches, leaving the other 35 open. Its exact mask cache cannot
derive a verdict for an unseen conjunction of changes.

Inspect `transfer.json` by group and method. Each budget entry sums over
the same blocks. Divide single-desk successes by 8 × n and joint counts
by 64 × n. The field called unsafe counts incorrect approvals under the
fictional release rule. Wins and losses compare correct decisions against
ordinary refitting, not against the other active arm. The two possible
changed rules receive twice the grid weight of the preserved rule. A
different deployment mix could change the ranking. No empirical prevalence
is implied. Keep the ordinary inquiry unless the mapping earns its cost.
