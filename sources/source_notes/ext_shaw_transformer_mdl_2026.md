# Bridging Kolmogorov Complexity and Deep Learning: Asymptotically Optimal Description Length Objectives for Transformers

| Field | Value |
|---|---|
| Source ID | `ext_shaw_transformer_mdl_2026` |
| Authors | Peter Shaw, James Cohan, Jacob Eisenstein and Kristina Toutanova |
| Publication | ICLR 2026 · [arXiv record](https://arxiv.org/abs/2509.22445) · [v3, March 2, 2026](https://arxiv.org/pdf/2509.22445v3) |
| Review | December 21, 2026. Selected theory, experimental results and appendices. No local training or proof replication. |

## Thesis

An objective can give a short description to a solution that standard training struggles to find. The authors study how to send labels when both parties already have the inputs. That question differs from how to store a particular checkpoint or how well it will predict on a new population.

## Mechanisms

- [Definition 3 and Proposition 2](https://arxiv.org/pdf/2509.22445v3#page=5) compare the best attainable code with a resource-bounded program description plus the cost of the labels under the program. In the limit of growing time and space, the comparison with a universal two-part code allows an additive constant. A finite training run need not reach the minimum.
- [Theorem 2](https://arxiv.org/pdf/2509.22445v3#page=8) constructs a family of codes for Transformer encoders. Repeated layers share weights. Groups of weights share a Gaussian mixture prior. A posterior matching the prior on unused positions adds zero KL divergence there. The argument relies on those positions having no effect on the output.
- [Table 2](https://arxiv.org/pdf/2509.22445v3#page=9) and [Appendix B.11](https://arxiv.org/pdf/2509.22445v3#page=43) examine a different construction. Explicitly choosing the prefix length adds a logarithmic term in the maximum length. That term can grow, so the bound is weaker than one with constant overhead.

## Evidence

[Table 1](https://arxiv.org/pdf/2509.22445v3#page=9) reports perfect training classification for three parity models. On longer inputs their accuracy differs by up to 43.6 percentage points. [Appendix C.1](https://arxiv.org/pdf/2509.22445v3#page=44) describes 100,000 training examples of lengths 1–20, an evaluation at 21–40, and a hand-written program that toggles one bit for each 1. The authors compiled this rule into the manual initialization. [The architecture](https://arxiv.org/pdf/2509.22445v3#page=45) has 42 layers to accommodate the sequential algorithm.

[Table 3](https://arxiv.org/pdf/2509.22445v3#page=46) gives a useful check on the interpretation. SGD reaches lower KL divergence than Adam, but incurs substantially greater training negative log likelihood and lower accuracy on the longer sequences. Keep both terms visible. A KL estimate is only one part of the account.

## Failure Modes

The three rows omit a manually initialized maximum-likelihood control. They cannot isolate a general benefit of the objective. In particular the manual start already supplies information about how to solve the task. [Section 6.3](https://arxiv.org/pdf/2509.22445v3#page=10) leaves the analogous decoder construction open. The results establish neither a general recipe for training open-weight decoders nor an executable artifact size, a compute saving or a path to ASI.

## Book Chapters Supported

- [Learning Theory, Generalization, and Scaling Science](../../chapters/learning-theory-generalization-and-scaling-science.qmd#parity-start) covers the missing control and the unseen lengths.
- [RankFold, NeuralFold, and Artifact Compression](../../chapters/rankfold-neuralfold-and-artifact-compression.qmd#prefix-length-cost) covers the cost of communicating a chosen length.

## Claims To Add Or Update

Use these as external comparisons. Keep both existing core claims at argument support. The paper contributes no independent evaluation of the book’s proposed systems.

## Open Questions

At matched compute, how much of the algorithm survives randomizing the compiled start? Compare both objectives under both initializations across seeds, with a fresh length range held back. Separately report model cost, label cost, complete serialized bytes and time to run the decoder.
