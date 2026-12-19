# How many answers must we inspect before ruling out a router?

**H  ·  Research collection  /  14 December 2026  /  Local review draft**

Before looking at 1,024 gold answers, would you buy every label, stop when a proof is found, or first check whether your actual router can even differ enough? On one text pool a label-informed selector gained eleven successes while the proposed router differed from a constant on only eight requests. No review was necessary to dismiss that router.

## Abstract

For a fixed menu of stochastic actions we screen a strict improvement over the best unknown constant under every admissible completion. We separate vocabulary assumptions, ordering and proof size. Correcting a floating-point comparison leaves the integer certificates intact. A fresh text experiment missed both acquisition targets. A separate citation audit shows that increasing fixed depth can use up all observed quality opportunity.

## 1. What exactly is being certified?

Fix the requests, decoder, actions, answer spaces $Y_i$ and scores $q_{ia}(y)$. A router chooses action $a$ with probability $\pi_{ia}$ before drawing its answer. On a realized labeling $y$, subtract the accuracy of the best constant action. Then

$$
\begin{aligned}
\frac1N\sum_{i,a}\pi_{ia}q_{ia}(y_i)-\max_b\frac1N\sum_i q_{ib}(y_i)
&\le \frac1N\sum_i\max_a q_{ia}(y_i)-\max_b\frac1N\sum_i q_{ib}(y_i)\\
&=\min_b\frac1N\sum_i r_{ib}(y_i)=G(y),\\
r_{ib}(z)&=\max_a q_{ia}(z)-q_{ib}(z).
\end{aligned}
$$

The inequality follows row by row from convexity of an average. The equality moves one common subtraction through the minimum. The comparator is allowed to change with the labeling. For a **negative** decision this oracle is a safe ceiling even if the router can exploit additional features, provided the action distributions stay fixed. A **positive** decision only establishes the value of knowing the answers. For example, on two indistinguishable prompts with opposite gold answers and two opposite deterministic actions, $G=1/2$ while every router using just that shared feature has advantage zero.

This comparison requires matching feasible constants. If a cheaper baseline is mandated by a global budget which rules out the best constant, subtracting the unrestricted best constant can understate the gain. If a router can inspect draws, retry, combine models or switch mid-generation, the single-action argument no longer applies. Calibration to a population is unnecessary for the finite expectation. The probabilities must describe the actual decoder. For greedy decoding use point masses at the greedy outputs.

### Proposition 1 and partial information

Set $J$ to the disclosed rows, $H$ to the hidden rows and $c_b=\sum_{i\in J}r_{ib}(y_i)$. For every **common** probability vector $w$,

$$
G(y)\le \frac{w^\top c+\sum_{i\in H}h_i(w)}{N},
\qquad h_i(w)=\max_{z\in Y_i} w^\top r_i(z).
$$

First average the comparator totals, then maximize independently on hidden rows. This proves Proposition 1, including pure comparators. The pure maximum is bounded by $\max_a\mathrm{TV}(q_{ia},q_{ib})$ because each singleton is an event. Row-specific weights would break the proof. Choosing each row's winner as its own comparator gives a false ceiling of zero in the two-prompt example.

The result holds simultaneously over all partial transcripts. A choice of next query or mixture based on earlier answers is safe. With more answers each fixed upper bound falls or stays constant, and the lower bound in the paper rises or stays constant. Minimizing over the same family of weights preserves this. A sequence of different approximate solver proposals need not be monotone. Retaining the best earlier bound fixes that issue. At full disclosure the minimum over pure comparators recovers $G$. For the strict question $G>\delta$, an exact upper bound **equal** to $\delta$ already settles the negative case.

**An exact improvement to the positive test.** For a Cartesian product of admissible labels the smallest compatible gain is

$$
G_{\min}(J)=\frac1N\min_b\left(c_b+\sum_{i\in H}\min_{z\in Y_i} r_{ib}(z)\right).
$$

Both optimizations are minima, so exchange them, then choose the best label in each row for that comparator. The paper drops the inner terms, which is safe. They vanish for two normalized predictors over an unrestricted alphabet, since each must tie or beat the other somewhere. Three predictors can change the answer. Let the first two always give first-token probabilities $.8,.2$, with complementary probabilities on the other token. Reveal first token, then second token on two rows. Let the third predictor give probability $.8$ to the observed answer on both. The covered regret totals are $(.6,.6,0)$. On a third hidden row let the third predictor be uniform. Either label costs it $.3$. The paper's lower bound is zero and the exact minimum is $.1$. Storing one extra minimum per row and action during collection suffices.

### Why the relaxation works and where it loses information

Maximizing $G$ over hidden labels inverts only one of the two minima above. A label hurting one comparator may help another. Allow probabilities $p_i$ on each $Y_i$, and maximize a free scalar $v$ subject to

$$
Nv\le c_b+\sum_{i\in H,z} p_i(z)r_{ib}(z)\quad (b=1,\ldots,m).
$$

Multipliers $w_b/N$ on these inequalities must satisfy $\sum_b w_b=1$ to cancel $v$. Maximizing the remaining linear expression on each simplex gives $h_i(w)$. Feasibility and bounded optimal value give equality of the LP value $U$ and the minimum mixture bound. Point masses are feasible, so the greatest deterministic gain $D$ satisfies $D\le U$. The relaxation mixes labels **inside** each comparator total. The oracle sees the label before choosing. An expected gain computed by selecting the best action before seeing that label could be smaller.

**Proposition 2 survives.** An optimal vertex exists since the optimal face at fixed $v$ is compact. If row $i$ has $s_i$ positive probabilities, the dimension before tight comparator constraints is $1+\sum_{i\in H}(s_i-1)$. At most $m$ independent comparator constraints can bind. Thus $\sum_i(s_i-1)\le m-1$. Degeneracy causes no problem. The result guarantees one such vertex. Other optimal distributions may have larger supports.

**A sharper rounding bound.** Put $d_i=\max_{z,b}r_{ib}(z)$. Choose a highest-probability label on each split row. For any comparator the loss is at most the remaining probability times $d_i$. The same labeling works for all comparators. Consequently

$$
0\le U-D\le\frac1N\sum_{i\in H}(1-1/s_i)d_i
\le \frac{m-1}{2N}\max_{i\in H}d_i .
$$

Use zero for an empty hidden set. A bound independent of the vertex takes up to the largest $m-1$ available increments $d_i/[k(k+1)]$ across hidden rows, $1\le k<\min(m,|Y_i|)$, sums them and divides by $N$. The increments telescope to $d_i(1-1/s_i)$. This is at most the original sum of the largest $m-1$ widths divided by $N$. With one row and $m$ actions concentrated on distinct labels, $D=0$ and $U=1-1/m$, attaining the support-based bound. This is a refinement of familiar rounding reasoning. I would avoid a priority claim.

### A two-action obstruction and an algorithm

For two actions and two labels let $d_i=|q_{i1}(0)-q_{i2}(0)|$. With no labels revealed each row contributes either $(d_i,0)$ or $(0,d_i)$. Let $S=\sum_i d_i$. Balancing the two totals gives

$$
D=\frac{S-\min_{\sigma_i\in\{-1,1\}}|\sum_i\sigma_i d_i|}{2N},
\qquad U=\frac S{2N}.
$$

Half mass on either label attains $U$ and no minimum exceeds the average of the totals. One nonzero row makes the factor $1/2$ in the width bound sharp. With positive integer inputs $a_i$, set $d_i=a_i/(1+\sum_j a_j)$ and take first-token probabilities $(1\pm d_i)/2$. All probabilities have full support. Deciding $D=U$ solves [PARTITION](https://hardness.mit.edu/drafts/2022-11-14.pdf#page=169). This gives weak NP-hardness even with two actions. For a strict decision use threshold $U-1/[4N(1+\sum_j a_j)]$ since any nonzero integer discrepancy is at least one before scaling.

There is a useful contrast for the **minimum hindsight certificate using the full LP**. With two actions and any alphabet write $w=(t,1-t)$ and $A_i=\max_z r_{i1}(z)$, $B_i=\max_z r_{i2}(z)$. Then $h_i=\max(tA_i,(1-t)B_i)$ since at most one coordinate is positive. For any disclosed subset the upper curve is linear between the same possible breakpoints $B_i/(A_i+B_i)$ and endpoints 0 and 1. Skip zero rows. A minimum occurs at one of these points. At each point sort the realized savings described below and take the shortest sufficient prefix. Minimizing over at most $N+2$ points solves this offline LP-certificate problem in $O(N^2\log N)$ after finding the maxima. It does not solve the deterministic PARTITION problem or choose queries without seeing labels.

### Omitted tokens, strings and flexible judges

For omitted labels $T_i$, set $t_{ib}=\max_{z\in T_i} r_{ib}(z)$, using zero on an empty set. Nonnegative weights imply $\max_{z\in T_i}w^\top r_i(z)\le w^\top t_i$. The coordinates may come from different labels. This vector is a safe ceiling and may never be a valid witness. Optimizing only the retained columns is safe if the final upper includes the omitted bound. The rounding theorem concerns the full LP. For normalized predictions, the sum of token ranges over the vocabulary is at most $\sum_{z,a}q_{ia}(z)=m$. After keeping the largest $K$, every omitted range is at most $m/(K+1)$. This crude ceiling bounds the per-row inflation as well. The saved component maxima are far better here. At the archived initial mixtures the tail adds zero to the retained maxima on both models.

For a complete string $y$ extending prefix $u$, let $a$ maximize its probability. Then $Q_a(y)-\sum_b w_b Q_b(y)\le (1-w_a)Q_a(u)F_a(u)$, where $F_a$ bounds the conditional mass of a single suffix. Maximizing over $a$ proves the search bound. A zero-probability prefix contributes zero for that action. This requires a common tree of events, an unambiguous termination rule and a valid suffix upper bound. Distinct token sequences decoding to the same accepted string must be aggregated if correctness is defined on decoded strings. I reran the byte experiment separately and matched all six depths, including the exhaustive depth-two check. Depth four already has a root ceiling under one point, so the example provides little evidence for practical neural search.

For a common reward $f_i(z)\in[0,1]$ define $\bar q_i=\sum_b w_b q_{ib}$. The maximum of $\sum_z f_i(z)(q_{ia}(z)-\bar q_i(z))$ selects exactly the positive differences and equals TV. Maximize over $a$ for a valid row bound. A judge rewarding identical outputs differently depending on action identity violates the common-reward assumption. Multiple accepted outputs can also defeat the singleton ceiling. Two disjoint uniform distributions over $K$ tokens have TV one and largest singleton difference $1/K$.

## 2. Numerical and experimental audit

### One reproducible false positive

The screening CLI uses a buffer until the last reveal. At full disclosure it compares a floating sum directly with the threshold. Here is an exact binary example, also run by the audit.

```python
from wo06_screen import screen
e = 2**-53
x = [.5, .5, 3*e, 3*e, .25, .25-6*e]
p = [[[a, 1-a], [0, 1]] for a in x] + [[[0, 1], [a, 1-a]] for a in x]
print(screen(p, [0]*12, .125))
```

Each row is normalized exactly as stored. Each comparator accumulates regret $3/2$. The gain is exactly $1/8$. The program returns `above` with `0.12500000000000003`. The partial-disclosure buffer is also a heuristic for arbitrary input sizes. Input near unit mass is silently rescaled within the program's tolerance, so specify whether correctness refers to the original or rescaled probabilities.

**Correction used here.** The archived example above describes the superseded routine. The revised `wo07_screen.py` interprets the supplied binary64 entries without rescaling and the threshold as a rational decimal. Full disclosure sums exact dyadics. With missing labels it bounds known terms exactly, rounds unread losses outwards, includes tail maxima, and verifies a candidate mixture on an integer grid. Lower strictly greater means opportunity. Upper at most the threshold means stop. Anything between remains undecided. The corrected result on this file is equality, hence stop.

## Population and locked order

The subsequent plan reserved 1,024 additional records from [LAMBADA OpenAI](https://huggingface.co/datasets/EleutherAI/lambada_openai). Both tokenizers had to encode the last word including its leading space as one token and supply at least 65 preceding tokens. This uses labels to identify eligible examples. The evaluation simulates withholding the eligible targets. It cannot demonstrate actual cost savings in an annotation pipeline.

We evaluated SmolLM2-135M-Instruct and Qwen2.5-0.5B on the same records. Each sees its own final 65 input tokens. The first 64 form a compressed prefix and the last is the observed input before the prediction. The actions are the four-bit per-channel cache and six eight-bit key upgrades. Temperature is one over the full vocabulary. The question concerns one sampled token. Greedy accuracy and a decoded answer judged after a sequence of tokens are different objectives.

The collector computes all seven probability vectors, saves regret summaries separately from correct-answer scores, and records request identifiers. The query routine builds the deterministic orders from those summaries before opening correct-answer scores. It replays every prefix for validation. The reported stopping count uses only the necessary prefix. No label expenditure was actually avoided during this research run.

All entries below count labels needed to settle the **one percentage point** question. The primary method and controls were specified before the two new probability matrices were collected. The final uniform-weight row was added as an exploratory check.

| Inspection strategy | SmolLM2 | Qwen2.5 |
|---|---:|---:|
| Random order, mean of 2,000 | 348.5 | 595.4 |
| Central 95% of random-order counts | 306–394 | 541–647 |
| Maximum pairwise TV | 230 | 456 |
| Average pairwise TV | 215 | 450 |
| Largest token probability range, pure bounds only | 344 | 455 |
| Largest token probability range, combined bounds | 203 | 453 |
| **Largest row contribution to optimized mixture bound** | **187** | **421** |
| Predicted reduction under mean candidate probabilities | 176 | 385 |
| Uniform mixture and its row ordering, plus pure bounds | 246 | 461 |

The fully revealed gains over the strongest fixed choice were 0.6599 and 0.7727 percentage points. In both cases the decision was to stop. The primary rule saved 46.3% and 29.3% relative to random order, and 45.6% and 7.5% relative to pure range screening. The target was at least one third versus random and at least 10% versus the simpler pure method on at least one nontrivial primary case. SmolLM2 met both. Qwen met neither. The secondary predicted-reduction rule needed fewer labels on both. We retained the originally specified primary comparison.

**Other thresholds change the result.** At half a point the primary method established opportunity after 346 and 281 labels, versus random means of 778 and 663. Pure range screening used 334 and 308, respectively. At 1.5 points both methods could rule out enough improvement without revealing any labels. Inspect the SmolLM2 record and Qwen record for every threshold.

**Before reading any labels.** The worst possible deterministic-label gains lay between 1.15086 and 1.15114 points on SmolLM2 and between 1.19589 and 1.19607 points on Qwen, with bounds rounded outward. These intervals are constructed from a feasible adversarial assignment and a feasible mixture. The nearest pure bounds gave 1.3390 and 1.3990. The LP solutions had four and three fractional rows. Neither no-label interval could settle the one-point decision.

**Cost.** Collecting and summarizing the seven probability vectors took 95 and 209 seconds on the local CPU, with other research jobs running. Optimizing the initial bounds took about 4.5 and 3.3 seconds. Reordering existing matrices is particularly relevant when labels require expert review. If obtaining scores for every configuration dominates cost, the number of labels is only one part of the decision.

## Three prices for the same decision

| 1 pp, full vocabulary | Locked disclosures | First decisive prefix, retrospective | Minimum over any subset | First prefix after filtering |
|---|---:|---:|---:|---:|
| SmolLM2 | 187 | 187 | 48–61 | 172 |
| Qwen2.5 | 421 | 399 | 91–127 | 383 |

The subset ranges bracket unknown optima. The lower ends come from conditional counterexample trees (paper B), the upper ends from explicit sufficient subsets. They give no blind acquisition rule.

![One percentage point on 1,024 requests per model. Intervals bracket the best subset. Markers distinguish the locked procedure, earliest decisive prefix and the changed vocabulary.](figure.svg)

### What the independent replay establishes

The archived inference replay selected the records again from the pinned LAMBADA file, verified the IDs and both token-prefix hashes, rebuilt the cache transformations and rescored seven actions per request on each model. The replay uses the same checkpoint and underlying inference library with separate selection, transformation and aggregation code. At batch size 16 both models had **zero maximum difference** in the seven answer probabilities, retained regret entries, predicted mean regrets and omitted coordinate maxima. TV differed by at most $2.1\times10^{-17}$. All 1,024 input prefixes were distinct for each model. See the replay records for SmolLM2 and Qwen.

The second arithmetic implementation uses direct forward and reverse sums for every prefix, independently replays 2,000 seeded random permutations and rounds regrets outward at spacing $2^{-31}$ with nonnegative integer weights summing to $2^{30}$. It uses Python integers for large aggregate products. The optimizer supplies candidates only. The positive witness is checked against every comparator. The negative witness is a single feasible common mixture with omitted-token protection.

| Unrestricted model | Earlier prefix | Witness gain, pp at least | Next prefix | Upper, pp at most |
|---|---:|---:|---:|---:|
| SmolLM2 | 186 | 1.0005790 | 187 | 0.9990434 |
| Qwen2.5 | 398 | 1.0001818 | 399 | 0.9991957 |

These decimals are rounded outward. For each earlier prefix the actual labels also yield a below-threshold completion, so both outcomes are possible. Restricting that pair of completions to any shorter prefix proves impossibility there too. The following upper excludes every above-threshold completion. This proves an exact boundary on that order even if the solver were suboptimal. A binary search alone would give no such proof.

**Numerical scope.** The frozen Qwen upper at 421 is just $2.71\times10^{-7}$ below $.01$ in probability units. Splitting the first 16 examples into batches of eight moved at least one Qwen token probability by $4.40\times10^{-5}$, with no change observed for SmolLM2 in this check. This does not demonstrate a changed decision. If every probability moves by at most $\epsilon$, each regret and the gain move by at most $2\epsilon$, as does a full-vocabulary fixed-mixture upper at fixed order. The first-batch comparison cannot certify a uniform bound for all rows. Rebuild witnesses after changing inference settings.

### Using what the benchmark already tells us

The eligibility code requires both tokenizers' final tokens to decode to the same literal space followed by the last field after splitting on ASCII space. Intersect the decoded vocabularies and retain strings with one leading space and no further ASCII space. This necessary condition yields 25,720 distinct strings, 25,756 SmolLM2 IDs and 25,910 Qwen IDs, including aliases. All observed labels pass. The prediction distributions remain unchanged. Only possible gold labels are restricted.

Of the paper's earlier adversarial completions, **31 of 838** hidden SmolLM2 tokens and **32 of 626** hidden Qwen tokens fail even this weak check. This is compatible with the paper's explicit unrestricted claim. Recomputing the top 64 and tails under the filter changes the answer substantially.

| One-point stopping rule | SmolLM2 | Qwen2.5 |
|---|---:|---:|
| Original order and frozen weights, original vocabulary | 187 | 421 |
| Same order and weights, filtered vocabulary | 172 | 399 |
| Same order, filtered, exact boundary | **172** | **383** |
| Refit initial weights and reorder under filter, frozen thereafter | 171 | 394 |
| Refit and reorder, exact boundary on this new order | 169 | 375 |
| Filtered predicted-reduction order, frozen refitted mixture | 158 | 365 |

For the original order the filtered witness at 171 achieves at least 1.0002166 pp, and the upper at 172 is at most 0.9983364 pp. For Qwen the corresponding pair at 382 and 383 is 1.0001284 and 0.9994165 pp. Each is verified with integers. The new SmolLM2 order's upper at 169 is within $3\times10^{-9}$ of the threshold in probability units. Treat that count as specific to these arrays.

These boundaries are exact in the Cartesian product of allowed IDs for each model separately. The filter does not enforce contextual re-encoding, agreement of the two models' chosen adversarial labels on each row, or semantic plausibility. A witness here need not correspond to a valid text collection. The upper remains safe on any narrower task satisfying the filter. The expected-reduction heuristic retains the original full-decoder mean as its proposal, including mass outside the filter. This affects ranking only.

## 3. Can any order do better?

Define $C_\delta(y)$ as the fewest entries of the actual labeling sufficient to force the correct threshold decision for **all** completions. This measures the length of the shortest proof after seeing the answers. It is a lower bound on what any sound query policy can spend on this instance. The search for that proof uses the revealed answers and cannot run blind.

### Ruling out a one-point advantage

**Sufficient subset.** For a fixed common mixture let $s_i(w)=h_i(w)-w^\top r_i(y_i)$. Revealing row $i$ subtracts $s_i/N$ from the upper. So the best size-$k$ subset takes the $k$ largest savings by a simple exchange argument. If the final test takes the minimum of eight frozen upper bounds, it suffices for any one bound to cross. Minimize the eight separate counts. Directed rounding gives exact counts **61 and 129** for the study's seven pure bounds plus the initial mixture, using the strict upper test. The best pure comparator alone needs 146 and 203. The subset calculation brackets each minimum with downward and upward costs after exact normalization of the saved binary weights.

Alternating between the largest realized savings and reoptimizing the mixture for a nearby subset yielded sufficient sets of **61 and 127**. These are feasible proofs with independently verified uppers. There is no guarantee this alternating search finds the best set.

**Necessary size, even allowing any sound proof.** Fix an alternative full labeling $z$ with high gain. For each comparator define $a_{ib}=r_{ib}(z_i)$, $g_{ib}=r_{ib}(y_i)$ and $e_{ib}=(a_{ib}-g_{ib})_+$. Let $T_k$ sum the $k$ largest entries of a vector. If

$$
\min_b\left(\sum_i a_{ib}-T_k(e_{\cdot b})\right)>N\delta ,
$$

then **every** subset of up to $k$ true answers leaves the question unresolved when $G(y)\le\delta$. To see this, overwrite the corresponding entries of $z$ with the disclosed truth. For any comparator the damage is bounded by its own $k$ largest losses. All comparators therefore remain above threshold on this one patched labeling, while the actual labeling remains below. This works for every query order and adaptive strategy following the actual answers. It assumes a Cartesian product of admissible labels.

The search and checker find $z$ by capping alternative regrets at $g_{ib}+\tau_b$ and subtracting $k\tau_b$ per comparator from the total. This uses the elementary inequality $T_k(e)\le k\tau+\sum_i(e_i-\tau)_+$ for $\tau\ge0$. Repeated LP proposals and rounding help the search. Verification simply sorts losses on downward-rounded regret tables. For any patched labeling, summing entries from either downward table is conservative. No claim of optimal search is needed.

| Model | All subsets through | Patched gain at least, pp | Sufficient size | Certified upper at most, pp |
|---|---:|---:|---:|---:|
| SmolLM2 | 33 | 1.0003770 | 61 | 0.9991099 |
| Qwen | 69 | 1.0003437 | 127 | 0.9995984 |

The earlier single-witness analysis therefore gave $34\le C_{.01}\le61$ and $70\le C_{.01}\le127$. These examples separate information needed on a fixed path from information needed in a carefully chosen subset. The original rule spends at least three times the minimum in each case. Whether a label-blind strategy can close much of this gap remains open. Giving an algorithm the target labels during ranking would invalidate a query-efficiency comparison.

To improve the lower bound, patch a proposed alternative with the $k$ disclosed true labels. For the verdict to stay negative, at least one comparator must lose enough of its alternative regret. Branch on its identity, retaining the resulting linear inequality in the disclosure indicators. At the next node choose a new alternative conditional on that inequality. Add nonnegative multiples of earlier inequalities to the new one. If the sum of the largest $k$ coefficients falls strictly below the combined right side, prune. Paper B proves the rule. Closing every branch at 47 and 90 disclosures gives the lower endpoints 48 and 91. The 61 and 127 upper witnesses are unchanged.

### Establishing a half-point opportunity

Here the quantifiers simplify. The exact lower formula above means that a disclosure covers part of each comparator's deficit. Write $\ell_{ib}=\min_z r_{ib}(z)$ and $g_{ib}=r_{ib}(y_i)$. A set $J$ suffices precisely when every comparator satisfies

$$
\sum_{i\in J}(g_{ib}-\ell_{ib})>N\delta-\sum_i\ell_{ib}.
$$

One feasible set proves sufficiency. For necessity take **one common** nonnegative mixture $w$ and upper-bound the minimum compatible gain for every size-$k$ subset by

$$
\frac{1}{N}\left(\sum_i w^\top\ell_i + T_k\big((w^\top g_i)_i\big)\right).
$$

This generously credits the disclosed rows with both their minima and full observed regrets. If even that bound is at most the threshold, no $k$ rows suffice. The mix is selected from the dual of a fractional covering problem. The final check uses integer weights and a direct sort. Each comparator can use its own minimizing hidden labels here because we only need **one** completion with a low comparator total to defeat a positive certificate. We recomputed the minima over the entire vocabulary. A retained panel alone could miss them.

| Unrestricted model | Largest insufficient size | Upper on guaranteed gain, pp | Sufficient size | Guaranteed gain at least, pp | Planned order |
|---|---:|---:|---:|---:|---:|
| SmolLM2 | 204 | 0.49964 | **205** | 0.50071 | 346 |
| Qwen | 190 | 0.49957 | **191** | 0.50052 | 281 |

The two adjacent sizes give exact values of $C_{.005}$ for these pools. The checker uses the observed labels to construct the evidence and a separate proof that smaller sets are impossible. This is an instance-specific optimality result. It does not imply a general method for solving every covering problem exactly.

## A separate blind-policy check

[The Stanford IMDb reviews](https://ai.stanford.edu/~amaas/data/sentiment/) and [UCI SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) provided the two sources. We grouped records by normalized content, replacing numeric fields and URLs, and used a salted hash order. Official IMDb train/test boundaries were preserved with overlapping groups assigned to training. Normalization cannot catch every paraphrase. Training used 3,817 SMS and 6,000 IMDb records. A separate 256 labels per domain supplied calibration and router choices. Request selection did not use correctness or class proportions.

Five classifiers used word logistic regression, word unigram/bigram SVM and ComplementNB, and character SVM and ComplementNB. Gold responses were withheld from the selector through a callback. The plan and code hashes were recorded locally after preparing prediction files and reviewing development counts, before evaluating held-out outcomes. This is a local freeze without an independently timestamped preregistration. Primary radius 10 and secondary radii 5 and 15 were common. Another threshold was 125% of the development gain rate, giving radii 5 and 85. The repeated 5 is counted once.

Each pool has 1,024 requests. $R$ is the largest allowed excess correct count, so the one-point question is whether the oracle gains at least 11 correct answers. The adaptive strategy uses one label at a time. “Fixed” means the best result of six predeclared fixed inspection orders, selected separately for each row as a strong retrospective comparator.

| Pool | $R$ | Decision | $C$ | $P$ | $Q$ | Fixed | Random mean |
|---|---:|---|---:|---:|---:|---:|---:|
| SMS | 5 | Opportunity | 9 | 16 | 16 | 14 | 24.76 |
| **SMS** | **10** | **Opportunity** | **21** | **36** | **36** | **43** | **41.72** |
| SMS | 15 | Stop | 19 | 38 | 38 | 31 | 36.37 |
| IMDb | 5 | Opportunity | 8 | 12 | 12 | 17 | 22.01 |
| **IMDb** | **10** | **Opportunity** | **14** | **24** | **24** | **27** | **38.17** |
| IMDb | 15 | Opportunity | 20 | 34 | 34 | 37 | 54.15 |
| IMDb | 85 | Stop | 84 | 192 | 192 | 191 | 193.63 |

The closest primary decision was SMS. The best fixed classifier got 1,006 correct, the label-informed oracle 1,017. One fewer oracle success would have reversed the result. On IMDb the corresponding totals were 899 and 966. All five classifiers agreed on 980 SMS and 803 IMDb requests. These rows can never contribute an oracle advantage. Random orders already skip them. The central 95% of 2,000 random counts at the primary threshold was 36–44 and 26–54 respectively. Permutations of the same requests cannot measure cross-pool uncertainty.

| Locked acquisition rule at 1 pp | SMS | IMDb |
|---|---:|---:|
| Token range with stable ties | 43 | 40 |
| Mean pairwise TV | 43 | 38 |
| Entropy order | 43 | 27 |
| Initial mixture contribution | 44 | 31 |
| Mean predicted regret | 43 | 29 |
| Predicted upper reduction | 44 | 30 |
| Adaptive, one at a time | **36** | **24** |
| Adaptive, batches of 8 | 40 | 24 |

The selector estimates the label probability from development frequencies for the five-bit prediction pattern, smoothed toward a combination of voting and a symmetric prior. If it forecasts opportunity it prioritizes rows expected to add errors to comparators still short of the required count, weighting their remaining deficits to the fourth power. Otherwise it prioritizes expected reduction of the current best mixture upper. Incorrect forecasts can waste labels. They cannot change the mathematical stopping criterion.

### The frozen router failed

Our router picks the best development action in the prompt's length quartile. It receives no candidate outputs when making that choice. It fell **one and nine correct answers below** the strongest constants. This is a modest control policy. It says little about what a learned semantic router might do.

| One-point question | SMS | IMDb |
|---|---:|---:|
| Shortest proof of oracle opportunity | 21 | 14 |
| Shortest proof against this router | **0** | **5** |
| Locked router audit | 0 | 24 |
| Closest comparator first, retrospective | 0 | 7 |

For any fixed comparator at distance $d$ from a deterministic binary router, its upper bound on the router's gain starts at $d$. Every disclosed router loss against that comparator removes two. With 19 IMDb disagreements, five losses lower the upper to nine. The first seven disagreements contain five losses. This simple diagnostic deserves replication on stronger routers. It checks a specific policy and can end the evaluation much earlier than an audit of the entire opportunity.

The best fixed orders were selected retrospectively from six. Both policies already skip unanimous predictions. The 20% hurdle would require at most 34 and 21 labels against 43 and 27. Direct full scoring costs 1,024 labels per pool, and revealing every disagreement costs 44 or 221 when auditing only opportunity. All strategies first need full predictions. These comparisons simulate withholding stored answers. Any practical bill includes development labels, training, ranking, all predictions and the evaluator's actual time.

## A second lesson for Verification Bandwidth

**Predict before reading on.** In the book's SciFact-Open comparison, choosing among three retrieved papers certified 24 of 213 claims, compared with 21 using the first. How many of those 24 required the third candidate under the existing selector?

**Answer.** On this pool, **zero**. Replaying the stored score vectors and citation checks with a two-paper cutoff recovered the same 24 certified claims. The third paper added 426 model readings, 61,056 input tokens and 20 releases that failed the certification rule. This comparison concerns the first two ranks of one frozen retrieval and scoring procedure.

| Policy | Certified | Released without certification | Held | Model readings | Input tokens |
|---|---:|---:|---:|---:|---:|
| First only, original | 21 | 52 | 140 | 426 | 61,267 |
| Best of two, retrospective | 24 | 61 | 128 | 852 | 124,526 |
| Best of three, original | 24 | 81 | 108 | 1,278 | 185,582 |
| Read the second only after a nonneutral first verdict | 22 | 51 | 140 | 572 | 82,716 |
| Read the second only after a neutral first verdict | 23 | 62 | 128 | 706 | 103,077 |
| Read the second only on the three known gains, hindsight | 24 | 51 | 138 | 432 | 62,238 |

The last row uses future grades. It illustrates precisely the leakage that G studies. The other new rules were chosen after the data were available. The first two candidates alone already required nine more uncertified releases than the original baseline. The book's rule required no increase in these failures and a positive lower interval endpoint. Keep the original decision. The nonneutral gate is worth testing prospectively because it gained one certification with one fewer uncertified release, at the price of 146 readings. A one-case change is fragile.

**Residual opportunity.** Every first-policy success was also a three-policy success. An oracle switching between those policies can therefore add **zero** certifications over always searching three, if certifications are the only objective. The price, failure count and abstention rate can still favor a different policy. This is an example where routing for quality and routing for cost ask different questions.

**What if missing judgments were collected?** The original first and three policies released 33 and 57 unjudged selections respectively. In a *different* scoring exercise, let only those currently unjudged releases receive new binary credit, with repeated selections on a claim graded identically. Keep all other results fixed. The possible oracle advantage over the better fixed arm runs from **0 to 14 claims**. For two policies the advantage is the smaller of the two exclusive win counts. Only 12 different-document pairs of unjudged releases and two first-unjudged versus recorded-failure pairs can create a first-only win. Fourteen such wins can coexist with at least 14 three-only wins. The script enumerates every attainable count. This is a sensitivity range under permissive judgments. It is neither a confidence interval nor a prediction of how reviewers would vote.

**Next experiment.** On fresh, disjoint claim groups, freeze the first-only, two, three and conditional rules, including tie breaking. Blind adjudicators to retrieval rank and policy identity. Charge all attempted readings, judgment effort and latency. Report paired gains, losses, held outputs, unanswered judgments and reasons for certification failure. Preserve the original protocol's claim-group dependence and adoption test. Do not treat three overlapping candidate lists as independent trials or the third reading as paper A's single-change signal.

## 4. What was already known?

I searched for work on finite-pool certification, active testing, selection of pretrained classifiers, routing ceilings under stochastic decoding, randomized minimax regret, robust optimization and separable LP rounding. The following primary results are the most relevant overlaps I found. The 2026 arXiv papers are treated as preprints. This is a targeted literature search, with no claim that an equivalent formulation cannot exist in another field.

**Closest precedent for label budgets.** [Kuboyama, *How Many Labels Does Model Choice Need?*, Theorems 1–2](https://arxiv.org/pdf/2609.18622#page=3) already gives exact stopping after adaptive disclosure of binary labels for a finite-pool winner and a covering program for the minimum certificate. Rounding its LP costs at most $K-1$ extra disclosed labels. The similarity is substantive. In the present problem $m-1$ instead limits the support excess of a **distribution over hidden labels**, measured before conversion into a gain gap. It gives no additive $m-1$ guarantee on the number of queries. On the positive side of the present decision the exact minimum formula directly reduces disclosure to covering the comparator deficits. That part overlaps sharply with Kuboyama.

The negative side changes the quantifiers. It suffices that **for each completion some constant** is within the threshold of the oracle. A test requiring one universal near-optimal constant can be much weaker. With one row and two opposite point masses $G=0$ always, yet neither constant works uniformly below one. The mixed relaxation itself gives $1/2$. This example distinguishes the three questions and explains why the lower witness matters.

**Closest precedent for router evaluation.** [*What Does a Routing Oracle Measure Under Stochastic Decoding?*](https://arxiv.org/abs/2607.03436) addresses the distinction between a lucky recorded output and a pre-response commitment. [Shihab et al., *Opportunity Is Not Realizability*, Theorem 2](https://arxiv.org/pdf/2608.08265#page=3) bound routing value under restricted information and develop inference for routing diagnostics. A ceiling relative to the best fixed model and the warning that a router may fail to attain it are established ideas. The distinctive question here is whether that ceiling can be ruled out on fixed requests with unknown gold labels and known per-action probabilities.

**Optimization machinery.** [Mastin et al.](https://dspace.mit.edu/entities/publication/e40f79f1-223b-469e-8327-d6c0e0613eb3) formulate randomized minimax regret as a game. The present mixture LP is a finite regret game with comparator actions, label scenarios and a separable per-request oracle. [Balsubramani and Freund](https://proceedings.mlr.press/v40/Balsubramani15.html) use a game over unknown test labels with information about classifier performance. [Bi and Tang, Theorem 2](https://arxiv.org/pdf/1610.05416#page=3) refine the Shapley–Folkman support count. [Udell and Boyd](https://arxiv.org/abs/1410.4158) bound relaxation gaps in separable optimization with few shared constraints. Here the row simplices plus one free objective coordinate yield the count directly. Even the new all-subset obstruction uses the familiar largest-deviations calculation in [Bertsimas and Sim, Proposition 1](https://www.mit.edu/~dbertsim/papers/Robust%20Optimization/The%20price%20of%20Robustness.pdf#page=3). The candidate contribution is what these ingredients certify together.

**Active evaluation and query design.** [Active Testing](https://proceedings.mlr.press/v139/kossen21a.html) studies performance estimation with adaptive acquisition. [Okanovic et al.](https://proceedings.mlr.press/v258/okanovic25a.html) study choosing pretrained classifiers with limited labels. [Li et al.](https://proceedings.mlr.press/v267/li25bp.html) study efficient LLM benchmarking via active acquisition. [Stochastic score classification](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESA.2018.36) studies the cost of learning enough outcomes to decide a score interval. Comparisons should put acquisition policies under the same deterministic stopping rule or explicitly report a different error guarantee. A probabilistic estimator can spend far fewer labels if error is permitted.

**Priority assessment.** I found no exact match in these sources for the combination of a same-pool unknown best constant, sampled single-answer probability tables, deterministic completions, compressed vocabulary bounds and checkable neighboring-prefix witnesses. That is a plausible narrow methods contribution. Claims to have introduced partial-label stopping, LP mixture bounds, the oracle gap, few fractional rows or query-efficient evaluation generally would be indefensible. The most promising stronger result is the asymmetric complexity of the two threshold decisions together with independently verifiable bounds on the best possible evidence size.

## Evidence and limits

| Proposed mechanism | What the comparison isolates | Resource charged |
|---|---|---|
| Prove opportunity impossible | All completions of stored single-answer probability rows | Disclosures plus preprocessing |
| Save annotation | Two simulated text audits with frozen thresholds | Existing answers, calibration and predictions |
| Switch citation depth | Paired saved releases with uncertain judgments | Readings, tokens, judgments and failed releases |

**Transfer.** Does grading one distinct output settle a whole task? Only if the remaining grades follow from the rubric. The task-level reviews of paper B reveal all distinct grades together. Price those individually before transferring the budget.

## Reproduction

Recreate the 12-row equality case. Inspect the neighboring witness and upper on each pool. Run `python3 scripts/label_review_audit.py --check`, `python3 scripts/label_review_any.py --check`, `python3 scripts/label_review_positive.py --check` and `python3 scripts/wo07_verify.py` for the original arrays. No fresh model inference is implied.

Start with `python3 check.py H` from the collection root. Figure inputs and transformations are in `figures.py`. Workspace paths in this guide refer to the original research tree. The comparison register identifies prior work and limits of the search.
