# How a scorecard loses a rider

Run `python3 -ISB check_discovery.py` after extraction. Use
`python3 -ISB discovery.py` to reproduce the registered grid. Read each
array in `discovery.json` as minimum, sum over 24 roster starts, maximum.
Each reference has 12 needs per start. The restricted evaluator sees
only the six online needs. A record is counted once per inspection,
regardless of how much unrelated information it contains. Two and three
minutes are model prices. They do not measure staff performance.

Protocol `0733839ac`, runner `d1f6f1bff`. With counter requests missing
and eight places, the more informative feed gives the following totals
over 24 starts. Each rotation reuses the same people. The full denominator
is 288 need occurrences. Of these 96 generated requests. Some inquiries
are forbidden even when requested. Positive inspections become proposals.
The correction rule accepts all proposals except those requiring a
different decision maker. Every accepted correction takes effect in this
model. Unjustified corrections and duplicate actions are zero by construction.

| Order | Opened | Opened unnecessarily | Discovered | Corrected | Without request, corrected | Counter corrected | Open needs | Minutes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Requests | 96 | 24 | 72 | 48 | 0 | 0 | 240 | 408 |
| Rotation | 192 | 96 | 96 | 76 | 58 | 38 | 212 | 672 |
| Alternating | 192 | 79 | 113 | 83 | 35 | 18 | 205 | 723 |
| Directed | 192 | 58 | 134 | 93 | 45 | 45 | 195 | 786 |

The online-only score misses the 45 counter corrections under directed
review. Alternating thus appears to win 65 to 48 out of 144 online need
occurrences. With both groups counted the direction reverses. The same
ranking also depends on the feed. Switch to faulty alerts and directed
corrections fall to 67 with a range of 1–4 per start. Ordinary rotation
stays at 76 with 3–4 per start. Directed review takes 636 minutes under
the faulty feed because it generates fewer proposals. Lower spending
can reflect missed need.

Hold the informative feed fixed. At four places the directed policy
corrects 59 against 48 for requests alone, opening 96 records in each
case. With eight places and both groups requesting, directed and request
review each correct 96 and spend 816 minutes. Prefer ordinary intake
there. The word accurate in the filenames means the more informative
feed, which still emits a false alert and misses needs. These finite
contrasts do not value privacy, delay, an appeal or a wider search.
