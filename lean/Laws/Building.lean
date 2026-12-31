import Laws.Robot
/-! # Laws of building models (IFC)

A solid is the set of its points, a profile the set of its points in the plane. An opening takes points away. The area
of an outline is a sum over its edges, and the volume of a closed shell a sum over its triangles, so the ways to write
the same solid can be compared by numbers. -/
namespace Building
open X3D Robot
/-! ## Openings, cuts and joins -/
section Sets
variable {P : Type}
abbrev Solid (P : Type) := P → Prop
def cut (a b : Solid P) : Solid P := fun p => a p ∧ ¬ b p
def join (a b : Solid P) : Solid P := fun p => a p ∨ b p
def meet (a b : Solid P) : Solid P := fun p => a p ∧ b p
def other (a : Solid P) : Solid P := fun p => ¬ a p
/-- Laws `hole in two halves`, `holes that overlap`: to cut twice is to cut the two joined. -/
theorem cut_twice (a b c : Solid P) : cut (cut a b) c = cut a (join b c) := by funext p; simp only [cut, join, eq_iff_iff]; grind
/-- Law `holes in another order`. -/
theorem cut_order (a b c : Solid P) : cut (cut a b) c = cut (cut a c) b := by funext p; simp only [cut, eq_iff_iff]; grind
/-- Law `same hole twice`. -/
theorem cut_again (a b : Solid P) : cut (cut a b) b = cut a b := by funext p; simp only [cut, eq_iff_iff]; grind
/-- Laws `hole beside the wall`, `hole that only touches`, `plane that misses`. -/
theorem cut_beside (a b : Solid P) (h : ∀ p, a p → ¬ b p) : cut a b = a := by funext p; simp only [cut, eq_iff_iff]; grind
/-- Laws `deeper hole`, `cut by a block`, `half space with bounds`: only what happens inside the wall counts. -/
theorem cut_inside (a b c : Solid P) (h : ∀ p, a p → (b p ↔ c p)) : cut a b = cut a c := by funext p; simp only [cut, eq_iff_iff]; grind
/-- Law `kept instead of cut`. -/
theorem kept_instead (a b : Solid P) : cut a b = meet a (other b) := rfl
/-- Laws `hole placed by itself`, `place worked in`: wall and hole may be moved apart or together. `m` finds the point in the frame. -/
theorem cut_placed {Q : Type} (m : Q → P) (a b : Solid P) : cut (fun q => a (m q)) (fun q => b (m q)) = fun q => cut a b (m q) := rfl
end Sets
/-! ## Extrusions and planes -/
/-- A profile between two heights. -/
def prism (r : Rat → Rat → Prop) (lo hi : Rat) : Solid (V Rat) := fun p => r p.x p.y ∧ lo ≤ p.z ∧ p.z ≤ hi
/-- Laws `hole drawn in`, `door to the floor`, `hole by subtraction`: an opening that goes through is a hole in the outline. -/
theorem hole_drawn (r h : Rat → Rat → Prop) (lo hi a b : Rat) (ha : a ≤ lo) (hb : hi ≤ b) :
    cut (prism r lo hi) (prism h a b) = prism (fun x y => r x y ∧ ¬ h x y) lo hi := by
  funext p; simp only [cut, prism, eq_iff_iff]; grind
/-- Laws `in two pieces`, `joined pieces`. -/
theorem two_pieces (r : Rat → Rat → Prop) (lo m hi : Rat) (h1 : lo ≤ m) (h2 : m ≤ hi) : join (prism r lo m) (prism r m hi) = prism r lo hi := by
  funext p; simp only [join, prism, eq_iff_iff]; grind
/-- Law `common part`. -/
theorem common_part (r : Rat → Rat → Prop) (lo m n hi : Rat) (h1 : lo ≤ m) (h3 : n ≤ hi) : meet (prism r lo n) (prism r m hi) = prism r m n := by
  funext p; simp only [meet, prism, eq_iff_iff]; grind
/-- What a profile sweeps from the plane `z = o` over the depth `d` along `s`, which is up or down. -/
def sweep (r : Rat → Rat → Prop) (o d s : Rat) : Solid (V Rat) := fun p => ∃ t, 0 ≤ t ∧ t ≤ d ∧ p.z = o + s * t ∧ r p.x p.y
/-- Laws `drawn downwards`, `hole from the other side`. -/
theorem drawn_down (r : Rat → Rat → Prop) (d : Rat) : sweep r 0 d 1 = sweep r d d (-1) := by
  funext p; simp only [sweep, eq_iff_iff]
  constructor
  · rintro ⟨t, h0, h1, h2, h3⟩; exact ⟨d - t, by grind, by grind, by grind, h3⟩
  · rintro ⟨t, h0, h1, h2, h3⟩; exact ⟨d - t, by grind, by grind, by grind, h3⟩
/-- A half space: the side of a plane that its normal leaves (`agree`) or points into. -/
def half (p n : V Rat) (agree : Bool) : Solid (V Rat) := fun q => if agree then dot n q ≤ dot n p else dot n p ≤ dot n q
/-- Law `plane the other way`. -/
theorem plane_flipped (p n : V Rat) (a : Bool) : half p (neg n) (!a) = half p n a := by
  funext q; cases a <;> simp only [half, dot, neg, eq_iff_iff, Bool.not_false, Bool.not_true, ite_true, Bool.false_eq_true, ite_false] <;> grind
/-- Law `plane moved along itself`. -/
theorem plane_slid (p n u : V Rat) (a : Bool) (h : dot n u = 0) : half (add p u) n a = half p n a := by
  have e : dot n (add p u) = dot n p := by simp only [dot, add] at *; grind
  funext q; simp only [half, e]
/-- Law `sloped top drawn`: a plane that runs along the thickness cuts the outline. -/
theorem sloped_drawn (r : Rat → Rat → Prop) (lo hi : Rat) (p n : V Rat) (h : n.z = 0) :
    cut (prism r lo hi) (half p n false) = prism (fun x y => r x y ∧ ¬ (dot n p ≤ n.x * x + n.y * y)) lo hi := by
  funext q; simp only [cut, prism, half, dot, h, eq_iff_iff, Bool.false_eq_true, ite_false]; grind
/-! ## Directions -/
section Dir
/-- Laws `long directions`, `long way up`: the length of a direction is divided out. -/
theorem long_direction (k n z : Rat) (hk : k ≠ 0) (_ : n ≠ 0) : (k * z) / (k * n) = z / n := by grind
variable {α : Type} [Lean.Grind.CommRing α]
def scale (k : α) (v : V α) : V α := ⟨k * v.x, k * v.y, k * v.z⟩
/-- The second axis made square to the first. -/
def square (z x : V α) : V α := add x (scale (-(dot x z)) z)
/-- Law `crooked x axis`: it does not matter how much of the first axis is in the second. -/
theorem crooked (z x : V α) (k : α) (h : dot z z = 1) : square z (add x (scale k z)) = square z x := by
  apply V.eq <;> simp only [square, add, scale, dot] at * <;> grind
theorem square_is_square (z x : V α) (h : dot z z = 1) : dot (square z x) z = 0 := by simp only [square, add, scale, dot] at *; grind
end Dir
/-! ## Outlines -/
section Outline
variable {α : Type} [Lean.Grind.CommRing α]
abbrev Pt (α : Type) := α × α
def edge (p q : Pt α) : α := p.1 * q.2 - q.1 * p.2
/-- The edges of an open line, from `p` on. -/
def path (p : Pt α) : List (Pt α) → α
  | [] => 0
  | q :: r => edge p q + path q r
/-- Twice the area in a closed line. -/
def area (p : Pt α) (l : List (Pt α)) : α := path p (l ++ [p])
theorem path_append (p q : Pt α) (a b : List (Pt α)) : path p (a ++ q :: b) = path p (a ++ [q]) + path q b := by
  induction a generalizing p with
  | nil => simp only [List.nil_append, path]; grind
  | cons x a ih => simp only [List.cons_append, path]; rw [ih x]; grind
/-- Law `other first corner`. -/
theorem other_corner (p q : Pt α) (l : List (Pt α)) : area p (q :: l) = area q (l ++ [p]) := by
  simp only [area, List.cons_append, path, List.append_assoc]
  have h := path_append q p l [q]
  simp only [List.nil_append] at *; rw [h]; simp only [path]; grind
/-- Law `extra corner`: a point on a straight edge adds nothing. -/
theorem extra_corner (p q : Pt α) (k : α) (r : List (Pt α)) :
    path p (((p.1 + k * (q.1 - p.1)), (p.2 + k * (q.2 - p.2))) :: q :: r) = path p (q :: r) := by simp only [path, edge]; grind
/-- Law `line the other way`: the area only changes its sign. -/
theorem path_reversed (p q : Pt α) (l : List (Pt α)) : path q (l.reverse ++ [p]) = -path p (l ++ [q]) := by
  induction l generalizing p with
  | nil => simp only [List.reverse_nil, List.nil_append, path, edge]; grind
  | cons x l ih => simp only [List.reverse_cons, List.append_assoc, List.cons_append, List.nil_append, path]; rw [path_append q x l.reverse [p], ih x]; simp only [path, edge]; grind
theorem other_way (p : Pt α) (l : List (Pt α)) : area p l.reverse = -area p l := path_reversed p p l
def mirror (p : Pt α) : Pt α := (-p.1, p.2)
/-- Law `mirrored twice`. -/
theorem mirrored_twice (p : Pt α) : mirror (mirror p) = p := by apply Prod.ext <;> simp only [mirror]; grind
/-- Laws `millimetres`, `feet`: an outline in another unit has the area in that unit squared. -/
theorem other_unit (k : α) (p : Pt α) (l : List (Pt α)) : path (k * p.1, k * p.2) (l.map fun q => (k * q.1, k * q.2)) = k * k * path p l := by
  induction l generalizing p with
  | nil => simp only [List.map_nil, path]; grind
  | cons x l ih => simp only [List.map_cons, path]; rw [ih x]; simp only [edge]; grind
end Outline
/-! ## Shells of triangles -/
section Shell
variable {α : Type} [Lean.Grind.CommRing α]
abbrev Tri (α : Type) := V α × V α × V α
def det (a b c : V α) : α := dot a (cross b c)
/-- Six times the volume. -/
def six (s : List (Tri α)) : α := s.foldr (fun t v => det t.1 t.2.1 t.2.2 + v) 0
theorem six_append (a b : List (Tri α)) : six (a ++ b) = six a + six b := by
  induction a with
  | nil => simp only [six, List.nil_append, List.foldr_nil]; grind
  | cons t r ih => simp only [six, List.cons_append, List.foldr_cons] at ih ⊢; rw [ih]; grind
/-- Twice the sum of the areas, as arrows. It is zero for a closed shell. -/
def out (t : Tri α) : V α := add (cross t.1 t.2.1) (add (cross t.2.1 t.2.2) (cross t.2.2 t.1))
def arrow (s : List (Tri α)) : V α := s.foldr (fun t v => add (out t) v) zero
def moved (o : V α) (t : Tri α) : Tri α := (add o t.1, add o t.2.1, add o t.2.2)
theorem six_moved (o : V α) (s : List (Tri α)) : six (s.map (moved o)) = six s + dot o (arrow s) := by
  induction s with
  | nil => simp only [six, arrow, List.map_nil, List.foldr_nil, dot, zero]; grind
  | cons t r ih => simp only [six, arrow, List.map_cons, List.foldr_cons] at ih ⊢; rw [ih]; simp only [moved, det, out, dot, cross, add]; grind
/-- Laws `far from the origin`, `storey carries the height`, `as faces`: a closed shell has one volume, wherever it stands. -/
theorem far_away (o : V α) (s : List (Tri α)) (h : arrow s = zero) : six (s.map (moved o)) = six s := by
  rw [six_moved, h]; simp only [dot, zero]; grind
/-- Laws `as polygons`, `as triangles`: a flat four-cornered face may be cut along either diagonal. -/
theorem either_diagonal (a b c d : V α) (h : det (add b (neg a)) (add c (neg a)) (add d (neg a)) = 0) :
    det a b c + det a c d = det a b d + det b c d := by simp only [det, dot, cross, add, neg] at *; grind
/-- Law `index over an index`: corners looked up through a second list are the corners looked up in the list so ordered. -/
theorem index_over_index {β : Type} (P : List β) (n : List Nat) (i : Nat) (d : β) (h : i < n.length) :
    (n.map fun k => P.getD k d).getD i d = P.getD (n.getD i 0) d := by simp [List.getD, List.getElem?_map, List.getElem?_eq_getElem h]
/-- A volume in another unit. -/
theorem volume_unit (k : α) (a b c : V α) : det (scale k a) (scale k b) (scale k c) = k * k * k * det a b c := by
  simp only [det, dot, cross, scale]; grind
end Shell
end Building
