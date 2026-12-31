# One robot, twelve readings

A robot file can be written in many ways that mean the same robot. This part rewrites random robots by 29 laws, sends both files down twelve routes from URDF to a simulator, and compares what comes out: the mass matrix, the torque against gravity, and the place of every link, at several poses.

| Route | Laws broken | Real robots: as written / different / refused |
| --- | --- | --- |
| KDL, by ROS 2's kdl_parser | 0 | 71 / 0 / 0 |
| Pinocchio 4.1.0 | 0 | 71 / 0 / 0 |
| MuJoCo 4.1.0 | 0 | 47 / 0 / 24 |
| Drake 1.60.0 | 0 | 63 / 7 / 1 |
| Newton 1.9.0 | 0 | 58 / 13 / 0 |
| urdf-usd-converter 0.4.0, then Newton | 0 | 56 / 15 / 0 |
| MuJoCo, mujoco-usd-converter 0.11.0, then Newton | 0 | 40 / 7 / 24 |
| LightUSD urdf-to-usd, then Newton | 0 | 58 / 13 / 0 |
| Gazebo, by sdformat 16.1 | 0, and 2 where it refuses the file | 53 / 3 / 15 |
| PyBullet 3.2.7 | 5 | 55 / 15 / 1 |
| DART 6.20.6 | 5 | 58 / 13 / 0 |
| urdf2mjcf 0.2.39 | 12, repaired 0 | 21 / 27 / 23, repaired 47 / 0 / 24 |

28 of the 71 robots hold an inertia tensor that no body can have. That accounts for all differences of Newton and the USD routes, and for all of Drake's but one, where Drake counts the inertia of the motor that the file gives.

## Run it

```
python check.py pinocchio 20            # 29 laws, 20 pairs each
python check.py bullet 20 --law "bare frame"
python real.py FOLDER_OF_URDFS          # real robots on every route
python bare.py in.urdf out.urdf         # mends links without mass for PyBullet and DART
python arm.py arm.json                  # the falling arm of the page
```

Run in `ros2/`. `SIM_PYTHON` is a Python with mujoco, drake, pin, pybullet, dartpy, newton, urdf-usd-converter (with tinyobjloader 2.0.0rc13), mujoco-usd-converter and urdf2mjcf. `ROS_PYTHON` is one of a robostack Jazzy environment with sdformat. `KDL_READ` is `engines/kdl/kdl_read.cpp`, built against kdl_parser. `URDF_TO_USD` is LightUSD's tool. A route whose program is missing fails alone.

The laws are in [LAWS-ROBOT.md](LAWS-ROBOT.md), the theorems in `lean/Laws/Robot.lean`, and drafts for the makers in `reports/`.

## Limits

Only what moves a robot is compared. Contacts, meshes, limits and motors are not. The routes to USD are read back by Newton, so a difference there could be Newton's. The falling arm uses one integrator for all routes, so it shows how the file was read and not how a simulator steps.
