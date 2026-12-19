# Source Note: A cap threshold for simultaneous majority failures in fixed rankings

| Field | Value |
|---|---|
| Source ID | `circle_rankings` |

## Provenance

Circle Math · WO21 · local working manuscript dated 2026-12-15.
The owner requested inclusion in the book’s paper collection on 2026-12-15.
Project attribution follows the supplied collection. The manuscript has no personal byline.
No new license grant, external review, priority finding or Lean verification is implied.

- [Original Markdown](../../papers/source/circle_rankings.md) · 16,489 bytes · SHA-256 135a603d5ad1fc9f94cd94c606a6b9444abe984fd2e495b3e18ad8e1f5f95767
- Eight-text intake SHA-256 750b88a366dddab9ddc9af825382fa1c469287ad5c19024e284cc940112acbe3
- WO21_EXAMPLES (SHA-256 21b2783cfacb386e1ce33a1b0616a9c09ff7b9c90eafb4d5f85d54799a94d9c4)
- WORK_ORDER_21_RESULTS (SHA-256 4dcf2b757741daa85f2e44d0f08209d9d010fa1f0cbfbec1bc89f69dc5731487)
- WORK_ORDER_21_PROOFS (SHA-256 45792a8b2ec659b28fec015bca39587cf8d2850ecb828da12422a341ba11d705)

## Thesis

An action chosen before label corrections can lose even when every corrected table admits a good action.

## Mechanisms

Keep corrected rows common to all rankings. Compare the best guarantee of one fixed prefix with the guarantee when policy choice follows full adjudication.

## Evidence

Sections 1 and 2, with the two-row example and WO21 review trial. The two-row example separates the orders of play at a required gain of one. On 19 complete multiclass panels 123 checks versus 129 gave 4.44% modeled savings under the declared prices, below 15%. Neither correction reversed adoption.

Circle Math, *A sharp cap boundary and little room to save on review* (WO21, 15 December 2026), compares 19 complete Redux panels. The report gives about 4,528.06 modeled seconds for the conditional plan and 4,738.30 for one-step lookahead, including shared calls and setup. The percentage uses those costs. Dividing six checks by 129 answers a different question.

## Failure Modes

The cap result assumes fixed strict rankings, binary predictions disagreeing on every row, all labels mutable, every prefix through the cap and strict loss. The multiclass trial is separate.

## Book Chapters Supported

- `capability-thresholds-and-deployment-commitments` — [Capability Thresholds and Deployment Commitments](../../chapters/capability-thresholds-and-deployment-commitments.qmd)

## Claims To Add Or Update

Use this as a worked example in the existing chapter. Keep its claim label and support state unchanged.
The comparison is source-reported. Generalization would require a separately reviewed test.

## Open Questions

Which unresolved labels could still change whether the deployment criterion is met?
