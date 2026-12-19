# Parity-Aware Byte-Pair Encoding: Improving Cross-lingual Fairness in Tokenization

| Field | Value |
|---|---|
| Source ID | `ext_parity_bpe_2026` |
| Publication | [Primary paper](https://aclanthology.org/2026.acl-long.342/) |
| Passage checked on December 13, 2026 | [Abstract](https://aclanthology.org/2026.acl-long.342/) |

## Thesis

A tokenizer can compress the corpus efficiently while making a particular language expensive to use.

## Mechanisms

At each merge, favor a pair that improves compression for the language currently compressed least well. A high-frequency pair in the largest language can lose priority.

## Evidence

The authors report a trade-off between compression across the whole corpus and the spread of token costs across languages.

## Failure Modes

Token parity describes an input burden. Downstream task quality and latency require separate measurements.

## Book Chapters Supported

- [Resource Economics and Token Budgets](../../chapters/resource-economics-and-token-budgets.qmd)

## Claims To Add Or Update

Measure token counts for matched meanings by language. Report the worst-served language alongside the corpus average and measure end-to-end latency independently.

## Open Questions

At a fixed context limit, how often does each tokenizer truncate an instruction in each language?
