# Turning Up the Heat: Min-p Sampling for Creative and Coherent LLM Outputs

| Field | Value |
|---|---|
| Source ID | `ext_min_p_2024` |
| Publication | [Primary source](https://arxiv.org/abs/2407.01082) |
| Passage checked on December 18, 2026 | [Original paper](https://arxiv.org/pdf/2407.01082#page=3) |

## Thesis

Min-p scales a probability floor with the most likely next token.

## Mechanisms

After the chosen score transforms, multiply the maximum probability by a fraction and retain tokens at or above it. Renormalize the survivors.

## Evidence

The sampling definition on page 3 varies the pool with model confidence. The paper evaluates generation quality including human preferences.

## Failure Modes

Creative generation preferences do not measure the probability of returning an exact ticket.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

After the chosen score transforms, multiply the maximum probability by a fraction and retain tokens at or above it. Creative generation preferences do not measure the probability of returning an exact ticket.

## Open Questions

When does filtering exclude the only correct answer?
