/- A single prepared request at one authoritative review desk. This test
   models the order of committed transactions. The handler treats a busy
   lock, a crash before commit and a missing connection as no transition.
   The old copy is never the deciding store. Already recorded requests
   cannot consume another use. -/
namespace ReviewOrder

structure Desk where
  withdrawn : Bool := false
  recorded : Bool := false
  tick : Nat := 14
deriving DecidableEq, Repr

inductive Input where
  | advance (tick : Nat)
  | blocked
  | withdraw
  | write (sameAssignment approved : Bool)
deriving DecidableEq

def step (s : Desk) (e : Input) : Desk :=
  match e with
  | .advance t => {s with tick := max s.tick t}
  | .blocked => s
  | .withdraw => {s with withdrawn := true}
  | .write same ok =>
    if same && ok && !s.withdrawn && !s.recorded && decide (s.tick ≤ 80)
    then {s with recorded := true}
    else s

def run (s : Desk) (events : List Input) := events.foldl step s

-- The same request can never be recreated after a committed withdrawal.
-- This includes later inputs whose cached copy still looks eligible.
theorem afterWithdrawal (s : Desk) (future : List Input) :
    let last := run (step s .withdraw) future
    last.withdrawn = true ∧ last.recorded = s.recorded := by
  suffices h : ∀ (events : List Input) (before : Desk), before.withdrawn = true →
      (run before events).withdrawn = true ∧ (run before events).recorded = before.recorded from
    h future (step s .withdraw) rfl
  intro events
  induction events with
  | nil => intro before revoked; exact ⟨revoked, rfl⟩
  | cons event rest ih =>
    intro before revoked
    have keep : (step before event).withdrawn = true ∧
        (step before event).recorded = before.recorded := by
      cases event <;> simp [step, revoked]
    have next := ih _ keep.1
    exact ⟨next.1, next.2.trans keep.2⟩

theorem expired (s : Desk) (late : 80 < s.tick) (same ok : Bool) :
    step s (.write same ok) = s := by
  simp [step, Nat.not_le_of_lt late]

-- The two possible writer orders when the other desk timed out and retried.
example : run {} [.blocked, .withdraw, .write true true] = {withdrawn := true} := by decide
example : run {} [.blocked, .write true true, .withdraw] =
    {withdrawn := true, recorded := true} := by decide
example : (run {} [.advance 80, .write true true]).recorded := by decide
example : (run {} [.advance 81, .write true true]).recorded = false := by decide
example : (run {} [.write false true, .write true false]).recorded = false := by decide

#print axioms afterWithdrawal
#print axioms expired
end ReviewOrder
