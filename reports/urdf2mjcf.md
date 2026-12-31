<!-- A draft. Nobody has sent it. -->
# urdf2mjcf 0.2.39: seven things a URDF says that do not reach MuJoCo

All are in `convert.py`, and all are repaired in `ros2/fixes/urdf2mjcf.patch`.

1. **No `<axis>`.** URDF's default is x. No `axis` is written, so MuJoCo takes z. An `<axis>` without `xyz` gives `0 0 1`.
2. **Mixed terms of the inertia** are dropped, with a warning. MuJoCo takes `fullinertia`, but not together with `quat`, so the turn of the origin has to be worked in.
3. **`<dynamics>`**: damping and friction are dropped. They are `damping` and `frictionloss` in MJCF.
4. **`<inertial>` without `<origin>`**: MuJoCo refuses the file with "required attribute missing: 'pos'".
5. **No collision shapes**: the lowest point is infinite, and so is the height at which the robot is put.
6. **Root link called `world`**, as is usual in ROS: MuJoCo refuses a body of that name.
7. **Links without `<inertial>`** get a mass from their shapes. In URDF they have none. The compiler option `inertiafromgeom="false"` settles it.

Before: 12 of 29 laws broken. After: none, in 580 pairs. On 71 robots of example-robot-data it was 21 as written, 27 different and 23 refused. After the repair it is 47, 0 and 24, the same 24 that MuJoCo itself refuses. The library's own tests were not run.
