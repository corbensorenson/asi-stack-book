# When a better estimate makes a worse decision

**D  ·  Research collection  /  14 December 2026  /  Local review draft**

Two predictors compete on a two-step continuation. One estimate of their score difference has less than 0.2% of the other's variance. Which should make a single-path decision? At $\epsilon=1/5$ the lower-variance estimate selects the better predictor only one time in five.

## Abstract

A language model evaluator can score a sampled token or integrate the log score over its next-token distribution. Either estimator is unbiased for a fixed intervention. What if the estimate is used to choose the intervention? We construct two-step, full-support binary language models in which conditional integration reduces variance by an arbitrarily large factor while the probability of selecting the better intervention falls from arbitrarily close to one to arbitrarily close to zero. This persists for any fixed simulation budget even when both candidates approach the reference in every conditional likelihood ratio. The near-reference example has a vanishing gain. We give a separate fixed-gain example with unbounded scores, a finite-tree criterion for a predictable correction to recover the right choice on every path, and a testable limitation on rules using only the current logits. Real cache measurements favor integration on average. The counterexamples explain why evaluating the decision still matters.

## 1. The decision

Fix a prompt and a reference distribution $P$ over $n$ successive tokens, generated using its own history. Two equally eligible predictors have positive conditional probabilities $Q_0,Q_1$. Their score difference at step $t$ is

$$
s_t=\log\frac{Q_1(Y_t\mid Y_{<t})}{Q_0(Y_t\mid Y_{<t})},
\qquad m_t=\mathbb E_P[s_t\mid Y_{<t}].
$$

Use total nats in this note. Write $S=\sum_t s_t$, $M=\sum_t m_t$ and $\mu=\mathbb E S=\mathbb E M$. Assume $\mu>0$. The better predictor is 1. Given $k$ independent paths choose it if the average score difference is strictly positive. An independent path then earns expected advantage $\mu$ times the probability of choosing 1. Probability of correct selection is therefore exactly the fraction of attainable gain captured for this two-action problem.

Replacing each summand by its mean given the past is different from taking one conditional expectation of the total. Earlier tokens help determine later $m_t$. [Amini, Vieira and Cotterell](https://arxiv.org/abs/2504.10637) studied the tokenwise KL estimator. [Re et al., Appendix C.2.4](https://arxiv.org/pdf/2610.11399#page=24) already show that the conditional estimator can have greater variance. We ask what happens **when it has much smaller variance**.

## 2. A separation arbitrarily near the reference

**Proposition 1.** For each fixed $k\ge1$, there exist two-token binary models with full support such that, along a sequence of instances,

$$
 \max_{a,h,y}|\log(Q_a(y\mid h)/P(y\mid h))|\to0,\qquad
 \frac{\operatorname{Var} M}{\operatorname{Var} S}\to0,\qquad
 P(\bar S_k>0)\to1,\quad P(\bar M_k>0)\to0 .
$$

Here $h$ ranges over every history before either token. A predictable interpolation between the two estimates achieves the correct decision on every path of these instances.

**Realizing a score pair.** Given $u>0>v$, set

$$
 Q_0(0)=\frac{1-\exp(v)}{\exp(u)-\exp(v)},\qquad
 Q_1(0)=\exp(u) Q_0(0),\qquad Q_1(1)=\exp(v) Q_0(1).
$$

Both distributions are normalized and strictly positive. The log scores are exactly $(u,v)$. A pair $(0,0)$ is realized by identical distributions. This step is essential because arbitrary arrays of rewards need not be likelihood ratios.

**Construction.** Take $0<\epsilon\le1/5$, $d=\epsilon^2$, $R=1/\epsilon-1+\epsilon$ and $c=\epsilon^4$. Use the following scores multiplied by $c$ before applying the realization above.

| History | $P(0)$ | Score on 0 before scaling | Score on 1 before scaling |
|---|---:|---:|---:|
| Root | $1-\epsilon$ | $1$ | $-R$ |
| After 0 | $1/2$ | $0$ | $0$ |
| After 1 | $1-d$ | $R+1$ | $R+1-R/d$ |

After zero choose both predictors fair. The unscaled conditional means at the root and after one are $-\epsilon^2$ and $1$. Let $I$ indicate an initial one and $J$ indicate two ones. Thus $P(I=1)=\epsilon$ and $P(J=1)=\epsilon d$. Direct substitution gives

$$
 S/c=1-(R/d)J,\qquad M/c=-\epsilon^2+I,\qquad
 \mu/c=\epsilon-\epsilon^2.
$$

The variance ratio is $\epsilon(1-\epsilon)/[\epsilon R^2(1/d-\epsilon)]$, asymptotic to $\epsilon^4$. Without a path ending in two ones the sampled score selects 1. Without any first bit of one the conditional score selects 0. Union bounds give

$$
 P(\bar S_k>0)\ge1-k\epsilon d,\qquad P(\bar M_k>0)\le k\epsilon.
$$

The conclusions also hold for budgets satisfying $k\epsilon\to0$.

**Closeness.** For the realization above, as $u,v\to0$ with opposite signs, $Q_0(1)=(\exp(u)-1)/(\exp(u)-\exp(v))$ is asymptotic to $u/(u-v)$ by the mean value theorem. At the root that fraction is $1/(1+R)\sim \epsilon$. On the rare branch it is $d(R+1)/R\sim d$. The largest scaled score has magnitude $O(\epsilon)$, so both expansions apply and multiplying by the log-ratio factors preserves the limits. The complementary probabilities tend to one. With finitely many histories this proves uniform relative convergence.

**A perfect correction on this family.** For any predictable $0\le r_t\le1$ define

$$
 T=\sum_t[m_t+r_t(s_t-m_t)] .
$$

Iterated expectation gives $\mathbb E T=\mu$. Take $r_1=1/(1+R)$ and $r_2=0$. The two possible totals differ by $c[r_1(1+R)-1]=0$. Hence $T=\mu$ exactly. This rule uses knowledge of the construction. It does not establish that the appropriate weight can be inferred cheaply in a language model.

**Numerical witness.** At $\epsilon=.01$ and $k=8$, the variance ratio is $1.01\times10^{-8}$. Sampled selection succeeds with probability .999992 and conditional selection with probability .077255. The true advantage is just $9.9\times10^{-11}$ nats. The rational arithmetic check separates the exact score identities from the floating-point normalization check.

## 3. What the small margin costs

If a score estimate is bounded above by $B$ and has positive mean $\mu$, then $\mu\le B P(\bar M_k>0)$ for an average of such estimates. Thus a bounded positive margin and a uniform score bound exclude the extreme failure above. More generally, by the one-sided variance inequality,

$$
 P(\bar M_k\le0)\le
 \frac{\operatorname{Var}M}{\operatorname{Var}M+k\mu^2}.
$$

A small variance **relative to the square of the margin** is useful. A small variance relative to a competitor can coexist with very poor decisions.

**Proposition 2.** If the uniform score bound is dropped, absolute regret can approach one nat while the variance ratio and selection probabilities have the limits of Proposition 1.

Use the same tree with $d=\epsilon^4$, $R=2/\epsilon-1$, $c=1$ and last score $R+1-1/(2d)$. The root mean is $-1$. The rare-branch mean is $R+1/2$. Therefore

$$
 S=1-J/(2d),\qquad M=-1+(R+1/2)I,\qquad\mu=1-\epsilon/2.
$$

The variances are $(\epsilon/d-\epsilon^2)/4$ and $\epsilon(1-\epsilon)(R+1/2)^2$ respectively. Their conditional-to-sampled ratio is asymptotic to $16\epsilon^2$. The same union bounds apply. Keeping the first observed score and integrating the second gives either $1$ or $1/2$. The enumerator verifies these identities using rational numbers. Its normalized probability examples multiply all scores by $d$ for numerical stability. The unscaled existence statement follows from the positive realization formula.

## 4. When can one path be sufficient?

Suppose the better action is known for analysis. Orient the difference toward that action. At each internal node $v$ let $p$ be the reference probability of its left child, $s_0,s_1$ the two scores and $m=ps_0+(1-p)s_1$. Define $W(v)$ as the greatest worst-case corrected score still obtainable below that node, using predictable retention fractions in $[0,1]$. Set $W=0$ at leaves.

**Proposition 3.** Write $A=W(v0)$, $B=W(v1)$ and $g=s_0-s_1$. If $g=0$, take $r=0$. Otherwise take $r$ equal to $(B-A)/g$ clipped to $[0,1]$. Then

$$
 W(v)=m+\min\{A+r(1-p)g,\ B-rpg\}.
$$

Indeed each possible child admits its own continuation policy, but the current $r$ must be chosen before observing the child. Optimizing the smaller of two affine functions with opposite slopes gives the clipped crossing above. Backward induction proves the recursion. The root is positive exactly when one predictable rule achieves a strict win on every path. At zero a tie convention matters. Below zero every such rule loses on at least one positive-probability path.

There is also a simple relation to opportunity estimation. For a finite set of unbiased action scores, subtract the score for a true best action from the sample maximum. The difference is pointwise nonnegative. Its expectation vanishes precisely when that action is always among the maximizers, up to null sets. Thus in the binary case a nonnegative root certifies that a correction making the upper estimate tight exists. The recursion needs the tree and orientation. Running it on an exponentially large tree to discover the best action would defeat its purpose.

**Why the current logits are insufficient.** Use fair bits with root scores $(1,-1)$. In tree A let the two second-step means be $(1/4,1/4)$. In tree B take $(-3/4,5/4)$. Realize each mean $z$ with scores $(z+2,z-2)$. Both trees have the same root distributions and total gap $1/4$. Conditional on the first bit, even the best worst-case second-step correction cannot exceed that branch mean. Thus A requires $r_1<1/4$ for a strict win and B requires $r_1>3/4$. Both are individually feasible. No rule using only the current root distributions, even augmented with the true overall margin, can guarantee both.

**Independent check.** A linear program with one variable per internal node and one constraint per path agreed with the recursion on 400 random trees of depths one through four to $1.34\times10^{-15}$. On a complete fair two-step grid with both predictors' three probabilities drawn from $\{.1,.25,.5,.75,.9\}$, 7,152 pairs had unequal expected gain. A strict positive margin was attainable for 4,988, impossible even allowing ties for 636, and exactly on the boundary for 1,528. Among the 4,816 without a sampled or conditional tie, 224 had lower conditional variance and worse selection. These are counts on a specified grid, with a $10^{-10}$ comparison tolerance. They estimate no natural frequency.

## 5. Enumerating the four leaves

For the first construction choose $k=1$, $\epsilon=1/5$. The probabilities for 00, 01, 10 and 11 are $.4,.4,.192,.008$. Divide scores by $c=.0016$. Sampled totals are $1,1,1,-104$ and conditional totals are $-.04,-.04,.96,.96$. Their means agree because the exceptional last leaf removes $.008\cdot105=.84$ from one. A preliminary correction retains the first increment and integrates the second, giving $1,1,-3.2,-3.2$ in these units. The **fractional** retention in Proposition 1 is needed to equalize them.

| Estimator in units of $c$ | Mean | Variance | Chance of choosing 1 |
|---|---:|---:|---:|
| Sampled | .16 | 87.4944 | .992 |
| Conditional | .16 | .16 | .2 |
| Equalized | .16 | 0 | 1 |

The table uses the positive-law realization at each node. On equal estimates the rule chooses zero. Ties are absent in this example. The exact mean is .000256 nats. At general $k$, count successes by comparing the binomial counts of 11 and of initial 1 with $kd/R$ and $k\epsilon^2$ respectively, strictly below the first threshold for sampled selection and strictly above the second for conditional selection.

![Exact probabilities of selecting the better action in the local family. Eight paths per decision, strict positive rule. The gain itself tends to zero.](figure.svg)

## A case with a known answer

We trained pooled, code-specific and prose-specific byte bigrams on 80 excerpts from the earlier cache study. At a new prompt the inexpensive policy selects the table with the highest prefix likelihood. It never sees the domain label. Use the first 64 tokens as the prompt and the next 64 for the observed-text check. This transfer uses the code and prose subsets of the same document splits as the cache study. Its two splits are disjoint from one another.

There are two controlled reference models on each prompt. The null samples from the pooled table. The adaptive reference estimates each row from the prefix transitions plus four pseudo-observations from the pooled row. These laws are constructed. They make it possible to compute the **true** opportunity over a 64-byte continuation by backward recursion, independently verified by propagating state probabilities forward. Every action has an expected log gain at each byte state. Sum those gains weighted by the probability of visiting that state, then maximize once before the sequence.

| Reference and sample | Exact opportunity | Sampled $[L,U]$ | Conditional $[L,U]$ |
|---|---:|---:|---:|
| Null, 128 documents, 2+2 paths | 0 | [−0.309, 0.031] | [0, 0] |
| Adaptive, 128 documents, 2+2 paths | 19.798 | [13.091, 24.585] | [18.954, 19.657] |
| Null, 64 new documents, 32+32 paths | 0 | [0, 0] | [0, 0] |
| Adaptive, 64 new documents, 32+32 paths | 23.111 | [22.675, 23.684] | [23.188, 23.188] |

All entries are millinats per byte. The observed conditional upper value on 128 documents is below the exact truth. That is a useful illustration of why these two estimates are not a confidence interval. Both methods reached the right screening decisions at these endpoints. See the predeclared comparison and full estimates.

### A neural pilot where integration helped

On SmolLM2-135M-Instruct the four-bit cache is the anchor. Six alternatives preserve one equal group of keys at eight bits. Compare against the fixed group chosen on prior calibration. A prompt fixes 128 compressed tokens and one input token. Paths come from the uncompressed model. Each chosen action is replayed against independent reference histories.

I reconstructed the old 16-prompt result from the original path vectors, then sampled 32 new prompts, eight each from prose, code, questions and math. Use every split of 16 paths into eight for selection and eight for evaluation. Average within a prompt before any inference. Higher is better, in millinats per token relative to the calibrated fixed choice.

| Data | Fresh value of sampled choice | Fresh value of conditional choice | Paired improvement, 95% interval | Positive prompts |
|---|---:|---:|---:|---:|
| Archived | −0.239 | +0.568 | +0.807 [0.516, 1.100] | 16/16 |
| New | −0.677 | +0.086 | +0.764 [0.573, 0.968] | 29/32 |

The better selector replicated. Its apparent advantage over the fixed group shrank sharply. The new conditional choice's interval against fixed was [−0.095, 0.287]. Re-evaluating the paired improvement using only sampled tokens on the fresh paths gave +0.376 [−0.810, 1.391]. It is easy to mistake a change in estimator precision for a change in what the system can do.

## 6. Scope and prior art

Control variates for selecting simulated alternatives have a substantial literature, including [Nelson and Staum](https://users.iems.northwestern.edu/~nelsonb/Publications/NelsonStaum.pdf). [Potential estimators for language models](https://arxiv.org/abs/2610.11399) exploit next-token distributions. [Information relaxation](https://ideas.repec.org/a/inm/oropre/v58y2010i4-part-1p785-801.html) and [constrained superhedging](https://arxiv.org/abs/1402.2599) are relevant precedents for optimizing predictable penalties and worst-case path guarantees. The backward recursion here is elementary dynamic programming.

The candidate theoretical contribution is the pair of normalized autoregressive separations, particularly the uniform conditional likelihood-ratio limit, together with the decision criterion and its information restriction. We have not established priority. The constructions compare two predictors scored against a shared external reference. They do not give a variance reversal theorem for a single KL to that reference, a universal recommendation against integration, or a claim about answer accuracy. The companion experiments test the opposite possibility in practice.

In the controlled comparison each pair reports fresh evaluation of a selected table followed by its selection-sample score, both relative to the same fixed table. For decisions, future information is decisive. On 32 saved stopping tasks, fixed deliberation repaired two direct failures and corrupted three successes. Their net change hides all five switches. In a citation exercise choosing the three gains in hindsight required 432 candidate readings, versus 426 first-only. Those labels were unavailable at decision time. Neither exercise compares estimator variances. All generated candidates count, including the losers.

## Evidence and limits

| Proposed mechanism | What the comparison isolates | Resource charged |
|---|---|---|
| Reduce score noise | Same realized histories and opposite signs of score differences | Independent reference paths and vocabulary sums |
| Improve a real selection | Disjoint paths in a controlled law and neural pilot | All evaluated actions and evaluation continuations |

**Transfer.** Hold the margin strictly positive and impose a fixed upper bound on each estimate. Can selection probability approach zero? The mean divided by the upper bound forbids it. The second construction drops that bound.

## Reproduction

Enumerate the four leaves above. `python3 scripts/wo06_separation.py` and `scripts/wo06_local.py` in the original workspace cover the examples. The controlled study is in `wo06/transfer.json`. Fixed-score unbiasedness has no implication of optimal selection.

Start with `python3 check.py D` from the collection root. Figure inputs and transformations are in `figures.py`. Workspace paths in this guide refer to the original research tree. The comparison register identifies prior work and limits of the search.
