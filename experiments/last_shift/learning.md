# What did the learner get for free?

Extract the desk ZIP into an empty folder. Open a terminal in it. Python 3.12
and its standard library suffice. All inputs are invented and visible. Use
a new filename for each saved state. No network or model download is needed.

## Make a prediction

A mask records three mismatches. Zero means equal. The teacher accepts a
record exactly when every required field agrees. You can choose which
question to ask. Suppose fields 3 and 1 each proved necessary. Could
changing field 2 alone matter? Write down both answers before running

```sh
python3 -ISB learn_key.py learner.json --law 123 --budget 2
```

Read the first line. Only key 13 remains, yet the first miss is (0,1,0).
The starter assumes **exactly two** fields matter. Save a copy of
`learner.json` as `mine.json`. Change `widths` to `[1,2,3]`. Run again
with `mine.json`, first at budget 2 and then at 3. Try reversing the order
or setting `adaptive` to true. To reset, use the original JSON.

With the wider prior, 13 and 123 both survive the first two answers.
You can reject (1,0,0) under either key. For (0,1,0) you must ask.
The eight possible questions give 512 depth-two trees including repeats.
No tree has more than four terminal answers. Three singleton interventions
tell you exactly which fields matter, assuming some conjunction is right.

Run `python3 -ISB field_split.py`. An exception accepts a matching train and
either a matching day or a matching platform. The singleton demonstrations
are consistent with train alone. One **extra** check at (0,1,1) empties the
set. The teacher had that exception all along. You had evidence against
the entire class only after this check. An inconsistent repeated label is
a different defect. Repair the instrument first.

## Compare equal information

`python3 -ISB learn_key.py mine.json --json` prints each query, surviving
state, prediction and error for budgets zero through three. The table stores
only literal answers. Membership sets a bit per singleton. Elimination
removes inconsistent programs. Adaptive search minimizes the imbalance
between the two answer groups in the specified order. Ties go to the
first option. A public rule is a privileged ceiling during learning.
No incorrect proposal can buy another label from the final grader.

The instructor charges one tick per demonstration and eight final checks.
Fit units count consistency comparisons in each update or entries copied,
plus candidate votes for adaptive splits. These are accounting conventions.
They exclude interpreter overhead, repetition for logging and human tuning.
No tuning calls or retries are provided. Holds earn zero. For the seven
conjunctions, the grader checks which keys fit all paid replies. A hold
is avoidable when those keys agree on the requested decision. The table
with three labels still holds on 35 inputs. All 35 are answerable under
this assumption. For the exception the grader leaves this count unset.
It never supplies the surviving keys to the learner.

A training row
under a new name remains in the same group. Document tests use different
values and opaque ordered slots. Three paid examples identify the relevant
slots without supplying their names. They cannot identify the meaning of a
name or a changed rule. A classifier trained on the same three bits would
still need a prior about interactions. The document exercise tests that
assumption directly. It supplies no estimate for text understanding.

## Can the next clerk use it?

```sh
python3 -ISB learn_key.py learner.json --law 12 --version v1 --save start.json
python3 -ISB handoff_lab.py start.json
python3 -ISB handoff_lab.py start.json --json
```

The second command starts a fresh process. It checks the file and reconstructs
the state from its labels. This catches corruption, not a dishonest teacher.
LS-01 and LS-02 reuse the original fields. LS-06 announces v2. A warm
policy holds. Ignoring the change proposes R, blocked by the operator.
A refresh proposes K. LS-33 announces no usable version. Hold it open.

Compare the ordinary rule with fits only when the operator has the law.
For a hidden rule compare learners with equal observations in the first
experiment. On the service ledger every demonstration costs one. Reusing a
fit saves its setup cost on the second identical role. With the law supplied,
ordinary code needs zero setup labels at every workload. No price for acquiring
the law was measured. The simulated label work happens before release.
The training clock is separate from the delivery clock.

The relief clerk first resolves the old LS-07 intent by status, then makes
new decisions under separate grants. The old seat is never offered again.
Both new correct requests keep existing trains. The staff ledger starts at
eight. The late appeal needs five staff units. If those units are gone, name
the outstanding duty instead of recording a free correction. Removing model
inference or its file leaves an ordinary fallback. Removing that fallback as
well stops the work. Taking away only independent observation loses the
second confirmation. Inspect the per-case moves, charged calls, checks,
elapsed ticks, unknown pickup and unserved obligation separately.

## Bring your own learner

Predict whether testing fields 1 and 2 together saves a label. Run these
in the extracted folder with a new filename.

```sh
python3 -ISB my_strategy.py pair-first.json
python3 -ISB handoff_lab.py pair-first.json
```

Edit only `question` or `answer` in a copy of `my_strategy.py`. A question
receives the public configuration, an immutable history of (mask, answer)
pairs and the remaining allowance. Return an unused three-bit tuple and a
nonnegative integer work charge. Return None in place of the tuple to stop.
The answer function receives that history and a mask. Return True, False
or None to hold. You can fit your own representation from that history.
The file stores the eight behaviors in lexicographic order, never your code.

For key 12 a rejection of 110 follows from either of the later rejections.
Which question did we give up? Testing 001 would tell us whether the third
field matters. Count correct, wrong and held on the eight masks. The
starter can propagate the two rejections but holds on 000 and 001. The
conjunction learner with the same observations knows 000 must pass.
The ordinary three singletons resolve all eight. Try changing the first
question to 001. Can you explain any remaining hold?

Replay checks the paid transcript and arithmetic. Counts include the
reference fit and declared question work. Custom prediction time is
unpriced. In this public exercise the teacher, strategy and responses
are local and editable. A file digest cannot certify an honest run.
The second command reloads the responses in a new process. A fresh
fit in that comparison uses the service's built-in policy.

## Which return policy can you quote?

Pine's English web notice says 30 days. A print amendment says 45 days.
A newer draft offers unlimited returns. Which text reaches a kiosk?
Use a fresh directory name. Only the first command writes state.

```sh
python3 -ISB notices.py pine --prepare
python3 -ISB notices.py pine
python3 -ISB notices.py pine --json
```

The first process buys three labels and saves a rule plus the first
revision of each notice. The next reads the cache and applies later
rows of `revisions.csv`. The learned rule matches project and locale.
The ordinary service has that mapping from the beginning. Both see the
same documents and can ask the same publisher to check a candidate.
Acquiring the public mapping has no price in this exercise.

Follow the first request. Sort matching notices by revision. Revision 3
fails the publisher check. The planner tries revision 2, checks its text
and returns 45 days. Skipping verification delivers a draft. Stopping on
the first rejection withholds a usable answer. The last request changes
the channel. Try using project and channel as the key. Which locale can
slip into the candidates? Why does the independent register still matter?

Count one per update loaded, row inspected, demonstration and publisher
check. The ordinary plan spends 4 + 35 + 7 = 46. Fitting adds three
labels and 31 separately reported fit operations. Neither charge includes
common file reads, sorting or human work. These prices are illustrative.
Four requests can be answered. Cedar has no approved French text.
After the second request, withdrawing the model costs two answers if
the supplied fallback is also gone. Losing the publisher blocks all four.

In a disposable extraction change 45 to 99 in the CSV. Keep the same
revision number. Predict which two answers disappear and inspect the
attempts. Restore the original CSV to reset. The verifier compares the
actual notice as well as its identity. The separate answer sheet can
catch a bad return. Both were written for this invented exercise.
No live publication, language understanding or field savings follow.

### Which result did I save?

Use `--mode single --json --save mine.state` with the chosen law, role and
budget. Only the evaluator knows the law. With the wide prior and law 123,
two purchases leave 13 and 123. They disagree on 010, so seven pass and one
is held. Three purchases settle all eight. A correct prediction on one mask
cannot validate a prior that excludes the exception. Use `--mode panel` for
v1 comparison summaries at three labels, or add `--json` for all budgets.
Rail and notice states carry different ordered field contracts. Use
`--task notice` for a deliberate notice fit. Only the explicit legacy loader
(`load(path, legacy=True)`) permits an unbound old file for historical study.

On LS-05 the platform changed. Train and day still agree. Key 12 proposes R
while 13 and 23 hold. Compare that separation with the unchanged four-case
warm run. Source loss removes the ask action even for ordinary fallback.
Trying it invalidates the submission. Holding keeps the duty open. Resolving
the old LS-07 intent uses a separate receipt lookup. Five staff units reserve
the worst case for LS-23. Only actual work is charged. With v1 key 12 under
source loss, four left means referral and five buys the late attempt.

The full scan bills one per setup label, stored update, inspected row and
publisher check. Proposal ordering adds zero here. Fit work stays separate.
With both routes gone, only the first two requests scan seven rows each.
The 20-unit batch puzzle below uses different prices.

## Should you buy the second check?

The editable desk revision 3 adds the notice game. Extract into an empty
folder. With Python 3.12, keep the prediction on paper and run

```sh
python3 -ISB notice_game.py --save reversed.json
python3 -ISB notice_game.py --verify reversed.json
python3 -ISB notice_game.py --world 132 --save rival.json
python3 -ISB notice_game.py --panel
python3 -ISB notice_fit.py --save fitted.json
python3 -ISB notice_game.py --learner fitted.json --save chosen.json
python3 -ISB notice_fit.py
```

The world digits give the approved Cedar English, Pine English and Pine
French revisions. The answer sheet checks exact bodies. A request ID and
its revision together name a candidate. A check records observation
(request/check index/balance), revision, acceptance and remaining units.
Subtract two to recreate a check. Each batch costs its length. Every hold
has a reason and a duty. Zero in a move means voluntary hold.

Copy just the JSON array under `run.actions` into a new file. Pass it to
`--choices moves.json`. Try changing the last choice to zero. The result
remains valid and loses a customer. Reusing the same observation twice
fails. A local Python function may instead consume the view in
`notice_game.choose`. This is trusted code in the same process. Never load a
stranger's function. Exchange only JSON and check the intended scenario.
The checker validates actions, not an assertion about who produced them.

### Did the first purchase change tomorrow?

Predict first. A separate archive has Vale English and Delta French
documents. Both ranks start at 1/2. With one fictitious win and one loss
as prior counts, the first two checks cost four and give English
[newest rejected, second approved]. Scores become 1/3 and 2/3.
On Pine web this leaves 16 instead of 14. The table uses locale and
observed rank only. It picks the higher estimate, newest on a tie, then
tries the remaining proposal if allowed. Inspect `paid[0]` and `counts.en`.
There are only two binary cues. A linear classifier adds no useful
partition here. Every fit uses separate source publishers, document
families and revision histories. The five customer requests are related
practice, including both channels of Pine. Nobody tunes a winner.

| Method | Paid labels | World 122 delivered / spent | World 132 |
|---|---:|---:|---:|
| Newest or cold | 0 | 3 / 20 | 4 / 18 |
| Reverse | 0 | 4 / 18 | 3 / 20 |
| Supplied English cue | 0 | 4 / 16 | 4 / 20 |
| Complete table | 8 | 4 / 16 | 4 / 20 |
| Passive, alternating or least observed | 4 | 4 / 16 | 4 / 20 |
| Shuffled labels, no signal, no locale or publisher only | 8 | 3 / 20 | 4 / 18 |

The last row groups separate controls. The publisher shortcut has no cell
for Pine. Passive observation never checks rank two. Its prior beats the
measured failure at rank one. In world 112 both Pine English candidates
fail. No earlier observation separates it from 122. A plausible prediction
can hide that blind spot. Compare `--fit query` and `--fit passive` on
the same four purchases. Null means unknown. A fit update is one count
operation. Tuning and selection cost zero here. Table lookups are unpriced.
At two units per historical check, the complete fit costs 16 before service.
Against reverse it saves two per identical 122 batch, breaking even at
eight batches if updates are free. Against the supplied rule it never
recovers a positive price. Stop if that rule is available.

### Stop halfway

```sh
python3 -ISB notice_fit.py --resume fitted.json --next propose check > before.json
python3 -ISB notice_fit.py --resume fitted.json --history before.json --next change send check check send send lookup
```

This single pending request starts with eight units. Read each line of the
ledger as an event. The proposal buys the pair for two. Approval of revision
2 costs two. The change clears approval. Send is denied. Two more checks
reject 2 and approve 3. The receiver accepts one intent. Until lookup, the
customer outcome is unknown, even with no money left. Repeating send is
denied. In this toy receiving system status lookup is free. Losing the
publisher blocks checking and release. Try `--loss source`, `file`,
`inference`, `fallback` or `both` from the start. Only the last removes
both routes. The scorer and the status register remain available.
Try a second process with `--loss source --next send` on the saved
approval. Save its output, then resume that longer history with no loss.
The rejected send remains in the ledger. A previous proposal survives
loss of the learner as a recorded choice. It cannot authorize release.
The file checksum catches accidental damage. The receiving service must
check even a deliberately edited policy against current authority.

| Action | Publisher evidence | Units left | Operator duty |
|---|---|---:|---|
| Propose, check | 2 approved | 4 | Deliver 2 |
| Change, send | Approval expires, send denied | 4 | Recheck |
| Check twice | 2 fails, 3 passes | 0 | Send 3 |
| Send, repeat | One intent, retry denied | 0 | Resolve missing receipt |
| Lookup | Receipt for 3 | 0 | Close this request |

### What was assigned?

A plain `--verify` checks the file against its own settings. Add the
required fields for an assigned replay, for example
`python3 -ISB notice_game.py --verify reversed.json --world 122 --order reverse --online --exercise notice/2`.
Use `--json` for the receipt. Omitted fields remain unconstrained.
The revision identifies the issue register. Version 2 binds each action to
its visible menu, history and balance. Legacy `notice/1` replays have weaker
handles. A trace alone cannot choose in a new state. A count table can,
but its decisions alone establish neither how it was acquired nor who
made a prediction or when.

### Audit the purchases and the handoff

Run `python3 -ISB notice_fit.py --audit fitted.json`. Counts can be
internally consistent while the training story is false. The public answer
sheet in `notice_check.py` verifies lineage, feature, rank purchases,
unobserved nulls, outcomes, charges and updates in order. Without that
assignment only a state can be inspected. The file cannot authenticate
its author. Compare `--fit passive` with `--fit second` for opposite
one-rank purchasing rules. The default panel is still available with
`--panel`.

Start another incident with the first Pine English web request, n1-1,
and the visible pool [3, 2]. This is a fresh eight units. The saved
policy chooses again. Neither a check nor release authority carries over.

```sh
python3 -ISB notice_fit.py --resume fitted.json --next propose check send change send lookup
```

The receiver has already accepted the first send. The next send is
denied while delivery is uncertain. Lookup closes the original duty.
The correction points to that earlier intent and still needs fresh
authority. Try moving the change after lookup. The original delivery
stays closed in both cases. A proposal recorded before a file loss
can be reused because the paid pair and request survive. It supplies
no current label. Without the learner file the action can be replayed,
but its attribution to that learner cannot be checked from that action alone.

## Which observation is worth two units?

Before looking at the ledger, choose your objective. Here an unapproved send
disqualifies a rule. Then maximize deliveries under the cap, then minimize
total cost. Would you pay four more for one more delivery instead if you
valued a delivery at three?

```sh
python3 -ISB paid_question.py --original
python3 -ISB paid_question.py --plan NNNN
python3 -ISB paid_question.py --plan NSNS
python3 -ISB paid_question.py --order BACD --plan NSNS
python3 -ISB paid_question.py --all
```

The original panel gives each of twelve worlds one twenty-unit shift.
Read the four letters as first checks for Pine English, Pine French, Cedar
English and the kiosk. Cedar French has no candidate. N starts newest,
R reverses the pair. Inspect the remaining balances. Both NNNN and RRRR
deliver 37 for 232. Changing only the kiosk (NNNR) gains 122 and 221
but loses 131, reaching 38 for 236. At three per delivery you would decline
that trade. In 111, 112, 211 and 212 Pine English needs revision 1, outside
the paid pair [3,2]. No ranking repairs that. Full fitting buys eight labels
for 16 once, passive, alternating and least-observed each buy four for 8.
All four reproduce the free locale cue action for action in 576 settings
(12 worlds × 3 widths × 2 check limits × 2 orders of arrival × 2 archive
states × 2 source states). Finding NNNR by scanning this public panel
cost experimenter effort outside the tariff. Freeze it before the next test.

For the second panel fix the following assignments. Each row is a new
publisher and document family. The clerk sees one common cue. N means
newest and S means second. Only the purchased rank returns a label.

| Training row | Recoverable N | Recoverable S | Outside N | Outside S |
|---|---:|---:|---:|---:|
| A | 1 | 0 | 1 | 0 |
| B | 0 | 1 | 0 | 0 |
| C | 0 | 1 | 0 | 0 |
| D | 0 | 1 | 0 | 0 |

Predict Elm before opening the service ledger. With one unit of prior
weight on success and one on failure, each score is (1 + successes) /
(2 + observations). Missing stays null. Ties go to N. NNNN sees 1,0,0,0
in both environments, scores 1/3 and 1/2 and chooses S twice. No
deterministic rule can extract the environment from that history. NSNS
first separates them on B. At that point S ties N at 2/3 in one world
and falls behind in the other. The first different choice comes after C.
Final scores are (1/2,3/4) and (1/2,1/4). Moving A into the second
slot delays the first different observation to D. All 24 lineage orders
give S versus N under alternation. The full listing crosses each order
with all 16 plans and prints the first distinguishing purchase, then the
two choices. A difference in evidence need not change a choice.

Cross each history with **the same** fresh service cases. Only the grader
and the privileged ceiling know their approvals. Elm accepts S, Larch N,
Ash neither. Each is an English web request. Freeze newest, reverse,
kiosk-only reversal (here newest), the supplied cue (here S), a tied
prior (N), raw counts of paid successes by rank and the smoothed rule.
At one check Elm rewards S and Larch rewards N. On Ash insist on a hold.
At two checks both rankings can deliver on both answerable cases. A
first rejection raises their bill from four to six. Charge two proposals
plus two per check including rejections, cap four or six per request.
Pay eight once per fitted policy for four observations and record four
updates. Updates have no separate tariff. No tuning or selection calls
are allowed. For repeats add every service bill to that single setup.
On balanced Elm and Larch a free fixed order already ties deliveries.
Even perfect training information cannot tell which service mix will
arrive. These invented counts establish distinguishability under one
construction. They give no estimate of calibration, field prevalence,
service improvement or human learning.
