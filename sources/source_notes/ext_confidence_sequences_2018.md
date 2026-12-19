# Time-uniform, nonparametric, nonasymptotic confidence sequences

| Field | Value |
|---|---|
| Source ID | `ext_confidence_sequences_2018` |
| Publication | Howard et al. (2018). [Primary source](https://arxiv.org/abs/1810.08240) |
| Passage checked on December 13, 2026 | [Abstract (v10)](https://arxiv.org/abs/1810.08240v10) |

## Thesis

Time-uniform intervals control coverage across repeated looks under stated stochastic assumptions.

## Mechanisms

Construct a sequence of intervals so the coverage statement applies jointly over time. Recomputing a fixed-sample interval after every new result lacks that joint guarantee.

## Evidence

The paper derives shrinking bounds under specified assumptions about the observations. Its target is coverage across looks at the same process.

## Failure Modes

A changed candidate or dependent sampling unit demands a fresh analysis of the estimand and assumptions.

## Book Chapters Supported

- [Readiness Gates, Residual Escrow, and Quarantine](../../chapters/readiness-gates-residual-escrow-and-quarantine.qmd)

## Claims To Add Or Update

Record the sampling unit and stopping rule before inspecting a readiness curve. Keep a candidate change distinct from another observation of the original candidate.

## Open Questions

If one project supplies fifty correlated cases, what remains of the precision gain when the unit is a project?
