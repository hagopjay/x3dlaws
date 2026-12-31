<!-- A draft. Nobody has sent it. -->
# web-ifc 0.0.81: PnIndex is ignored, and a union keeps its inner faces

1. **`PnIndex`** of `IfcTriangulatedFaceSet` is read past in `IfcGeometryProcessor.cpp`, with a comment that says to ignore it. When it is given, each number in `CoordIndex` is a place in `PnIndex`, and that holds the number of the point. The mesh joins the wrong corners and its volume is meaningless. For `IfcPolygonalFaceSet` an error is logged, and the same happens. 20 of 20 pairs differ.
2. **`IfcBooleanResult(.UNION.)`** of two solids that share a face keeps faces between them. The surface is too large, and in some cases the volume is wrong: 0.375 m³ as one column, 0.350 m³ as two joined ones. 20 of 20 pairs differ.

The other 61 laws hold. This is the npm package without its optional boundary engine. No repair was tried here. `ifc/mend.mjs` rewrites files so that `PnIndex` is not needed.
