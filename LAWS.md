# The laws

`by the model`: true by the way the model is written, so the model is the claim. `file format`: outside the model.

## Place

| Law | Clause | What it says | Proof |
|---|---|---|---|
| identity | 10.4.4 | A Transform with no fields set changes nothing | `identity` |
| seven factors | 10.4.4 | One Transform is seven simple ones: translation, center, rotation, scaleOrientation, scale, and two undone | `seven_factors` |
| scale axes | 10.4.4 | scaleOrientation turns the axes of the scale, so it can be written as a turn, a scale and a turn back | `scale_axes` |
| center | 10.4.4 | A center is a move there and a move back | `center` |
| opposite axis | 10.4.4 | Turning about an axis is turning backwards about its opposite | `opposite_axis` |
| full turn | 5.3.14 | A full turn more changes nothing | `full_turn` |
| even scale | 10.4.4 | With the same scale on every axis, scaleOrientation does nothing | `even_scale` |
| half turn | 10.4.4 | Mirroring two axes is a half turn about the third | `half_turn_z` |
| nested moves | 10.4.4 | A move split over two Transforms is the same move | `nested_moves` |
| camera and world | 23.4.6 | Moving the camera and the whole world together changes nothing | `camera_and_world` |
| camera carried | 23.4.6 | A Viewpoint can take its place from a Transform above it | `camera_and_world` |
| move the points | 10.4.4 | Moving a mesh is moving its points | `move_the_points` |
| second camera | 23.3.1 | The first Viewpoint is the one in use | file format |
| camera turned | 23.4.6 | A turned Viewpoint is a Viewpoint in a turned Transform | `camera_turned` |
| camera rolled | 23.4.6 | A camera on its side sees the world on its side | `camera_turned` |
| mirror | 10.4.4 | A mirrored mesh is a mesh of mirrored points | `mirror` |

## Build

| Law | Clause | What it says | Proof |
|---|---|---|---|
| wrap in Group | 10.4.2 | Putting a node inside a Group does not change how it looks | `wrap` |
| wrap in StaticGroup | 10.4.3 | Putting a node inside a StaticGroup does not change how it looks | `wrap` |
| wrap in Collision | 23.4.2 | Putting a node inside a Collision does not change how it looks | `wrap` |
| wrap in Anchor | 9.4.1 | Putting a node inside a Anchor does not change how it looks | `wrap` |
| wrap in CADLayer | 32.4.4 | Putting a node inside a CADLayer does not change how it looks | `wrap` |
| wrap in CADAssembly | 32.4.1 | Putting a node inside a CADAssembly does not change how it looks | `wrap` |
| wrap in CADPart | 32.4.5 | Putting a node inside a CADPart does not change how it looks | `wrap` |
| chosen child | 10.4.5 | A Switch shows the child it names | `chosen_child` |
| no choice | 10.4.5 | A Switch that names no child shows nothing | `no_choice` |
| used twice | 4.4.3 | A node used again by name looks like a copy of it | by the model |
| shared material | 4.4.3 | Two shapes can share one Appearance | by the model |
| order of siblings | 4.3.2 | Solid siblings can stand in any order | `order_of_siblings` |
| hidden | 10.2.1 | A node with visible FALSE shows nothing | `hidden` |
| hidden shape | 12.4.5 | A Shape with visible FALSE shows nothing | `hidden` |
| near level | 23.4.3 | Inside the first range an LOD shows its first child | `near_level` |
| far level | 23.4.3 | Beyond the last range an LOD shows its last child | `far_level` |
| prototype | 4.4.4 | A prototype stands for its body | by the model |
| prototype field | 4.4.4 | A field handed to a prototype arrives in its body | `prototype_field` |
| defaults written out | 4.4.2 | Writing down a default value changes nothing | file format |
| commas | 19776-1 5.1 | Commas between numbers are white space | file format |
| notes | 7.2.4 | Metadata and WorldInfo change nothing that shows | file format |
| second sky | 24.4.1 | The first Background is the one in use | file format |
| clip nothing | 11.4.2 | A ClipPlane with everything on its good side cuts nothing | `clip_nothing` |
| clip all | 11.4.2 | A ClipPlane with a shape on its bad side cuts the shape away | `clip_all` |
| clip switched off | 11.4.2 | A ClipPlane with enabled FALSE cuts nothing | by the model |
| degrees | 7.2.5.13 | With a UNIT statement angles can be written in degrees | file format |
| two instances | 4.4.4 | Each instance of a prototype keeps its own fields | by the model |

## Mesh

| Law | Clause | What it says | Proof |
|---|---|---|---|
| first corner | 13.3.6 | A face can start at any corner | `first_corner` |
| other side | 11.2.3 | Corners listed backwards with ccw FALSE are the same front | `other_side` |
| two-sided | 11.2.3 | With solid FALSE the direction of the corners does not matter | `backwards` |
| open end | 13.3.6 | The last -1 may be left out | file format |
| spare points | 13.3.6 | Points that no face names do not show | by the model |
| own points | 13.3.6 | Each face may bring its own copy of its points | by the model |
| dented face | 13.3.6 | A dented face with convex FALSE is the sum of its triangles | by the model |
| as IndexedTriangleSet | 11.4.7 | A convex face is a fan of triangles | `fan` |
| as TriangleSet | 11.4.12 | Triangles can be written with no index at all | `fan` |
| as IndexedTriangleFanSet | 11.4.6 | A convex face is one fan | `fan` |
| as TriangleFanSet | 11.4.11 | Fans can be written with no index | `fan` |
| as IndexedTriangleStripSet | 11.4.8 | A convex face is one strip, zigzag from side to side | `strip` |
| as TriangleStripSet | 11.4.13 | Strips can be written with no index | `strip` |
| box by hand | 13.3.1 | A Box is six faces | by the model |
| grid by hand | 13.3.4 | An ElevationGrid is a mesh of its squares | by the model |
| extruded prism | 13.3.5 | A square pulled along a straight line is a box | by the model |
| extrusion scale | 13.3.5 | An Extrusion scales its outline before it pulls | by the model |
| coloured faces | 13.3.6 | Faces with their own colours are shapes with their own colours | by the model |
| flat rectangle | 14.3.6 | A Rectangle2D is a flat face | by the model |
| as IndexedQuadSet | 32.4.7 | A triangle is a quad with two corners in one place | by the model |
| back of a face | 11.2.3 | A solid face seen from behind does not show | `back_of_a_face` |
| front by ccw | 11.2.3 | With ccw FALSE a face shows on the side where its corners run clockwise | `other_side` |
| open cylinder | 13.3.3 | A Cylinder without its caps and side shows nothing | by the model |
| cone from below | 13.3.2 | A Cone without its base, seen from below, shows nothing | `back_of_a_face` |
| one colour per corner | 13.3.6 | A face whose corners share a colour has that colour | `one_colour` |
| colour index | 13.3.6 | colorIndex says which colour a face takes | by the model |

## Light

| Law | Clause | What it says | Proof |
|---|---|---|---|
| unlit | 12.4.7 | An unlit colour is a material that only glows | by the model |
| clear glass | 12.4.4 | A fully transparent shape shows nothing | by the model |
| no fog | 24.4.1 | Fog with no range is no fog | by the model |
| two half lamps | 17.2.2 | Two lamps of half strength are one lamp | `lamps_add` |
| lamp off | 17.2.1 | A lamp that is off gives no light | `lamp_off` |
| lamp next door | 17.2.1 | A lamp with global FALSE lights only its own group | `lamp_next_door` |
| lamp with company | 17.2.1 | A lamp with global FALSE stays in its group when the group holds a shape too | `lamp_next_door` |
| lamp at home | 17.2.1 | A lamp with global FALSE lights all of its own group | `lamp_at_home` |
| long ray | 17.4.1 | Only the direction of the ray counts, not its length | `long_ray` |
| lamp turned | 17.4.1 | A Transform above a lamp turns its ray | `lamp_turned` |
| picture moved | 18.4.8 | Moving a texture is moving its coordinates | `picture_moved` |
| picture scaled | 18.4.8 | Scaling a texture is scaling its coordinates | `picture_scaled` |
| picture turned | 18.4.8 | Turning a texture about a center is turning its coordinates about it | `picture_turned` |
| picture, all at once | 18.4.8 | Move, turn, scale and center of a texture act in the order that the standard gives | `picture_at_once` |

## Events

| Law | Clause | What it says | Proof |
|---|---|---|---|
| between keys | 19.2.3 | Between two keys a position lies on the straight line | `between` |
| on a key | 19.2.3 | On a key a position is the value of that key | `on_a_key` |
| before the first key | 19.2.3 | Before the first key the first value holds | `before_first` |
| after the last key | 19.2.3 | After the last key the last value holds | `after_last` |
| long names | 19.2.3 | set_translation is translation | file format |
| one key more | 19.2.3 | A key added on the line changes nothing | `one_key_more` |
| turning | 19.4.5 | Between two turns about one axis the angle runs evenly | **not proved yet** |
| short way round | 19.4.5 | A turn takes the short way round | **not proved yet** |
| growing | 19.4.6 | A scale can be driven like a position | `between` |
| colour on a key | 19.4.1 | On a key a colour is the colour of that key | `on_a_key` |
| moving points | 19.4.3 | Points of a mesh can be driven | `between` |
| driven switch | 30.4.5 | An IntegerSequencer can choose the child of a Switch | `driven_switch` |
| no ease | 19.4.4 | An ease of nothing passes the fraction on unchanged | `no_ease` |
| clock switched off | 8.4.1 | A TimeSensor with enabled FALSE sends nothing | `clock_off` |
| clock long over | 8.2.4 | A TimeSensor whose one cycle ended before the scene began sends nothing | `clock_over` |
| trigger | 30.4.6 | TRUE makes an IntegerTrigger send its number | by the model |
| true gate | 30.4.1 | A BooleanFilter passes TRUE on | by the model |
| false gate | 30.4.1 | For TRUE a BooleanFilter sends nothing at its FALSE exit | by the model |
| time to number | 30.4.7 | A TimeTrigger turns TRUE into a time, and a BooleanTrigger turns it back | by the model |
| one source, two targets | 4.4.8.3 | One event can drive two nodes | by the model |
| repeated key | 19.2.3 | Two values on one key make a jump | `repeated_key` |
| no event, no answer | 19.2.2 | An interpolator that receives nothing sends nothing | by the model |
| steady value | 19.2.2 | A fraction that stays the same is still sent on every tick | by the model |

