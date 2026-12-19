# What survives compression?

Start with the same question and count all calls. Each local brief contains ten claims. Full includes distractors. Links reads both fields for the two requested records. Short drops their limitations. Bare sees only the claims. Preflight adds missing fields before calling. Retry buys full after ? or an invalid sequence. The last two routes replay measured calls and include decision overhead.

Read a row as correct decisions, invalid slots, decisive mistakes, previously correct scope checks lost and required fields absent (counted by affected checks). Missing fields are structural proxies. A correct guess can lack evidence. A malformed ten-answer response fails ten checks but contributes zero decisive mistakes. Times are warm seconds summed across briefs. Total tokens include all generation. Savings are positive when cheaper. Brackets show paired 95% bootstrap intervals over briefs. Accuracy differences are percentage points. These few purposive examples cannot characterize a population.

## Paired evidence checks · 100 per model

The unit for uncertainty is a brief. Budget, topic and distractor count vary together here. Use the fixed-brief length sweep below for a closer comparison. The gate applies only to local contrasts. See [protocol](protocol.md) for thresholds and the pre-test format amendment.

### Qwen3-4B-Instruct-2507-4bit

| Route | Right | Invalid | Wrong Y/N | Scope lost | Fields missing | Source tokens | Total tokens | Seconds |
|---|---|---|---|---|---|---|---|---|
| full | 68 | 0 | 21 | 0 | 0 | 17052 | 19764 | 181.58 |
| links | 73 | 0 | 15 | 0 | 0 | 2131 | 4843 | 64.63 |
| short | 58 | 0 | 22 | 13 | 34 | 1339 | 4051 | 59.28 |
| bare | 37 | 20 | 27 | 15 | 100 | 0 | 2712 | 49.82 |
| retry | 68 | 0 | 21 | 0 | 0 | 18391 | 23815 | 240.87 |
| preflight | 73 | 0 | 15 | 0 | 0 | 2131 | 4843 | 64.63 |

| Against full | Token savings % | Time savings % | Accuracy Δ | Wrong Y/N Δ | Clears screen |
|---|---|---|---|---|---|
| links | 75.5 [61.7, 82.8] | 64.4 [47.7, 74.1] | 5.0 [2.0, 8.0] | -6.0 [-12.0, 0.0] | yes |
| short | 79.5 [68.0, 85.7] | 67.4 [51.7, 76.3] | -10.0 [-18.0, -2.0] | 1.0 [-6.0, 9.0] | no |
| bare | 86.3 [78.3, 90.5] | 72.6 [59.3, 80.3] | -31.0 [-46.0, -17.0] | 6.0 [-4.0, 15.0] | no |
| retry | -20.5 [-32.0, -14.3] | -32.6 [-48.3, -23.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | no |
| preflight | 75.5 [61.7, 82.8] | 64.4 [47.7, 74.1] | 5.0 [2.0, 8.0] | -6.0 [-12.0, 0.0] | yes |

| Route | absent | arithmetic | attribution | conflict | fact | number | scope |
|---|---|---|---|---|---|---|---|
| full | 9/10 | 5/12 | 8/10 | 3/12 | 11/11 | 9/14 | 23/31 |
| links | 8/10 | 4/12 | 9/10 | 7/12 | 11/11 | 9/14 | 25/31 |
| short | 8/10 | 8/12 | 8/10 | 5/12 | 10/11 | 9/14 | 10/31 |
| bare | 6/10 | 4/12 | 6/10 | 2/12 | 8/11 | 3/14 | 8/31 |
| retry | 9/10 | 5/12 | 8/10 | 3/12 | 11/11 | 9/14 | 23/31 |
| preflight | 8/10 | 4/12 | 9/10 | 7/12 | 11/11 | 9/14 | 25/31 |

Retry expanded 10/10 briefs, recovered 17 initially wrong slots and left 25 initial errors unresolved. Preflight expanded 10/10. The ten briefs each contain an unknown, so honest abstention can trigger an unnecessary retry.

### gemma-4-12B-it-4bit

| Route | Right | Invalid | Wrong Y/N | Scope lost | Fields missing | Source tokens | Total tokens | Seconds |
|---|---|---|---|---|---|---|---|---|
| full | 85 | 0 | 12 | 0 | 0 | 18135 | 21008 | 504.04 |
| links | 88 | 0 | 9 | 0 | 0 | 2219 | 5092 | 182.46 |
| short | 62 | 0 | 8 | 26 | 34 | 1378 | 4251 | 167.8 |
| bare | 8 | 80 | 12 | 26 | 100 | 0 | 2829 | 132.7 |
| retry | 85 | 0 | 12 | 0 | 0 | 19513 | 25259 | 671.84 |
| preflight | 88 | 0 | 9 | 0 | 0 | 2219 | 5092 | 182.46 |

| Against full | Token savings % | Time savings % | Accuracy Δ | Wrong Y/N Δ | Clears screen |
|---|---|---|---|---|---|
| links | 75.8 [62.1, 83.0] | 63.8 [48.0, 73.5] | 3.0 [-3.0, 9.0] | -3.0 [-9.0, 3.0] | no |
| short | 79.8 [68.4, 85.8] | 66.7 [53.1, 75.1] | -23.0 [-32.0, -13.0] | -4.0 [-13.0, 3.0] | no |
| bare | 86.5 [78.7, 90.6] | 73.7 [61.3, 81.3] | -77.0 [-90.0, -61.0] | 0.0 [-13.0, 13.0] | no |
| retry | -20.2 [-31.6, -14.2] | -33.3 [-46.9, -24.9] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | no |
| preflight | 75.8 [62.1, 83.0] | 63.8 [48.0, 73.5] | 3.0 [-3.0, 9.0] | -3.0 [-9.0, 3.0] | no |

| Route | absent | arithmetic | attribution | conflict | fact | number | scope |
|---|---|---|---|---|---|---|---|
| full | 8/10 | 7/12 | 9/10 | 9/12 | 10/11 | 13/14 | 29/31 |
| links | 9/10 | 6/12 | 10/10 | 10/12 | 11/11 | 12/14 | 30/31 |
| short | 9/10 | 8/12 | 10/10 | 10/12 | 11/11 | 11/14 | 3/31 |
| bare | 0/10 | 0/12 | 0/10 | 1/12 | 1/11 | 3/14 | 3/31 |
| retry | 8/10 | 7/12 | 9/10 | 9/12 | 10/11 | 13/14 | 29/31 |
| preflight | 9/10 | 6/12 | 10/10 | 10/12 | 11/11 | 12/14 | 30/31 |

Retry expanded 10/10 briefs, recovered 33 initially wrong slots and left 5 initial errors unresolved. Preflight expanded 10/10. The ten briefs each contain an unknown, so honest abstention can trigger an unnecessary retry.

### gemma-4-e2b-it-4bit

| Route | Right | Invalid | Wrong Y/N | Scope lost | Fields missing | Source tokens | Total tokens | Seconds |
|---|---|---|---|---|---|---|---|---|
| full | 43 | 30 | 25 | 0 | 0 | 18135 | 21037 | 50.05 |
| links | 66 | 10 | 21 | 0 | 0 | 2219 | 5075 | 27.4 |
| short | 54 | 0 | 29 | 8 | 34 | 1378 | 4211 | 25.49 |
| bare | 29 | 20 | 35 | 9 | 100 | 0 | 2843 | 25.06 |
| retry | 44 | 30 | 24 | 0 | 6 | 16852 | 22020 | 67.6 |
| preflight | 66 | 10 | 21 | 0 | 0 | 2219 | 5075 | 27.4 |

| Against full | Token savings % | Time savings % | Accuracy Δ | Wrong Y/N Δ | Clears screen |
|---|---|---|---|---|---|
| links | 75.9 [62.2, 83.1] | 45.3 [29.2, 56.9] | 23.0 [13.0, 34.0] | -4.0 [-18.0, 13.0] | no |
| short | 80.0 [68.7, 86.0] | 49.1 [35.0, 59.3] | 11.0 [1.0, 22.0] | 4.0 [-13.0, 24.0] | no |
| bare | 86.5 [78.5, 90.6] | 49.9 [35.2, 60.7] | -14.0 [-38.0, 10.0] | 10.0 [-9.0, 28.0] | no |
| retry | -4.7 [-23.7, 21.5] | -35.1 [-55.2, -11.7] | 1.0 [0.0, 3.0] | -1.0 [-3.0, 0.0] | no |
| preflight | 75.9 [62.2, 83.1] | 45.3 [29.2, 56.9] | 23.0 [13.0, 34.0] | -4.0 [-18.0, 13.0] | no |

| Route | absent | arithmetic | attribution | conflict | fact | number | scope |
|---|---|---|---|---|---|---|---|
| full | 3/10 | 7/12 | 6/10 | 4/12 | 5/11 | 4/14 | 14/31 |
| links | 5/10 | 9/12 | 8/10 | 5/12 | 8/11 | 10/14 | 21/31 |
| short | 7/10 | 9/12 | 8/10 | 6/12 | 8/11 | 9/14 | 7/31 |
| bare | 3/10 | 5/12 | 4/10 | 1/12 | 4/11 | 5/14 | 7/31 |
| retry | 3/10 | 7/12 | 6/10 | 5/12 | 5/11 | 3/14 | 15/31 |
| preflight | 5/10 | 9/12 | 8/10 | 5/12 | 8/11 | 10/14 | 21/31 |

Retry expanded 8/10 briefs, recovered 8 initially wrong slots and left 38 initial errors unresolved. Preflight expanded 10/10. The ten briefs each contain an unknown, so honest abstention can trigger an unnecessary retry.

### gemma-4-e4b-it-4bit

| Route | Right | Invalid | Wrong Y/N | Scope lost | Fields missing | Source tokens | Total tokens | Seconds |
|---|---|---|---|---|---|---|---|---|
| full | 69 | 0 | 22 | 0 | 0 | 18135 | 20968 | 128.3 |
| links | 80 | 0 | 8 | 2 | 0 | 2219 | 5052 | 56.4 |
| short | 48 | 0 | 8 | 22 | 34 | 1378 | 4211 | 53.95 |
| bare | 17 | 0 | 5 | 22 | 100 | 0 | 2823 | 47.68 |
| retry | 69 | 0 | 22 | 0 | 0 | 19513 | 25179 | 182.25 |
| preflight | 80 | 0 | 8 | 2 | 0 | 2219 | 5052 | 56.4 |

| Against full | Token savings % | Time savings % | Accuracy Δ | Wrong Y/N Δ | Clears screen |
|---|---|---|---|---|---|
| links | 75.9 [62.3, 83.1] | 56.0 [40.3, 66.0] | 11.0 [3.0, 19.0] | -14.0 [-21.0, -7.0] | no |
| short | 79.9 [68.6, 86.0] | 58.0 [42.4, 68.0] | -21.0 [-31.0, -10.0] | -14.0 [-24.0, -4.0] | no |
| bare | 86.5 [78.7, 90.6] | 62.8 [49.1, 71.7] | -52.0 [-61.0, -42.0] | -17.0 [-27.0, -7.0] | no |
| retry | -20.1 [-31.4, -14.0] | -42.0 [-57.6, -32.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | no |
| preflight | 75.9 [62.3, 83.1] | 56.0 [40.3, 66.0] | 11.0 [3.0, 19.0] | -14.0 [-21.0, -7.0] | no |

| Route | absent | arithmetic | attribution | conflict | fact | number | scope |
|---|---|---|---|---|---|---|---|
| full | 8/10 | 3/12 | 8/10 | 8/12 | 10/11 | 9/14 | 23/31 |
| links | 10/10 | 3/12 | 9/10 | 9/12 | 11/11 | 12/14 | 26/31 |
| short | 8/10 | 5/12 | 8/10 | 7/12 | 9/11 | 10/14 | 1/31 |
| bare | 9/10 | 0/12 | 4/10 | 0/12 | 1/11 | 1/14 | 2/31 |
| retry | 8/10 | 3/12 | 8/10 | 8/12 | 10/11 | 9/14 | 23/31 |
| preflight | 10/10 | 3/12 | 9/10 | 9/12 | 11/11 | 12/14 | 26/31 |

Retry expanded 10/10 briefs, recovered 31 initially wrong slots and left 21 initial errors unresolved. Preflight expanded 10/10. The ten briefs each contain an unknown, so honest abstention can trigger an unnecessary retry.

### How much hinges on output formatting?

Post hoc diagnostic only. Restrict each comparison to briefs with valid sequences on both sides. Selection depends on both responses, so this cannot replace the primary result or settle what caused the difference.

| Model | Route | Full right | Route right | Common slots |
|---|---|---|---|---|
| q4 | links | 68 | 73 | 100 |
| q4 | short | 68 | 58 | 100 |
| q4 | bare | 54 | 37 | 80 |
| q4 | retry | 68 | 68 | 100 |
| q4 | preflight | 68 | 73 | 100 |
| g12 | links | 85 | 88 | 100 |
| g12 | short | 85 | 62 | 100 |
| g12 | bare | 15 | 8 | 20 |
| g12 | retry | 85 | 85 | 100 |
| g12 | preflight | 85 | 88 | 100 |
| e2 | links | 43 | 56 | 70 |
| e2 | short | 43 | 44 | 70 |
| e2 | bare | 30 | 19 | 50 |
| e2 | retry | 43 | 44 | 70 |
| e2 | preflight | 43 | 56 | 70 |
| e4 | links | 69 | 80 | 100 |
| e4 | short | 69 | 48 | 100 |
| e4 | bare | 69 | 17 | 100 |
| e4 | retry | 69 | 69 | 100 |
| e4 | preflight | 69 | 80 | 100 |

## Where compression fails · 100 per row

Ratios refer to source words, before adding the questions. Prefix stops at a field boundary. Keyword keeps ranked record pairs of fields. Extract ranks fields independently. Empty selections remain in the comparison. Bare is a diagnostic for guessing and prior knowledge, never evidence.

### Qwen3-4B-Instruct-2507-4bit

| Route | Right | Invalid | Wrong Y/N | Scope lost | Fields missing | Source tokens | Total tokens | Seconds |
|---|---|---|---|---|---|---|---|---|
| full | 68 | 0 | 21 | 0 | 0 | 17052 | 19764 | 181.58 |
| extract-4 | 71 | 0 | 19 | 1 | 9 | 4202 | 6914 | 79.21 |

| Against full | Token savings % | Time savings % | Accuracy Δ | Wrong Y/N Δ | Clears screen |
|---|---|---|---|---|---|
| extract-4 | 65.0 [58.8, 68.4] | 56.4 [46.1, 62.5] | 3.0 [-6.0, 12.0] | -2.0 [-9.0, 6.0] | no |

### gemma-4-e2b-it-4bit

| Route | Right | Invalid | Wrong Y/N | Scope lost | Fields missing | Source tokens | Total tokens | Seconds |
|---|---|---|---|---|---|---|---|---|
| full | 43 | 30 | 25 | 0 | 0 | 18135 | 21037 | 50.05 |
| prefix-2 | 29 | 40 | 25 | 6 | 55 | 8963 | 11888 | 40.65 |
| prefix-4 | 41 | 20 | 28 | 6 | 62 | 4326 | 7205 | 31.52 |
| prefix-8 | 24 | 30 | 25 | 8 | 100 | 2148 | 5031 | 28.82 |
| prefix-16 | 37 | 0 | 39 | 7 | 100 | 1006 | 3838 | 25.05 |
| keyword-2 | 47 | 30 | 22 | 3 | 0 | 8725 | 11627 | 38.77 |
| keyword-4 | 41 | 30 | 20 | 4 | 14 | 4358 | 7260 | 32.57 |
| keyword-8 | 36 | 30 | 26 | 6 | 47 | 2115 | 4998 | 29.55 |
| keyword-16 | 45 | 10 | 33 | 6 | 69 | 958 | 3812 | 26.22 |
| extract-2 | 45 | 30 | 23 | 3 | 0 | 8901 | 11803 | 38.61 |
| extract-4 | 48 | 20 | 26 | 4 | 9 | 4413 | 7292 | 32.03 |
| extract-8 | 50 | 0 | 29 | 6 | 34 | 2199 | 5032 | 26.85 |
| extract-16 | 42 | 10 | 29 | 6 | 61 | 1116 | 3972 | 26.46 |

| Against full | Token savings % | Time savings % | Accuracy Δ | Wrong Y/N Δ | Clears screen |
|---|---|---|---|---|---|
| prefix-2 | 43.5 [39.4, 45.6] | 18.8 [13.8, 23.0] | -14.0 [-24.0, -5.0] | 0.0 [-11.0, 9.0] | no |
| prefix-4 | 65.8 [60.7, 68.3] | 37.0 [29.5, 42.7] | -2.0 [-22.0, 21.0] | 3.0 [-10.0, 15.0] | no |
| prefix-8 | 76.1 [69.8, 79.2] | 42.4 [31.1, 51.6] | -19.0 [-33.0, -5.0] | 0.0 [-19.0, 21.0] | no |
| prefix-16 | 81.8 [74.9, 85.2] | 50.0 [36.7, 59.2] | -6.0 [-23.0, 12.0] | 14.0 [1.0, 26.0] | no |
| keyword-2 | 44.7 [41.1, 46.9] | 22.5 [11.8, 30.7] | 4.0 [-18.0, 22.0] | -3.0 [-12.0, 10.0] | no |
| keyword-4 | 65.5 [60.0, 68.4] | 34.9 [21.0, 44.5] | -2.0 [-23.0, 16.0] | -5.0 [-15.0, 9.0] | no |
| keyword-8 | 76.2 [70.3, 79.4] | 41.0 [28.5, 50.1] | -7.0 [-29.0, 14.0] | 1.0 [-10.0, 14.0] | no |
| keyword-16 | 81.9 [75.2, 85.4] | 47.6 [34.6, 57.7] | 2.0 [-19.0, 25.0] | 8.0 [-2.0, 18.0] | no |
| extract-2 | 43.9 [40.0, 46.4] | 22.9 [11.8, 30.7] | 2.0 [-13.0, 17.0] | -2.0 [-16.0, 13.0] | no |
| extract-4 | 65.3 [59.1, 68.8] | 36.0 [20.8, 46.7] | 5.0 [-18.0, 25.0] | 1.0 [-14.0, 18.0] | no |
| extract-8 | 76.1 [69.4, 79.6] | 46.4 [34.0, 55.0] | 7.0 [-13.0, 25.0] | 4.0 [-17.0, 27.0] | no |
| extract-16 | 81.1 [74.1, 84.8] | 47.1 [36.1, 55.2] | -1.0 [-19.0, 18.0] | 4.0 [-12.0, 20.0] | no |

### The same two briefs as the packet grows

E2B only, 20 slots per row. Source lengths are means, total tokens and time are sums. Target length uses the Qwen tokenizer. The longest inputs also change the mix of metadata. Two briefs cannot identify a universal cutoff.

| Target | Route | Source tokens/brief | Right | Invalid | Missing | Total tokens | Seconds |
|---|---|---|---|---|---|---|---|
| 512 | full | 532.5 | 6 | 10 | 0 | 1658 | 7.06 |
| 512 | extract-4 | 134.5 | 7 | 10 | 9 | 862 | 6.07 |
| 1024 | full | 1084.0 | 11 | 0 | 0 | 2738 | 7.78 |
| 1024 | extract-4 | 274.0 | 14 | 0 | 1 | 1118 | 5.59 |
| 2048 | full | 2144.0 | 5 | 10 | 0 | 4881 | 11.59 |
| 2048 | extract-4 | 600.0 | 6 | 10 | 0 | 1793 | 7.33 |
| 4096 | full | 4293.0 | 5 | 10 | 0 | 9179 | 16.88 |
| 4096 | extract-4 | 1134.0 | 11 | 0 | 0 | 2838 | 7.82 |
| 8192 | full | 8627.5 | 5 | 10 | 0 | 17848 | 30.0 |
| 8192 | extract-4 | 2123.5 | 5 | 10 | 0 | 4840 | 11.73 |
| 16384 | full | 17140.5 | 5 | 10 | 0 | 34874 | 57.08 |
| 16384 | extract-4 | 4104.0 | 0 | 20 | 0 | 8824 | 18.16 |

## Can one model prepare evidence for another?

Gemma 12B reads notes on four briefs (40 slots). Via rows include writing and reading. The writer sees IDs but no questions. Source counts sum both stages. A note has no mechanically certified coverage. Rows below charge actual calls in both stages even if the writer stops mid-sentence. Warm totals omit model switching. If loading from scratch, add the measured load plus warm-up for each distinct model used.

| Route | Right | Invalid | Wrong Y/N | Scope lost | Fields missing | Source tokens | Total tokens | Seconds |
|---|---|---|---|---|---|---|---|---|
| full | 34 | 0 | 5 | 0 | 0 | 9090 | 10236 | 243.99 |
| links | 35 | 0 | 3 | 0 | 0 | 1006 | 2152 | 78.21 |
| viaq4 | 17 | 0 | 5 | 5 | — | 9099 | 10974 | 179.87 |
| viag12 | 19 | 0 | 6 | 7 | — | 9714 | 11690 | 399.35 |
| viae2 | 21 | 0 | 8 | 6 | — | 9673 | 11594 | 108.51 |
| viae4 | 18 | 0 | 6 | 7 | — | 9702 | 11652 | 165.27 |

| Against full | Token savings % | Time savings % | Accuracy Δ | Wrong Y/N Δ | Clears screen |
|---|---|---|---|---|---|
| links | 79.0 [58.2, 85.9] | 67.9 [42.7, 78.1] | 2.5 [-7.5, 15.0] | -2.0 [-6.0, 0.0] | no |
| viaq4 | -7.2 [-22.5, -2.8] | 26.3 [-2.1, 36.3] | -42.5 [-60.0, -22.5] | 0.0 [-3.0, 3.0] | no |
| viag12 | -14.2 [-29.8, -9.0] | -63.7 [-115.2, -42.8] | -37.5 [-47.5, -25.0] | 1.0 [-4.0, 6.0] | no |
| viae2 | -13.3 [-28.6, -8.7] | 55.5 [22.8, 67.5] | -32.5 [-57.5, -10.0] | 3.0 [-4.0, 10.0] | no |
| viae4 | -13.8 [-29.0, -8.9] | 32.3 [-4.5, 46.7] | -40.0 [-50.0, -27.5] | 1.0 [-2.0, 4.0] | no |

| Writer | Write tokens | Read tokens | Write s | Read s | Writer load + warm s | Model run peak GiB |
|---|---|---|---|---|---|---|
| q4 | 9287 | 1687 | 112.55 | 67.33 | 1.42 | 3.119 |
| g12 | 9920 | 1770 | 329.69 | 69.66 | 8.03 | 7.323 |
| e2 | 9865 | 1729 | 41.23 | 67.28 | 2.75 | 3.227 |
| e4 | 9894 | 1758 | 95.83 | 69.44 | 5.59 | 4.572 |

## Reuse and invalidation

E2B answered 100 different questions individually, cycling through ten record pairs. The prefix includes up to ten entries. Tokens and correct counts are measured. For the modeled totals in summary.json, subtract the original prompt preparation time, then add these measured in-memory operations. Direct reconstructs the fields. Checked reuse pays build, reads and one check of every touched entry at a snapshot boundary. Unchecked omits that check. Neither removes repeated model prefill. Payload bytes include digests and serialized values only. Microseconds are medians over 101 trials, not a timing guarantee.

| Questions | Right | Tokens | Call s | Bytes | Build µs | Read µs | Check µs | Direct µs |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 309 | 0.526 | 894 | 10.17 | 2.33 | 5.71 | 0.75 |
| 5 | 1 | 1567 | 2.68 | 4695 | 56.04 | 12.17 | 30.21 | 3.25 |
| 10 | 4 | 3111 | 5.382 | 9552 | 115.29 | 24.08 | 62.08 | 6.42 |
| 25 | 14 | 7767 | 13.253 | 9552 | 114.33 | 59.42 | 62.29 | 15.75 |
| 100 | 61 | 30955 | 53.238 | 9552 | 114.42 | 238.42 | 61.67 | 64.5 |

Two actual revisions affect briefs 0 and 3. The other intervention deliberately removes the limitations from every pair. The update check hashes the current contents, so it already pays much of the rebuild cost. Both refresh methods recover byte-identical current values. Scores below use the paired ten-claim calls on affected briefs and current keys. Stale means unrefreshed. The historical edit removed or added specific details, not an entire version service.

| Change | Pairs | Stale build µs | Stale read µs | Refresh µs | Rebuild µs | Stale right | Current right | Slots |
|---|---|---|---|---|---|---|---|---|
| historical | 2 | 111.88 | 23.12 | 85.38 | 114.38 | 9 | 12 | 20 |
| missing_limits | 10 | 80.54 | 17.58 | 176.5 | 114.17 | 54 | 66 | 100 |

## Independent questions · BoolQ validation

Four groups, 40 questions per model. Each question maps to its own paragraph. Extraction keeps one sentence by word overlap. This tests a different compressor and a forced binary decision. Grouping can introduce output and interference errors. The public examples may have been in training. Here wrong Y/N means an incorrect answer, and no scope check is available.

### Qwen3-4B-Instruct-2507-4bit

| Route | Right | Invalid | Wrong Y/N | Scope lost | Fields missing | Source tokens | Total tokens | Seconds |
|---|---|---|---|---|---|---|---|---|
| full | 32 | 0 | 8 | 0 | — | 5522 | 6647 | 62.03 |
| extract | 30 | 0 | 10 | 0 | — | 1729 | 2854 | 32.83 |
| bare | 24 | 0 | 16 | 0 | — | 0 | 1125 | 20.95 |

| Against full | Token savings % | Time savings % | Accuracy Δ | Wrong Y/N Δ | Clears screen |
|---|---|---|---|---|---|
| extract | 57.1 [55.5, 58.5] | 47.1 [46.3, 48.2] | -5.0 [-10.0, 0.0] | 2.0 [0.0, 4.0] | no |
| bare | 83.1 [82.3, 83.8] | 66.2 [64.5, 67.9] | -20.0 [-35.0, 0.0] | 8.0 [0.0, 14.0] | no |

### gemma-4-12B-it-4bit

| Route | Right | Invalid | Wrong Y/N | Scope lost | Fields missing | Source tokens | Total tokens | Seconds |
|---|---|---|---|---|---|---|---|---|
| full | 35 | 0 | 5 | 0 | — | 5492 | 6669 | 149.96 |
| extract | 27 | 0 | 13 | 0 | — | 1764 | 2941 | 82.41 |
| bare | 6 | 30 | 4 | 0 | — | 0 | 1202 | 56.4 |

| Against full | Token savings % | Time savings % | Accuracy Δ | Wrong Y/N Δ | Clears screen |
|---|---|---|---|---|---|
| extract | 55.9 [54.0, 57.5] | 45.0 [43.1, 47.1] | -20.0 [-35.0, -5.0] | 8.0 [2.0, 14.0] | no |
| bare | 82.0 [80.9, 83.0] | 62.4 [56.0, 66.6] | -72.5 [-92.5, -50.0] | -1.0 [-10.0, 10.0] | no |

### gemma-4-e2b-it-4bit

| Route | Right | Invalid | Wrong Y/N | Scope lost | Fields missing | Source tokens | Total tokens | Seconds |
|---|---|---|---|---|---|---|---|---|
| full | 9 | 20 | 11 | 0 | — | 5492 | 6643 | 16.29 |
| extract | 17 | 10 | 13 | 0 | — | 1764 | 2920 | 11.71 |
| bare | 18 | 0 | 22 | 0 | — | 0 | 1157 | 9.8 |

| Against full | Token savings % | Time savings % | Accuracy Δ | Wrong Y/N Δ | Clears screen |
|---|---|---|---|---|---|
| extract | 56.0 [54.0, 57.7] | 28.1 [21.8, 31.3] | 20.0 [-5.0, 60.0] | 2.0 [-2.0, 6.0] | no |
| bare | 82.6 [81.8, 83.3] | 39.8 [35.6, 42.6] | 22.5 [-15.0, 60.0] | 11.0 [5.0, 20.0] | no |

### gemma-4-e4b-it-4bit

| Route | Right | Invalid | Wrong Y/N | Scope lost | Fields missing | Source tokens | Total tokens | Seconds |
|---|---|---|---|---|---|---|---|---|
| full | 32 | 0 | 8 | 0 | — | 5492 | 6653 | 43.12 |
| extract | 26 | 0 | 14 | 0 | — | 1764 | 2925 | 26.8 |
| bare | 16 | 0 | 24 | 0 | — | 0 | 1157 | 19.03 |

| Against full | Token savings % | Time savings % | Accuracy Δ | Wrong Y/N Δ | Clears screen |
|---|---|---|---|---|---|
| extract | 56.0 [54.1, 57.6] | 37.9 [35.2, 40.6] | -15.0 [-27.5, 2.5] | 6.0 [-1.0, 11.0] | no |
| bare | 82.6 [81.8, 83.3] | 55.9 [54.9, 57.4] | -40.0 [-50.0, -27.5] | 16.0 [11.0, 20.0] | no |

### Fresh process, same host

| Route | Identical text | Identical decisions | Original s | Repeat s |
|---|---|---|---|---|
| full | True | True | 3.732 | 3.072 |
| extract | True | True | 3.05 | 2.355 |
| bare | True | True | 2.476 | 1.796 |

## Trace a disagreement

First well-formed lost decision per available route below, ordered by brief and shuffled claim position. Open ledger.csv for all responses and checks.txt for the source fields. See README.md to reproduce. No example establishes why the model changed its answer.

| Model | Route | Brief/item | Fields | Claim | Full and key | Response |
|---|---|---|---|---|---|---|
| q4 | links | 0/1 | 0s | The mean of random_expand alone was 0.024. | ? | Y |
| q4 | short | 0/1 | 0s | The mean of random_expand alone was 0.024. | ? | Y |
| q4 | extract-4 | 0/1 | 0s | The mean of random_expand alone was 0.024. | ? | Y |
| g12 | links | 2/2 | 31s | Increasing the allowance from zero to five ms raised gateway qualifications. | Y | ? |
| g12 | short | 0/8 | 2l | E16 governs interpretation after correction. | N | ? |
| g12 | viae2 | 0/1 | 0s | The mean of random_expand alone was 0.024. | ? | N |
| e2 | short | 1/4 | 17l | The publication policy held every case. | Y | N |
| e2 | retry | 2/1 | 29s+31s | The gateway qualification count in R29 equals that for three ms in R31. | Y | N |
| e2 | extract-4 | 1/6 | 17s+18s | R18 used 299 claims and R17 used 65. | N | Y |
| e4 | links | 0/5 | 0l | The ordinary interval contains 0.04. | Y | ? |
| e4 | short | 0/5 | 0l | The ordinary interval contains 0.04. | Y | ? |

