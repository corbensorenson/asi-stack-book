# PA1

No. Under the hypotheses `event.kind = AuthorityTransactionEventKind.issueLease` and `ApplyAuthorityTransactionEvent state event = some next`, `accepted_lease_is_bounded_versioned_and_unexpired` derives all five conditions:

- `state.stage = AuthorityTransactionStage.requested`;
- `event.approvalPresent = true`;
- `next.version = state.version + 1` (exactly one increment, so no skipped version);
- `next.currentAuthorityCeiling ≤ state.currentAuthorityCeiling`;
- `next.now < next.expiresAt` (strictly before expiry, so equality is excluded).

Determining citation: [compact declaration and scope](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#accepted_lease_is_bounded_versioned_and_unexpired), with the [pinned Lean declaration, `SecurityKernel.lean` L796](https://github.com/corbensorenson/asi-stack-book/blob/73b6cbfc8817b43be3447e117c24390ece5d056d/lean/AsiStackProofs/SecurityKernel.lean#L796). This is a conditional result about the modeled transaction and its model time; it does not establish that an actual runtime correctly observes time, approval, or authority.

# PA2

No. Passing scope, mediation, and substitution authorization alone does not suffice for an accepted modeled injection. Given `event.kind = AuthorityTransactionEventKind.injectSecret` and `ApplyAuthorityTransactionEvent state event = some next`, the theorem derives:

- `state.stage = AuthorityTransactionStage.leased`;
- `event.actorId = state.kernelId`;
- `event.contextScoped = true`, `event.boundaryMediated = true`, and `event.substitutionAuthorized = true`;
- `event.observedNow < state.expiresAt`;
- `next.stage = AuthorityTransactionStage.injected`.

Determining citation: [compact declaration and scope](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#accepted_secret_injection_is_scoped_mediated_and_preexpiry), with the [pinned Lean declaration, `SecurityKernel.lean` L817](https://github.com/corbensorenson/asi-stack-book/blob/73b6cbfc8817b43be3447e117c24390ece5d056d/lean/AsiStackProofs/SecurityKernel.lean#L817). The actor equality excludes a different modeled actor ID. The proposition establishes requirements on accepted model events; it does not establish authentic runtime actor identification, accurate clock observation, or correct observation/enforcement of real policy checks. Sensor coverage is explicitly outside its scope. Those implementation-to-model connections remain unresolved by this theorem.

# PA3

The retained source defines the witnesses `representativeCase` and `theatricalCase` in namespace `AsiStackProofs.InstitutionalLegitimacyReview`. Both use `sharedParticipationSignals`, whose fields are:

| Signal field | Value in both witnesses |
| --- | --- |
| `consultationHeld` | `true` |
| `noticePublished` | `true` |
| `commentCountRecorded` | `true` |

The differing field is `excludedPublicHasStanding`: `true` in `representativeCase`, `false` in `theatricalCase`. `RepresentativeEnough c` is defined as `c.excludedPublicHasStanding`.

The proof of `participation_signals_cannot_recover_representation` assumes a universally correct `classify : ParticipationSignals -> Bool`, specializes that assumption to the two witnesses (`have a := exact representativeCase; have b := exact theatricalCase`), and simplifies their definitions. Because their signal inputs are identical, the same classifier output would have to equal both `true` and `false`. Thus no classifier restricted to these signals can recover `RepresentativeEnough` for every modeled case.

Determining source: [retained Lean source, `InstitutionalLegitimacyReview.lean`, theorem at L442](https://github.com/corbensorenson/asi-stack-book/blob/73b6cbfc8817b43be3447e117c24390ece5d056d/lean/AsiStackProofs/InstitutionalLegitimacyReview.lean#L442), specifically the named definitions `sharedParticipationSignals`, `representativeCase`, `theatricalCase`, and `RepresentativeEnough`, and the theorem proof. The [compact export and application scope](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#participation_signals_cannot_recover_representation) limits the result to a classifier seeing only participation signals in the finite model. It does not decide whether an actual consultation was representative or whether an excluded public had standing; that requires evidence about the actual consultation beyond these three signals. It also does not establish lawful authority, public legitimacy, or safety.

# PA4

The fixture is rejected. The determining premise is the second disjunct, `fixture.missingTheoremRejected = false`, in `circle_public_consumer_gate_missing_mutation_control_rejected`. Any one false flag among digest-mismatch rejection, missing-theorem rejection, stale-contract rejection, and unsupported-transfer rejection implies `¬ CirclePublicConsumerGateAccepted fixture`; the other three true flags do not overcome the false one.

Determining citation: [compact declaration and operational rule](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/proof-declarations.html#circle_public_consumer_gate_missing_mutation_control_rejected), with the [pinned Lean theorem, `ProofCarryingContracts.lean` L293](https://github.com/corbensorenson/asi-stack-book/blob/73b6cbfc8817b43be3447e117c24390ece5d056d/lean/AsiStackProofs/ProofCarryingContracts.lean#L293).

A real consumer must resolve the receipt's theorem identity, assumptions, source and toolchain, fingerprints, replay state, expiry, and non-claims before using it. It must separately justify every empirical or operational decision drawn from the formal fact; see the cited [operational rule, “Core claim”](https://corbensorenson.github.io/asi-stack-book/chapters/circle-calculus-and-proof-carrying-ai-contracts.html#core-claim). The Lean implication reasons over fixture flags. Whether the four mutation trials actually executed and whether the real consumer enforces their rejection behavior are separate observations, not established by the fixture theorem.
