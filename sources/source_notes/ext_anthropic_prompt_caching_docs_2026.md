# Source Note: Anthropic Prompt Caching

| Field | Value |
|---|---|
| Source ID | `ext_anthropic_prompt_caching_docs_2026` |
| Source title | Prompt caching |
| Ingestion date | 2026-07-23 |
| Source version / URL | Official documentation inspected 2026-07-23, https://platform.claude.com/docs/en/build-with-claude/prompt-caching |
| Ingestion basis | Official documentation inspected in July and checked on 2026-12-12. No service or performance run. |

## Thesis

Stable prompt prefixes, including tools, system instructions, and prior
messages, can be written to a temporary cache and read by later requests. Cache
creation, lifetime, and reads are explicit economic objects rather than a free
side effect.

## Mechanisms

- Prefix matching with automatic or explicit cache breakpoints.
- Five-minute and one-hour cache lifetimes.
- Separate cache-creation and cache-read token accounting.
- Prewarming and lifetime refresh behavior under the documented contract.

## Evidence

The July example used a read price of 0.1 times base input. The
December 12 pricing table lists that standard multiplier and also
gives lower read multipliers for particular models. For example,
the table footnotes list 0.05 for Claude Sonnet 5.5. The five-minute
and one-hour writes in the table are 1.25 and 2 times ordinary
input respectively. Confirm model, tier, lifetime and modifiers
before applying them to an invoice.

In the multi-turn example, a single request can reuse a prefix and
write an extension. Keep creation and read counts separate. The
documentation is evidence of the contract. No local invoice or
controlled latency comparison was obtained.

## Failure Modes

- Writing expensive cache entries that are never reused.
- Setting breakpoints after volatile content.
- Treating a refreshed lifetime as source-data freshness.
- Confusing the cache lifetime with a right to retain or reuse the material.
- Generalizing provider-specific prices to a self-hosted system.

## Book Chapters Supported

- `fast-generation-architectures`
- `resource-economics-and-token-budgets`
- `context-transactions-snapshots-mounts-and-taint`

## Claims To Add Or Update

- Charge cache creation and reads separately.
- Evaluate lifetime choice against expected reuse and invalidation.
- Preserve prefix order as part of the cache identity.
- Report prewarming as paid work even when no user-visible answer is produced.

## Open Questions

- What reuse distribution makes each lifetime economical?
- How should source corrections and authority revocations override a provider
  lifetime?
- Which workload layouts preserve reuse without making prompts harder to govern?
