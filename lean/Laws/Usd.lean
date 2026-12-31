/-! # Laws of USD composition (AOUSD Core Specification 1.0.1)

What a prim finally says is a question about lists: which opinions there are, and which one is strongest. This file holds a
small model of that, and the laws that `usd/laws.py` turns into pairs of files. A far larger model of the whole
specification exists: `lighttransport/usdspec-conformance`. This one only has what the laws need. -/
namespace Usd

/-! ## Opinions and layers (10.3.1, 12.3) -/
/-- An opinion is a value or a block. -/
inductive Op (V : Type) where
  | set (v : V)
  | block
/-- A layer says something, or nothing, about each place. A place is a prim, a field and, for dictionaries, a key. -/
abbrev Layer (K V : Type) := K → Option (Op V)
variable {K V : Type}
/-- The strongest opinion of a stack, strongest layer first. -/
def strongest (s : List (Layer K V)) (k : K) : Option (Op V) := s.findSome? (· k)
/-- The value: a block counts as none. -/
def value (s : List (Layer K V)) (k : K) : Option V :=
  match strongest s k with
  | some (.set v) => some v
  | _ => none
def silent : Layer K V := fun _ => none
/-- `a` over `b`, as one layer. -/
def over (a b : Layer K V) : Layer K V := fun k => (a k).or (b k)
theorem strongest_cons (l : Layer K V) (s) (k : K) : strongest (l :: s) k = (l k).or (strongest s k) := by
  simp only [strongest, List.findSome?_cons]; cases l k <;> rfl
theorem strongest_append (a b : List (Layer K V)) (k : K) : strongest (a ++ b) k = (strongest a k).or (strongest b k) := by
  simp [strongest, List.findSome?_append]
/-- What stands before and after a stack may be added to both sides. -/
theorem anywhere {a b : List (Layer K V)} (h : strongest a = strongest b) (p q : List (Layer K V)) :
    value (p ++ a ++ q) = value (p ++ b ++ q) := by
  funext k; simp only [value, strongest_append, h]

/-- Laws `empty layer`, `bare over`, `empty reference`, `empty set of variants`. -/
theorem empty_layer (p q : List (Layer K V)) : value (p ++ [silent] ++ q) = value (p ++ q) := by
  have := anywhere (a := [silent (K := K) (V := V)]) (b := []) (by funext k; simp [strongest, silent]) p q
  simpa using this
/-- Laws `split layer`, `dictionary in two halves`: a layer is what it says in some places over what it says elsewhere. -/
theorem split_layer (l : Layer K V) (c : K → Bool) (p q) :
    value (p ++ [l] ++ q) = value (p ++ [fun k => if c k then l k else none, fun k => if c k then none else l k] ++ q) := by
  apply anywhere; funext k; simp only [strongest_cons]
  cases c k <;> simp
/-- Law `said twice`. -/
theorem said_twice (l : Layer K V) (p q) : value (p ++ [l, l] ++ q) = value (p ++ [l] ++ q) := by
  apply anywhere; funext k; simp only [strongest_cons]; cases l k <;> simp
/-- Law `beaten opinion`: a weaker layer may say anything where a stronger one has spoken. -/
theorem beaten_opinion (l a b : Layer K V) (h : ∀ k, l k = none → a k = b k) (p q) :
    value (p ++ [l, a] ++ q) = value (p ++ [l, b] ++ q) := by
  apply anywhere; funext k; simp only [strongest_cons]
  cases e : l k <;> simp [h k, e]
/-- Law `spare layer order`. -/
theorem spare_layer_order (a b : Layer K V) (h : ∀ k, a k = none ∨ b k = none) (p q) :
    value (p ++ [a, b] ++ q) = value (p ++ [b, a] ++ q) := by
  apply anywhere; funext k; simp only [strongest_cons]
  rcases h k with e | e <;> simp [e]
/-- Law `blocked is gone`. -/
theorem blocked_is_gone (p : List (Layer K V)) (k : K) (h : strongest p k = some .block) (q r : List (Layer K V)) :
    value (p ++ q) k = value (p ++ r) k := by
  simp [value, strongest_append, h]
/-- Law `nothing to block`. -/
theorem nothing_to_block (s : List (Layer K V)) (l : Layer K V) (k : K) (hs : strongest s k = none) (hl : l k = some .block) :
    value (l :: s) k = value s k := by
  simp [value, strongest_cons, hs, hl]
/-- Law `new name`: when places are renamed one to one, so are the answers. -/
theorem new_name {J : Type} (f : J → K) (s : List (Layer K V)) (j : J) :
    value (s.map (fun l i => l (f i))) j = value s (f j) := by
  have : strongest (s.map (fun l i => l (f i))) j = strongest s (f j) := by simp [strongest, List.findSome?_map, Function.comp_def]
  simp [value, this]

/-! ## Layers in layers, with their clocks (10.3.1.1) -/
/-- Time in the layer `t` is time `off + scale * t` in the file that names it. -/
structure Clock where
  off : Rat
  scale : Rat
def Clock.at (c : Clock) (t : Rat) : Rat := c.off + c.scale * t
/-- First `b`, then `a`. -/
def Clock.after (a b : Clock) : Clock := ⟨a.off + a.scale * b.off, a.scale * b.scale⟩
def Clock.none : Clock := ⟨0, 1⟩
theorem Clock.at_after (a b : Clock) (t : Rat) : (a.after b).at t = a.at (b.at t) := by
  simp only [Clock.at, Clock.after]; grind
theorem Clock.none_after (a : Clock) : Clock.none.after a = a := by
  cases a; simp only [Clock.after, Clock.none]; congr 1 <;> grind
theorem Clock.after_none (a : Clock) : a.after Clock.none = a := by
  cases a; simp only [Clock.after, Clock.none]; congr 1 <;> grind
theorem Clock.after_after (a b c : Clock) : (a.after b).after c = a.after (b.after c) := by
  simp only [Clock.after]; congr 1 <;> grind
/-- A file is its own layer over the files that it names, each with a clock. -/
inductive File (L : Type) where
  | file (own : L) (sub : List (Clock × File L))
variable {L : Type}
mutual
def stack (c : Clock) : File L → List (Clock × L)
  | .file l s => (c, l) :: stacks c s
def stacks (c : Clock) : List (Clock × File L) → List (Clock × L)
  | [] => []
  | (d, f) :: r => stack (c.after d) f ++ stacks c r
end
theorem stacks_append (c : Clock) (a b : List (Clock × File L)) : stacks c (a ++ b) = stacks c a ++ stacks c b := by
  induction a with
  | nil => simp [stacks]
  | cons x r ih => obtain ⟨d, f⟩ := x; simp [stacks, ih]
/-- Law `nested layers`: what an inner file names may be named by the outer one, right after it, when the clocks are worked in. -/
theorem nested_layers (c d : Clock) (l : L) (s r) :
    stacks c ((d, .file l s) :: r) = stacks c ((d, .file l []) :: (s.map fun x => (d.after x.1, x.2)) ++ r) := by
  have h : ∀ s : List (Clock × File L), stacks (c.after d) s = stacks c (s.map fun x => (d.after x.1, x.2)) := by
    intro s
    induction s with
    | nil => simp [stacks]
    | cons x r ih => obtain ⟨e, f⟩ := x; simp [stacks, ih, Clock.after_after]
  simp [stacks, stack, stacks_append, h]

/-! ## Samples (12.5) -/
abbrev Samples := List (Rat × Rat)
def between (a b : Rat × Rat) (t : Rat) : Rat := a.2 + (b.2 - a.2) * ((t - a.1) / (b.1 - a.1))
/-- The value on the line. The samples are in order; before the first and after the last the value holds. -/
def line : Samples → Rat → Option Rat
  | [], _ => none
  | [a], _ => some a.2
  | a :: b :: r, t => if t < b.1 then some (if t ≤ a.1 then a.2 else between a b t) else line (b :: r) t
/-- The value of the last sample so far: for whole numbers and words. -/
def held {A : Type} : List (Rat × A) → Rat → Option A
  | [], _ => none
  | [a], _ => some a.2
  | a :: b :: r, t => if t < b.1 then some a.2 else held (b :: r) t
theorem div_shift (x y k : Rat) (hk : k ≠ 0) : (k * x) / (k * y) = x / y := by
  by_cases h : y = 0
  · subst h; simp [Rat.div_def]
  · have : k * y ≠ 0 := by grind
    grind
/-- Law `times by hand` and its kin: samples moved to another clock, asked at the moved time, say the same. -/
theorem times_by_hand (c : Clock) (h : 0 < c.scale) (s : Samples) (t : Rat) :
    line (s.map fun x => (c.at x.1, x.2)) (c.at t) = line s t := by
  have lt : ∀ x y, c.at x < c.at y ↔ x < y := by
    intro x y; simp only [Clock.at]
    have := Rat.mul_lt_mul_left (a := x) (b := y) h
    grind
  have le : ∀ x y, c.at x ≤ c.at y ↔ x ≤ y := by intro x y; have := lt y x; grind
  induction s with
  | nil => rfl
  | cons a r ih =>
    cases r with
    | nil => rfl
    | cons b r =>
      simp only [List.map_cons] at ih ⊢
      simp only [line, lt, le, ih]
      have : between (c.at a.1, a.2) (c.at b.1, b.2) (c.at t) = between a b t := by
        simp only [between, Clock.at]
        rw [show c.off + c.scale * t - (c.off + c.scale * a.1) = c.scale * (t - a.1) by grind,
          show c.off + c.scale * b.1 - (c.off + c.scale * a.1) = c.scale * (b.1 - a.1) by grind, div_shift _ _ _ (by grind)]
      rw [this]
/-- Law `sample held`. -/
theorem sample_held {A : Type} (a b : Rat × A) (m : Rat) (h2 : m < b.1) (r : List (Rat × A)) (t : Rat) :
    held (a :: (m, a.2) :: b :: r) t = held (a :: b :: r) t := by
  simp only [held]; split <;> split <;> grind
/-- Law `sample on the line`: half way in time with half the value adds nothing. -/
theorem sample_on_the_line (a b : Rat × Rat) (h : a.1 < b.1) (r : Samples) (t : Rat) :
    line (a :: ((a.1 + b.1) / 2, (a.2 + b.2) / 2) :: b :: r) t = line (a :: b :: r) t := by
  obtain ⟨a1, a2⟩ := a; obtain ⟨b1, b2⟩ := b
  simp only [line, between, Rat.div_def] at *
  have hd : b1 - a1 ≠ 0 := by grind
  have e1 : ((a1 + b1) * 2⁻¹ - a1)⁻¹ = 2 * (b1 - a1)⁻¹ := by grind
  have e2 : (b1 - (a1 + b1) * 2⁻¹)⁻¹ = 2 * (b1 - a1)⁻¹ := by grind
  have hi : (b1 - a1) * (b1 - a1)⁻¹ = 1 := Rat.mul_inv_cancel _ hd
  rw [e1, e2]
  generalize (b1 - a1)⁻¹ = i at *
  by_cases c1 : t < (a1 + b1) * 2⁻¹ <;> by_cases c2 : t < b1 <;> by_cases c3 : t ≤ a1 <;> by_cases c4 : t ≤ (a1 + b1) * 2⁻¹ <;>
    simp only [c1, c2, c3, c4, ite_true, ite_false, Option.some.injEq] <;> first
      | grind
      | (have : t = (a1 + b1) * 2⁻¹ := by grind
         subst this; grind)
/-- Law `before the first sample`. -/
theorem before_the_first (a b : Rat × Rat) (r : Samples) (m : Rat) (h : a.1 < b.1) (t : Rat) :
    line ((m, a.2) :: a :: b :: r) t = line (a :: b :: r) t := by
  simp only [line, between]
  split <;> split <;> grind
/-- Law `after the last sample`, the other half of the same law. -/
theorem after_the_last (a : Rat × Rat) (m : Rat) (t : Rat) : line [a, (m, a.2)] t = line [a] t := by
  simp only [line, between]
  split <;> grind
/-- What stands in front of the samples does not disturb these laws. -/
theorem line_after (p : Samples) (a : Rat × Rat) (x y : Samples) (h : ∀ t, line (a :: x) t = line (a :: y) t) (t : Rat) :
    line (p ++ a :: x) t = line (p ++ a :: y) t := by
  induction p with
  | nil => exact h t
  | cons q r ih =>
    cases r with
    | nil => simp only [List.nil_append, List.cons_append, line, h]
    | cons u r => simp only [List.cons_append, line] at ih ⊢; rw [ih]
/-- Law `default beside samples`: at a time, samples are asked first. -/
def atTime (samples : Samples) (default : Option Rat) (t : Rat) : Option Rat := (line samples t).or default
theorem default_beside_samples (a : Rat × Rat) (r : Samples) (d e : Option Rat) (t : Rat) :
    atTime (a :: r) d t = atTime (a :: r) e t := by
  have : ∀ (r : Samples) a, (line (a :: r) t).isSome := by
    intro r
    induction r with
    | nil => intro a; rfl
    | cons b r ih => intro a; simp only [line]; split; rfl; exact ih b
  have := this r a
  simp only [atTime]; cases h : line (a :: r) t <;> simp_all

/-! ## Lists in steps (6.6.3) -/
variable {A : Type} [DecidableEq A]
def without (x l : List A) : List A := l.filter (· ∉ x)
/-- What one layer does to the list below it. -/
inductive Edit (A : Type) where
  | explicit (l : List A)
  | prepend (l : List A)
  | append (l : List A)
  | delete (l : List A)
def Edit.on : Edit A → List A → List A
  | .explicit x, _ => x
  | .prepend x, l => x ++ without x l
  | .append x, l => without x l ++ x
  | .delete x, l => without x l
theorem without_append (x a b : List A) : without x (a ++ b) = without x a ++ without x b := by simp [without]
theorem without_same (x l : List A) (h : ∀ a ∈ l, a ∉ x) : without x l = l := by
  simp only [without, List.filter_eq_self]; simpa using h
theorem without_without (x y l : List A) : without x (without y l) = without (x ++ y) l := by
  simp [without, List.filter_filter]
theorem without_none (x l : List A) (h : ∀ a ∈ l, a ∈ x) : without x l = [] := by
  simp only [without, List.filter_eq_nil_iff]; simpa using h
/-- Laws `arcs in two steps` and `targets in two steps`, for prepended items. -/
theorem prepend_in_two_steps (x y l : List A) (h : ∀ a ∈ y, a ∉ x) :
    (Edit.prepend x).on ((Edit.prepend y).on l) = (Edit.prepend (x ++ y)).on l := by
  simp [Edit.on, without_append, without_same x y h, without_without]
/-- The same for appended items. The weaker layer holds the first ones. -/
theorem append_in_two_steps (x y l : List A) (h : ∀ a ∈ x, a ∉ y) :
    (Edit.append y).on ((Edit.append x).on l) = (Edit.append (x ++ y)).on l := by
  have : without (y ++ x) l = without (x ++ y) l := by simp only [without]; congr 1; funext a; simp [and_comm]
  simp [Edit.on, without_append, without_same y x h, without_without, this]
/-- The same for a whole list. -/
theorem explicit_in_two_steps (x y l : List A) (h : ∀ a ∈ x, a ∉ y) :
    (Edit.append y).on ((Edit.explicit x).on l) = (Edit.explicit (x ++ y)).on l := by
  simp [Edit.on, without_same y x h]
/-- Law `added and deleted`. -/
theorem added_and_deleted (x l : List A) :
    (Edit.delete x).on ((Edit.prepend x).on l) = (Edit.delete x).on l ∧ (Edit.delete x).on ((Edit.append x).on l) = (Edit.delete x).on l := by
  have h := without_none x x (fun _ h => h)
  have g : without x (without x l) = without x l := by simp [without, List.filter_filter]
  simp [Edit.on, without_append, h, g]
/-- Law `nothing to delete`. -/
theorem nothing_to_delete (x l : List A) (h : ∀ a ∈ l, a ∉ x) : (Edit.delete x).on l = l := without_same x l h

/-! ## Arcs (10.3.2, 10.4) -/
/-- A site: its own layers, and the sites that its arcs bring in. The variants are those that are chosen. -/
inductive Site (L : Type) where
  | site (own : List L) (inherits variants references payloads specializes : List (Site L))
mutual
/-- The part that is ordered in place: local, inherits, variants, references, payloads. -/
def strong : Site L → List L
  | .site o i v r p _ => o ++ strongs i ++ strongs v ++ strongs r ++ strongs p
def strongs : List (Site L) → List L
  | [] => []
  | s :: r => strong s ++ strongs r
/-- What comes in through a specialize, at any depth, is weaker than all of that. -/
def weak : Site L → List L
  | .site _ i v r p s => weaks i ++ weaks v ++ weaks r ++ weaks p ++ strongs s ++ weaks s
def weaks : List (Site L) → List L
  | [] => []
  | s :: r => weak s ++ weaks r
end
/-- All layers that speak about a prim, strongest first. -/
def order (s : Site L) : List L := strong s ++ weak s
/-- A site that says nothing itself, and has one arc. -/
def viaReference (s : Site L) : Site L := .site [] [] [] [s] [] []
def viaPayload (s : Site L) : Site L := .site [] [] [] [] [s] []
/-- Laws `go-between file` and `go-between prim`: a site that only refers on adds nothing and moves nothing. The sites
of a specialize stay where they were, which is where two libraries go wrong. -/
theorem go_between (s : Site L) : order (viaReference s) = order s ∧ order (viaPayload s) = order s := by
  simp [order, viaReference, viaPayload, strong, strongs, weak, weaks]
theorem strongs_mid (a b : List (Site L)) (s) : strongs (a ++ s :: b) = strongs a ++ strong s ++ strongs b := by
  induction a with
  | nil => simp [strongs]
  | cons x r ih => simp [strongs, ih]
theorem weaks_mid (a b : List (Site L)) (s) : weaks (a ++ s :: b) = weaks a ++ weak s ++ weaks b := by
  induction a with
  | nil => simp [weaks]
  | cons x r ih => simp [weaks, ih]
/-- So the go-between may stand at any place in a list of references. -/
theorem go_between_anywhere (o i v p z) (a b : List (Site L)) (s : Site L) :
    order (.site o i v (a ++ viaReference s :: b) p z) = order (.site o i v (a ++ s :: b) p z) := by
  have h1 : strong (viaReference s) = strong s := by simp [viaReference, strong, strongs]
  have h2 : weak (viaReference s) = weak s := by simp [viaReference, weak, weaks, strongs]
  simp [order, strong, weak, strongs_mid, weaks_mid, h1, h2]
def leaf (l : List L) : Site L := .site l [] [] [] [] []
/-- Law `strength order`: one arc of each kind gives five layers in the order of the letters LIVRPS. -/
theorem strength_order (o i v r p s : List L) :
    order (.site o [leaf i] [leaf v] [leaf r] [leaf p] [leaf s]) = o ++ i ++ v ++ r ++ p ++ s := by
  simp [order, leaf, strong, strongs, weak, weaks]
/-- Laws `reference pasted in`, `payload pasted in`, `variant pasted in`, and `payload or reference`, `inherit or reference`,
`inherit or specialize`: with one arc and nothing else in the way, every kind gives the far layers after the near ones. -/
theorem pasted_in (o x : List L) :
    order (.site o [leaf x] [] [] [] []) = o ++ x ∧ order (.site o [] [leaf x] [] [] []) = o ++ x ∧
    order (.site o [] [] [leaf x] [] []) = o ++ x ∧ order (.site o [] [] [] [leaf x] []) = o ++ x ∧
    order (.site o [] [] [] [] [leaf x]) = o ++ x := by
  simp [order, leaf, strong, strongs, weak, weaks]
/-- Law `chain of classes`, for inherits and for specializes. -/
theorem chain_of_classes (o x y : List L) :
    order (.site o [.site x [leaf y] [] [] [] []] [] [] [] []) = order (.site o [leaf x, leaf y] [] [] [] []) ∧
    order (.site o [] [] [] [] [.site x [] [] [] [] [leaf y]]) = order (.site o [] [] [] [] [leaf x, leaf y]) := by
  simp [order, leaf, strong, strongs, weak, weaks]
/-- An inherit of a referenced prim is also an inherit of the prim that refers to it (10.3.2.3): `outer` holds what the outer
file says about the class. -/
def implied (o outer far cls : List L) : Site L := .site o [leaf outer] [] [.site far [leaf cls] [] [] [] []] [] []
/-- Law `class reached from outside`: the class of the outer file stands before the referenced prim. -/
theorem class_from_outside (o outer far cls : List L) : order (implied o outer far cls) = o ++ outer ++ far ++ cls := by
  simp [order, implied, leaf, strong, strongs, weak, weaks]

/-! ## Variants (10.3.2.5) -/
variable {N : Type} [DecidableEq N]
/-- The strongest choice counts. -/
def choice (c : List (Option N)) : Option N := c.findSome? id
def pick (c : Option N) (vs : List (N × A)) : Option A := c.bind fun n => vs.lookup n
/-- Law `variant not chosen`. -/
theorem variant_not_chosen {B : Type} (c : N) (n : N) (x y : B) (vs ws : List (N × B)) (h : c ≠ n) :
    (vs ++ (n, x) :: ws).lookup c = (vs ++ (n, y) :: ws).lookup c := by
  induction vs with
  | nil => simp [List.lookup, beq_false_of_ne h]
  | cons v r ih => obtain ⟨m, z⟩ := v; simp only [List.cons_append, List.lookup]; split <;> simp_all
/-- Law `variant renamed`. -/
theorem variant_renamed {B : Type} (f : N → N) (hf : ∀ a b, f a = f b → a = b) (c : N) (vs : List (N × B)) :
    (vs.map fun v => (f v.1, v.2)).lookup (f c) = vs.lookup c := by
  induction vs with
  | nil => rfl
  | cons v r ih =>
    obtain ⟨m, z⟩ := v; simp only [List.map_cons, List.lookup]
    by_cases h : c = m
    · subst h; simp
    · have : f c ≠ f m := fun e => h (hf _ _ e)
      simp [beq_false_of_ne h, beq_false_of_ne this, ih]
omit [DecidableEq N] in
/-- Law `choice from outside`. -/
theorem choice_from_outside (n : N) (a b : List (Option N)) : choice (some n :: a) = choice (some n :: b) := by simp [choice]
end Usd
