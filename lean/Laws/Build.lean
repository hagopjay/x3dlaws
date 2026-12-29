import Laws.Place
/-! # Laws of building: grouping, Switch, LOD, order, visibility, USE and prototypes -/
namespace X3D
variable {α : Type} [Lean.Grind.CommRing α]

/-- The seven laws `wrap in ...`: every one of these nodes only holds its children. -/
theorem wrap (m : Aff α) (n : Node α) : mean m (.group [n]) = mean m n := by simp only [mean, means_one]

theorem pick_at (m : Aff α) (a : List (Node α)) (n : Node α) (b : List (Node α)) : pickMean m a.length (a ++ n :: b) = mean m n := by
  induction a with
  | nil => simp [pickMean]
  | cons _ _ ih => simpa [pickMean] using ih
/-- Law `chosen child`. -/
theorem chosen_child (m : Aff α) (a : List (Node α)) (n : Node α) (b : List (Node α)) :
    mean m (.switch a.length (a ++ n :: b)) = mean m n := by
  simp only [mean]; rw [ite_eq_right (by omega)]; simpa using pick_at m a n b

theorem pick_beyond (m : Aff α) (ks : List (Node α)) : ∀ i, ks.length ≤ i → pickMean m i ks = [] := by
  induction ks with
  | nil => intro i _; simp [pickMean]
  | cons _ _ ih => intro i h; cases i with
    | zero => simp at h
    | succ j => simp only [pickMean]; exact ih j (by simpa using h)
/-- Law `no choice`: below zero, or past the last child. -/
theorem no_choice (m : Aff α) (w : Int) (ks : List (Node α)) (h : w < 0 ∨ (ks.length : Int) ≤ w) : mean m (.switch w ks) = [] := by
  simp only [mean]; split
  · rfl
  · exact pick_beyond m ks _ (by omega)

theorem means_append (m : Aff α) (a b : List (Node α)) : means m (a ++ b) = means m a ++ means m b := by
  induction a with
  | nil => simp [means]
  | cons _ _ ih => simp [means, ih]

/-- Law `hidden`: a hidden node beside others adds nothing. -/
theorem hidden (m : Aff α) (a b ks : List (Node α)) : means m (a ++ .hidden ks :: b) = means m (a ++ b) := by
  simp [means_append, means, mean]

/-- Law `order of siblings`: any order of the children gives the same faces, in another order. -/
theorem order_of_siblings (m : Aff α) {a b : List (Node α)} (h : a.Perm b) : (means m a).Perm (means m b) := by
  induction h with
  | nil => exact .refl _
  | cons _ _ ih => simpa only [means] using ih.append_left _
  | swap x y l => simp only [means, ← List.append_assoc]; exact List.perm_append_comm.append_right _
  | trans _ _ h1 h2 => exact h1.trans h2

/-- Clause 23.4.3: the level of an LOD is the number of ranges that the distance has passed. -/
def level (d : Rat) : List Rat → Nat
  | [] => 0
  | r :: rs => if d < r then 0 else level d rs + 1
def lod (d : Rat) (ranges : List Rat) (kids : List (Node α)) : Node α := .switch (level d ranges) kids
/-- Law `near level`. -/
theorem near_level (m : Aff α) (d r : Rat) (rs : List Rat) (n : Node α) (ks) (h : d < r) : mean m (lod d (r :: rs) (n :: ks)) = mean m n := by
  simp [lod, level, h, mean, pickMean]
theorem level_all (d : Rat) (rs : List Rat) (h : ∀ r ∈ rs, ¬ d < r) : level d rs = rs.length := by
  induction rs with
  | nil => rfl
  | cons r rs ih => simp only [level, List.length_cons]; rw [ite_eq_right (h r (by simp)), ih (fun q hq => h q (by simp [hq]))]
/-- Law `far level`. -/
theorem far_level (m : Aff α) (d : Rat) (rs : List Rat) (a : List (Node α)) (n : Node α) (hl : a.length = rs.length) (h : ∀ r ∈ rs, ¬ d < r) :
    mean m (lod d rs (a ++ [n])) = mean m n := by
  simp only [lod, level_all d rs h, ← hl]; exact chosen_child m a n []

/-- Laws `used twice`, `shared material`, `prototype` and `prototype field`. A name is looked up, and a prototype is
a function of its fields, so putting the body in place of the name is what the clause says. -/
def use (env : String → Node α) (name : String) : Node α := env name
theorem used_twice (m : Aff α) (env : String → Node α) (name : String) (n : Node α) (h : env name = n) : mean m (use env name) = mean m n := by rw [use, h]
def instance' {β : Type} (body : β → Node α) (field : β) : Node α := body field
theorem prototype_field (m : Aff α) (t : V α) (ks : List (Node α)) : mean m (instance' (moved · ks) t) = mean m (moved t ks) := rfl
end X3D
