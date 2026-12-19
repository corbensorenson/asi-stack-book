# te-comp: A Complete MLIR Compiler Generating Self-Contained C Inference Engines for MCUs

| Field | Value |
|---|---|
| Source ID | `ext_te_comp_2026` |
| Publication | Ngo (2026). [Primary source](https://arxiv.org/abs/2611.03710) |
| Passage checked on December 13, 2026 | [Abstract (v1)](https://arxiv.org/abs/2611.03710v1) |

## Thesis

A Cortex-M7 demonstration runs an 8.3M-parameter TinyStories model at about one token per second with 249 KB SRAM and 3.62 MB flash.

## Mechanisms

Generate C code specialized to a model. Quantized weights, a compressed state cache and a smaller vocabulary each affect whether the example fits on the board.

## Evidence

The authors report a 160 MHz single-core Cortex-M7 run. The SRAM and flash counts describe the full firmware for that example. The reported generation rate concerns one configuration.

## Failure Modes

The quantization, vocabulary, KV cache, firmware and board are specific to the demonstration.

## Book Chapters Supported

- [Personal Compute Hives and Federated Edge Intelligence](../../chapters/personal-compute-hives-and-federated-edge-intelligence.qmd)

## Claims To Add Or Update

Report persistent storage and peak working memory separately. Include the memory and time for every extra component before claiming the whole controller fits.

## Open Questions

After reserving memory for input, output and interruption recovery, what sequence length can the board sustain without losing state?
