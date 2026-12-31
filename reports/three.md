<!-- A draft. Nobody has sent it. -->
# three.js r188: one find from pairs of files that must look alike

Each find is a pair of small .glb files. The standard says that both describe the same scene, and the engine draws them
differently. Both files pass the glTF Validator without errors. They were drawn 240 by 240 pixels on a software renderer (SwiftShader) in
Chrome, with one camera and two lamps. A quick web search found no report of these. The issue tracker was not searched, so please look there first.

## Points torn away

Points and normals share one buffer, and two points are replaced. The loader copies the whole mixed buffer and then reads it as if it held only points.

- Rule: A sparse accessor may lie on a buffer view with byteStride (glTF 2.0, "Sparse Accessors"). Proof: `Gltf.sparse_is_plain` in Lean.
- Laws that it breaks: sparse with steps.
- In the source: `examples/jsm/loaders/GLTFLoader.js, line 3290`.
- Pair: [the file](../pairs/gltf/three-sparse_with_steps-a.glb), [the same scene rewritten](../pairs/gltf/three-sparse_with_steps-b.glb).

A repair that was tried on the published build, after which the laws hold:

```diff
-bufferAttribute = new BufferAttribute( bufferAttribute.array.slice(), bufferAttribute.itemSize, bufferAttribute.normalized );
+bufferAttribute = bufferAttribute.isInterleavedBufferAttribute ? bufferAttribute.clone() : new BufferAttribute( bufferAttribute.array.slice(), bufferAttribute.itemSize, bufferAttribute.normalized );
```

