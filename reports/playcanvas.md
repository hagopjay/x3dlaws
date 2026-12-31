<!-- A draft. Nobody has sent it. -->
# PlayCanvas 2.25.0: 6 finds from pairs of files that must look alike

Each find is a pair of small .glb files. The standard says that both describe the same scene, and the engine draws them
differently. Both files pass the glTF Validator without errors. They were drawn 240 by 240 pixels on a software renderer (SwiftShader) in
Chrome, with one camera and two lamps. A quick web search found no report of these. The issue tracker was not searched, so please look there first.

## Two bones with one name

The engine finds the bones of a skin by their names, though the file gives their numbers. When two bones share a name, the skin hangs on the wrong one and tears. The fox found this, not the random scenes.

- Rule: Names mean nothing to the picture (glTF 2.0, "Names"). Proof: a rule of the file format.
- Laws that it breaks: names. Seen with the fox of the Khronos sample assets, not in the random scenes.
- In the source: `framework/parsers/glb-parser.js, line 367, and scene/skin-instance.js, line 50`.
- Pair: [the file](../pairs/gltf/playcanvas-names-a.glb), [the same scene rewritten](../pairs/gltf/playcanvas-names-b.glb).
- State: not fixed. No repair was tried.

## And the same file stops a third engine

PlayCanvas packs the replaced points tightly, keeps the old step between them, and runs past the end. The model does not load at all.

- Rule: A sparse accessor may lie on a buffer view with byteStride (glTF 2.0, "Sparse Accessors"). Proof: `Gltf.sparse_is_plain` in Lean.
- Laws that it breaks: sparse with steps.
- In the source: `framework/parsers/glb-parser.js, createVertexBuffer`.
- Pair: [the file](../pairs/gltf/playcanvas-sparse_with_steps-a.glb), [the same scene rewritten](../pairs/gltf/playcanvas-sparse_with_steps-b.glb).

A repair that was tried on the published build, after which the laws hold:

```diff
-const stride = bufferView && bufferView.hasOwnProperty("byteStride") ? bufferView.byteStride : size;
+const stride = !accessor.sparse && bufferView && bufferView.hasOwnProperty("byteStride") ? bufferView.byteStride : size;
```

## A shape that keeps its old pose

The weights of a morph may stand on the node, where they win over those of the mesh. The loader reads the mesh only.

- Rule: Weights on the node win over weights on the mesh (glTF 2.0, "Morph Targets"). Proof: by definition of the model.
- Laws that it breaks: weights of the node.
- In the source: `framework/parsers/glb-parser.js, line 441`.
- Pair: [the file](../pairs/gltf/playcanvas-weights_of_the_node-a.glb), [the same scene rewritten](../pairs/gltf/playcanvas-weights_of_the_node-b.glb).

A repair that was tried on the published build, after which the laws hold:

```diff
-meshInstance.morphInstance = new MorphInstance(mesh.morph);
-      }
-      if (gltfNode
+meshInstance.morphInstance = new MorphInstance(mesh.morph);
+        gltfNode.weights?.forEach((w, i) => meshInstance.morphInstance.setWeight(i, w));
+      }
+      if (gltfNode
```

## The wrong set of coordinates

The transform of a picture may choose another set of coordinates. The loader looks for that choice only outside the transform. Filament does the same.

- Rule: texCoord in the transform wins over texCoord in the texture (extension KHR_texture_transform). Proof: by definition of the model.
- Laws that it breaks: transform picks the coordinates.
- In the source: `framework/parsers/glb/extensions/khr-texture-transform.js, line 5`.
- Pair: [the file](../pairs/gltf/playcanvas-transform_picks_the_coordinates-a.glb), [the same scene rewritten](../pairs/gltf/playcanvas-transform_picks_the_coordinates-b.glb).

A repair that was tried on the published build, after which the laws hold:

```diff
-const texCoord = source.texCoord;
+const texCoord = source.extensions?.KHR_texture_transform?.texCoord ?? source.texCoord;
```

## Lamp colours bent

The colour of a lamp is stored as linear light. The engine takes it for a screen colour and bends it once more.

- Rule: Half the colour at twice the intensity is the same light (extension KHR_lights_punctual). Proof: `Gltf.colour_or_strength` in Lean.
- Laws that it breaks: colour or strength, two half lamps.
- In the source: `glb/extensions/khr-lights-punctual.js and scene/light.js, line 797`.
- Pair: [the file](../pairs/gltf/playcanvas-colour_or_strength-a.glb), [the same scene rewritten](../pairs/gltf/playcanvas-colour_or_strength-b.glb).

A repair that was tried on the published build, after which the laws hold:

```diff
-color: gltfLight.hasOwnProperty("color") ? new Color(gltfLight.color)
+color: gltfLight.hasOwnProperty("color") ? new Color(gltfLight.color).gamma()
```

## A shortcut through a turn

Between two keys a turn must keep a steady speed. The four numbers are mixed one by one, which is quicker and drifts by a few degrees.

- Rule: Turning at a steady pace about one axis: halfway in time is halfway in angle (glTF 2.0, "Animations"). Proof: open.
- Laws that it breaks: steady turn.
- In the source: `framework/anim/evaluator/anim-cache.js, line 80`.
- Pair: [the file](../pairs/gltf/playcanvas-steady_turn-a.glb), [the same scene rewritten](../pairs/gltf/playcanvas-steady_turn-b.glb).

A repair that was tried on the published build, after which the laws hold:

```diff
-case INTERPOLATION_LINEAR:
-        for
+case INTERPOLATION_LINEAR:
+        if (comp === 4) { const q = new Quat().slerp(new Quat(data2[idx0], data2[idx0 + 1], data2[idx0 + 2], data2[idx0 + 3]), new Quat(data2[idx1], data2[idx1 + 1], data2[idx1 + 2], data2[idx1 + 3]), t); result[0] = q.x; result[1] = q.y; result[2] = q.z; result[3] = q.w; break; }
+        for
```

