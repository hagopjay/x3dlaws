import Laws.Place
/-! # Laws of glTF 2.0

The same world as in `Scene`: affine maps, points and faces. What is new is how glTF writes them down: turns as
quaternions, numbers in buffers with steps and patches, whole numbers with a scale, bones, morph targets and splines. -/
namespace Gltf
open X3D
variable {α : Type} [Lean.Grind.CommRing α]

/-! ## Turns -/
structure Quat (α : Type) where
  x : α
  y : α
  z : α
  w : α
def Quat.neg (q : Quat α) : Quat α := ⟨-q.x, -q.y, -q.z, -q.w⟩
def Quat.mul (p q : Quat α) : Quat α :=
  ⟨p.w * q.x + p.x * q.w + p.y * q.z - p.z * q.y, p.w * q.y - p.x * q.z + p.y * q.w + p.z * q.x,
   p.w * q.z + p.x * q.y - p.y * q.x + p.z * q.w, p.w * q.w - p.x * q.x - p.y * q.y - p.z * q.z⟩
def Quat.Unit (q : Quat α) : Prop := q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w = 1
/-- The matrix of a unit quaternion. -/
def spin (q : Quat α) : Aff α :=
  ⟨⟨1 - 2 * (q.y * q.y + q.z * q.z), 2 * (q.x * q.y - q.z * q.w), 2 * (q.x * q.z + q.y * q.w)⟩,
   ⟨2 * (q.x * q.y + q.z * q.w), 1 - 2 * (q.x * q.x + q.z * q.z), 2 * (q.y * q.z - q.x * q.w)⟩,
   ⟨2 * (q.x * q.z - q.y * q.w), 2 * (q.y * q.z + q.x * q.w), 1 - 2 * (q.x * q.x + q.y * q.y)⟩, zero⟩
macro "entries" : tactic => `(tactic|
  (apply Aff.eq <;> apply V.eq <;> simp only [Aff.after, Aff.at, dot, spin, Quat.neg, Quat.mul, move, size, still, zero, one, even, add, X3D.neg] <;> grind))

/-- Law `opposite quaternion`. -/
theorem opposite_quaternion (q : Quat α) : spin q.neg = spin q := by entries
/-- Law `turn in two steps`: for unit quaternions the product is the turn after the other turn. -/
theorem turn_in_two_steps (p q : Quat α) (hp : p.Unit) (hq : q.Unit) : (spin p).after (spin q) = spin (p.mul q) := by
  simp only [Quat.Unit] at hp hq; entries
/-- Law `half turn`. -/
theorem half_turn : spin (⟨1, 0, 0, 0⟩ : Quat α) = size ⟨1, -1, -1⟩ ∧ spin (⟨0, 1, 0, 0⟩ : Quat α) = size ⟨-1, 1, -1⟩
    ∧ spin (⟨0, 0, 1, 0⟩ : Quat α) = size ⟨-1, -1, 1⟩ := by
  refine ⟨?_, ?_, ?_⟩ <;> entries

/-! ## Nodes -/
/-- A node has a local map, the faces of its mesh, and children. Its map is T · R · S (Transformations). -/
inductive Node (α : Type) where
  | node (l : Aff α) (faces : List (Face α)) (kids : List (Node α))
def place (t : V α) (q : Quat α) (s : V α) : Aff α := (move t).after ((spin q).after (size s))
mutual
def mean (m : Aff α) : Node α → List (Face α)
  | .node l fs ks => fs.map (fun f => (f.1, f.2.map (m.after l).at)) ++ means (m.after l) ks
def means (m : Aff α) : List (Node α) → List (Face α)
  | [] => []
  | n :: ns => mean m n ++ means m ns
end
theorem means_one (m : Aff α) (n : Node α) : means m [n] = mean m n := by simp [means]
def noTurn : Quat α := ⟨0, 0, 0, 1⟩
theorem place_default : place (zero : V α) noTurn one = still := by
  simp only [place, noTurn]; entries
/-- Laws `empty parent`, `defaults of a node`, `identity matrix`. -/
theorem empty_parent (m : Aff α) (n : Node α) : mean m (.node still [] [n]) = mean m n := by
  simp only [mean, means, List.map_nil, List.nil_append, List.append_nil, after_still]
/-- Law `three nodes`. -/
theorem three_nodes (m : Aff α) (t s : V α) (q : Quat α) (fs ks) :
    mean m (.node (place t q s) fs ks) = mean m (.node (move t) [] [.node (spin q) [] [.node (size s) fs ks]]) := by
  simp only [mean, means_one, List.map_nil, List.nil_append, place, after_assoc]
/-- Law `as a matrix`: the nine numbers of the matrix are the columns of the turn, each times its scale. -/
theorem as_a_matrix (t s : V α) (q : Quat α) : place t q s =
    ⟨⟨(spin q).a.x * s.x, (spin q).a.y * s.y, (spin q).a.z * s.z⟩, ⟨(spin q).b.x * s.x, (spin q).b.y * s.y, (spin q).b.z * s.z⟩,
     ⟨(spin q).c.x * s.x, (spin q).c.y * s.y, (spin q).c.z * s.z⟩, t⟩ := by
  simp only [place]; entries
/-- Laws `move in two steps` and `moved by its parent`. -/
theorem move_in_two_steps (m : Aff α) (a b s : V α) (q : Quat α) (fs ks) :
    mean m (.node (move a) [] [.node (place b q s) fs ks]) = mean m (.node (place (add a b) q s) fs ks) := by
  simp only [mean, means_one, List.map_nil, List.nil_append, place, after_assoc]
  rw [← after_assoc (move a), move_move]
/-- Law `move the points`. -/
theorem move_the_points (m l : Aff α) (fs : List (Face α)) :
    mean m (.node l fs []) = mean m (.node still (fs.map fun f => (f.1, f.2.map l.at)) []) := by
  simp only [mean, means, List.append_nil, after_still, List.map_map]
  apply List.map_congr_left; intro f _
  simp only [Function.comp, List.map_map, Prod.mk.injEq, true_and]
  apply List.map_congr_left; intro p _; simp only [Function.comp, at_after]
/-- Laws `one mesh, two primitives` and `two halves`. -/
theorem two_primitives (m l : Aff α) (fs gs : List (Face α)) :
    mean m (.node l (fs ++ gs) []) = mean m (.node l [] [.node still fs [], .node still gs []]) := by
  simp only [mean, means, List.map_append, List.map_nil, List.nil_append, List.append_nil, after_still]
/-- Law `instances`: a node with instances is a node with one child for each of them. -/
def instances (m l : Aff α) (fs : List (Face α)) (is : List (Aff α)) : List (Face α) :=
  is.flatMap fun i => fs.map fun f => (f.1, f.2.map ((m.after l).after i).at)
theorem instances_are_nodes (m l : Aff α) (fs is) :
    instances m l fs is = mean m (.node l [] (is.map fun i => .node i fs [])) := by
  have h : ∀ (w : Aff α) (is : List (Aff α)), (is.flatMap fun i => fs.map fun f => (f.1, f.2.map (w.after i).at)) = means w (is.map fun i => Node.node i fs []) := by
    intro w is
    induction is with
    | nil => simp [means]
    | cons i is ih => rw [List.flatMap_cons, ih]; simp [means, mean]
  simp only [instances, mean, List.map_nil, List.nil_append, h]
/-- Law `order of nodes`: another order of the children gives the same faces, in another order. -/
theorem order_of_nodes (m : Aff α) (a b : Node α) (f : Face α) : f ∈ means m [a, b] ↔ f ∈ means m [b, a] := by
  simp only [means, List.append_nil, List.mem_append]; exact Or.comm

/-! ## Mirrors: which side is the front -/
def cross (u v : V α) : V α := ⟨u.y * v.z - u.z * v.y, u.z * v.x - u.x * v.z, u.x * v.y - u.y * v.x⟩
def det (m : Aff α) : α := dot m.a (cross m.b m.c)
def lin (m : Aff α) (v : V α) : V α := ⟨dot m.a v, dot m.b v, dot m.c v⟩
/-- How much a triangle with the edges u and v faces the way w. -/
def faces (u v w : V α) : α := dot (cross u v) w
/-- A map multiplies the facing by its determinant. That is why a mirror turns the winding. -/
theorem front_by_det (m : Aff α) (u v w : V α) : faces (lin m u) (lin m v) (lin m w) = det m * faces u v w := by
  simp only [faces, lin, det, cross, dot]; grind
/-- Laws `mirror` and `mirror by matrix`: with two corners exchanged the facing is that of the plain triangle again. -/
theorem mirror (s : V α) (h : s.x * s.y * s.z = -1) (u v w : V α) :
    faces (lin (size s) v) (lin (size s) u) (lin (size s) w) = faces u v w := by
  rw [front_by_det]; simp only [faces, det, size, cross, dot]; grind

/-! ## Numbers in buffers -/
/-- The number c of element i, as an accessor reads it. -/
def fetch {β : Type} (b : Nat → β) (offset step i c : Nat) : β := b (offset + i * step + c)
/-- Law `one buffer view`: points and normals side by side, read back with byteStride. -/
theorem side_by_side {β : Type} (p n : Nat → Nat → β) (i c : Nat) (h : c < 3) :
    let b := fun k => if k % 6 < 3 then p (k / 6) (k % 6) else n (k / 6) (k % 6 - 3)
    fetch b 0 6 i c = p i c ∧ fetch b 3 6 i c = n i c := by
  intro b
  have a1 : (0 + i * 6 + c) % 6 = c := by omega
  have a2 : (0 + i * 6 + c) / 6 = i := by omega
  have a3 : (3 + i * 6 + c) % 6 = c + 3 := by omega
  have a4 : (3 + i * 6 + c) / 6 = i := by omega
  constructor
  · simp only [fetch, b, a1, a2, h, ite_true]
  · have : ¬ c + 3 < 3 := by omega
    simp only [fetch, b, a3, a4, this, ite_false, Nat.add_sub_cancel]
/-- Laws `wide steps` and `late start`: gaps and a late start hold whatever they like. -/
theorem wide_steps {β : Type} (p : Nat → Nat → β) (gap : Nat → β) (offset step i c : Nat) (hs : 0 < step) (h : c < 3) (hw : 3 ≤ step) :
    let b := fun k => if offset ≤ k ∧ (k - offset) % step < 3 then p ((k - offset) / step) ((k - offset) % step) else gap k
    fetch b offset step i c = p i c := by
  intro b
  have e : offset + i * step + c - offset = c + i * step := by omega
  have a1 : (c + i * step) % step = c := by rw [Nat.add_mul_mod_self_right]; exact Nat.mod_eq_of_lt (by omega)
  have a2 : (c + i * step) / step = i := by rw [Nat.add_mul_div_right _ _ hs, Nat.div_eq_of_lt (by omega)]; omega
  have a3 : offset ≤ offset + i * step + c := by omega
  simp only [fetch, b, e, a1, a2, a3, h, and_self, ite_true]
/-- A sparse accessor: the base, with the named places taken from a list. -/
def sparse {β : Type} (base : Nat → β) : List (Nat × β) → Nat → β
  | [], i => base i
  | (k, v) :: r, i => if i = k then v else sparse base r i
/-- Laws `sparse`, `sparse indices`, `sparse with steps`, `sparse morph`: if every place where the base is wrong is named with the right value,
the sparse accessor is the plain one. With a base of zeros it is `sparse from nothing`. -/
theorem sparse_is_plain {β : Type} (want base : Nat → β) : ∀ l : List (Nat × β), (∀ p ∈ l, p.2 = want p.1) →
    (∀ i, (∀ p ∈ l, p.1 ≠ i) → base i = want i) → ∀ i, sparse base l i = want i
  | [], _, h, i => by simpa [sparse] using h i (by simp)
  | (k, v) :: r, hv, h, i => by
    by_cases e : i = k
    · subst e; simpa [sparse] using hv (i, v) (by simp)
    · simp only [sparse, e, ite_false]
      exact sparse_go want base r (fun p hp => hv p (by simp [hp])) i (fun hn => h i (by
        intro p hp; rcases List.mem_cons.mp hp with rfl | hp
        · exact fun q => e q.symm
        · exact hn p hp))
where
  sparse_go {β : Type} (want base : Nat → β) : ∀ r : List (Nat × β), (∀ p ∈ r, p.2 = want p.1) → ∀ i,
      ((∀ p ∈ r, p.1 ≠ i) → base i = want i) → sparse base r i = want i
    | [], _, i, h => by simpa [sparse] using h (by simp)
    | (k, v) :: r, hv, i, h => by
      by_cases e : i = k
      · subst e; simpa [sparse] using hv (i, v) (by simp)
      · simp only [sparse, e, ite_false]
        exact sparse_go want base r (fun p hp => hv p (by simp [hp])) i (fun hn => h (by
          intro p hp; rcases List.mem_cons.mp hp with rfl | hp
          · exact fun q => e q.symm
          · exact hn p hp))
/-- Law `no indices`: writing the points out in the order of the index list. -/
theorem no_indices {β : Type} (v : Nat → β) (idx : List Nat) (k : Nat) (h : k < idx.length) :
    (idx.map v)[k]'(by simpa using h) = v idx[k] := by simp
/-- Law `order of points`: points stored in another order, with indices that follow. -/
theorem order_of_points {β : Type} (v : Nat → β) (old new : Nat → Nat) (h : ∀ k, old (new k) = k) (idx : List Nat) :
    (idx.map new).map (fun k => v (old k)) = idx.map v := by
  rw [List.map_map]; apply List.map_congr_left; intro k _; simp only [Function.comp, h]
/-- Law `spare points`: what an index list never names is never read. -/
theorem spare_points {β : Type} (v w : Nat → β) (n : Nat) (idx : List Nat) (h : ∀ i ∈ idx, i < n) (same : ∀ i, i < n → w i = v i) : idx.map w = idx.map v :=
  List.map_congr_left fun i hi => same i (h i hi)
/-- Law `small points`: whole numbers, brought back by the scale and the move of a node. -/
theorem small_points (m : Aff α) (t p q : V α) (k : α) (h : add (⟨k * q.x, k * q.y, k * q.z⟩) t = p) : (m.after ((move t).after (size (even k)))).at q = m.at p := by
  rw [at_after]; congr 1; rw [← h]; apply V.eq <;> simp only [Aff.after, Aff.at, dot, move, size, even, add, zero] <;> grind

/-! ## Morph targets and bones -/
def scale (k : α) (v : V α) : V α := ⟨k * v.x, k * v.y, k * v.z⟩
def morph (p : V α) : List (α × V α) → V α
  | [] => p
  | (w, d) :: r => add (scale w d) (morph p r)
/-- Laws `morph at rest`, `morph all the way`, `two half morphs`. -/
theorem morph_at_rest (p d : V α) (r) : morph p ((0, d) :: r) = morph p r := by
  apply V.eq <;> simp only [morph, scale, add] <;> grind
theorem morph_all_the_way (p d : V α) : morph p [(1, d)] = add d p := by
  apply V.eq <;> simp only [morph, scale, add] <;> grind
theorem two_half_morphs (p d : V α) (a b : α) (h : a + b = 1) : morph p [(a, d), (b, d)] = morph p [(1, d)] := by
  apply V.eq <;> simp only [morph, scale, add] <;> grind
/-- A skinned point: the weighted sum over its bones. A bone is where it stands now, after its inverse bind matrix. -/
def skin (p : V α) : List (α × Aff α) → V α
  | [] => zero
  | (w, b) :: r => add (scale w (b.at p)) (skin p r)
/-- Laws `one bone`, `shared weight`, `second set of weights`, `bind pose`. -/
theorem one_bone (p : V α) (b : Aff α) : skin p [(1, b)] = b.at p := by
  apply V.eq <;> simp only [skin, scale, add, zero] <;> grind
theorem shared_weight (p : V α) (b : Aff α) (u v : α) (h : u + v = 1) (r) : skin p ((u, b) :: (v, b) :: r) = skin p ((1, b) :: r) := by
  apply V.eq <;> simp only [skin, scale, add] <;> grind
theorem no_weight (p : V α) (b : Aff α) (r) : skin p ((0, b) :: r) = skin p r := by
  apply V.eq <;> simp only [skin, scale, add] <;> grind
theorem bind_pose (w : Aff α) (t : V α) : (w.after (move t)).after (move (X3D.neg t)) = w := by entries

/-! ## Pictures -/
structure UV (α : Type) where
  u : α
  v : α
/-- KHR_texture_transform: scale, then turn, then move. -/
def shift (o p : UV α) : UV α := ⟨p.u + o.u, p.v + o.v⟩
def rotate (c s : α) (p : UV α) : UV α := ⟨c * p.u + s * p.v, -s * p.u + c * p.v⟩
def stretch (k p : UV α) : UV α := ⟨k.u * p.u, k.v * p.v⟩
def transform (o : UV α) (c s : α) (k p : UV α) : UV α :=
  ⟨k.u * c * p.u + k.v * s * p.v + o.u, -(k.u * s) * p.u + k.v * c * p.v + o.v⟩
/-- Laws `picture moved`, `picture scaled`, `picture turned`, `picture, all at once`: the matrix of the extension is the three steps in that order. -/
theorem picture_all_at_once (o : UV α) (c s : α) (k p : UV α) : transform o c s k p = shift o (rotate c s (stretch k p)) := by
  simp only [transform, shift, rotate, stretch, UV.mk.injEq]; constructor <;> grind
/-- Law `whole steps`: with REPEAT only the part after the point counts. -/
theorem whole_steps {β : Type} (tex : Rat → β) (h : ∀ x, tex (x + 1) = tex x) (x : Rat) : ∀ n : Nat, tex (x + n) = tex x
  | 0 => by congr 1; grind
  | n + 1 => by
    have e : x + ((n + 1 : Nat) : Rat) = x + (n : Rat) + 1 := by push_cast; grind
    rw [e, h, whole_steps tex h x n]

/-! ## Light and colour -/
/-- Law `emissive strength`: twice the factor, or the factor with a strength of two. -/
theorem emissive_strength (c : V α) (a b : α) : scale a (scale b c) = scale (a * b) c := by
  apply V.eq <;> simp only [scale] <;> grind
def tint (a b : V α) : V α := ⟨a.x * b.x, a.y * b.y, a.z * b.z⟩
/-- Laws `colour in the points`, `colour as a picture`, `emissive as a picture`: factor, picture and point colour are multiplied. -/
theorem colour_anywhere (c : V α) : tint c (tint one one) = c ∧ tint one (tint c one) = c ∧ tint one (tint one c) = c := by
  refine ⟨?_, ?_, ?_⟩ <;> apply V.eq <;> simp only [tint, one] <;> grind
/-- Law `dark emissive picture`. -/
theorem dark_picture (c : V α) : tint zero c = zero := by apply V.eq <;> simp only [tint, zero] <;> grind
theorem colour_or_strength (c : V α) (h i : α) : scale (2 * i) (scale h c) = scale (2 * h * i) c := by
  apply V.eq <;> simp only [scale] <;> grind
/-- Laws `occlusion strength 0` and `white occlusion picture`: 1 + strength · (r - 1). -/
theorem no_occlusion (r s : α) : 1 + 0 * (r - 1) = (1 : α) ∧ 1 + s * (1 - 1) = (1 : α) := by constructor <;> grind
/-- Laws of alpha coverage. -/
inductive Alpha | solid | mask (cut : Rat)
def shows : Alpha → Rat → Bool
  | .solid, _ => true
  | .mask c, a => decide (c ≤ a)
theorem solid_means_solid (a b : Rat) : shows .solid a = shows .solid b := rfl
theorem mask_above (c a : Rat) (h : c ≤ a) : shows (.mask c) a = shows .solid 1 := by simp [shows, h]
theorem mask_below (c a : Rat) (h : a < c) : shows (.mask c) a = false := by simp [shows]; grind

/-! ## Time -/
/-- CUBICSPLINE, as the standard writes it: values p, tangents m, and the length d of the step. -/
def spline (t d p0 m0 p1 m1 : α) : α :=
  (2 * (t * t * t) - 3 * (t * t) + 1) * p0 + d * (t * t * t - 2 * (t * t) + t) * m0 + (3 * (t * t) - 2 * (t * t * t)) * p1 + d * (t * t * t - t * t) * m1
/-- Law `straight spline`: tangents along the line give the line. -/
theorem straight_spline (t d a b m : α) (h : d * m = b - a) : spline t d a m b m = a + t * (b - a) := by
  simp only [spline]; grind
/-- Law `standing still`: between two equal values there is only that value. -/
theorem standing_still (t a : α) : a + t * (a - a) = a := by grind
/-- Law `the short way round`: the sign of the second quaternion is chosen by the dot product, and either choice in the file gives the same turn. -/
def near (p q : Quat Rat) : Rat := p.x * q.x + p.y * q.y + p.z * q.z + p.w * q.w
def slerp (mix : Quat Rat → Quat Rat → Quat Rat) (p q : Quat Rat) : Quat Rat := if near p q < 0 then mix p q.neg else mix p q
theorem short_way_round (mix : Quat Rat → Quat Rat → Quat Rat) (p q : Quat Rat) (h : near p q ≠ 0) : slerp mix p q.neg = slerp mix p q := by
  have e : near p q.neg = - near p q := by simp only [near, Quat.neg]; grind
  have nn : q.neg.neg = q := by simp only [Quat.neg]; cases q; simp
  by_cases c : near p q < 0
  · have : ¬ near p q.neg < 0 := by rw [e]; grind
    simp only [slerp, c, this, ite_true, ite_false]
  · have : near p q.neg < 0 := by rw [e]; grind
    simp only [slerp, c, this, ite_true, ite_false, nn]
end Gltf
