# Does the last review slot give everyone an equal chance?

**Amendment of 20 December 2026 · retrospective simulation.** The original
protocol used the word “random” for the last choice. It left open whether
that choice could reuse information from selecting the first two. This
amendment asks a narrower question. Given the two high-risk items already
chosen, what happens if each remaining item has the same chance at the
last slot?

## Predict the difference

There is one mandatory review, item 0. Set it aside. Shuffle nine other
items, three marked high. Take the first two high items in the shuffle.
Should you draw a fresh ticket or just take the first item left in line?

* **Shared ranking, v1.** The third high wins only when the first three
  places were all high. There are 84 equally likely sets of three high
  positions and only one starts that way. Its probability is 1/84.
* **Fresh uniform final draw, v2.** Remove the two chosen items. One of
  seven remaining tickets is high. Its probability is 1/7. That is twelve
  times the chance under the shared ranking.

For example, suppose the order is 4, 2, 1, 5, 7, 3, 6, 8, 9. Both rules
choose 2 and 1. Reusing the ranking gives 4. A fresh draw of 0.05 selects
the first of the remaining IDs in ascending order, 3. Even though 3 lost
the first race, it now has the same chance as 4.

## What changes in the replay

Keep the original generator, skill and evidence equations, drill schedule,
all 36 settings and every input for seeds 20261220 through 20261315.
In `oversight.py`, `inputs` supplies five uniforms per item and eight drill
draws per shift. The optional ranking in `review` reads column 1 for items
1 through 9 only. The error race uses column 0, distinct evidence column 2,
detection column 3 and delays column 4. The mandatory item's unused column
1 therefore supplies the fresh draw. No new random call shifts later inputs.

Preserve the ordered first pair. For u = `draws[0][1]`, take zero-based
position `int(7 * u)` in the ascending list of seven remaining IDs.
The ideal calculation assumes independent continuous uniforms. The replay
uses Python's finite pseudorandom values and binary floating-point
multiplication before truncation. Reusing this coordinate in another
decision would require checking the coupling again.

Compare within each of 96 seed histories, each containing 32 shifts and
four drills. Compute paired means plus or minus two sample standard
errors across seeds. Use unrounded estimates to apply the original
loss and recovery rule at both prices. Round report fields to five
decimal places and round prose directly from counts where possible.

## How to read the correction

The archived observation of 181 successful restorations in 384 primary
drills still describes shared ranking. Only answers to the equal-chance
question should use the successor. Before this amendment, two transformations
of the same inputs had already produced 168 restorations each. They gave
the third high item 434 and 444 reviews in 3,072 shifts respectively,
versus 34 originally. The second transformation rescales the maximum
of the three high priorities by cubing it. It is a sensitivity check.
These inspected comparisons supply no new independent observations.

The frozen plan is at `b3f730327`, code at `639ee8262` and saved results
at `fdf2271dc`. The original `oversight.zip` has SHA-256
`ac229097e888a26ce864d6e4ce9107b828a2021b0fe61dfb88c242c4739589e8`.
Its six member digests are in `oversight.sha256` and its internal
`SHA256SUMS`. Keep that archive for the original question. A future
independent simulation would need a fresh design and seeds fixed before
examining its outcomes.
