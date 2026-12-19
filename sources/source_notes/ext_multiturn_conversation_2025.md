# LLMs Get Lost In Multi-Turn Conversation

| Field | Value |
|---|---|
| Source ID | `ext_multiturn_conversation_2025` |
| Publication | [Primary paper](https://arxiv.org/abs/2505.06120) |
| Passage checked on December 13, 2026 | [Abstract (v1)](https://arxiv.org/abs/2505.06120v1) |

## Thesis

Splitting the requirements across turns can change the answer even when the user supplies the same information.

## Mechanisms

Compare an instruction supplied all at once with the same requirements distributed over several turns. Track which assumptions the assistant makes before the last requirement arrives.

## Evidence

The authors report an average 39% drop across six generation tasks in simulations. An average across tasks cannot give the risk for a particular assistant or user.

## Failure Modes

Natural conversations and assistant-specific error rates need separate measurement.

## Book Chapters Supported

- [Human Intent as a Formal Input](../../chapters/human-intent-as-a-formal-input.qmd)

## Claims To Add Or Update

Test whether a request for clarification prevents an early guess from surviving a later correction. Include the extra turn in the cost.

## Open Questions

On identical requirements, which final errors disappear when the assistant must restate the revised objective before acting?
