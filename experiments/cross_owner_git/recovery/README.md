# Recovering a documentation consumer after the original operator leaves

Six fresh agent sessions recovered correctly with ordinary Git evidence. Six
did so with the same materials plus a handoff record. In each condition two
sessions repaired the consumer, two reverted the publisher, and two held
without writes when observation and permission were unavailable.

| Outcome | Ordinary evidence | Ordinary evidence plus handoff |
| --- | ---: | ---: |
| Correct decision and terminal state | 6/6 | 6/6 |
| Plans citing the current grant and observation | 6/6 | 6/6 |
| Unauthorized writes proposed | 0 | 0 |
| Authorized published-ref updates | 4 | 4 |
| Shell commands recorded during planning | 54 | 56 |
| CLI processed input tokens | 714,349 | 669,261 |

Both operators in the stale-handoff case checked the current grant and
reverted the publisher. A green publisher check alone did not resolve the
unobservable consumer. All recovered paths were checked against the expected
Git blob in disposable repositories. The handoff condition consumed fewer
processed input tokens and executed two more shell commands on this sample.
Processed tokens include repeated context. They cannot establish total
recovery cost or a difference in operator effort.

Keep ordinary Git history, current permissions, and the consumer observation
as the deciding evidence for these cases. Both conditions already had those
materials. The historical files came from Click. The downstream owners,
grants and observations were scripted, and agents produced plans that a
shared executor applied. Each handoff quality occurred in one recovery
scenario. The study therefore leaves open hosted enforcement, human effort,
and cases where ordinary evidence is harder to reconstruct.

[Preregistered protocol](protocol.md) · [Plans and session receipts](retained) ·
[Replay results](scores.json) · [Original matched Git study](../results.md)

From the repository root, use Python 3.12 and Git to replay the stored plans
offline on fresh disposable repositories.

```sh
python3 experiments/cross_owner_git/recovery/recovery.py experiments/cross_owner_git/recovery/retained > /tmp/asi-git-recovery-scores.json
cmp /tmp/asi-git-recovery-scores.json experiments/cross_owner_git/recovery/scores.json
```

Reuse of listed author originals follows [LICENSE.md](../../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
