/-!
# What an X3D scene means

A scene means a list of coloured faces in the world. `mean` reads that list off the tree, one clause of
ISO/IEC 19775-1 at a time. It is written over any number type: the theorems use exact commutative rings, and the
program `x3d-mean` runs the very same function on machine numbers to say where everything must be.
-/
namespace X3D

structure V (α : Type) where
  x : α
  y : α
  z : α
deriving Repr, DecidableEq

theorem V.eq {α : Type} {a b : V α} (h1 : a.x = b.x) (h2 : a.y = b.y) (h3 : a.z = b.z) : a = b := by
  cases a; cases b; simp_all

/-- An affine map: three rows and an offset. -/
structure Aff (α : Type) where
  a : V α
  b : V α
  c : V α
  o : V α

theorem Aff.eq {α : Type} {p q : Aff α} (h1 : p.a = q.a) (h2 : p.b = q.b) (h3 : p.c = q.c) (h4 : p.o = q.o) : p = q := by
  cases p; cases q; simp_all

/-- A turn: an axis with the cosine and the sine of its angle. -/
structure Turn (α : Type) where
  u : V α
  cos : α
  sin : α

section Defs
variable {α : Type} [Add α] [Sub α] [Mul α] [Neg α] [OfNat α 0] [OfNat α 1]

def dot (p q : V α) : α := p.x * q.x + p.y * q.y + p.z * q.z
def neg (p : V α) : V α := ⟨-p.x, -p.y, -p.z⟩
def add (p q : V α) : V α := ⟨p.x + q.x, p.y + q.y, p.z + q.z⟩
def zero : V α := ⟨0, 0, 0⟩
def one : V α := ⟨1, 1, 1⟩
def even (k : α) : V α := ⟨k, k, k⟩

def Aff.at (m : Aff α) (p : V α) : V α := ⟨dot m.a p + m.o.x, dot m.b p + m.o.y, dot m.c p + m.o.z⟩
def Aff.after (m n : Aff α) : Aff α :=
  let col (r : V α) : V α := ⟨r.x * n.a.x + r.y * n.b.x + r.z * n.c.x, r.x * n.a.y + r.y * n.b.y + r.z * n.c.y, r.x * n.a.z + r.y * n.b.z + r.z * n.c.z⟩
  ⟨col m.a, col m.b, col m.c, m.at n.o⟩
def still : Aff α := ⟨⟨1, 0, 0⟩, ⟨0, 1, 0⟩, ⟨0, 0, 1⟩, zero⟩
def move (t : V α) : Aff α := ⟨⟨1, 0, 0⟩, ⟨0, 1, 0⟩, ⟨0, 0, 1⟩, t⟩
def size (s : V α) : Aff α := ⟨⟨s.x, 0, 0⟩, ⟨0, s.y, 0⟩, ⟨0, 0, s.z⟩, zero⟩

/-- The matrix of a turn about a unit axis (SFRotation, 5.3.14). -/
def turn (r : Turn α) : Aff α :=
  let t := 1 - r.cos
  ⟨⟨t * r.u.x * r.u.x + r.cos, t * r.u.x * r.u.y - r.sin * r.u.z, t * r.u.x * r.u.z + r.sin * r.u.y⟩,
   ⟨t * r.u.x * r.u.y + r.sin * r.u.z, t * r.u.y * r.u.y + r.cos, t * r.u.y * r.u.z - r.sin * r.u.x⟩,
   ⟨t * r.u.x * r.u.z - r.sin * r.u.y, t * r.u.y * r.u.z + r.sin * r.u.x, t * r.u.z * r.u.z + r.cos⟩, zero⟩
def none' : Turn α := ⟨⟨0, 0, 1⟩, 1, 0⟩
/-- The same turn, undone: the angle changes sign. -/
def Turn.undo (r : Turn α) : Turn α := ⟨r.u, r.cos, -r.sin⟩
/-- The same turn, written about the opposite axis with the opposite angle. -/
def Turn.flip (r : Turn α) : Turn α := ⟨neg r.u, r.cos, -r.sin⟩

/-- Clause 10.4.4: P' = T · C · R · SR · S · -SR · -C · P -/
def trs (t c : V α) (r sr : Turn α) (s : V α) : Aff α :=
  (move t).after ((move c).after ((turn r).after ((turn sr).after ((size s).after ((turn sr.undo).after (move (neg c)))))))
end Defs

/-- A coloured face: its corners in order. -/
abbrev Face (α : Type) := Nat × List (V α)

/-- The part of X3D that the laws speak about. `group` stands for every node that only holds others: Group,
StaticGroup, Collision, Anchor, CADLayer, CADAssembly, CADPart. -/
inductive Node (α : Type) where
  | shape (colour : Nat) (faces : List (List (V α)))
  | group (kids : List (Node α))
  | transform (t c : V α) (r sr : Turn α) (s : V α) (kids : List (Node α))
  | switch (which : Int) (kids : List (Node α))
  | hidden (kids : List (Node α))

section Mean
variable {α : Type} [Add α] [Sub α] [Mul α] [Neg α] [OfNat α 0] [OfNat α 1]
mutual
def mean (m : Aff α) : Node α → List (Face α)
  | .shape k fs => fs.map fun f => (k, f.map m.at)
  | .group ks => means m ks
  | .transform t c r sr s ks => means (m.after (trs t c r sr s)) ks
  | .switch w ks => if w < 0 then [] else pickMean m w.toNat ks
  | .hidden _ => []
def means (m : Aff α) : List (Node α) → List (Face α)
  | [] => []
  | n :: ns => mean m n ++ means m ns
def pickMean (m : Aff α) : Nat → List (Node α) → List (Face α)
  | _, [] => []
  | 0, n :: _ => mean m n
  | i + 1, _ :: ns => pickMean m i ns
end
end Mean
end X3D
