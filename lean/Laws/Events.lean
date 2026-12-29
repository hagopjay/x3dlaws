import Laws.Build
/-! # Laws of events: interpolators (19.2.3), sequencers (30.4) and the clock (8.2.4, 8.4.1) -/
namespace X3D
def lerp (a b : V Rat) (t : Rat) : V Rat := ⟨a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t⟩
/-- What an interpolator sends for the fraction `f`. -/
def play (f : Rat) : List (Rat × V Rat) → V Rat
  | [] => zero
  | [(_, v)] => v
  | (k, v) :: (k', v') :: r => if f ≤ k then v else if f < k' then lerp v v' ((f - k) / (k' - k)) else play f ((k', v') :: r)

theorem lerp_zero (a b : V Rat) : lerp a b 0 = a := by apply V.eq <;> simp only [lerp] <;> grind
/-- Law `before the first key`. -/
theorem before_first (f k : Rat) (v : V Rat) (r) (h : f ≤ k) : play f ((k, v) :: r) = v := by
  cases r with
  | nil => rfl
  | cons p _ => obtain ⟨_, _⟩ := p; simp [play, h]
/-- Law `between keys`, for the pair of keys around the fraction. -/
theorem between (f k k' : Rat) (v v' : V Rat) (r) (h : k < f) (h' : f < k') :
    play f ((k, v) :: (k', v') :: r) = lerp v v' ((f - k) / (k' - k)) := by simp only [play]; rw [ite_eq_right (by grind), ite_eq_left h']
/-- Keys already passed do not matter. -/
theorem passed (f k k' : Rat) (v v' : V Rat) (r) (h : k < f) (h' : k' ≤ f) :
    play f ((k, v) :: (k', v') :: r) = play f ((k', v') :: r) := by simp only [play]; rw [ite_eq_right (by grind), ite_eq_right (by grind)]
/-- Law `on a key`. -/
theorem on_a_key (k k' : Rat) (v v' : V Rat) (r) (h : k < k') : play k' ((k, v) :: (k', v') :: r) = v' := by
  rw [passed k' k k' v v' r h (by grind)]; exact before_first _ _ _ _ (by grind)
/-- Law `after the last key`. -/
theorem after_last (f k : Rat) (v : V Rat) (r : List (Rat × V Rat)) (hr : ∀ p ∈ r, p.1 < f) (hk : k < f) :
    play f (r ++ [(k, v)]) = v := by
  induction r with
  | nil => rfl
  | cons p r ih =>
    obtain ⟨a, b⟩ := p
    have ha : a < f := hr (a, b) (by simp)
    have ih' := ih (fun q hq => hr q (by simp [hq]))
    cases r with
    | nil => simp only [List.nil_append, List.cons_append]; rw [passed f a k b v [] ha (by grind)]; rfl
    | cons q r => obtain ⟨c, d⟩ := q; simp only [List.cons_append] at ih' ⊢; rw [passed f a c b d _ ha (by have := hr (c, d) (by simp); grind)]; exact ih'
/-- Law `one key more`: a key put on the line between two others changes nothing. -/
theorem one_key_more (f k m k' : Rat) (v v' : V Rat) (r) (h1 : k < m) (h2 : m < k') :
    play f ((k, v) :: (m, lerp v v' ((m - k) / (k' - k))) :: (k', v') :: r) = play f ((k, v) :: (k', v') :: r) := by
  have hd : k' - k ≠ 0 := by grind
  have hm : m - k ≠ 0 := by grind
  have hn : k' - m ≠ 0 := by grind
  by_cases c0 : f ≤ k
  · rw [before_first f k v _ c0, before_first f k v _ c0]
  · have c0' : k < f := by grind
    by_cases c1 : f < m
    · rw [between f k m v _ _ c0' c1, between f k k' v v' _ c0' (by grind)]
      apply V.eq <;> simp only [lerp] <;> grind
    · rw [passed f k m v _ _ c0' (by grind)]
      by_cases c2 : f < k'
      · rw [between f k k' v v' _ c0' c2]
        by_cases c3 : f ≤ m
        · have : f = m := by grind
          subst this; rw [before_first _ _ _ _ (by grind)]
        · rw [between f m k' _ v' _ (by grind) c2]
          apply V.eq <;> simp only [lerp] <;> grind
      · rw [passed f m k' _ v' _ (by grind) (by grind), passed f k k' v v' _ c0' (by grind)]
/-- Law `no ease`: with no easing the straight middle part is the whole curve (19.4.4). -/
def ease (out into s : Rat) : Rat :=
  let S := out + into; let t := 1 / (2 - S)
  if s < out then t / out * s * s else if s ≤ 1 - into then t * (2 * s - out) else 1 - t / into * (1 - s) * (1 - s)
theorem no_ease (s : Rat) (h0 : 0 ≤ s) (h1 : s ≤ 1) : ease 0 0 s = s := by
  simp only [ease]; rw [ite_eq_right (by grind), ite_eq_left (by grind)]; grind
/-- A sequencer sends the value of the last key passed (30.2.2). -/
def step (f : Rat) : List (Rat × Int) → Int
  | [] => 0
  | [(_, v)] => v
  | (_, v) :: (k', v') :: r => if f < k' then v else step f ((k', v') :: r)
/-- Law `driven switch`. -/
theorem driven_switch {α : Type} [Lean.Grind.CommRing α] (m : Aff α) (f k k' k'' : Rat) (a n b : Node α) (h1 : ¬ f < k') (h2 : f < k'') :
    mean m (.switch (step f [(k, 2), (k', 1), (k'', 0)]) [a, n, b]) = mean m n := by
  simp only [step]; rw [ite_eq_right h1, ite_eq_left h2]; exact chosen_child m [a] n [b]
/-- When a TimeSensor runs. It starts only at a startTime that is still ahead, or if it loops. -/
def runs (enabled loop : Bool) (start cycle now : Rat) : Bool := enabled && decide (start ≤ now) && (loop || decide (now < start + cycle))
/-- Laws `clock switched off` and `clock long over`. -/
theorem clock_off (loop start cycle now) : runs false loop start cycle now = false := rfl
theorem clock_over (e : Bool) (start cycle now : Rat) (h : start + cycle ≤ now) : runs e false start cycle now = false := by
  simp only [runs]; have : ¬ now < start + cycle := by grind
  simp [this]
end X3D
