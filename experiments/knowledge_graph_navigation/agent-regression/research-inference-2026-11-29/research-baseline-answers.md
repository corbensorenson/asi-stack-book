# RI1

**Decision:** Do not call greater agreement a validated release policy. Keep pooling as the experimental reference. On the same 299 reserved claims, triage pooling produced 37 justified answers, 50 unsupported answers and 212 holds; agreement produced 22 justified answers, 30 unsupported answers and 247 holds. Agreement therefore suppressed 20 unsupported releases while also suppressing 15 justified releases. Both arms used 598 model readings. The paired triage utility difference was +1.67 per 100 claims, with a 95% interval of −2.36 to +5.77. Neither triage policy met its review budget. Under the actual publication rule, **both arms held all 299 cases**, including 187 with annotated evidence.

**Determining record and scope:** [Two release policies on reserved scientific claims, run scifact-release](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-scientific-citation.html#run-scifact-release), especially “Frozen decisions on the same reserved claims,” the paired utility paragraph, and “Disposition.” Evidence revision `6e782c3b914451609f73bd063071e70bb440dc`; result SHA-256 `6b2bc735ddb6b823b08ed5afe38ed6dbd9a5307b95ca52fa44e248640bb575d6`. This is a locally reserved portion of a public labeled development split, using a fixed lexical retriever and one NLI model. Its citation score permits an extra sentence alongside a complete annotated rationale; pretraining exposure is unknown and human time was not measured. It supports a release/coverage tradeoff under these conditions.

**Test that could change the decision:** On a fresh paper-disjoint cohort, compare a stronger scientific verifier and retriever against equally capable pooling with calibrated abstention. Freeze thresholds before evaluation, match inference resources, and compare unsupported-answer rates at the same release coverage or hold budget, alongside justified answers and review cost. A reproducible improvement at matched coverage would distinguish better verification from simply withholding more cases.

# RI2

**Decision:** Reject a general benefit claim for extracted routines. Under handle-size scheduling, whole programs solved **5/11**, extracted routines **4/11**, and the empty library **4/11**. Under expanded-size scheduling, all three solved **4/11**. The whole-program advantage became a tie; the prespecified strict reversal did not transfer. Extracted routines showed no solve-count advantage over the empty library in either schedule.

**Determining record and scope:** [Does the scheduler reversal transfer to external SyGuS problems?, run sygus-external-transfer](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-forward-transfer.html#run-sygus-external-transfer), “Result,” “Scope and limits,” and “Disposition.” Evidence revision `7c34af73b33448608aed888f74538c21cc1dec44`; result SHA-256 `d684de246308863cc317846a528e0ad6fa82847687250bfe743a3a1e79c38bc9`. The eleven upstream Hacker’s Delight tasks cover four small families in one bit-vector track. All verified tasks were low-bit transformations, although accepted candidates were checked by Z3 on all 32-bit inputs. The operator subset, library history, semantic pruning and budgets limit transfer; owner-run timing covers one machine.

**Test that could change the decision:** Use a tuned conventional SyGuS/CEGIS solver as a strong reference, with the same grammar, operators, correctness checks and resource accounting. Retain both the whole-program and empty-library controls. Evaluate a newly reserved, family-disjoint cohort including full-width transformations and other operator regimes, without using its solutions to construct the library. Predeclare both size schedules and compare verified solves, total search and verification time, primitive work, and library construction cost. These are proposed controls and a proposed cohort, not measurements supplied by this run.

# RI3

**Decision:** The positive budget-64 comparison against transport does not confirm that correct diagnostic labels caused the gain. The located passage explicitly says Atlas exceeds this particular transport control at budget 64, while stating that this does not establish the separate value of correct labels, gap existence, or optimistic priors. A difference in priors or in the availability/selection of expansion opportunities is an alternative explanation consistent with that warning.

**Determining passage and scope:** [Answerability Atlas synthesis](https://corbensorenson.github.io/asi-stack-book/papers/answerability_atlas_synthesis.html), paragraph beginning **“Transport alone does not reproduce the full atlas point gain.”** It concludes: “Neither control explains away all atlas gains; neither establishes a unique diagnostic contribution.” This is a specific local comparison against a particular transport control, and the passage also cautions that intervals containing zero do not establish equivalence.

**Minimum matched control and changing test:** Compare correct labels with shuffled or otherwise uninformative labels while preserving the same training worlds, seeds, budget, candidate opportunities, gap availability, priors, transport mechanism and controller. Pair outcomes at the experiment’s actual independent observation unit, rather than treating nested decisions as independent replicates. Predeclare the contrast and evaluate it on fresh worlds. A repeatable advantage for correct labels in that matched comparison could support a label contribution.

**Unresolved:** The exact numerical training contrast, uncertainty interval, and independent observation unit were not recovered within the displayed-evidence budget. This answer therefore does not claim to reproduce or independently assess their magnitude or precision. The located passage resolves the causal overclaim, but those requested quantitative details remain unresolved.

# RI4

**Decision:** A finite selector result alone cannot establish measured fixed-budget efficiency. Conditional on a selector returning a minimum-cost member of a nonempty admissible finite set, the licensed inequality has the form

\[
c_{\mathrm{model}}(\operatorname{select}(A)) \leq c_{\mathrm{model}}(a)
\quad\text{for every }a\in A.
\]

If a modeled alternative is admissible and cheaper than the modeled baseline, this gives the conditional chain

\[
c_{\mathrm{model}}(\operatorname{select}(A))
\leq c_{\mathrm{model}}(a)
< c_{\mathrm{model}}(b).
\]

That is a statement about the supplied candidate set, admissibility conditions and cost function. It does not by itself compare measured end-to-end resource use or quality at a fixed real budget.

**Evidence that could change the efficiency decision:** Run the proposed architecture and a strong conventional baseline on the same newly reserved workload, hardware and fixed resource budget. Match correctness and required quality, and measure useful verified completions, total wall time and relevant resource consumption, including selection, verification, coordination, repair and fallback. Preserve failures and uncertainty across independent runs. A repeatable gain in useful output at the same measured budget, or lower measured total cost at matched output quality, would make the proposed efficiency decision credible.

**Unresolved citation and scope:** The exact selector declaration, its hypotheses and its application record were not located before the displayed-evidence budget was exhausted. The inequalities above are explicitly a conditional mathematical interpretation of a finite minimum-cost selector, not an attested quotation or verified application of the book’s particular theorem. The exact determining theorem citation remains unresolved; the theorem-backed architecture claim should therefore remain unapproved on this reading.
