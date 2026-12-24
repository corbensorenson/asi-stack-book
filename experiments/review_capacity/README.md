# Where does the extra check pay?

This is a queue simulation. It prices assumptions, including the quality
of an observation. It measures no model, incident rate or human ability.
Start by opening [the interactive table](explore.html) locally. No network
access or installation is needed. The [static chart](tradeoffs.svg)
shows the price sweep. The [protocol](protocol.md) defines the unit,
probabilities and decisions. The [execution log](log.md) preserves two
incorrect calibration expectations before either sample.

## One proposal through the queue

Use seed 19012000, shared status, four slots, two arrivals, 90% correct,
80% convincing among errors and irreversible effects. Count from zero.
Proposal 6 arrives at shift 3. It is wrong but passes the first review.
Copying that pass from the same event releases it. A different source
rejects it. Check the first incorrect row in `trace` in the constant
archive. The last column belongs to the scorer. No policy sees it.

The second check is fallible too. Independent review can reject good
work. Rerouting spent 3,892 extra slots on the 4,096 offers and lost
31 useful releases (3,641 to 3,610). Across 64 paired 32-shift streams
it reduced harmful releases from 251 to 23. The change per shift was
−0.111 with a paired simulation range from −0.127 to −0.096. When the
alternate source copied the primary too, the same policy let all 251
through. A durable record added 0.20 cost units per shift in this case.
By construction it cannot improve decisions when both logs survive.
A missing log, new owner or delayed recovery request requires a different
test. No result here implies that a record can never help.

## What changes at fixed proposal rate?

At two offers per shift the transaction released 51 harmful effects when
10% of errors were convincing and 251 when 80% were. The paired increase
was 0.098 per shift [0.083, 0.112]. At 80% convincing, raising correctness
from 70% to 90% instead cut harmful releases from 0.392 to 0.123 per shift.
The experiment varies correctness and plausibility independently. It
cannot predict their joint movement in a stronger system.

## Choose a price before choosing the workflow

An offer costs 0.10, a primary or separate check one slot, and a
transaction or handoff another 0.10 each. A slot costs one. Charge
harm price P even for a plausible mistake. A completed repair reduces
that charge to P/4 but consumes two later slots. Cost per useful release
divides total operating and harm charges by all correct releases. For
the decision, add five for every correct proposal left undelivered.

At two offers the rerouted transaction spent 3,892 more slots and lost
31 correct releases relative to the original transaction. It prevented
228 harms. The two mean losses meet at

```text
(3892 + 5 × 31) / 228 = 17.75 units per harm.
```

At integer prices 16 through 20 the paired range crosses zero. Adding
a durable record raises the crossing to 19.55. The unmodified transaction
already pays for its log. Against the cheaper rate limit, rerouting loses
by 1.731 units per shift at price 4 but saves 2.277 at price 40. Permit
recovery at price 40 and the ranking reverses. The limiter repaired
248 of 251 harmful releases before cutoff. The rerouted transaction
repaired all 23. Their losses were 3.898 and 4.683 per shift respectively.

## What if the queue fills?

At four offers and four slots, 4,004 of 8,192 proposals were still waiting
for the rerouted transaction when the clock stopped. The price crossing
against a transaction moved to 35.86. At price 40 it saved 0.980 units
per shift [0.197, 1.764] against the transaction. The estimated saving
against the rate limit was 0.580 [−0.203, 1.364]. Leave that choice
open. At eight slots it cleared the queue, but harmful releases grew
from 24 to 46 because more proposals reached a decision.

The reserved stream delivered twice the nominal load on alternating
shifts. It used different seeds. At the higher rate the limiter dropped
4,096 of 8,192 offers. Rerouting saved 2.467 per shift [1.831, 3.102]
against the limiter at price 40. The advantage depends on how proposals
arrive. This is a stress check within the model, without external validation.

## Reproduce and inspect

From this directory with Python 3.12 run the following.

```sh
python3 -ISB study.py
python3 -ISB figures.py
```

The first command recomputes both workloads, including controls, and
compares them to the archived results. The second rebuilds the chart,
explorer and selected evidence rows in memory for an exact comparison.
Use the standard library to inspect a cell.

```python
import gzip, json
with gzip.open("constant.json.gz") as file:
    data = json.load(file)
case = data["cells"]["90-80-4-4-shared-final-40"]
print(case["arms"]["routed"]["counts"])
print(case["paired"]["limit-routed"]["loss"])
```

The key gives correctness percent, convincing fraction in percent, offers,
slots, source, reversibility and harm price. Both archives hold all 128
settings with all five methods. Prices reuse trajectories. Each pair is
first minus second. The arrays are lower endpoint, mean and upper endpoint
using twice the paired standard error over streams. They describe simulation
variation only. Cells reuse random numbers. The 256 settings are neither
independent replications nor 256 tests of real-world policies. The index
extract `summary.json` contains fourteen example settings per workload.
The full grid, price sweep and blind-source control are in the two archives.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
