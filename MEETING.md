# The meeting place: four formats in one X3D scene, and each gets its file back

One X3D 4.0 scene carries a USD set (55 files), a glTF product, a ROS robot (a URDF and 8 STL meshes) and a building in three IFC files.
The robot stands on the USD truck and holds the glTF lantern in front of the IFC house. All 68 files come back from the scene, byte for
byte. When something is changed in the scene, the change is written into the right place of the right file.

## How it works

A source file becomes text with holes. The value of each hole is held by a field of an ordinary X3D node: a point array by a
`Coordinate`, a variant by a `Switch`, a joint limit by a `SingleAxisHingeJoint`. The text between the holes stays in a `MetadataSet`
under `WorldInfo`. Where the source writes a number in a way that the scene would not (`1.50`, or 17 digits), those characters are kept
beside it and are used as long as the field still agrees with them. No copy of a file is hidden: 771,924 values live in the nodes, and
77 % of the bytes are written from them (USD 90 %, glTF 81 %, ROS 95 %, IFC 42 %).

A reader may understand less than a file says. What it doesn't understand stays text, and a hole that would not come back exactly is
never made. So a reader can miss something, and it can't lose it.

| Source | X3D |
|---|---|
| USD variant set, reference used twice | `Switch`, `DEF`/`USE` |
| USD mesh, subsets, primvars | `IndexedFaceSet`, one for each subset, with shared `Coordinate`, `Normal`, `TextureCoordinate` |
| UsdPreviewSurface, glTF material | `PhysicalMaterial`, `ImageTexture` |
| glTF node, animation | `Transform`, `TimeSensor` with interpolators and routes |
| URDF link, joint, inertia, limit | `Group`, `Transform`, `RigidBody`, `SingleAxisHingeJoint`, `SliderJoint` |
| STL | `TriangleSet` |
| IFC placement, face set, extrusion, colour, name | `Transform`, `IndexedTriangleSet` or `IndexedFaceSet`, `Extrusion`, `Material`, `MetadataString` |

## Run it

```bash
node meet/build.mjs            # writes meet/out/meeting-place.x3d and compares all 68 files
node meet/edits.mjs            # one edit in every place that the scene holds
node meet/reread.mjs           # many edits at once, files given back and read again
node meet/numbers.mjs          # how much lives in the nodes
X_ITE=/path/to/x_ite.min.mjs node meet/other.mjs        # X_ITE opens and saves the scene, needs Playwright
python meet/judges.py meet/sources meet/out/meeting-place.x3d    # OpenUSD, IfcOpenShell, yourdfpy, trimesh: each where it is installed
node meet/corpus.mjs NAME FILES...                      # your own .usda, .glb, .urdf, .ifc files, one by one
```

## Results of 31 December 2026

| Check | Result |
|---|---|
| Files that come back from the scene | 68 of 68 |
| X3D 4.0 schema | valid |
| Public files by themselves: 2,422 USD layers, all 127 .glb files of the Khronos samples, 72 URDF, 34 IFC (511 MB, 49 million values) | 2,655 of 2,655 the same |
| Scene opened by X_ITE 16.9.3 and saved with nine digits as XML, JSON, Classic VRML | 68 of 68 each |
| The same with X_ITE's usual rounding | 43 of 68 |
| One edit in each place that a text file has in the scene | 677 of 677 change that place and no other |
| 143 edits at once, files read again | 143 of 143 there |
| Positions of the parts, against each format's library, original and edited | largest difference 5 millionths of the part's size (IFC), below 5 hundred-millionths of it for the others |

The public USD layers include test files that are wrong on purpose. Many layers hold nothing that can be drawn and travel as text alone.

## What is proved

[lean/Laws/Meeting.lean](lean/Laws/Meeting.lean) has 14 theorems, for any format, any way of writing and any number of guests:
`file_comes_back`, `read_give`, `edit_is_local`, `edit_back`, `take_again`, `each_comes_back`, `guests_do_not_disturb`,
`through_any_program`, `rounding_loses`, `value_alone_is_not_enough` and helpers. They are about the method. That the JavaScript follows
the method is what the checks above are for.

## Limits

- Edits stay within what the source can say: move, paint, resize, choose, rename. Parts that are added or deleted are not written back.
- An edit to a field that no source holds stays in the scene, and `giveBack` doesn't warn about it.
- Skins, morph targets, Draco, binary USD, sheared matrices and rarer IFC geometry return unchanged and are not drawn. IFC openings are not cut.
- Changes below about 2.5e-7 of a value are not seen, because an X3D number has 32 bits.
- Two files, or two nodes, may say one thing twice. `giveBack` reports a conflict for nodes that share a place in one file, and knows nothing of copies in two files.

## Sources

In [meet/sources](meet/sources). Cars: USD Mini Car Kit, Robin-Yann Storm, models by Kenney, from usd-wg-assets, CC0. Lantern: Khronos glTF
sample asset, Microsoft, CC0, with smaller pictures. Robot: UFACTORY xArm7 from example-robot-data d40d936, BSD-3-Clause. Building: buildingSMART
sample files, CC BY 4.0.
