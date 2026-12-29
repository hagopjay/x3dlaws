import Laws.Mesh
/-!
# A strip covers what its face covers

A strip runs zigzag over a convex face: 0 1 n-1 2 n-2 ... Each of its triangles cuts one corner off, first at the low end of
the row of corners, then at the high end, and so on. `within v a b` is the face that is left, with the corners a, a+1, ..., b.
-/
namespace X3D
/-- Corners in convex position, counterclockwise: any three of them, in order, turn left. -/
def Ordered (v : Nat → P) (n : Nat) : Prop := ∀ i j k, i < j → j < k → k < n → 0 < O (v i) (v j) (v k)
def within (v : Nat → P) (a b : Nat) (q : P) : Prop := (∀ i, a ≤ i → i < b → 0 ≤ O (v i) (v (i + 1)) q) ∧ 0 ≤ O (v b) (v a) q

theorem O_same (a b : P) : O a b a = 0 ∧ O a b b = 0 := by constructor <;> simp only [O] <;> grind

/-- Every corner lies to the left of every edge. -/
theorem corner_left {v n} (h : Ordered v n) (i x : Nat) (hi : i + 1 < n) (hx : x < n) : 0 ≤ O (v i) (v (i + 1)) (v x) := by
  by_cases h1 : x = i
  · subst h1; rw [(O_same _ _).1]; exact Rat.le_refl
  by_cases h2 : x = i + 1
  · subst h2; rw [(O_same _ _).2]; exact Rat.le_refl
  by_cases h3 : x < i
  · have := h x i (i + 1) h3 (by omega) hi; rw [O_turn] at this; grind
  · have := h i (i + 1) x (by omega) (by omega) hx; grind
theorem corner_left_last {v n} (h : Ordered v n) (a b x : Nat) (hb : b < n) (h1 : a ≤ x) (h2 : x ≤ b) : 0 ≤ O (v b) (v a) (v x) := by
  by_cases e1 : x = a
  · subst e1; rw [(O_same _ _).2]; exact Rat.le_refl
  by_cases e2 : x = b
  · subst e2; rw [(O_same _ _).1]; exact Rat.le_refl
  have := h a x b (by omega) (by omega) hb; rw [O_turn, O_turn] at this; grind

/-- What lies to the left of an edge at three corners lies to its left all over their triangle. -/
theorem left_all_over (a b c q s t : P) (f : 0 < O a b c) (ha : 0 ≤ O s t a) (hb : 0 ≤ O s t b) (hc : 0 ≤ O s t c)
    (h : inTriangle a b c q) : 0 ≤ O s t q := by
  obtain ⟨h1, h2, h3⟩ := h
  have w := weights a b c q s t
  have := Rat.mul_nonneg h2 ha; have := Rat.mul_nonneg h3 hb; have := Rat.mul_nonneg h1 hc
  by_cases neg : 0 ≤ O s t q
  · exact neg
  · exfalso; have := Rat.mul_pos f (show 0 < - O s t q by grind); grind

/-- A triangle between corners of the face lies inside the face. -/
theorem triangle_within {v n} (h : Ordered v n) (a b x y z : Nat) (hb : b < n) (hx : a ≤ x) (hxy : x < y) (hyz : y < z) (hz : z ≤ b)
    (q : P) (t : inTriangle (v x) (v y) (v z) q) : within v a b q := by
  have f := h x y z hxy hyz (by omega)
  constructor
  · intro i _ hi
    exact left_all_over _ _ _ q _ _ f (corner_left h i x (by omega) (by omega)) (corner_left h i y (by omega) (by omega)) (corner_left h i z (by omega) (by omega)) t
  · exact left_all_over _ _ _ q _ _ f (corner_left_last h a b x hb hx (by omega)) (corner_left_last h a b y hb (by omega) (by omega)) (corner_left_last h a b z hb (by omega) hz) t

/-- Cut the lowest corner off: a point is in the triangle or in the rest. -/
theorem cut_low {v} (a b : Nat) (hab : a < b) (q : P) (w : within v a b q) : inTriangle (v a) (v (a + 1)) (v b) q ∨ within v (a + 1) b q := by
  by_cases s : 0 ≤ O (v b) (v (a + 1)) q
  · exact .inr ⟨fun i h1 h2 => w.1 i (by omega) h2, s⟩
  · left; refine ⟨w.1 a (Nat.le_refl a) hab, ?_, w.2⟩; rw [O_flip]; grind
theorem cut_high {v} (a c : Nat) (hac : a < c + 1) (q : P) (w : within v a (c + 1) q) : inTriangle (v a) (v c) (v (c + 1)) q ∨ within v a c q := by
  by_cases s : 0 ≤ O (v c) (v a) q
  · exact .inr ⟨fun i h1 h2 => w.1 i h1 (by omega), s⟩
  · left; refine ⟨?_, w.1 c (by omega) (by omega), w.2⟩; rw [O_flip]; grind

theorem in_some_triangle {v} (q : P) : ∀ k a, within v a (a + 2 + k) q → ∃ x y z, a ≤ x ∧ x < y ∧ y < z ∧ z ≤ a + 2 + k ∧ inTriangle (v x) (v y) (v z) q := by
  intro k; induction k with
  | zero => intro a w; exact ⟨a, a + 1, a + 2, by omega, by omega, by omega, by omega, w.1 a (by omega) (by omega), w.1 (a + 1) (by omega) (by omega), w.2⟩
  | succ k ih =>
    intro a w
    rcases cut_low a _ (by omega) q w with t | r
    · exact ⟨a, a + 1, _, by omega, by omega, by omega, Nat.le_refl _, t⟩
    · have e : a + 2 + (k + 1) = a + 1 + 2 + k := by omega
      rw [e] at r; obtain ⟨x, y, z, h1, h2, h3, h4, t⟩ := ih (a + 1) r
      exact ⟨x, y, z, by omega, h2, h3, by omega, t⟩

/-- The triangles of the strip over the corners a, ..., a+2+k. `low` says at which end the next corner goes. -/
def zigzag (v : Nat → P) (q : P) : Nat → Bool → Nat → Prop
  | 0, _, a => inTriangle (v a) (v (a + 1)) (v (a + 2)) q
  | k + 1, true, a => inTriangle (v a) (v (a + 1)) (v (a + 2 + (k + 1))) q ∨ zigzag v q k false (a + 1)
  | k + 1, false, a => inTriangle (v a) (v (a + 2 + k)) (v (a + 2 + (k + 1))) q ∨ zigzag v q k true a

/-- Laws `as IndexedTriangleStripSet` and `as TriangleStripSet`, for a face with any number of corners. -/
theorem strip {v n} (h : Ordered v n) (q : P) : ∀ k low a, a + 2 + k < n → (within v a (a + 2 + k) q ↔ zigzag v q k low a) := by
  intro k; induction k with
  | zero =>
    intro low a _; constructor
    · intro w; exact ⟨w.1 a (by omega) (by omega), w.1 (a + 1) (by omega) (by omega), w.2⟩
    · intro t; exact triangle_within h a _ a (a + 1) (a + 2) (by omega) (by omega) (by omega) (by omega) (by omega) q t
  | succ k ih =>
    intro low a hn
    have rest : ∀ a', a ≤ a' → a' + 2 + k ≤ a + 2 + (k + 1) → within v a' (a' + 2 + k) q → within v a (a + 2 + (k + 1)) q := by
      intro a' h1 h2 w; obtain ⟨x, y, z, g1, g2, g3, g4, t⟩ := in_some_triangle q k a' w
      exact triangle_within h a _ x y z hn (by omega) g2 g3 (by omega) q t
    have e : a + 1 + 2 + k = a + 2 + (k + 1) := by omega
    cases low with
    | true =>
      simp only [zigzag]; rw [← ih false (a + 1) (by omega)]; constructor
      · intro w; rcases cut_low a _ (by omega) q w with t | r
        · exact .inl t
        · right; rw [e]; exact r
      · rintro (t | r)
        · exact triangle_within h a _ a (a + 1) _ hn (by omega) (by omega) (by omega) (by omega) q t
        · exact rest (a + 1) (by omega) (by omega) r
    | false =>
      simp only [zigzag]; rw [← ih true a (by omega)]; constructor
      · intro w; exact cut_high a (a + 2 + k) (by omega) q w
      · rintro (t | r)
        · exact triangle_within h a _ a (a + 2 + k) _ hn (by omega) (by omega) (by omega) (by omega) q t
        · exact rest a (by omega) (by omega) r

/-- `within` over all corners is the face itself. -/
theorem within_all (v : Nat → P) (m : Nat) (q : P) : covers v (m + 1) q ↔ within v 0 m q := by
  constructor
  · intro h; refine ⟨fun i _ hi => ?_, ?_⟩
    · have := h i (by omega); rwa [next, ite_eq_right (by omega)] at this
    · have := h m (by omega); rwa [next, ite_eq_left rfl] at this
  · intro w i hi; by_cases e : i = m
    · subst e; rw [next, ite_eq_left rfl]; exact w.2
    · rw [next, ite_eq_right (by omega)]; exact w.1 i (by omega) (by omega)
end X3D
