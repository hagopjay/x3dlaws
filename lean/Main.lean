import Laws
/-! `x3d-mean`: reads scenes in a plain prefix form and prints the faces that `X3D.mean` gives. The function is the one the
theorems are about, run on machine numbers. -/
open X3D
instance : OfNat Float 0 := ⟨0.0⟩
instance : OfNat Float 1 := ⟨1.0⟩
structure Rd where
  w : Array String
  i : Nat
abbrev R := StateM Rd
def tok : R String := modifyGet fun s => (s.w.getD s.i "", { s with i := s.i + 1 })
/-- Numbers arrive as whole multiples of 10⁻¹². -/
def num : R Float := do let t ← tok; return Float.ofInt (t.toInt?.getD 0) / 1000000000000.0
def nat : R Nat := do return (← tok).toNat?.getD 0
def vec : R (V Float) := do return ⟨← num, ← num, ← num⟩
def trn : R (Turn Float) := do let u ← vec; let a ← num; return ⟨u, a.cos, a.sin⟩
def many {β} (p : R β) : R (List β) := do (List.range (← nat)).mapM fun _ => p
instance : Inhabited (Node Float) := ⟨.group []⟩
partial def node : R (Node Float) := do
  match ← tok with
  | "S" => return .shape (← nat) (← many (many vec))
  | "G" => return .group (← many node)
  | "T" => return .transform (← vec) (← vec) (← trn) (← trn) (← vec) (← many node)
  | "W" => let w := (← tok).toInt?.getD 0; return .switch w (← many node)
  | _ => return .hidden (← many node)
def main : IO Unit := do
  let inp ← IO.getStdin; let out ← IO.getStdout
  repeat
    let l ← inp.getLine
    if l.isEmpty then break
    let (n, _) := node.run ⟨(l.trimAscii.toString.splitOn " ").toArray, 0⟩
    for (k, f) in mean still n do
      out.putStr (toString k)
      for p in f do out.putStr s!" {p.x} {p.y} {p.z}"
      out.putStr "\n"
    out.putStr "end\n"
