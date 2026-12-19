# Constrained Decoding Eliminates Structural Failures in Small LLMs but Reveals a Scale-Dependent Semantic Gap

| Field | Value |
|---|---|
| Source ID | `ext_structured_small_models_2026` |
| Publication | Chavan (2026). [Primary source](https://arxiv.org/abs/2609.23742) |
| Passage checked on December 13, 2026 | [Abstract (v1)](https://arxiv.org/abs/2609.23742v1) |

## Thesis

Five small models on 14 tasks reached 100% schema validity under constrained decoding while semantic errors persisted.

## Mechanisms

A decoder can rule out illegal structures as it generates tokens. It can still select an allowed value that misstates the user’s request.

## Evidence

The authors compare native decoding with Outlines and XGrammar. They score schema compliance and content accuracy separately on the same tasks.

## Failure Modes

The study covers the tested model families and task suite. A deployment needs action-specific metrics.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

Count correct actions over all requests. Also report content errors among valid outputs so a change in parse failures cannot conceal a new semantic error.

## Open Questions

If the required identifier is absent from the prompt, does the schema permit abstention or force a plausible invention?
