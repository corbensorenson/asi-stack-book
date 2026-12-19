# When should an agent buy a fallible observation?

**A  ·  Research collection  /  14 December 2026  /  Local review draft**

Three sources cost 2, 8 and 8 to inspect. The two possible reports have joint weights $(1,10)$ if nothing changed, and $(1,0),(1,2),(1,0)$ on the three possible changes. A report costs 6. Which source would you inspect first?

The prior efficiency order begins with source one. **Inspect source two instead.** On a hit stop. Otherwise buy. A right report then proves no change. On left inspect one and then three until a hit or exhaustion. The expected cost is
$$
(8\cdot16+6\cdot13+2\cdot3+8\cdot2)/16=14.25.
$$
The four prior stopping depths cost $15,16.125,15,15.50$ respectively. The first check removes the only change that could produce a right report.

## Abstract

For a single possible change and one arbitrary finite observation we minimize expected cost under zero error by a rational minimum cut. Allowing an arbitrary initial set can save almost everything over immediate purchase or no purchase. Against the stronger competitor that buys after an optimal prefix of the prior order, we bound the supremum between 10.1914% and 21.6959% (rounded). Only two of 504 comparison cases showed a strict improvement over that competitor. Acquisition cost excludes planning and estimation.

## What is exact here?

A static world is a supported pair $(i,h)$ in an explicitly listed rational table $q$. Normalize to sum one. Row 0 means no change, row $i>0$ means only location $i$ changed. A reliable inspection of $i$ costs $d_i$ and returns whether that row is true. One optional purchase costing $c$ reveals the column $h$. It might be wrong as a prediction of the row. Prices are positive rationals. We require the right **binary** decision $i\ne0$ on every supported pair and minimize expected cost. We know the table, including its exact zeros.

Remove zero rows and empty columns. If row 0 is absent, answer yes for free. If only row 0 remains, answer no for free. The code accepts the nontrivial case with strictly positive row masses $p_i$. A positive source test ends the search. Repeating a known test wastes money. A deterministic policy therefore has a single all-negative path to the purchase or to exhaustion. A randomized zero-error policy almost surely selects a policy correct on all finitely many supported worlds, so cannot improve the minimum.

In a fixed pre-purchase set, interchanging adjacent inspections $i,j$ changes cost by $d_i p_j-d_j p_i$ for $i$ first versus $j$ first. Both have the same continuation on two negatives. Sort by decreasing $p_i/d_i$. After purchase use $q_{ih}/d_i$ on the remaining positive entries. If $q_{0h}=0$, answer yes immediately on this reached branch. Otherwise every compatible location must be excluded before answering no. An empty compatible list answers no. Ties inside either phase can be broken arbitrarily.

## Deriving the graph

Order indices by the prior ratio. Charge each test on its own row, on row zero, and on each other row where it runs. Without a purchase the sum is
$$
B=\sum_i d_i(p_0+p_i)+\sum_{i<j}m_{ij},\quad
m_{ij}=d_i p_j,\quad M_{ij}=d_j p_i.
$$
Use $x_i=1$ for a deferred location. For two deferred locations the total cross-charge is
$$r_{ij}=\sum_{h:q_{0h}>0}\min(d_i q_{jh},d_j q_{ih}).$$
A zero summand correctly skips an impossible location. Each term is at most $d_i q_{jh}$, so $0\le r_{ij}\le m_{ij}\le M_{ij}$.

| $x_i x_j$ | Charge | Which test is paid on the other's row? |
|---|---:|---|
| 00 | $m$ | $i$ runs first |
| 01 | $m$ | $i$ runs even if the hint later decides |
| 10 | $M$ | $j$ runs first |
| 11 | $r$ | Cheaper order in each undecided column |

The table is exactly $m+(r-m)x_i+(M-r)x_i(1-x_j)$. Own-row and no-change costs for a deferred test survive only where both rows have support. The purchase probability is $p_0+\sum_i p_i x_i$. Therefore
$$
F_c=B+cp_0+\sum_i u_i x_i+\sum_{i<j}(M_{ij}-r_{ij})x_i(1-x_j),
$$
$$
u_i=cp_i+d_i\left[\sum_{h:q_{0h}q_{ih}>0}(q_{0h}+q_{ih})-p_0-p_i\right]+\sum_{j>i}(r_{ij}-m_{ij}).
$$
Put deferred vertices on the source side. Add the indicated nonnegative arc $i\to j$, an arc $i\to t$ of capacity $u_i$ for positive unary terms, or $s\to i$ of capacity $-u_i$ and constant $u_i$ for negative ones. Minimize the cut and restore constants. Compare separately with $B$. Deferring nothing and paying anyway wastes $cp_0$. Take never-buy on ties. Read off the two sorted phases above. This proves optimality and produces an executable policy.

**Bit complexity.** Let $L$ count all input bits and $k$ the number of columns. Clear table and price denominators separately by products or least common multiples. Each product needs at most the sum of its factor bit lengths plus one. Row sums, cross-products, offsets, total capacities and residual flows take $O(L+\log(nk+1))$ bits, allowing a constant number of such products and polynomially many summands. Use cross multiplication for comparisons. Forming coefficients takes $O(n^2 k)$ arithmetic operations, sorting takes $O((k+1)n\log n)$ comparisons. There are $V=n+2$ vertices and at most $E=n(n-1)/2+n$ arcs. [Edmonds–Karp](https://opencourse.inf.ed.ac.uk/sites/default/files/https/opencourse.inf.ed.ac.uk/ads/2026/lecture-10-edmonds-karp-algorithm_0.pdf) gives $O(VE^2)=O(n^5)$ flow operations, independent of capacity magnitudes. All arithmetic, including scaling and final rational reduction, has polynomial bit cost. The policy takes $O(n(k+1))$ indices and flags.

Thus *exact* means globally minimum expected cost for these inputs, with no rounding needed. *Polynomial* refers to total encoded length. Quadratic graph size alone gives no quadratic running-time guarantee. An exponential list of possible subsets gives no hardness lower bound. Implicit distributions, learned zeros, general real oracles, a budget for mistakes, changing worlds and multiple simultaneous changes need separate arguments. For example, take two sites and a perfect location report in the single-change training model with a uniform false location on no change. If a new failure can name a clean location while the other one is dirty, checking only the named location can now falsely clear the cache.

## A bound on the value of reordering

Let $C_P$ minimize over every prior-ranked prefix followed by a purchase, plus never-buy. Allow the best tie breaking and the same posterior optimization. Let $C_E$ allow only immediate or never. Write $C_*$ for the unrestricted optimum. The following argument bounds the **relative saving against the competitor**, excluding planning cost.

**Proposition.** For every nontrivial instance,
$$
1-C_*/C_P\le \max_{u\ge0}\frac{u}{1+2u+3u^2/2+u^3/4}
=0.21748225867\ldots
$$
The corresponding supremum against $C_E$ is one.

**Proof.** If never-buy is optimal the first gap is zero. Otherwise let $T$ be the optimal pre-purchase set and $R$ its complement. Normalize masses and prices by
$$
r=p_0+p(R),\quad x_i=p_i/r,\quad t_i=d_i/(cx_i),\quad
\Delta=(C_P-C_*)/(cr).
$$
Here $x_i$ denotes mass, replacing the earlier indicator. Smaller $t_i$ comes first. Write $\ell(z)=\sum_{i\in T:t_i>z}x_i$. For any $z\ge0$ we can use the prefix of all $t_i\le z$. We claim
$$
\Delta\le\ell(z)+\sum_{i\in R:t_i\le z}x_i(t_i-1)_+.\qquad (1)
$$
First append $H=\{i\in R:t_i\le z\}$ to $T$ before purchase. Each appended inspection costs at most $r d_i$, saves $cp_i$ in purchase fees, and the remaining posterior can omit those tests. Sorting the enlarged set only helps. Next move its suffix $T\cap\{t_i>z\}$ behind the purchase. We can ignore the signal until this suffix finishes and then follow the old continuation. This adds at most the signal fee on precisely the suffix's positive rows. Optimize the continuation, divide by $cr$ and discard negative terms. If the entire list is tested first, never-buy is cheaper. This proves (1) even at ties.

On $[0,1]$, $\ell\ge\Delta$. On $[1,1+2\Delta]$, integrating (1) gives
$$
\int_1^{1+2\Delta}\ell(z)\,dz\ge 2\Delta^2-
\sum_{i\in R}x_i(t_i-1)_+(1+2\Delta-t_i)_+\ge\Delta^2,
$$
because the product is at most $\Delta^2$ and $\sum_R x_i\le1$. For $\Delta>0$, Cauchy–Schwarz bounds the integral of the square $\int_1^{1+2\Delta}\ell^2$ below by $\Delta^3/2$. The optimum must pay for the signal and the prior inspections. In sorted $T$ order,
$$
\frac{C_*}{cr}\ge1+\sum_{i\in T}t_i x_i\left(1+\sum_{j\in T:j\ge i}x_j\right)
=1+\int_0^\infty(\ell+\ell^2/2)\,dz+\tfrac12\sum_{i\in T}t_i x_i^2.
$$
Indeed each pair integrates to the smaller $t$ and the last term completes the diagonal. The two intervals give at least $1+\Delta+3\Delta^2/2+\Delta^3/4$. Add $\Delta$ to bound $C_P/(cr)$ and divide. The derivative has sign $1-3u^2/2-u^3/2$, with unique positive root $\sqrt3-1$. The zero-gap case is immediate. This is an upper bound. Tightness remains open.

### Retaining a discarded term

The earlier upper bound is 21.748225867…%, or 21.7483% rounded upward. For $u=\Delta>0$ put $L(s)=\ell(1+s)$. Inequality (1) forces $L(s)\ge u-s$ since every contributing deferred term has $t_i-1\le s$ and their masses sum to at most one. On $[0,2u]$ we already proved $\int L\ge u^2$. Completing the square on this same interval gives
$$
\int L^2=u\int L-u^3/2+\int(L-u/2)^2
\ \ge\ u^3/2+\int_0^{u/2}(u/2-s)^2\,ds=13u^3/24.
$$
The last inequality uses the pointwise estimate only where $u/2-s$ is nonnegative. Thus $C_*/(cr)\ge1+u+3u^2/2+13u^3/48$. The saving is at most
$$
\max_{u\ge0}\frac{u}{1+2u+3u^2/2+13u^3/48}=0.21695932778\ldots
$$
The derivative numerator $1-3u^2/2-13u^3/24$ decreases through zero between .72669601 and .72669602. The new endpoint rounds to 21.6959% at the nearest four decimal places. For a literal upper bound at four places use 21.6960%. This refinement still drops posterior costs. The extremizing mass profiles may be unrealizable.

**Computable guarantee.** Every threshold in (1) includes all ties at its boundary. Thus the proof works for any *fixed* prior tie order too. The prefix implementation uses input index. Start with the never-buy scan and move the final test of the prefix to the deferred set, repeating until the prefix is empty. Subtract that test's prior cost on surviving mass, add its own posterior charge and the $r_{ij}$ cross-charge with each already deferred test, and recompute the fee on surviving mass. This examines every stopping point once. Pair accumulation takes $O(n^2 k)$ arithmetic operations and no flow solve. Sort the final posterior lists just once. The reference recurrence separately allows favorable ties.

**Why the endpoint comparison behaves differently.** Give rows $0,A,D$ weights $(1,0),(m,0),(0,1)$, prices $1,2m^2$ and signal price $m$ for integers $m\ge2$. In unnormalized units testing $A$ then buying costs $3m+2$. Immediate costs $m^2+3m+1$, never costs $4m^2+m+2$. This proves the claimed supremum. The prefix competitor can do just as well as the optimum here.

## A lower family and a second observation

**A genuine gap against prefixes.** Take an integer $m\ge2$. Use the following unnormalized rows, with $m$ separate medium sites.

| Site | Signal 0 | Signal 1 | Signal 2 | Inspection price |
|---|---:|---:|---:|---:|
| No change | $230m$ | 0 | 0 | — |
| A | 0 | $69m$ | 0 | $a=69\cdot31m^2$ |
| Each medium | 117 | 0 | 0 | $b=117(31m+1)$ |
| D | 0 | 0 | 1 | $10^6m^3$ |

Set $c=16\cdot299m^2$. The prior ranks A strictly ahead of all mediums, then D. Testing D before purchase or never buying costs at least $230m\cdot10^6m^3$ on the unchanged row alone, more than immediate purchase. Without A first, each medium moved ahead of the purchase saves $117c-(69m+1)b>0$. It avoids the fee on its own row and incurs an extra inspection only on A and D. With A first, the saving is $117c-b>0$. Thus only three costs matter. In units before division by $416m+1$,

* all mediums then purchase costs $U=c(299m+1)+b\sum_{i=0}^{m-1}(416m+1-117i)$,
* immediate costs $U+117mc-(69m+1)mb$,
* A then all mediums then purchase costs $U+a(416m+1)-69m(mb+c)$.

Both differences are positive. Only the latter two are prefixes. Dividing by $c(299m+1)$ and letting $m$ grow, the first cost tends to $1+(31/16)(9/23)(1+9/46)$ and both differences to $45/208$. The saving tends to **$47610/467159$, about 10.1914%**. This is a constructed worst-case lower bound, with direct positives, structural zeros and a very expensive rare test. No claim of typicality. The search record includes a simpler family tending to 10% and finite checks through $m=200$ for the stronger example.

![Relative savings against two restricted policies. Left and middle use unnormalized family costs. Right retains all 504 cases, including zero gaps.](figure.svg)

## Price and reliability

The purchasing cost for deferred set $S$ has form $G(S)+c(p_0+p(S))$ with submodular $G$ by the table. For minimizers $A,D$ at $c_1<c_2$ compare with $A\cup D$ and $A\cap D$ respectively. Addition gives
$$
0\le G(A)+G(D)-G(A\cup D)-G(A\cap D)\le -(c_2-c_1)p(D\setminus A).
$$
Positive masses force inclusion $D\subseteq A$. Never-buy stays optimal thereafter because every buying line has positive slope. At most $n+1$ sets occur along a path selecting one optimum per distinct price, counting never-buy as empty. At the same price the inequality gives no strict inclusion. The intersection and union of tied minimizers are also minimizers. This is a standard comparative statics consequence.

For $n\ge2$ unit prices, uniform positive location conditional on change probability $0<p<1$, uniform no-change report, and uniform misdirection with probability $\epsilon$ given a change, all pair terms and unsorted single-site terms are exchangeable. With $s$ deferred sites the buying objective has a linear part plus $(r-m)\binom{s}{2}$. Concavity gives an endpoint minimum. Never-buy dominates the empty endpoint. For $0<\epsilon\le(n-1)/n$ the named site ranks first and the wrong-name mean rank is $(n+2)/2$. A negative world needs all tests. At zero error only the named site needs checking. Hence
$$
B=n-p(n-1)/2,\quad V(0)=\min(B,c+1),\quad
V(\epsilon)=\min(B,c+(1-p)n+p(1+n\epsilon/2)).
$$
At the upper endpoint the signal is independent and never-buy wins. At $p=0$ or $1$ the binary answer costs zero. For a price at least $B-1$ there is no jump. A marked erasure can preserve exact exclusions on delivered reports. For $n=8,p=.1,c=.25$, the verified costs at silence rates 0, one part per million, 1%, 10%, 87.5% are **1.25, 7.5500004, 7.554, 7.59, 7.65**. The effect is driven by support under zero error.

## A hint independent of the answer

A rotating marker may turn during one time slot, or a build may have a changed dependency at one location. The endpoints alone can be identical. A paid hint tells us **which location could matter**. Even a perfect hint tells us nothing by itself about whether the change actually happened.

### Exact rule

There are $k$ candidate locations. One candidate $J$ is drawn with positive probabilities $w_i$ summing to one. Independently, a change occurs with probability $0<p<1$. A unit-cost inspection returns positive exactly when the change occurred at that location. At most once, the system can pay $c\ge0$ for a hint. It either returns $J$ correctly or reports an erasure with independent probability $\ell$. Inspections remain available. Require a correct answer on every supported outcome and minimize expected cost.

Sort the locations by decreasing $w_i$. Let $W_t$ be the mass of the first $t$, $W_0=0$, and $S_t=\sum_{i=0}^{t-1}(1-pW_i)$. Consider buying the hint after $t$ unsuccessful inspections. For $t<k$ the expected cost is

$$
C_t = S_t + c(1-pW_t) + (1-\ell)(1-W_t) + \ell(S_k-S_t).
$$

Set $C_k=S_k$ for never buying. **Use the smallest-cost depth.** The implementation sorts once and computes all costs in linear time after sorting.

**Why this is optimal.** A positive observation ends the search. Before buying, all continuing paths have only negative observations, so a deterministic policy has one planned prefix. Randomization cannot improve the minimum. A delivered hint naming an already inspected location proves there was no change. Otherwise inspect the named location once. An erasure leaves the remaining inspection problem unchanged. For any chosen order the four terms count preliminary inspections, payment on reaching the hint, the one extra inspection if delivered and still needed, and the remaining scan if erased. For fixed $t$, the inspection part is $(1-\ell)S_t+\ell S_k$. Moving a heavier location earlier only increases prefix masses, so it can only reduce this part and the two other terms involving $W_t$. Sorted order minimizes every depth simultaneously.

**Uniform locations.** $W_t=t/k$. Extending the purchase formula to $t=k$ gives a concave quadratic in $t$ and an endpoint value $S_k+c(1-p)$ there. Its minimum is at an endpoint. Never buying dominates paying after all inspections. Buy immediately if $c<(1-\ell)(S_k-1)$, otherwise scan. For four locations, $p=1/2$, no erasure and $c=1/4$, this costs 1.25 instead of 3.25 reads. With price 3 the better action is to scan.

## Limits of the pair representation

**More observations.** When only one of several may be bought, its identity on the all-negative path is fixed, so minimize over separate runs. If a second purchase is allowed, use three equally likely worlds $(X,H_1,H_2)=(0,0,0),(0,1,1),(1,0,1)$. A reliable test costs 5 and either hint costs 1. Best one-hint, both upfront and adaptive costs are $13/3,2,5/3$. Buy the second only on the ambiguous branch. With two supported worlds that differ in truth, each signal either separates them or is constant, so three is minimal. Two individually useless bits can also encode truth by parity.

After a first observation the optimal continuation includes a minimum over a second purchase and its timing. Even with an uninformative first signal the optimized continuation need not be pairwise in the remaining indicators. Take no-change weight 10, three unit-weight rows, unit checks and a second perfectly revealing signal priced 2. With $k=0,1,2,3$ locations left, unnormalized continuation costs are $0,11,23,26$ by comparing a scan to immediate revelation (a check before revelation costs at least 11 to save 2). The third difference is $26-3(23)+3(11)=-10$. Prior charges have degree at most two. This defeats the same pair table on the original variables. Auxiliary vertices or another polynomial algorithm remain possible.

## Independent checks and correction

Audit code evaluates Bellman recurrences over subsets. For a column with no negative mass, return zero continuation cost. Otherwise try every still-possible test, paying its price times surviving mass plus the negative-child value. Before purchase also try the sum over column values plus the fee times surviving mass. The restricted recurrence tries every highest-ratio tie. This reference uses neither the cut coefficients nor the exchange argument for the unrestricted answer. A separate executor replayed each supported world against both implementations.

| Check | Result |
|---|---|
| 504 archived random settings | All optima match. Optimum beat the prefix twice, at most 1.309%. Optimum beat endpoints 104 times, at most 19.064%. |
| 1,296 binary table/price cases | All match, 6,912 supported pairs |
| 810 earlier missing-report cases | All match, 10,260 pairs |
| 594 silent-error settings | All match, 34,056 pairs |
| 100 additional tables | Reversed columns, added null column, scaled masses by $2^{128}+1$, nested choices over eight prices |
| 3,000 targeted random tables | 1,735 strict buys, seven strict prefix gaps. Exact checks of the threshold and integral bounds on buying cases. |
| Three new 256-site runs | Same exact cost on each. About 130–161 ms for the legacy graph solver and 7–16 ms for fixed-order stopping on this host. No extrapolation to worst-case time. |

**Ledger.** The first four rows compare 3,204 settings. The extra 100 and the targeted stress sample are separate checks. Neither set represents an application distribution.

**Implementation defect.** Multiplying all prices by $10^{400}$ made the earlier implementation raise an overflow during float conversion after optimization. The rational implementation shares the audited coefficient builder, scales fractions separately, uses integer Edmonds–Karp and returns a fraction, including $14.25\cdot10^{400}$ exactly. Six invalid cases were rejected. Arbitrary floats are excluded. Full evidence · Bound checks

## Prior art and translation test

Search conducted 14 December 2026. I searched combinations of “single fault”, “one question”, “general observation”, “service call”, “test sequencing”, “optimal troubleshooting”, “guesswork unreliable oracle”, “two stage guessing”, “search with advice”, “scheduling information revelation Smith ratio”, “stochastic Boolean evaluation correlated”, “prefix approximation”, “adaptivity gap”, “graph cut” and “parametric maximum flow”. I followed the troubleshooting and noisy guessing lines into later papers. [Lin’s extension, Proposition 1](https://library.utia.cas.cz/separaty/2011/MTR/lin-extensions%20of%20decision-theoretic%20troubleshooting%20cost%20clusters%20and%20precedence%20constraints.pdf#page=4) traces the ratio rule to Jensen and colleagues. I also checked [multi-scenario scheduling terminology](https://www.sciencedirect.com/science/article/pii/S0377221722008712) for equivalent objectives. Coverage includes author PDFs, abstracts and indexed excerpts. Some publisher pages and the direct Vomlelová–Vomlel PDF were inaccessible in full. No exhaustive citation-index or non-English search.

| Closest line | What translates | What would still be needed |
|---|---|---|
| [Heckerman, Breese and Rommelse](https://www.microsoft.com/en-us/research/wp-content/uploads/1999/01/Decision-Theoretic-Troubleshooting.pdf), [later heuristic search](https://www.ida.liu.se/divisions/aiics/publications/DX-2008-Heuristic-Near-Optimal.pdf) | One culprit, test cost, prior efficiency order, optional observations. A terminal service can be modeled here by a signal revealing the binary truth. | A service that always ends a case cannot implement a posterior that still requires tests. General observation heuristics do not by themselves optimize every possible initial subset. |
| [Vomlelová and Vomlel](https://staff.utia.cas.cz/vomlel/vom-vom.pdf), [Lin's hardness study](https://www.sciencedirect.com/science/article/pii/S0888613X1300162X), [scheduling results](https://www.sciencedirect.com/science/article/pii/S0888613X14001388) | A no-change dummy state and one question encode the search tree if terminal decisions can be mapped to the two classes. A fixed phase is weighted completion time with processing times $d_i$ and weights $p_i$ plus an unchanged-row charge. | General repair actions, overlapping success sets and multiple questions do not reduce to this singleton model. A scheduling equivalence must also allow conditional job omission, column weights and a fee only on survival. General hardness leaves the restriction open. |
| [Burin and Shayevitz](https://arxiv.org/abs/1703.01672) followed by [Ardimanov, Shayevitz and Tamo](https://arxiv.org/abs/1811.08528) | The closest algebraic precedent. Joint masses and posterior guessing orders yield pair costs. For a fixed noisy binary question one can encode the answer channel as two columns. | They choose the question before guessing an identity. Their earlier maximum-cut variables partition the identities by question answer. Here the channel is given, the partition determines purchase timing, and binary stopping can skip identification. A fixed prior question lacks those timing variables. |
| [Equivalence-class determination](https://papers.nips.cc/paper_files/paper/2010/file/1e6e0a04d20f50967c64dac2d639a577-Paper.pdf), [Boolean adaptivity gaps](https://arxiv.org/abs/2208.03810), [correlated certification](https://arxiv.org/abs/2604.02611) | Worlds $(i,h)$ with deterministic tests and two decision classes embed this instance directly in equivalence-class determination. | General tests can split many rows independently. Our prefix benchmark still adapts to the column. General approximation or nonadaptive bounds address other benchmarks. |
| [Kolmogorov and Zabih](https://www.microsoft.com/en-us/research/publication/what-energy-functions-can-be-minimized-via-graph-cuts/), [Gallo, Grigoriadis and Tarjan](https://dblp.org/rec/journals/siamcomp/GalloGT89.html) | Once written as a binary submodular objective with monotone terminal effects, minimization and nesting have classical explanations. | A general cut need not have coefficients from a joint observation table. The modeling step and the prefix guarantee need separate credit checks. |

## Where an application can fail

In the Answerability Atlas (synthesis section 5.2), probing displaced possible builds. First compare decisions based solely on already recorded results, including a zero-book-read policy. Here that control is the best scan with all free metadata conditioned upon. The Atlas can spend a changing budget on coupled builds, generate new opportunities and alter outcomes. There is no fixed singleton row or unique negative continuation. A correct test needs predeclared support, prices and a static decision. In separate build-validity and delayed-callback workflows, exact dependency versions and generation identifiers already settled the relevant decisions. Neither workflow demonstrated incremental agent speedup.

## Evidence and limits

| Proposed mechanism | What the comparison isolates | Resource charged |
|---|---|---|
| Reorder before observing | Exact search against the best prefix and both endpoints | Expected checks and one conditional fee |
| Reduce work in a system | Dependency and generation controls already available | Metadata and planning also matter |

**Transfer.** Would a near-perfect test justify removing the last inspection? Only an exact exclusion or an allowed error budget can justify that shortcut. At zero error a single newly supported world suffices to invalidate it.

## Reproduction

Sum the four reached masses in the opening policy. The small checker tries every test order and purchase depth, then recomputes the improved bound. For the full comparison run `python3 scripts/wo10_audit.py` and `python3 scripts/wo10_bounds.py` in a disposable tree. Their baseline bound is the original one. `wo10_exact.py` implements both algorithms. The archived 3,000-case challenge also passed with the last cubic term in `stress` replaced by `13 * delta**3 / 48`.

Start with `python3 check.py A` from the collection root. Figure inputs and transformations are in `figures.py`. Workspace paths in this guide refer to the original research tree. The comparison register identifies prior work and limits of the search.
