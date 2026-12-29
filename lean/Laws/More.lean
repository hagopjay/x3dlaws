import Laws.Place
import Laws.Events
import Laws.Mesh
/-! # Laws of cameras, mirrors, pictures, clip planes, colours and jumps -/
namespace X3D
section Ring
variable {α : Type} [Lean.Grind.CommRing α]

/-- Law `mirror`, for every scale and not only for -1: a scaled mesh is the mesh of the scaled points. -/
theorem mirror (m : Aff α) (s : V α) (k : Nat) (fs : List (List (V α))) :
    mean m (sized s [.shape k fs]) = mean m (.shape k (fs.map (·.map (size s).at))) := by
  rw [mean_sized]; simp only [means, mean, List.append_nil, List.map_map]
  apply List.map_congr_left; intro f _
  simp only [Function.comp, List.map_map, Prod.mk.injEq, true_and]
  apply List.map_congr_left; intro p _
  simp only [Function.comp, at_after]

/-- Laws `camera turned` and `camera rolled`: a camera with the orientation `r` shows a world that was turned by `r`
as the unturned camera shows the world as it was. -/
theorem camera_turned (r : Turn α) (h : r.Real) (s : Aff α) : (turn r.undo).after ((turn r).after s) = s := by
  have hu : r.undo.Real := by simp only [Turn.Real, Turn.undo] at *; grind
  have e : r.undo.undo = r := by cases r; simp only [Turn.undo, Turn.mk.injEq, true_and]; grind
  have k := turn_undo r.undo hu; rw [e] at k
  rw [← after_assoc, k, still_after]

/-- A place in a picture. -/
structure Q (α : Type) where
  s : α
  t : α
def Q.plus (p d : Q α) : Q α := ⟨p.s + d.s, p.t + d.t⟩
def Q.less (p d : Q α) : Q α := ⟨p.s - d.s, p.t - d.t⟩
def Q.sized (p k : Q α) : Q α := ⟨k.s * p.s, k.t * p.t⟩
def Q.turned (p : Q α) (cos sin : α) : Q α := ⟨cos * p.s - sin * p.t, sin * p.s + cos * p.t⟩
/-- 18.4.8: Tc' = -C · S · R · C · T · Tc, read from the right, one step at a time. -/
def place (t c k : Q α) (cos sin : α) (p : Q α) : Q α := ((((p.plus t).plus c).turned cos sin).sized k).less c
/-- Law `picture, all at once`: the six numbers of the one matrix that the steps come to. -/
theorem picture_at_once (t c k : Q α) (cos sin : α) (p : Q α) : place t c k cos sin p =
    ⟨(k.s * cos) * p.s + (-(k.s * sin)) * p.t + (k.s * (cos * (t.s + c.s) - sin * (t.t + c.t)) - c.s),
     (k.t * sin) * p.s + (k.t * cos) * p.t + (k.t * (sin * (t.s + c.s) + cos * (t.t + c.t)) - c.t)⟩ := by
  simp only [place, Q.plus, Q.less, Q.sized, Q.turned, Q.mk.injEq]; constructor <;> grind
theorem picture_moved (t p : Q α) : place t ⟨0, 0⟩ ⟨1, 1⟩ 1 0 p = p.plus t := by
  cases p; simp only [place, Q.plus, Q.less, Q.sized, Q.turned, Q.mk.injEq]; constructor <;> grind
theorem picture_scaled (k p : Q α) : place ⟨0, 0⟩ ⟨0, 0⟩ k 1 0 p = p.sized k := by
  cases p; simp only [place, Q.plus, Q.less, Q.sized, Q.turned, Q.mk.injEq]; constructor <;> grind
theorem picture_turned (c p : Q α) (cos sin : α) : place ⟨0, 0⟩ c ⟨1, 1⟩ cos sin p = ((p.plus c).turned cos sin).less c := by
  cases p; simp only [place, Q.plus, Q.less, Q.sized, Q.turned, Q.mk.injEq]; constructor <;> grind

/-- A point of a triangle is a mix of its corners. -/
def mix (u v w : α) (a b c : V α) : V α := ⟨u * a.x + v * b.x + w * c.x, u * a.y + v * b.y + w * c.y, u * a.z + v * b.z + w * c.z⟩
/-- Law `one colour per corner`: the mix of one colour with itself is that colour. -/
theorem one_colour (u v w : α) (h : u + v + w = 1) (c : V α) : mix u v w c c c = c := by
  apply V.eq <;> simp only [mix] <;> grind
end Ring

/-- ClipPlane (11.4.2): what is left is where a x + b y + c z + d is not negative. -/
def good (n : V Rat) (d : Rat) (p : V Rat) : Rat := dot n p + d
theorem good_mix (n : V Rat) (d u v w : Rat) (h : u + v + w = 1) (a b c : V Rat) :
    good n d (mix u v w a b c) = u * good n d a + v * good n d b + w * good n d c := by
  have : d = u * d + v * d + w * d := by grind
  simp only [good, dot, mix]; grind
/-- Law `clip nothing`: with all corners on the good side, the whole triangle is on the good side. -/
theorem clip_nothing (n : V Rat) (d u v w : Rat) (h : u + v + w = 1) (hu : 0 ≤ u) (hv : 0 ≤ v) (hw : 0 ≤ w) (a b c : V Rat)
    (ha : 0 ≤ good n d a) (hb : 0 ≤ good n d b) (hc : 0 ≤ good n d c) : 0 ≤ good n d (mix u v w a b c) := by
  rw [good_mix n d u v w h]
  exact Rat.add_nonneg (Rat.add_nonneg (Rat.mul_nonneg hu ha) (Rat.mul_nonneg hv hb)) (Rat.mul_nonneg hw hc)
/-- Law `clip all`: with all corners strictly on the bad side, no point of the triangle is left. -/
theorem clip_all (n : V Rat) (d u v w : Rat) (h : u + v + w = 1) (hu : 0 ≤ u) (hv : 0 ≤ v) (hw : 0 ≤ w) (a b c : V Rat)
    (e : Rat) (he : 0 < e) (ha : good n d a ≤ -e) (hb : good n d b ≤ -e) (hc : good n d c ≤ -e) : good n d (mix u v w a b c) < 0 := by
  rw [good_mix n d u v w h]
  have := Rat.mul_nonneg hu (show 0 ≤ -e - good n d a by grind)
  have := Rat.mul_nonneg hv (show 0 ≤ -e - good n d b by grind)
  have := Rat.mul_nonneg hw (show 0 ≤ -e - good n d c by grind)
  have : u * e + v * e + w * e = e := by grind
  grind

/-- 11.2.3: a solid face shows from the side where its corners run counterclockwise, or clockwise with ccw FALSE. -/
def shown (solid ccw : Bool) (a b c : P) : Prop := solid = false ∨ (if ccw then 0 < O a b c else O a b c < 0)
/-- Law `other side`, and with it `front by ccw`: backwards with ccw FALSE is the same front. -/
theorem other_side (solid : Bool) (a b c : P) : shown solid false c b a ↔ shown solid true a b c := by
  have : O c b a = - O a b c := by simp only [O]; grind
  simp only [shown, this]; constructor <;> (rintro (h | h); exact .inl h; right; simp at *; grind)
/-- Law `back of a face`: a solid face does not show from both sides. -/
theorem back_of_a_face (ccw : Bool) (a b c : P) : ¬ (shown true ccw a b c ∧ shown true ccw c b a) := by
  have : O c b a = - O a b c := by simp only [O]; grind
  simp only [shown, this]; cases ccw <;> simp <;> grind

/-- Law `repeated key`: past a key that stands twice, only its second value counts. -/
theorem repeated_key (f k : Rat) (v v' : V Rat) (r) (h : k < f) : play f ((k, v) :: (k, v') :: r) = play f ((k, v') :: r) :=
  passed f k k v v' r h (by grind)
end X3D
