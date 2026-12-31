<!-- A draft. Nobody has sent it. -->
# sdformat 16.1: two links of mass 0 fixed to each other make the whole URDF unreadable

`dMassAdd` in `src/parser_urdf.cc` computes `dRecip(a->mass + b->mass)`. When both masses are written as 0 that is 1/0, the centre of mass becomes NaN, and loading fails with "Pose values must be finite".

**Smallest case.** A body, a `flange` with `<mass value="0"/>` fixed to it, and a `tool0` with `<mass value="0"/>` fixed to the flange. With no `<inertial>` in either, the same robot loads.

**In the wild.** 6 of 71 robots in example-robot-data stop here: five Talos files and `anymal_c_simple`.

**Suggestion, not compiled here.** Return early when the sum is not above 0:

```cpp
if (a->mass + b->mass <= 0) return;
```

`gz::math::Inertial::operator+=` already has this guard.

Apart from this, 540 pairs of files under 27 more laws were read alike. Two laws are kept from passing by SDFormat's own rules: a joint may not have the name of a link.
