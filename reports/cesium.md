<!-- A draft. Nobody has sent it. -->
# CesiumJS 1.148.1: 4 finds from pairs of files that must look alike

Each find is a pair of small .glb files. The standard says that both describe the same scene, and the engine draws them
differently. Both files pass the glTF Validator without errors. They were drawn 240 by 240 pixels on a software renderer (SwiftShader) in
Chrome, with one camera and two lamps. A quick web search found no report of these. The issue tracker was not searched, so please look there first.

## Lit from behind

A mirrored part with two sides turns its normals once for the mirror and once more for the side it shows, so its light comes from behind.

- Rule: A negative determinant turns the winding: a mirrored node is a mesh with mirrored points and turned triangles (glTF 2.0, "Instantiation"). Proof: `Gltf.mirror` in Lean.
- Laws that it breaks: mirror.
- In the source: `Shaders/Model/MaterialStageFS.glsl, line 84`.
- Pair: [the file](../pairs/gltf/cesium-mirror-a.glb), [the same scene rewritten](../pairs/gltf/cesium-mirror-b.glb).

A repair that was tried on the published build, after which the laws hold:

```diff
-if (czm_backFacing()) {
+if (czm_backFacing() != (determinant(mat3(czm_modelView)) < 0.0)) {
```

## A turn read as thousands

Turns may be stored as small whole numbers that stand for 0 to 1. The animation takes 32767 for what it says.

- Rule: Turns may be stored as normalized shorts (glTF 2.0, "Animations"). Proof: a rule of the file format.
- Laws that it breaks: small quaternions.
- In the source: `Scene/GltfLoader.js, loadAccessorValues`.
- Pair: [the file](../pairs/gltf/cesium-small_quaternions-a.glb), [the same scene rewritten](../pairs/gltf/cesium-small_quaternions-b.glb).

A repair that was tried on the published build, after which the laws hold:

```diff
-loadAccessorValues(accessor, typedArray, values, useQuaternion);
+loadAccessorValues(accessor, accessor.normalized ? Float32Array.from(typedArray, (x) => Math.max(x / {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}[accessor.componentType], -1)) : typedArray, values, useQuaternion);
```

## Replaced values stay as they were

The loader has no code for sparse accessors and says nothing about it. A model that uses them loses its shape without a warning.

- Rule: A sparse accessor is its base with some values changed (glTF 2.0, "Sparse Accessors"). Proof: `Gltf.sparse_is_plain` in Lean.
- Laws that it breaks: sparse, sparse from nothing, sparse indices, sparse with steps, sparse morph.
- In the source: `Scene/GltfLoader.js`.
- Pair: [the file](../pairs/gltf/cesium-sparse-a.glb), [the same scene rewritten](../pairs/gltf/cesium-sparse-b.glb).
- State: not fixed. No repair was tried.

## No normals, no shading

A mesh without normals must be shaded flat. The engine leaves the light out, and a comment in its source says that it means to.

- Rule: Without normals each triangle is flat (glTF 2.0, "Meshes"). Proof: by definition of the model.
- Laws that it breaks: no normals.
- In the source: `Scene/Model/MaterialPipelineStage.js, line 209`.
- Pair: [the file](../pairs/gltf/cesium-no_normals-a.glb), [the same scene rewritten](../pairs/gltf/cesium-no_normals-b.glb).
- State: a choice of the engine, not a slip.

A repair that was tried on the published build, after which the laws hold:

```diff
-material4.unlit || !hasNormals ||
+material4.unlit || !hasNormals && primitive.primitiveType !== 4 ||

-#elif defined(HAS_NORMALS)
-        material.normalEC = computeNormal(attributes);
+#elif defined(HAS_NORMALS)
+        material.normalEC = computeNormal(attributes);
+    #else
+        material.normalEC = normalize(cross(dFdx(attributes.positionEC), dFdy(attributes.positionEC)));

-#if defined(LIGHTING_PBR) && defined(HAS_NORMALS)
+#if defined(LIGHTING_PBR)

-#ifdef LIGHTING_PBR
-        #ifdef HAS_NORMALS
+#ifdef LIGHTING_PBR
+        #if 1
```

