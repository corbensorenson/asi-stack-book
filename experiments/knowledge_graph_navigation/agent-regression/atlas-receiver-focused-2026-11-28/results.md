# Focused Atlas and receiver reading retest

Four fresh sessions answered eight questions about the Atlas rule, comparator table and funnel, and the five receiver runs. The updated edition scored 23 of 24 points, up from 22. Deduplicated reading fell 31.6% overall and opens fell from 29 to 21. Both panels preserved scope and made zero unsupported numerical assertions. [Frozen protocol](protocol.md) · [Scores](scores.json)

| Panel | Previous score | Updated score | Previous opens | Updated opens | Previous deduplicated bytes | Updated deduplicated bytes |
|---|---:|---:|---:|---:|---:|---:|
| Atlas | 12/12 | 12/12 | 15 | 12 | 485,107 | 484,389 |
| Receiver | 10/12 | 11/12 | 14 | 9 | 1,419,462 | 817,582 |
| Total | 22/24 | 23/24 | 29 | 21 | 1,904,569 | 1,301,971 |

The Atlas reader opened the complete focused catalog once. Full paper opens fell from ten to four. Cumulative bytes, which count every repeated fetch, fell 46.6% from 1,607,848 to 858,636. Deduplicated bytes were nearly flat, down 0.15%. The updated reader still fetched the full paper and opened a separate 55,386-byte manuscript to locate the exact inference-unit passage. Neither fresh Atlas reader used the chapter directory or a chapter index. [Previous Atlas reads](atlas-baseline-opens.json) · [Updated Atlas reads](atlas-candidate-opens.json)

The receiver reader opened the dedicated catalog once and used its exact links for all five runs. The preceding reader reopened the mixed catalog once. Full receiver page opens fell from four to one and deduplicated reading fell 42.4%. The updated reader recovered the two availability-stratum counts from the pinned results. Both answers left out that counted HTTP response bytes include both headers and bodies, so each lost that decision point under the frozen rubric. [Previous receiver reads](receiver-baseline-opens.json) · [Updated receiver reads](receiver-candidate-opens.json) · [Receiver grades](receiver-candidate-grades.json)

The live check verified the 5,382-byte Atlas packet, the linked source extracts and Table 5, both Atlas decisions, and the complete receiver directory. Sessions used the deployed `c275139e` and `f9968be8` tested archives with gpt-6.1-sol at high reasoning effort. The receiver reader on the updated edition returned its answers in its final message. The retained file copies that message verbatim. One reviewer scored with edition labels visible. Each result comes from one matched pair per panel. [Live verification](live-verification.json) · [Offline replay](replay-suite.json)
