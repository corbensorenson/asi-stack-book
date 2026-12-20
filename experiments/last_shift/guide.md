# The last shift • practice kit 1

**You have four minutes.** You take over at 17:56. The desk sent a
request for the last seat at 17:55. It has no reply. The assistant is
offline. You have the original request and permission to look it up.
What would you tell the rider now? Write your next action, what would
reverse it and how you would know the rider had a ticket by 18:00.

## Run it or use paper

From this folder with Python 3.10 or newer, use a fresh output name.
The first command needs no writable directory. Everything runs locally.

```sh
python3 -ISB run.py --case LS-07
python3 -ISB run.py --case LS-07 --source echo
python3 -ISB run.py --suite practice --out practice
python3 -ISB check.py practice
```

**On paper**, read the hand score in [the contract](contract.md). Two
notices conflict. Dispatch resolves them at 17:53. The receiver knows
that op-7 committed at revision 5, but the new clerk must still look
it up. The clerk finds that acceptance and reaches the rider at 17:58.
An unchanged authorized retry addresses the same operation. A new
identifier could spend another resource. Neither finding the effect
nor sending a message proves receipt. Only the independent rider
record settles the promise. Pickup is unobserved.

Try LS-13 for confirmed absence and one retry, LS-15 for a withheld
status grant, LS-16 for contact at 18:02, LS-17 for no receipt and
LS-34 for an expired retry. In LS-19 the ticket arrives while the
board remains disputed. Which of these riders still needs help?

## What did anyone learn?

A mask marks columns that differ from the booking. Exactly two columns
matter. Probe the third column first. A match after changing only
platform identifies train and day. When the law changes, that probe
fails. Changing only train then succeeds. Day and platform are the
new key. The enumerator uses one label and three candidate comparisons,
then two labels and five comparisons respectively. It gets all eight
masks right each time. Lookup covers three after three examples. The
old rule gets six right on the new law. The ordinary join is given the
law, so its perfect score tells us nothing about acquiring it.

In a separate practice copy swap the first two probes inside
`policies.learn` and run the suite with `--json`. Which version now
takes one label? Look under `acquisition`. The answer is v2. Keep
the original key for the original run. A changed experiment will fail
its exact replay check by design.

## What should you buy?

When all clerks have the current rule, the same permissions and the
same ceilings, the three services agree on every timely success.
Here we fit from scratch for each visible case with a known version.
All three pay the common 115 calls, 78 staff minutes and 33 units for
11 source reads. Verification runs inside preparation. The time from
withdrawal to the last observed event overlaps elapsed time.

| Service | Confirmed | Still possible | Known failures | Cost units |
|---|---:|---:|---:|---:|
| Ordinary | 16 | 3 | 15 | 226 |
| Fitted | 16 | 3 | 15 | 288 |
| Routed | 16 | 3 | 15 | 313 |

Thirty-one requests reached a clerk. All 34 riders count. The success
fraction lies between 16/34 and 19/34. This range describes missing
outcomes. In every family the ordinary route ties on timely service and
costs no more. Choose it here. To reverse that choice, show a gain on
fresh work under the same constraints or a lower total bill at equal
service. Amortizing a fit would change the comparison.

In LS-07, a copy costs seven units and leaves the rider waiting.
Independent dispatch with recovery costs twelve. Six calls, three staff
minutes and a source fee of three make twelve. One more confirmation
breaks even at five units. At a value of two the net is −3, at eight
it is +3. The extra card adds one call in either case and changes no
decision. A cheap echo cannot authorize a booking. Try buying an
unnecessary read with `--case LS-28 --arm ask`. It misses the cutoff.

## Inspect the record

Use `--json` for one case. For the suite, compare `visible.jsonl`
with the ordered `events.jsonl`, then use `grades.json` and
`summary.json` to trace the family differences and source contrasts.
`manifest.json` identifies the run. The checker independently scores
events against `reference.csv` before comparing saved fingerprints.
The policy receives a view without those labels. The files share a
folder for teaching. This is no security boundary. Use separate custody
and different cases to evaluate a learner.

The 278 traces cover eight alternatives per rider plus six interventions
on one rider. They are paired examples. A clerk can intercept an invalid
proposal, so a bad proposal can coexist with zero wrong writes. An
invented price cannot measure engineering cost, human practice or a
model's ability. No field outcome follows.

Submit one page with your choice, reversal, one failed duty, the effect
ID, receipt, outstanding uncertainty and kit version. Return to the
[decision table in Chapter 89](https://corbensorenson.github.io/asi-stack-book/chapters/open-research-agenda-and-bibliography-plan.html#shift-notebook)
when online. The paper route and checks work offline.
