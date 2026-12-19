# Source Note: HippoRAG: Neurobiologically Inspired Long-Term Memory for Large Language Models

| Field | Value |
|---|---|
| Source ID | `ext_hipporag_2024` |
| Source title | HippoRAG: Neurobiologically Inspired Long-Term Memory for Large Language Models |
| Ingestion date | 2026-07-10 |
| Source version / URL | NeurIPS 2024, https://papers.nips.cc/paper_files/paper/2024/hash/6ddc001d07ca4f319af96a3024f6dbd1-Abstract-Conference.html |
| Citation label | Gutiérrez et al. (2024), HippoRAG |
| Published / updated | 2024 / 2024 |
| Ingestion basis | Metadata-first intake from the public conference record and the repository inventory; no result has been independently re-executed or promoted. |

## Thesis

HippoRAG is a comparator for knowledge-graph retrieval, Personalized PageRank, and associative navigation in long-term-memory architectures.

## Mechanisms

- The inventory identifies a knowledge-graph retrieval layer with Personalized PageRank and single-step associative navigation.
- The source is relevant to context memory, verification, route selection, and open research rather than a local memory claim.

## Evidence

- The original intake recorded the source identity and mechanism description from the inventory.
- The December review below checks selected paper passages. Independent reproduction remains open.

## Failure Modes

- Confusing retrieved associations with durable truth or correct updates.
- Treating a benchmark comparison as poisoning resistance, general memory, or local reproduction.

## Book Chapters Supported

- `durable-semantic-memory-and-knowledge-lattices` (Durable Semantic Memory and Knowledge Lattices)
- `virtual-context-abi`
- `verification-bandwidth-and-context-adequacy`
- `routing-heads-and-specialist-cores`
- `open-research-agenda-and-bibliography-plan`

## Claims To Add Or Update

- Position graph retrieval as a comparator whose provenance, update, and verification limits remain separate.

## Open Questions

- What provenance and contradiction controls would be needed before associative retrieval may enter a governed context page?

## December 12, 2026 passage review

The [conference abstract](https://papers.nips.cc/paper_files/paper/2024/hash/6ddc001d07ca4f319af96a3024f6dbd1-Abstract-Conference.html) remains the basis of the research agenda entry. For the other uses, the conference paper separates [entity linking and graph retrieval](https://papers.nips.cc/paper_files/paper/2024/file/6ddc001d07ca4f319af96a3024f6dbd1-Paper-Conference.pdf#page=4) from [answer scoring](https://papers.nips.cc/paper_files/paper/2024/file/6ddc001d07ca4f319af96a3024f6dbd1-Paper-Conference.pdf#page=5). [Table 5](https://papers.nips.cc/paper_files/paper/2024/file/6ddc001d07ca4f319af96a3024f6dbd1-Paper-Conference.pdf#page=7) varies the retrieval components. [Table 6](https://papers.nips.cc/paper_files/paper/2024/file/6ddc001d07ca4f319af96a3024f6dbd1-Paper-Conference.pdf#page=8) counts questions for which the retrieved set contains every required passage.

The all-support comparison with ColBERTv2 at depth five favors HippoRAG on 2Wiki but favors ColBERTv2 on HotpotQA. The mix calculation in Unit 14 uses the reported point estimates. No per-query pairing, sampling interval, deletion test or local reproduction follows from that calculation.
