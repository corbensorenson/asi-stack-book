# Denoising Diffusion Probabilistic Models

| Field | Value |
|---|---|
| Source ID | `ext_ddpm_2020` |
| Publication | [Primary source](https://arxiv.org/abs/2006.11239) |
| Passage checked on December 19, 2026 | [Original paper](https://arxiv.org/pdf/2006.11239#page=1) |

## Thesis

A trained reverse process can generate images by progressive denoising.

## Mechanisms

Connect a weighted variational objective to denoising score matching.

## Evidence

The abstract relates the training objective to score matching and progressive decompression.

## Failure Modes

An analytic template denoiser cannot reproduce the learned model or measure image diversity in the wild.

## Book Chapters Supported

- [Replaceable Cognitive Substrates: Beyond Transformer Monoculture](../../chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.qmd)

## Claims To Add Or Update

Connect a weighted variational objective to denoising score matching. An analytic template denoiser cannot reproduce the learned model or measure image diversity in the wild.

## Open Questions

How does the speed-quality curve move with a learned noise estimate?
