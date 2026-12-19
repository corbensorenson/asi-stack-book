# Source Note: PROV-O: The PROV Ontology

| Field | Value |
|---|---|
| Source ID | `ext_w3c_prov_o_2013` |
| Source title | PROV-O: The PROV Ontology |
| Ingestion date | 2026-07-10 |
| Source version / URL | W3C Recommendation, https://www.w3.org/TR/prov-o/ |
| Citation label | W3C (2013), PROV-O: The PROV Ontology |
| Published / updated | 2013-04-30 / 2013-04-30 |
| Ingestion basis | Metadata-first intake from the cited W3C Recommendation and repository inventory; no local PROV-O graph or conformance result exists. |

## Bounded primary-source follow-up — 2026-10-11

Read [the fixed 2013 Recommendation](https://www.w3.org/TR/2013/REC-prov-o-20130430/),
§3.1 and the opening of §3.2, including Example 2: entity/activity/agent,
derivation, attribution, delegation, and expanded revision/invalidation
vocabulary. This extends the original metadata intake only for those passages,
not the complete Recommendation or qualified-relation machinery. The inference
that asserted relationships do not themselves authorize a claim transition is
the book's comparison boundary. No graph, conformance, or integrity result was
produced.

## Thesis

PROV-O is a vocabulary comparator for interoperable asserted provenance over entities, activities, agents, derivation, attribution, delegation, revision, and invalidation.

## Mechanisms

- The inventory identifies the ontology’s entity/activity/agent and provenance-relation vocabulary.
- It is routed to claim, artifact, supply-chain, and data-lifecycle provenance discussions.

## Evidence

- The note records a standard-level comparator, not a local conformance or integrity result.
- An asserted provenance graph does not by itself establish truth, completeness, integrity, authority, or safety.

## Failure Modes

- Treating recorded derivation as verified derivation.
- Treating interoperability vocabulary as an authorization or tamper-resistance control.

## Book Chapters Supported

- `evidence-states-and-claim-discipline`
- `claim-ledgers-and-belief-revision`
- `artifact-graphs-audit-logs-and-replay`
- `ai-supply-chain-integrity-and-lifecycle-provenance`
- `data-engines-continual-learning-and-unlearning`

## Claims To Add Or Update

- Use PROV-O as an external provenance vocabulary comparator while preserving receipt-faithfulness and authority boundaries.

## Open Questions

- Which provenance relations should map to the book’s residual, revocation, and evidence-review records without implying semantic truth?

## December 12, 2026 passage review

In the [dated W3C Recommendation](https://www.w3.org/TR/2013/REC-prov-o-20130430/), the starting points distinguish the inputs and products of an activity, a derivation between entities, information shared between activities, and attribution or association with an agent. Editors are Timothy Lebo, Satya Sahoo and Deborah McGuinness. Five chapter readings use those distinctions. The vocabulary supplies neither the missing case IDs nor evidence that the record is true. The 110-case example is invented.
