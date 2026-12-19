# Source Note: vAttention

| Field | Value |
|---|---|
| Source ID | `ext_vattention_2025` |
| Source title | vAttention: Dynamic Memory Management for Serving LLMs without PagedAttention |
| Ingestion date | 2026-07-23 |
| Source version / URL | arXiv:2405.04437v3 / ASPLOS 2025, https://arxiv.org/abs/2405.04437v3 |
| Ingestion basis | July abstract review. Selected primary passages checked on 2026-12-12. No local run. |

## Thesis

vAttention is the required counterpoint to treating a non-contiguous KV layout
as the universal answer. It decouples virtual and physical GPU memory while
preserving contiguous KV virtual addresses.

## Mechanisms

- Reserve contiguous virtual address space for KV state.
- Dynamically map physical GPU memory with CUDA virtual-memory APIs.
- Mitigate physical fragmentation without changing the virtual KV layout.
- Preserve compatibility with multiple attention kernels.
- Add LLM-specific mitigations for CUDA virtual-memory limitations.

## Evidence

[Figure 12 and §7.6.1, p. 12](https://arxiv.org/pdf/2405.04437v3#page=12)
compare synchronous allocation with overlapping allocation and
computation on Llama 3 8B at batch size 32. The authors describe
latency spikes of 5–15 ms with synchronous allocation. The caption
gives 4K–8K context while the text specifies 2K–3K prefill tokens
per request. The [conference copy](https://apanwariisc.github.io/publications/asplos-2025-vattention/vattention-asplos25.pdf#page=12)
also has both ranges. They could describe different stages. Check
initial lengths and context at each timed step before treating this
as a matched workload.

Section 7.6.2 discusses reusing pages left by prior requests.
Measure the occupied memory over time as well as calls avoided.
A comparison of allocation schedules leaves the choice of attention
kernel open.

## Failure Modes

- Assuming OS-inspired block paging is always lower overhead.
- Ignoring kernel compatibility and virtual-memory API costs.
- Comparing one kernel/layout pair to another without matched serving policy.
- Treating lower fragmentation as model-quality evidence.

## Book Chapters Supported

- `fast-generation-architectures`
- `resource-economics-and-token-budgets`

## Claims To Add Or Update

- Keep contiguous-virtual and non-contiguous-block KV designs as live
  alternatives.
- Require kernel/layout/framework identity in every cache result.
- Prevent PagedAttention from becoming an unquestioned architectural default.

## Open Questions

- How do both designs behave under host or SSD spill?
- Which API and kernel combinations remain portable beyond CUDA?
- What isolation and stale-page checks are required for shared KV state?
