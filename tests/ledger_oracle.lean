import Lean.Data.Json
import AsiStackProofs.IntegratedReferenceTrace

/- Use the actual Lean transition, including its refusal behavior.
   State lists on the wire use Lean's newest-first order. -/
open Lean AsiStackProofs.IntegratedReferenceTrace

structure Snapshot where
  authority_epoch : Nat
  revoked_at : Option Nat
  attempted : List Nat
  observed : List Nat
  acknowledged : List Nat
  compensated : List Nat
  residualized : List Nat
  logical_time : Nat
deriving FromJson, ToJson

def Snapshot.toState (s : Snapshot) : ConcurrentEffectState :=
  ⟨s.authority_epoch, s.revoked_at, s.attempted, s.observed, s.acknowledged,
    s.compensated, s.residualized, s.logical_time⟩

def snapshot (s : ConcurrentEffectState) : Snapshot :=
  ⟨s.authorityEpoch, s.revokedAt, s.attempted, s.observed, s.acknowledged,
    s.compensated, s.residualized, s.logicalTime⟩

structure InputEvent where
  kind : String
  id : Nat
  epoch : Nat
  tick : Nat
  receipt : Bool
deriving FromJson

def InputEvent.decode (e : InputEvent) : Except String ConcurrentEffectEvent := do
  let kind ← match e.kind with
    | "attempt" => pure ConcurrentEffectKind.attempt
    | "observe" => pure .observe
    | "acknowledge" => pure .acknowledge
    | "compensate" => pure .compensate
    | "residualize" => pure .residualize
    | "revoke" => pure .revoke
    | _ => throw "unknown event kind"
  return ⟨kind, e.id, e.epoch, e.tick, e.receipt⟩

structure Request where
  state : Snapshot
  events : List InputEvent
deriving FromJson

def evaluate (input : String) : Except String Json := do
  let r : Request ← fromJson? (← Json.parse input)
  let mut state := r.state.toState
  let mut rejected : Option Nat := none
  let mut index := 0
  let mut steps : Array Json := #[]
  for e in r.events do
    match ConcurrentEffectStep state (← e.decode) with
    | some next => state := next
    | none => rejected := some index
    steps := steps.push (toJson (snapshot state))
    if rejected.isSome then break
    index := index + 1
  return Json.mkObj [("states", toJson steps), ("rejected", toJson rejected)]

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match evaluate line with
    | .ok output => IO.println output.compress
    | .error message => throw (IO.userError message)
