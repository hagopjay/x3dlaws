import Laws.Place
/-! # Laws of robot descriptions (URDF, as ROS 2 reads it)

A link is a rigid body on a frame, a joint is a map between frames. A body is a list of points with a mass. What a joint
feels of it is the energy of the points for every motion, and that depends on ten numbers only: the mass, the centre and
the tensor. So two descriptions with the same ten numbers move alike, in every simulator that is right. -/
namespace Robot
open X3D
variable {α : Type} [Lean.Grind.CommRing α]
abbrev Body (α : Type) := List (α × V α)
def cross (p q : V α) : V α := ⟨p.y * q.z - p.z * q.y, p.z * q.x - p.x * q.z, p.x * q.y - p.y * q.x⟩
def sum (b : Body α) (f : V α → α) : α := b.foldr (fun m s => m.1 * f m.2 + s) 0
/-- Twice the energy of a body that moves with speed `u` and turns with `w`. -/
def energy (b : Body α) (u w : V α) : α := sum b fun p => dot (add u (cross w p)) (add u (cross w p))
def mass (b : Body α) : α := sum b fun _ => 1
/-- Mass times centre. -/
def first (b : Body α) : V α := ⟨sum b (·.x), sum b (·.y), sum b (·.z)⟩
/-- The tensor about the origin of the frame, by rows, in the order of URDF. -/
structure Tensor (α : Type) where
  xx : α
  xy : α
  xz : α
  yy : α
  yz : α
  zz : α
def tensor (b : Body α) : Tensor α :=
  ⟨sum b fun p => p.y * p.y + p.z * p.z, sum b fun p => -(p.x * p.y), sum b fun p => -(p.x * p.z), sum b fun p => p.x * p.x + p.z * p.z,
   sum b fun p => -(p.y * p.z), sum b fun p => p.x * p.x + p.y * p.y⟩
def Tensor.on (t : Tensor α) (w : V α) : α :=
  t.xx * w.x * w.x + t.yy * w.y * w.y + t.zz * w.z * w.z + 2 * (t.xy * w.x * w.y + t.xz * w.x * w.z + t.yz * w.y * w.z)
theorem sum_append (a b : Body α) (f) : sum (a ++ b) f = sum a f + sum b f := by
  induction a with
  | nil => simp only [sum, List.nil_append, List.foldr_nil]; grind
  | cons m r ih => simp only [sum, List.cons_append, List.foldr_cons] at ih ⊢; rw [ih]; grind
/-- The energy needs ten numbers of a body, and nothing else. -/
theorem ten_numbers (b : Body α) (u w : V α) :
    energy b u w = mass b * dot u u + 2 * dot u (cross w (first b)) + (tensor b).on w := by
  induction b with
  | nil => simp only [energy, mass, first, tensor, Tensor.on, sum, List.foldr_nil, cross, dot]; grind
  | cons m r ih =>
    simp only [energy, mass, first, tensor, Tensor.on, sum, List.foldr_cons, cross, dot, add] at ih ⊢
    rw [ih]; grind
theorem same_numbers (a b : Body α) (hm : mass a = mass b) (h1 : first a = first b) (ht : tensor a = tensor b) :
    energy a = energy b := by
  funext u w; rw [ten_numbers, ten_numbers, hm, h1, ht]
/-- Laws `body in two` and `fixed joint melted`: parts that move together count together. -/
theorem body_in_two (a b : Body α) (u w : V α) : energy (a ++ b) u w = energy a u w + energy b u w := sum_append a b _
/-- Laws `bare frame`, `bare frame between`: a link without mass adds nothing. -/
theorem bare_frame (b : Body α) (u w : V α) : energy (b ++ []) u w = energy b u w := by rw [List.append_nil]
/-- Law `grams`. -/
theorem grams (k : α) (b : Body α) (f) : sum (b.map fun m => (k * m.1, m.2)) f = k * sum b f := by
  induction b with
  | nil => simp only [sum, List.map_nil, List.foldr_nil]; grind
  | cons m r ih => simp only [sum, List.map_cons, List.foldr_cons] at ih ⊢; rw [ih]; grind
/-- The parallel axis rule, which `body in two` uses: the tensor about a point `c` away from the centre. -/
theorem parallel_axis (b : Body α) (c : V α) (h : first b = zero) :
    (tensor (b.map fun m => (m.1, add c m.2))).xx = (tensor b).xx + mass b * (c.y * c.y + c.z * c.z)
    ∧ (tensor (b.map fun m => (m.1, add c m.2))).xy = (tensor b).xy - mass b * (c.x * c.y) := by
  have hx : sum b (·.x) = 0 := congrArg V.x h
  have hy : sum b (·.y) = 0 := congrArg V.y h
  have hz : sum b (·.z) = 0 := congrArg V.z h
  have e1 : ∀ b : Body α, (tensor (b.map fun m => (m.1, add c m.2))).xx = (tensor b).xx + mass b * (c.y * c.y + c.z * c.z) + 2 * c.y * sum b (·.y) + 2 * c.z * sum b (·.z) := by
    intro b
    induction b with
    | nil => simp only [tensor, mass, sum, List.map_nil, List.foldr_nil]; grind
    | cons m r ih => simp only [tensor, mass, sum, List.map_cons, List.foldr_cons, add] at ih ⊢; rw [ih]; grind
  have e2 : ∀ b : Body α, (tensor (b.map fun m => (m.1, add c m.2))).xy = (tensor b).xy - mass b * (c.x * c.y) - c.x * sum b (·.y) - c.y * sum b (·.x) := by
    intro b
    induction b with
    | nil => simp only [tensor, mass, sum, List.map_nil, List.foldr_nil]; grind
    | cons m r ih => simp only [tensor, mass, sum, List.map_cons, List.foldr_cons, add] at ih ⊢; rw [ih]; grind
  rw [e1, e2, hx, hy, hz]; constructor <;> grind

/-! ## Turned tensors -/
/-- A turn without a move: rows and columns are of length one and square to each other, and it is right handed. -/
structure Rigid (r : Aff α) : Prop where
  aa : dot r.a r.a = 1
  bb : dot r.b r.b = 1
  cc : dot r.c r.c = 1
  ab : dot r.a r.b = 0
  ac : dot r.a r.c = 0
  bc : dot r.b r.c = 0
  hand : cross r.a r.b = r.c
  hand1 : cross r.b r.c = r.a
  hand2 : cross r.c r.a = r.b
  here : r.o = zero
  xx : r.a.x * r.a.x + r.b.x * r.b.x + r.c.x * r.c.x = 1
  yy : r.a.y * r.a.y + r.b.y * r.b.y + r.c.y * r.c.y = 1
  zz : r.a.z * r.a.z + r.b.z * r.b.z + r.c.z * r.c.z = 1
  xy : r.a.x * r.a.y + r.b.x * r.b.y + r.c.x * r.c.y = 0
  xz : r.a.x * r.a.z + r.b.x * r.b.z + r.c.x * r.c.z = 0
  yz : r.a.y * r.a.z + r.b.y * r.b.z + r.c.y * r.c.z = 0
/-- The same `w` in the turned frame. -/
def back (r : Aff α) (w : V α) : V α :=
  ⟨r.a.x * w.x + r.b.x * w.y + r.c.x * w.z, r.a.y * w.x + r.b.y * w.y + r.c.y * w.z, r.a.z * w.x + r.b.z * w.y + r.c.z * w.z⟩
/-- Laws `turned mass frame`, `straight mass frame`, `main axes`: a body whose points are turned has, about any `w`, the
tensor of the body itself about `w` turned back. -/
theorem turned_tensor (r : Aff α) (h : Rigid r) (b : Body α) (w : V α) :
    (tensor (b.map fun m => (m.1, r.at m.2))).on w = (tensor b).on (back r w) := by
  have key : ∀ p : V α, dot (cross w (r.at p)) (cross w (r.at p)) = dot (cross (back r w) p) (cross (back r w) p) := by
    intro p
    obtain ⟨aa, bb, cc, ab, ac, bc, hd, hd1, hd2, hr, xx, yy, zz, xy, xz, yz⟩ := h
    have e : cross w (r.at p) = r.at (cross (back r w) p) := by
      have hx := congrArg V.x hd; have hy := congrArg V.y hd; have hz := congrArg V.z hd
      have ix := congrArg V.x hd1; have iy := congrArg V.y hd1; have iz := congrArg V.z hd1
      have jx := congrArg V.x hd2; have jy := congrArg V.y hd2; have jz := congrArg V.z hd2
      apply V.eq <;> simp only [Aff.at, hr, zero, cross, back, dot] at * <;> grind
    have l : ∀ q : V α, dot (r.at q) (r.at q) = dot q q := by
      intro q
      have s : dot (r.at q) (r.at q) = q.x * q.x * (r.a.x * r.a.x + r.b.x * r.b.x + r.c.x * r.c.x) + q.y * q.y * (r.a.y * r.a.y + r.b.y * r.b.y + r.c.y * r.c.y)
          + q.z * q.z * (r.a.z * r.a.z + r.b.z * r.b.z + r.c.z * r.c.z) + 2 * (q.x * q.y) * (r.a.x * r.a.y + r.b.x * r.b.y + r.c.x * r.c.y)
          + 2 * (q.x * q.z) * (r.a.x * r.a.z + r.b.x * r.b.z + r.c.x * r.c.z) + 2 * (q.y * q.z) * (r.a.y * r.a.z + r.b.y * r.b.z + r.c.y * r.c.z) := by
        simp only [Aff.at, hr, zero, dot]; clear e aa bb cc ab ac bc hd hd1 hd2 xx yy zz xy xz yz; grind
      rw [s, xx, yy, zz, xy, xz, yz]; simp only [dot]; grind
    rw [e, l]
  have e : ∀ (b : Body α) (w : V α), (tensor b).on w = sum b fun p => dot (cross w p) (cross w p) := by
    intro b w
    induction b with
    | nil => simp only [tensor, Tensor.on, sum, List.foldr_nil]; grind
    | cons m r ih => simp only [tensor, Tensor.on, sum, List.foldr_cons, cross, dot] at ih ⊢; rw [← ih]; grind
  rw [e, e]
  induction b with
  | nil => rfl
  | cons m s ih => simp only [sum, List.map_cons, List.foldr_cons] at ih ⊢; rw [ih, key]

/-! ## Joints -/
/-- A joint turns about the axis of `t` after its origin `o`. -/
def joint (o : Aff α) (t : Turn α) : Aff α := o.after (turn t)
/-- Laws `link frame moved`, `slider frame moved`, `axis along x`: the child gets the frame `m`. The origin takes `m` along, the motion is seen
from the new frame, and what hangs below is moved back. No place in the world changes. -/
theorem frame_moved (o r m n x : Aff α) (h : m.after n = still) :
    ((o.after m).after ((n.after r).after m)).after (n.after x) = (o.after r).after x := by
  have e : ((o.after m).after ((n.after r).after m)).after (n.after x) = (o.after (m.after n)).after ((r.after (m.after n)).after x) := by
    simp only [after_assoc]
  rw [e, h, after_still, after_still, after_assoc]
/-- The motion about an axis, seen from a turned frame, is the motion about the turned axis. -/
theorem axis_carried (r : Aff α) (h : Rigid r) (t : Turn α) : r.after (turn t) = (turn ⟨r.at t.u, t.cos, t.sin⟩).after r := by
  obtain ⟨aa, bb, cc, ab, ac, bc, hd, hd1, hd2, hr, xx, yy, zz, xy, xz, yz⟩ := h
  have hx := congrArg V.x hd; have hy := congrArg V.y hd; have hz := congrArg V.z hd
  have ix := congrArg V.x hd1; have iy := congrArg V.y hd1; have iz := congrArg V.z hd1
  have jx := congrArg V.x hd2; have jy := congrArg V.y hd2; have jz := congrArg V.z hd2
  apply Aff.eq <;> apply V.eq <;> simp only [Aff.after, Aff.at, turn, dot, hr, zero, cross] at * <;> grind
/-- Law `axis the other way`, for a turn and for a slide. -/
theorem axis_other_way (t : Turn α) (k : α) (a : V α) :
    turn t.flip = turn t ∧ move ⟨k * a.x, k * a.y, k * a.z⟩ = move (⟨-k * (neg a).x, -k * (neg a).y, -k * (neg a).z⟩ : V α) := by
  refine ⟨turn_flip t, ?_⟩
  apply Aff.eq <;> apply V.eq <;> simp only [move, neg] <;> grind
/-- Law `other zero`: two turns about one axis are one, with the angles added. -/
theorem other_zero (u : V α) (h : dot u u = 1) (c s c' s' : α) :
    (turn ⟨u, c, s⟩).after (turn ⟨u, c', s'⟩) = turn ⟨u, c * c' - s * s', s * c' + c * s'⟩ := by
  simp only [dot] at h
  apply Aff.eq <;> apply V.eq <;> simp only [Aff.after, Aff.at, turn, dot, zero] <;> grind
/-- Law `joint in two`: a move and then a turn. -/
theorem joint_in_two (t : V α) (r x : Aff α) : ((move t).after r).after x = (move t).after (r.after x) := after_assoc _ _ _
/-- Roll, pitch and yaw. -/
def rpy (cr sr cp sp cy sy : α) : Aff α := (turn ⟨⟨0, 0, 1⟩, cy, sy⟩).after ((turn ⟨⟨0, 1, 0⟩, cp, sp⟩).after (turn ⟨⟨1, 0, 0⟩, cr, sr⟩))
/-- Law `other angles`: roll + π, π - pitch, yaw + π. The cosines change sign, and so do the sines of roll and yaw. -/
theorem other_angles (cr sr cp sp cy sy : α) : rpy (-cr) (-sr) (-cp) sp (-cy) (-sy) = rpy cr sr cp sp cy sy := by
  apply Aff.eq <;> apply V.eq <;> simp only [rpy, Aff.after, Aff.at, turn, dot, zero] <;> grind
/-- Law `full turn`. -/
theorem full_turn_rpy (cos sin : α → α) (τ : α) (hc : ∀ a, cos (a + τ) = cos a) (hs : ∀ a, sin (a + τ) = sin a) (r p y : α) :
    rpy (cos (r + τ)) (sin (r + τ)) (cos (p + τ)) (sin (p + τ)) (cos (y + τ)) (sin (y + τ)) = rpy (cos r) (sin r) (cos p) (sin p) (cos y) (sin y) := by
  simp only [hc, hs]

/-! ## Shapes -/
/-- A box with half sizes `h` holds the point `p`. -/
def inBox (h p : V Rat) : Prop := -h.x ≤ p.x ∧ p.x ≤ h.x ∧ -h.y ≤ p.y ∧ p.y ≤ h.y ∧ -h.z ≤ p.z ∧ p.z ≤ h.z
/-- Law `box on its side`: a quarter turn about y, with the sizes changed round. -/
theorem box_on_its_side (h p : V Rat) : inBox ⟨h.z, h.y, h.x⟩ p ↔ inBox h ((turn ⟨⟨0, 1, 0⟩, 0, 1⟩).at p) := by
  simp only [inBox, Aff.at, turn, dot, zero]; grind
/-- Law `box in two`. -/
theorem box_in_two (h p : V Rat) (hx : 0 ≤ h.x) :
    inBox h p ↔ inBox ⟨h.x / 2, h.y, h.z⟩ ⟨p.x - h.x / 2, p.y, p.z⟩ ∨ inBox ⟨h.x / 2, h.y, h.z⟩ ⟨p.x + h.x / 2, p.y, p.z⟩ := by
  simp only [inBox]; grind
end Robot
