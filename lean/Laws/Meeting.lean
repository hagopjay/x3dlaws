/-
The meeting place: a scene that carries files of other formats and gives each of them back.

A source file is text with holes. The scene holds the value of every hole in a field of a node, and beside it, where the scene's own
way of writing that value is another one, the characters of the source. These theorems say what that is worth, for any formats, any
nodes and any way of writing numbers.
-/
namespace Meeting

/-- How values are read from characters and written as characters. The one demand: what is written can be read. -/
structure Writing (V : Type) where
  read : String → V
  write : V → String
  read_write : ∀ v, read (write v) = v

/-- What a scene holds for one hole: the value in the node's field, and the characters that the source used for it. -/
structure Held (V : Type) where
  field : V
  kept : String

variable {V : Type} [DecidableEq V] (W : Writing V)

/-- Into the scene. -/
def take (s : String) : Held V := ⟨W.read s, s⟩

/-- Out of the scene: the source's characters while they still say what the field says, else the field, written anew. -/
def give (h : Held V) : String := if W.read h.kept = h.field then h.kept else W.write h.field

/-- An edit in the scene touches the field and knows nothing of the kept characters. -/
def edit (h : Held V) (v : V) : Held V := { h with field := v }

/-- Nobody touched it: the source's own characters come back, whatever they were. -/
theorem give_take (s : String) : give W (take W s) = s := by simp [give, take]

/-- Somebody touched it: the file that comes back says the new value. -/
theorem read_give (h : Held V) : W.read (give W h) = h.field := by
  unfold give; split
  · assumption
  · exact W.read_write _

omit [DecidableEq V] in
/-- Two edits are as good as the last one. -/
theorem edit_edit (h : Held V) (v w : V) : edit (edit h v) w = edit h w := rfl

/-- An edit that is taken back leaves no trace in the file. -/
theorem edit_back (s : String) (v : V) : give W (edit (edit (take W s) v) (W.read s)) = s := by
  rw [edit_edit]; exact give_take W s

/-- What comes back after an edit can be taken into a scene again, and the field says what the edit said. -/
theorem take_again (h : Held V) (v : V) : (take W (give W (edit h v))).field = v := read_give W (edit h v)

/-- A file: the text before each hole, the hole, and the text after the last one. -/
structure File (H : Type) where
  parts : List (String × H)
  tail : String

/-- The holes filled. -/
def fill {H : Type} (f : H → String) (F : File H) : String := F.parts.foldr (fun p s => p.1 ++ f p.2 ++ s) F.tail

/-- A scene that carries a file: the same text, and every hole held by a node. -/
def carry (F : File String) : File (Held V) := ⟨F.parts.map fun p => (p.1, take W p.2), F.tail⟩

/-- A whole file comes back character for character. -/
theorem file_comes_back (F : File String) : fill (give W) (carry W F) = fill id F := by
  cases F with | mk ps t =>
  simp only [fill, carry]
  induction ps with
  | nil => rfl
  | cons p ps ih => simp only [List.map_cons, List.foldr_cons, give_take, id]; rw [ih]; rfl

theorem fold_append {H : Type} (f : H → String) (l : List (String × H)) (t : String) :
    l.foldr (fun p s => p.1 ++ f p.2 ++ s) t = l.foldr (fun p s => p.1 ++ f p.2 ++ s) "" ++ t := by
  induction l with
  | nil => simp
  | cons p ps ih => simp only [List.foldr_cons]; rw [ih]; simp [String.append_assoc]

/-- An edit of one hole changes the file there and nowhere else: all before it and all after it stays. -/
theorem edit_is_local {H : Type} (f : H → String) (a b : List (String × H)) (x : String) (h h' : H) (t : String) :
    ∃ before after, fill f ⟨a ++ (x, h) :: b, t⟩ = before ++ f h ++ after ∧ fill f ⟨a ++ (x, h') :: b, t⟩ = before ++ f h' ++ after := by
  refine ⟨a.foldr (fun p s => p.1 ++ f p.2 ++ s) "" ++ x, b.foldr (fun p s => p.1 ++ f p.2 ++ s) t, ?_, ?_⟩ <;>
    (simp only [fill, List.foldr_append, List.foldr_cons]; rw [fold_append]; simp [String.append_assoc])

/-- The meeting place: any number of guests `G`, each with its own kind of value and its own way of writing. -/
def Scene (G : Type) (V : G → Type) := ∀ g, File (Held (V g))

/-- Every guest gets its own file back, character for character, however many others are in the scene. -/
theorem each_comes_back {G : Type} {V : G → Type} [∀ g, DecidableEq (V g)] (W : ∀ g, Writing (V g)) (F : G → File String) (g : G) :
    fill (give (W g)) ((fun g => carry (W g) (F g) : Scene G V) g) = fill id (F g) := file_comes_back (W g) (F g)

/-- Whatever is done to one guest, the others' files stay as they were. -/
theorem guests_do_not_disturb {G : Type} [DecidableEq G] {V : G → Type} [∀ g, DecidableEq (V g)] (W : ∀ g, Writing (V g)) (S : Scene G V)
    (g k : G) (new : File (Held (V g))) (h : k ≠ g) :
    fill (give (W k)) ((fun i => if e : i = g then e ▸ new else S i : Scene G V) k) = fill (give (W k)) (S k) := by simp [h]

/-- Another program may open the scene and save it in its own way. If every field still says the same, the file comes back. -/
theorem through_any_program (program : Held V → Held V) (says_the_same : ∀ h, program h = h) (F : File String) :
    fill (fun h => give W (program h)) (carry W F) = fill id F := by
  have : (fun h => give W (program h)) = give W := funext fun h => by rw [says_the_same]
  rw [this]; exact file_comes_back W F

/-- A program that writes two different values as one has lost something that nobody can bring back. -/
theorem rounding_loses {A B : Type} (save : A → B) (a b : A) (ne : a ≠ b) (one : save a = save b) : ¬ ∃ back : B → A, ∀ x, back (save x) = x := by
  rintro ⟨back, h⟩; exact ne (by rw [← h a, one, h b])

omit [DecidableEq V] in
/-- So the kept characters are needed: two ways of writing one value cannot both come back from the value alone. -/
theorem value_alone_is_not_enough (s t : String) (ne : s ≠ t) (one : W.read s = W.read t) : ¬ ∃ out : V → String, ∀ x, out (W.read x) = x :=
  rounding_loses W.read s t ne one

/-- Where the source writes a value as the scene does, nothing has to be kept. -/
theorem nothing_to_keep (v : V) (k : String) (h : W.read k = v → k = W.write v) : give W ⟨v, k⟩ = W.write v := by
  unfold give; split
  · rename_i e; exact h e
  · rfl

end Meeting
