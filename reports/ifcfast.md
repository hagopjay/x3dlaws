<!-- A draft. Nobody has sent it. -->
# ifcfast 0.6.5: 11 of 63 laws broken

Every pair differs in five laws:
1. `PnIndex` of face sets is ignored.
2. `IfcDerivedProfileDef`: the element has no triangles.
3. UNION of two solids that touch keeps the faces between them.
4. INTERSECTION of two solids is not computed.
5. INTERSECTION with a half space gives a body of 15,926,365 m³ in the pairs, and nothing for a gable with two planes.

A few pairs differ in six more: openings that touch, bounded half spaces, and L-shaped profiles written another way. The last come from the place of `IfcLShapeProfileDef`: IFC puts the origin at the middle of its bounding box, and ifcfast puts it at the corner.

On 1,479 elements of 34 real files it agrees with the other engines on all.
