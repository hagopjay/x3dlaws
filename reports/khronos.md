<!-- A draft. Nobody has sent it. -->
# Khronos glTF Sample Renderer 1.2.0: 2 finds from pairs of files that must look alike

Each find is a pair of small .glb files. The standard says that both describe the same scene, and the engine draws them
differently. Both files pass the glTF Validator without errors. They were drawn 240 by 240 pixels on a software renderer (SwiftShader) in
Chrome, with one camera and two lamps. A quick web search found no report of these. The issue tracker was not searched, so please look there first.

## The reference viewer lights a skin wrong

The standard says that the node of a skinned mesh does not move it. The viewer follows that for the points and forgets it for the normals, so the light turns with the node.

- Rule: Only the bones place a skinned mesh. Where its own node stands does not matter (glTF 2.0, "Skins"). Proof: by definition of the model.
- Laws that it breaks: skinned mesh stays.
- In the source: `source/Renderer/shaders/primitive.vert, line 158`.
- Pair: [the file](../pairs/gltf/khronos-skinned_mesh_stays-a.glb), [the same scene rewritten](../pairs/gltf/khronos-skinned_mesh_stays-b.glb).

A repair that was tried on the published build, after which the laws hold:

```diff
-#ifdef USE_SKINNING
-vec4 pos = getPosition();
-#else
+#ifdef USE_SKINNING
+vec4 pos = getPosition();
+modelMatrix = mat4(1.0);
+normalMatrix = mat4(1.0);
+#else
```

## The same mistake in the reference viewer

The viewer of the people who write the standard slips on the same file. The replaced values go to the wrong places of the mixed buffer.

- Rule: A sparse accessor may lie on a buffer view with byteStride (glTF 2.0, "Sparse Accessors"). Proof: `Gltf.sparse_is_plain` in Lean.
- Laws that it breaks: sparse with steps.
- In the source: `source/gltf/accessor.js, applySparse`.
- Pair: [the file](../pairs/gltf/khronos-sparse_with_steps-a.glb), [the same scene rewritten](../pairs/gltf/khronos-sparse_with_steps-b.glb).

A repair that was tried on the published build, after which the laws hold:

```diff
-if (this.sparse !== void 0) this.applySparse(gltf, this.typedView);
+if (this.sparse !== void 0) { this.typedView = this.typedView.slice(); this.applySparse(gltf, this.typedView, (this.bufferView !== void 0 && gltf.bufferViews[this.bufferView].byteStride / this.getComponentSize(this.componentType)) || this.getComponentCount(this.type)); }

-applySparse(gltf, view) {
+applySparse(gltf, view, step = this.getComponentCount(this.type)) {

-view[indicesTypedView[i] * valuesComponentCount + k]
+view[indicesTypedView[i] * step + k]
```

