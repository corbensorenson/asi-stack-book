# Source Note: OpenAI Prompt Caching

| Field | Value |
|---|---|
| Source ID | `ext_openai_prompt_caching_docs_2026` |
| Source title | Prompt Caching |
| Ingestion date | 2026-07-23 |
| Source version / URL | Official documentation inspected 2026-07-23, https://developers.openai.com/api/docs/guides/prompt-caching |
| Ingestion basis | Official documentation inspected in July and checked on 2026-12-12. No service or performance run. |

## Thesis

Exact reusable prompt prefixes can avoid repeated prefill work. The provider
exposes cached and cache-write token accounting so a caller can distinguish
ordinary input from reused input, but each request still generates a new
output.

## Mechanisms

- Automatic exact-prefix matching above documented token thresholds.
- Routing hints and explicit breakpoints for improving reusable-prefix locality.
- Separate usage fields for cached reads and, on supported models, cache writes.
- Bounded retention and organization-level isolation.

## Evidence

The December 12 guide describes matching a reusable input prefix.
It gives no guarantee that continuing a session will cause a hit.
For the documented GPT-5.6 example, a 30-minute write is 1.25
times ordinary input and a 12-hour write is 2.5 times ordinary
input. Use the applicable rate once for each written token. Do
not add the full write price to an ordinary charge for that same
token. Read rates vary by model. Verify the exact schedule at use.

Compare reported cached input, writes where available, the remaining
ordinary input and the resulting output. No observed bill or request
latency is implied.

## Failure Modes

- Calling a generated response an output-cache hit when only prefill state was reused.
- Placing volatile content before the stable prefix and destroying reuse.
- Assuming cached tokens do not count toward rate limits or capacity.
- Omitting model, tokenizer, tool, image, schema, tenant, or policy identity
  from a cache-eligibility record.
- Treating provider isolation and retention text as a proof of the book's own
  implementation.

## Book Chapters Supported

- `fast-generation-architectures`
- `resource-economics-and-token-budgets`
- `context-transactions-snapshots-mounts-and-taint`

## Claims To Add Or Update

- Separate prefill-state reuse from answer reuse.
- Make provider-reported read and write meters part of the request receipt.
- Price cached input from observed usage rather than an expected hit.
- Bind reuse to the exact identity and retention contract in force.

## Open Questions

- How stable are hit rate and time-to-first-token under mixed tenants and load?
- Which request fields invalidate provider-side reuse for each model family?
- How should a downstream service share savings without misrepresenting capacity
  or rate-limit costs?
