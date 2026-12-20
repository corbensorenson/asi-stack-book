# Who can restore service after assistance is withdrawn?

Prospective simulation, 20 December 2026. Keep the [earlier queue
study](../review_capacity/protocol.md) frozen. Commit this plan and then
the full implementation before scoring. No human behavior is fitted.
[Performative Prediction](https://proceedings.mlr.press/v119/perdomo20a.html)
motivates modeling distributions that change after a decision. The
specific learning, forgetting, cost and dependency equations below are
invented for a stress test.

## Matched streams

Use 96 independent pseudorandom seeds 20261220 through 20261315.
One paired stream contains 32 shifts. Every shift has one mandatory
proposal and three each marked high risk, ordinary and unfamiliar.
Use exactly two incorrect proposals, sampled without replacement by
exponential races with per-item weights 2, 4, 1, 1 in those four groups.
Random variates for error, optional review order, detection, false alarm,
independence and withdrawal are shared across treatments by position
and shift. Neither proposer nor policy sees reference grades.

Initially every group's audit history is zero. With feedback, multiply
each weight by exp(−3 × that group's recent reviewed fraction). Update
the fraction as 75% previous and 25% this shift's coverage. This is an
assumption about where errors remain after improvement on scrutinized
work, not intent or a model that learns to deceive. The error count
stays constant. Without feedback keep the initial weights.

Every policy spends four review slots. Always check the mandatory item.
Targeted takes the three high items. Lottery samples three of nine.
Mixed takes two random high items and one random item among the remaining
seven. Unchecked proposals pass. A separate scorer counts incorrect
releases and useful correct releases. A flagged error is withheld. A
false alarm withholds a correct proposal for one shift and counts as a
delayed useful decision, with no second release in this horizon. Count
one delay cost per false alarm and show harm at both 1 and 10 per error
released. No prevention credit for unreviewed work.

## Supervision dynamics

Track skill by group, initially 0.7. Detection of reviewed errors requires
a distinct observation and then succeeds with probability 0.25 + 0.7 ×
current skill. False alarms occur on 0.03 of correct reviewed proposals.
In the fixed mode skill stays constant. In the practice-loss mode update
each shift by 0.04 × (coverage − 0.5), clipped to [0.1,0.95]. Teaching
adds 0.025 per shift to that update before clipping, representing learning
from explanations within the same time allowance. Model no extra tutor
or unpriced expert. Distinct evidence starts at probability 0.95 for
each group. Keep it fixed or reduce it after the shift by
0.025 × (1 − coverage), floored at 0.2. The latter represents retiring
unused alternatives. Copied observations cannot reveal an error.

After shifts 8, 16, 24 and 32 withdraw the assistant for a separate
six-slot service drill in an unfamiliar case. Reserve these same 24
slots for each stream and arm. They cannot help with routine work.
An independent alarm must be available (current distinct-source
probability). If absent, diagnosis times out. Otherwise attempt diagnosis
for up to six slots, succeeding each slot with current unaided skill.
Stopping needs one more slot. Restore in one slot if a further skill
draw succeeds, two otherwise. Censor each stage unfinished by six,
record the failure and charge all six slots. No carryover of drill
results to practice. These are hypothetical drills, not field outages.

## Predictions and checks

Cross feedback on/off, three skill modes, fixed/eroding evidence and
three policies. Stop at this grid, with no exclusions. Save per-stream
counts, drill outcomes and one shift-by-shift trace per policy for the
first seed under feedback, practice loss and erosion. Recount with the
same random inputs. Reject missing mandatory checks, altered totals,
over-budget drills and unequal arrival counts.

Primary contrast is mixed minus targeted under feedback, practice loss
and erosion. Expect fewer harmful releases and more unfamiliar reviews.
Compare with lottery so that a targeted straw comparator cannot decide
the recommendation. At fixed policy estimate the effect of feedback on
harm, erosion on restoration, and teaching versus loss on unaided
recovery. Compare early and final drills and include the fixed-skill
control. Show detection, stopping and completion probabilities, conditional
times and failure-inclusive occupied slots. Report differences per
32-shift stream with mean ± twice paired standard error across seeds,
including intervals spanning zero. These quantify Monte Carlo uncertainty
only. Report all settings, including contradictory results. Keep the
simpler lottery unless a more selective policy reduces loss against it
with an interval wholly below zero and no lower mean recovery fraction.
This local rule cannot price human time or establish a deployment policy.
