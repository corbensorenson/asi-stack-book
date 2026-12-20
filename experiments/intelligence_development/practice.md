# Which success would survive a change?

Two programs get all 48 bookings right. One never reads the train number
on the ticket. Which notice would you edit to find out? Write down the
expected action of each program before reading the answers below.

Extract the practice archive into its own folder. With Python 3.12 and
the standard library, run `python3 -ISB replay.py` there. It checks the
included files against SHA256SUMS, then runs the six short programs below.
This detects accidental changes. Get the original archive from a trusted
edition. No training, account or network is needed. The examples are public
practice and retrospective diagnostics. Keep them out of any new test set.

## 1. Rename a train

Run `python3 -ISB booking_probe.py`. For a flexible Thursday ticket on
17 at B, Wednesday's 17 ran at B, Thursday's 42 ran at B and Thursday's
17 was canceled at C. Both programs rebook. Rename only 42 to 8. A
smallest-number rule now picks the running train and keeps the ticket.
The train and day rule still rebooks. Conversely, let 8 be canceled and
17 run. Keeping the ticket is now right and the shortcut rebooks.

In this exercise R rebooks a flexible cancellation, K keeps a running
service or a restricted cancellation, H holds conflicting or absent matches
and unknown formats. Real operators may have different rules.

Both rules pass eight development and 48 original test rows, even when
the notice order reverses. Replace every train number n by 1000 − n
on both sides of the match. The join keeps all 48. The shortcut loses
four in each direction. No gold, row index or pattern goes to either
function. The score alone did not identify the program. Its stored key
does. The four-key fit chose day and scored 36/48. Three ordinary pairs
took 24 example checks and 72 field comparisons. The full seven keys
took 56 and 144. Both found train plus day and passed all 48. All use
the supplied equality operator and format guard.

The separate acquisition archive includes the original proposal and
48 direct replies. A single invalid key proposal affected 48 later
decisions. All 48 direct attempts separately failed the one-letter
contract. Twelve generated tokens left reasoning accuracy unresolved.

## 2. Change the contract

Run `python3 -ISB practice.py`. The generator `examples()` yields
(family, Ticket, expected action). Give a policy only Ticket. Its labels
come from construction and a separate truth table. These are grid cells,
including repetitions when a field is irrelevant, with no claim about
passenger frequencies.

* Four invariance probes preserve the required answer under renaming and
  reordering. A change here is evidence against the shortcut.
* 192 combinations cross single, duplicate, conflicting or missing matches,
  running or canceled status, ticket restrictions, lower or higher numbers,
  zero, one or three distractors and a possible move. Check every field
  of the proposed key on every notice. Hold only when required. A needless
  hold loses credit just as an incorrect action does, in a separate column.
* Eight contract cases switch to a platform and day service. The same
  numbers have new roles. The new rule is supplied in four cases and absent
  in four. The old join makes two wrong decisions when terms are known.
  All four missing bulletins require H. Charge one terms check per case.
  We have granted a warning, not measured the cost of eliciting it.

A new name preserves who is booked. A new law can change that fact.
For confirmation, have another author supply entire new generator families
behind the same interface. Before labels, compare construction code ancestry
and structural signatures (relations, ambiguity, status and change rules)
with practice and tuning. Exclude duplicates and reserve distinct families,
including their generators, as units. Seal labels with a separate evaluator.
Decide weights, training examples, budget and treatment of holds first.

## 3. Audit the desk

Run `python3 -ISB intake_probe.py`. In the archived helper,
`score(True, [], [4], [4])` gives one fix and −1 unnecessary inspections.
Its normal caller first validates inspections. The successor requires the
desk's actual inspection and all findings. A finding can lack permission
for a correction. Denied access, needs without requests and unresolved
needs overlap. Two minutes per opening plus three per proposal price the
exercise. In an open population count unknown needs separately.

On the excluded counter, accurate feed and eight slots, compare 24 rotations
of one roster. Directed inquiry found 134 needs, fixed 93 and cost 786
minutes. Even identifiers gave 192, 152 and 960. Add one to the displayed
numbers alone and those become 0, 0 and 384. The even rule knew something
it shouldn't. Replacing labels with unrelated tokens preserves every
legitimate archived row across 768 shifts. Shuffle order separately and
first-come service can change. Use fresh private assignments and entire
unseen rosters for a trial. This local demonstration has no secret seeds.

## 4. Change what counts as new

Run `python3 -ISB rail_probe.py`. Both methods know a displacement
works from any start modulo seven. The table remembers one per movement
string. The additive method also assumes moves contribute independently,
trying 343 assignments. Never break a tie with a test label. Abstain where
predictions disagree or there is no applicable entry.

Each course split shares every movement string and zero complete rows with
each other split. Both methods solve 27/27 from 135 labels. Hold the 24
mixed tests fixed. With 15 same-move examples the table covers none
(conditional accuracy undefined). With the same starts and the first unused
mixed string in training order per start it covers 15 and gets all 15
right. The additive method has a unique fit in each case and solves all
24 both times. This comparison varies overlap and examples. It cannot
tell us what a neural learner memorized. From zero, make east skip 1 only
when departing zero. East, west, stay ends at 1 and west, east, stay
at 0. No sum of fixed move values can express both answers.

The two JSON files are saved calls. Each request has a common answer
and 31 clocks. At 50 microseconds the restricted method gets 219 of 837
calls right on time on the first run, 236 on repeat. Arithmetic gets all
837 both times. Examine how many requests ever run late before choosing
a median for a passenger promise. Cluster by request or new family if
estimating uncertainty. Repeated clocks do not add riders.

## 5. Price a remembered rule

Run `python3 -ISB reuse_probe.py`. A zero means a field matches.
Both selected fields must match. The designer supplies three possible
pairs, equality and an eight-mask audit. All methods see the same
version and correspondence when supplied. Charge one call per lookup,
label or full audit, up to four. No saved answers. Keep failed attempts,
unsafe approvals and holds. Null time to criterion means unreached.
Engineering time is unknown.

With a supplied mapping direct implementation needs just the audit.
Without a mapping, probing the previously omitted position saves one
label when the key survives, offset by a lookup. Switch the second and
third roles. Fresh fitting now takes two total calls, requalification
four. Blind reuse makes one harmful offer. Overwrite the old rule with
the new one and two old answers break. Versioning preserves them. Keep
the library only if it saves total work on fresh families against an
equally informed alternative at acceptable risk. The separate transfer
archive tests a supplied correspondence and joint decisions on 3,456
conditions. This smaller exercise tests a single desk.

## 6. Two ways to run out of options

Run `python3 -ISB counterexamples.py`. In a four-row invented menu,
ordinary passes one, a specialist passes two at eight extra units and
a format-triggered fallback also passes two at two extra units. The
fallback can see bad syntax before grading. It misses a well-formed
wrong answer. Even hindsight covers only three.

Two desks each promise a seat when needed. Each local plan uses at most
one seat. Remove simultaneous demand and a one-seat plan looks sound.
Put it back and inspect the empty feasible set. A reservation can deny
a second promise, a second seat changes supply, and a named refund duty
changes what is promised. Count the declined or waiting rider too.

## Where does a proof enter a decision?

Only the ride decision below uses the standalone theorem. In the book
checkout, from `lean/`, run
`lake env lean ../experiments/intelligence_development/Promise.lean`.
This file checked separately from the 344 registered targets (330
implemented, 14 planned at this review). A build checks the encoded
implications. The service owner still owes the observations.

| Decision | Who checks which premise? | What follows, and what could break it? |
|---|---|---|
| Booking | Operator confirms the matching fields | Join them while current. A switch to platform changes the answer. |
| Router | Evaluator freezes completed eligible answers | Their union bounds selection. Adding raw candidates changes the set. |
| Composition | Designer verifies additive displacements | Reorder moves freely only there. Express service breaks commutativity. |
| Reuse | Librarian confirms the role mapping | Reuse the matching version. A branch swap can authorize a wrong release. |
| Inquiry | Auditor reconciles inspected tokens against an independent roster | Credit only inspected needs. Hidden cases defeat a queue-only denominator. |
| Review | Supervisor observes how the final slot is sampled | A fresh draw is uniform. Reusing the first ranking changes the odds. |
| Ride | Dispatcher checks worlds, available actions and deadlines for Dispatch.commonResponse | One response must work across each observation class. Two desks can both have local witnesses and exhaust one seat. |
| Delivery | Receiver can look up the exact operation | Check status before replay. A missing record can leave the effect unknown. |
| Corrected research | Analyst checks the comparator pool and cutoff | Reconsider the decision. A later pool cannot stand in for the original one. |
| Programming | Independent grader checks task novelty and baseline headroom | Require fresh gains. A perfect ordinary baseline leaves no success gain to measure. |

In the file, portalInsufficient keeps the two receipt states indistinguishable.
standbySuffices grants a genuine alternative. clerkSuffices grants timely
distinction and authority. lateClerkInsufficient withdraws the clock margin.
The dispatcher must verify each grant. A copied portal, phantom spare,
read-only clerk or delayed response defeats the corresponding service plan.
None of these declarations identifies missing worlds or measures search cost.
