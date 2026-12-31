<!-- A draft. Nobody has sent it. -->
# IfcOpenShell 0.9.0.post1: one difference in the OpenCASCADE kernel, two in CGAL

**OpenCASCADE.** `IfcBooleanResult(.INTERSECTION., solid, IfcHalfSpaceSolid)` leaves the solid whole, with the warning GEO121 "Halfspace subtraction yields unchanged volume". The shortcut in `boolean_result.cpp` around line 107 skips the operand when the half space hardly cuts. That is right for a subtraction. Our guess is that an intersection takes the same path and should not. 20 of 20 pairs differ.

**CGAL.**
1. `process_extrusion` in `cgal_kernel.cpp` multiplies the depth by `ExtrudedDirection` as it is written. IFC says that only `Depth` gives the length. With a direction of `(0, 0, 4)` the volume is four times too large. Suggested: divide by the length of the direction.
2. The operator of `IfcDerivedProfileDef` is not applied. The mapping puts it on the matrix of the face, and the CGAL kernel does not use that matrix for an extrusion. The solid stands in another place or is mirrored.

The two kernels disagree with each other in each of these cases. No repair was built here.
