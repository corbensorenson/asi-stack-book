# A cap threshold for simultaneous majority failures in fixed rankings

**Working manuscript · 15 December 2026 · Informal arguments for independent review**  
[Evidence and challenges](../../../docs/WORK_ORDER_21_PROOFS.md) · [Related work and unresolved priority](../../../docs/WORK_ORDER_21_PRIOR.md)

## Abstract

A committee can choose a threshold from several rankings after a common evaluation table is corrected. Can changing at most $k$ labels force every allowed threshold to lose to a reference classifier? For fixed $r\ge3$ strict rankings, binary predictions that disagree everywhere, all labels mutable, a strict loss and every prefix through $\lfloor\alpha N\rfloor$ eligible, we give a polynomial algorithm for $\alpha\le 1/r$ and a reduction from Numerical Three-Dimensional Matching for every fixed rational $1/r<\alpha<1$. The upper argument uses the number of repeated selections needed to join separate witnesses. The reduction balances new rows across rankings so increasing the panel size does not change the matching test. With two rankings a summary of six policies works simultaneously at all budgets and can be constructed in $O(N\log N)$ time. Six are necessary even with distinct scores. Three rankings can require linearly many policies at one budget. These are finite combinatorial statements. Their relevance to deployment depends on who is authorized to choose a policy and on whether errors are shared across policies.

## 1. A decision with two orders of play

Use one panel of $N$ rows. On a retained row $x$, loss is the reference prediction's correctness minus that of the incumbent. A policy escalates an initial segment of one ordering to the reference, leaving a suffix to the incumbent. The escalated part contributes zero. The uncorrected suffix loss is $D_i$. Scores and cuts are independent of corrections. Allow at most $k$ rows to change anywhere, consistently across all rankings. For binary predictions, an adversary maximizing any coordinatewise increasing function of losses may just flip initially negative, untrusted disagreements. Write $S_i$ for these rows retained by $i$. Put

$$ V_k=\max_{|X|\le k}\min_i(D_i+2|X\cap S_i|),\qquad
 F_k=\min_i (D_i+2\min(k,|S_i|)). $$

$V_k\ge1$ asks for a common table defeating every policy at tolerance zero. $F_k\ge1$ asks whether each policy can separately be defeated. Always $V_k\le F_k$. A deployment that must name a policy before observing any corrections only needs $F_k=\min(a+2k,b)$, with $a=\min_i D_i$ and $b=\min_i(D_i+2|S_i|)$. The two minimizers work for arbitrarily many rankings. Neither quantity alone certifies that adoption is impossible on every allowed table.

The two-order feasibility test is a special case of nested quota selection. In the complement, each chain puts upper quotas on the unchanged rows, a laminar matroid after the usual feasibility checks. A general matroid intersection guarantee for two families and hardness for three arbitrary matroids leave the following restriction to analyze. All quota numbers now arise from walking by single signed steps on the very same panel.

## 2. The cap dichotomy

**Claim A.** Fix $r\ge3$ and a rational $0\le\alpha<1$. Take $r$ strict rankings, all prefixes of lengths $0$ through $C=\lfloor\alpha N\rfloor$, opposite binary predictions on every row, all labels mutable and $k$ in the input. The decision $V_k\ge1$ is in P for $\alpha\le1/r$ and NP-complete for $\alpha>1/r$. Accordingly $V_k\le0$ is coNP-complete in the latter regime. Membership in NP follows by giving a set of changed rows and scanning each order. We give both directions.

### 2.1. Repeated rows are the only obstruction at small caps

Let $m$ rows be initially negative. It suffices to leave exactly $w=\max(0,m-k)$ of them unchanged, in a set $Y$. The full-panel corrected loss is $D=N-2w$. Reject if $D<1$. Removing a prefix of length $t$ leaves loss $D-t+2|Y\cap P_t|$, so every removed prefix needs at least

$$ h_t=\max(0,\lceil(t-D+1)/2\rceil) $$

members of $Y$. Set $b'=h_C$. Within one order, it is enough to select exactly $b'$ eligible rows of its first $C$. Any successful $Y$ supplies these via its first $b'$ occurrences, since $h_t$ is nondecreasing. Conversely the union of successful lists of size at most $w$ can be filled arbitrarily to $w$ from the initially negative rows. Additional members never decrease prefix counts at fixed final size.

If $b'=0$, accept. Otherwise let $e=\max(0,rb'-w)$. For $rC\le N$ we have

$$ 2(rb'-w)\le rC-N+2r-(r-1)D\le r+1. $$

Generate possible links $(i,j,x)$ with $i<j$ and $x$ eligible within both first $C$ prefixes. Enumerate subsets of $e$ links, including the empty subset for $e=0$. Let $R_i$ be the rows forced by their endpoints in order $i$. Require

$$ \sum_i |R_i|-\left|\bigcup_i R_i\right|\ge e. $$

This check prevents a triangle of links on one row from counting as three savings. In each list reject overfull reservations, then fill to size $b'$ using the earliest unreserved eligible rows. Check all quotas. This completion maximizes all prefix counts subject to its reservations. If all lists pass, adding the remaining entries cannot decrease the saving, so their union has size at most $w$.

For necessity take the first $b'$ occurrences from a valid $Y$ per list. A row used by $u$ lists contributes $u-1$ savings. Join those lists by a tree labeled with that row. The resulting collection has at least $e$ edges. Any $e$ of them form row-wise forests, so the endpoint check passes. The original lists extend these reservations and the earliest extension works just as well. The enumeration has at most $O((r^2N)^e)$ choices with polynomial work per choice. For three rankings, $e\le2$ at the boundary. The argument also handles bounded positive additive excess $rC-N$ for fixed $r$.

### 2.2. Strict orders without gaps

Use the classical [Numerical Three-Dimensional Matching problem, SP16](https://arxiv.org/pdf/2608.01256#page=25). Three sorted lists of $n$ positive integers have total $nT$. We need a matching of occurrences into triples each summing to $T$. Make a negative row per allowed occurrence triple. Write $M$ for their number, and take $k=M-n$. A wrong total or $M<n$ maps to any fixed no-instance, for example a single negative row with no changes. Repeated values have distinct occurrence indices.

Build the first three orders in growing retained suffix order. Start each with one private positive. At coordinate rank $j$, append two private positives, then for every incident triple append its shared negative row followed by a fresh private negative. These private rows are different across all steps and orders. Supply global positives if needed to make the base total at least one. Denote the base size by $B$. In each order append all unused base rows, positive first. Reverse to get the escalation order. Initially allow cap $B-1$.

At the final rank boundary each nominal sum is $1+2n-2M=1-2k$. To attain one at each, every change must add two inside **all three**. Only the triple rows can do this. Exactly $n$ triples remain unchanged. Calling their set $Y$, the rank-$j$ sum in each coordinate is

$$ 1+2j-2|\{x\in Y:\operatorname{rank}(x)\le j\}|. $$

Consequently the $j$th selected rank in sorted order is at least $j$. Its weight is at least the original $j$th weight. The sum of all selected weights across all coordinates is $nT$, exactly the sum of all original weights. Every inequality is tight in weight. Reassign equal-valued occurrences in each coordinate to restore an actual matching. Since every reassigned triple still sums to $T$, it is allowed.

Conversely keep the matching unchanged. Each rank gains two and has one unchanged pair contributing $-1,-1$. Every other pair contributes $+1,-1$. No intermediate retained set drops below one. Unused base rows come after the completed ranks, with positives first and both endpoint sums at least one. This verifies every cut, including those inside the construction.

### 2.3. Padding to any fixed fraction above the transition

For $r>3$, duplicate the first base order as needed. Choose

$$ t=\max\left(0,\left\lceil\frac{(1-\alpha)B-1}{2r\alpha-2}\right\rceil\right). $$

Introduce $(r-1)t$ common positives, $r$ disjoint groups of $t$ negatives, and $t$ outside positives. In growth order $i$, immediately after the first private positive insert the common positives then all negative groups except $i$. After the entire remaining base list, append the outside positives then negative group $i$. Each insertion has net zero and no negative partial sum. All orders contain exactly the same $N=B+2rt$ rows. Give each row a distinct score within each order by its position.

The smallest boundary needed has size $1+2(r-1)t$. Because $\lfloor\alpha N\rfloor\ge B-1+2t$, that boundary and every larger one are legal. Each last rank boundary still forces all changes into the intersection. No new negative belongs to every such boundary, and changing a common positive cannot help. The original matching argument applies verbatim. Distinct scores refer to positions within an order. Different rankings need not be distinct permutations. Permuting the common positives can also distinguish copies when sufficiently padded. There are $O(n^3)$ triples, polynomially many rows for fixed parameters, and only polynomial bit operations on the weights and integer ranks. This completes the argument for Claim A.

**Failure of extrapolation.** At $\alpha=1$, the empty retained suffix rules out strict loss. Allowing arbitrary agreement rows destroys the small-fraction guarantee for any fixed positive $\alpha<1$. In the unpadded three-order construction insert enough common agreements that $C\ge B-1$ while $C<N_{\mathrm{added}}+B$. To avoid legal all-agreement suffixes, place the entire block **immediately after the first private positive**. Every nonempty retained set starts positive, every needed boundary is legal, and agreements cannot help an attack. Agreement padding does not meet Claim A's all-disagreement premise. Positive tolerance, a precommitted policy and constant $k$ are different questions.

## 3. Two rankings in near-linear time

**Claim B.** Arbitrary legal cut subsets, ties, protected labels and common agreements are now permitted. For an integer level $v$ let $d_i=\lceil(v-D_i)/2\rceil$. Feasibility means $|X\cap S_i|\ge d_i$. Exactly the following tests suffice.

$$ d_i\le |S_i|,\quad d_i\le k,\quad
 d_i+d_j-|S_i\cap S_j|\le k \quad(i\text{ left},j\text{ right}). $$

Here is a direct alternative to flow. Replace negative demands by zero, which adds no condition beyond the single tests. Scan the left chain in increasing order, keeping previously chosen elements. At each shortfall take available rows that enter the right chain earliest, with absent rows last. Finish by filling right deficits in increasing order. For a right set $T$, let $a_i$ be the number already selected **outside** $T$ after left step $i$. The greedy rule implies
$a_i=\max(a_{i-1},d_i-|S_i\cap T|)$ with initial zero. Indeed a new outside row is taken only after exhausting all currently available members of $T$. At the end the left total is $p=\max_i d_i$ for clipped demands. Completing the right side requires exactly $\max(0,\max_T(d_T-p+a_{\mathrm{last}}(T)))$ extra rows, because all earlier right additions lie in every later right set. This gives the displayed lower bounds with equality. Empty harmful sets and duplicate memberships cause no exception.

For $v=2s+u$ with $u=0,1$, define

$$g_u=\max_{i,j}\{\lceil(u-D_i)/2\rceil+\lceil(u-D_j)/2\rceil-|S_i\cap S_j|\}.$$

Feasibility is $v\le F_k$ and $2s+g_u\le k$. Hence
$$ V_k=\max_{u=0,1}\{2\min(\lfloor(F_k-u)/2\rfloor,\lfloor(k-g_u)/2\rfloor)+u\}. $$
Floor division matters for negative levels. Store the two minimizers of $a,b$ and two pairs for $g_0,g_1$. They preserve both values for every $k$. A fixed $k$ needs at most two policies for $V_k$ by a violated constraint at $V_k+1$.

Initialize right leaves by $\lceil(u-D_j)/2\rceil$. When a harmful row enters the left suffix, subtract one on the contiguous tail of right cuts retaining it. A lazy range-add maximum tree returns the best right index and value after each batch. Add the left intercept and save an attaining pair. Treat score ties atomically. There are $O(N)$ events and leaves per parity. Sorting, preprocessing and independent heap-based witness construction each take at most $O(N\log N)$ time and $O(N)$ space. Value queries after preprocessing take constant arithmetic. Explicitly printing every changed set for every budget can take quadratic space.

### Necessity under strict scores

Rows 0 through 9 have sign $-1$, rows 10 through 15 sign $+1$. Cap 15. The two **growth** lists are

~~~text
L    1  0  2 11 10  4 14 13  3 12  5  6  9 15  8  7
R   10  8  7  9 13 12  5  6 11  3  4  2 14  0  1 15
~~~

Subscripts denote retained size. To exceed $-2$ at budget two, $L_2,R_{12}$ need one and two changes respectively on disjoint harmful sets. To exceed $-1$ at budget three, $L_3,R_{11}$ each need two disjoint changes. $R_{15}$ has initial loss $-5$. Either singleton has maximum one. The attacks below strictly exceed the corresponding bound on every policy except the deleted ones, by summing the displayed lists.

| Deleted | Budget | Changed rows | Bound with all cuts |
|---|---:|---|---:|
| $L_2$ | 2 | 2,7 | −2 |
| $R_{12}$ | 2 | 0,7 | −2 |
| $L_3$ | 3 | 1,3,7 | −1 |
| $R_{11}$ | 3 | 1,2,7 | −1 |
| $R_{15}$ | 0 | empty | −5 |
| Both singletons | 6 | 0,1,2,3,7,8 | 1 |

A uniform summary therefore needs the five indicated nonsingletons and at least one singleton. It need not preserve a winning policy on a particular corrected table.

## 4. A strict three-order linear obstruction

**Claim C.** For $m\ge2$ use $2m$ slots with one shared negative row in each odd slot and two in each even slot. Let $k=m$. Designate these boundaries, giving each a capacity $c$ in unchanged shared rows.

1. All odd slots, capacity $m-1$.
2. For each odd $j>1$, all slots before $j$, capacity $j-1$.
3. For each odd $j$, all slots after $j$, capacity $2m-j$.

Use one growth chain per family, each in increasing inclusion. A boundary with $h$ shared rows has target nominal sum $2+2c-2h$. Append a final boundary in each chain containing all shared rows at nominal sum $1-2m$. For each step from nominal $D$ to $D'$ admitting $q$ new shared rows, append $2+q+|D'-D|$ private positives, then the $q$ rows, then enough private negatives to reach $D'$. The first step starts at zero. Add global positives if needed for whole-panel nominal sum at least one. Finish each chain with unused rows, positive first. All nonempty suffixes are legal.

The final boundaries force all $m$ changes on shared rows to attain one. The other boundaries then attain one exactly when their capacities hold. The two outside capacities for each odd slot sum to $2m-1$ (use the empty prefix for $j=1$). Exactly $2m$ shared negatives remain. Every odd slot must therefore be occupied, contradicting family 1.

Leave one unchanged row per slot. Only family 1 fails, with value zero. To isolate a particular outside constraint at odd $j$, move the unchanged row from $j$ into the adjacent even slot on that constraint's side. Only that constraint now exceeds its capacity by one. All private labels are unchanged. Between boundaries the positive run lifts any preceding zero, the shared run stays at least two above the preceding value, and the private negatives descend by units to the target. Only the designated failed endpoint can reach zero. The unused tail is safe as before. Thus $V_m=0$ and deleting any of $2m$ designated policies increases it to at least one. Total absolute nominal variation and total new shared admissions are $O(m)$, as is the number of private rows. This establishes linear growth independently of complexity assumptions.

## 5. What remains

The plausible contribution is the exact cap distinction and the simultaneous restrictions in these constructions. The classical two-chain machinery and general finite adaptability are prior work. A two-ranking four-row multiclass counterexample in the accompanying ledger invalidates an extension of the pair test. Its general complexity is open here. The empirical trial found little reason to buy a large solver for small panels. Independent mathematical review, a wider priority check, and formalization are outstanding. No formal verification or publication is claimed.
