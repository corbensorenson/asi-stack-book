# Evidence-Quality Vectors

Updated December 12, 2026

Can a system pass a permission check and still do something it should
never have been asked to do? Start with a grant to correct one file.
The requested patch also changes a second file. The checker refuses
the patch. A manager now grants access to both files. The same checker
accepts it. Which questions did the two decisions answer?

| Question | What could change the answer? |
|---|---|
| Who should be allowed to grant access? | A person affected by the change can dispute the manager’s mandate. Hear that objection, identify the source of the mandate and establish who can review it. A passing test supplies no such authority. |
| Does the rule exclude silent expansion? | State the assumptions about identity, scope and timing. One valid sequence in the model that widens access without a new grant would refute the invariant. |
| Is the rule enforced at the write? | Change the grant between the check and the write. Observe which file actually changed. A correct permission record can coexist with the wrong effect. |
| Does the extra step improve recovery? | Compare with ordinary scoped change control on the same interruptions. Count incorrect repairs, holds, missed effects and active work. Give both workflows the same observations and recovery options. |
| Will that benefit survive a change of team? | Ask another maintainer to recover an unfamiliar interruption. Keep task selection and instructions fixed. A second run by the original author cannot settle this question. |

The [three contribution decisions](three_defended_contributions.md)
apply this distinction to an implementation, two citation policies and a
receiver simulation. For a composite claim, separate each proposition
before reading its evidence. A single chapter can contain an obligation,
a formal condition and a prediction about outcomes.

## Read one record

Use the [authority dossier](https://github.com/corbensorenson/asi-stack-book/blob/77cf530f8aa80a93157ff55e20dd8213e5ce7846/evidence_quality/claim_dossiers/system-boundaries-and-authority.md#L13-L28).
The chapter’s recommendation is normative. Invariant 1 is formal.
The [decision on that invariant](https://github.com/corbensorenson/asi-stack-book/blob/77cf530f8aa80a93157ff55e20dd8213e5ce7846/evidence_transitions/post_v2_3/p5_authority_no_silent_expansion_synthetic_test_backed.json)
accepts a synthetic test within a finite sequential model. A formal
statement can be tested on examples while a general proof is still
missing. To claim an operating benefit, inspect the comparator,
the observed outcomes and the costs separately.

The [chapter records](https://github.com/corbensorenson/asi-stack-book/blob/77cf530f8aa80a93157ff55e20dd8213e5ce7846/evidence_quality/core_claim_vectors.json)
at the linked revision show the earlier treatment of dates. For the
corrected view in a checkout, use the commands below. Find the chapter’s
`claim_id` in `evidence_quality/core_claim_vectors.json` and inspect the
eight dimensions, their explanations, references and remaining gaps.
Review independence, reproducibility, recency, coverage, adversarial
strength, validity, artifact access and transfer distance separately.
Adding them up would hide the missing observation.

## Which date belongs to the result?

The original guide covered 54 chapter claims. The current registry covers
89. All remain at `argument`. For 36, the record points to a nearby
local replay. For the other 53 it records no such reproduction. Neither
group has established transfer for the chapter claim.

Earlier records reused July 13 in a sentence about regeneration and
treated the repository snapshot as current. The date suffix on
`vector_id` survives for citation continuity. The corrected
`snapshot_date` reads the date on the standing disposition set, July 24.
Neither value establishes when a study was last checked. All 89
recency entries now say `unknown`. That leaves a dated component
result usable for its own inputs. To use it in a new decision, compare
the versions, population, observer, assumptions and expiration conditions.
A changed dependency requires a fresh check of the affected inference.
Keep the earlier run available with its original scope.

### Can I reuse a saved result?

Open [Check a saved citation](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/citation-history.html) from the evidence registry. Compare
the run ID or passage against the book revision you saved. Look at
the changed fields and the original limit before drawing a conclusion.
A missing record or a governing correction calls for review. A
second run can address a different question. Retain the old answer
for its own conditions and check the later result separately.

| If this changes | Before using the result again |
|---|---|
| Consumer or decision | Identify the actual input the new consumer uses. Repeat the decision on matched cases. |
| Model or environment | Name the versions and configuration. Repeat the affected measurement under the new conditions. |
| Source or data | Compare the passages or rows at their exact versions and trace which conclusions depend on them. |
| Policy or observer | Record the old and new rules, shared inputs and evaluator. Reassess the affected cases. |
| Replay code or input | Compare the named file at the recorded source revision with the download. Check the old observations with both and test a case that could separate them. |

Record the claim, old and proposed conditions, evidence checked,
remaining limits and reviewer. Keep a changed use on hold until
that comparison supports it. The selector is a local reminder.
It cannot detect changes outside the supplied records or certify a
new decision. Unknown conditions leave the proposed use open.

The [scorer example](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-matched-release.html#run-paired-release-observers)
shows the distinction. Each run lists the original Git blob for each
declared input. From a full checkout, check those identities against
the actual source trees with the first command below. Exported builds
can compare file contents against the recorded identities without
Git. A substitution needs its own run ID, path, old and new file
identities, source commit, command, protocol and result digests, and
a written limit. Restore the original or review the exact change.
For a new observation, add a run. Keep the earlier result intact.

~~~sh
python3 scripts/research_studies.py --verify-input-history
python3 -m unittest discover -s tests -p test_research_applicability.py
~~~

~~~sh
python3 scripts/validate_evidence_quality_vectors.py
python3 -m unittest discover -s tests -p test_evidence_quality_dates.py
~~~

The generator reads the core decisions in
`claim_decisions/v1_x_core_claim_dispositions.json`. Changing only
the decision date in a test leaves all eight dimensions and the
identifiers unchanged. A support change requires a claim-specific
evidence decision with the earlier state, the new evidence, a reviewer
and an explicit limit on what follows.
