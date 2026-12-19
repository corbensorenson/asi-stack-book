# Source Note: When a better estimate makes a worse decision

| Field | Value |
|---|---|
| Source ID | `circle_decisions` |

## Provenance

Circle Math · WO11 D · local research draft dated 2026-12-14.
The owner requested inclusion in the book’s paper collection on 2026-12-15.
Project attribution follows the supplied collection. The manuscript has no personal byline.
No new license grant, external review, priority finding or Lean verification is implied.

- [Original Markdown](../../papers/source/circle_decisions.md) · 18,048 bytes · SHA-256 096b54fcd4d491aa934ecc5399583f7f331abbd2acdf79e615ee04eb859531df
- [figure.svg](../../papers/assets/circle_decisions/figure.svg) · 43,849 bytes · SHA-256 9b13ab4a93c21491bf051514e589ab8440f1dd7a14e9b6821806a9173888d4bf
- [circle_decisions_references.md](../../papers/source/circle_decisions_references.md) · 1,006 bytes · SHA-256 f6dd5b127937fe1ffae8c5fac836605c43bcf745b1cfbf69fc39d1d46501e820
- Eight-text intake SHA-256 750b88a366dddab9ddc9af825382fa1c469287ad5c19024e284cc940112acbe3
- WORK_ORDER_12_RESULTS (SHA-256 66f7896afc5955e9754d87f7ca18c7b9521ec0f3cc1e89c98f6e4cc021256962)

## Thesis

Unbiased estimates of a fixed score can reverse order when judged by their probability of choosing the better action.

## Mechanisms

Compare signs of the score differences on four leaves with probabilities .4, .4, .192 and .008. Weight the positive signs by their probabilities.

## Evidence

Sections 2 and 5, with the WO12 channel pilot. At epsilon 1/5 the sampled score selects correctly on .992 of the mass and the integrated score on .2. In WO12 the held-out channel pilot instead favored integration over sampling at all four tested budgets.

Circle Math, *Can an AI evaluator safely skip model calls?* (WO12), reports 24 development and 40 evaluation prompts for the channel comparison. It used 32 selection paths and 32 disjoint scoring paths per prompt. At eight draws the integrated and sampled regrets were 0.055 and 0.500 millinats per token respectively. The fixed setting achieved 0.080. These are score losses on that panel.

## Failure Modes

The constructed tree is a counterexample. The 40 evaluation prompts and separate scoring paths in the pilot give no universal ranking.

## Book Chapters Supported

- `governed-deliberation-and-test-time-scaling` — [Governed Deliberation and Test-Time Scaling](../../chapters/governed-deliberation-and-test-time-scaling.qmd)

## Claims To Add Or Update

Use this as a worked example in the existing chapter. Keep its claim label and support state unchanged.
The comparison is source-reported. Generalization would require a separately reviewed test.

## Open Questions

How often does a lower-variance estimate put the decision on the wrong side of zero?
