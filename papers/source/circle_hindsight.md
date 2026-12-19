# How much of an adaptive inference oracle is hindsight?

**G  ·  Research collection  /  14 December 2026  /  Local review draft**

At the end of one prompt the system has enough space to preserve one group of cache keys at higher precision. Should we pay for a router if a replay promises 17.337 millinats per token? A decision made after seeing a generated answer earned that much on the very same answer. Its fresh gain was 3.033 against a fixed upgrade's 3.989. The gap changes the experiment worth running.

## Abstract

We audit a fixed action menu at four information levels and measure the fresh value of choices made from simulated continuations. We separate a label-resampling control from coherent path generation. With a predeclared 0.5 millinat research threshold, conditional integration supported stopping on the channel codec and left HQQ unresolved. A 4,096-continuation replication confirmed the channel decision on a new finite panel. Accuracy and serving cost require separate measurements.

## Timeline for one request

1. Store a compressed prefix and observe the next input token. Only prompt features, fixed parameters and prior calibration are then available.
2. In a recorded continuation, freeze each later history. Changing a target alone leaves those histories visible. Replacing the target with an independent draw here measures label sensitivity.
3. Instead generate a whole trajectory from the reference. A new first token now changes all later contexts. Score all actions on the same path.
4. Select with one set of complete paths. Score that choice and the fixed comparator on disjoint paths. A deployable prefill rule must pay for any such paths it uses before acting.

## What the measurements mean

At prefill, choose one of seven cache configurations. Arm 0 keeps all keys and values at four bits. Each other arm upgrades keys in one of six equal groups of layers to eight bits. Keep a fixed comparator $b$ chosen earlier. The reference model $P$ samples a complete continuation. Replay every action $Q_a$ on the same history, maintaining each action's own state.

- **Sampled score $S$** averages $\log(Q_a/Q_0)$ on the tokens that actually appeared.
- **Conditional score $M$** averages the same log ratio over all next tokens under $P$ at each visited history. Each next history still depends on the sampled token.
- **Upper value $U$** uses the same paths to choose and measure the winning action. Subtract the fixed policy on those paths.
- **Lower value $L$** measures that winner on disjoint paths from the same prompt, again paired against fixed. Use $M$ on the evaluation paths for both selectors unless labeled otherwise.

For fixed actions the two scores have the same expectation $\mu_a(x)$ given prompt $x$. Evaluating a winner on other paths gives its expected fresh value. Maximizing a noisy score before averaging can only increase the expectation relative to maximizing its expectation. Thus

$$
 L\ \le\ G=\mathbb E_x[\max_a\mu_a(x)-\mu_b(x)]\ \le\ U.
$$

These inequalities concern **expectations**. The observed $U-L$ is an estimate of the sum of optimism and selection regret. It can even be negative in finite data. The lower value uses costly simulations for each prompt. It does not show that a deployable selector can capture $G$. Reference log loss measures fidelity to $P$. It does not measure whether the answer is correct.

## The motivating failure of a prompt-only rule

We use one frozen SmolLM2-135M-Instruct checkpoint, separate HQQ fits per request and layer, and 32 adjacent components per group. A float32 prefill supplies 128 keys and values at each layer. We score the following 128 next-token predictions against their observed targets. The latest 128 tokens are uncompressed. A single upgrade adds 61,440 bytes to 1,105,920 bytes of packed prefix tensors including scales and zeros. The replay keeps temporary copies for intervention. Those counts do not represent serving peak memory.

The candidate rule takes the final eight causal queries of the prompt, recomputes their attention distributions under two storage frames, and chooses the group with largest mean Jensen–Shannon divergence. The extra frame rotates keys by 4,093 rotary steps before compression and undoes the rotation afterward. In exact arithmetic without compression this is an identity. A second rule compares the uncompressed and reconstructed prompt scores directly. A fixed policy maximizes mean benefit on 64 calibration prompts. Its choice was layers 21–25, numbering from one. Optimizing reference KL gave the same choice.

The 64 held-out prompts include 16 each from prose, question answering, code and mathematical text. All scores below are reductions relative to the four-bit anchor, in millinats per token. The empirical and distributional objectives use the same contexts. The source material is scored as text, without executing code or grading generated solutions.

| Decision | Actual targets | Reference KL | Uses future information |
|---|---:|---:|---|
| Prompt rotation | 1.076 | 1.242 | No |
| Direct prompt reconstruction | 1.913 | 1.174 | No |
| Ordinary learned rule, trained for log loss | 2.009 | 1.856 | No |
| Same rule with rotation features | 1.891 | 1.855 | No |
| Fixed on calibration prompts | **3.280** | **2.261** | No |
| Choose best actual targets per request | 7.559 | 1.722 | Yes |
| Choose best reference KL per request | 3.591 | 2.559 | Yes |

The primary paired difference, rotation minus fixed, was −2.204 millinats with a paired 95% bootstrap interval of [−4.221, −0.048]. The most optimistic distributional gain over fixed was 0.298 [0.085, 0.607]. Choosing on the first 64 continuation labels and evaluating on the last 64 yielded 2.034 against 3.398 for fixed. No tested rotation policy justified a serving benchmark. These figures refer to one action menu.

Paired intervals resample whole prompts within source. The two oracle rows optimize different objectives.

## Hindsight and histories

Consider two binary steps. The anchor emits independent fair bits. The alternative assigns probability .75 to the first bit being zero. At the second step the alternative is either fair or gives probability .95 to zero. In world A the second step is active after first bit zero. In world B it is active after first bit one. All probabilities are positive.

Under either world, half the frozen histories have the active second step. Resampling both labels independently at each frozen history gives exactly the same mixture of frozen scores. But in world A a favorable first likelihood ratio meets the active second step, and in world B it meets the fair one. Enumerate the four paths. In A, only 00 beats the anchor, with likelihood ratio 2.85. In B, both paths starting in zero beat the anchor, with ratio 1.5. Neither path starting in one wins because $.5\times1.9<1$.

| Experiment under the fair anchor | World A | World B |
|---|---:|---:|
| Average frozen hindsight, nats/token | .116141 | .116141 |
| Coherent hindsight, nats/token | $\log(2.85)/8=.130915$ | $\log(1.5)/4=.101366$ |

**Freezing can err in either direction.** Even the entire distribution of the frozen score panels, stripped of their link to the realized history, cannot identify the coherent result. For the simpler case where the first-step distributions agree, a single observed history can miss the active branch altogether. This isolates why a frozen control can fail to transfer to generation.

### An experiment that separates the effects

Fix a prompt. Generate a reference path $Y$ autoregressively, keeping each sampled token in the next context. Let $X=X(Y)$ be its sequence of histories. For any action $a$, let $M_a(X)$ be its conditional mean gain averaged over time, computed from the reference distribution at each visited history. By iterated expectation, $\mathbb E M_a(X)=\mathbb E S_a(Y)$ **for a fixed action**. The equality need not survive choosing $a$ on the same path.

Given fixed histories $X$, draw independent tokens at their reference probabilities and let $H_f(X)$ be the expected maximum action score on these synthetic labels. Let $O_f(X)=\max_a M_a(X)$. Convexity of the maximum gives $H_f\ge O_f$. It also gives $\mathbb E O_f\ge\max_a\mathbb E M_a$. Neither calculation gives a policy access to future histories at prefill. For this decomposition take all gains relative to the same four-bit anchor.

Write $H_{\mathrm{path}}$ for expected realized hindsight, $O_{\mathrm{commit}}=\max_a\mathbb E M_a(X)$ and $H_f(X),O_f(X)$ for the frozen experiment. Adding and subtracting the same terms gives

$$
 H_{\mathrm{path}}-O_{\mathrm{commit}}
 =\underbrace{H_{\mathrm{path}}-\mathbb E H_f(X)}_{\text{effect of path dependence}}
 +\underbrace{\mathbb E[H_f(X)-O_f(X)]}_{\text{label information at fixed histories}}
 +\underbrace{\mathbb E O_f(X)-O_{\mathrm{commit}}}_{\text{value of seeing the histories}}.
$$

The first term is signed, as the example demonstrates. The latter two are nonnegative. The comparison uses the *same distribution of visited histories*. A frozen panel from human text introduces an additional change in the history distribution. Replacing conditional draws by independent copies is related to [decoupling of adapted random variables](https://link.springer.com/article/10.1007/s10959-021-01085-6). The decomposition is a useful accounting device built from elementary identities.

For $B$ independently sampled paths per prompt let $A_j$ be the action maximizing realized gain on path $j$. Estimate the selected action’s value on fresh paths by

$$
 \widehat F_{\text{path}}=\frac{1}{B(B-1)}\sum_{j\ne k} M_{A_j}(X_k).
$$

Condition on path $j$. All other paths are independent of the selection, so this estimates the independent-path value without bias. The individual pairs share paths and must not be counted as independent observations. A maximum of the sample-mean action scores is upward biased for $O_{\mathrm{commit}}$. Conversely, selecting by conditional means on one path and evaluating on another gives a feasible repeat-sampling comparator whose expectation is at most $O_{\mathrm{commit}}$. These are bounds in expectation, not deterministic endpoints of a confidence interval.

### Results with generated paths

The archived pilot ran SmolLM2 with HQQ on development prompts 0–15, four per source. Each prompt used the same 128-token compressed prefix and the same next observed input token as the original code. Then 16 independent reference paths each generated 32 full-vocabulary tokens at temperature one. We continued after EOS for a fixed horizon. All actions were scored on the same realized path. We drew 256 additional frozen label panels per visited history sequence, including the original text sequence. Replay differences between sequential and parallel reference scoring were below $4.85\times10^{-5}$ nats on sampled token log probabilities. Estimates below are in millinats per token with descriptive 95% intervals from 20,000 paired, source-stratified resamples of whole prompts.

| Quantity | Estimate | Interval |
|---|---:|---:|
| Choose and score on the same generated path | 17.337 | 14.980 to 19.779 |
| Frozen hindsight on those same visited histories | 16.295 | 14.471 to 18.260 |
| Paired path-dependence term | +1.042 | +0.178 to +1.935 |
| Winner on one path evaluated on other paths | 3.033 | 2.226 to 3.907 |
| Same-path conditional evaluation of that winner | 3.174 | 2.337 to 4.014 |
| Original calibrated fixed layers 21–25 | 3.989 | 2.988 to 5.060 |
| Cross-path winner minus fixed | −0.955 | −1.476 to −0.397 |
| Choose by conditional means on one path, evaluate on others | 4.113 | 3.016 to 5.323 |
| Maximum of 16 estimated mean gains | 4.627 | 3.523 to 5.817 |
| Mean of the best conditional choice at each path | 5.058 | 3.962 to 6.210 |

The empirical decomposition is $12.710=1.042+11.237+0.431$ up to rounding, using the optimistic plug-in estimate for the commitment value. The dominant term here is the frozen-label term. The original assumption changes the answer but leaves the main warning intact. Using the same histories to evaluate a selected action instead of independent paths changed the estimate by +0.140 [−0.104, +0.382]. This small study cannot establish equivalence.

This is an exploratory falsification attempt on reused development prompts. The group of five layers was chosen in the prior experiment on separate calibration text. Generated **reference-model** tokens define the target. We have not tested factual correctness, human preferences, a live cache policy, or the quality of generations sampled from each compressed model.

![Left, gains relative to the four-bit pilot anchor. Right, replication estimates relative to a stronger fixed choice. Different baselines and populations preclude comparing bar heights across panels.](figure.svg)

## Locked cache experiment

**Design.** The plan fixed 256 new documents and four independent 32-token continuations per prompt. Hold the first 128 tokens in the compressed cache, supply one observed input token, and replay the six alternate choices on those same reference continuations. Group 5, layers 21–25, was calibrated separately for HQQ and the pre-rotary per-channel affine scheme using prior calibration data. Each row uses all six choices of two paths for selection and the other two for evaluation. Both codecs share the same 1,024 paths. Retain the four source strata in 20,000 paired document resamples. The pilot sizing formula returned 1,251 documents for a 0.5-unit primary effect. We honored the 256-document cap, limiting sensitivity to small differences. See power projections.

| Cache and selection method | Same paths $U$ | Fresh paths $L$ | Gap | Fresh versus fixed, 95% interval |
|---|---:|---:|---:|---:|
| HQQ, sampled | 7.141 | −1.454 | 8.595 | [−1.749, −1.157] |
| HQQ, conditional | 0.495 | −0.085 | 0.580 | [−0.250, 0.100] |
| Channel, sampled | 4.806 | −0.579 | 5.385 | [−0.692, −0.470] |
| Channel, conditional | 0.258 | +0.036 | 0.223 | [−0.032, 0.110] |

**Primary result.** The HQQ gap fell by 8.016 [7.187, 8.867] millinats per token. The channel gap fell by 5.162 [4.630, 5.720]. These reductions include removal of same-path label noise. The paired improvement on independent paths isolates a change in the action chosen. It was +1.370 [1.117, 1.643] and +0.615 [0.508, 0.729], respectively. Evaluating both selectors using only sampled held-out tokens gave +1.459 [0.638, 2.266] and +0.040 [−0.441, 0.510]. The channel difference is poorly resolved under that noisier readout.

Even selecting by one conditional trajectory beat selecting by two sampled trajectories on average by 1.196 and 0.562 respectively. That is a path-count comparison. Generation, cache encoding and candidate replay still matter. Shared prefill and sampling took about 293 seconds. The HQQ-specific work took another 436 seconds, including 10.7 for vocabulary integration. Channel-specific work took 261 seconds, including 10.5 for integration. These measurements count the reductions after the logits are available. They do not establish a twofold neural speedup.

**Static challenge.** Against all six other fixed actions, paired simultaneous bootstrap comparisons favored group 5 on both formats. A supplementary ridge fit on the first 128 documents used only six log reconstruction errors and predicted fixed on all 128 remaining HQQ prompts. On channel it selected group 4 nine times and group 5 otherwise, gaining +0.038 [−0.003, 0.096]. Simply upgrading the largest reconstruction error lost 3.373 and 1.166 respectively. These follow-up rules have no convincing advantage.

**The actual decision.** Apply the prespecified 98.75th percentile upper limits for the two codecs and two endpoints. HQQ remained open at 0.774. One document contributed 17.9% of its upper estimate. Channel reached 0.345, below the 0.5 research threshold. Its largest contribution was 6.9%, and dropping any one document moved its point estimate within [0.242, 0.259]. Sampled scores would have left both cases open. At threshold 0.25 both conditional calls would be open. At 1.0 both would stop. See the decision ledger.

### A prediction that survived expensive replay

Before sampling the replication paths, we recorded the channel prediction and hashed the inputs to that decision. We expected the conditional upper limit to remain below 0.5. The planning SD of 0.599 and the distance from the threshold suggested 59 documents. We used 64 balanced across the four sources, disjoint from neural calibration, pilot and confirmation. The byte-model transfer had previously used a subset of these texts. It supplied no neural scores.

We generated 4,096 new continuations. Use 32 to choose and the other 32 to evaluate, then swap once. The conditional upper estimate was 0.123 with a **98.75th percentile upper limit of 0.217**. The forecast held. Deleting any one document moved the point estimate within [0.101, 0.125]. The largest document nevertheless contributed 19.4% of the estimate. Treat this as a decision on the studied workload.

| Selection rule at 32+32 | Same paths | Fresh paths | Gap |
|---|---:|---:|---:|
| Sampled tokens | 0.719 | −0.157 | 0.875 |
| Conditional integration | 0.123 | +0.102 | 0.020 |

The conditional selector's fresh advantage over the fixed policy was small but positive, +0.102 [0.031, 0.186] in the descriptive 95% interval. The paired difference between selectors was +0.259 [0.194, 0.329]. Using only sampled held-out scores for that difference gave +0.271 [0.080, 0.457]. The decision was to stop chasing a gain **as large as 0.5** for this action set. The data support some smaller opportunity.

The independent reduction also splits those 64 paths into disjoint smaller blocks. Using two selection and two scoring paths at a time gave an average conditional upper value of 0.246 with estimated within-benchmark Monte Carlo standard error 0.013. Even 32 selection paths left the sampled upper value above the threshold. These nested budget checks are descriptive. The whole replication took 2,030 seconds, including 35 for integration. The original 256-document channel screen cost about 554 seconds when charged all shared generation. Different prompt counts and overlapping jobs rule out treating the ratio as a matched-speed estimate.

**Gate decision.** We replicated a stop on a real cache problem and an opportunity in the controlled reference experiment. A second neural case with reproducibly attainable gains at matched deployment cost remains missing. This leaves the broader efficiency hypothesis open.

## A separate limit on opportunity screening

More trajectories per request cannot solve every evaluation problem. Suppose an audit observes $N$ independent prompts and can inspect full reference and candidate probabilities on each. One population has identical predictors everywhere. A second population draws the same ordinary prompts with probability $1-\rho$ and otherwise emits an identifiable special prompt. On that prompt, let $P=Q_1$ be a fair binary law and $Q_0(0)=u$ with $0<u<1/2$. The special-prompt gain is

$$
 D=-\tfrac12\log(4u(1-u)).
$$

Against locked predictor 0, the second population's ideal advantage is $\rho D$. If no special prompt occurs, which has probability $(1-\rho)^N$, the entire observed experiment has the first population's law. As $u$ tends to zero the unseen contribution can be arbitrarily large. The comparison here is against a named fixed policy. To keep the best constant tied as well, split the special mass equally between two visible types with the candidate roles reversed. The adaptive advantage over *either* constant becomes $\rho D/2$.

Consequently if the audit stops with probability $s$ in the first population, its false-stop probability on some population above any finite threshold is at least $s(1-\rho)^N$. This remains true even with exact conditional expectations for every sampled prompt. It assumes the audit has no other information about unsampled prompts. Bounded gains, distributional assumptions or an explicit finite benchmark can change the conclusion.

The argument is a direct missing-mass construction. It explains why small bootstrap errors on observed requests cannot certify population-wide absence of a useful action. The coverage calculation uses an idealized two-point population to isolate this issue.

## Allocation and estimation precedents

I searched for the statistical argument outside KV caches, including algorithm portfolios, stochastic routing, optimization under noise, maximum likelihood, sequential prediction and value of information. I also checked the meaning of “oracle” in candidate KV papers. These are the nearest overlaps I found, including preprints. Absence of a matching result in this search is not evidence of priority.

| Source | Substantial overlap | What remains to establish |
|---|---|---|
| [Smith and Winkler, The Optimizer’s Curse](https://scholars.duke.edu/publication/798952) and [Efron, The Estimation of Prediction Error, Section 3](https://people.eecs.berkeley.edu/~jordan/sail/readings/archive/efron_Cp.pdf#page=5) | Selecting the best noisy estimate produces post-selection disappointment. Expected training-versus-fresh optimism already has a statistical theory. | The application-specific payoff, coupling and decision changed by the audit. |
| [Cameron, Hoos and Leyton-Brown, IJCAI 2016](https://ijcai.org/proceedings/2016/107) | A per-instance virtual best solver evaluated on single runs can be overly optimistic. They advocate comparing expected performance. | In the cache study the models share a target token and log loss gives an exact conditional mean. |
| [Sampling Luck Masquerades as Allocation Gain, Section III](https://arxiv.org/pdf/2608.13087#page=3) | Closest methodological overlap. Compares same-sample versus held-out allocation, builds an instance-wise zero-gain null and distinguishes genuine gains from noise. | Their null constructs exchangeable instances. Our anchor construction keeps the candidate distributions distinct. Log loss and the known label law give the expected reward for every choice. |
| [What Does a Routing Oracle Measure Under Stochastic Decoding?](https://arxiv.org/abs/2607.03436) and [Opportunity Is Not Realizability](https://arxiv.org/abs/2608.08265) | Separate hindsight, a choice committed before observing outputs and value attainable from allowed features. Emphasize coupling and selection-valid inference. | The present cache comparison has a common token label, correlated log scores and histories that evolve with previous labels. There is no need to assume independent model successes. |
| [Routeability Before Routing](https://arxiv.org/abs/2611.34825) | Audit the evaluation matrix and best static baseline before investing in a selector. | Show that the proposed check changes a realistic cache deployment decision beyond a standard static comparator. |
| [RAVEL-KV, Section III.C](https://arxiv.org/pdf/2611.39925#page=3) | A concrete KV example constructs a request-wise oracle from realized quality and explicitly distinguishes it from deployment. | The payoff is retained-token savings subject to a quality constraint. Our log-loss proof does not imply that their result is biased by a particular amount. |
| [OVAL](https://arxiv.org/pdf/2610.06686#page=18), [KVTuner](https://arxiv.org/abs/2502.04420) and [RateQuant](https://arxiv.org/abs/2605.06675) | Privileged exact-key comparisons and offline calibration are already used. | Access to exact keys, an offline static allocation and looking at the same future labels are different privileges. These sources do not support calling the draft’s particular procedure common. |
| [KVQuant](https://arxiv.org/abs/2401.18079), [KIVI](https://arxiv.org/abs/2402.02750), [Local Affine Quantization for KV Caches](https://arxiv.org/pdf/2612.03029#page=41) | Pre-rotary storage, channel grouping, rotated-bias repair and divergence changing differently from actual text loss all have strong precedent. | The controlled comparison against a deliberately privileged competitor remains useful as an illustration. The cited divergence example concerns local attention, while our KL is over next-token predictions. |

**Novelty verdict.** General selection bias, the value of seeing outcomes, held-out evaluation and zero-gain controls are established. The strongest candidate is a *specific audit of conditional log scores* that uses the same seven likelihoods to quantify label selection, a signed history-dependence term and the value of seeing future histories. The sharp constants are supporting results. I did not locate an earlier paper giving this whole combination for cache precision. The narrowness of that distinction makes a persuasive application essential.

## What the screen permits

| Setting | Fidelity relative to fixed | Answer accuracy | Latency | Memory |
|---|---|---|---|---|
| Channel replication | Fresh selector +0.102 millinats/token | Unmeasured by this score | Simulation timing only | Equal upgrade group size |
| HQQ fixed versus rotation | Fixed wins on observed loss | Unresolved | Extra rotation work | Equal packed payload |
| Citation counterexample | Different objective | Three known repairs selected by their grades | 432 readings including rejected candidates | Unmeasured |

The citation shortcut reads a second candidate only on the three claims it already knows will benefit. A live decision cannot condition on these grades. Likewise fixed deliberation on 32 tasks hides two repairs and three corruptions behind a net loss of one, with all three generated candidates charged. These retrospective cases isolate information access. They do not test a variance reversal.

The recorded timing bundles scoring, policy selection and held-out reduction when separate clocks were unavailable. At 32+32 each document uses 64 generation paths, seven action scores per path, two disjoint choices and two opposite-half evaluations. No marginal speed ratio follows. A fresh lower screen above 0.5 would instead have justified pursuing an opportunity. Establishing evaluation efficiency still needs a matched all-in time comparison at the same decision reliability and a replicated positive neural case. The fixed allocation and failed rotation control remain essential.

## Evidence and limits

| Proposed mechanism | What the comparison isolates | Resource charged |
|---|---|---|
| Reduce hindsight | Path splitting and next-token integration | Shared generation plus all replays, choice and held-out scores |
| Deploy at prefill | Fixed allocation versus prompt rotation | Packed bytes and prompt work |
| Screen out a large gain | Predeclared channel replication | Finite workload and simulation budget |

**Transfer.** If a simulated path is purchased at prefill, is it leakage? A fresh draw available before the decision is an eligible feature once charged. Evaluating the choice on that same draw still selects for favorable noise.

## Reproduction

Compare the gap to fixed before and after a fresh draw. The archive carries the channel lock, forecast check and original pilot reductions. Recompute the pilot with `python3 scripts/wo05_referee.py` in a copy. `python3 scripts/wo06_manifest.py` checks file integrity only. No weights are included.

Start with `python3 check.py G` from the collection root. Figure inputs and transformations are in `figures.py`. Workspace paths in this guide refer to the original research tree. The comparison register identifies prior work and limits of the search.
