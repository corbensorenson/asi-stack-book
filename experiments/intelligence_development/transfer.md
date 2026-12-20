# Which part of the ticket rule transfers?

Prospective finite experiment, December 20, following the booking study at
`3750bc5fe`. Register this file and the executable before evaluating any
target. Keep the old fitted two-field key fixed. No training or parameter
search on test scores. This is an exhaustive constructed exercise, without
statistical sampling or a claim about a model.

## Task

A library wants to release a reserved book. Two desks independently check
a record against a request. The three possible fields are title, pickup
day and branch. In each library exactly two roles determine whether a
record applies. The same contract holds at both desks. The learner knows
the two-role assumption. The correspondence from train, day and platform
to title, day and branch is supplied by a human. Identifying those
correspondences is outside the test.

Enumerate all six presentations of the fields and three possible pairs of
decisive roles. The one title/day contract preserves the old relationship.
The other two are misleading analogies. Preserve the groups separately.
Adapt on zero to three single-desk questions, changing only one field at
a time. Enumerate all six question orders per contract and layout. A
positive answer means the altered field is irrelevant. Exclude inconsistent
pairs after each answer. No task reveals which roles matter directly.
Each independent adaptation starts from the same old key or empty state.

Test previously unseen combinations across the two desks as follows. Include the unchanged mask and all seven
nonempty three-bit masks of differences (eight masks total). Cross all
eight masks with all eight at the other desk for 64 joint decisions per
condition. Use new titles, dates and branches. Approval requires both
desks to match. The scorer uses the hidden contract. Report component
decisions as well as the composite, including wrong releases and denials.
Every two-desk combination is held out during adaptation. Three individual
change patterns can recur. Reordering is an intervention on presentation,
not a new library population.

## Comparisons and decisions

1. Keep the first two physical columns. Also report the ordinary
   schema-aware title/day rule, irrespective of order.
2. Refit from the three pairs in physical lexicographic order. With
   multiple survivors select the first. This is the removal comparator.
3. Give the old fitted roles first preference after applying the mapping,
   then keep the same order as refitting. Also remove adaptation, keeping
   the initial role guess throughout.
4. Retrieve a previous verdict by its exact one-desk difference mask.
   Abstain on unseen masks, which leaves the joint decision unresolved
   unless a known mismatch rules it out. Unknown is never a correct answer.
5. Permit the inherited rule to ask about its predicted irrelevant field
   first, then the other two in the given relative order. Compare an
   ordinary learner asking about its own first guess in the same way.
   Both may choose questions from the same pool.

At budgets 0, 1, 2 and 3 count correct joint decisions, wrong releases,
wrong denials, unknowns and correct single-desk answers. Keep paired
gains and losses versus refitting. Record number of supplied labels,
candidate comparisons on surviving pairs and one-off mapping cost (three
correspondences). Report the first budget after which all test decisions
remain correct separately from the first single surviving hypothesis.
These are retrospective diagnostics, never stopping feedback. Report
ranges by preserved and changed contract across all orders. Count a
learning advantage only for fewer labels to unique identification at
equal correctness, against both refitting and ordinary active inquiry.
Prefer the conventional workflow on ties. Report any negative transfer.
Reject a broad transfer inference if the inherited preference fails when
the contract changes or if the result depends on a supplied mapping.

Stop after this grid. Retain failures. Independently verify the labels and
enumerate extreme controls (copied fields, changed roles, missing records).
This separates new combinations from a random split, a distinction also
motivating [Lake and Baroni's sequence experiments](https://arxiv.org/abs/1711.00350).
This task uses hand-coded equality and conjunction. No sequence model,
autonomous abstraction discovery or causal inference about people follows.
