# x3dlaws: draw it twice, compare it with itself

A test for 3D engines that needs no reference picture. It speaks X3D and glTF.

Take a scene. Rewrite it by a law that must keep its meaning, for example "one Transform is seven simple ones". Let one
engine draw both files. If the pictures differ, the engine is wrong.

**glTF has a page of its own: [GLTF.md](GLTF.md)**, with 131 laws, eight engines, a check for your own .glb, and repairs that were tried
inside other people's engines. The rest of this page is about X3D.

Three more formats have a part of their own, with laws, engines, proofs and drafts of reports:

- **[USD.md](USD.md)**: one stage, layered in other ways
- **[ROS2.md](ROS2.md)**: one robot file, twelve ways into a simulator
- **[IFC.md](IFC.md)**: one building, six geometry engines, and a tool that mends files

X3D scenes also move: **[BEHAVIOUR.md](BEHAVIOUR.md)** has 58 laws for what happens over time, played by six engines on a clock that the test holds.

And they meet: **[MEETING.md](MEETING.md)** is one X3D scene that carries USD, glTF, ROS and IFC files and gives each back, byte for byte.

There are 106 laws for X3D, each with its clause of ISO/IEC 19775-1. 69 of them rest on a theorem in [Lean 4](lean/), 27 hold by the
way the model is written, 8 are rules of the file format, and 2 are still to be proved. `python x3dlaws laws` lists them all.

## What it found on 29 December 2026

636 random pairs, 1,272 pictures for each engine, 240 by 240 pixels, on a software renderer.

| Engine | Laws broken | After the fixes |
|---|---|---|
| X_ITE 16.9.3 | 0 |  |
| x3d.threejs 59b880b | 4 | 0 |
| x3d.babylonjs 5be84c9 | 11 | 0 |
| x3d.wgpu fe78176 | 2 | 0 |
| X3DOM 1.8.4-dev 4b27e03 | 18 | left as it is, [a report](X3DOM.md) is drafted |

[FINDINGS.md](FINDINGS.md) has every cause with the smallest pair that shows it. The pairs are in [pairs/](pairs/).

## Run it

You need Python 3.10 or newer and Node 22 or newer. Lean is only needed for the proofs and the exact pictures.

```bash
pip install -r requirements.txt
npm install && npx playwright install chromium     # or set CHROME_PATH to a Chrome that you have
python x3dlaws write run 6                         # 636 pairs
bash engines/xite.sh run/in run/xite               # let X_ITE draw them
python x3dlaws judge run xite                      # exit code 1 when a law is broken
```

`python x3dlaws write run 6 --law center --law "far level"` writes some laws only.

- **X_ITE** comes with `npm install`.
- **X3DOM**: put `x3dom-full.js` and `x3dom.css` into `engines/files/`. Use the full build. The small one leaves out ElevationGrid and more.
- **x3d.threejs** and **x3d.babylonjs**: run `npm run build:embed` there, and copy `dist-embed/x3d-three.js` or `dist-embed/x3d-babylon.js` into `engines/files/`.
- **x3d.wgpu**: `X3D_VIEW=/path/to/x3d-view bash engines/wgpu.sh run/in run/wgpu`.

## Add an engine

Write `engines/NAME.sh INDIR OUTDIR`. It draws every `INDIR/*.x3d` as `OUTDIR/<same name>.png`, square and of any one size.
Give files whose name ends in `_t` about two seconds, because they hold a clock. That is all.

## Shrink a find

```bash
python x3dlaws shrink run babylon "scale axes"
```

It makes the scene smaller, never the pair. The law is applied again to every smaller scene, so both files of each step still
mean the same, and the smallest pair is as valid as the first.

## How two pictures are compared

A pixel counts only if no pixel within one step of it in the other picture is within 40 of 255 in every colour. Twelve
such pixels are a difference. So smooth edges and rounding do not count, and a shape that moved by three pixels does.

## The proofs

`lean/Laws/Scene.lean` says what a scene means: a function `mean` from the tree of nodes to coloured faces in the world. The
other files prove that the rewrites leave it unchanged. Two theorems worth reading:

- `strip`: over a convex face with any number of corners, the zigzag strip covers exactly the same points as the face.
- `seven_factors`: one Transform is seven simple ones, for every number system in which the usual rules of arithmetic hold.

```bash
cd lean && lake build                              # checks every proof, a few seconds
python x3dlaws exact run xite                      # compares with the exact pictures that the same function gives
```

## What it cannot say

- A bug that hits both files in the same way stays hidden. The exact pictures catch some of those, for plain scenes only.
- The laws are a choice. Text, sound, physics, humanoids and geospatial nodes have none yet.
- Lean proves the laws for the model. That the model says what the standard says is for people to check.
  X_ITE keeps every law, and it shares no code with the model.

## Where the idea comes from

This is metamorphic testing. [GraphicsFuzz](https://multicore.doc.ic.ac.uk/publications/oopsla-17.html) used it on the shader
compilers of graphics drivers.

## Licence

MIT
