# Source Note: How many answers must we inspect before ruling out a router?

| Field | Value |
|---|---|
| Source ID | `circle_screening` |

## Provenance

Circle Math · WO11 H · local research draft dated 2026-12-14.
The owner requested inclusion in the book’s paper collection on 2026-12-15.
Project attribution follows the supplied collection. The manuscript has no personal byline.
No new license grant, external review, priority finding or Lean verification is implied.

- [Original Markdown](../../papers/source/circle_screening.md) · 42,802 bytes · SHA-256 4eaf9092e673112717696a75fc870c5fb6ea7da43a97b35f429ff9b8297a37b8
- [figure.svg](../../papers/assets/circle_screening/figure.svg) · 38,842 bytes · SHA-256 8e8fa98f597991ea89058465a3ead0bd02c2f9583d151797186f2573f05f29db
- [circle_screening_references.md](../../papers/source/circle_screening_references.md) · 2,123 bytes · SHA-256 844ada0f1355bd279d876e54d443f353367feb2c624d6a8dc30385b6f7963184
- Eight-text intake SHA-256 750b88a366dddab9ddc9af825382fa1c469287ad5c19024e284cc940112acbe3
- WORK_ORDER_13_RESULTS (SHA-256 ea7e28bc2bfc86bf3832cb6007bc47ea820d7aa4ef3891f9c7b9b810cfe7334b)

## Thesis

Ruling out an improvement requires a ceiling that covers omitted answers and the exact comparison rule.

## Mechanisms

Bound omitted answers against every comparator. Sum the supplied binary probabilities exactly at full disclosure and round outwards when terms are missing.

## Evidence

Sections 1–3, especially the correction in Section 2. The twelve-row example has regret 3/2 against each comparator. Its mean equals 1/8. The former floating-point strict pass was wrong. The fresh text trial missed both acquisition targets.

A separate WO13 check on five ARC and five Yelp panels used cached labels and incumbent results. Searching in pairs reached the ten full-table verdicts with 40 of 1,000 challenger predictions. Seven panels offered enough hindsight opportunity. None of the four executable routers cleared the strict target on any panel. These are prediction purchases on already labeled rows, a different bill from the label search in [the deterministic example](circle_certificates.md).

## Failure Modes

An upper bound may combine incompatible omitted labels. It gives no witness. A gold-informed witness gives no executable router or discovery cost.

## Book Chapters Supported

- `verification-bandwidth-and-context-adequacy` — [Verification Bandwidth and Context Adequacy](../../chapters/verification-bandwidth-and-context-adequacy.qmd)

## Claims To Add Or Update

Use this as a worked example in the existing chapter. Keep its claim label and support state unchanged.
The comparison is source-reported. Generalization would require a separately reviewed test.

## Open Questions

Would restoring an omitted answer change a stop decision into an unresolved one?
