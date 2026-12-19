# On the Acquisition of Shared Grammatical Representations in Bilingual Language Models

| Field | Value |
|---|---|
| Source ID | `ext_bilingual_grammar_order_2025` |
| Publication | Arnett et al. (2025). [Primary source](https://aclanthology.org/2025.acl-long.1010/) |
| Earlier review | Abstract and bilingual exposure conditions. |
| Passage checked on December 13, 2026 | [Abstract](https://aclanthology.org/2025.acl-long.1010/) |

## Thesis

Controlled exposure and data quantities revealed cross-language structural priming that depended on the pair and direction.

## Mechanisms

A sentence in one language can make a matching grammatical construction more likely in another. Swap the languages of the prime and the response to test direction.

## Evidence

The researchers varied exposure order and data volume in small bilingual models. Differences across language pairs persisted after controlling exposure.

## Failure Modes

The diagnostic measures grammatical transfer. Per-language dialogue quality and retention are separate endpoints.

## Book Chapters Supported

- [Curriculum comparison in Governed Model Training](../../chapters/governed-model-training-distributed-optimization-and-scaling.qmd#training-curriculum-order)

## Claims To Add Or Update

Include a reverse-direction test when a curriculum claims transfer between languages. Score each language separately before averaging.

## Open Questions

Does the priming difference survive when the two directions receive equal numbers of tokens and the test uses unseen constructions?
