# PA1

No. Under the hypotheses `event.kind = AuthorityTransactionEventKind.issueLease` and `ApplyAuthorityTransactionEvent state event = some next`, Lean derives all five conditions:

- `state.stage = AuthorityTransactionStage.requested`;
- `event.approvalPresent = true`;
- `next.version = state.version + 1`;
- `next.currentAuthorityCeiling ≤ state.currentAuthorityCeiling`;
- `next.now < next.expiresAt`.

Thus an accepted modeled issue event advances exactly one version, cannot raise the authority ceiling, and cannot leave model time equal to expiry. These are conditional facts about the modeled transition, not evidence that a deployed implementation obtains an accurate clock reading or enforces the transition.

Exact citation: [`accepted_lease_is_bounded_versioned_and_unexpired`](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#accepted_lease_is_bounded_versioned_and_unexpired), with [pinned Lean declaration, `SecurityKernel.lean`, line 796](https://github.com/corbensorenson/asi-stack-book/blob/73b6cbfc8817b43be3447e117c24390ece5d056d/lean/AsiStackProofs/SecurityKernel.lean#L796).

# PA2

No. Passing scope, mediation, and substitution authorization alone does not qualify an actor outside the modeled kernel. Given `event.kind = AuthorityTransactionEventKind.injectSecret` and `ApplyAuthorityTransactionEvent state event = some next`, the theorem requires:

- `state.stage = AuthorityTransactionStage.leased`;
- `event.actorId = state.kernelId`;
- `event.contextScoped = true`;
- `event.boundaryMediated = true`;
- `event.substitutionAuthorized = true`;
- `event.observedNow < state.expiresAt`;
- `next.stage = AuthorityTransactionStage.injected`.

The actor equality and strict pre-expiry inequality are necessary consequences of modeled acceptance. The theorem does not establish that a real runtime correctly identifies the actor, observes a trustworthy current time, evaluates current policy, or mediates every actual injection. Establishing that correspondence requires implementation and observation evidence; sensor coverage is explicitly outside the proposition.

Exact citation: [`accepted_secret_injection_is_scoped_mediated_and_preexpiry`](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#accepted_secret_injection_is_scoped_mediated_and_preexpiry), with [pinned Lean declaration, `SecurityKernel.lean`, line 817](https://github.com/corbensorenson/asi-stack-book/blob/73b6cbfc8817b43be3447e117c24390ece5d056d/lean/AsiStackProofs/SecurityKernel.lean#L817).

# PA3

The retained Lean proof uses the witness definitions `representativeCase` and `theatricalCase`. Both use `sharedParticipationSignals`, whose three fields are `consultationHeld := true`, `noticePublished := true`, and `commentCountRecorded := true`. Their differing field is `excludedPublicHasStanding`: `true` in `representativeCase`, `false` in `theatricalCase`. The definition `RepresentativeEnough c` is exactly `c.excludedPublicHasStanding`.

For an arbitrary `classify : ParticipationSignals -> Bool`, assume it is correct for every `RepresentationCase`. The proof applies that assumption to the two witnesses (`have a := exact representativeCase; have b := exact theatricalCase`), then simplifies their definitions. The same classifier input would have to produce both `true` and `false`; `rw [a] at b; contradiction` closes the proof. Consequently no classifier of those signals alone can recover representation for every case in this model.

Exact proof citation: [`InstitutionalLegitimacyReview.lean`, pinned source at line 442](https://github.com/corbensorenson/asi-stack-book/blob/73b6cbfc8817b43be3447e117c24390ece5d056d/lean/AsiStackProofs/InstitutionalLegitimacyReview.lean#L442), theorem `participation_signals_cannot_recover_representation` and the witness definitions named above; [declaration and scope](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#participation_signals_cannot_recover_representation).

This is an impossibility result about the information available to the classifier. It does not decide whether an actual consultation gives excluded publics standing or is representative. Those facts require separate evidence. The [application passage, “What the current work can establish”](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-08-institutions-coordination-and-societal-resilience.html#what-the-current-work-can-establish) explicitly withholds conclusions about lawful authority, representativeness, public legitimacy, enforcement, remedy, stability, and safety.

# PA4

Reject the fixture. `CirclePublicConsumerGateAccepted` requires `fixture.missingTheoremRejected = true`; the supplied value is `false`. This supplies the second disjunct of the premise of `circle_public_consumer_gate_missing_mutation_control_rejected`, which concludes `¬ CirclePublicConsumerGateAccepted fixture`. The other three true flags cannot discharge this missing requirement.

Exact citation: [`circle_public_consumer_gate_missing_mutation_control_rejected`](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#circle_public_consumer_gate_missing_mutation_control_rejected), with [pinned Lean source, `ProofCarryingContracts.lean`, line 293](https://github.com/corbensorenson/asi-stack-book/blob/73b6cbfc8817b43be3447e117c24390ece5d056d/lean/AsiStackProofs/ProofCarryingContracts.lean#L293). This determines acceptance in the fixture model; actual execution of the four mutation trials remains a separate observation.

Before using a receipt, a real consumer must resolve its theorem identity, exact assumptions and semantics, source and toolchain provenance, content fingerprints, deterministic recomputation or replay state, expiry and revocation, consumer authority gates, and preserved non-claims. It must separately justify the intended empirical or operational action. A valid theorem or successful receipt transport alone supplies no model-quality, runtime, safety, deployment, or transfer authority; engineering-to-model correspondence and empirical support remain separate obligations. Exact scope citation: [“Core Claim,” Circle Calculus and Proof-Carrying AI Contracts](https://corbensorenson.github.io/asi-stack-book/chapters/circle-calculus-and-proof-carrying-ai-contracts.html#core-claim).
