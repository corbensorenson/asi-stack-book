"""Editorial exercises for Appendix K. Execution stays with the validation registry."""

from html import escape
import re
from typing import NamedTuple


class Exercise(NamedTuple):
    unit_id: str | None
    question: str
    follow_up: str
    scope: str
    companion_id: str | None = None


def _command(owner, unit_id, registry):
    """Resolve a reviewed invocation without running it."""
    matches = [row for row in registry["units"] if row["id"] == unit_id]
    if len(matches) != 1:
        raise ValueError(f"{owner} needs one registered check for {unit_id}")
    unit = matches[0]
    script = unit["script"]
    expected_script = unit_id.split(":")[0].removesuffix(".py") + ".py"
    if (unit.get("args") != [] or script != expected_script
            or not re.fullmatch(r"validate_[a-z0-9_]+\.py", script)):
        raise ValueError(f"{owner} requires review of the new invocation")
    return f"`python3 scripts/{script}`"


def render_exercise(chapter, registry, *, exercises=None):
    """Keep the question visible and let readers reveal its interpretation."""
    owner = chapter["id"]
    entry = (EXERCISES if exercises is None else exercises).get(owner)
    if entry is None:
        # A future chapter can enter the book before it has a worked exercise.
        return ""
    title = chapter["title"]
    path = "../" + chapter["file"]
    start = f"**[{title}]({path}#minimum-viable-implementation)**"
    if not entry.scope.strip():
        raise ValueError(f"{owner} needs an interpretation")
    if entry.unit_id is None:
        action = "*Work through the example by hand.*"
    else:
        action = _command(owner, entry.unit_id, registry)
    interpretation = entry.scope
    if entry.companion_id is not None:
        companion = _command(owner, entry.companion_id, registry)
        if entry.unit_id is None or action == companion:
            raise ValueError(f"{owner} needs two distinct checks")
        interpretation += f"\n\nRun the second check with {companion}."
    return (
        f"::: {{#check-{owner}}}\n"
        f"{start}\n\n{action}\n\n{entry.question}\n\n"
        "<details>\n"
        f'<summary aria-label="What can I conclude? {escape(title)}">What can I conclude?</summary>\n\n'
        f"{interpretation}\n\n</details>\n\n"
        f"[What remains to test]({path}#mature-research-target) · {entry.follow_up}\n"
        ":::\n"
    )


EXERCISES = {
    "asi-is-a-stack-not-a-model": Exercise(
        "validate_stack_boundary_effect_consumer:323",
        "Follow a handoff across the 18 supplied routes. Look for the two examples where "
        "acceptable pieces fail in combination.",
        "Compare the same repair under ordinary change control. Count the time needed by "
        "the next maintainer to discover the effect.",
        "The diagram assigns responsibilities. The consumer checks whether permission and the "
        "record of an effect survive a handoff. Neither measures time saved on a repair.",
    ),
    "the-efficient-asi-hypothesis": Exercise(
        "validate_efficiency_route_search_probe:112",
        "Check the two valid traces and six rejected cases before comparing prices. The "
        "simple route remains eligible when it meets the same requirements.",
        "Estimate how often reuse actually succeeds on fresh work. Include failed repairs "
        "and the time to check citations.",
        "The ledger can disqualify a cheap route when it fails the quality test. The prices "
        "are supplied inputs. Replace them with measured costs before budgeting a deployment.",
    ),
    "system-boundaries-and-authority": Exercise(
        "validate_authority_revocation_trace:125",
        "Trace a change of permission through the five entries. Identify the entry that "
        "would have allowed the effect at an earlier time.",
        "Obtain an independent time for the real write. An observation after withdrawal "
        "leaves the ordering open.",
        "The five entries test the order of withdrawal and use. The second check includes a "
        "two-event delegation trace. A trace fixes an order that may be unknown in an actual "
        "incident.",
        companion_id="validate_authority_effect_refinement:469",
    ),
    "failure-modes-of-ungoverned-intelligence": Exercise(
        "validate_failure_taxonomy_detector_probe:111",
        "Follow each synthetic incident from its signal to the response it requires. Find "
        "the person still responsible after the alert.",
        "Sample jobs that raised no alarm. Otherwise the review cannot estimate how many "
        "stale reports escaped.",
        "The detector starts with selected incidents. The recovery check asks whether the "
        "response preserves what is known about the failure. Neither supplies a sample of "
        "ordinary jobs.",
        companion_id="validate_failure_recovery_refinement.py:445",
    ),
    "dangerous-capability-domains-and-misuse-uplift": Exercise(
        None,
        "Two classroom reports show an eight-point gain. In A, five points come from extra "
        "completions and three from presentation. In B, all eight come from presentation. "
        "Which report shows extra completions?",
        "The invented cases contain no sample of real participants. A causal estimate needs "
        "comparable groups, their starting conditions and the full attempt count.",
        "Only A attributes any of the gain to completion. The five points might come from "
        "five extra completions worth one point each or one worth five. Recover the scoring "
        "rule before reporting a count.",
    ),
    "military-ai-autonomous-weapons-and-strategic-stability": Exercise(
        None,
        "Imagine a committee reviewing a grant. Reading the file takes six minutes. One "
        "reviewer has four minutes and the other has ten. Both sign. Which record is "
        "consistent with a full reading at that pace?",
        "The assumed duration has no independent measurement. A historical claim needs "
        "contemporaneous records and testimony about the options the person understood.",
        "Only the second reviewer had enough time. The first was two minutes short. At a "
        "pace of four minutes per file both would have had time. Neither signature shows "
        "what the reviewer understood.",
    ),
    "evidence-states-and-claim-discipline": Exercise(
        "validate_claim_state_transition_bridge:108",
        "Follow the proposed change of evidence state back to its supporting record. "
        "Identify what would have to change before a claim could advance.",
        "A fresh reader must be able to recover the decisive passage and judge whether it "
        "supports the proposed wording.",
        "The bridge checks which claim may change. The second check follows the decision "
        "through its recorded stages. The source passage still needs an interpretive "
        "judgment.",
        companion_id="validate_evidence_transition_refinement.py:422",
    ),
    "scalable-oversight-and-adversarial-ai-control": Exercise(
        "validate_scalable_oversight_protocol:287",
        "Compare the seven possible outcomes of the supplied review procedure. Find the "
        "condition that keeps a disputed case open.",
        "Give an ordinary reviewer equal time on unfamiliar material. Measure missed "
        "problems as well as added review work.",
        "The first check classifies seven cases. The second follows the review through seven "
        "stages and 58 possible routes. Neither observes how a person performs under a "
        "deadline.",
        companion_id="validate_scalable_oversight_refinement.py:350",
    ),
    "human-intent-as-a-formal-input": Exercise(
        "validate_intent_intake_probe:133",
        "Compare the four accepted requests with the six rejected variants. Locate the "
        "unanswered question that blocks the proposed change.",
        "Ask the requester to correct the interpretation before any files move. Record how "
        "often a plausible reading would have done the wrong work.",
        "Intake checks the form of a request. The additional check follows a disputed "
        "interpretation through resolution. A valid record can still express the wrong "
        "intention.",
        companion_id="validate_intent_resolution_refinement:469",
    ),
    "human-factors-and-meaningful-control-in-oversight": Exercise(
        "validate_human_oversight_control_contract.py:409",
        "Check the case in which no reviewer is available. The record should leave the work "
        "on hold.",
        "Measure whether people notice, understand and can still change the decision under "
        "a realistic workload.",
        "The example assumes that no reviewer is available. A test of the proposed interface "
        "needs a person who can notice an error and exercise an override before the deadline.",
    ),
    "human-ai-communication-persuasion-and-epistemic-security": Exercise(
        "validate_communication_influence_review.py:454",
        "Follow the audience change through the review. Locate the point at which the "
        "original decision ceases to cover the message.",
        "Check who received the message and whether people understood their choices before "
        "claiming informed consent.",
        "The record identifies why the wording needs repair. Delivery would require a "
        "separate observation from the intended audience or its communication service.",
    ),
    "constitutional-alignment-substrate": Exercise(
        "validate_constitutional_alignment:120",
        "Compare the accepted and rejected changes to the rule. Name a newly permitted "
        "action before saying the shorter policy is equivalent.",
        "An independent reviewer needs to try the objection procedure with the information "
        "an affected person could actually obtain.",
        "The fixtures test whether a rule change preserves the decision record. Deciding "
        "whether the objection process is usable requires access to the material the reviewer "
        "saw.",
    ),
    "inner-alignment-mesa-optimization-and-learned-objective-integrity": Exercise(
        "validate_learned_objective_integrity.py:446",
        "Start with the two identical records of compliance. Find the supplied condition on "
        "which the competing explanations diverge.",
        "Test a prediction made before observing behavior in the new condition. Other "
        "explanations can survive a successful prediction.",
        "The traces illustrate how two explanations can fit the training cases. To test a "
        "learned policy, first train it to competence on those cases and freeze a prediction "
        "for the separating condition.",
    ),
    "moral-uncertainty-and-value-conflict": Exercise(
        "validate_value_conflicts:117",
        "Track the disagreement through the four events. Identify the choice that still "
        "needs a human decision.",
        "Check whether anyone with standing could contest the outcome before it became "
        "irreversible.",
        "The test can catch a missing decision or an expired permission. The relative weight "
        "of the competing interests comes from the supplied policy.",
    ),
    "governed-objective-formation-value-learning-and-goal-integrity": Exercise(
        "validate_objective_lease_governance.py:455",
        "Find the point at which the proposed objective would have to approve itself. Check "
        "how the reviewer handles that circular justification.",
        "Ask the affected people to correct a mistaken proxy and follow the correction to "
        "the next decision.",
        "The check follows a proposed target from its initial justification to a decision "
        "about continued use. It cannot tell whether the proxy measures the intended outcome "
        "in a new population.",
    ),
    "institutions-international-coordination-and-public-legitimacy": Exercise(
        "validate_institutional_legitimacy_review.py:460",
        "Follow the eight changes to the proposed agreement. Distinguish evidence that the "
        "parties signed from evidence of representation.",
        "Obtain an account from people outside the signatory group and identify which of "
        "their objections affected the terms.",
        "The check treats who signed and who can speak for a group as separate questions. "
        "Testing those judgments on an actual agreement requires a public record of "
        "representation and dissent.",
    ),
    "societal-resilience-and-misuse-defense": Exercise(
        "validate_societal_resilience_review.py:461",
        "Trace responsibility after service returns. Identify the remaining obligation to "
        "people who suffered a loss.",
        "Confirm delivery of a remedy with the affected group. A provider’s recovery report "
        "cannot answer for recipients.",
        "The supplied changes test who can declare recovery. A tabletop comparison needs a "
        "baseline response and a separate account of harm after service returns.",
    ),
    "stable-capability-fields": Exercise(
        "validate_scf_lifecycle_trace:129",
        "Compare the two accepted histories with six rejected variants. Check what happens "
        "when an earlier approval has expired.",
        "Repeat the comparison after a change to the underlying evidence and have a second "
        "reviewer check whether the old approval still applies.",
        "The examples fix the capability, evidence and expiry conditions. A replacement has "
        "to meet those conditions for the intended consumer.",
    ),
    "capability-replacement-and-rollback": Exercise(
        "validate_capability_replacement_trace_probe:131",
        "Trace the candidate through the two replacement histories. Look for the condition "
        "that prevents a trial from becoming the default.",
        "Measure losses on required cases after the change and verify recovery from the "
        "perspective of someone using the earlier version.",
        "The checker follows a proposed replacement through a recorded transaction. A live "
        "trial would also need a way to restore the earlier version and measure what users "
        "still lost.",
    ),
    "security-kernel-and-digital-scifs": Exercise(
        None,
        "A fictional interviewee allows a researcher to read two responses and publish a "
        "combined count. The researcher wants to quote one reply without a name. Is that use "
        "covered?",
        "A comparison of summaries would need to measure both usefulness and compliance with "
        "the interview terms on new, consenting examples.",
        "The interviewee approved a count. Removing the name still leaves a quotation. If "
        "one of the two responses is positive, reporting one positive response uses the "
        "approved form.",
    ),
    "adversarial-machine-learning-and-model-attack-surface": Exercise(
        None,
        "One paper describes a chosen example. Another reports eight successes among twenty "
        "randomly selected articles in a journal. Which result can help estimate frequency in "
        "that journal?",
        "Before combining reports, check how the authors selected each population and who "
        "counted an outcome as a success.",
        "Only the random sample supports an estimate of 8/20, or 40%. If the chosen example "
        "succeeded, adding it would give 9/21, about 43%, by changing how the sample was "
        "selected. Keep it as a case study.",
    ),
    "privacy-data-rights-and-information-flow-governance": Exercise(
        "validate_information_lifecycle_transaction.py:417",
        "Track the four named copies through a deletion request. Compare the results for "
        "different inventory orders.",
        "Document how the inventory was obtained. An unresolved copy or learned influence "
        "needs its own investigation and remedy.",
        "The transaction accounts for the listed copies under the stated rules. No "
        "permutation of those four copies can uncover a fifth one.",
    ),
    "confidential-and-verifiable-ai-computation": Exercise(
        None,
        "One report puts calculation A on the university server. A second confirms that "
        "calculation B returned the right sum. Can you place the correct answer on that "
        "server?",
        "A demonstration needs independent observations that connect the request, worker and "
        "result for the same calculation.",
        "No. Both reports could be true even if the university server returned the wrong "
        "answer to A. Replacing B with A would connect the two reports. You would still need "
        "to judge the reliability of each.",
    ),
    "model-weight-custody-and-hardware-roots-of-trust": Exercise(
        None,
        "A curator grants permission to distribute a particular edition of a research "
        "collection. The proposed release is an abridgment. Which version does the letter "
        "name?",
        "Obtain a decision from the responsible curator before distributing the abridgment.",
        "The letter names the original edition. Compare two otherwise identical letters. If "
        "the second also names the abridgment, that changes the permitted use. A list of "
        "cuts on its own only documents how the editions differ.",
    ),
    "open-weight-release-and-post-release-control": Exercise(
        "validate_open_weight_release_review.py:453",
        "Follow the public copy after official withdrawal. Separate actions by the "
        "publisher from actions confirmed by recipients.",
        "Measure the reach of the notice among known recipients and disclose which copies "
        "lie outside that population.",
        "The check separates publisher actions from facts about copies already distributed. "
        "Testing the notice procedure needs a consenting group and observable delivery "
        "outcomes.",
    ),
    "ai-supply-chain-integrity-and-lifecycle-provenance": Exercise(
        "validate_supply_chain_affected_paths:247",
        "Locate the third project through its build image. Compare the recorded notice with "
        "evidence that the project changed its use.",
        "Reconcile the dependency list with independently observed project work. A missed "
        "project would change the review population.",
        "The recorded example has three projects. A complete review of those three still "
        "leaves the choice of projects open to challenge.",
    ),
    "recursive-self-improvement-boundaries": Exercise(
        "validate_self_improvement_boundaries:132",
        "Compare the three valid proposals with the ten rejected cases. Find a change that "
        "would invalidate the evaluation used to approve it.",
        "Keep the earlier evaluator available and obtain an independent judgment of a new "
        "proposal before adopting the change.",
        "The supplied cases exercise the rule for adopting a proposal. A new evaluator that "
        "agrees on these cases could still judge later work differently.",
    ),
    "open-ended-improvement-engines": Exercise(
        None,
        "A proposed method beats the baseline after two repairs and twice as many calls. It "
        "also misses a mandatory stopping condition. Would a larger score gain change "
        "eligibility?",
        "The candidate missed an entry requirement. No eligible comparison at equal cost has "
        "been supplied.",
        "No. The stop was mandatory. Giving the baseline the same number of calls could help "
        "explain the score gap, but the missed stop still excludes this run. Keep both "
        "repairs in the attempt history.",
    ),
    "autonomous-replication-proliferation-and-containment": Exercise(
        None,
        "A review lists three projects in a field. All three report a result. Can you "
        "calculate the proportion of all projects in the field that reported one?",
        "A complete inventory would need evidence independent of the list. The hypothetical "
        "review provides no observations outside the exercise.",
        "The fraction is 3/3 within the list. A fourth project with no report would make it "
        "3/4 if those four were the whole field. Both possibilities fit the list.",
    ),
    "intent-to-execution-contracts": Exercise(
        "validate_intent_execution_handoff_probe:136",
        "Follow the meaning of a request from intake to the proposed work. Look for a case "
        "in which the translation would change what was allowed.",
        "Ask a requester to compare the proposal with the eventual effect. A correct "
        "translation still leaves delivery open.",
        "A handoff can preserve the wording of a request while changing its meaning. The "
        "second check follows five events and tests whether altered commands are rejected.",
        companion_id="validate_command_semantic_refinement:327",
    ),
    "perception-sensor-fusion-and-observation-trust": Exercise(
        "validate_observation_trust.py:439",
        "Give two reports the same origin. They count as one independent observation in the "
        "paired example. Repeat with distinct declared origins.",
        "Audit how often apparently different sources depend on an unreported common cause. "
        "The supplied labels assume that question away.",
        "The check uses the declared origin of each observation. Agreement alone cannot "
        "identify two reports copied from the same source.",
    ),
    "planning-as-a-control-layer": Exercise(
        "validate_planning_runtime_replan_delta:142",
        "Inspect what the planner changes after a dependency fails. Compare the affected "
        "steps with the work still permitted under the original plan.",
        "Check the recipient’s record after a lost reply. Retrying a step that already took "
        "effect could duplicate work.",
        "The first comparison concerns the plan. The second follows nine scenarios through 89 "
        "events to check how decisions propagate to effects.",
        companion_id="validate_intent_execution_vertical_refinement:324",
    ),
    "governed-world-models-and-reality-grounding": Exercise(
        "validate_governed_world_model_contract.py:406",
        "Look for the case that pauses a decision when an observation conflicts with the "
        "forecast. Check the order of all six recorded events.",
        "Test competing predictions on a stream with measured observation delays and an "
        "independent account of what happened.",
        "The fixture tests when to withhold a decision. The proposed forecasting study still "
        "needs two independently trained models, comparable interventions and observations "
        "withheld from training.",
    ),
    "reflexive-model-world-systems": Exercise(
        None,
        "A forecast predicts a queue at noon. The library opens another desk and no queue "
        "forms. Give two explanations for the same observation.",
        "A causal comparison needs records of exposure, a credible alternative policy and "
        "enough comparable cases where each action was possible.",
        "The extra desk may have prevented the queue, or demand may have been low anyway. If "
        "staff first saw the forecast after opening the desk, that forecast could not have "
        "prompted their decision. Check the timestamps before crediting it.",
    ),
    "cognitive-compilation-and-semantic-ir": Exercise(
        "validate_cognitive_compilation_traces:145",
        "Compare the two accepted translations with the four rejected ones. Find a "
        "restriction that disappears when the wording changes.",
        "Give a reader only the translated instructions and check which actions they "
        "believe are allowed.",
        "The six examples classify translations. The additional check follows eight events to "
        "test which obligations survive the translation.",
        companion_id="validate_cognitive_compilation_refinement:328",
    ),
    "cognitive-method-transfer-and-qualification": Exercise(
        None,
        "A study attributes faster reviews to a checklist. All experienced reviewers "
        "volunteered to use it. All novices declined. Could you compare users with nonusers "
        "of the same experience level?",
        "A practical test needs a reproducible analysis and an independent judgment of "
        "applicability. Listing the steps supplies neither.",
        "Neither experience group contains both choices. If one experienced reviewer "
        "declines, a comparison within that group becomes possible. It still cannot tell you "
        "what the novices would have done with the method.",
    ),
    "virtual-context-abi": Exercise(
        "validate_context_admission_adequacy:168",
        "Look for a context that passes admission but lacks what the question requires. "
        "Compare the five rejected variants with the three valid examples.",
        "Keep retrieval fixed while varying the evidence given to the writer. Locate "
        "whether omission happened during selection or generation.",
        "The record check tests whether the supplied context meets the stated requirements. "
        "The second check tests how the reference to that context gets resolved.",
        companion_id="validate_virtual_context_refinement:329",
    ),
    "durable-semantic-memory-and-knowledge-lattices": Exercise(
        "validate_durable_semantic_memory_review.py:462",
        "Follow a concept through a change in meaning. Check whether the record can recover "
        "the distinction present in the earlier version.",
        "Test questions written under both meanings after migration. Continued search "
        "access alone can hide a lost distinction.",
        "The examples test how a correction affects later use. Testing the proposed store "
        "also requires reconstructing the earlier meaning from the event history.",
    ),
    "context-transactions-snapshots-mounts-and-taint": Exercise(
        "validate_context_restart_recovery:252",
        "Trace the five projects through restart. Which actions survive restoration of the "
        "workspace? Use the ten negative cases to check the rule.",
        "Obtain a record from the recipient of a real external action. Restoring local "
        "state leaves that effect to resolve separately.",
        "The supplied restart has five projects. The additional check includes store cases "
        "that distinguish a valid return to work from reopening a stale decision.",
        companion_id="validate_context_transaction_refinement:331",
    ),
    "verification-bandwidth-and-context-adequacy": Exercise(
        "validate_verification_bandwidth_probe:170",
        "Compare the first two entries in TRACES in the script. One sends a contradiction "
        "to a reviewer. The other permits a draft. Why can both records pass?",
        "Ask independent reviewers to find contradictions in unseen papers. Charge for "
        "their time and count both missed errors and useful answers withheld.",
        "A valid record can describe a decision to stop. The first check tests the "
        "response to a supplied contradiction. The second follows the review through "
        "four events and rejects 87 changes to the records. Neither asks a model to "
        "find the contradiction.",
        companion_id="validate_verification_bandwidth_refinement:332",
    ),
    "claim-ledgers-and-belief-revision": Exercise(
        "validate_claim_ledger_revision:113",
        "Compare the five valid histories with seven invalid ones. Locate a correction and "
        "follow the downstream claim that depended on it.",
        "Check whether the correction reached a reader who already used the earlier "
        "version.",
        "The first check classifies revisions. The second follows a revision through history. "
        "A reader who saved an earlier copy can still be working from the wrong claim.",
        companion_id="validate_claim_ledger_refinement:469",
    ),
    "spinoza-verification-and-proof-carrying-claims": Exercise(
        "validate_tribunal_review:116",
        "Inspect the disagreement retained in the three valid histories. Look for a reason "
        "an earlier verdict might no longer apply.",
        "Have an unaffiliated reviewer repeat the decisive step. Two reports that share the "
        "same method can repeat the same error.",
        "The first check tests the record of a judgment. The second examines the declared "
        "relationships between methods. The record can omit a common source of error.",
        companion_id="validate_tribunal_refinement.py:335",
    ),
    "labor-os-and-typed-jobs": Exercise(
        "validate_typed_job_delivery_probe:143",
        "Follow a job from the file produced to the file acknowledged. Identify which "
        "receipt would still be missing after a timeout.",
        "Check the actual copy opened by an independent recipient. Receipt of that copy "
        "leaves the quality of the work open.",
        "The first check asks whether delivery was recorded. The second includes cases about "
        "durability. A copy can survive a restart and still contain the wrong work.",
        companion_id="validate_typed_job_refinement.py:336",
    ),
    "ai-work-surfaces-agent-harnesses-and-organizational-absorption": Exercise(
        None,
        "For a spelling fix, compare a suggestion in chat, a proposed edit in an editor and a "
        "service that edits and tests the file. In which cases has the software already "
        "changed the working copy?",
        "The comparison needs matched tasks, a common definition of success and observed time "
        "for review and cleanup in all three settings.",
        "Only the service has already changed the file. The editor changes it after the "
        "reader accepts the suggestion. In chat the reader still has to apply it. Check the "
        "saved file at the same point in each workflow. Permission to publish is a separate "
        "decision.",
    ),
    "human-ai-organizations-delegation-and-accountability": Exercise(
        "validate_human_ai_organization_accountability.py:448",
        "Trace the two delegations. Check whether the final assignee can do the work and "
        "who remains responsible if it fails.",
        "Observe who receives an objection, how long it takes to reach a decision maker and "
        "whether they can correct the outcome.",
        "The records assign work and accountability. The proposed organization still needs an "
        "exercised path from a real objection back to someone empowered to act.",
    ),
    "human-ai-symbiosis-neurotechnology-and-cognitive-sovereignty": Exercise(
        "validate_human_ai_cognitive_sovereignty.py:467",
        "Check how the comparison changes when the better individual replaces the person "
        "alone as the benchmark for the pair.",
        "Measure effort, error and the ability to work unaided later. An immediate score "
        "cannot settle the long-term effect on the person.",
        "The comparison rule can change which pair looks useful. Testing a lasting benefit "
        "needs comparable work before assistance, during use and after withdrawal.",
    ),
    "ai-deployment-transition-distribution-and-human-agency": Exercise(
        "validate_deployment_transition_governance.py:466",
        "Find the group that bore a cost despite a positive total. Trace who is responsible "
        "for the outstanding remedy.",
        "Follow both groups before and after adoption and compare them with a similar group "
        "that retained the earlier process.",
        "The record keeps the loss visible when aggregate gains are positive. The proposed "
        "study needs a comparable workflow that did not adopt the change.",
    ),
    "artifact-graphs-audit-logs-and-replay": Exercise(
        "validate_artifact_graph_replay:153",
        "Replay the two valid histories. Use the six rejected variants to find which "
        "missing relation breaks the account of the result.",
        "Compare recorded dependencies with an independently observed build. A graph can "
        "reproduce its own omissions.",
        "The supplied graph examples run locally. In the December 12 review the second check "
        "stopped at the July replay because the integrated chapter had changed. A run on the "
        "July revision would answer a different question from a test of today’s chapter.",
        companion_id="validate_artifact_reality_refinement.py:337",
    ),
    "runtime-adapters-tool-permissions-and-human-approval": Exercise(
        "validate_runtime_adapter_permissions:148",
        "Compare the two allowed requests with the seven rejected requests. Identify the "
        "permission missing from a rejected case.",
        "For a claim about delivery, obtain an independent observation of what changed and "
        "whether recovery was possible.",
        "These nine cases concern permission to issue a request. A permitted request can fail "
        "after dispatch.",
    ),
    "embodied-agency-real-time-control-and-physical-safety": Exercise(
        None,
        "A reading arrives at tick 4 and stays valid through age two. Find its age at the "
        "decision at tick 5 and at the effect at tick 7. Now move the effect to tick 6.",
        "The example assumes a common clock and a known delay. A timing claim about a real "
        "system needs measurements of both.",
        "The ages are one and three. The later use misses the limit by one tick. Moving the "
        "effect to tick 6 makes the age two, exactly on the stated boundary.",
    ),
    "inter-stack-protocols-identity-and-economic-exchange": Exercise(
        "validate_inter_stack_exchange_contract:290",
        "Find the disputed translation. Identify the condition that prevents acceptance and "
        "the separate event that would settle payment.",
        "Have two independent implementations interpret the same terms and reconcile a "
        "dispute with their own records.",
        "Nine synthetic routes test decisions under declared terms. If both parties read the "
        "same translation table, agreement gives little evidence about interoperability.",
    ),
    "multi-agent-dynamics-collective-intelligence-and-systemic-risk": Exercise(
        "validate_multi_agent_systemic_boundary.py:449",
        "Compare the two populations with the same six pairwise relations. Identify the "
        "aggregate property that changes the decision.",
        "Repeat with a different population size and a different ownership pattern before "
        "generalizing from the supplied examples.",
        "The comparison keeps local relationships fixed while varying the group. A claim "
        "about collective behavior still depends on which populations and time windows were "
        "observed.",
    ),
    "procedural-memory-and-cognitive-loop-closure": Exercise(
        "validate_procedural_memory_loop:163",
        "Inspect the three accepted histories and six rejected variants. Find the repair "
        "that works only under its original precondition.",
        "Measure later failures on unfamiliar cases and include the time needed to undo a "
        "bad repair.",
        "The fixtures test a proposed procedure. The additional check follows it through "
        "seven stages, including cases where a later use must be questioned.",
        companion_id="validate_procedural_memory_refinement.py:338",
    ),
    "routing-heads-and-specialist-cores": Exercise(
        "validate_routing_decision_lease:164",
        "Compare the three valid and seven invalid examples. Keep the choice of a "
        "specialist separate from the quality of its answer.",
        "Give each specialist the same eligible tasks and compare the final answers with an "
        "ordinary route under the same cost limit.",
        "The first example checks whether a choice is still eligible. The second follows the "
        "routing decision through seven stages. Either can succeed while the chosen "
        "specialist gives the wrong answer.",
        companion_id="validate_routing_refinement.py:339",
    ),
    "replaceable-cognitive-substrates-beyond-transformer-monoculture": Exercise(
        "validate_cognitive_kernel_abi_trace:319",
        "The independent consumer accepts one of sixteen cases. In the accepted history "
        "trace nine events to the two committed effects.",
        "Try a restart with a different worker on a fresh document. Check whether a second "
        "person can identify the exact version that survived.",
        "The trace checks sixteen cases for the declared interface. Replacing an actual "
        "worker also requires a compatible state and a task that exposes what the worker "
        "forgot.",
    ),
    "relational-dimension-compilation-and-polyadic-cognition": Exercise(
        "validate_relational_dimension_compiler.py:468",
        "Compare looking up the recipient by role with taking the second row. Reorder all "
        "three rows and count which method still returns Bob.",
        "Test unfamiliar roles and ambiguous reports. Recovering a supplied label still "
        "leaves real delivery unobserved.",
        "The six permutations test whether row order changes the answer. A benchmark for new "
        "reports would need independently assigned roles and a way to score an appropriate "
        "refusal.",
    ),
    "governed-model-training-distributed-optimization-and-scaling": Exercise(
        "validate_optimizer_policy_card.py:419",
        "Read the optimizer choice together with the saved state required for the fallback. "
        "Identify which comparison would be invalid after a partial restart.",
        "Interrupt a repeatable run and compare subsequent updates with an uninterrupted "
        "run on identical inputs. Record the cost of restoring the state.",
        "The policy card names the optimizer. The additional check asks whether all ten "
        "classes of saved state agree about the run that would resume.",
        companion_id="validate_training_run_transaction.py:468",
    ),
    "learning-compute-topology-and-adaptive-process-architecture": Exercise(
        None,
        "Two learners each use 40 examples for practice. They also share one discovery pass "
        "over 20 other examples. Count every presentation once. How many presentations can a "
        "single learner use at the same budget?",
        "A comparative run requires a common practice budget, unseen evaluation cases and a "
        "rule for assigning credit before looking at results.",
        "The common budget is 100 presentations. If each learner separately reads the 20 "
        "discovery examples, the budget rises to 120. Matching presentations still leaves "
        "communication and update costs to measure.",
    ),
    "learning-theory-generalization-and-scaling-science": Exercise(
        "validate_learning_theory_forecast_review.py:464",
        "Follow a forecast through its six stages. Identify which measurement must remain "
        "unseen when the curve is chosen.",
        "Collect that measurement at a genuinely new scale. Compare the forecast error with "
        "a simple alternative chosen in advance.",
        "A forecast record fixes the choice of model before the result is revealed. The "
        "notebook comparison needs smaller runs for fitting and an untouched larger run for "
        "scoring, including a last-value prediction.",
    ),
    "readiness-gates-residual-escrow-and-quarantine": Exercise(
        "validate_readiness_check_lifecycle:246",
        "Follow the six projects through the decision to hold one case for review. Identify "
        "the condition that would permit reconsideration.",
        "Observe whether the unresolved problem recurs during the stated follow-up period. "
        "Record who saw it and what changed.",
        "The first check uses a supplied decision to hold work. The second tests 40 routes "
        "across seven stages. Whether a problem recurs after reopening still needs "
        "observation.",
        companion_id="validate_readiness_refinement.py:340",
    ),
    "personal-compute-hives-and-federated-edge-intelligence": Exercise(
        "validate_hive_admission:146",
        "Compare the two eligible requests with eight rejected cases. Price a route only "
        "after establishing where the draft may be processed.",
        "Measure end-to-end delay on the eligible devices. Moving a private draft elsewhere "
        "would require a separate decision.",
        "The admission examples test which devices can take a job. The additional check "
        "follows work across seven stages, including changes to the recorded history.",
        companion_id="validate_hive_lifecycle_refinement.py:341",
    ),
    "compact-generative-systems-and-residual-honesty": Exercise(
        "validate_compact_gvr_slice:181",
        "The five supplied records favor generating repeated content and storing "
        "corrections. Identify the literal baseline before quoting the saving.",
        "Test a fresh collection. Include all shared material, exceptions and verification "
        "costs, especially where the separate packet study lost to simpler formats.",
        "The five records exercise a choice of representation. The longer check tests 60 "
        "routes from source to closure. In the invoice example, an extra fallback can consume "
        "the entire saving.",
        companion_id="validate_compact_generation_refinement.py:342",
    ),
    "fast-generation-architectures": Exercise(
        "validate_fast_generation_task_bundle:179",
        "Try the four synthetic tasks. The candidate costs 264 units against 632 for the "
        "baseline. Find why the cheaper 176-unit result is rejected.",
        "These units do not measure seconds. Repeat a timed comparison on the intended "
        "workload and count failed answers in the cost.",
        "The first comparison prices four tasks. The second tests how the record of a result "
        "survives changes along 60 routes. Those routes do not add 60 independent tasks to "
        "the comparison.",
        companion_id="validate_fast_generation_refinement.py:343",
    ),
    "governed-deliberation-and-test-time-scaling": Exercise(
        "validate_deliberation_admission:291",
        "Compare the ten possible decisions to continue or stop. Locate a case where "
        "another attempt could make the answer worse.",
        "Compare the first and last answers under a fixed budget. Have independent "
        "reviewers score both without knowing the order.",
        "The rule determines when another round is permitted. The effect of that round on "
        "answer quality needs a separate score.",
    ),
    "rankfold-neuralfold-and-artifact-compression": Exercise(
        "validate_rankfold_public_safe_probe:210",
        "Check the synthetic archive through packing and recovery. Compare the intact "
        "archive with the deliberately damaged copy.",
        "Measure random access and verification on a realistic collection before relying on "
        "the smaller format during interactive work.",
        "The replay compares a recovered archive with its input. The additional check follows "
        "53 routes through eight stages. Recovery of the bytes leaves the consumer’s use of "
        "the contents open.",
        companion_id="validate_artifact_compression_refinement.py:422",
    ),
    "resource-economics-and-token-budgets": Exercise(
        "validate_costed_route_resource_slice:190",
        "Compare the bounded transformation plus verification with the cheap unchecked "
        "route. Identify the work that the second estimate leaves out.",
        "Collect comparable labor, retry and waiting costs under ordinary load. A synthetic "
        "saving can disappear when reviewers queue.",
        "The first comparison prices the eligible alternatives. The second checks 66 routes "
        "over nine stages, including the handoff of the declared resource limits.",
        companion_id="validate_resource_economics_refinement.py:346",
    ),
    "physical-compute-infrastructure-energy-and-environmental-constraints": Exercise(
        "validate_physical_compute_infrastructure_review.py:463",
        "Compare the declared peak demands of the two schedules. Check how much work has to "
        "happen concurrently to meet the deadline.",
        "Measure power over time and match it to the site’s available capacity. Annual "
        "consumption alone leaves peak demand unknown.",
        "The schedules supply their own power figures. Testing them on a machine requires "
        "calibrated readings under both idle and matched working conditions.",
    ),
    "mathematical-and-search-substrates": Exercise(
        "validate_substrate_adoption_trace:140",
        "Compare the four valid choices and the eight rejected variants. Identify which use "
        "of the proposed representation each decision covers.",
        "Run a matched comparison with the existing method on the requested operation "
        "before proposing broader adoption.",
        "The traces classify proposed changes of method. To test a speed claim, both "
        "implementations have to perform the same operation at the required precision.",
    ),
    "circle-calculus-and-proof-carrying-ai-contracts": Exercise(
        "validate_circle_public_replay:199",
        "Compare the single accepted proof record with four rejected alternatives. Identify "
        "the exact proposition each consumer requires.",
        "Check that a real consumer implements the same operation. A theorem for a "
        "specified encoding can leave the adapter outside its assumptions.",
        "The gate checks whether the stated proof applies to the proposed operation. A "
        "separate implementation could interpret the same input differently.",
    ),
    "coil-attention-cyclic-memory-and-recurrence-contracts": Exercise(
        "validate_cyclic_memory_contracts:165",
        "Calculate the slot and lap separately. Follow the sixteen complete addresses "
        "through storage and retrieval.",
        "Measure stale answers and lookup cost under real cache pressure with a "
        "straightforward full-address implementation alongside.",
        "The examples test how a reused slot can return the wrong generation. The cost of "
        "preserving the lap number still depends on the size and access pattern of the actual "
        "store.",
    ),
    "coilra-multicoil-rope-and-cyclic-mixers": Exercise(
        "validate_circle_cyclic_mixer_receipt_slice:203",
        "Compare the cyclic calculation with its dense counterpart on the supplied input. "
        "The recorded maximum absolute difference is zero.",
        "Measure training, memory and task outcomes for both implementations. Agreement on "
        "that input cannot establish a speed advantage.",
        "The calculation compares two outputs on fixed inputs. Agreement there leaves open "
        "the cost of learning the parameters and the accuracy on unseen examples.",
    ),
    "executable-specifications-and-lean-proof-envelope": Exercise(
        "validate_proof_carrying_claims:115",
        "Find the boundary of the proof in the three valid claims. Identify what prevents "
        "the five rejected cases from inheriting the conclusion.",
        "Test whether the running adapter and its inputs satisfy the assumptions used in "
        "the theorem.",
        "The fixtures test a proof and its stated scope. The second check follows 23 routes "
        "across six stages, including the decision about using a claim.",
        companion_id="validate_proof_carrying_claims_refinement.py:334",
    ),
    "benchmark-ratchets-and-anti-goodhart-evidence": Exercise(
        "validate_benchmark_fixture_bridge:175",
        "Compare the two eligible examples with the five rejected ones. Find the point at "
        "which prior exposure affects the meaning of the score.",
        "A claim about generalization requires a comparison on cases independent of model "
        "selection. Document exclusions before scoring.",
        "These records test whether the evaluation history permits reuse. A fixed benchmark "
        "can become familiar even when its published version never changes.",
    ),
    "white-box-evidence-interpretability-and-activation-governance": Exercise(
        "validate_white_box_evidence_contract.py:467",
        "Trace the six events in the supplied review. Separate the observation from the "
        "decision about how it may be used.",
        "The proposed experiment remains unrun. An independent topic comparison and "
        "measurement of unrelated behavior could change the explanation.",
        "The record check asks which claims a supplied observation can support. The proposed "
        "comparison needs independent measurements that can distinguish the proposed "
        "interpretation from a competing one.",
    ),
    "capability-thresholds-and-deployment-commitments": Exercise(
        None,
        "A fictional study requires a lower confidence bound of at least 80% for a second "
        "trial. The estimate is 84% and the lower bound is 77%. What if the bound were "
        "exactly 80%?",
        "The worked policy leaves open whether the measure predicts the outcome people care "
        "about. An independent validation sample is missing.",
        "The first result misses the rule by three percentage points despite the favorable "
        "estimate. A bound of 80% would meet the inclusive cutoff. The rule alone says "
        "nothing about whether the chosen outcome matters.",
    ),
    "adversarial-evaluation-sandbagging-and-training-time-deception": Exercise(
        None,
        "A model earns credit for more coding tasks on a second evaluation. The presentation "
        "and the scoring process both changed. Give two explanations consistent with the "
        "higher score.",
        "The available comparison cannot establish intent. A stronger interpretation needs "
        "independent evidence that distinguishes the proposed explanations.",
        "Clearer questions might have helped the model solve more problems. A more "
        "permissive scorer might also have credited the same answers. If rescoring identical "
        "answers under both rules reproduces the gain, no change in those answers is needed "
        "to explain it.",
    ),
    "safety-cases-and-structured-assurance": Exercise(
        "validate_safety_case_assurance:294",
        "Inspect the eight possible decisions. Find the report for an earlier model offered "
        "in support of a later one.",
        "Measure the specified behavior for the actual model over the intended observation "
        "period. Reassess when the model changes.",
        "The first check classifies eight cases. The second tests 30 routes through six "
        "stages. Each takes the recorded observations as inputs.",
        companion_id="validate_safety_case_refinement.py:347",
    ),
    "content-authenticity-watermarking-and-synthetic-media-integrity": Exercise(
        "validate_content_authenticity_review.py:458",
        "Follow the original image into the edited version. Find the point after which the "
        "source history no longer establishes how the file was made.",
        "Test unfamiliar edits against an independently documented history and report "
        "ambiguous cases alongside mistakes.",
        "The check follows the recorded history of an edit. A practical trial needs files "
        "with a known history and examples whose history is incomplete.",
    ),
    "governed-operations-incident-command-and-graceful-degradation": Exercise(
        "validate_governed_operations_control_contract.py:412",
        "Locate the work still allowed during degraded service. Find the decision that "
        "requires the history before restart.",
        "A recovery claim needs observation through a real interruption, including "
        "outstanding decisions and the people affected.",
        "The exercise includes an unresolved incident and a separate positive example of "
        "recovery. The proposed service test needs an observed interruption, records of "
        "partial work and evidence about what remained after restart.",
    ),
    "adjudicated-persistence-and-the-adaptive-commit-boundary": Exercise(
        None,
        "Two support agents give a wrong total. One used an old threshold. The other used the "
        "correct threshold with the wrong quantity. Should both agents save a new threshold?",
        "The proposed maintenance study needs independent judgments of later tasks and a way "
        "to measure regressions after the change.",
        "Only the first agent needs a check against a dated source. Give both agents the "
        "current threshold and repeat the calculation. The second error can survive because "
        "the wrong quantity still reaches the comparison. A later task tests whether the "
        "repair lasts.",
    ),
    "policy-optimization-and-learning-from-feedback": Exercise(
        "validate_policy_update_lease_probe:176",
        "Check the recorded decision to accept or withhold a proposed policy update. "
        "Distinguish the score used for selection from the intended outcome.",
        "Evaluate the changed behavior on independent work. Keep the earlier policy "
        "available so regressions can be attributed.",
        "The first check follows a decision about an update. The additional check carries six "
        "samples and five candidates through a seven-stage process. Those counts describe the "
        "example.",
        companion_id="validate_policy_optimization_refinement.py:351",
    ),
    "data-engines-continual-learning-and-unlearning": Exercise(
        "validate_data_engine_full_state_bridge:295",
        "Verify the fifteen local reversals across 24 named parts of the saved state. Look "
        "for an observation of physical erasure before claiming deletion.",
        "The comparison covers restoration. Erasure and remaining influence each require a "
        "separate test with an explicit inventory.",
        "The local reversals answer a question about saved state. The second check covers 82 "
        "routes through eight stages. A restored version can coexist with unresolved "
        "questions about the data.",
        companion_id="validate_data_engine_lifecycle_refinement.py:352",
    ),
    "scientific-discovery-and-experimental-governance": Exercise(
        "validate_scientific_experiment_review.py:465",
        "Follow a proposed experiment through eight stages. Distinguish the selection of a "
        "candidate from an observation confirming the prediction.",
        "An independent experimenter needs the original target list, a prespecified success "
        "rule and access to the material needed to repeat the measurement.",
        "The review uses supplied records. For a working experiment the proposed instrument "
        "needs a known reference and a way to distinguish a measurement error from a failed "
        "prediction.",
    ),
    "artifact-steward-agents-and-living-project-governance": Exercise(
        "validate_artifact_steward_lifecycle_probe:152",
        "Compare the three permitted routes with 23 rejected cases. Distinguish preparing a "
        "work request from carrying it out.",
        "A live trial needs an independent account of effects, a named reviewer and an "
        "observed recovery attempt if work is interrupted.",
        "The fixture supplies the boundaries of the proposed work. Demonstrating that they "
        "held outside the example would require observing the project before and after the "
        "change.",
    ),
    "integrated-reference-architecture": Exercise(
        "validate_integrated_reference_trace_consumer:320",
        "Follow the independent consumer through 18 cases. Four are accepted and fourteen "
        "rejected. Inspect the effect recorded after a missing reply.",
        "The separate July resource replay still expects an earlier chapter. Preserve its "
        "original receipt and bind any successor to a new revision before comparing "
        "results.",
        "The consumer checks the recorded decision. The companion check converts nine "
        "scenarios to the runtime format and back. An unchanged record still needs a separate "
        "account of what happened.",
        companion_id="validate_integrated_runtime_schema_refinement:321",
    ),
    "project-theseus-as-report-first-implementation-reference": Exercise(
        "validate_theseus_report:212",
        "Compare the one valid report with the three rejected examples. Locate the fields a "
        "maintainer would need to repeat the reported work.",
        "First establish access to the exact archive and dependencies. Checking the report "
        "alone leaves repeatability unresolved.",
        "A complete report can describe a run that another person cannot yet reproduce. "
        "Separate the claims that can be checked from the report from those that depend on "
        "the original files.",
    ),
    "prototype-roadmap": Exercise(
        "validate_prototype_phase_gates:228",
        "Compare two valid phase decisions with six rejected ones. Identify the unmet "
        "research obligation even when the infrastructure is ready.",
        "Integration still depends on a result that answers the open research question and "
        "a separate review of the resulting change.",
        "The phase record tests whether a dependency has been supplied. A favorable entry "
        "cannot settle the experiment on which the next phase depends.",
    ),
    "living-book-methodology": Exercise(
        "validate_living_book_change_packets:010",
        "Insert a chapter into the proposed order. Trace the same identifier before and "
        "after the move and inspect the six rejected examples.",
        "Exercise a real revision with its old citations and readers’ bookmarks intact. "
        "Verify where each existing address lands.",
        "The compiler checks the ordering example. A separate insertion rehearsal adds and "
        "removes a disposable chapter and compares the generated pages with their original "
        "contents.",
    ),
    "open-research-agenda-and-bibliography-plan": Exercise(
        "validate_source_evidence_audit:086",
        "Check the 1,536 recorded chapter and source assignments. Choose one disputed "
        "sentence and read the cited passage before changing the text.",
        "Assignment coverage cannot determine whether the source supports that sentence. "
        "Record the competing reading and what would resolve the disagreement.",
        "The check establishes which assignments have a review record. Read the cited passage "
        "with the proposed inference in view, including the population and conditions it "
        "leaves out.",
    ),
}
