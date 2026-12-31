# The 29 laws of robot files

What a URDF file means is taken from the [ROS description of URDF](https://wiki.ros.org/urdf/XML). Two files are the same robot when the mass matrix, the torques against gravity and the places of all links agree at every pose.

| Law | What it says | Part of the file | Where it stands |
| --- | --- | --- | --- |
| turned mass frame | The frame of a tensor may be turned, when the tensor is turned back. | inertial/origin | `Robot.turned_tensor` in Lean |
| straight mass frame | A tensor may be written without a turn, with its mixed terms. | inertial/origin | `Robot.turned_tensor` in Lean |
| main axes | A tensor may be written along its main axes, without mixed terms. | inertial/inertia | `Robot.turned_tensor` in Lean |
| body in two | A body may be cut in two, held together by a fixed joint, when the masses and tensors add up. | joint/fixed | `Robot.body_in_two` in Lean |
| fixed joint melted | What a fixed joint holds may be written into the link that holds it. | joint/fixed | `Robot.body_in_two` in Lean |
| bare frame | A link without mass on a fixed joint is only a name for a place. | link | `Robot.bare_frame` in Lean |
| bare frame between | A joint may hang on a link without mass that is fixed to the body. | link | `Robot.bare_frame` in Lean |
| link frame moved | The frame of a link may be put elsewhere along its axis and turned, when all it holds and the axis follow. | joint/origin | `Robot.frame_moved` in Lean |
| slider frame moved | The frame of a link on a slider may be put anywhere. | joint/origin | `Robot.frame_moved` in Lean |
| axis along x | Every axis may be x, when the frames are turned to it. | joint/axis | `Robot.axis_carried` in Lean |
| axis the other way | An axis may point the other way, when the limits change places and sign. | joint/axis | `Robot.axis_other_way` in Lean |
| other zero | The zero of a joint may be elsewhere, when its origin and its limits move along. | joint/limit | `Robot.other_zero` in Lean |
| other angles | Roll, pitch and yaw have a second set for the same turn. | origin/rpy | `Robot.other_angles` in Lean |
| full turn | A full turn more changes nothing. | origin/rpy | `Robot.full_turn_rpy` in Lean |
| joint in two | The way to a joint may be walked in two steps. | joint/fixed | `Robot.joint_in_two` in Lean |
| box on its side | A box may lie on its side with its sizes changed round. | geometry/box | `Robot.box_on_its_side` in Lean |
| no shapes | When a link gives its mass, what it looks like does not matter for how it moves. | link/inertial | by definition of the model |
| box in two | A box may be two boxes side by side. | geometry/box | `Robot.box_in_two` in Lean |
| other order | Links and joints may stand in any order. | robot | by definition of the model |
| new names | Links and joints may have other names. | name | by definition of the model |
| same name twice | A joint may have the name of its link. | name | by definition of the model |
| defaults written out | What is left out may be written: origin 0 0 0, axis 1 0 0, damping 0, friction 0. | schema | file format |
| numbers and notes | Numbers may be written with an exponent, and notes and blanks may stand between. | XML | file format |
| free joint | A continuous joint is a revolute joint without limits. Inside them both move alike. | joint/continuous | by definition of the model |
| noughts written out | A link without mass may also say so: a mass of 0 and a tensor of 0. | inertial/mass | `Robot.grams` in Lean |
| noughts on noughts | The same holds when a link without mass is fixed to another one without mass, such as a flange and a tool frame. | inertial/mass | `Robot.grams` in Lean |
| origin left out | A centre of mass at the origin of the link need not be written. | inertial/origin | file format |
| grams | A robot a thousand times lighter has a thousandth of the mass matrix and of the weight. | inertial/mass | `Robot.grams` in Lean |
| tags for others | What is written for Gazebo or for ros2_control does not change the robot. | robot | file format |

`noughts written out` and `noughts on noughts` use `grams` with the factor 0. The theorems are about exact numbers. The checks allow for rounding.
