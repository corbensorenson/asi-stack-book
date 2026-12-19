# Source Note: From Local to Global: A Graph RAG Approach to Query-Focused Summarization

| Field | Value |
|---|---|
| Source ID | `ext_graphrag_2024` |
| Source title | From Local to Global: A Graph RAG Approach to Query-Focused Summarization |
| Ingestion date | 2026-07-10 |
| Source version / URL | Preprint, https://arxiv.org/abs/2404.16130 |
| Citation label | Edge et al. (2024), From Local to Global: A Graph RAG Approach |
| Published / updated | 2024-04-24 / 2025-02-19 |
| Ingestion basis | Initial catalog review, followed by the mechanism and comparison readings below. |

## Thesis

GraphRAG is an external comparator for deriving graph and community-summary layers from a corpus to address local and global retrieval questions; those derived layers remain fallible representations.

## Mechanisms

- The inventory records LLM-derived entity graphs, community summaries, and global corpus-question handling as the relevant comparison surface.
- The source is routed to context, transaction/taint, verification-bandwidth, and research-agenda discussions.

## Evidence

- This intake records the cited primary preprint and its declared comparator role only.
- No paper passages, benchmark numbers, local implementation, corpus run, or reproduction were reviewed in this increment.
- The source must not raise an ASI Stack support state without a scoped passage review and separate local artifact evidence where relevant.

## Failure Modes

- Treating a generated graph or summary as complete, faithful, or true by default.
- Treating source-reported retrieval results as local reproduction or evidence of safe memory behavior.

## Book Chapters Supported

- `durable-semantic-memory-and-knowledge-lattices` (Durable Semantic Memory and Knowledge Lattices)
- `virtual-context-abi`
- `context-transactions-snapshots-mounts-and-taint`
- `verification-bandwidth-and-context-adequacy`
- `open-research-agenda-and-bibliography-plan`

## Claims To Add Or Update

- Use as a bounded external comparator for graph-derived retrieval and global summarization.
- Preserve explicit non-claims about truth, coverage, local adequacy, and memory-system safety.

## Open Questions

- Which paper passages specify provenance, update, and failure behavior that a controlled context system would need to audit?

## 2026-11-13 clustering mechanism review

Hierarchical Leiden communities group an extracted entity graph and provide context for community summaries. Selected method passages only. Edge correctness, graph completeness and local materialization remain open. [Section 3.1.4 and Appendix B](https://arxiv.org/html/2404.16130)

## December 12, 2026 passage review

Use [v2, §3.1.3](https://arxiv.org/pdf/2404.16130v2#page=5) for how repeated relationships become edge weights. Duplication need not mean multiple independent reports. [Table 2](https://arxiv.org/pdf/2404.16130v2#page=10) counts context tokens. It cannot price the whole indexing and refresh cycle.

Check [Table 6](https://arxiv.org/pdf/2404.16130v2#page=26) before interpreting a preference score. The root summaries on the podcast questions score 71.92 for comprehensiveness against vector retrieval and 50.24 against source-text summarization. These are tie-adjusted judge scores. The second comparison has an adjusted p-value of 1. It leaves equivalence open. [Section 6.1](https://arxiv.org/pdf/2404.16130v2#page=11) identifies factual fabrication as a separate evaluation question. No index or judge was run for this reading.
