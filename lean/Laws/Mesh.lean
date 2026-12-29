import Laws.Scene
/-!
# Laws of meshes: a convex face is its fan of triangles

A flat face seen by a camera is a polygon in the picture. `O a b q` is twice the signed area of the triangle a b q: it is
positive when q lies to the left of the line from a to b. A convex face covers the points that lie to the left of every edge.
-/
namespace X3D
structure P where
  x : Rat
  y : Rat
def O (a b q : P) : Rat := (b.x - a.x) * (q.y - a.y) - (b.y - a.y) * (q.x - a.x)

theorem O_turn (a b c : P) : O a b c = O b c a := by simp only [O]; grind
theorem O_flip (a b q : P) : O b a q = - O a b q := by simp only [O]; grind
/-- q is the weighted mean of a, b and c, so its side of any line is the weighted mean of their sides. -/
theorem weights (a b c q s t : P) : O a b c * O s t q = O b c q * O s t a + O c a q * O s t b + O a b q * O s t c := by simp only [O]; grind

def inTriangle (a b c q : P) : Prop := 0 ≤ O a b q ∧ 0 ≤ O b c q ∧ 0 ≤ O c a q

def next (n i : Nat) : Nat := if i + 1 = n then 0 else i + 1
/-- The face with corners v 0, ..., v (n-1). -/
def covers (v : Nat → P) (n : Nat) (q : P) : Prop := ∀ i, i < n → 0 ≤ O (v i) (v (next n i)) q
/-- Convex, corners counter-clockwise, and no triangle of the fan is flat. -/
structure Convex (v : Nat → P) (n : Nat) : Prop where
  left : ∀ i j, i < n → j < n → 0 ≤ O (v i) (v (next n i)) (v j)
  fat : ∀ i, 1 ≤ i → i + 1 < n → 0 < O (v 0) (v i) (v (i + 1))

/-- Somewhere along the fan the point changes sides. -/
theorem change (g : Nat → Rat) (k : Nat) : ∀ m, 1 ≤ m → 0 ≤ g m → g (m + k) ≤ 0 → 0 < k → ∃ i, m ≤ i ∧ i < m + k ∧ 0 ≤ g i ∧ g (i + 1) ≤ 0 := by
  induction k with
  | zero => intro m _ _ _ h; omega
  | succ k ih =>
    intro m hm h0 h1 _
    by_cases h : g (m + 1) ≤ 0
    · exact ⟨m, by omega, by omega, h0, h⟩
    · have hk : 0 < k := by
        rcases Nat.eq_zero_or_pos k with e | e
        · subst e; exact absurd h1 h
        · exact e
      have e : m + 1 + k = m + (k + 1) := by omega
      have h2 : g (m + 1 + k) ≤ 0 := by rw [e]; exact h1
      obtain ⟨i, a, b, c, d⟩ := ih (m + 1) (by omega) (by grind) h2 hk
      exact ⟨i, by omega, by omega, c, d⟩

/-- **The fan theorem.** A convex face with any number of corners covers exactly the points of its fan of triangles. The
laws `as IndexedTriangleSet`, `as TriangleSet`, `as IndexedTriangleFanSet` and `as TriangleFanSet` rest on it. -/
theorem fan (v : Nat → P) (n : Nat) (hn : 3 ≤ n) (hv : Convex v n) (q : P) :
    covers v n q ↔ ∃ i, 1 ≤ i ∧ i + 1 < n ∧ inTriangle (v 0) (v i) (v (i + 1)) q := by
  constructor
  · intro h
    have h1 : 0 ≤ O (v 0) (v 1) q := by have := h 0 (by omega); rwa [next, ite_eq_right (by omega)] at this
    have h2 : O (v 0) (v (n - 1)) q ≤ 0 := by
      have := h (n - 1) (by omega); rw [next, ite_eq_left (by omega), O_flip] at this; grind
    have e : 1 + (n - 2) = n - 1 := by omega
    have h3 : O (v 0) (v (1 + (n - 2))) q ≤ 0 := by rw [e]; exact h2
    obtain ⟨i, a, b, c, d⟩ := change (fun i => O (v 0) (v i) q) (n - 2) 1 (by omega) h1 h3 (by omega)
    refine ⟨i, a, by omega, c, ?_, ?_⟩
    · have := h i (by omega); rwa [next, ite_eq_right (by omega)] at this
    · rw [O_flip]; grind
  · rintro ⟨i, hi, hin, ha, hb, hc⟩ j hj
    have w := weights (v 0) (v i) (v (i + 1)) q (v j) (v (next n j))
    have f := hv.fat i hi hin
    have p0 := Rat.mul_nonneg hb (hv.left j 0 hj (by omega))
    have p1 := Rat.mul_nonneg hc (hv.left j i hj (by omega))
    have p2 := Rat.mul_nonneg ha (hv.left j (i + 1) hj hin)
    have tot : 0 ≤ O (v 0) (v i) (v (i + 1)) * O (v j) (v (next n j)) q := by rw [w]; grind
    by_cases neg : 0 ≤ O (v j) (v (next n j)) q
    · exact neg
    · exfalso
      have := Rat.mul_pos f (show 0 < - O (v j) (v (next n j)) q by grind)
      grind

/-- Law `first corner`: starting one corner later lists the same edges. -/
theorem first_corner (v : Nat → P) (n : Nat) (q : P) (hn : 0 < n) :
    covers (fun i => v (next n i)) n q ↔ covers v n q := by
  have hnext : ∀ i, i < n → next n i < n := by intro i hi; unfold next; split <;> omega
  constructor
  · intro h i hi
    by_cases h0 : i = 0
    · subst h0; have := h (n - 1) (by omega); simp only at this
      have e : next n (n - 1) = 0 := by unfold next; rw [ite_eq_left (by omega)]
      rwa [e] at this
    · have := h (i - 1) (by omega); simp only at this
      have e : next n (i - 1) = i := by unfold next; rw [ite_eq_right (by omega)]; omega
      rwa [e] at this
  · intro h i hi; exact h _ (hnext i hi)

/-- Laws `other side` and `two-sided`: the corners backwards turn every sign, so the back becomes the front. -/
theorem backwards (a b c q : P) : inTriangle c b a q ↔ (O a b q ≤ 0 ∧ O b c q ≤ 0 ∧ O c a q ≤ 0) := by
  simp only [inTriangle, O_flip b c, O_flip a b, O_flip c a]; constructor <;> (rintro ⟨h1, h2, h3⟩; refine ⟨?_, ?_, ?_⟩ <;> grind)
end X3D
