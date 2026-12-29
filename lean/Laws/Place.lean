import Laws.Scene
/-! # Laws of place: Transform (10.4.4) and Viewpoint (23.4.6) -/
namespace X3D
variable {α : Type} [Lean.Grind.CommRing α]

/-- Two maps are the same when their twelve numbers are. -/
macro "numbers" : tactic => `(tactic|
  (apply Aff.eq <;> apply V.eq <;> simp only [Aff.after, Aff.at, dot, trs, turn, move, size, still, none', Turn.undo, Turn.flip, neg, zero, one, even, add] <;> grind))

theorem after_assoc (m n p : Aff α) : (m.after n).after p = m.after (n.after p) := by numbers
theorem after_still (m : Aff α) : m.after still = m := by numbers
theorem still_after (m : Aff α) : still.after m = m := by numbers
theorem at_after (m n : Aff α) (p : V α) : (m.after n).at p = m.at (n.at p) := by
  apply V.eq <;> simp only [Aff.after, Aff.at, dot] <;> grind

theorem means_one (m : Aff α) (n : Node α) : means m [n] = mean m n := by simp [means]

/-- Law `identity`. -/
theorem trs_default : trs (zero : V α) zero none' none' one = still := by numbers
theorem identity (m : Aff α) (n : Node α) : mean m (.transform zero zero none' none' one [n]) = mean m n := by
  simp only [mean, trs_default, after_still, means_one]

/-- Shorthands: a Transform with one field set. -/
def moved (t : V α) (ks : List (Node α)) : Node α := .transform t zero none' none' one ks
def turned (r : Turn α) (ks : List (Node α)) : Node α := .transform zero zero r none' one ks
def sized (s : V α) (ks : List (Node α)) : Node α := .transform zero zero none' none' s ks

theorem trs_moved (t : V α) : trs t zero none' none' one = move t := by numbers
theorem trs_turned (r : Turn α) : trs zero zero r none' one = turn r := by numbers
theorem trs_sized (s : V α) : trs zero zero none' none' s = size s := by numbers
theorem mean_moved (m : Aff α) (t : V α) (ks) : mean m (moved t ks) = means (m.after (move t)) ks := by simp only [moved, mean, trs_moved]
theorem mean_turned (m : Aff α) (r : Turn α) (ks) : mean m (turned r ks) = means (m.after (turn r)) ks := by simp only [turned, mean, trs_turned]
theorem mean_sized (m : Aff α) (s : V α) (ks) : mean m (sized s ks) = means (m.after (size s)) ks := by simp only [sized, mean, trs_sized]

/-- Law `seven factors`: one Transform is seven simple ones. -/
theorem seven_factors (m : Aff α) (t c : V α) (r sr : Turn α) (s : V α) (ks : List (Node α)) :
    mean m (.transform t c r sr s ks)
      = mean m (moved t [moved c [turned r [turned sr [sized s [turned sr.undo [moved (neg c) ks]]]]]]) := by
  simp only [mean_moved, mean_turned, mean_sized, means_one, mean, trs, after_assoc]

/-- Law `scale axes`. -/
theorem trs_scale_axes (sr : Turn α) (s : V α) : trs zero zero none' sr s = (turn sr).after ((size s).after (turn sr.undo)) := by numbers
theorem scale_axes (m : Aff α) (sr : Turn α) (s : V α) (ks : List (Node α)) :
    mean m (.transform zero zero none' sr s ks) = mean m (turned sr [sized s [turned sr.undo ks]]) := by
  simp only [mean_turned, mean_sized, means_one, mean, trs_scale_axes, after_assoc]

/-- Law `center`. -/
theorem move_move (t c : V α) : (move t).after (move c) = move (add t c) := by numbers
theorem move_zero : move (zero : V α) = still := by numbers
theorem neg_zero : neg (zero : V α) = zero := by apply V.eq <;> simp only [neg, zero] <;> grind
theorem trs_center (t c : V α) (r sr : Turn α) (s : V α) : trs t c r sr s = (trs (add t c) zero r sr s).after (move (neg c)) := by
  simp only [trs, neg_zero, move_zero, after_still, still_after, after_assoc]; rw [← after_assoc (move t), move_move]
theorem center (m : Aff α) (t c : V α) (r sr : Turn α) (s : V α) (ks : List (Node α)) :
    mean m (.transform t c r sr s ks) = mean m (.transform (add t c) zero r sr s [moved (neg c) ks]) := by
  simp only [mean_moved, means_one, mean, after_assoc]; rw [trs_center]

/-- Law `opposite axis`. -/
theorem turn_flip (r : Turn α) : turn r.flip = turn r := by numbers
theorem opposite_axis (m : Aff α) (t c : V α) (r sr : Turn α) (s : V α) (ks : List (Node α)) :
    mean m (.transform t c r.flip sr s ks) = mean m (.transform t c r sr s ks) := by
  simp only [mean, trs, turn_flip]

/-- Law `full turn`, for any cosine and sine that repeat. -/
theorem full_turn (cos sin : α → α) (τ : α) (hc : ∀ a, cos (a + τ) = cos a) (hs : ∀ a, sin (a + τ) = sin a)
    (m : Aff α) (t c u : V α) (a : α) (sr : Turn α) (s : V α) (ks : List (Node α)) :
    mean m (.transform t c ⟨u, cos (a + τ), sin (a + τ)⟩ sr s ks) = mean m (.transform t c ⟨u, cos a, sin a⟩ sr s ks) := by
  rw [hc, hs]

/-- A real turn: a unit axis, and a point on the unit circle. -/
def Turn.Real (r : Turn α) : Prop := r.u.x * r.u.x + r.u.y * r.u.y + r.u.z * r.u.z = 1 ∧ r.cos * r.cos + r.sin * r.sin = 1

theorem turn_undo (r : Turn α) (h : r.Real) : (turn r).after (turn r.undo) = still := by
  obtain ⟨h1, h2⟩ := h; numbers
theorem size_even_comm (k : α) (r : Turn α) : (turn r).after ((size (even k)).after (turn r.undo)) = (size (even k)).after ((turn r).after (turn r.undo)) := by numbers

/-- Law `even scale`. -/
theorem even_scale (m : Aff α) (t c : V α) (r sr sr' : Turn α) (h : sr.Real) (h' : sr'.Real) (k : α) (ks : List (Node α)) :
    mean m (.transform t c r sr (even k) ks) = mean m (.transform t c r sr' (even k) ks) := by
  have key : ∀ q : Turn α, q.Real → ∀ n : Aff α, (turn q).after ((size (even k)).after ((turn q.undo).after n)) = (size (even k)).after n := by
    intro q hq n
    rw [← after_assoc (size (even k)), ← after_assoc (turn q), size_even_comm, turn_undo q hq, after_still]
  simp only [mean, trs, key sr h, key sr' h']

/-- Law `half turn`: a half turn has cosine -1 and sine 0. -/
theorem half_turn_z (m : Aff α) (ks : List (Node α)) : mean m (turned ⟨⟨0, 0, 1⟩, -1, 0⟩ ks) = mean m (sized ⟨-1, -1, 1⟩ ks) := by
  rw [mean_turned, mean_sized]; congr 1; congr 1; numbers
theorem half_turn_y (m : Aff α) (ks : List (Node α)) : mean m (turned ⟨⟨0, 1, 0⟩, -1, 0⟩ ks) = mean m (sized ⟨-1, 1, -1⟩ ks) := by
  rw [mean_turned, mean_sized]; congr 1; congr 1; numbers
theorem half_turn_x (m : Aff α) (ks : List (Node α)) : mean m (turned ⟨⟨1, 0, 0⟩, -1, 0⟩ ks) = mean m (sized ⟨1, -1, -1⟩ ks) := by
  rw [mean_turned, mean_sized]; congr 1; congr 1; numbers

/-- Law `nested moves`. -/
theorem trs_nested (d t c : V α) (r sr : Turn α) (s : V α) : (move d).after (trs t c r sr s) = trs (add d t) c r sr s := by
  simp only [trs]; rw [← after_assoc, move_move]
theorem nested_moves (m : Aff α) (d t c : V α) (r sr : Turn α) (s : V α) (ks : List (Node α)) :
    mean m (moved d [.transform t c r sr s ks]) = mean m (.transform (add d t) c r sr s ks) := by
  simp only [mean_moved, means_one, mean, after_assoc, trs_nested]

/-- Law `move the points`. -/
theorem move_the_points (m : Aff α) (t c : V α) (r sr : Turn α) (s : V α) (k : Nat) (fs : List (List (V α))) :
    mean m (.transform t c r sr s [.shape k fs]) = mean m (.shape k (fs.map (·.map (trs t c r sr s).at))) := by
  simp only [mean, means_one, List.map_map]
  apply List.map_congr_left; intro f _
  simp only [Function.comp, List.map_map, Prod.mk.injEq, true_and]
  apply List.map_congr_left; intro p _
  simp only [Function.comp, at_after]

/-- Laws `camera and world` and `camera carried`: a camera shows the scene through the inverse of its own place,
so a map `w` on both cancels. -/
theorem camera_and_world (w w' v v' s : Aff α) (hw : w'.after w = still) :
    (v'.after w').after (w.after s) = v'.after s := by
  rw [after_assoc, ← after_assoc w', hw, still_after]
end X3D
