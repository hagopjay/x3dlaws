<!-- A draft. Nobody has sent it. -->
# PyBullet 3.2.7 and DART 6.20.6: a URDF link without `<inertial>` gets 1 kg and 1 kg m²

The [description of URDF](https://wiki.ros.org/urdf/XML/link) says that a link without `<inertial>` has zero mass and zero inertia. ROS files use such links as names for places: `tool0`, `flange`, camera and IMU frames. Both readers give each of them a mass of 1 kg and an inertia of 1 kg m². When it hangs on a fixed joint below a moving one, every joint above it carries that weight.

| Robot, joint | As written | As read |
| --- | --- | --- |
| Unitree G1 (29 joints), `waist_yaw_joint` | 0.261 kg m² | 3.266 kg m² |
| centauro, `torso_yaw` | 1.288 kg m² | 4.402 kg m² |

Of 43 real robots with possible tensors, 9 are read wrong by both. PyBullet prints a warning. In DART it is `DartLoader::Options::mDefaultInertia`.

**Smallest case.** Any arm, plus `<link name="tool0"/>` on a fixed joint at its tip. Compare the mass matrix with and without it.

**Suggestion.** For a link that hangs on a fixed joint, take 0. Keep the default for links that move on their own, where the solver needs a mass. A warning that names the joint above would help too.

**Until then.** `python ros2/bare.py in.urdf out.urdf` writes a microgram into such links. With it DART reads 71 of 71 robots as written, and PyBullet all 43.
