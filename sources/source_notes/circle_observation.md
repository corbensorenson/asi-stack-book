# Source Note: When should an agent buy a fallible observation?

| Field | Value |
|---|---|
| Source ID | `circle_observation` |

## Provenance

Circle Math · WO11 A · local research draft dated 2026-12-14.
The owner requested inclusion in the book’s paper collection on 2026-12-15.
Project attribution follows the supplied collection. The manuscript has no personal byline.
No new license grant, external review, priority finding or Lean verification is implied.

- [Original Markdown](../../papers/source/circle_observation.md) · 26,933 bytes · SHA-256 f152aa717b00c23e593820ca54dcc2aff8499cd4479d8adab04c960996edd3f7
- [figure.svg](../../papers/assets/circle_observation/figure.svg) · 217,118 bytes · SHA-256 933a10423dbb9613b67f3b01f55816e49400655a53681d50f1d51c375ac378d9
- [circle_observation_references.md](../../papers/source/circle_observation_references.md) · 2,309 bytes · SHA-256 66c47c579028211cbcc91d7fd115ac728f95ad9b7f48a3eda4d5297232831e2c
- Eight-text intake SHA-256 750b88a366dddab9ddc9af825382fa1c469287ad5c19024e284cc940112acbe3
- WORK_ORDER_13_PROOFS (SHA-256 c4472911ea8a6788c1655e5f0f3ec85ed2484f36fd455876eb41fb5f184de4fb)
- WORK_ORDER_13_RESULTS (SHA-256 ea7e28bc2bfc86bf3832cb6007bc47ea820d7aa4ef3891f9c7b9b810cfe7334b)

## Thesis

An expensive check can be worth buying first if its negative outcome makes a subsequent report decisive.

## Mechanisms

Compare every prior-order purchase depth with checking the second source first. Its absence removes the only change compatible with a right report.

## Evidence

Opening example and A bound on the value of reordering, with WO13. The six positive-weight outcomes give expected cost 14.25 versus 15. WO13 tightens the upper bound on relative saving to 25/163. The fitted four-action examples produced no timing gain.

Circle Math, *The price of restricting a search to a prefix* (WO13, 14 December 2026), §§A1–A2, gives the later comparison. Divide the unrestricted optimum by the best prior-prefix cost and subtract that ratio from one. Section A2 includes the posterior charges that an early test can avoid. Its final finite check bounds an integral on 4,520 intervals with upward rounding. The resulting 25/163 is an upper bound on the supremum, separate from the 5% saving in the example. The book has not independently verified that proof.

## Failure Modes

The comparison assumes a finite known joint law, at most one change, one optional report and zero error. Both policies allow immediate or no purchase, optimize posterior order and resolve prior ties optimally. The exact supremum remains open.

## Book Chapters Supported

- `resource-economics-and-token-budgets` — [Resource Economics and Token Budgets](../../chapters/resource-economics-and-token-budgets.qmd)

## Claims To Add Or Update

Use this as a worked example in the existing chapter. Keep its claim label and support state unchanged.
The comparison is source-reported. Generalization would require a separately reviewed test.

## Open Questions

Does a report still remove any possibilities after accounting for information available without buying it?
