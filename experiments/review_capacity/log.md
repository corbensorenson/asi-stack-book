# Execution notes

19 December 2026. Plan `4de2360b1` and implementation `a45cbee13`.
Before either workload ran, a calibration assertion failed on the
all-bad reversible stream. At two releases per shift and four slots,
the next shift spends all four slots restoring them. The alternating
pattern ends with a repair shift at tick 31. The test incorrectly
expected remaining repairs. Retain the failure. Require exactly 32
releases, 32 repairs and zero pending repairs on that input. Add a
separate last-arrival fault to require one outstanding repair and
no restoration at cutoff. No policy, queue, price or workload changed.

Second calibration, still before sampling. The initial explanation
above overlooked the accumulating queue. The first two shifts release
two and repair two. Shift 2 sees four waiting. From there, ten cycles
each use one shift for four releases and two shifts for four repairs.
This gives 42 releases and 42 repairs, 84 repair slots and 22 proposals
still waiting. A diagnostic on just this constructed input confirmed
the counts. Require all of them, plus the separate last-arrival
fault. The simulator and analysis remain unchanged.

Constant arrivals ran at `0e7d2aa0b`. All controls passed. The ordinary
transaction released 0.097656 additional harms per shift at the higher
convincing fraction in the primary comparison. Rerouting reduced the
high fraction result by 0.111328. At the higher rate the comparison
with the simple limiter was unresolved at price 40. Preserve the
proposed rules, grid, seeds, policies, charges and every paired
contrast unchanged for the reserved bursts.

The reserved burst grid ran after the constant record at `1180a07e7`.
Commit `5b92a112e` retains it. All 128 burst conditions completed.
The increase in harmful releases was 0.098633 per shift. Independent
rerouting reduced harmful releases by 0.115234 per shift at the higher
convincing fraction. The workload changed the comparison with limiting
intake. No retuning or new sample followed.
