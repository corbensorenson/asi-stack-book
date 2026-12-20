# Should you spend two minutes checking?

Run with Python 3.12 in this directory. No installation, account or network is required.
The JSON file is your policy. Keep the rest of the exercise fixed. This is an invented
practice set. Anyone can inspect the cases, so it cannot measure generalization to new work.

```sh
python3 -ISB practice_desk.py starter.json
python3 -ISB practice_desk.py starter.json --view review --next lookup
python3 -ISB practice_desk.py starter.json --view review --case LS-28
```

At 17:56 your predecessor has no reply. Choose lookup, retry or announce before
running the second command. Which observation would let the clerk try again?
In the review, tick 0 is 17:51. Read the actor column. Only the receiver can
supply current status. At tick 7 the lookup reveals acceptance. The rider
confirms receipt. No driver has reported a pickup. A confirmed absence would
allow one unchanged retry under a current grant. An unknown status leaves
Lee responsible for review. Compare LS-13 (absence), LS-15 (unknown),
LS-16 (late), LS-19 (confirmation with a dispute) and LS-31 (pickup).

Now save a copy as `mine.json`. Change only `read` from `always` to
`conflict`. Predict which of LS-07 and LS-28 will change. Try `never` as well. Use the unchanged `starter.json` to reset.

```sh
python3 -ISB practice_desk.py mine.json --suite
```

The rule applies only when a source is available. Reading costs two ticks and
three price units plus calls. Keep a running train (K), replace a cancellation
(R) or leave an explicit hold (H). A board copy cannot settle a conflict.
The fields decide which notices match. Try omitting train from v1, or using
train instead of platform in v2. The operator still enforces the actual law.
A fallback guess on missing evidence can be blocked. It earns no confirmation.

**Check your prediction.** LS-28 has a clear notice and only three minutes.
Reading again delivers at minute 5 instead of 3. Conditional reading saves
the deadline and reduces cost from 10 to 5. On LS-07 both policies need
dispatch. Never reading abandons that rider. On LS-03 the second reading
is a copy. Holding is right even though the service count stays at zero.

A policy sees only the immutable Desk. A Move names the observation, action,
citations, reason and next owner. The runner issues grants and makes effects.
The grader replays the moves against the scheduled world before checking
independent rider evidence. Event errors invalidate the instrument. A
well-formed guess can fail on merit. The JSON interface never runs submitted
code. The reference world and its replay share transition code, so a common
simulator bug remains possible. The v1 exact checker covers only its archive.
