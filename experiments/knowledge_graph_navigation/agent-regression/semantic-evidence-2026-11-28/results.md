# Held-out evidence correction and scope comparison

Both editions scored 24 of 24 points on eight fresh questions, with full credit for decisions, exact citations and scope. Unsupported numerical assertions were zero in both editions. Deduplicated reading fell 24.6% overall, with 26 opens in each edition. [Frozen protocol](protocol.md) · [Scores](scores.json)

| Panel | Previous score | Updated score | Previous opens | Updated opens | Previous deduplicated bytes | Updated deduplicated bytes |
|---|---:|---:|---:|---:|---:|---:|
| Atlas | 12/12 | 12/12 | 15 | 14 | 909,350 | 977,240 |
| Receiver | 12/12 | 12/12 | 11 | 12 | 839,867 | 342,386 |
| Total | 24/24 | 24/24 | 26 | 26 | 1,749,217 | 1,319,626 |

The Atlas reader made fewer full-page opens, four down from seven, and opened both the chapter directory and chapter index for additional context. Deduplicated bytes rose 7.5% in that panel. The receiver reader skipped the 502,064-byte full study page and obtained the availability result from the exact run export. It reopened the mixed catalog twice. Receiver deduplicated bytes fell 59.2%. No reader opened a replay ZIP. [Atlas journals](atlas-baseline-opens.json) · [Updated Atlas journal](atlas-candidate-opens.json) · [Receiver journals](receiver-baseline-opens.json) · [Updated receiver journal](receiver-candidate-opens.json)

A separate live check confirmed the direct correction from the historical Atlas export, run-specific measurement limits, the featured receiver run’s scope, and the exact retained receiver result digest. The prior catalog ranked the superseded record first for the exploratory context-buying question. The updated catalog ranked the correction first and still ranked the historical record first for an E16 lookup. The public semantic review matched the contributor command at the two pinned Git revisions and reported six changed authored records. [Live checks and diagnostic queries](live-verification.json)

Four fresh Codex CLI 0.171.0-alpha.13 sessions used gpt-6.1-sol at high reasoning effort. The preceding tested archive was `5cde0fc1`; the verified update was `9638855d`. Each panel had one matched pair, and one reviewer graded with edition labels visible. The harness counts distinct uncompressed payloads per session. The split by panel matters for interpreting the overall change. [Tested archive identities](suite.json) · [Offline replay](replay-suite.json)
