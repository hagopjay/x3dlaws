/-
What happens in one moment, and what a clock says.

A picture law compares two still scenes. These are laws for scenes that move: a cascade of events along ROUTEs, which the standard puts
into a single timestamp (19775-1 4.4.8), and the TimeSensor, whose fraction is a function of the time alone (8.4.1).
-/
namespace Beat

/-! ## One moment: events along routes -/
section Cascade
variable {P : Type} [DecidableEq P]

/-- Where the ROUTEs out of `p` lead. -/
def out (R : List (P × P)) (p : P) : List P := (R.filter (fun r => r.1 = p)).map (·.2)

theorem mem_out {R : List (P × P)} {p q : P} : q ∈ out R p ↔ (p, q) ∈ R := by
  simp only [out, List.mem_map, List.mem_filter, decide_eq_true_eq, Prod.exists]
  exact ⟨fun ⟨a, b, ⟨h, h'⟩, e⟩ => by subst h'; subst e; exact h, fun h => ⟨p, q, ⟨h, rfl⟩, rfl⟩⟩

/-- Routes whose start has not sent anything yet. -/
def waiting (R : List (P × P)) (sent : List P) : Nat := (R.filter (fun r => r.1 ∉ sent)).length

theorem waiting_le (R : List (P × P)) (sent : List P) (p : P) : waiting R (p :: sent) ≤ waiting R sent := by
  unfold waiting; induction R with
  | nil => simp
  | cons r R ih => simp only [List.filter_cons]; split <;> split <;> simp_all <;> omega

theorem waiting_lt (R : List (P × P)) (sent : List P) (p : P) (h : p ∉ sent) (o : out R p ≠ []) :
    waiting R (p :: sent) < waiting R sent := by
  unfold waiting; induction R with
  | nil => simp [out] at o
  | cons r R ih =>
    have le := waiting_le R sent p; unfold waiting at le
    by_cases e : r.1 = p
    · simp only [List.filter_cons]; simp_all; omega
    · have o' : out R p ≠ [] := by simpa [out, List.filter_cons, e] using o
      have := ih o'; simp only [List.filter_cons]; split <;> split <;> simp_all

/-- The cascade: take the next event, let its field send once in this timestamp, put what it causes at the end of the queue.
That Lean accepts this definition is already a law: a cascade ends, whatever loops the ROUTEs make (4.4.8.4). -/
def run (R : List (P × P)) (sent : List P) : List P → List P
  | [] => sent
  | p :: q => if p ∈ sent then run R sent q else run R (p :: sent) (q ++ out R p)
termination_by q => (waiting R sent, q.length)
decreasing_by
  · exact Prod.Lex.right _ (by simp)
  · rename_i h
    by_cases o : out R p = []
    · rcases Nat.lt_or_eq_of_le (waiting_le R sent p) with l | l
      · exact Prod.Lex.left _ _ l
      · rw [l, o]; exact Prod.Lex.right _ (by simp)
    · exact Prod.Lex.left _ _ (waiting_lt R sent p h o)

/-- Law `at most once`: no field sends twice in one timestamp (4.4.8.3). -/
theorem at_most_once (R : List (P × P)) (sent queue : List P) (h : sent.Nodup) : (run R sent queue).Nodup := by
  fun_induction run R sent queue with
  | case1 => exact h
  | case2 _ _ _ _ ih => exact ih h
  | case3 _ _ _ n ih => exact ih (List.nodup_cons.2 ⟨n, h⟩)

/-- What an event can reach. -/
inductive Reach (R : List (P × P)) (s : P) : P → Prop
  | here : Reach R s s
  | along {p q} : Reach R s p → (p, q) ∈ R → Reach R s q

theorem run_sound (R : List (P × P)) (s : P) (sent queue : List P) (h : ∀ p ∈ sent, Reach R s p) (h' : ∀ p ∈ queue, Reach R s p) :
    ∀ p ∈ run R sent queue, Reach R s p := by
  fun_induction run R sent queue with
  | case1 => exact h
  | case2 _ _ _ _ ih => exact ih h (fun p hp => h' p (by simp [hp]))
  | case3 _ p _ _ ih =>
    refine ih (fun x hx => ?_) (fun x hx => ?_)
    · rcases List.mem_cons.1 hx with e | e
      · exact e ▸ h' p (by simp)
      · exact h x e
    · rcases List.mem_append.1 hx with e | e
      · exact h' x (by simp [e])
      · exact .along (h' p (by simp)) (mem_out.1 e)

theorem run_closed (R : List (P × P)) (sent queue : List P) (h : ∀ p ∈ sent, ∀ q, (p, q) ∈ R → q ∈ sent ∨ q ∈ queue) :
    (∀ p ∈ sent, p ∈ run R sent queue) ∧ (∀ p ∈ queue, p ∈ run R sent queue) ∧
    (∀ p ∈ run R sent queue, ∀ q, (p, q) ∈ R → q ∈ run R sent queue) := by
  fun_induction run R sent queue with
  | case1 => exact ⟨fun _ h => h, by simp, fun p hp q r => by simpa using h p hp q r⟩
  | case2 _ p _ m ih =>
    have ⟨a, b, c⟩ := ih (fun x hx y r => by
      rcases h x hx y r with e | e
      · exact .inl e
      · rcases List.mem_cons.1 e with e | e
        · exact .inl (e ▸ m)
        · exact .inr e)
    exact ⟨a, fun x hx => (List.mem_cons.1 hx).elim (fun e => e ▸ a p m) (b x), c⟩
  | case3 _ p _ _ ih =>
    have ⟨a, b, c⟩ := ih (fun x hx y r => by
      rcases List.mem_cons.1 hx with e | e
      · exact .inr (List.mem_append.2 (.inr (mem_out.2 (e ▸ r))))
      · rcases h x e y r with e | e
        · exact .inl (by simp [e])
        · rcases List.mem_cons.1 e with e | e
          · exact .inl (by simp [e])
          · exact .inr (List.mem_append.2 (.inl e)))
    exact ⟨fun x hx => a x (by simp [hx]), fun x hx => (List.mem_cons.1 hx).elim (fun e => a x (by simp [e])) (fun e => b x (List.mem_append.2 (.inl e))), c⟩

/-- Law `nothing is lost, nothing is made up`: the cascade reaches exactly the fields that the ROUTEs connect to its start. -/
theorem reaches (R : List (P × P)) (s p : P) : p ∈ run R [] [s] ↔ Reach R s p := by
  constructor
  · exact run_sound R s [] [s] (by simp) (by simp [Reach.here]) p
  · intro h; have ⟨_, b, c⟩ := run_closed R [] [s] (by simp)
    induction h with
    | here => exact b s (by simp)
    | along _ r ih => exact c _ ih _ r

omit [DecidableEq P] in
theorem Reach.mono {R R' : List (P × P)} (h : ∀ r ∈ R, r ∈ R') {s p : P} (r : Reach R s p) : Reach R' s p := by
  induction r with
  | here => exact .here
  | along _ m ih => exact .along ih (h _ m)

/-- Laws `the order of the routes` and `the same route twice`: only which ROUTEs there are counts, not their order and not how often each is written. -/
theorem order_and_repeats (R R' : List (P × P)) (h : ∀ r, r ∈ R ↔ r ∈ R') (s p : P) : p ∈ run R [] [s] ↔ p ∈ run R' [] [s] := by
  rw [reaches, reaches]; exact ⟨Reach.mono fun r => (h r).1, Reach.mono fun r => (h r).2⟩

/-- Law `nothing comes of nothing`: a field that no ROUTE enters is silent unless it is the one that began. -/
theorem silence (R : List (P × P)) (s p : P) (h : ∀ q, (q, p) ∉ R) (n : p ≠ s) : p ∉ run R [] [s] := by
  rw [reaches]; intro r; cases r with
  | here => exact n rfl
  | along _ m => exact h _ m
end Cascade

/-! ## An event on its way -/

/-- An event: what it says and the moment it belongs to. A node may change what it says; the moment stays (4.4.8.3). -/
def hop {A B : Type} (f : A → B) (e : A × Rat) : B × Rat := (f e.1, e.2)
/-- Law `twelve steps in no time`, for any number of nodes in a row. -/
theorem no_time {A : Type} (fs : List (A → A)) (e : A × Rat) : (fs.foldl (fun e f => hop f e) e).2 = e.2 := by
  induction fs generalizing e with
  | nil => rfl
  | cons f _ ih => exact ih (hop f e)
/-- Laws `a script that only passes on` and `five scripts in a row`. -/
theorem passes_on {A : Type} (n : Nat) (e : A × Rat) : ((List.replicate n (id : A → A)).foldl (fun e f => hop f e) e) = e := by
  induction n with
  | zero => rfl
  | succ n ih => simpa [List.replicate_succ, hop] using ih
/-- Law `not not`. -/
theorem not_not (b : Bool) : (!(!b)) = b := by simp
/-- A toggle after `n` presses. -/
def turn (b : Bool) : Nat → Bool
  | 0 => b
  | n + 1 => !(turn b n)
/-- Why a ROUTE heard twice is not a small mistake: two presses are none. -/
theorem heard_twice (b : Bool) (n : Nat) : turn b (2 * n) = b := by
  induction n with
  | zero => rfl
  | succ n ih => show (!(!(turn b (2 * n)))) = b; simp [ih]
/-- Law `next, next, next`: as many presses as the list is long lead back to the same place. -/
theorem round_the_list (len n : Nat) : (n + len) % len = n % len := by simp

/-! ## The clock -/

/-- The part of a number after the point. -/
def part (x : Rat) : Rat := x - (x.floor : Rat)
/-- fraction_changed of a TimeSensor inside a cycle: the whole of it depends on the time alone, never on when the frames come. -/
def fraction (start cycle t : Rat) : Rat := part ((t - start) / cycle)
/-- cycleTime: the moment at which the cycle around `t` began. -/
def began (start cycle t : Rat) : Rat := start + cycle * (((t - start) / cycle).floor : Rat)

theorem floor_add_int (x : Rat) (n : Int) : (x + (n : Rat)).floor = x.floor + n := by
  apply Int.le_antisymm
  · have : ((x + (n : Rat)).floor - n : Int) ≤ x.floor := Rat.le_floor_iff.2 (by have := Rat.floor_le (a := x + n); push_cast; grind)
    omega
  · exact Rat.le_floor_iff.2 (by have := Rat.floor_le (a := x); push_cast; grind)
theorem part_add_int (x : Rat) (n : Int) : part (x + n) = part x := by simp only [part, floor_add_int]; push_cast; grind

/-- Law `one whole cycle earlier`, for any number of cycles. -/
theorem whole_cycles (s c t : Rat) (n : Int) (h : c ≠ 0) : fraction (s - n * c) c t = fraction s c t := by
  have : (t - (s - n * c)) / c = (t - s) / c + n := by grind
  simp only [fraction, this, part_add_int]
/-- Law `half the speed, keys squeezed`: twice the fraction of a clock with cycle 2c, taken round, is the fraction of the clock with cycle c. -/
theorem half_speed (s c t : Rat) (h : c ≠ 0) : part (2 * fraction s (2 * c) t) = fraction s c t := by
  have e : 2 * fraction s (2 * c) t = (t - s) / c + ((-2 * ((t - s) / (2 * c)).floor : Int) : Rat) := by
    simp only [fraction, part]; push_cast; grind
  rw [e, part_add_int]; rfl
/-- Law `a clock started by a clock`: started at the cycleTime of another clock with the same cycle, a clock has the same fraction at every
moment of that cycle, whichever frame noticed the start. -/
theorem keeps_step (s c t : Rat) (h : c ≠ 0) : (t - began s c t) / c = fraction s c t := by
  simp only [began, fraction, part]; grind
/-- Every frame of a cycle finds the same beginning. -/
theorem same_beginning (s c t u : Rat) (h : ((t - s) / c).floor = ((u - s) / c).floor) : began s c t = began s c u := by simp only [began, h]
/-- Started at the time of the frame that noticed, it is late by exactly the time that frame took to come. -/
theorem late_by (b w c t : Rat) : (t - b) / c - (t - (b + w)) / c = w / c := by grind
/-- And lateness adds up: a chain of clocks started that way is late by the sum. -/
theorem adds_up (b : Rat) (ws : List Rat) : ws.foldl (· + ·) b - b = ws.foldl (· + ·) 0 := by
  suffices ∀ a, ws.foldl (· + ·) (a + b) = ws.foldl (· + ·) a + b by have := this 0; grind
  intro a; induction ws generalizing a with
  | nil => rfl
  | cons w ws ih => simp only [List.foldl_cons]; rw [show a + b + w = (a + w) + b by grind]; exact ih _
/-- Law `a change of speed`: with the origin moved to `now − k·new`, where `k` is the number of cycles so far, the place in the cycle is kept … -/
theorem keeps_place (o c d now : Rat) (h' : d ≠ 0) :
    fraction (now - (now - o) / c * d) d now = fraction o c now := by
  have : (now - (now - (now - o) / c * d)) / d = (now - o) / c := by grind
  simp only [fraction, this]
/-- … and from then on it runs at the new speed. -/
theorem new_speed (d now t : Rat) (k : Rat) (h : d ≠ 0) : (t - (now - k * d)) / d = k + (t - now) / d := by grind
/-- Law `pause, then go on`: with the start moved by the length of the pause, the clock after the pause says what it would have said that much earlier. -/
theorem after_a_pause (s c t p : Rat) : fraction (s + p) c t = fraction s c (t - p) := by
  have : t - (s + p) = t - p - s := by grind
  simp only [fraction, this]

/-! ## Followers and fingers -/

/-- One frame of a damper: the distance to the goal shrinks by the factor `a` (which is e^(−Δt/τ)). -/
def damp (a goal x : Rat) : Rat := goal + (x - goal) * a
/-- Law `any number of frames`: two frames with the factors of their lengths are one frame with the product, the factor of the whole. -/
theorem frames_do_not_matter (a b goal x : Rat) : damp b goal (damp a goal x) = damp (a * b) goal x := by simp only [damp]; grind
/-- Law `no delay is no change`: tau 0 has the factor 0. -/
theorem no_delay (goal x : Rat) : damp 0 goal x = goal := by simp only [damp]; grind

/-- minPosition and maxPosition. -/
def hold (lo hi x : Rat) : Rat := if x < lo then lo else if hi < x then hi else x
/-- Law `only so far`. -/
theorem inside (lo hi x : Rat) (h : lo ≤ hi) : lo ≤ hold lo hi x ∧ hold lo hi x ≤ hi := by unfold hold; split <;> (try split) <;> grind
theorem hold_inside (lo hi x : Rat) (h : lo ≤ x) (h' : x ≤ hi) : hold lo hi x = x := by unfold hold; rw [ite_eq_right (by grind), ite_eq_right (by grind)]
/-- Law `two drags add up`: with autoOffset each drag begins at the place where the one before ended, so the place is the sum of all of them. -/
theorem drags_add_up (offset : Rat) (drags : List Rat) : drags.foldl (fun o d => o + d) offset = offset + drags.foldl (fun o d => o + d) 0 := by
  have := adds_up offset drags; grind
end Beat
