# Source Note: How much of an adaptive inference oracle is hindsight?

| Field | Value |
|---|---|
| Source ID | `circle_hindsight` |

## Provenance

Circle Math · WO11 G · local research draft dated 2026-12-14.
The owner requested inclusion in the book’s paper collection on 2026-12-15.
Project attribution follows the supplied collection. The manuscript has no personal byline.
No new license grant, external review, priority finding or Lean verification is implied.

- [Original Markdown](../../papers/source/circle_hindsight.md) · 27,636 bytes · SHA-256 b4e12c5a411b5d883a9f9833e102317ca8ad265abaf6c7425c5706ef1004c200
- [figure.svg](../../papers/assets/circle_hindsight/figure.svg) · 50,856 bytes · SHA-256 609d4f96ffecee09ed441f90dc540b8f3c21882f656fa10db35f5c24a19016b0
- [circle_hindsight_references.md](../../papers/source/circle_hindsight_references.md) · 1,814 bytes · SHA-256 040221270bf0348e72a66bf49a9e7db94519bae228ba7831c4967163587d9a41
- Eight-text intake SHA-256 750b88a366dddab9ddc9af825382fa1c469287ad5c19024e284cc940112acbe3

## Thesis

The gain from choosing a cache upgrade on a generated answer can shrink when the choice is scored on a fresh draw.

## Mechanisms

Freeze the action menu. Spend separate continuations on choosing and scoring, and compare the fresh score to a fixed upgrade.

## Evidence

Timeline for one request and Locked cache experiment. The draft reports 17.337 millinats per token on the selection path, 3.033 fresh and 3.989 for a fixed upgrade. The channel screen stopped at the 0.5 millinat threshold. HQQ was unresolved.

## Failure Modes

This is a finite log-score comparison. It measures neither task accuracy nor deployed throughput.

## Book Chapters Supported

- `resource-economics-and-token-budgets` — [Resource Economics and Token Budgets](../../chapters/resource-economics-and-token-budgets.qmd)

## Claims To Add Or Update

Use this as a worked example in the existing chapter. Keep its claim label and support state unchanged.
The comparison is source-reported. Generalization would require a separately reviewed test.

## Open Questions

Would the selector repay its simulation costs against a fixed choice on new requests?
