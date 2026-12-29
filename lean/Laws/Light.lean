import Laws.Place
/-! # Laws of light (17.2): what a lamp adds to a matte face -/
namespace X3D
variable {α : Type} [Lean.Grind.CommRing α]
structure Lamp (α : Type) where
  on : Bool
  everywhere : Bool   -- the field `global`
  group : Nat         -- the group it stands in
  ray : V α           -- a unit vector
  colour : V α
  strength : α
/-- Light that reaches a face with normal `n` in the groups `gs`. `up` cuts negative cosines to zero. -/
def lit (up : α → α) (gs : List Nat) (n : V α) (l : Lamp α) : V α :=
  if l.on && (l.everywhere || gs.contains l.group) then
    let k := l.strength * up (dot n (neg l.ray)); ⟨k * l.colour.x, k * l.colour.y, k * l.colour.z⟩ else zero
def glow (up : α → α) (gs : List Nat) (n : V α) : List (Lamp α) → V α
  | [] => zero
  | l :: ls => add (lit up gs n l) (glow up gs n ls)

theorem zero_add' (v : V α) : add zero v = v := by apply V.eq <;> simp only [add, zero] <;> grind
/-- Law `two half lamps`: strengths add. -/
theorem lamps_add (up : α → α) (gs n) (l : Lamp α) (p q : α) (ls) :
    glow up gs n ({ l with strength := p } :: { l with strength := q } :: ls) = glow up gs n ({ l with strength := p + q } :: ls) := by
  simp only [glow, lit]; split <;> apply V.eq <;> simp only [add, zero] <;> grind
/-- Law `lamp off`. -/
theorem lamp_off (up : α → α) (gs n) (l : Lamp α) (ls) (h : l.on = false) : glow up gs n (l :: ls) = glow up gs n ls := by
  simp [glow, lit, h, zero_add']
/-- Law `lamp next door`. -/
theorem lamp_next_door (up : α → α) (gs n) (l : Lamp α) (ls) (h : l.everywhere = false) (hg : gs.contains l.group = false) :
    glow up gs n (l :: ls) = glow up gs n ls := by simp only [glow, lit, h, hg]; simp [zero_add']
/-- Law `lamp at home`. -/
theorem lamp_at_home (up : α → α) (gs n) (l : Lamp α) (ls) (hg : gs.contains l.group = true) :
    glow up gs n ({ l with everywhere := false } :: ls) = glow up gs n ({ l with everywhere := true } :: ls) := by simp only [glow, lit, hg]; simp
/-- Law `lamp turned`: a turn undoes its own undoing. -/
theorem lamp_turned (r : Turn α) (h : r.Real) (d : V α) : (turn r).at ((turn r.undo).at d) = d := by
  rw [← at_after, turn_undo r h]; apply V.eq <;> simp only [still, Aff.at, dot, zero] <;> grind
/-- Law `long ray`, for any way to make unit vectors that forgets the length. -/
theorem long_ray (unit : V α → V α) (d : V α) (k : α) (h : ∀ v, unit ⟨k * v.x, k * v.y, k * v.z⟩ = unit v) (up gs n) (l : Lamp α) :
    lit up gs n { l with ray := unit ⟨k * d.x, k * d.y, k * d.z⟩ } = lit up gs n { l with ray := unit d } := by rw [h]
end X3D
