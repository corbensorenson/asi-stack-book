# Source Note: The price of feedback with unequal probe costs and shared faults

| Field | Value |
|---|---|
| Source ID | `circle_feedback` |

## Provenance

Circle Math · WO20 prices · local research draft dated 2026-12-15.
The owner requested inclusion in the book’s paper collection on 2026-12-15.
Project attribution follows the supplied collection. The manuscript has no personal byline.
No new license grant, external review, priority finding or Lean verification is implied.

- [Original Markdown](../../papers/source/circle_feedback.md) · 22,470 bytes · SHA-256 247e09188fc3bad9a64973b5976a274dd1a9e84b2ca8ae8ad55092d5f748ae06
- [memory.svg](../../papers/assets/circle_feedback/memory.svg) · 3,311 bytes · SHA-256 17b47cca68ce8e943e807d106bcc3d5cf17260d27fab13e489178cce102c9376
- Eight-text intake SHA-256 750b88a366dddab9ddc9af825382fa1c469287ad5c19024e284cc940112acbe3
- WO20_JOINT (SHA-256 27bc954b32083eb50d0dab33fcc0c9ab7aef031f1cdd6e1dbbcb22af507a1b08)

## Thesis

Extra memory can remove and then restore the value of choosing the next check from earlier answers.

## Mechanisms

Freeze a 30-state counter. Query residues modulo 15, 2 and 5 at prices 9, 5 and 5 with one false call allowed. Compare fixed and adaptive worst costs at each memory budget.

## Evidence

A family with two reversals and Price theorem for indispensable probes. With zero, one and two persistent bits the cost pairs are 42 versus 33, 27 versus 27 and 27 versus 25. Feedback saves 9, 0 and 2 cost units.

## Failure Modes

The model limits false calls across the whole transcript. A persistent mislabeled record may fail on every reread. The price theorem also requires the specified common world and coordinate rivals.

## Book Chapters Supported

- `verification-bandwidth-and-context-adequacy` — [Verification Bandwidth and Context Adequacy](../../chapters/verification-bandwidth-and-context-adequacy.qmd)

## Claims To Add Or Update

Use this as a worked example in the existing chapter. Keep its claim label and support state unchanged.
The comparison is source-reported. Generalization would require a separately reviewed test.

## Open Questions

Which sources share a persistent error, and what independent observation can distinguish it?
