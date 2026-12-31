<!-- A draft. Nobody has sent it. -->
# X_ITE 16.9.3: 2 finds from pairs of files that must look alike

Each find is a pair of small .glb files. The standard says that both describe the same scene, and the engine draws them
differently. Both files pass the glTF Validator without errors. They were drawn 240 by 240 pixels on a software renderer (SwiftShader) in
Chrome, with one camera and two lamps. A quick web search found no report of these. The issue tracker was not searched, so please look there first.

## Nothing became the first buffer

An accessor without a buffer starts as zeros. The loader writes "or 0" and lands in buffer view 0, with whatever is stored there.

- Rule: Without a buffer view a sparse accessor starts from zeros (glTF 2.0, "Sparse Accessors"). Proof: `Gltf.sparse_is_plain` in Lean.
- Laws that it breaks: sparse from nothing, sparse morph.
- In the source: `x_ite/Parser/GLTF2Parser.js, line 1062`.
- Pair: [the file](../pairs/gltf/xite-sparse_from_nothing-a.glb), [the same scene rewritten](../pairs/gltf/xite-sparse_from_nothing-b.glb).

A repair that was tried on the published build, after which the laws hold:

```diff
-array      = new TypedArray (bufferView .getBuffer (accessor .componentType), byteOffset, length);
+array = accessor .bufferView === undefined ? new TypedArray (components * count) : new TypedArray (bufferView .getBuffer (accessor .componentType), byteOffset, length);

-stride     = byteStride ? byteStride / TypedArray .BYTES_PER_ELEMENT : components,
+stride = byteStride && accessor .bufferView !== undefined ? byteStride / TypedArray .BYTES_PER_ELEMENT : components,
```

## No material, too bright

A mesh without a material is white metal in the standard. Here it gets a material that is no metal.

- Rule: No material is a material with every default (glTF 2.0, "Default Material"). Proof: by definition of the model.
- Laws that it breaks: no material.
- In the source: `x_ite/Parser/GLTF2Parser.js, line 3764`.
- Pair: [the file](../pairs/gltf/xite-no_material-a.glb), [the same scene rewritten](../pairs/gltf/xite-no_material-b.glb).

A repair that was tried on the published build, after which the laws hold:

```diff
-materialNode   ._metallic  = 0;
```

