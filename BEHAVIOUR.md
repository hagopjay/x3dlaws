# Laws of behaviour: the same scene must do the same thing over time

A picture of a still scene cannot show a clock that never starts, an event heard twice, or a square that stands one frame behind the
finger. X3D's own strength is events, routes, timers, scripts and sensors, so these 58 laws compare what happens over time.

Each law is up to two scenes that must play the same, and the curve that ISO/IEC 19775-1 asks for. A coloured square writes the curve:
where it stands is the value. Every engine plays on a clock that the test holds, so a slow computer gives the same recording as a fast one.

## Results of 31 December 2026

58 laws, 10 and 40 frames a second. "Late" means right, but one or two frames later than it could be.

| Engine | Kept | Late | Broken | No such node | Not recorded |
|---|---|---|---|---|---|
| X_ITE 16.9.3 | 48 | 8 | 2 | | |
| X3DOM 1.8.4-dev | 18 | 24 | 5 | 11 | |
| view3dscene 4.2.0 (2022) | 29 | 4 | 8 | 8 | 9 |
| x3d.threejs, before | 35 | 13 | 8 | 2 | |
| x3d.threejs, repaired | 54 | 4 | | | |
| x3d.babylonjs, before | 35 | 12 | 9 | 2 | |
| x3d.babylonjs, repaired | 54 | 4 | | | |
| x3d.wgpu, before | 43 | 3 | 3 | | 9 |
| x3d.wgpu, repaired | 46 | 3 | | | 9 |

x3d.wgpu and view3dscene ran without a pointer. x3d.wgpu is read through its own recorder (`x3d-view behaviour`), which cannot look
inside a prototype. That law was checked by hand in its pictures. All other engines are read from the picture.

## Causes

- **X_ITE**: a `startTime` or `stopTime` that is written in the file and still to come is not scheduled, because only a change of the
  field is listened to. Sent by a route, both work.
- **X3DOM**: a `startTime` without a `stopTime` never starts the clock. Two nodes that feed each other stop the page with "Maximum call
  stack size exceeded". A trigger that nobody touched fires while the scene loads, which also pauses or stops clocks behind it. The build
  has no Script, EaseInEaseOut or ProximitySensor.
- **view3dscene**: a stopped clock jumps to the end of its cycle. `pauseTime` is ignored. `loop` FALSE ends the clock at once. The same
  ROUTE twice is heard twice. EaseInEaseOut, PositionChaser and PositionDamper send nothing. No ECMAScript.
- **x3d.threejs, x3d.babylonjs** (repaired in x3d.loom, where their engine comes from): the same ROUTE twice was two; stop and pause came
  a frame late; a new `cycleInterval` was ignored while running; `loop` FALSE jumped to the end; vector lists changed shape on the way;
  IntegerSequencer had no `next`; there was no ProximitySensor. three.js alone: a Transform used twice moved in one place. Babylon alone:
  `isActive` of a TouchSensor was TRUE only at the release.
- **x3d.wgpu** (repaired): the last fraction of a cycle could be a hair past 0 in place of 1; a new `cycleInterval` was ignored while running.

## Run it

```bash
node beat/make.mjs run/beat                                        # writes the scenes, slow.json and fast.json
node beat/run.mjs xite run/beat/slow.json run/beat/slow_xite.json  # also x3dom, three, babylon; the same for fast
X3D_VIEW=/path/to/x3d-view python beat/native.py wgpu run/beat/slow.json run/beat/slow_wgpu.json     # or castle, needs view3dscene and a display
node beat/judge.mjs run/beat                                       # the table, and verdict.json
node beat/export.mjs run/beat run/page                             # laws and recordings in a small form, for beat/web/
```

`beat/out/` holds the recordings of the table, `beat/web/` the page that plays them (put it next to `laws.json`, `tapes.json`, a build of
x3d.threejs as `x3d-three.js` and the font Archivo as `archivo.woff2`). The scenes are written in `beat/laws.mjs`.

## Proofs

`lean/Laws/Beat.lean` has 31 theorems. A cascade always ends and no field sends twice in one timestamp. It reaches exactly what the ROUTEs
connect. Order and repeats of ROUTEs do not matter. A clock started at the `cycleTime` of another keeps step with it, a change of speed
keeps the place, and a pause is only a delay. The model has no engine in it: it proves the laws, and the recordings test the engines.

## Limits

- Four seconds of each scene, at two frame rates, on a software renderer.
- Not covered: sound, movies, networks, physics, particles, humanoids, and the other key and string sensors.
- Which item the first `next` picks is not said in the standard, so the law sets the list first.
- What came before: the [NIST conformance scenes](https://www.web3d.org/x3d/content/ConformanceNist/) already test each field of TimeSensor
  and TouchSensor, scene by scene, with a text that says what a person should see. New here is that a program holds the clock, reads the
  result and judges it, for several engines at once. A web search found nobody who did that for X3D. The issue trackers of the engines were
  not searched.
