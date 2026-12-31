# The 63 laws of building files

Names are of [IFC 4](https://standards.buildingsmart.org/IFC/RELEASE/IFC4/ADD2_TC1/HTML/). Two files hold the same building when volume, surface, centre and box of every element agree.

| Law | What it says | Part of the file | Where it stands |
| --- | --- | --- | --- |
| hole drawn in | An opening may be drawn into the outline of the wall instead of being cut out. | IfcRelVoidsElement | `Building.hole_drawn` in Lean |
| hole by subtraction | An opening may be a subtraction inside the shape. | IfcBooleanResult | by definition of the model |
| deeper hole | An opening may reach out of the wall on both sides. | IfcOpeningElement | `Building.cut_inside` in Lean |
| hole in two halves | An opening may be two that touch. | IfcRelVoidsElement | `Building.cut_twice` in Lean |
| holes that overlap | An opening may be two that overlap. | IfcRelVoidsElement | `Building.cut_twice` in Lean |
| same hole twice | What is cut out twice is cut out once. | IfcRelVoidsElement | `Building.cut_again` in Lean |
| hole beside the wall | An opening that does not touch the wall does nothing. | IfcRelVoidsElement | `Building.cut_beside` in Lean |
| hole that only touches | An opening that only touches the face of the wall does nothing. | IfcRelVoidsElement | `Building.cut_beside` in Lean |
| hole from the other side | An opening may be drawn from the other side of the wall. | IfcExtrudedAreaSolid | `Building.drawn_down` in Lean |
| hole drawn from above | An opening may be a block that grows upwards. | IfcExtrudedAreaSolid | by definition of the model |
| holes in another order | It does not matter which opening is cut first. | IfcRelVoidsElement | `Building.cut_order` in Lean |
| door to the floor | An opening that reaches the lower edge is a notch in the outline. | IfcRelVoidsElement | `Building.hole_drawn` in Lean |
| hole placed by itself | An opening may be placed in the world instead of in its wall. | IfcLocalPlacement | `Building.cut_placed` in Lean |
| place in two steps | The way to an element may be walked in two steps. | IfcLocalPlacement | by definition of the model |
| place worked in | The place of an element may be the place of its solid. | IfcExtrudedAreaSolid | `Building.cut_placed` in Lean |
| long directions | A direction may have any length. | IfcDirection | `Building.long_direction` in Lean |
| crooked x axis | The second axis need not be square to the first. It is made square. | IfcAxis2Placement3D | `Building.crooked` in Lean |
| axes written out | Axes that are left out are z and x. | IfcAxis2Placement3D | file format |
| storey carries the height | The height may be in the place of the storey or of the element. | IfcBuildingStorey | `Building.far_away` in Lean |
| far from the origin | A building on its map coordinates has the same quantities. | IfcSite | `Building.far_away` in Lean |
| shape used by a map | A shape may come from a map that is used in place. | IfcMappedItem | by definition of the model |
| origin of the map | A part of the way may be in the origin of the map. | IfcRepresentationMap | by definition of the model |
| map carries the place | A part of the way may be in the target of the map. | IfcCartesianTransformationOperator3D | by definition of the model |
| profile as a line | A rectangle, an I or an L may be drawn as a closed line. | IfcRectangleProfileDef | file format |
| line with an index | A closed line may be a list of points. | IfcIndexedPolyCurve | file format |
| line in segments | The segments of a list of points may be named one by one. | IfcLineIndex | file format |
| other first corner | A closed line may start at any corner. | IfcPolyline | `Building.other_corner` in Lean |
| line the other way | A closed line may run the other way round. | IfcPolyline | `Building.other_way` in Lean |
| extra corner | A corner in the middle of a straight edge changes nothing. | IfcPolyline | `Building.extra_corner` in Lean |
| last corner is a copy | The last point may be a copy of the first instead of the same point. | IfcPolyline | file format |
| profile moved | A profile may be moved and turned when the solid is moved back. | IfcParameterizedProfileDef | by definition of the model |
| mirrored twice | The mirror image of a mirrored profile is the profile. | IfcDerivedProfileDef | `Building.mirrored_twice` in Lean |
| pipe as two circles | A pipe is a circle with a circle taken out. | IfcCircleHollowProfileDef | file format |
| drawn downwards | A solid may grow down from its top. | IfcExtrudedAreaSolid | `Building.drawn_down` in Lean |
| drawn upside down | A solid may be drawn mirrored on a plane that looks down. | IfcAxis2Placement3D | `Building.drawn_down` in Lean |
| long way up | Only the depth counts, not the length of the direction. | IfcExtrudedAreaSolid | `Building.long_direction` in Lean |
| as faces | A solid may be written as its faces. | IfcFacetedBrep | `Building.far_away` in Lean |
| as polygons | A solid may be a set of polygons, also with holes. | IfcPolygonalFaceSet | `Building.either_diagonal` in Lean |
| as triangles | A solid may be a set of triangles. | IfcTriangulatedFaceSet | `Building.either_diagonal` in Lean |
| hole in faces | An opening cuts a wall made of faces like one that was drawn up. | IfcFacetedBrep | by definition of the model |
| hole in triangles | An opening cuts a wall made of triangles in the same way. | IfcTriangulatedFaceSet | by definition of the model |
| index over an index | The corners may be reached through a second list of numbers. | IfcTriangulatedFaceSet.PnIndex | `Building.index_over_index` in Lean |
| in two pieces | A shape may be two solids that touch. | IfcShapeRepresentation | `Building.two_pieces` in Lean |
| joined pieces | Two solids that touch may be joined by a union. | IfcBooleanResult | `Building.two_pieces` in Lean |
| common part | A solid is what two longer ones have in common. | IfcBooleanResult | `Building.common_part` in Lean |
| sloped top drawn | A wall cut by a sloping plane may be drawn with a sloping top. | IfcHalfSpaceSolid | `Building.sloped_drawn` in Lean |
| plane the other way | A plane may look the other way when the agreement flag is turned too. | IfcHalfSpaceSolid | `Building.plane_flipped` in Lean |
| plane moved along itself | The point that places a plane may be anywhere on it. | IfcPlane | `Building.plane_slid` in Lean |
| half space with bounds | A half space may be bounded, when the bounds lie outside the wall. | IfcPolygonalBoundedHalfSpace | `Building.cut_inside` in Lean |
| cut by a block | A half space may be a block that is large enough. | IfcBooleanResult | `Building.cut_inside` in Lean |
| kept instead of cut | To cut with one side of a plane is to keep the other side. | IfcBooleanResult | `Building.kept_instead` in Lean |
| plane that misses | A plane above the wall cuts nothing. | IfcBooleanClippingResult | `Building.cut_beside` in Lean |
| millimetres | Lengths may be in millimetres. | IfcSIUnit | `Building.other_unit` in Lean |
| feet | Lengths may be in feet. | IfcConversionBasedUnit | `Building.other_unit` in Lean |
| back to front | Lines may stand in any order. | STEP file | file format |
| shuffled lines | Lines may be mixed up. | STEP file | file format |
| numbers with gaps | Line numbers may be large and have gaps. | STEP file | file format |
| exponents | Numbers may be written with an exponent. | STEP file | file format |
| shared lines | Equal lines may be written once and used by all. | STEP file | file format |
| notes and blanks | Notes, blanks and line breaks may stand between the parts. | STEP file | file format |
| IFC 4.3 | What is used here means the same in IFC 4.3. | FILE_SCHEMA | file format |
| other precision | A finer precision does not change a clean shape. | IfcGeometricRepresentationContext | file format |
| other class | What an element is called does not change its shape. | IfcBuildingElementProxy | file format |

`origin of the map`: ISO 10303-43 can be read so that the origin of a map is taken off again. All six engines put it on, and so does the law.
