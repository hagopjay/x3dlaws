<!-- A draft. Nobody has sent it. -->
# IFClite 41.0.0: INTERSECTION with a half space loses the element

`IfcBooleanResult(.INTERSECTION., solid, IfcHalfSpaceSolid)` keeps the part of the solid on the material side of the plane. The element comes back with no triangles. `src/program/boolean/spine.rs` of `ifc-lite-geometry` treats half spaces only when the operator is DIFFERENCE. Every other operator meshes its second operand, and an unbounded half space has no mesh.

Keeping one side is cutting away the other, so the clip that is already there does the work with the agreement flag turned round. `ifc/fixes/ifc-lite-geometry.patch` does that in 13 lines.

Before: 1 of 63 laws broken. After: none, in 1,260 pairs. The crate's own tests could not be run, because the published package leaves out files that they need. `IfcPolygonalBoundedHalfSpace` is not touched, since the other side of it is not such a half space.
