<!-- A draft. Nobody has sent it. -->
# Filament 1.53.4 (npm), read again in the source of main: 4 finds from pairs of files that must look alike

Each find is a pair of small .glb files. The standard says that both describe the same scene, and the engine draws them
differently. Both files pass the glTF Validator without errors. They were drawn 240 by 240 pixels on a software renderer (SwiftShader) in
Chrome, with one camera and two lamps. A quick web search found no report of these. The issue tracker was not searched, so please look there first.

## A smooth curve takes the wrong path

The spline multiplies its tangents by the place between two keys. The standard asks for the time between them. Every animation with smooth keys and long steps moves differently.

- Rule: A cubic spline whose tangents point along the line is the line (glTF 2.0, "Animations"). Proof: `Gltf.straight_spline` in Lean.
- Laws that it breaks: straight spline, bent spline.
- In the source: `libs/gltfio/include/gltfio/math.h, cubicSpline`.
- Pair: [the file](../pairs/gltf/filament-straight_spline-a.glb), [the same scene rewritten](../pairs/gltf/filament-straight_spline-b.glb).
- State: not fixed. No repair was tried.

## Glow applied twice

The loader multiplies the glow by its strength, and then the material multiplies it by the strength again.

- Rule: A strength of 2 is twice the factor (extension KHR_materials_emissive_strength). Proof: `Gltf.emissive_strength` in Lean.
- Laws that it breaks: emissive strength.
- In the source: `libs/gltfio/src/AssetLoader.cpp, line 1811, and base.mat.in, line 140`.
- Pair: [the file](../pairs/gltf/filament-emissive_strength-a.glb), [the same scene rewritten](../pairs/gltf/filament-emissive_strength-b.glb).
- State: not fixed. No repair was tried.

## Turned first, scaled later

The standard scales a picture, then turns it, then moves it. Here the turn comes first, which bends every picture with an uneven scale.

- Rule: Scale first, then the turn, then the move (extension KHR_texture_transform). Proof: `Gltf.picture_all_at_once` in Lean.
- Laws that it breaks: picture, all at once.
- In the source: `libs/gltfio/include/gltfio/math.h, matrixFromUvTransform`.
- Pair: [the file](../pairs/gltf/filament-picture_all_at_once-a.glb), [the same scene rewritten](../pairs/gltf/filament-picture_all_at_once-b.glb).
- State: not fixed. No repair was tried.

## Shared picture, washed-out colours

Two textures may use one picture. Here the second one comes out too light, as if its colours were read by the wrong curve. The boom box found this in 1.53.4. The cause was not looked up.

- Rule: Two textures may share a picture and a sampler (glTF 2.0, "Textures"). Proof: a rule of the file format.
- Laws that it breaks: each its own texture. Seen with the boombox of the Khronos sample assets, not in the random scenes.
- Not looked up in the source.
- Pair: [the file](../pairs/gltf/filament-each_its_own_texture-a.glb), [the same scene rewritten](../pairs/gltf/filament-each_its_own_texture-b.glb).
- State: not fixed. No repair was tried.

