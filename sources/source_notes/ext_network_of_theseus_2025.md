# Network of Theseus (like the ship)

| Field | Value |
|---|---|
| Source ID | `ext_network_of_theseus_2025` |
| Publication | Subramaniam, Conwell, Katz, Barbu and Cheung. [arXiv v2, November 25, 2026](https://arxiv.org/abs/2512.04198v2). |

## Thesis

A training guide can help a target with different computational primitives reach a better solution than direct training.

## Mechanisms

Progressive conversion lets previously replaced modules adjust together while matching intermediate guide representations. CKA matches relationships between examples. D-MNN matches neighborhoods. Task fine-tuning follows alignment.

## Evidence

[Tables 1–3](https://arxiv.org/html/2512.04198v2#S5.T1) compare direct training, schedules and random guides. [Table 9](https://arxiv.org/html/2512.04198v2#A9.T9) compares hidden-state adapters and logits. [Table 10](https://arxiv.org/html/2512.04198v2#A10.T10) measures mean single-image forward time over ten runs per GPU.

## Failure Modes

Paper-reported results. The language context was 128 tokens. Table 10 times a single image on two GPUs. A converted target can beat direct training while missing the guide’s accuracy or a service requirement. Conversion cost and deployed latency need separate accounting.

## Book Chapters Supported

- [Replaceable Cognitive Substrates](../../chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.qmd#theseus-recurrent-replacement)
- [Compact Generative Systems and Residual Honesty](../../chapters/compact-generative-systems-and-residual-honesty.qmd#theseus-distillation)

## Claims To Add Or Update

External comparison within existing chapter claims. The book’s Project Theseus is a separate project.

## Open Questions

Does the target retain exact-address recall across longer contexts? How many served requests would repay the cost of conversion?
