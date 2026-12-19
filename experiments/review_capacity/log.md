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
