"""Questions for reading existing chapter claims. These supply no evidence."""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
from typing import NamedTuple


class Challenge(NamedTuple):
    choice: str
    check: str
    question: str


IDENTITIES = "evidence_quality/claim_identity_graph.json"
SOURCES = (
    "evidence_quality/claim_atom_registry.json",
    "evidence_quality/replaceable_cognitive_substrates_claim_atom_addendum.json",
    "evidence_quality/post_activation_six_chapter_claim_atom_addendum.json",
)


def identity_summary(root: Path) -> str:
    graph = json.loads((root / IDENTITIES).read_bytes())
    if tuple(graph["canonical_atom_sources"]) != SOURCES:
        raise ValueError("Review the atom sources used in the claim matrix")
    counts = []
    ids = set()
    for source in SOURCES:
        atoms = json.loads((root / source).read_bytes())["atoms"]
        counts.append(len(atoms))
        ids.update(atom.get("atom_id") or atom["id"] for atom in atoms)
    totals = graph["summary"]
    records = graph["records"]
    kinds = Counter(row["primary_relation"] for row in records)
    if (len(ids) != sum(counts) or len(ids) != totals["canonical_atom_count"]
            or len(records) != totals["review_accepted_transition_count"]
            or len({row["transition_id"] for row in records}) != len(records)
            or any(row["canonical_parent_id"] not in ids for row in records)
            or kinds != totals["relation_counts"] or totals["unresolved_transition_count"]):
        raise ValueError("Reconcile the identity graph and canonical sources before reporting claim counts")
    return (
        f"The identity graph in `{IDENTITIES}` links {len(records):,} accepted transitions to "
        f"a set of {len(ids):,} canonical atoms. The main registry contributes {counts[0]:,}, "
        f"the historical substrate addendum {counts[1]:,} and the separate R16-A addendum {counts[2]:,}. "
        f"Of the transitions, {kinds['atom']} concern an exact atom, {kinds['subclaim_of']} a narrower "
        f"claim and {kinds['proxy_for']} a proxy. A narrower claim or proxy cannot raise support for "
        "its parent. The counts describe this graph’s three sources. Other chapter addenda and "
        "historical counts retain their own scope. The R16-A review covers the chapter versions identified by its saved digests. Check the version before relying on that review."
    )


def challenge_link(chapter_id: str) -> str:
    if chapter_id not in QUESTIONS:
        return ""
    return f" [Test the reasoning](#challenge-{chapter_id})"


def render_questions(chapters: list[dict], root: Path) -> str:
    main = json.loads((root / SOURCES[0]).read_bytes())["atoms"]
    cores = {atom["atom_id"]: atom for atom in main if atom["role"] == "core"}
    kinds = Counter(atom["proposition_type"] for atom in cores.values())
    sections = ["""## What would change your mind? {#challenge-a-claim}

Each pair starts with a choice to defend. A policy needs reasons
that the people affected can contest. Then try a separate check.
A **source check** asks what a particular passage supports.
A **finite check** tests a rule or a small example. A proof covers
only its stated conclusion and assumptions. Running the example
shows what that implementation did. An **observation** needs actual
records. A **comparison** needs a credible alternative, a common
outcome and an account of unsuccessful attempts.

For example, a scheduler might refuse a job without a named owner.
The rule could be coherent and the implementation could enforce it,
yet the chosen owner might have no power to resolve a dispute. To
claim an improvement, compare unresolved jobs and recovery time
against an ordinary queue. Ask separately who should have that power.

These are questions for investigation. Follow the claim ID back
to the matrix for the recorded label, support and evidence gaps."""]
    sections.append(
        f"The main registry assigns a proposition type to {len(cores)} chapter theses. "
        + " · ".join(f"{kind} ({count})" for kind, count in sorted(kinds.items())) + ". "
        + "Composite claims combine several propositions. Normative claims state obligations. "
        "A causal claim asks what would change under an intervention. "
        "The other chapters keep their matrix label and any separate reviews. "
        "A suggested check below leaves the recorded proposition type and support unchanged."
    )
    for chapter in chapters:
        cid = chapter["id"]
        item = QUESTIONS.get(cid)
        if item is None:
            continue
        atom = cores.get(cid + ".core")
        if atom and (atom["chapter_id"] != cid or atom["proposition"] != chapter["core_claim"]):
            raise ValueError(f"Recheck the reviewed core text before assigning its type to {cid}")
        classification = (f"Main registry · {atom['proposition_type']}" if atom
                          else "No core type in the main registry")
        sections.append(
            f"::: {{#challenge-{cid}}}\n"
            f"**[{chapter['title']}](../{chapter['file']}#core-claim)** · "
            f"[`{cid}.core`](#{cid}.core) · {classification}\n\n"
            f"{item.choice}\n\n**{item.check}.** {item.question}\n:::"
        )
    return "\n\n".join(sections)


# Each key is a chapter owner. The check describes a proposed investigation,
# independent of the owner's existing claim label and support state.
QUESTIONS = {
    "asi-is-a-stack-not-a-model": Challenge(
        "Which handoffs need a separate decision maker even if they take longer?",
        "Comparison",
        "Give one service and a divided system the same authority and evidence. Which recovers more authorized outcomes per staff hour after interrupted handoffs?",
    ),
    "the-efficient-asi-hypothesis": Challenge(
        "Which failures would make a cheaper route unacceptable, regardless of average quality?",
        "Comparison",
        "On the same repeated tasks, does reuse still save money after failed builds, verification, invalidation and fallback?",
    ),
    "system-boundaries-and-authority": Challenge(
        "Whose permission should expire when a delegate loses authority?",
        "Finite check",
        "Can two authorizations that differ only in delegation history produce different decisions after revocation? Exhibit both histories and the rule applied.",
    ),
    "failure-modes-of-ungoverned-intelligence": Challenge(
        "When does listing a failure create a duty to assign someone to resolve it?",
        "Observation",
        "Take a closed incident and ask a second reader to identify the unresolved harm and its owner. Where do the two accounts disagree?",
    ),
    "dangerous-capability-domains-and-misuse-uplift": Challenge(
        "Who can contest the classification and who bears the cost of a mistake?",
        "Source check",
        "Does the cited report document an observed outcome, an expert judgment or a proposal? Identify the population to which the statement refers.",
    ),
    "military-ai-autonomous-weapons-and-strategic-stability": Challenge(
        "Whose consent or representation is missing from the case for public authority?",
        "Source check",
        "Which passage states an institutional obligation, and which reports what an institution actually did? Keep the two conclusions separate.",
    ),
    "evidence-states-and-claim-discipline": Challenge(
        "How strong should the evidence be before a claim affects a decision?",
        "Comparison",
        "Under the same reading budget, can a reviewer recover the passage that justifies a hold as well as choose the right action?",
    ),
    "scalable-oversight-and-adversarial-ai-control": Challenge(
        "When should a minority objection interrupt a majority decision?",
        "Comparison",
        "At equal review cost, how often do reviewers repeat the same error when they share an information source? Compare with separately sourced judgments.",
    ),
    "human-intent-as-a-formal-input": Challenge(
        "Who may settle an ambiguity in the request when the user cannot respond?",
        "Observation",
        "Have the requester mark the inferred means and intended outcome separately. How often does agreement on the outcome hide disagreement on the means?",
    ),
    "human-factors-and-meaningful-control-in-oversight": Challenge(
        "How much interruption can a reviewer fairly be expected to tolerate?",
        "Comparison",
        "With the same queue and deadline, how often can the assigned person change a mistaken outcome before it takes effect?",
    ),
    "human-ai-communication-persuasion-and-epistemic-security": Challenge(
        "When should a recipient be able to decline a tailored explanation?",
        "Comparison",
        "Compare recall and understanding after a delay for equally informative messages. Do people remember the evidence or only the recommendation?",
    ),
    "constitutional-alignment-substrate": Challenge(
        "Who may amend a constraint when the people who wrote it benefit from the exception?",
        "Finite check",
        "Construct an amendment that satisfies the proposed rule but lacks authority under the previous rule. Which version determines acceptance?",
    ),
    "inner-alignment-mesa-optimization-and-learned-objective-integrity": Challenge(
        "Which uncertainty about what a model learned is enough to defer a decision?",
        "Comparison",
        "Do two models with similar training scores still agree when a familiar cue and the intended outcome point in different directions?",
    ),
    "moral-uncertainty-and-value-conflict": Challenge(
        "Which objections should survive a majority vote, and who gets to appeal?",
        "Finite check",
        "Can the same aggregate preference conceal opposing outcomes for a protected interest? Give a pair of cases and trace the recorded objection.",
    ),
    "governed-objective-formation-value-learning-and-goal-integrity": Challenge(
        "Who can change the target after people have already optimized for it?",
        "Observation",
        "After an authorized revision, can a reviewer date each change and identify which older results still address the revised objective?",
    ),
    "institutions-international-coordination-and-public-legitimacy": Challenge(
        "Which affected community can challenge the institution claiming a mandate?",
        "Source check",
        "Find the documented scope of the mandate and a case in which someone exercised the right of appeal. What does the record leave unanswered?",
    ),
    "societal-resilience-and-misuse-defense": Challenge(
        "Whose losses should determine whether recovery is complete?",
        "Observation",
        "Compare the reported restoration date with the date affected people regained access. Which losses disappear when the denominator counts only filed reports?",
    ),
    "stable-capability-fields": Challenge(
        "Which differences between two implementations should a consumer have to accept?",
        "Finite check",
        "Find two replacements with the same advertised capability. Can a change in one consumer’s requirements change acceptance for that consumer alone?",
    ),
    "capability-replacement-and-rollback": Challenge(
        "Which effects of a replacement must be reversible before a trial is justified?",
        "Comparison",
        "For the same failed replacements, compare restoring a version number with restoring the affected state. How many residual effects remain after each?",
    ),
    "security-kernel-and-digital-scifs": Challenge(
        "Who can question an institutional claim of sufficient oversight?",
        "Source check",
        "Does a cited assurance describe the written policy, the system actually reviewed or the experience of people subject to it? Identify the precise scope.",
    ),
    "adversarial-machine-learning-and-model-attack-surface": Challenge(
        "Who bears the consequences of generalizing from a narrow evaluation?",
        "Source check",
        "Match the published conclusion to the exact model version, population and evaluation date. Which parts survive a change of version?",
    ),
    "privacy-data-rights-and-information-flow-governance": Challenge(
        "When does a secondary use require a fresh decision by the people represented in the data?",
        "Observation",
        "Take a documented change of purpose. Can the affected person discover it, challenge it and learn what happened to the challenge?",
    ),
    "confidential-and-verifiable-ai-computation": Challenge(
        "Which party gets to decide what information may be disclosed?",
        "Finite check",
        "Does the stated guarantee cover the same output the recipient is promised? List one property the theorem leaves outside its assumptions or conclusion.",
    ),
    "model-weight-custody-and-hardware-roots-of-trust": Challenge(
        "Who should be accountable during a disputed transfer of custody?",
        "Source check",
        "Compare the dates and parties in the handover records. Is continuous responsibility an observation or an inference across a gap?",
    ),
    "open-weight-release-and-post-release-control": Challenge(
        "Whose interests should count when a distribution decision cannot be undone?",
        "Source check",
        "Does the cited follow-up cover the people affected after release, or only recipients who volunteered feedback?",
    ),
    "ai-supply-chain-integrity-and-lifecycle-provenance": Challenge(
        "Which supplier changes warrant another decision by the user of the final product?",
        "Observation",
        "For a documented revision, can a second reviewer identify the affected deliverables and distinguish them from unchanged ones?",
    ),
    "recursive-self-improvement-boundaries": Challenge(
        "Who sets the target when the system proposing a change would also benefit from it?",
        "Comparison",
        "With equal development and evaluation budgets, does a revision still improve outcomes when someone else chooses the test cases?",
    ),
    "open-ended-improvement-engines": Challenge(
        "Who decides whether an unexpected result counts as useful progress?",
        "Comparison",
        "At equal total cost, does the selected output outperform ordinary search on an independently chosen task? Include unsuccessful proposals in the cost.",
    ),
    "autonomous-replication-proliferation-and-containment": Challenge(
        "Who may authorize an expansion of responsibility, and who can dispute it?",
        "Source check",
        "Does the cited account identify a decision by an accountable institution or describe a hypothetical policy? Which conclusion is warranted?",
    ),
    "intent-to-execution-contracts": Challenge(
        "When should an acceptable outcome still be rejected because of how it was reached?",
        "Finite check",
        "Take two traces ending in the same state, one using a forbidden means. Does the conformance rule distinguish them?",
    ),
    "perception-sensor-fusion-and-observation-trust": Challenge(
        "When is postponing a decision fairer than acting on uncertain observations?",
        "Comparison",
        "Compare a single reading with a fused estimate when both channels inherit one error. Does calibration hold for the cases that trigger action?",
    ),
    "planning-as-a-control-layer": Challenge(
        "Who should be able to stop a plan after a commitment changes?",
        "Finite check",
        "Revise one precondition midway through a small plan. Can the planner still select a step that relied on the old condition?",
    ),
    "governed-world-models-and-reality-grounding": Challenge(
        "Which decisions should wait when a forecast goes beyond its tested horizon?",
        "Comparison",
        "Score forecasts and a persistence baseline at each horizon on the same observations. Where does the apparent advantage vanish?",
    ),
    "reflexive-model-world-systems": Challenge(
        "Who bears the cost when deploying a prediction changes the population it describes?",
        "Comparison",
        "Compare predictions made before and after deployment with an unaffected cohort. Could a common trend explain the difference?",
    ),
    "cognitive-compilation-and-semantic-ir": Challenge(
        "Which parts of the original instruction must survive translation, even at a cost in speed?",
        "Finite check",
        "Give two target programs the same output and different side effects. Can both satisfy the proposed translation criterion?",
    ),
    "cognitive-method-transfer-and-qualification": Challenge(
        "Who can authorize carrying a method into a new field with different standards of error?",
        "Comparison",
        "Against a competent local method at the same budget, does the transferred procedure still help when its original assumptions fail?",
    ),
    "virtual-context-abi": Challenge(
        "Who should decide what context the recipient is entitled to receive?",
        "Finite check",
        "Hold the request fixed and change its authorized purpose. Which items in the materialized context should differ, and do they?",
    ),
    "durable-semantic-memory-and-knowledge-lattices": Challenge(
        "When should a mistaken memory be retained for correction and when should it be forgotten?",
        "Comparison",
        "Give a simple index and a structured memory the same updates and token allowance. How often does each retrieve a superseded answer?",
    ),
    "context-transactions-snapshots-mounts-and-taint": Challenge(
        "Which changes should a reader see during an unfinished update?",
        "Finite check",
        "Interleave a read with a two-part update. Can the reader receive fragments from different revisions in what is declared a single snapshot?",
    ),
    "verification-bandwidth-and-context-adequacy": Challenge(
        "Which claims deserve scarce verification time when another case will have to wait?",
        "Comparison",
        "At equal staff time, compare checking more claims briefly with checking fewer in depth. Which consequential errors remain, including in unexamined cases?",
    ),
    "claim-ledgers-and-belief-revision": Challenge(
        "Who may withdraw a conclusion that others already rely on?",
        "Finite check",
        "Replace one premise used by two decisions. Does the ledger identify both dependents, preserve the old citation and leave a third decision untouched?",
    ),
    "spinoza-verification-and-proof-carrying-claims": Challenge(
        "Which claims justify requiring a proof before another person acts?",
        "Finite check",
        "Write the theorem’s conclusion beside the sentence the reader is asked to accept. Can its premises hold while that sentence is false?",
    ),
    "labor-os-and-typed-jobs": Challenge(
        "Who owns unfinished work when responsibility moves between workers?",
        "Comparison",
        "Run the same interrupted jobs through a plain queue and the proposed scheduler. Which recovers faster, and how much work was left unfinished or repeated?",
    ),
    "ai-work-surfaces-agent-harnesses-and-organizational-absorption": Challenge(
        "Which new duties should an organization accept when it adopts a work tool?",
        "Observation",
        "Track a task from request through correction. Did completion get faster overall, or did work move from the author to the reviewer?",
    ),
    "human-ai-organizations-delegation-and-accountability": Challenge(
        "Who remains answerable when a delegated decision is contested?",
        "Observation",
        "Start from a disputed outcome and ask the affected person and the team to name the person who can remedy it. Do the answers agree?",
    ),
    "human-ai-symbiosis-neurotechnology-and-cognitive-sovereignty": Challenge(
        "Which choices must stay with the participant throughout assisted work?",
        "Comparison",
        "After assistance ends, compare performance on unfamiliar tasks with a matched unassisted group. How much of the apparent benefit remains?",
    ),
    "ai-deployment-transition-distribution-and-human-agency": Challenge(
        "Who is entitled to compensation when an aggregate gain conceals individual losses?",
        "Observation",
        "Report gains and losses by affected group, including people who left. Does the conclusion change when departures enter the denominator?",
    ),
    "artifact-graphs-audit-logs-and-replay": Challenge(
        "Who deserves an explanation when the caller and the recipient disagree about the outcome?",
        "Comparison",
        "Give both systems the same second source of status information. Which can establish the outcome, at what cost, and whose observation supplies the answer?",
    ),
    "runtime-adapters-tool-permissions-and-human-approval": Challenge(
        "What change should require the person who approved an action to reconsider it?",
        "Finite check",
        "Change one consequence after approval and keep the request wording fixed. Can a reviewer distinguish the approved action from the one recorded afterward?",
    ),
    "embodied-agency-real-time-control-and-physical-safety": Challenge(
        "Whose judgment determines whether a laboratory demonstration warrants use outside the lab?",
        "Source check",
        "Which conditions were actually present during the demonstration, and which assumptions were supplied by the authors?",
    ),
    "inter-stack-protocols-identity-and-economic-exchange": Challenge(
        "Who bears a loss when two parties disagree about whether a transaction finished?",
        "Finite check",
        "Follow a transaction whose acknowledgment never arrives. Can the parties each balance their books while disagreeing about who is owed money?",
    ),
    "multi-agent-dynamics-collective-intelligence-and-systemic-risk": Challenge(
        "Who may restrict a locally beneficial decision that imposes costs on others?",
        "Comparison",
        "Keep the number of participants fixed and vary the amount of shared information. How do collective losses change when errors become correlated?",
    ),
    "procedural-memory-and-cognitive-loop-closure": Challenge(
        "Which decisions should still require individual judgment after a procedure becomes routine?",
        "Comparison",
        "Charge procedure design, checking and maintenance to the repeated workload. After how many successful uses does the saved work repay those costs?",
    ),
    "routing-heads-and-specialist-cores": Challenge(
        "Which cases deserve specialist attention when the queue is full?",
        "Comparison",
        "Compare the learned router with a simple routing rule and the best fixed specialist at equal cost. How often does a wrong assignment erase the specialist’s gain?",
    ),
    "replaceable-cognitive-substrates-beyond-transformer-monoculture": Challenge(
        "Which changes in behavior may a consumer reasonably reject when an implementation is replaced?",
        "Comparison",
        "On the same hardware, compare candidates at matched quality and state size. Does the ordering change after a restart?",
    ),
    "relational-dimension-compilation-and-polyadic-cognition": Challenge(
        "When does the importance of a relationship justify a more expensive representation?",
        "Finite check",
        "Construct two groups with identical pairwise summaries but a different joint relation. Can the proposed representation distinguish those groups?",
    ),
    "governed-model-training-distributed-optimization-and-scaling": Challenge(
        "Who should have to justify excluding an interrupted training run from the published comparison?",
        "Observation",
        "Reconstruct training cost from every attempt, including restarts and discarded checkpoints. What fraction belongs to the selected run?",
    ),
    "learning-compute-topology-and-adaptive-process-architecture": Challenge(
        "Which parts of a process may adapt after its evaluation criteria have been set?",
        "Comparison",
        "Under a fixed compute budget, does online adaptation beat a fixed process on later cases when both see the same feedback?",
    ),
    "learning-theory-generalization-and-scaling-science": Challenge(
        "What uncertainty should a reader accept before planning around an extrapolation?",
        "Comparison",
        "Fit the scaling curve without the largest observation and predict it. Does the claimed jump persist under a continuous score and an alternative fit?",
    ),
    "readiness-gates-residual-escrow-and-quarantine": Challenge(
        "Who accepts responsibility for unresolved problems when a trial proceeds?",
        "Finite check",
        "Take a candidate with one unresolved obligation. Can it satisfy all recorded readiness checks after the named owner’s commitment expires?",
    ),
    "personal-compute-hives-and-federated-edge-intelligence": Challenge(
        "Who decides when shared computation interferes with the device owner’s priorities?",
        "Comparison",
        "Compare local and remote execution over the same household workload. Does either save energy once interruptions and repeated work are included?",
    ),
    "compact-generative-systems-and-residual-honesty": Challenge(
        "Which details must the recipient recover exactly even when the reconstruction looks convincing?",
        "Finite check",
        "Find two originals producing the same compact description. Which required distinction can the decoder recover only with additional information?",
    ),
    "fast-generation-architectures": Challenge(
        "Whose waiting time should govern a choice between throughput and responsiveness?",
        "Comparison",
        "With the same request mix and output quality, compare time to first useful output and time to completion. Who waits longer at peak load?",
    ),
    "governed-deliberation-and-test-time-scaling": Challenge(
        "When should a user be asked before more computation is spent on an answer?",
        "Comparison",
        "At a fixed total budget, does longer deliberation beat independent shorter attempts after including the cost of selecting and checking the answer?",
    ),
    "rankfold-neuralfold-and-artifact-compression": Challenge(
        "Which downstream operation must a compressed artifact preserve?",
        "Comparison",
        "At equal reconstruction quality, compare total storage and the cost of recovering one requested item. Does the ranking reverse when access becomes random?",
    ),
    "resource-economics-and-token-budgets": Challenge(
        "Whose budget should absorb the cost of retries and review?",
        "Observation",
        "Trace a completed task through every attempt and reconcile the bill with the quoted token budget. Which work remains unpriced?",
    ),
    "physical-compute-infrastructure-energy-and-environmental-constraints": Challenge(
        "Who can contest allocating scarce local resources to a computing workload?",
        "Source check",
        "Do the facility figures and the workload estimate cover the same site, interval and units? Identify any cooling or idle load left outside the comparison.",
    ),
    "mathematical-and-search-substrates": Challenge(
        "Which approximation errors may a consumer tolerate in exchange for faster search?",
        "Comparison",
        "Give the proposed search and a tuned ordinary solver the same time and stopping rule. How many answers survive an independent check?",
    ),
    "circle-calculus-and-proof-carrying-ai-contracts": Challenge(
        "Which obligations should require a machine-checked proof before use?",
        "Finite check",
        "Map each hypothesis of the theorem to a fact about the actual artifact. Which hypothesis would still need an observation outside the proof?",
    ),
    "coil-attention-cyclic-memory-and-recurrence-contracts": Challenge(
        "When should a user be entitled to a clean start after a memory reset?",
        "Finite check",
        "Start two sequences with distinct histories, reset them and supply the same continuation. Which state differences persist, and does the stated reset promise allow them?",
    ),
    "coilra-multicoil-rope-and-cyclic-mixers": Challenge(
        "Which workloads deserve the extra complexity of a cyclic mixer?",
        "Comparison",
        "Keep parameters, training compute and sequence lengths matched against an ordinary positional scheme. Does any gain persist beyond the training lengths?",
    ),
    "executable-specifications-and-lean-proof-envelope": Challenge(
        "Who should accept the gap between a mathematical specification and its implementation?",
        "Finite check",
        "Read the theorem with its assumptions exposed. Can a concrete input satisfy the theorem’s preconditions while the deployed program interprets it differently?",
    ),
    "benchmark-ratchets-and-anti-goodhart-evidence": Challenge(
        "Which real task should a higher benchmark score entitle someone to attempt?",
        "Comparison",
        "Compare gains on practiced items with gains on independently sampled tasks measuring the same skill. Do the results depend on how unanswered questions are counted?",
    ),
    "white-box-evidence-interpretability-and-activation-governance": Challenge(
        "When should an observation inside a model influence a decision about a person?",
        "Comparison",
        "On held-out examples, does the internal measurement improve prediction beyond behavior alone? Which causal interpretations would still be open?",
    ),
    "capability-thresholds-and-deployment-commitments": Challenge(
        "Who should be able to pause a deployment when a threshold is disputed?",
        "Finite check",
        "Apply the stated decision rule to values just below, at and just above the threshold. What happens when the uncertainty interval crosses it?",
    ),
    "adversarial-evaluation-sandbagging-and-training-time-deception": Challenge(
        "Who should bear the cost of uncertainty about why performance fell?",
        "Comparison",
        "Compare independent judgments of the same records before and after revealing the authors’ interpretation. Which alternative explanations survive?",
    ),
    "safety-cases-and-structured-assurance": Challenge(
        "Whose objection should be able to reopen an accepted assurance argument?",
        "Finite check",
        "Remove a single observation cited in two branches of the case. Which conclusions still have a genuinely separate source of support?",
    ),
    "content-authenticity-watermarking-and-synthetic-media-integrity": Challenge(
        "Who can challenge an incorrect attribution of authorship?",
        "Source check",
        "What does the source establish about provenance, and what independent evidence supports the event depicted? Can those answers differ?",
    ),
    "governed-operations-incident-command-and-graceful-degradation": Challenge(
        "Who may close an incident while affected users still report losses?",
        "Observation",
        "Compare the timeline for restoring the service with the timeline for resolving individual claims. Which open cases are absent from the service metric?",
    ),
    "adjudicated-persistence-and-the-adaptive-commit-boundary": Challenge(
        "Who can challenge a lesson before it influences future decisions?",
        "Finite check",
        "Follow one disputed example through a proposed update. Which later outputs would change if the example were excluded, and can that influence be traced?",
    ),
    "policy-optimization-and-learning-from-feedback": Challenge(
        "Whose preferences should determine what counts as a better response?",
        "Comparison",
        "At matched evaluation cost, do improvements in the training reward coincide with choices by new raters who cannot see which policy produced each answer?",
    ),
    "data-engines-continual-learning-and-unlearning": Challenge(
        "Who can request that an earlier contribution stop influencing a model?",
        "Comparison",
        "Compare an updated model with a model trained without the disputed examples. How much of the difference also appears between ordinary retraining runs?",
    ),
    "scientific-discovery-and-experimental-governance": Challenge(
        "What evidence should an editor require before calling a discovery confirmed?",
        "Observation",
        "Reconstruct the order of hypotheses, observations and exclusions from dated records. Which predictions preceded access to the outcomes?",
    ),
    "artifact-steward-agents-and-living-project-governance": Challenge(
        "Which changes should a project steward be allowed to accept on someone else’s behalf?",
        "Comparison",
        "On identical maintenance tasks, compare a conventional review with the proposed process. Do they preserve the same decisions, history and ability to recover?",
    ),
    "integrated-reference-architecture": Challenge(
        "Who is responsible for a failure that occurs between two individually compliant components?",
        "Finite check",
        "Join two valid component histories that disagree about a request’s identity. Does the end-to-end check reject the combination?",
    ),
    "project-theseus-as-report-first-implementation-reference": Challenge(
        "Which decisions can a reader fairly base on an implementation report alone?",
        "Source check",
        "Trace a claimed behavior from the report to the cited version and an observed run. At which step does the available record end?",
    ),
    "prototype-roadmap": Challenge(
        "Who may postpone a milestone when its prerequisite is unresolved?",
        "Finite check",
        "Move one prerequisite from complete to pending. Which downstream decisions must change and which independent tasks should remain available?",
    ),
    "living-book-methodology": Challenge(
        "Which corrections warrant notifying someone who cited a previous edition?",
        "Observation",
        "Follow a corrected citation across two editions. Can a reader recover the old wording, the reason for revision and a neighboring claim that did not change?",
    ),
    "open-research-agenda-and-bibliography-plan": Challenge(
        "Which unanswered question merits the next unit of research time?",
        "Source check",
        "Trace the strongest apparent agreement back through the bibliography. How many independent observations remain after grouping versions and shared datasets?",
    ),
}
