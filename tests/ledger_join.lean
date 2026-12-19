import AsiStackProofs.IntegratedReferenceTrace

/- Regression examples for the ledger handoff. Keep these separate from the
   published theorem inventory. The two consumers must pass the same state. -/
open AsiStackProofs.IntegratedReferenceTrace

namespace LedgerJoin

def Accounted (s : ConcurrentEffectState) : Prop :=
  ∀ key, (key ∈ s.observed → key ∈ s.attempted) ∧
    (EffectClosed s key → key ∈ s.observed) ∧
    (key ∈ s.acknowledged → key ∉ s.compensated ∧ key ∉ s.residualized) ∧
    (key ∈ s.compensated → key ∉ s.residualized)

private theorem keepStep {s next : ConcurrentEffectState} {e : ConcurrentEffectEvent}
    (prior : Accounted s) (step : ConcurrentEffectStep s e = some next) :
    Accounted next := by
  have valid := accepted_concurrent_step_is_valid step
  rw [accepted_concurrent_step_applies_event step]
  intro key
  specialize prior key
  cases h : e.kind <;>
    simp [ConcurrentEffectEventValid, h, TerminalFresh, FreshFor] at valid <;>
    simp [ApplyConcurrentEffectEvent, h, EffectClosed] at prior ⊢ <;>
    grind

private theorem keepRun {s last : ConcurrentEffectState} {events : List ConcurrentEffectEvent}
    (prior : Accounted s) (run : ConcurrentEffectRun s events = some last) :
    Accounted last := by
  induction events generalizing s with
  | nil => simp [ConcurrentEffectRun] at run; exact run ▸ prior
  | cons e rest ih =>
    cases step : ConcurrentEffectStep s e with
    | none => simp [ConcurrentEffectRun, step] at run
    | some next =>
      apply ih (keepStep prior step)
      simpa [ConcurrentEffectRun, step] using run

-- Split at any handoff, including after a retry or a partial observation.
theorem acrossHandoff (first second : List ConcurrentEffectEvent)
    {s middle last : ConcurrentEffectState} (prior : Accounted s)
    (left : ConcurrentEffectRun s first = some middle)
    (right : ConcurrentEffectRun middle second = some last) :
    ConcurrentEffectRun s (first ++ second) = some last ∧ Accounted last := by
  exact ⟨by rw [concurrent_effect_run_append, left]; exact right,
         keepRun (keepRun prior left) right⟩

example : Accounted concurrentInitial := by simp [Accounted, EffectClosed, concurrentInitial]
end LedgerJoin

#print axioms LedgerJoin.acrossHandoff

namespace LedgerJoin

-- Both handlers saw the observation. Only the first closure can be accepted.
private def observedPrefix : List ConcurrentEffectEvent :=
  [⟨.attempt, 1, 7, 1, false⟩, ⟨.observe, 1, 7, 2, false⟩]

private def ack : ConcurrentEffectEvent := ⟨.acknowledge, 1, 7, 3, true⟩
private def hold : ConcurrentEffectEvent := ⟨.residualize, 1, 7, 4, true⟩

example :
    (ConcurrentEffectRun concurrentInitial (observedPrefix ++ [ack])).isSome ∧
    (ConcurrentEffectRun concurrentInitial (observedPrefix ++ [hold])).isSome ∧
    ConcurrentEffectRun concurrentInitial (observedPrefix ++ [ack, hold]) = none := by
  decide
end LedgerJoin
