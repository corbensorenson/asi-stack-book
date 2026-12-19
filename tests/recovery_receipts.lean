/- A separate admission rule. This file adds no public proof target. -/
namespace Recovery

structure Write where
  attempt : Nat
  operation : Nat
  target : Nat
  version : Nat
  deriving DecidableEq

structure Observation where
  seen : Write
  serial : Nat
  independent : Bool

-- The caller supplies the version still current at the point of compensation.
def admit (w : Write) (now : Nat) (o : Observation) (used : List Nat) : Option (List Nat) :=
  if o.seen = w ∧ now = w.version ∧ o.independent = true ∧ o.serial ∉ used
  then some (o.serial :: used) else none

theorem admitted_identity {w : Write} {now : Nat} {o : Observation} {used next : List Nat}
    (ok : admit w now o used = some next) :
    o.seen = w ∧ now = w.version ∧ o.independent = true ∧ o.serial ∉ used ∧
    next = o.serial :: used := by
  unfold admit at ok
  split at ok
  · rename_i h
    exact ⟨h.1, h.2.1, h.2.2.1, h.2.2.2, (Option.some.inj ok).symm⟩
  · contradiction

theorem no_reuse {w : Write} {now : Nat} {o : Observation} {used next : List Nat}
    (ok : admit w now o used = some next)
    (other : Write) (later : Nat) (again : Observation) (same : again.serial = o.serial) :
    admit other later again next = none := by
  have stored := (admitted_identity ok).2.2.2.2
  simp [admit, stored, same]

def write : Write := ⟨71, 201, 301, 11⟩
def receipt : Observation := ⟨write, 51, true⟩
example : admit write 11 receipt [] = some [51] := by decide
example : admit write 11 {receipt with seen := {write with target := 302}} [] = none := by decide
example : admit write 11 {receipt with seen := {write with version := 10}} [] = none := by decide
example : admit write 11 receipt [51] = none := by decide

end Recovery

open Recovery

-- Emit all cases in lexicographic order for the independent Python consumer.
def main : IO Unit := do
  for attempt in [71, 72] do
    for op in [201, 202] do
      for target in [301, 302] do
        for version in [10, 11] do
          for now in [11, 12] do
            for independent in [false, true] do
              for serial in [50, 51] do
                let o : Observation := ⟨⟨attempt, op, target, version⟩, serial, independent⟩
                let accepted := (admit write now o [50]).isSome
                IO.println s!"{attempt},{op},{target},{version},{now},{independent},{serial},{accepted}"
