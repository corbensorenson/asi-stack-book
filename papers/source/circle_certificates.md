# When one extra error costs arbitrarily many labels

**B  ·  Research collection  /  14 December 2026  /  Local review draft**

Four predictors return `00000000`, `00000111`, `00111000` and `11111111`. The labels are `01000000` but the auditor sees only the first zero. Could **every** fixed predictor still be wrong more than three times? Predict whether another review is necessary. Across all 128 completions the greatest nearest distance is three. Allowing fractional labels raises the bound to four. Even two true disclosures cannot certify the stop by the rounded mixture rule.

## Abstract

A model evaluator wants to know whether choosing an action separately for each request could outperform the best fixed action by more than a given threshold. Predictions are available and gold labels are costly. We study the smallest number of actual labels that forces a verdict under every possible completion. For at most three deterministic binary classifiers, rounding the optimal global mixture upper bound down gives the exact worst completion at every transcript. With four classifiers, one label can suffice while every proof using that rounded bound requires $r+2$ labels on $4r+4$ requests. We give a repair based on counts of prediction patterns, a way to verify minimum evidence sizes, and conditional counterexamples for stochastic actions. We determine the exact minima for seven decisions on two public text pools. A blind heuristic saves 16.3% and 11.1% over the best fixed inspection orders tested at one percentage point. Both fall short of our 20% target. The strongest evidence is about the cost of certification. Practical gains from deploying a router remain unproved.

## 1. The decision and the information available

Freeze $N$ requests, $m$ feasible actions and finite sets of admissible answers $Y_i$. Action $b$ emits $z$ with probability $q_{ib}(z)$. Each request has one correct answer. An action must be chosen before a single draw. Write

$$
r_{ib}(z)=\max_a q_{ia}(z)-q_{ib}(z),\qquad
F(y)=\min_b \sum_i r_{ib}(y_i).
$$

The common first term is the expected correct count of a label-informed chooser. The subtracted term is the largest expected correct count of a constant on this same labeling. Every feasible pre-response policy is bounded above by the label-informed chooser row by row. This requires matching feasibility constraints and the same action distributions. We ask whether $F(y)>N\delta$. Equality is negative.

For a given labeling $y$, **certificate size** $C$ is the smallest $|J|$ such that all completions agreeing with $y$ on $J$ give the same answer. Fixing an inspection order instead gives a first sufficient prefix $P$. A sound evaluator actually stopping at $Q$ pays $C\le P\le Q$. In particular a theorem about $C$ alone supplies no blind acquisition algorithm. Two opposite binary constants at threshold zero need just two opposite observations to prove opportunity. An adversary can present a deterministic blind evaluator with the sole dissenting answer last.

Let $c_b=\sum_{i\in J}r_{ib}(y_i)$ and $H$ be the unread rows. For a product of admissible answer sets the exact smallest compatible total is

$$
L(J)=\min_b\left(c_b+\sum_{i\in H}\min_{z\in Y_i}r_{ib}(z)\right).
$$

The two minima commute. Proving opportunity amounts to covering one deficit per comparator. For a negative certificate we instead need $D(J)=\max_{z_H} F(y_J,z_H)\le N\delta$. The maximizing assignment must hurt all comparators simultaneously to defeat the certificate. A convenient relaxation is

$$
U(J)=\min_{w\in\Delta_m} \left[w^\top c+\sum_{i\in H}\max_z w^\top r_i(z)\right].
$$

A common weighted average bounds the minimum. Finite LP duality identifies $U$ with the best minimum **expected** total if each unread answer can be randomized. Indeed, attach simplex prices to the constraints that each expected loss exceed the common objective. Maximizing the Lagrangian then selects one best label in each unread row. Feasibility and boundedness give equality. The order of expectation and minimum matters.

## 2. A threshold at four classifiers

With deterministic predictions and binary answers, retain only rows where the predictions disagree. Unanimous rows contribute zero, regardless of the label. Keep the full denominator $N$. Each remaining true bit agrees with at least one classifier. Thus $F$ is the distance of the label string to the nearest of the $m$ prediction strings on these $d$ rows. Set $R=\lfloor N\delta\rfloor$. A negative certificate specifies a subcube covered by radius-$R$ balls centered on the classifiers. Let $C_{\mathrm{mix}}$ denote the smallest number of disclosures with $\lfloor U(J)\rfloor\le R$.

**Proposition 1.** If all distinct centers are farther apart than $2R+1$, every negative instance has $C=\max(0,d-R)$.

**Proof.** Two distinct balls cannot meet or contain adjacent points. A completion subcube is connected by one-bit changes. It must be covered by just one ball, so making every free bit disagree with that center gives at most $R$ free bits. Conversely a center within distance $R$ of the actual truth has at least $d-R$ matching coordinates. Fix that many. If $R\ge d$ no evidence is needed. $\square$

**Lemma 2.** For $m\le3$, $D=\lfloor U\rfloor$ at every transcript. For $m\le5$, $D\ge\lfloor U\rfloor-1$.

**Proof.** The randomized-label LP maximizes a scalar under $m$ inequalities requiring every expected comparator loss to reach that scalar. Each unread bit has a marginal in $[0,1]$. Choose an optimal vertex. If $s$ marginals are interior, the $s$ free coordinates and the objective scalar require at least $s+1$ independent active comparator inequalities. Hence $s\le m-1$.

Rounding to nearest loses at most $s/2$ per comparator. To lose a full unit for $m\le3$ requires $s=2$ with both coordinates exactly half. There are four ways to break the ties. A comparator loses a full unit only when both rounded bits match its predictions, excluding at most one choice. Three comparators cannot exclude all four. Thus some rounding loses strictly less than one simultaneously. As $D$ is integral and $D\le U$, the first conclusion follows. For $m\le5$ the only way to lose two units requires four tied bits. Five comparators cannot exclude all sixteen roundings. A loss strictly below two proves the second conclusion. $\square$

**Theorem 3.** For every $r\ge1$ there are four deterministic binary classifiers, a negative labeling and a threshold on $4r+4$ requests with

$$
C=1,\qquad C_{\mathrm{mix}}=r+2.
$$

Combined with Lemma 2, four is the fewest classifiers for any such separation in this model.

An earlier five-classifier witness could not settle the threshold at four. This family and the tie argument settle both sides.

**Construction.** Put $L=2r+1$. For $a,b\in\{0,1\}$ the four predictions are

$$
p_{ab}=(ab,ab,a^L,b^L),\qquad y=(0,1,0^L,0^L),\qquad R=2r+1.
$$

Here $ab$ means multiplication and the superscript denotes repetition. Use $\delta=R/N$. In the smallest case the predictions are `00000000`, `00000111`, `00111000` and `11111111`. The truth is `01000000`.

**Why one answer suffices.** Reveal the first zero. If the second bit is one, each classifier already has one error and block majorities add at most $2r$. If the second bit is zero, any majority choice other than $(1,1)$ adds at most $2r$ with zero leading errors. When both majorities are one, let the counts of ones be $r+s,r+t$ with $s,t\ge1$. Choosing $(0,1)$ or $(1,0)$ gives a smaller distance of $2r+1-|s-t|$ and zero leading errors. This proves the negative decision. With nothing revealed set both leading bits to one and put exactly $r$ ones in each block. The closest distance is $2r+2$. Thus $C=1$.

**Why even the rounded LP needs $r+2$.** Consider any $r+1$ actual disclosures. If neither block contains more than $r$ disclosed zeros, keep the leading bits at their true values and set the expected number of ones in each block to $r+1/2$. This is feasible independently on the free sites. Every classifier incurs $2r+2$ expected errors. Otherwise all $r+1$ disclosures lie in one block. Give it $r$ ones, give the other an expected $r+1/2$ ones and let the leading bits have an expected sum of $3/2$. A comparator with leading zeros loses at least $3/2+r+r+1/2$. The comparator with leading ones loses $1/2+(r+1)+(r+1/2)$. Both totals reach $2r+2$. In either case every common mixture is defeated. Monotonicity covers all smaller sets.

Reveal the first zero and $r+1$ zeros in the first block. Mix $p_{00},p_{01}$ equally. At most one leading error, at most $r$ first-block errors and exactly $r+1/2$ expected second-block errors give $U\le2r+3/2$. Rounding down suffices. $\square$

![Minimum true disclosures on the four-classifier family. Each point is a different pool. The gap is in proof length, even though the error bound misses by a single unit.](figure.svg)

### How much of this survives?

**Score perturbations.** Replace the point mass at each prediction by probabilities $(1+\gamma)/2$ on its predicted label and $(1-\gamma)/2$ on the alternative. Every regret scales by $\gamma$. For the unrounded bound set $N\delta=\gamma(R+3/4)$. The same two certificate sizes hold, with slack at least $\gamma/4$ in the comparisons determining them. Changing each entry by at most $\epsilon$ changes each regret by at most $2\epsilon$, hence both maxima and mixture values by at most $2N\epsilon$. The separation therefore survives normalized perturbations with $\epsilon<\gamma/(8N)$. One can put $\delta=0.01$ by setting $\gamma=0.01N/(R+3/4)$. This constructs weakly differentiated stochastic actions. The allowable perturbation shrinks with $N$. Neither a generic small-threshold claim nor a four-action minimality claim follows for arbitrary stochastic predictions.

**A limitation even in the binary model.** Let $h$ disagreement bits remain. Fair independent hidden bits imply $U\ge h/2$. Lemma 2 implies $C\ge\max(0,d-2R-3)$ for $m\le5$, since $h\ge2R+4$ would force $D\ge R+1$. A single center always gives $C_{\mathrm{mix}}\le\max(0,d-R)$ on a negative instance. When $d$ greatly exceeds $2R$, even this crude comparison limits the relative separation.

**An exact repair.** Group unread rows by their prediction vector, complementing the row if necessary so classifier zero predicts zero. With five actions there are at most 15 disagreement types. If a type has $n_j$ rows, its only unknown is an integer count $x_j$ of canonical ones. For a column predicting zero the loss is $x_j$, otherwise $n_j-x_j$. Test feasibility of reaching $R+1$ for every comparator. A witness gives counts. For impossibility split an integer interval into two until each leaf has a mixture whose maximum over the remaining box is below $R+1$. The maximum of a linear function over a box is attained at a corner. The checker uses integer arithmetic for both kinds of evidence. Search can still be expensive. On the four-action family a single split separating the possible leading counts suffices.

## 3. Checking a shortest proof

The global mixture objective is piecewise linear in $w$. On a hidden binary disagreement its cost is $\max(s,1-s)$ where $s$ is the weight on one prediction group. Enumerate the vertices cut out by simplex faces and walls $s=1/2$. This set contains a minimizer for every disclosure subset because the objective is affine in each resulting cell. There are 3, 6, 11 and 25 candidate weights for two through five actions. For a fixed weight each disclosure subtracts a known nonnegative savings. Taking the largest savings first solves the offline subset problem for that weight. Minimize across weights to obtain $C_{\mathrm{mix}}$, hence exact $C$ through three actions.

For four or five actions suppose a sufficient set of size $k+1$ is known. To prove optimality it suffices to exclude all size-$k$ subsets, since a shorter certificate could be padded. Lemma 2 removes every subset with $U\ge R+2$. Group remaining candidates by true per-comparator error vectors. For each vertex enumerate only group counts that save enough to get strictly below $R+2$. A bounded-knapsack calculation prunes prefixes that cannot reach that amount. The union covers every remaining contender. For each, exhibit a hidden completion with all losses at least $R+1$. If this fails and a smaller sufficient set is found, repeat. The procedure may be exponential. It completed on both negative text decisions with 155 and 2,660 candidate count vectors respectively.

For a positive instance a set must give each comparator at least $R+1$ known errors, since a chosen comparator could get every unread bit right. A sufficient subset and a nonnegative weighting of comparators prove optimality whenever the sum of the largest $k-1$ weighted row losses falls short of $(R+1)\sum_b w_b$ and $k$ disclosures suffice. This worked on all five positive text decisions. The evidence verifier checks the arithmetic independently of optimization.

## 4. Conditional counterexamples for arbitrary answer spaces

For a negative instance consider a candidate certificate $J$ of size $k$. Fix any full alternative labeling $z$. Write $g_{ib}=r_{ib}(y_i)$, $a_{ib}=r_{ib}(z_i)$, $d_{ib}=a_{ib}-g_{ib}$ and $M_b=\sum_i a_{ib}-N\delta$. Patch the alternative with the actual labels on $J$. Because the decision must still be negative, **some** comparator $b$ must obey

$$
\sum_{i\in J}d_{ib}\ge M_b.
$$

For one witness, taking the sum of the $k$ largest damages in each column can refute every possible comparator. The earlier analysis used this test. A failed test leaves useful information about which rows $J$ could contain.

**Proposition 4.** Branch on each remaining comparator. Along the path let the necessary inequalities be $\sum_{i\in J}D_{ij}\ge t_j$. Choose another alternative labeling specifically for this path. For each new comparator and any nonnegative prices $\lambda_j$, prune that branch if

$$
T_k\left(d_{\cdot b}+D\lambda\right)<M_b+t^\top\lambda ,
$$

where $T_k$ sums the $k$ largest entries. A tree that prunes all branches proves $C\ge k+1$.

**Proof.** Add the priced path inequalities to the new necessary inequality. No $k$ rows can reach the resulting right side if the displayed strict comparison holds. Every certificate has at least one permissible branch at each node, hence cannot survive an entirely closed tree. A smaller certificate could be padded. $\square$

For search, minimize the left side minus the priced contribution by coordinate bisection. Alternate with a capped-regret optimization using $T_k(x)\le k\tau+\sum_i(x_i-\tau)_+$. These steps need not converge. The integer checker rounds each complete table down before computing both damage and margin. Every patched sum is then a lower bound, so the same necessary inequality holds. This distinction matters because the damages can be signed. Only the saved token choices and prices matter for validity.

On the two language model pools, the proof trees improve unrestricted minima from at least 34 and 70 to at least **48 and 91**, using 38 and 9 alternative assignments respectively. Sufficient sets of 61 and 127 remain. The exact minima are open. See the report for filtered results, search costs and failed approaches.

## 5. Auditing the policy one actually has

For a fixed deterministic binary router define $d_b$ as the number of positions where its prediction differs from comparator $b$. Let $l_b$ count disclosed disagreements on which the router is wrong and let $w_b$ count its disclosed wins. Then the exact upper and lower advantages over the best fixed comparator are

$$
\min_b(d_b-2l_b),\qquad \min_b(2w_b-d_b).
$$

On every disagreement exactly one prediction is right. Giving every unread label to the router reaches all upper endpoints simultaneously. Giving it the opposite label reaches all lower endpoints simultaneously. This assumes that the possible hidden labels are unrestricted binary answers and the predictions were frozen independently of the audit.

Let $L_b$ count all router losses on disagreements with $b$ and $k_b=\max(0,\lceil(d_b-R)/2\rceil)$. The exact shortest negative proof is $\min_{b:L_b\ge k_b}k_b$. Indeed a certificate needs to accumulate $k_b$ losses for at least one comparator, and disclosing just those losses suffices. In particular, any fixed action within $R$ disagreements rules out a worthwhile gain **without labels**. For a deterministic multiclass router this last implication remains valid, although a disagreement can now be a loss for both.

On our locked SMS pool the ideal oracle could improve by 11 correct answers. The frozen length-based router differed from a fixed action on only eight requests. At a one-point threshold the oracle question was positive while the real router could immediately be dismissed. On IMDb the shortest negative proof for the router needed five answers. Inspecting the closest comparator's disagreements first took seven, compared with 24 in the locked audit. The seven-answer strategy is retrospective.

## 6. What the experiments establish

The frozen experiment used two independent public text sources, 1,024 requests each, five deterministic classifiers per source and 256 development labels per source. We simulated hiding already available labels. At one percentage point the shortest proofs of opportunity required 21 SMS labels and 14 IMDb labels. The blind adaptive policy required 36 and 24. The best of six fixed acquisition orders required 43 and 27. Costs of learning acquisition scores and computing every action count against practical savings. The full report gives all seven distinct comparisons, including those lost to simpler methods.

There were real integrality gaps. On a retrospective scan of 1,240 distinct IMDb disclosures across the locked transcripts, 31 rounded LP upper bounds exceeded the deterministic worst case by one. Zero of 337 SMS disclosures showed a gap. These disclosures overlap. No such gap delayed a locked single-query verdict. The theorem is a worst-case warning and the exact checker is a way to diagnose it. The evidence favors prioritizing acquisition on these two tasks.

## 7. Relationship to earlier work

- [Liu and Mande](https://arxiv.org/abs/2309.15026) study the ratio of query cost to instance-specific optimum. [Kuboyama](https://arxiv.org/abs/2609.18622) already treats deterministic adaptive stopping and covering certificates for model choice. Our positive certificate uses the same covering logic. On the negative side a different comparator can witness each completion.
- [Cohen et al.](https://sites.bu.edu/mark/files/2018/02/78-covering-radius.pdf) survey covering radii. Complementing every bit of a candidate completion relates the maximum nearest distance to the minimum farthest distance, the [closest-string problem](https://mazumdar.ucsd.edu/papers/radius_isit.pdf). Fixed disclosed bits add per-center offsets. [Alon, Bukh and Polyanskiy, Proposition 4](https://people.lids.mit.edu/yp/homepage/data/listdecoding.pdf#page=4) already round a fractional center using the small number of interior coordinates. The possible contribution here concerns the number of disclosures a residual rounding error can cost.
- [Implicit hitting sets](https://karthik.ise.illinois.edu/pubs/implicit-hitting-set.pdf) and [budgeted uncertainty](https://www.mit.edu/~dbertsim/papers/Robust%20Optimization/The%20price%20of%20Robustness.pdf#page=3) supply standard separation and largest-deviation arguments. The conditional tree uses those ingredients to rule out whole classes of disclosures with one assignment per branch.
- [DISCERN](https://arxiv.org/abs/2609.17560) exploits disagreement for statistical model-update audits. [Active Testing](https://proceedings.mlr.press/v139/kossen21a.html) studies efficient performance estimation. [Routing opportunity diagnostics](https://arxiv.org/abs/2608.08265) separate information available to a router from oracle opportunity. We certify fixed pools under all completions. We do not make population-level or deployment claims.

## 8. A short certificate a reader can verify

On the primary SMS question index only disagreements in original order starting at zero. Disclose rows

`0 2 4 6 7 9 12 13 18 21 23 25 27 28 31 35 36 38 39 42 43`.

These induce losses $(12,11,11,11,11)$. Each exceeds ten. Conversely consider only columns 2, 4 and 5 (one-based). Of the 44 disagreements, three rows err in all three columns, six in two, sixteen in one and nineteen in none. Even the best twenty rows supply at most $9+12+11=32$ of the required 33 errors. Unanimous rows add nothing. This proves both inequalities for the actual labeling without trusting a solver. The archive includes the full disagreement patterns.

## 9. When several answers may pass

**Predict before reading on.** Seven routing policies answer the same 32 tasks. The best fixed policy succeeds 21 times. A special oracle succeeds 24 times. If you could always pick the right one of the seven, would you get 24?

**Answer.** You would get **23**. On nine tasks every ordinary policy failed the recorded answer check. On the other 23 at least one passed. The book's special oracle receives the gold route and, for nonterminal routes, can search the underlying candidates using the answer rubric. Its menu differs from the seven completed outputs. The original 24 remains a valid record of that procedure. Subtracting 21 from 24 would overstate the opportunity for this particular seven-way selector by one success.

| Same 32 tasks, different choices | Best fixed | Choose the best available output per task | Extra successes |
|---|---:|---:|---:|
| Seven ordinary routing policies | 21 | 23 | 2 |
| Four stopping policies | 12 | 14 | 2 |

The second comparison is useful in class. Direct generation, adaptive stopping and verifier-gated stopping each got 12 right. Fixed deliberation got 11. Its two repairs and three corruptions disappear in the net loss of one. The union of all four policies' successes reaches 14. **A policy can lose on average and still supply every additional success in a portfolio.** Even the direct and fixed outputs alone attain that union in hindsight.

**Transfer question.** Would a learned router therefore improve accuracy by 6.25 percentage points? That is the ceiling on these saved outputs. A stopping selector must find the two useful repairs without seeing their grades and without giving back its gains elsewhere. The record charges a matched three-candidate budget. Simulating selection does not demonstrate reduced generation cost. Route-label agreement, answer-rubric success, authorization and useful completion must be reported separately.

### How many reviews would prove it?

We treated one review as disclosing which outputs pass on **one task**. Before a review we know which recorded answers are identical within that task. We allow any subset of distinct answers to pass, including none. Identical answers must have the same grade. Unreviewed tasks can vary independently. This is a deliberately broad uncertainty model for an auditor with hidden rubrics. The original book experiment already had the grades.

| Minimum number of task reviews, chosen with hindsight | Seven routes | Four stopping rules |
|---|---:|---:|
| Certify at least one extra success | 2 | 2 |
| Certify at least two extra successes | **4** | **5** |
| Rule out three or more extra successes | **27** | **22** |

These are separate questions about the very same completed rows. Certifying a lower bound on the gain can be much cheaper than certifying an upper bound. The numbers give a retrospective minimum for a whole-task review, not a blind ordering algorithm or a bill for individual annotations.

**Check the four-row proof yourself.** Use the fixed order LLM-first, hard rule, learned router, semantic cache, LLM-first tool agent, modular tool system and full reflexive route. Each 1 means that the answer passed. These task labels abbreviate `m6-` IDs.

| Task | Seven grades | What the row demonstrates |
|---|---|---|
| 06 | `0000001` | Only the final policy succeeds. |
| 09 | `0110000` | The final policy fails and another succeeds. |
| 10 | `0000001` | Only the final policy succeeds again. |
| 11 | `1111110` | The final policy fails a second time. |

Every fixed choice misses at least two available successes among the four rows. No future revelation can remove these misses. The checker also rules out every three-row proof. The five-row stopping witness uses tasks 05, 11, 12, 16 and 26. These two classifications reuse one pool. They are not independent replications.

### Derivation and independent check

Let $y_{ij}$ denote the binary grade of policy $j$ on task $i$ and $b_i=\max_j y_{ij}$. Then the number of successes an all-knowing selector can add is

$$
G=\sum_i b_i-\max_j\sum_i y_{ij}=\min_j\sum_i(b_i-y_{ij}).
$$

On revealed rows count the missed successes for each policy. A positive certificate for $G\ge k$ needs at least $k$ misses per policy. This is sufficient by nonnegativity and necessary because all hidden rows may fail uniformly. The minimum is a set multicover problem. This argument allows several distinct answers to pass. The binary-classifier rounding theorem above has different hypotheses.

To search for a completion reaching $k$, on each hidden row it suffices to let **one answer class** pass. Starting with several passing classes, retain one. Its members still have zero misses, and the other classes can only gain misses. Starting with none, giving one class credit also decreases no miss count. The program tracks the remaining miss counts capped at $k$. If a completion reverses the proposed verdict, any sufficient certificate must disclose at least one row on which it differs from the actual grades. Branch on those rows.

A second check avoids that search. For routing, 27 separate single-row changes can each produce a third extra success. All 27 rows must be reviewed. For stopping, 17 rows are mandatory this way. Among the rest, 23 pairs can reverse the verdict when changed together. An exhaustive minimum vertex cover of those pairs requires five further rows. For each upper bound, direct enumeration over the remaining hidden answer classes rules out a reversal. These matching lower and upper checks establish the two negative minima for this audit model.

## Appendix · Seven locked decisions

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

The tested action menu has five frozen classifiers. Predictions were computed on the full pool. Existing labels were hidden in simulation. At the primary threshold, savings over the best fixed order tested were $7/43$ and $3/27$. A predeclared gain of at least one fifth on both pools would have advanced the acquisition claim. Neither cleared it. Estimating patterns from development labels and processing every prediction also cost work.

## Evidence and limits

| Proposed mechanism | What the comparison isolates | Resource charged |
|---|---|---|
| Stronger certificate | Actual completion versus an optimized common mixture | Hidden rows disclosed |
| Faster audit | Frozen heuristic versus six fixed orders on SMS and IMDb | Disclosures, full predictions and development data |
| Choose among saved outputs | One task grade vector including identical-answer constraints | Whole reviews, unequal numbers of judgments |

**Transfer.** Would duplicating a fifth classifier repair the example? A duplicate adds no new center or mixture. A new prediction can alter both the geometry and the decision. The proof concerns a specific relaxation.

## Reproduction

Fix the first zero and enumerate the seven remaining bits. Then sum the three selected columns on SMS. The supplied checker also verifies the task-review extrema. Run `python3 scripts/wo07_verify.py` for the complete original evidence, including the two negative decisions. Paper H handles vocabulary restrictions and the cost of locating a witness.

Start with `python3 check.py B` from the collection root. Figure inputs and transformations are in `figures.py`. Workspace paths in this guide refer to the original research tree. The comparison register identifies prior work and limits of the search.
