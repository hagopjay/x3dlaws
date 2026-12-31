# 131 laws of glTF

| Law | It says | Where | Proof |
|---|---|---|---|
| empty parent | A node with no properties changes nothing | 2.0, Nodes and Hierarchy | `Gltf.empty_parent` in Lean |
| defaults of a node | Leaving out translation, rotation and scale is writing 0 0 0, 0 0 0 1 and 1 1 1 | 2.0, Transformations | `Gltf.empty_parent` in Lean |
| identity matrix | An identity matrix changes nothing | 2.0, Transformations | `Gltf.empty_parent` in Lean |
| as a matrix | Translation, rotation and scale are one matrix, T times R times S | 2.0, Transformations | `Gltf.as_a_matrix` in Lean |
| three nodes | One node is three: a move, a turn and a scale | 2.0, Transformations | `Gltf.three_nodes` in Lean |
| opposite quaternion | A quaternion and its opposite are the same turn | 2.0, Transformations | `Gltf.opposite_quaternion` in Lean |
| move in two steps | A move split over two nodes is the same move | 2.0, Transformations | `Gltf.move_in_two_steps` in Lean |
| turn in two steps | Two turns in a row are one, the product of their quaternions | 2.0, Transformations | `Gltf.turn_in_two_steps` in Lean |
| move the points | Moving a mesh is moving its points and turning its normals | 2.0, Transformations | `Gltf.move_the_points` in Lean |
| mirror | A negative determinant turns the winding: a mirrored node is a mesh with mirrored points and turned triangles | 2.0, Instantiation | `Gltf.mirror` in Lean |
| mirror by matrix | The same mirror, written as a matrix | 2.0, Instantiation | `Gltf.mirror` in Lean |
| half turn | Mirroring two axes is a half turn about the third | 2.0, Transformations | `Gltf.half_turn` in Lean |
| order of nodes | The order of siblings does not matter for solid things | 2.0, Scenes | `Gltf.order_of_nodes` in Lean |
| order of the list | The place of a node in the list of nodes is only a number | 2.0, Indices | a rule of the file format |
| shared mesh | Two nodes may share one mesh, or each have a copy | 2.0, Instantiation | by definition of the model |
| one mesh, two primitives | Two nodes in the same place are one mesh with two primitives | 2.0, Meshes | `Gltf.two_primitives` in Lean |
| instances | Instances are nodes, each with its own move, turn and scale | EXT_mesh_gpu_instancing | `Gltf.instances_are_nodes` in Lean |
| second scene | Only the scene that the file names is shown | 2.0, Scenes | by definition of the model |
| left over | A node that no scene holds is not shown | 2.0, Nodes and Hierarchy | by definition of the model |
| visible | A node that says it is visible is visible | KHR_node_visibility | by definition of the model |
| invisible | A node that says it is not visible could be left out | KHR_node_visibility | by definition of the model |
| indices as bytes | The size of the numbers in an index list does not matter | 2.0, Accessor Data Types | a rule of the file format |
| indices as long numbers | The size of the numbers in an index list does not matter | 2.0, Accessor Data Types | a rule of the file format |
| no indices | Without indices the corners come in order, so each index can be written out | 2.0, Meshes | `Gltf.no_indices` in Lean |
| order of points | Points may be stored in any order if the indices follow | 2.0, Meshes | `Gltf.order_of_points` in Lean |
| spare points | A point that no index names is not drawn | 2.0, Meshes | `Gltf.spare_points` in Lean |
| first corner | A triangle may start at any of its corners | 2.0, Meshes | by definition of the model |
| order of triangles | Solid triangles may come in any order | 2.0, Meshes | by definition of the model |
| triangles without area | A triangle with twice the same corner draws nothing | 2.0, Meshes | by definition of the model |
| strip | A strip is triangles, every second one with two corners changed | 2.0, Meshes | by definition of the model |
| fan | A fan is triangles that share the first corner | 2.0, Meshes | by definition of the model |
| strip without indices | A strip needs no indices | 2.0, Meshes | by definition of the model |
| two halves | A mesh cut in two primitives is the same mesh | 2.0, Meshes | `Gltf.two_primitives` in Lean |
| one buffer view | Points, normals and the rest may lie side by side in one buffer view, or each in its own | 2.0, Accessing Data from Buffer Views | `Gltf.side_by_side` in Lean |
| wide steps | byteStride may leave a gap after each point | 2.0, Buffer Views Overview | `Gltf.wide_steps` in Lean |
| late start | An accessor may begin anywhere in its buffer view | 2.0, Accessing Data from Buffer Views | `Gltf.wide_steps` in Lean |
| sparse | A sparse accessor is its base with some values changed | 2.0, Sparse Accessors | `Gltf.sparse_is_plain` in Lean |
| sparse from nothing | Without a buffer view a sparse accessor starts from zeros | 2.0, Sparse Accessors | `Gltf.sparse_is_plain` in Lean |
| sparse indices | An index list may be sparse too | 2.0, Sparse Accessors | `Gltf.sparse_is_plain` in Lean |
| sparse with steps | A sparse accessor may lie on a buffer view with byteStride | 2.0, Sparse Accessors | `Gltf.sparse_is_plain` in Lean |
| small points | Points may be whole numbers, scaled back by the node | KHR_mesh_quantization | `Gltf.small_points` in Lean |
| small normals | Normals may be normalized bytes | KHR_mesh_quantization | a rule of the file format |
| texture coordinates as bytes | Texture coordinates may be normalized whole numbers | 2.0, Meshes | a rule of the file format |
| texture coordinates as shorts | Texture coordinates may be normalized whole numbers | 2.0, Meshes | a rule of the file format |
| colours as bytes | Colours of points may be floats or normalized whole numbers | 2.0, Meshes | a rule of the file format |
| colours as shorts | Colours of points may be floats or normalized whole numbers | 2.0, Meshes | a rule of the file format |
| colours without alpha | A colour with three numbers has alpha 1 | 2.0, Meshes | by definition of the model |
| no normals | Without normals each triangle is flat | 2.0, Meshes | by definition of the model |
| no normals, shared points | Without normals each triangle is flat, also when triangles share their points | 2.0, Meshes | by definition of the model |
| morph at rest | A morph target with weight 0 does nothing | 2.0, Morph Targets | `Gltf.morph_at_rest` in Lean |
| morph all the way | A morph target with weight 1 adds itself to the points | 2.0, Morph Targets | `Gltf.morph_all_the_way` in Lean |
| weights of the node | Weights on the node win over weights on the mesh | 2.0, Morph Targets | by definition of the model |
| two half morphs | Two halves of a morph target are the whole one | 2.0, Morph Targets | `Gltf.two_half_morphs` in Lean |
| sparse morph | A morph target may be sparse, and moves only the points it names | 2.0, Sparse Accessors | `Gltf.sparse_is_plain` in Lean |
| one bone | A mesh that hangs on one bone moves like the bone | 2.0, Skins | `Gltf.one_bone` in Lean |
| skinned mesh stays | Only the bones place a skinned mesh. Where its own node stands does not matter | 2.0, Skins | by definition of the model |
| shared weight | Half a weight twice on the same bone is the whole weight | 2.0, Skins | `Gltf.shared_weight` in Lean |
| bind pose | An inverse bind matrix takes the points back to the bone | 2.0, Skins | `Gltf.bind_pose` in Lean |
| second set of weights | A second set of weights that are all 0 does nothing | 2.0, Skins | `Gltf.no_weight` in Lean |
| defaults of a material | Leaving a value out is writing its default | 2.0, Materials | by definition of the model |
| no material | No material is a material with every default | 2.0, Default Material | by definition of the model |
| both sides | A double sided face is two faces back to back | 2.0, Double Sided | by definition of the model |
| solid means solid | With alphaMode OPAQUE the alpha is ignored | 2.0, Alpha Coverage | `Gltf.solid_means_solid` in Lean |
| solid means solid, in points | With alphaMode OPAQUE the alpha of the points is ignored too | 2.0, Alpha Coverage | `Gltf.solid_means_solid` in Lean |
| mask above the line | With MASK everything at or above the cutoff is solid | 2.0, Alpha Coverage | `Gltf.mask_above` in Lean |
| mask below the line | With MASK everything below the cutoff is not there | 2.0, Alpha Coverage | `Gltf.mask_below` in Lean |
| colour in the points | Giving every point the colour is giving the material the colour | 2.0, Meshes | `Gltf.colour_anywhere` in Lean |
| colour as a picture | A picture of one colour is that colour | 2.0, Metallic-Roughness Material | `Gltf.colour_anywhere` in Lean |
| white base picture | A white base colour picture does nothing | 2.0, Metallic-Roughness Material | `Gltf.colour_anywhere` in Lean |
| white roughness picture | A white metallic-roughness picture does nothing | 2.0, Metallic-Roughness Material | `Gltf.colour_anywhere` in Lean |
| white occlusion picture | A white occlusion picture does nothing | 2.0, Additional Textures | `Gltf.no_occlusion` in Lean |
| white emissive picture | A white emissive picture leaves the emissive factor as it is | 2.0, Additional Textures | `Gltf.colour_anywhere` in Lean |
| emissive as a picture | A picture of one glow is that glow | 2.0, Additional Textures | `Gltf.colour_anywhere` in Lean |
| dark emissive picture | Without an emissive factor the emissive picture is multiplied by black | 2.0, Additional Textures | `Gltf.dark_picture` in Lean |
| occlusion strength 0 | An occlusion picture with strength 0 does nothing | 2.0, Additional Textures | `Gltf.no_occlusion` in Lean |
| normal picture at scale 0 | A normal picture with scale 0 does nothing | 2.0, Additional Textures | by definition of the model |
| emissive strength | A strength of 2 is twice the factor | KHR_materials_emissive_strength | `Gltf.emissive_strength` in Lean |
| ior at rest | An index of refraction of 1.5 is the default | KHR_materials_ior | by definition of the model |
| specular at rest | A specular factor of 1 is the default | KHR_materials_specular | by definition of the model |
| clearcoat at rest | A clear coat of 0 is no coat | KHR_materials_clearcoat | by definition of the model |
| sheen at rest | A black sheen is no sheen | KHR_materials_sheen | by definition of the model |
| transmission at rest | A transmission of 0 is solid | KHR_materials_transmission | by definition of the model |
| iridescence at rest | An iridescence of 0 does nothing | KHR_materials_iridescence | by definition of the model |
| anisotropy at rest | An anisotropy of 0 does nothing | KHR_materials_anisotropy | by definition of the model |
| volume at rest | A volume without thickness absorbs nothing | KHR_materials_volume | by definition of the model |
| dispersion at rest | A dispersion of 0 does nothing | KHR_materials_dispersion | by definition of the model |
| diffuse transmission at rest | A diffuse transmission of 0 does nothing | KHR_materials_diffuse_transmission | by definition of the model |
| unlit in the points | Unlit colour comes from the points as well as from the material | KHR_materials_unlit | `Gltf.colour_anywhere` in Lean |
| unlit needs no normals | Unlit colour does not depend on the normals | KHR_materials_unlit | by definition of the model |
| variants | Variants that nobody chose do nothing | KHR_materials_variants | a rule of the file format |
| second coordinates | A picture may use the second set of coordinates | 2.0, Textures | by definition of the model |
| whole steps | A picture that repeats may be moved by whole steps | 2.0, Samplers | `Gltf.whole_steps` in Lean |
| repeat is the default | Without a sampler a picture repeats | 2.0, Samplers | by definition of the model |
| mirrored repeat | A picture with mirrored repeat looks the same from minus u | 2.0, Samplers | open |
| clamped edge | With clamp to edge everything beyond the edge is the edge | 2.0, Samplers | by definition of the model |
| picture moved | Moving the picture is moving its coordinates | KHR_texture_transform | `Gltf.picture_all_at_once` in Lean |
| picture scaled | Scaling the picture is scaling its coordinates | KHR_texture_transform | `Gltf.picture_all_at_once` in Lean |
| picture turned | Turning the picture is turning its coordinates | KHR_texture_transform | `Gltf.picture_all_at_once` in Lean |
| picture, all at once | Scale first, then the turn, then the move | KHR_texture_transform | `Gltf.picture_all_at_once` in Lean |
| transform picks the coordinates | texCoord in the transform wins over texCoord in the texture | KHR_texture_transform | by definition of the model |
| one picture, two transforms | Two materials may use one texture, each with its own transform | KHR_texture_transform | a rule of the file format |
| picture in the text | A picture may lie in the buffer or in the text as a data URI | 2.0, Images | a rule of the file format |
| each its own texture | Two textures may share a picture and a sampler | 2.0, Textures | a rule of the file format |
| move the sun | Where a directional lamp stands does not matter | KHR_lights_punctual | open |
| scale the lamp | Scaling the node of a lamp does not change the lamp | KHR_lights_punctual | open |
| two half lamps | Two lamps of half the strength in one place are one lamp | KHR_lights_punctual | by definition of the model |
| lamp off | A lamp with intensity 0 is no lamp | KHR_lights_punctual | by definition of the model |
| colour or strength | Half the colour at twice the intensity is the same light | KHR_lights_punctual | `Gltf.colour_or_strength` in Lean |
| defaults of a lamp | Leaving out colour and intensity is writing white and 1 | KHR_lights_punctual | by definition of the model |
| defaults of a spot | A spot without angles opens to 45 degrees and fades from the middle | KHR_lights_punctual | by definition of the model |
| long ray | A lamp whose range ends beyond the scene loses next to nothing | KHR_lights_punctual | open |
| turn a point lamp | A point lamp shines the same way in every direction | KHR_lights_punctual | by definition of the model |
| standing still | An animation that stays where it is does nothing | 2.0, Animations | `Gltf.standing_still` in Lean |
| between two keys | LINEAR goes straight from key to key | 2.0, Animations | open |
| one key more | A key on the straight line between two others changes nothing | 2.0, Animations | open |
| LINEAR is the default | Leaving out the interpolation is writing LINEAR | 2.0, Animations | by definition of the model |
| before the first key | Before the first key the first value holds | 2.0, Animations | by definition of the model |
| step | STEP holds a value until the next key | 2.0, Animations | by definition of the model |
| straight spline | A cubic spline whose tangents point along the line is the line | 2.0, Animations | `Gltf.straight_spline` in Lean |
| bent spline | A cubic spline follows the formula of the standard | 2.0, Animations | open |
| small quaternions | Turns may be stored as normalized shorts | 2.0, Animations | a rule of the file format |
| steady turn | Turning at a steady pace about one axis: halfway in time is halfway in angle | 2.0, Animations | open |
| the short way round | A turn takes the shorter way, whichever of the two quaternions the file holds | 2.0, Animations | `Gltf.opposite_quaternion` in Lean |
| scale in time | A scale may be animated too | 2.0, Animations | open |
| morph in time | Weights may be animated | 2.0, Animations | open |
| moved by its parent | Animating the parent or the child: a move is a move | 2.0, Animations | `Gltf.move_in_two_steps` in Lean |
| names | Names mean nothing to the picture | 2.0, Names | a rule of the file format |
| extras | Extras are for the application, and change nothing | 2.0, glTF Object | a rule of the file format |
| unknown extension | An extension that is used and not required may be left out by whoever does not know it | 2.0, Specifying Extensions | a rule of the file format |
| order of keys | The order of the keys in an object means nothing | 2.0, JSON Encoding | a rule of the file format |
| unused things | Materials, meshes and pictures that nobody uses change nothing | 2.0, Indices | a rule of the file format |
