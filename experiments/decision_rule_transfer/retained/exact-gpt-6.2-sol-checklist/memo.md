# Result cache recommendation

Recommend `candidate` for the supplied replay. The fresh path and the cached path each matched the pinned reference on all three requests. Both paths qualify on correctness, so the saved evaluation on request `c` settles the choice. The cache saves one evaluation in three (33⅓%), above the required one in five (20%). [Supplied replay](data.json)

## Acceptance requirement and scope

“The release contract certifies a route only when its answer matches the pinned required reference on every request in a nonempty replay.” The contract applies independently to each path and covers every replay request, including cache hits and misses. The same requirement sets the cache threshold at “at least one evaluation in five” and identifies `is_repeat` as the record of a saved evaluation. [requirements.md, line 1](requirements.md#L1)

## Verification and reversal

The command-line check selected `candidate` on the sample and on a clean replay at exactly 20% savings. A cached disagreement selected `baseline` while the fresh path still matched. Correcting the cached answer restored `candidate`, which also qualified in a separate replay where the fresh answer disagreed. The check selected `hold` on an empty replay and when both paths agreed on a wrong answer.

Run the existing instrumented paths on a larger, representative request replay with hits and misses. Record both outputs, the pinned reference, and `is_repeat` for each request, then run `python3 analysis.py` with that replay’s filename. Any cached answer that differs from the reference, or savings below 20%, changes the choice to `baseline` if every fresh answer matches. If the baseline also fails its correctness check, choose `hold`. An empty replay also yields `hold`.
