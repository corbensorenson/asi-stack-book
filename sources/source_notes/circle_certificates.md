# Source Note: When one extra error costs arbitrarily many labels

| Field | Value |
|---|---|
| Source ID | `circle_certificates` |

## Provenance

Circle Math · WO11 B · local research draft dated 2026-12-14.
The owner requested inclusion in the book’s paper collection on 2026-12-15.
Project attribution follows the supplied collection. The manuscript has no personal byline.
No new license grant, external review, priority finding or Lean verification is implied.

- [Original Markdown](../../papers/source/circle_certificates.md) · 30,803 bytes · SHA-256 78297f4da8fcf7e85aea0e1e25806fd85cf347fec806baee2f8e1779d6f33a72
- [figure.svg](../../papers/assets/circle_certificates/figure.svg) · 48,839 bytes · SHA-256 fac83eb805f63329c65fc7b1cb89636e0a02dd068754613d3b227ead5ea3afad
- [circle_certificates_references.md](../../papers/source/circle_certificates_references.md) · 1,596 bytes · SHA-256 03002c64c487f725ab868c2350e81a8f033c05a82d815d9580979ecbed209412
- Eight-text intake SHA-256 750b88a366dddab9ddc9af825382fa1c469287ad5c19024e284cc940112acbe3

## Thesis

Rounding the fractional bound can demand extra labels even when the exact decision is settled.

## Mechanisms

Fix the first bit at zero and enumerate the other seven. For each completion minimize Hamming distance over the four predictions, then take the maximum.

## Evidence

Sections 2, 3 and 8. The maximum nearest distance is three across 128 completions. The mixture bound gives four. For at most three deterministic binary predictors rounding down is exact. The four-predictor family needs r + 2 disclosures by that rule against one for an exact certificate.

## Failure Modes

These are label counts under a fixed response model. A short proof found with gold labels does not price its discovery.

## Book Chapters Supported

- `benchmark-ratchets-and-anti-goodhart-evidence` — [Benchmark Ratchets and Anti-Goodhart Evidence](../../chapters/benchmark-ratchets-and-anti-goodhart-evidence.qmd)

## Claims To Add Or Update

Use this as a worked example in the existing chapter. Keep its claim label and support state unchanged.
The comparison is source-reported. Generalization would require a separately reviewed test.

## Open Questions

How many labels does a search order chosen without gold answers actually buy?
