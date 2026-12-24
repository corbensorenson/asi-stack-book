# Which writes survive?

**Correction · 24 December 2026.** The original binary control wrote with
strength 1. On the same 96-event panel exact rejection with one learned
strength solved 1,232 and 1,251 pairs at widths 96 and 384. Full strength
solved 840 and 846, learned admission 857 and 851. On a new panel the
matched controls solved 1,229 and 1,208 against 763 and 752 at full strength.
Each total counts five fits on the same 512 pairs. The head comparison
depended on what survived the store. [New controls and limits](../december_review/README.md#overwrite).

[Study guide and limits](README.md) · [Design fixed in advance](protocol.md)

Generated from the archived decisions by `python3 -BS tables.py`.
The same 512 pairs per length recur across five training seeds.
A pair succeeds only if both versions are right. All results below
use 96 events and three steps unless labeled otherwise.

## Decisions

Differences in successful direct pairs per seed, then the mean change
in percentage points. The rule requires at least five points on average
and four positive seeds at **each** width. Only the first comparison
is primary. The last is an additional mechanism check.

| Contrast | Width | 19 | 47 | 83 | 109 | 137 | Mean pp | Both widths pass? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fusion minus memory | 96 | 7 | 4 | 2 | 4 | -1 | 0.625 | no |
| fusion minus memory | 384 | 8 | 7 | 5 | 9 | 4 | 1.2891 | no |
| fusion minus all | 96 | 175 | 167 | 175 | 176 | 164 | 33.4766 | yes |
| fusion minus all | 384 | 173 | 171 | 176 | 167 | 164 | 33.2422 | yes |
| llg minus fusion | 96 | -1 | 5 | -3 | -1 | 1 | 0.0391 | no |
| llg minus fusion | 384 | 4 | -2 | -4 | 8 | 2 | 0.3125 | no |
| llg minus damp | 96 | -5 | 4 | 1 | 3 | -2 | 0.0391 | no |
| llg minus damp | 384 | 3 | -5 | 3 | -1 | 1 | 0.0391 | no |

## Shortcut controls

Single answers out of 1,024 and pairs out of 512. Positional swaps
key and value when reading a value-first layout. A missing key fails.
The forward array agreed with the backward lookup on both questions
in every history, including two alternative layouts.

| Events | Control | Singles | Pairs |
| --- | --- | --- | --- |
| 32 | latest | 109 | 0 |
| 32 | matching | 369 | 0 |
| 32 | positional | 89 | 3 |
| 96 | latest | 95 | 0 |
| 96 | matching | 282 | 0 |
| 96 | positional | 103 | 0 |

## Direct pairs

Seed columns give individual counts out of 512. The pooled columns
count 2,560 pairs at each length. Recent and older divide the long
panel into equal halves, with 1,280 pairs in each.

| Width | Arm | 19 | 47 | 83 | 109 | 137 | 32 events | 96 events | Recent | Older |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 96 | memory | 168 | 163 | 173 | 172 | 165 | 1402 | 841 | 734 | 107 |
| 96 | local | 27 | 31 | 29 | 28 | 31 | 67 | 146 | 146 | 0 |
| 96 | mean | 62 | 63 | 69 | 63 | 61 | 516 | 318 | 246 | 72 |
| 96 | fusion | 175 | 167 | 175 | 176 | 164 | 1447 | 857 | 743 | 114 |
| 96 | scalar | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 96 | all | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 96 | oracle | 169 | 171 | 167 | 164 | 169 | 1194 | 840 | 699 | 141 |
| 96 | damp | 179 | 168 | 171 | 172 | 167 | 1435 | 857 | 737 | 120 |
| 96 | llg | 174 | 172 | 172 | 175 | 165 | 1435 | 858 | 743 | 115 |
| 96 | free | 173 | 167 | 171 | 177 | 161 | 1423 | 849 | 739 | 110 |
| 96 | precess | 177 | 168 | 166 | 163 | 171 | 1441 | 845 | 737 | 108 |
| 384 | memory | 165 | 164 | 171 | 158 | 160 | 1343 | 818 | 721 | 97 |
| 384 | local | 28 | 29 | 29 | 28 | 30 | 65 | 144 | 144 | 0 |
| 384 | mean | 57 | 59 | 64 | 61 | 54 | 535 | 295 | 229 | 66 |
| 384 | fusion | 173 | 171 | 176 | 167 | 164 | 1404 | 851 | 741 | 110 |
| 384 | scalar | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 384 | all | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 384 | oracle | 169 | 168 | 168 | 171 | 170 | 1189 | 846 | 698 | 148 |
| 384 | damp | 174 | 174 | 169 | 176 | 165 | 1447 | 858 | 744 | 114 |
| 384 | llg | 177 | 169 | 172 | 175 | 166 | 1433 | 859 | 739 | 120 |
| 384 | free | 174 | 172 | 172 | 176 | 169 | 1434 | 863 | 736 | 127 |

## Follow the value to a second key

Each single column is out of 5,120. Chain pairs split into those
whose two gold answers differ and those where the answers coincide.
The split guards against credit for a second lookup that never has to
change. Denominators appear in the column names.

| 32 events · width | Arm | Direct | Chain | Chain pairs | Different / 2380 | Same / 180 |
| --- | --- | --- | --- | --- | --- | --- |
| 96 | memory | 3887 | 2606 | 585 | 490 | 95 |
| 96 | local | 1494 | 763 | 37 | 11 | 26 |
| 96 | mean | 2683 | 1755 | 213 | 149 | 64 |
| 96 | fusion | 3939 | 2627 | 597 | 504 | 93 |
| 96 | scalar | 1891 | 986 | 77 | 0 | 77 |
| 96 | all | 1583 | 915 | 35 | 0 | 35 |
| 96 | oracle | 3661 | 2239 | 449 | 394 | 55 |
| 96 | damp | 3918 | 2644 | 613 | 517 | 96 |
| 96 | llg | 3918 | 2641 | 610 | 520 | 90 |
| 96 | free | 3905 | 2635 | 601 | 506 | 95 |
| 96 | precess | 3919 | 2624 | 588 | 499 | 89 |
| 384 | memory | 3816 | 2562 | 569 | 477 | 92 |
| 384 | local | 1480 | 740 | 37 | 11 | 26 |
| 384 | mean | 2704 | 1694 | 204 | 135 | 69 |
| 384 | fusion | 3886 | 2620 | 586 | 491 | 95 |
| 384 | scalar | 1895 | 949 | 76 | 0 | 76 |
| 384 | all | 1579 | 900 | 36 | 0 | 36 |
| 384 | oracle | 3651 | 2259 | 461 | 408 | 53 |
| 384 | damp | 3929 | 2594 | 575 | 481 | 94 |
| 384 | llg | 3922 | 2613 | 586 | 490 | 96 |
| 384 | free | 3920 | 2588 | 561 | 469 | 92 |

| 96 events · width | Arm | Direct | Chain | Chain pairs | Different / 2390 | Same / 170 |
| --- | --- | --- | --- | --- | --- | --- |
| 96 | memory | 2743 | 1916 | 339 | 267 | 72 |
| 96 | local | 1501 | 744 | 34 | 10 | 24 |
| 96 | mean | 2023 | 1447 | 199 | 129 | 70 |
| 96 | fusion | 2769 | 1946 | 356 | 282 | 74 |
| 96 | scalar | 1330 | 756 | 57 | 0 | 57 |
| 96 | all | 1306 | 782 | 55 | 0 | 55 |
| 96 | oracle | 2686 | 1880 | 361 | 304 | 57 |
| 96 | damp | 2767 | 1940 | 351 | 279 | 72 |
| 96 | llg | 2753 | 1928 | 342 | 268 | 74 |
| 96 | free | 2754 | 1925 | 350 | 276 | 74 |
| 96 | precess | 2737 | 1948 | 356 | 280 | 76 |
| 384 | memory | 2686 | 1884 | 325 | 253 | 72 |
| 384 | local | 1497 | 722 | 32 | 8 | 24 |
| 384 | mean | 2001 | 1407 | 169 | 103 | 66 |
| 384 | fusion | 2746 | 1914 | 347 | 273 | 74 |
| 384 | scalar | 1301 | 757 | 58 | 0 | 58 |
| 384 | all | 1306 | 772 | 54 | 0 | 54 |
| 384 | oracle | 2682 | 1881 | 366 | 304 | 62 |
| 384 | damp | 2755 | 1914 | 347 | 279 | 68 |
| 384 | llg | 2763 | 1921 | 346 | 276 | 70 |
| 384 | free | 2762 | 1912 | 341 | 274 | 67 |

## Two different interventions

First retrain with the named alternative and compare moving **from
that alternative to fusion**. Then hold weights fixed and move **from
the fitted hybrid to the forced setting**. Recovered and lost counts
refer to direct pairs. The write interventions change matrix admission
while keeping local evidence unchanged. The mixer can still respond.

| Width | Hybrid | From trained alternative | Final / 2,560 | Recovered | Lost |
| --- | --- | --- | --- | --- | --- |
| 96 | fusion | memory | 857 | 42 | 26 |
| 96 | fusion | mean | 857 | 578 | 39 |
| 96 | fusion | local | 857 | 719 | 8 |
| 96 | fusion | oracle | 857 | 153 | 136 |
| 96 | fusion | all | 857 | 857 | 0 |
| 96 | fusion | llg | 857 | 56 | 57 |
| 96 | fusion | damp | 857 | 49 | 49 |
| 384 | fusion | memory | 851 | 45 | 12 |
| 384 | fusion | mean | 851 | 595 | 39 |
| 384 | fusion | local | 851 | 714 | 7 |
| 384 | fusion | oracle | 851 | 151 | 146 |
| 384 | fusion | all | 851 | 851 | 0 |
| 384 | fusion | llg | 851 | 46 | 54 |
| 384 | fusion | damp | 851 | 49 | 56 |

| Width | Hybrid | To forced setting | Final / 2,560 | Recovered | Lost |
| --- | --- | --- | --- | --- | --- |
| 96 | fusion | memory | 859 | 2 | 0 |
| 96 | fusion | local | 121 | 7 | 743 |
| 96 | fusion | mean | 219 | 26 | 664 |
| 96 | fusion | admit_all | 0 | 0 | 857 |
| 96 | fusion | admit_exact | 837 | 130 | 150 |
| 96 | fusion | flip_gate | 0 | 0 | 857 |
| 96 | llg | memory | 857 | 1 | 2 |
| 96 | llg | local | 122 | 5 | 741 |
| 96 | llg | mean | 214 | 24 | 668 |
| 96 | llg | admit_all | 0 | 0 | 858 |
| 96 | llg | admit_exact | 839 | 138 | 157 |
| 96 | llg | flip_gate | 0 | 0 | 858 |
| 384 | fusion | memory | 853 | 2 | 0 |
| 384 | fusion | local | 121 | 6 | 736 |
| 384 | fusion | mean | 215 | 24 | 660 |
| 384 | fusion | admit_all | 0 | 0 | 851 |
| 384 | fusion | admit_exact | 844 | 135 | 142 |
| 384 | fusion | flip_gate | 0 | 0 | 851 |
| 384 | llg | memory | 861 | 2 | 0 |
| 384 | llg | local | 122 | 5 | 742 |
| 384 | llg | mean | 231 | 30 | 658 |
| 384 | llg | admit_all | 0 | 0 | 859 |
| 384 | llg | admit_exact | 849 | 137 | 147 |
| 384 | llg | flip_gate | 0 | 0 | 859 |

Average learned write strengths by bit pattern. Local mixing
weights refer to the queried key on the accepting member of each pair.

| Width | Arm | 00 | 01 | 10 | 11 | Local recent | Local older |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 96 | fusion | 0.54106 | 0.13273 | 0.13245 | 0.54263 | 0.00048 | 0.00394 |
| 96 | llg | 0.54763 | 0.13427 | 0.13414 | 0.54987 | 0.00050 | 0.00451 |
| 384 | fusion | 0.54651 | 0.13655 | 0.13691 | 0.54955 | 0.00064 | 0.00613 |
| 384 | llg | 0.53826 | 0.13104 | 0.13151 | 0.53995 | 0.00055 | 0.00528 |

## Refinement and perturbation

Correct individual decisions out of 10,240 across both questions.
The distance ratio is the median of seed medians after three steps
divided by initial separation per input. Closer counts ratios below
one. The last columns measure changes in correctness under the kick.

| Width | Arm | Step 1 | 3 | 6 | 9 | Ratio | Closer | Kicked | Gained | Lost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 96 | fusion | 4690 | 4715 | 4644 | 4492 | 0.5629 | 10240 | 4722 | 53 | 46 |
| 96 | damp | 4630 | 4707 | 4666 | 4520 | 1.7471 | 2 | 4703 | 96 | 100 |
| 96 | llg | 4621 | 4681 | 4468 | 4001 | 1.4614 | 30 | 4666 | 69 | 84 |
| 96 | free | 4613 | 4679 | 4420 | 3944 | 1.5275 | 11 | 4675 | 89 | 93 |
| 96 | precess | 4463 | 4685 | 4330 | 1790 | 1.1219 | 259 | 4692 | 57 | 50 |
| 384 | fusion | 4678 | 4660 | 4520 | 4124 | 0.4516 | 10240 | 4671 | 45 | 34 |
| 384 | damp | 4666 | 4669 | 4598 | 4384 | 1.6179 | 0 | 4680 | 68 | 57 |
| 384 | llg | 4572 | 4684 | 4496 | 3514 | 1.4836 | 0 | 4684 | 67 | 67 |
| 384 | free | 4585 | 4674 | 4453 | 3877 | 1.5301 | 0 | 4696 | 64 | 42 |

## Online continuation

Changes relative to stopping at three. Executed steps equal 30,720
plus three times the continued count. Median milliseconds per 2,048
decisions, first across seven timed sweeps and then across seeds.
Only the two main heads were timed. Each continuation rule uses its
own observed workload.

| Width | Head | Policy | Continued | Steps | Right | Repaired | Spoiled | ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 96 | fusion | three | 0 | 30720 | 4715 | 0 | 0 | 4.568 |
| 96 | fusion | six | 10240 | 61440 | 4644 | 155 | 226 | 8.007 |
| 96 | fusion | random | 2535 | 38325 | 4686 | 36 | 65 | 6.378 |
| 96 | fusion | movement | 2530 | 38310 | 4697 | 30 | 48 | 6.591 |
| 96 | fusion | entropy | 2433 | 38019 | 4705 | 74 | 84 | 6.671 |
| 96 | fusion | margin | 2461 | 38103 | 4679 | 138 | 174 | 6.985 |
| 96 | damp | three | 0 | 30720 | 4707 | 0 | 0 | — |
| 96 | damp | six | 10240 | 61440 | 4666 | 230 | 271 | — |
| 96 | damp | random | 2535 | 38325 | 4701 | 55 | 61 | — |
| 96 | damp | movement | 2507 | 38241 | 4711 | 73 | 69 | — |
| 96 | damp | entropy | 2351 | 37773 | 4686 | 116 | 137 | — |
| 96 | damp | margin | 2410 | 37950 | 4688 | 174 | 193 | — |
| 96 | llg | three | 0 | 30720 | 4681 | 0 | 0 | 10.001 |
| 96 | llg | six | 10240 | 61440 | 4468 | 290 | 503 | 18.86 |
| 96 | llg | random | 2535 | 38325 | 4622 | 57 | 116 | 14.445 |
| 96 | llg | movement | 2507 | 38241 | 4591 | 94 | 184 | 14.531 |
| 96 | llg | entropy | 2334 | 37722 | 4598 | 121 | 204 | 15.296 |
| 96 | llg | margin | 2561 | 38403 | 4597 | 188 | 272 | 15.431 |
| 96 | free | three | 0 | 30720 | 4679 | 0 | 0 | — |
| 96 | free | six | 10240 | 61440 | 4420 | 298 | 557 | — |
| 96 | free | random | 2535 | 38325 | 4592 | 66 | 153 | — |
| 96 | free | movement | 2480 | 38160 | 4578 | 91 | 192 | — |
| 96 | free | entropy | 2352 | 37776 | 4583 | 121 | 217 | — |
| 96 | free | margin | 2497 | 38211 | 4606 | 195 | 268 | — |
| 96 | precess | three | 0 | 30720 | 4685 | 0 | 0 | — |
| 96 | precess | six | 10240 | 61440 | 4330 | 331 | 686 | — |
| 96 | precess | random | 2535 | 38325 | 4583 | 77 | 179 | — |
| 96 | precess | movement | 2456 | 38088 | 4565 | 103 | 223 | — |
| 96 | precess | entropy | 2296 | 37608 | 4582 | 124 | 227 | — |
| 96 | precess | margin | 2301 | 37623 | 4572 | 158 | 271 | — |
| 384 | fusion | three | 0 | 30720 | 4660 | 0 | 0 | 15.984 |
| 384 | fusion | six | 10240 | 61440 | 4520 | 211 | 351 | 28.876 |
| 384 | fusion | random | 2535 | 38325 | 4627 | 48 | 81 | 21.623 |
| 384 | fusion | movement | 2492 | 38196 | 4628 | 71 | 103 | 21.911 |
| 384 | fusion | entropy | 2378 | 37854 | 4641 | 76 | 95 | 22.102 |
| 384 | fusion | margin | 2422 | 37986 | 4600 | 154 | 214 | 21.46 |
| 384 | damp | three | 0 | 30720 | 4669 | 0 | 0 | — |
| 384 | damp | six | 10240 | 61440 | 4598 | 276 | 347 | — |
| 384 | damp | random | 2535 | 38325 | 4650 | 71 | 90 | — |
| 384 | damp | movement | 2418 | 37974 | 4659 | 94 | 104 | — |
| 384 | damp | entropy | 2374 | 37842 | 4648 | 123 | 144 | — |
| 384 | damp | margin | 2426 | 37998 | 4644 | 206 | 231 | — |
| 384 | llg | three | 0 | 30720 | 4684 | 0 | 0 | 38.368 |
| 384 | llg | six | 10240 | 61440 | 4496 | 302 | 490 | 77.425 |
| 384 | llg | random | 2535 | 38325 | 4620 | 70 | 134 | 52.324 |
| 384 | llg | movement | 2406 | 37938 | 4631 | 104 | 157 | 49.517 |
| 384 | llg | entropy | 2392 | 37896 | 4631 | 133 | 186 | 51.447 |
| 384 | llg | margin | 2375 | 37845 | 4604 | 175 | 255 | 64.115 |
| 384 | free | three | 0 | 30720 | 4674 | 0 | 0 | — |
| 384 | free | six | 10240 | 61440 | 4453 | 337 | 558 | — |
| 384 | free | random | 2535 | 38325 | 4601 | 74 | 147 | — |
| 384 | free | movement | 2543 | 38349 | 4605 | 132 | 201 | — |
| 384 | free | entropy | 2386 | 37878 | 4603 | 134 | 205 | — |
| 384 | free | margin | 2376 | 37848 | 4600 | 183 | 257 | — |

## Native CPU projections

Seed 19. Ten serial sweeps of 2,048 decisions. Head payload and
sampled process footprint in bytes. Median time per input and its
reciprocal in decisions per second. Energy is the mean process estimate
per input including zero deltas, with their count shown. These short
intervals do not establish device energy savings. Flips, gains and losses
compare to the original float decoder. Agreement uses a separate
implementation at **the same precision**.

| Width / head / bits | Payload | Footprint | µs | Per s | µJ | Zeros | Right | Flips | Gained | Lost | Agree |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 96-fusion-32 | 56128 | 1311552 | 5.691 | 175714 | 21.86 | 0 | 941 | 0 | 0 | 0 | 2048 |
| 96-fusion-8 | 15872 | 1262400 | 3.868 | 258521 | 13.16 | 1 | 942 | 6 | 2 | 1 | 2048 |
| 96-fusion-4 | 8960 | 1229632 | 4.031 | 248048 | 16.98 | 0 | 943 | 54 | 12 | 10 | 2048 |
| 96-llg-32 | 56128 | 1311552 | 5.31 | 188312 | 24.14 | 0 | 942 | 0 | 0 | 0 | 2048 |
| 96-llg-8 | 15872 | 1246016 | 3.782 | 264440 | 11.45 | 1 | 943 | 7 | 2 | 1 | 2048 |
| 96-llg-4 | 8960 | 1229632 | 3.85 | 259732 | 13.39 | 1 | 942 | 90 | 16 | 16 | 2048 |
| 384-fusion-32 | 666688 | 1901376 | 90.179 | 11089 | 255.77 | 0 | 933 | 0 | 0 | 0 | 2048 |
| 384-fusion-8 | 173696 | 1409856 | 19.811 | 50477 | 85.31 | 0 | 933 | 7 | 2 | 2 | 2048 |
| 384-fusion-4 | 90752 | 1344320 | 23.39 | 42753 | 100.42 | 0 | 929 | 42 | 4 | 8 | 2048 |
| 384-llg-32 | 666688 | 1917760 | 88.73 | 11270 | 251.25 | 0 | 957 | 0 | 0 | 0 | 2048 |
| 384-llg-8 | 173696 | 1426240 | 18.353 | 54487 | 77.72 | 0 | 957 | 5 | 0 | 0 | 2048 |
| 384-llg-4 | 90752 | 1344320 | 22.212 | 45020 | 96.86 | 0 | 952 | 56 | 6 | 11 | 2048 |

## Resource accounting

Profiled forward and backward FLOPs per update, parameters in the
shared graph, median training seconds for 600 updates and range over
five runs. Concurrent workers shared the machine. Stream time includes
the incremental memory pass and the shared three-step graph for 1,024
histories with two questions each. It is separate from the head timings.

| Width | Arm | FLOPs | Parameters | Median s | Min s | Max s | Stream ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 96 | memory | 37560320 | 14110 | 8.817 | 7.996 | 9.032 | — |
| 96 | local | 37560320 | 14110 | 8.941 | 8.398 | 9.067 | — |
| 96 | mean | 37560320 | 14110 | 8.8 | 8.26 | 8.99 | — |
| 96 | fusion | 37560320 | 14110 | 8.79 | 8.074 | 9.043 | 66.009 |
| 96 | scalar | 37560320 | 14110 | 8.749 | 8.179 | 9.003 | — |
| 96 | all | 37560320 | 14110 | 8.886 | 8.148 | 8.964 | — |
| 96 | oracle | 37560320 | 14110 | 8.968 | 8.449 | 9.316 | — |
| 96 | damp | 37560320 | 14110 | 9.653 | 8.197 | 9.876 | — |
| 96 | llg | 37560320 | 14110 | 10.085 | 9.188 | 10.223 | 63.617 |
| 96 | free | 37560320 | 14110 | 9.823 | 9.108 | 10.091 | — |
| 96 | precess | 37560320 | 14110 | 9.27 | 9.116 | 9.47 | — |
| 384 | memory | 472850432 | 166750 | 25.748 | 23.337 | 25.987 | — |
| 384 | local | 472850432 | 166750 | 24.303 | 24.196 | 25.358 | — |
| 384 | mean | 472850432 | 166750 | 24.895 | 24.149 | 25.09 | — |
| 384 | fusion | 472850432 | 166750 | 24.614 | 23.674 | 25.029 | 152.602 |
| 384 | scalar | 472850432 | 166750 | 24.425 | 23.58 | 24.55 | — |
| 384 | all | 472850432 | 166750 | 24.771 | 24.34 | 25.245 | — |
| 384 | oracle | 472850432 | 166750 | 24.269 | 23.448 | 24.655 | — |
| 384 | damp | 472850432 | 166750 | 24.369 | 23.448 | 24.624 | — |
| 384 | llg | 472850432 | 166750 | 25.591 | 23.822 | 25.815 | 153.917 |
| 384 | free | 472850432 | 166750 | 22.476 | 21.614 | 25.541 | — |
