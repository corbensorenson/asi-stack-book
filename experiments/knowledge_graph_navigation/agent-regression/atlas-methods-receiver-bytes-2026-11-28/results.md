# Atlas methods and receiver byte-accounting retest

Both editions scored 24 of 24 on eight fresh questions, including exact citations and scope. Unsupported numerical assertions were zero. The update used 19 opens instead of 31, and 12.9% fewer deduplicated bytes overall. [Frozen protocol](protocol.md) · [Scores](scores.json) · [Live verification](live-verification.json)

| Panel | Previous score | Updated score | Previous opens | Updated opens | Previous deduplicated bytes | Updated deduplicated bytes |
|---|---:|---:|---:|---:|---:|---:|
| Atlas | 12/12 | 12/12 | 15 | 4 | 474,460 | 296,311 |
| Receiver | 12/12 | 12/12 | 16 | 15 | 904,999 | 905,387 |
| Total | 24/24 | 24/24 | 31 | 19 | 1,379,459 | 1,201,698 |

The previous Atlas reader opened the complete paper nine times across six HTML and three Markdown opens. The updated reader made zero full-paper opens. It used the homepage, Atlas catalog, methods packet and decision packet. It cited the exact paper sections from the packets. Atlas deduplicated bytes fell 37.5%. Bytes counting each open fell 75.5%. [Previous Atlas journal](atlas-baseline-opens.json) · [Updated Atlas journal](atlas-candidate-opens.json)

Both receiver answers explicitly counted HTTP response headers and bodies at each hop. The updated run packet now says so beside the 2,033-byte result. Its original result digest matched on readback. Both sessions also opened the pinned protocol and repeatedly inspected the retained result for the separate control and request-count questions. Receiver deduplicated bytes rose by 388 and repeated-fetch cost fell 5.6%. [Previous receiver journal](receiver-baseline-opens.json) · [Updated receiver journal](receiver-candidate-opens.json)

The four fresh Codex CLI sessions used gpt-6.1-sol at high reasoning effort and tested archives for `f9968be8` and `7fc256f7`. Each panel had one matched pair. One reviewer scored the frozen rubric with edition labels visible. The byte figures are uncompressed payload measurements from the reader harness. [Tested archive identities](suite.json) · [Offline replay](replay-suite.json)
