import AsiStackProofs.AuthorityEffectRefinement
import AsiStackProofs.ArtifactRealityRefinement
import AsiStackProofs.EvidenceTransitionRefinement

/- Local examples for the adequacy review. These import the existing models.
   No production declaration or proof manifest entry is added. -/
section
open AsiStackProofs.AuthorityEffectRefinement

-- The reference run is reachable and includes a nonempty effect history.
example : (AuthorityRun initialState (successfulAuthorityTrace.take 4)).map
    (fun s => (s.materialEffects, s.observedEffects)) = some (1, 0) := by decide

example : (AuthorityRun initialState successfulAuthorityTrace).map
    (fun s => (s.materialEffects, s.observedEffects, s.rolledBack)) = some (0, 0, true) := by decide

-- A declared observation is checked as a count. Its label cannot prove
-- that an independent party inspected the same object as the writer.
example : AuthorityRun initialState (successfulAuthorityTrace.map
    (fun e => if e.kind = .observe then {e with targetId := 302} else e)) =
    AuthorityRun initialState successfulAuthorityTrace := by decide

example : AuthorityRun initialState (successfulAuthorityTrace.map
    (fun e => if e.kind = .observe then {e with independentObservation := false} else e)) =
    none := by decide
end

section
open AsiStackProofs.EvidenceTransitionRefinement

example : route (completeState .handedOff) .acknowledge completePacket =
    .acceptAcknowledgment := by decide
example : accepted (route (completeState .handedOff) .acknowledge
    {completePacket with supportAssignmentRequested := true}) = false := by decide
end

section
open AsiStackProofs.ArtifactRealityRefinement

example : finalState.stage = .admitted ∧ finalState.receiptCount = 6 ∧
    finalState.realityObservationCount = 1 ∧ finalState.supportAssignmentCount = 0 ∧
    finalState.externalEffectCount = 0 := by decide
example : routeFor replayState missingIndependentCheckEvent = .requestIndependentCrossCheck ∧
    (applyEvent replayState missingIndependentCheckEvent).1 = replayState := by decide
end
