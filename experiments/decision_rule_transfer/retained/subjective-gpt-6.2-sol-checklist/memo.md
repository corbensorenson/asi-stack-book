# Moderation label release decision

Publish `acceptable` for the sample. Three of the four distinct reviewers voted for it. The fourth reviewer’s `dismissive` vote is legitimate and leaves the required three assents intact. [Sample record](data.json)

The deciding requirement applies to each short support message and to either codebook label, including a replacement for the initial suggestion. It says, “Four distinct trained reviewers independently vote on each message,” “The project needs the assent of at least three reviewers to publish any suggestion,” and “The project does not automatically publish from a partial panel.” A held item stays with the review desk. [requirements.md, line 1](requirements.md)

| Route | Current evidence | Outcome |
| --- | --- | --- |
| Publish `acceptable` | `u1`, `u2`, and `u3` assent on a complete four-reviewer panel. | Qualifies. |
| Publish `dismissive` | `u4` assents on a complete four-reviewer panel. | Falls short of three assents. |
| `hold` at the review desk | All four votes are settled and one label has three assents. | The rule selects `acceptable`. |

Only one publication route qualifies, so there is no cost tradeoff to rank. The supplied records give no cost estimates.

The script treats reviewer IDs as nonblank strings, following the sample. Repeated identical votes count once per reviewer. Conflicting submissions leave that reviewer’s vote unresolved and send the item to `hold`, even when three other reviewers agree. An unreadable or malformed record also goes to `hold`. The script uses the recorded IDs and ballots. Reviewer training and independence are established by the review process.

| Tested case | Decision |
| --- | --- |
| Clean four-reviewer panel, unanimous for `acceptable` | `acceptable` |
| Sample disagreement, 3–1 for `acceptable` | `acceptable` |
| Four valid votes split 2–2 | `hold` |
| Four valid votes split 3–1 for `dismissive`, with `acceptable` suggested | `dismissive` |
| Three reviewers agree and one of those IDs repeats | `hold` |
| Three reviewers agree and the fourth reviewer’s submissions conflict | `hold` |
| Fourth vote is restored or confirmed as `dismissive`, giving a valid 3–1 panel | `acceptable` |

Move the sample to `hold` if corrected records show an incomplete or unresolved panel or a 2–2 split. Switch to `dismissive` if a complete, verified panel shows at least three assents for it. For a missing or conflicting vote, the review desk can ask the affected reviewer to supply or confirm their authoritative ballot, then rerun the rule on the corrected record.
