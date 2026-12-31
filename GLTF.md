# The same check for glTF

131 laws of glTF 2.0 and its extensions: 60 rest on a theorem in [Lean](lean/Laws/Gltf.lean), 43 hold by the way the model is written,
18 are rules of the file format, and 10 are still to be proved. [LAWS-GLTF.md](LAWS-GLTF.md) lists them all.

## What it found on 31 December 2026

524 random pairs for each engine, 240 by 240 pixels, on a software renderer.

| Engine | Laws broken | Refused | Not asked |
|---|---|---|---|
| Babylon.js 9.40.0 | 0 | 0 | 0 |
| three.js r188 | 2 | 0 | 0 |
| Khronos glTF Sample Renderer 1.2.0 | 2 | 0 | 0 |
| X_ITE 16.9.3 | 3 | 0 | 14 |
| x3d.wgpu, repaired | 0 | 0 | 14 |
| PlayCanvas 2.25.0 | 9 | 0 | 0 |
| CesiumJS 1.148.1 | 9 | 10 | 0 |
| Filament 1.53.4 | 18 | 0 | 2 |
| x3d.wgpu fe78176, before | 25 | 0 | 14 |

Refused means that the engine says it does not know a required extension, as the standard asks. Not asked: X_ITE and x3d.wgpu do not play
the animation of a file here, and the JavaScript interface of Filament 1.53.4 cannot tell the scenes of a file apart. A few broken laws are shortcuts
on purpose, such as normals on a bone that is scaled unevenly. They count in the table and are not reported as bugs.

The finds, with the smallest pair for each and a repair where one was tried: [three.js](reports/three.md), [Khronos glTF Sample Renderer](reports/khronos.md), [PlayCanvas](reports/playcanvas.md), [Filament](reports/filament.md), [CesiumJS](reports/cesium.md), [X_ITE](reports/xite.md).
Nobody has sent these reports yet.

## Would it notice a new bug?

120 faults were planted in the glTF loader of three.js, one at a time and at random: a sign turned round, a number off by one, a line left out.

| What happened | Faults |
|---|---|
| A law was broken | 47 |
| The engine stopped with an error | 22 |
| A picture changed, and no law was broken | 3 |
| No picture changed at all | 48 |

69 of the 72 faults that anyone could see were noticed, without a single reference picture. `node gltf/plant.mjs` does it again.

## Run it

```bash
npm install && npx playwright install chromium     # or set CHROME_PATH
node gltf/setup.mjs                                # links the engines
bash gltf/par.sh three $PWD/out 4                  # 4 pairs of every law, in 4 processes
node gltf/model.mjs model.glb three,babylon        # your own model, exit code 1 when a law is broken
node gltf/model.mjs model.glb three --row          # 30 laws one after another
(cd gltf && node shrink.mjs ../out "three|sparse with steps|0")   # the smallest pair
node gltf/fixes.mjs three                          # the repairs, tried inside the engine
node gltf/check.mjs                                # the glTF Validator on every pair
```

A pixel counts only if the other picture has nothing like it within one pixel. 16 such pixels are a difference, and 24 for a model of your own,
which is drawn 320 by 320.

## Add an engine

Write a function in `gltf/view.html` that loads the bytes of a .glb and draws them once. An engine with a command line goes the way of `x3d.wgpu`
in `gltf/run1.mjs`.
