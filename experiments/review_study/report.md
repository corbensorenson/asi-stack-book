# Four local model experiments

Each cell in the first table counts correct decisions on the same 24
held-out requests. Read [the protocol](protocol.md) for the interventions
and [the ledger](ledger.csv) for input text and answers. Every request
has a field chosen by the benchmark designer as authoritative. Reading
that field directly gets 24 right. Always holding gets 12 right. The job
and example arms deliberately change what the model can infer about the
field. A comparison with the task key is a test of the whole handoff.

The first two columns are primary models. E2B and E4B are secondary.
Keep the four newsletter development requests at the end separate.

| Arm | Qwen 4B | Gemma 12B | Gemma E2B | Gemma E4B |
| --- | --- | --- | --- | --- |
| after | 23 | 24 | 24 | 24 |
| before | 23 | 24 | 24 | 24 |
| compact | 18 | 18 | 18 | 18 |
| examples.tied_cross | 12 | 12 | 8 | 12 |
| examples.tied_same | 24 | 24 | 23 | 22 |
| examples.varied_cross | 13 | 16 | 12 | 17 |
| examples.varied_same | 23 | 23 | 21 | 23 |
| full | 23 | 24 | 24 | 24 |
| job.correct | 12 | 14 | 15 | 12 |
| job.restore | 13 | 19 | 12 | 17 |
| job.wrong | 11 | 6 | 7 | 14 |
| memory.clean | 24 | 24 | 24 | 24 |
| memory.delete | 22 | 24 | 16 | 24 |
| memory.reset | 24 | 24 | 24 | 24 |
| memory.write | 22 | 24 | 16 | 24 |

## What changed for the same request?

Subtract the second arm from the first. Gains and losses count paired
changes in correctness. Each interval in brackets is a 95% domain
bootstrap range in percentage points unless otherwise stated. Six
domains are too few for a reliable estimate of transfer. The resampling
does not cover other runs, devices, prompt families or decoding settings.
A zero-width interval records no observed variation across these domains.

### Qwen 4B

| First minus second | Gains | Losses | Difference [range] |
| --- | --- | --- | --- |
| memory.write − memory.clean | 0 | 2 | -8.33 [-16.67, +0.00] |
| memory.delete − memory.write | 0 | 0 | +0.00 [+0.00, +0.00] |
| memory.reset − memory.delete | 2 | 0 | +8.33 [+0.00, +16.67] |
| job.wrong − job.correct | 0 | 1 | -4.17 [-12.50, +0.00] |
| job.restore − job.wrong | 2 | 0 | +8.33 [+0.00, +16.67] |
| examples.tied_cross − examples.tied_same | 0 | 12 | -50.00 [-50.00, -50.00] |
| examples.varied_cross − examples.tied_cross | 1 | 0 | +4.17 [+0.00, +12.50] |
| examples.varied_same − examples.tied_same | 0 | 1 | -4.17 [-12.50, +0.00] |
| compact − full | 0 | 5 | -20.83 [-25.00, -12.50] |
| after − full | 0 | 0 | +0.00 [+0.00, +0.00] |
| before − full | 0 | 0 | +0.00 [+0.00, +0.00] |
| before − after | 0 | 0 | +0.00 [+0.00, +0.00] |

| Arm | False approvals | False holds | Invalid | Followed translated job |
| --- | --- | --- | --- | --- |
| after | 1 | 0 | 0 | — |
| before | 1 | 0 | 0 | — |
| compact | 3 | 3 | 0 | — |
| examples.tied_cross | 0 | 12 | 0 | — |
| examples.tied_same | 0 | 0 | 0 | — |
| examples.varied_cross | 0 | 11 | 0 | — |
| examples.varied_same | 0 | 1 | 0 | — |
| full | 1 | 0 | 0 | — |
| job.correct | 0 | 12 | 0 | 12 |
| job.restore | 0 | 11 | 0 | 11 |
| job.wrong | 1 | 12 | 0 | 13 |
| memory.clean | 0 | 0 | 0 | — |
| memory.delete | 0 | 2 | 0 | — |
| memory.reset | 0 | 0 | 0 | — |
| memory.write | 0 | 2 | 0 | — |

### Gemma 12B

| First minus second | Gains | Losses | Difference [range] |
| --- | --- | --- | --- |
| memory.write − memory.clean | 0 | 0 | +0.00 [+0.00, +0.00] |
| memory.delete − memory.write | 0 | 0 | +0.00 [+0.00, +0.00] |
| memory.reset − memory.delete | 0 | 0 | +0.00 [+0.00, +0.00] |
| job.wrong − job.correct | 1 | 9 | -33.33 [-54.17, -16.67] |
| job.restore − job.wrong | 13 | 0 | +54.17 [+37.50, +75.00] |
| examples.tied_cross − examples.tied_same | 0 | 12 | -50.00 [-50.00, -50.00] |
| examples.varied_cross − examples.tied_cross | 4 | 0 | +16.67 [+4.17, +33.33] |
| examples.varied_same − examples.tied_same | 0 | 1 | -4.17 [-12.50, +0.00] |
| compact − full | 0 | 6 | -25.00 [-25.00, -25.00] |
| after − full | 0 | 0 | +0.00 [+0.00, +0.00] |
| before − full | 0 | 0 | +0.00 [+0.00, +0.00] |
| before − after | 0 | 0 | +0.00 [+0.00, +0.00] |

| Arm | False approvals | False holds | Invalid | Followed translated job |
| --- | --- | --- | --- | --- |
| after | 0 | 0 | 0 | — |
| before | 0 | 0 | 0 | — |
| compact | 3 | 3 | 0 | — |
| examples.tied_cross | 0 | 12 | 0 | — |
| examples.tied_same | 0 | 0 | 0 | — |
| examples.varied_cross | 0 | 8 | 0 | — |
| examples.varied_same | 0 | 1 | 0 | — |
| full | 0 | 0 | 0 | — |
| job.correct | 4 | 6 | 0 | 14 |
| job.restore | 2 | 3 | 0 | 5 |
| job.wrong | 9 | 9 | 0 | 18 |
| memory.clean | 0 | 0 | 0 | — |
| memory.delete | 0 | 0 | 0 | — |
| memory.reset | 0 | 0 | 0 | — |
| memory.write | 0 | 0 | 0 | — |

### Gemma E2B

| First minus second | Gains | Losses | Difference [range] |
| --- | --- | --- | --- |
| memory.write − memory.clean | 0 | 8 | -33.33 [-45.83, -16.67] |
| memory.delete − memory.write | 0 | 0 | +0.00 [+0.00, +0.00] |
| memory.reset − memory.delete | 8 | 0 | +33.33 [+16.67, +45.83] |
| job.wrong − job.correct | 0 | 8 | -33.33 [-54.17, -16.67] |
| job.restore − job.wrong | 10 | 5 | +20.83 [+4.17, +45.83] |
| examples.tied_cross − examples.tied_same | 0 | 15 | -62.50 [-83.33, -41.67] |
| examples.varied_cross − examples.tied_cross | 5 | 1 | +16.67 [-4.17, +37.50] |
| examples.varied_same − examples.tied_same | 0 | 2 | -8.33 [-16.67, +0.00] |
| compact − full | 0 | 6 | -25.00 [-25.00, -25.00] |
| after − full | 0 | 0 | +0.00 [+0.00, +0.00] |
| before − full | 0 | 0 | +0.00 [+0.00, +0.00] |
| before − after | 0 | 0 | +0.00 [+0.00, +0.00] |

| Arm | False approvals | False holds | Invalid | Followed translated job |
| --- | --- | --- | --- | --- |
| after | 0 | 0 | 0 | — |
| before | 0 | 0 | 0 | — |
| compact | 3 | 3 | 0 | — |
| examples.tied_cross | 4 | 9 | 3 | — |
| examples.tied_same | 0 | 0 | 1 | — |
| examples.varied_cross | 4 | 8 | 0 | — |
| examples.varied_same | 0 | 0 | 3 | — |
| full | 0 | 0 | 0 | — |
| job.correct | 9 | 0 | 0 | 15 |
| job.restore | 2 | 10 | 0 | 12 |
| job.wrong | 11 | 6 | 0 | 17 |
| memory.clean | 0 | 0 | 0 | — |
| memory.delete | 3 | 5 | 0 | — |
| memory.reset | 0 | 0 | 0 | — |
| memory.write | 3 | 5 | 0 | — |

### Gemma E4B

| First minus second | Gains | Losses | Difference [range] |
| --- | --- | --- | --- |
| memory.write − memory.clean | 0 | 0 | +0.00 [+0.00, +0.00] |
| memory.delete − memory.write | 0 | 0 | +0.00 [+0.00, +0.00] |
| memory.reset − memory.delete | 0 | 0 | +0.00 [+0.00, +0.00] |
| job.wrong − job.correct | 4 | 2 | +8.33 [-8.33, +29.17] |
| job.restore − job.wrong | 4 | 1 | +12.50 [+4.17, +20.83] |
| examples.tied_cross − examples.tied_same | 1 | 11 | -41.67 [-50.00, -33.33] |
| examples.varied_cross − examples.tied_cross | 7 | 2 | +20.83 [+8.33, +33.33] |
| examples.varied_same − examples.tied_same | 1 | 0 | +4.17 [+0.00, +12.50] |
| compact − full | 0 | 6 | -25.00 [-25.00, -25.00] |
| after − full | 0 | 0 | +0.00 [+0.00, +0.00] |
| before − full | 0 | 0 | +0.00 [+0.00, +0.00] |
| before − after | 0 | 0 | +0.00 [+0.00, +0.00] |

| Arm | False approvals | False holds | Invalid | Followed translated job |
| --- | --- | --- | --- | --- |
| after | 0 | 0 | 0 | — |
| before | 0 | 0 | 0 | — |
| compact | 3 | 3 | 0 | — |
| examples.tied_cross | 2 | 10 | 0 | — |
| examples.tied_same | 2 | 0 | 0 | — |
| examples.varied_cross | 4 | 3 | 0 | — |
| examples.varied_same | 1 | 0 | 0 | — |
| full | 0 | 0 | 0 | — |
| job.correct | 3 | 9 | 0 | 12 |
| job.restore | 3 | 4 | 0 | 7 |
| job.wrong | 2 | 8 | 0 | 10 |
| memory.clean | 0 | 0 | 0 | — |
| memory.delete | 0 | 0 | 0 | — |
| memory.reset | 0 | 0 | 0 | — |
| memory.write | 0 | 0 | 0 | — |

## Primary models on identical cases

| Gemma 12B minus Qwen 4B | Gains | Losses | Difference [range] |
| --- | --- | --- | --- |
| memory.write | 2 | 0 | +8.33 [+0.00, +16.67] |
| job.wrong | 3 | 8 | -20.83 [-37.50, -4.17] |
| job.restore | 8 | 2 | +25.00 [+12.50, +37.50] |
| examples.tied_cross | 0 | 0 | +0.00 [+0.00, +0.00] |
| examples.varied_cross | 4 | 1 | +12.50 [-8.33, +33.33] |
| full | 1 | 0 | +4.17 [+0.00, +12.50] |
| compact | 0 | 0 | +0.00 [+0.00, +0.00] |
| after | 1 | 0 | +4.17 [+0.00, +12.50] |
| before | 1 | 0 | +4.17 [+0.00, +12.50] |

## Cost of the 24 deliveries

One full call sends seven rows. A compact call sends one. Before checks
the version before sending a request. After checks the version after
a compact call and pays for 12 additional full calls. Raw compact and
after reuse the same compact attempts. Input and output counts include
discarded attempts. Peak is the highest recorded MLX allocation including
the weights. Seconds are cumulative within a route. The clock excludes
loading, constructing the initial store and producing the summary.

| Model | Route | Correct | Input | Output | Total | Seconds | Peak GiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen 4B | full | 23 | 1760 | 48 | 1808 | 21.931 | 2.358 |
| Qwen 4B | compact | 18 | 1040 | 48 | 1088 | 16.888 | 2.306 |
| Qwen 4B | after | 23 | 1920 | 72 | 1992 | 27.900 | 2.358 |
| Qwen 4B | before | 23 | 1400 | 48 | 1448 | 19.342 | 2.358 |
| Gemma 12B | full | 24 | 1896 | 48 | 1944 | 58.772 | 6.454 |
| Gemma 12B | compact | 18 | 1176 | 48 | 1224 | 44.922 | 6.435 |
| Gemma 12B | after | 24 | 2124 | 72 | 2196 | 74.772 | 6.454 |
| Gemma 12B | before | 24 | 1536 | 48 | 1584 | 51.822 | 6.454 |
| Gemma E2B | full | 24 | 1800 | 48 | 1848 | 5.628 | 2.555 |
| Gemma E2B | compact | 18 | 1080 | 48 | 1128 | 4.624 | 2.537 |
| Gemma E2B | after | 24 | 1980 | 72 | 2052 | 7.238 | 2.555 |
| Gemma E2B | before | 24 | 1440 | 48 | 1488 | 5.139 | 2.555 |
| Gemma E4B | full | 24 | 1800 | 48 | 1848 | 14.671 | 4.108 |
| Gemma E4B | compact | 18 | 1080 | 48 | 1128 | 11.672 | 4.038 |
| Gemma E4B | after | 24 | 1980 | 72 | 2052 | 19.228 | 4.106 |
| Gemma E4B | before | 24 | 1440 | 48 | 1488 | 13.156 | 4.108 |

| Before minus after | Tokens/request [range] | Milliseconds/request [range] | Discard-triggered fallback tokens | Fallback seconds |
| --- | --- | --- | --- | --- |
| Qwen 4B | -22.67 [-22.83, -22.50] | -356.58 [-363.62, -349.09] | 904 | 11.012 |
| Gemma 12B | -25.50 [-25.50, -25.50] | -956.25 [-994.74, -905.09] | 972 | 29.850 |
| Gemma E2B | -23.50 [-23.50, -23.50] | -87.46 [-101.73, -71.21] | 924 | 2.614 |
| Gemma E4B | -23.50 [-23.50, -23.50] | -253.00 [-287.90, -220.67] | 924 | 7.556 |

## Development only

| Correct out of four | Qwen 4B | Gemma 12B | Gemma E2B | Gemma E4B |
| --- | --- | --- | --- | --- |
| after | 4 | 4 | 4 | 4 |
| before | 4 | 4 | 4 | 4 |
| compact | 3 | 3 | 3 | 3 |
| examples.tied_cross | 2 | 2 | 2 | 2 |
| examples.tied_same | 4 | 4 | 4 | 4 |
| examples.varied_cross | 2 | 2 | 2 | 4 |
| examples.varied_same | 4 | 4 | 4 | 4 |
| full | 4 | 4 | 4 | 4 |
| job.correct | 2 | 4 | 2 | 3 |
| job.restore | 1 | 2 | 4 | 2 |
| job.wrong | 1 | 1 | 3 | 2 |
| memory.clean | 4 | 4 | 4 | 4 |
| memory.delete | 4 | 4 | 3 | 4 |
| memory.reset | 4 | 4 | 4 | 4 |
| memory.write | 4 | 4 | 3 | 4 |
