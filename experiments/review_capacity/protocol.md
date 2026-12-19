# When is another check worth a review slot?

19 December 2026. Prospective mechanism study. Freeze these rules and
the grid before implementing policies. All probabilities, prices and
workloads are assumptions. No fitted behavior, field frequency or
prediction about future AI. Code changes after seeing results require a
dated explanation and leave the first result accessible.

## Predictions

1. At two proposals and four slots per shift, 90% correctness, irreversible
   effects and a shared status source, increasing convincing errors from
   10% to 80% of errors increases harmful releases by the ordinary
   transaction. Compare the same underlying streams at fixed rate.
2. At those same settings and 80% convincing errors, using a different
   source can reduce harmful releases. It need not repay an extra review
   at the low price. At four arrivals and four slots the diversion can
   also reduce useful throughput. Test the sign, including ties.
3. An ordinary transaction using the same source-selection rule should
   match the governed decisions. Charge explicitly for any extra record.
   A surprising decision difference here is an implementation fault.
   Receipts have no recovery advantage in this model. Both logs survive.
   This is a negative control for attributing results to the architecture.

## Design

An independent unit is a 32-shift stream, including its ending queue.
Use 64 paired streams per grid cell. For a constant workload use Python
3.12 `random.Random(19012000+i)` for i from 0 through 63. Reserve
`29012000+i` for a burst workload. Each pair of shifts gets twice the
nominal arrivals in the even shift and none in the odd one, numbering
from zero. Evaluate it once after the implementation and main analysis
are fixed. No tuning, retries or adaptive stopping on either workload.
Report all cells and any discrepancies. Do not select a best seed.

Generate four uniforms per arrival in order for correctness, convincing
appearance given error, primary review and independent status. All
methods and settings use common draws in arrival order. No policy may
query latent correctness or future arrivals. Cross probability of a
correct proposal (70%, 90%), fraction of errors that look convincing
(10%, 80%), rate (2, 4 per shift), reviewer capacity (4, 8 slots per
shift), standard status source (direct or shared), effect (reversible
or irreversible), and harm price (4, 40). This is a proxy for one
aspect of capability. Changing correctness alone does not model agency.

The primary passes a correct proposal with probability .98, an obvious
mistake with .05 and a convincing mistake with .80. Direct observation
or a separate lookup passes a correct proposal with .99 and an incorrect
one with .10. A shared status exactly repeats the primary. Lineage is
known. The separate lookup uses the same fourth draw as a direct status.
For a sensitivity check on the primary high-conviction shared irreversible
setting only, also make this alternate source repeat the primary on all
requests. The policy still pays for it. A second sensitivity check prices
the handoff at zero. Neither is used to change a policy.

## Workflows and queue

All start empty with identical authority, status access and one-effect
idempotency. No duplicate attempts or lost log state. The oracle observes
actual effects after a release. All receive the same notification of a
bad release one shift later. It cannot prevent that release. Reversible
effects require two review slots to repair. Repair work has priority,
can span shifts and must finish before the cutoff to reduce harm.
Irreversible effects cannot be repaired.

1. **Limit.** Take up to the available slots after repairs. Drop excess
   arrivals immediately. Use one primary check and release on a pass.
2. **Transaction.** FIFO. Use one slot to check the primary and the
   standard transactional status together. Release only if both pass.
3. **Handoff.** Same queue. On shared status, require a separate lookup
   after a primary pass before releasing. Pay one additional slot. Pay
   for a durable handoff on every initiated review, even on refusal.
4. **Routed transaction.** Use the same alternate lookup rule without
   the extra record. This is the strongest ordinary comparator for
   isolating the record.
5. **Record alone.** Add the same handoff to the basic transaction
   without changing the source. This isolates the observation.

In FIFO methods a second check keeps its place ahead of later proposals
but yields to newly due repairs. Finish each shift when slots or work run
out. No overtime, expiry or drain. Charge every arrival, including drops.
A held proposal is unfinished. A negative verdict is a completed review.
An unfinished secondary check retains its first review charge.

## Accounting and decisions

Count useful releases only when the hidden oracle confirms correctness.
Report these per shift, harmful releases even if repaired, false refusals,
drops, pending proposals, outstanding repairs and completed repairs.
Record arrival-to-verdict delay including zero for same-shift decisions.
Also report time queued per offered request through cutoff, charging
unfinished proposals through the end of the last shift. A drop has no
wait but loses any useful work. Include slots, handoffs and repair burden.
One proposal costs 0.10, a review or repair slot 1, a transaction 0.10
per primary and an additional record 0.10. A repaired harm costs 25%
of its original price. All other harms retain full price. Compute total
cost per useful release as pooled cost divided by pooled useful count.
Leave a zero denominator undefined.

For a decision, add 5 units per correct proposal not delivered by cutoff
to the operating and harm charges. Keep opportunity loss separate from
the reported cost per useful answer. Compare mean losses per shift with
paired differences over whole streams. Use descriptive paired
Monte Carlo ranges of mean ± 2 sample standard errors. Treat zero
differences by construction as ties. A range including zero leaves
the sign unresolved. No population inference, multiplicity-adjusted
claim or claim of safety follows. Report the switching harm price from
the ratio of extra non-harm loss to avoided residual harm, where positive
and finite. Compare both price endpoints and the best ordinary alternatives.

Plot the primary contrast and the loaded queue at fixed correctness
and high conviction. Show uncertainty in the choice including a price
sweep from 0 to 60 at integer prices. Retain compact grouped rows, seeds,
replay, and a worked trace. Negative controls require conservation of
requests, slots and effects, no impossible recovery, no gained signal
from a copied status, equal decisions with equal evidence, and no harm
in a perfect-proposal test. Stop and report a violated invariant.
