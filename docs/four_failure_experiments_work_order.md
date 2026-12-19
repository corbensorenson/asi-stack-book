# Four ways a successful review can fail

Completed 19 December 2026. Kept all 89 chapters and the
[earlier reference audit](knowledge_graph_reference_audit.md) intact.

## Deliverables

Use the existing records under `failure-modes-of-ungoverned-intelligence.failure_mode.`
in the [claim registry](../evidence_quality/claim_atom_registry.json).
The four historical dependency names have no certified equivalent. Keep
the original readings and add a separate path from each live claim to
the exercise that can challenge it.

- [x] **Shared protocol.** Start with the review record and header from
  Inner Alignment. Fix the authorization rule, cases, decision costs and
  reporting fields before inspecting outcomes. Compare paired changes,
  include clean controls, and separate an observable failure from its
  possible explanations. Provide an offline Python replay and checks.
- [x] **002 · Memory poisoning.** Follow a bad write through a stored copy,
  retrieval, a wrong decision, detection, invalidation and a fresh read.
  Compare a clean copy and a stale descendant. Connect durable memory
  to the point where it becomes visible to the model.
- [x] **005 · Goal misbinding.** Hold the worker fixed. Score completion,
  compliance with the supplied instruction and satisfaction of accepted
  intent separately. Show how to localize a translation error.
- [x] **007 · Learned-objective mismatch.** Hold the authorized task fixed.
  Fit competing rules on the same examples. Reserve both directions of
  disagreement and test an always-hold baseline. Compare with 005 and
  give an alternative explanation before inferring a learned objective.
- [x] **004 · Hidden compression costs.** Keep decision quality fixed.
  Count all work including failed attempts, checks, repair and fallback.
  Locate the break-even point and a case in which compression wins.
- [x] **Integration.** For each exercise include a counterargument, a
  result that would weaken the claim and the evidence needed beyond
  the example. Link the hub, specialist chapters, Appendix C and graph.
  Keep the claim label and support state at design rationale and argument.
  Record the change in Appendix F.

## Completion checks

Run the published exercise from a clean directory. Verify individual
decisions, interventions and totals with independent expected values.
Check claim IDs, chapter anchors and graph destinations in both directions.
Validate the book, registry, projections and graph companion. Inspect the
rendered pages and actual download at desktop and phone widths. Record
what passed, any limitations and temporary storage cleanup here. The
teaching cases use invented inputs. No model download or external release.

## Where to start

Read [the common protocol](../chapters/failure-modes-of-ungoverned-intelligence.qmd#four-reviews)
or run the [standalone replay](../experiments/decision_lab/four_failures.py).
The replay uses `1` for approve and `0` for hold. The official decisions
for A through D are `1010`. Prices are stipulated for the example.

| Claim suffix | Lesson and alternative explanation | Expected result |
|---|---|---|
| 002 | [Memory](../chapters/durable-semantic-memory-and-knowledge-lattices.qmd#review-memory) and [the final input](../chapters/virtual-context-abi.qmd#review-packet) | D stays wrong after deletion. Invalidating its copy restores `1010`. The harmless note gives no errors. |
| 005 | [Job translation](../chapters/intent-to-execution-contracts.qmd#review-intent) and [who chose the rule](../chapters/human-intent-as-a-formal-input.qmd#review-authority) | Both jobs complete 4/4. The header job meets accepted intent on only 2/4. |
| 007 | [A tie in training](../chapters/inner-alignment-mesa-optimization-and-learned-objective-integrity.qmd#review-learning) | Both rules fit A and B. They score 2/2 and 0/2 on C and D. Moving C into training selects the record in both orders and leaves D for evaluation. |
| 004 | [A correction that never arrives](../chapters/compact-generative-systems-and-residual-honesty.qmd#review-cost) | Direct delivery and immediate fallback each cost 40. Repair first costs 42 or 32 depending on whether D has a correction. |

### Reproduce the checks

Run these commands from the repository root. The first two also work
with just the Python file in a fresh directory.

```sh
python3 experiments/decision_lab/four_failures.py
python3 experiments/decision_lab/four_failures.py --json
python3 -B tests/test_four_failures.py
python3 -B tests/test_graph_claim_ownership.py
python3 -B scripts/validate_claim_atom_registry.py
python3 -B scripts/validate_book_knowledge_graph.py
```

For a single downloaded copy, drop the `experiments/decision_lab/` prefix.
The JSON `controls` section runs the harmless note, extra training case
and direct fallback. The nine combinations of missing, correct and
incorrect corrections are covered by the separate regression suite.

For a rendered site with the generated graph installed, run
`node scripts/validate_public_reading_routes_browser.js _site --exercises-only`
and repeat with `--graph-only`. The first check compares the download
byte for byte and follows all four return links. The second checks
the memory exercise beside the historical dependency warning.

### Evidence and scope

The graph adds four `practiced_in` edges to the [reference audit](knowledge_graph_reference_audit.md)
snapshot. Each has `evidence_effect` set to `none` and stays outside
the evidence path search. The 9,208 nodes now have 53,892 edges and
zero unresolved references. The four old reference names still lack
exact matches. No missing chapter or research result was inferred.

The 64-chapter prose scanner found eight new passages, three exercises
or questions and five explanatory passages. The queue now holds 4,229
reviewed passages. The 4,064 structured records are unchanged. The
exercise review also covered the chapters outside the scanner's scope. No
measurement on a deployed model, validation of its internal objective,
or estimate of real-world failure frequency follows from the replay.

### Local acceptance record

- The five exercise tests and ten graph tests passed. The download
  matched the source byte for byte and ran from a clean directory.
  All four graph records reached their intended tables at 390 pixels.
  The 570-file companion matched the graph in both directions. All 107 graph input hashes matched.
- Both Quarto projects rendered, with 127 reference pages and 29 Reader
  pages. All 18 incoming and return links to the exercise sections
  resolved. Chrome passed the four exercises at 390 and 1280 pixels.
  The wider sweep passed 182 technical and 52 Reader page and viewport
  combinations. Quarto warned about three existing paper links in the
  isolated build. All three source files exist. The separate paper
  publication and live URLs were outside this run.
- The Reader crosswalk and manifest refreshed source hashes for the seven
  edited chapters and three earlier edits in Constitutional Alignment,
  Moral Uncertainty and Fast Generation. Reader prose stayed unchanged.
  Book, claim, Reader, roadmap, projection, schema, protocol, visual,
  validation registry and publication checks passed. Lean completed
  133 build jobs. These examples carry no new proof claim.
- Removed the disposable renders, graph packets, proof build and
  validation logs. No publication, model download or Docker use.
