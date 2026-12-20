/- Standalone decision exercise. From lean/ run
   lake env lean ../experiments/intelligence_development/Promise.lean
   The feasible relation is supplied by the modeler. No runtime is certified. -/
namespace Dispatch

-- The policy sees only realizable signals. Unused signal labels and even
-- an empty world type do not force an arbitrary fallback action.
def Seen {W S : Type} (observe : W → S) := {s : S // ∃ w, observe w = s}

def signal {W S : Type} (observe : W → S) (w : W) : Seen observe :=
  ⟨observe w, w, rfl⟩

def Keeps {W S A : Type} (observe : W → S) (ok : W → A → Prop) : Prop :=
  ∃ policy : Seen observe → A, ∀ w, ok w (policy (signal observe w))

-- The finite classroom exercise is an instance. Classical choice supplies
-- a policy, without a search procedure or a time bound for computing it.
theorem commonResponse {W S A : Type} (observe : W → S) (ok : W → A → Prop) :
    Keeps observe ok ↔
    ∀ s : Seen observe, ∃ a, ∀ w, observe w = s.val → ok w a := by
  constructor
  · rintro ⟨policy, good⟩ s
    refine ⟨policy s, ?_⟩
    intro w eq
    have same : signal observe w = s := Subtype.ext eq
    rw [← same]
    exact good w
  · intro available
    refine ⟨fun s => Classical.choose (available s), ?_⟩
    intro w
    exact Classical.choose_spec (available (signal observe w)) w rfl

inductive Action where
  | leena | other | standby | hold

-- True means the receipt is current. A hold never fulfills confirmation.
def accepts (mayAssign onTime spare current : Bool) : Action → Prop
  | .leena => mayAssign = true ∧ onTime = true ∧ current = true
  | .other => mayAssign = true ∧ onTime = true ∧ current = false
  | .standby => spare = true
  | .hold => False

def portal (_ : Bool) : Unit := ()

theorem portalInsufficient : ¬ Keeps portal (accepts true true false) := by
  intro h
  obtain ⟨a, ha⟩ := (commonResponse _ _).mp h (signal portal true)
  have l := ha true rfl
  have r := ha false rfl
  cases a <;> simp [accepts] at l r

theorem standbySuffices : Keeps portal (accepts false false true) := by
  exact ⟨fun _ => .standby, fun _ => rfl⟩

theorem clerkSuffices : Keeps (fun b : Bool => b) (accepts true true false) := by
  refine ⟨fun s => if s.val then .leena else .other, ?_⟩
  intro w
  cases w <;> exact ⟨rfl, rfl, rfl⟩

theorem lateClerkInsufficient : ¬ Keeps (fun b : Bool => b) (accepts true false false) := by
  rintro ⟨policy, h⟩
  have bad := h true
  cases e : policy (signal (fun b : Bool => b) true) <;> rw [e] at bad <;>
    simp [accepts] at bad
end Dispatch
