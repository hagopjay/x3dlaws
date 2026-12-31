"""Where each law stands. A name: a theorem of lean/Laws/Robot.lean. D: true by the way the model is written, so the model is the claim.
F: a rule of the file format, outside the model."""
P = {'turned mass frame': 'turned_tensor', 'straight mass frame': 'turned_tensor', 'main axes': 'turned_tensor', 'body in two': 'body_in_two', 'fixed joint melted': 'body_in_two', 'bare frame': 'bare_frame', 'bare frame between': 'bare_frame',
     'link frame moved': 'frame_moved', 'slider frame moved': 'frame_moved', 'axis along x': 'axis_carried', 'axis the other way': 'axis_other_way', 'other zero': 'other_zero', 'other angles': 'other_angles', 'full turn': 'full_turn_rpy', 'joint in two': 'joint_in_two',
     'box on its side': 'box_on_its_side', 'no shapes': 'D', 'box in two': 'box_in_two', 'other order': 'D', 'new names': 'D', 'same name twice': 'D', 'defaults written out': 'F', 'numbers and notes': 'F', 'free joint': 'D', 'noughts written out': 'grams', 'noughts on noughts': 'grams', 'origin left out': 'F', 'grams': 'grams', 'tags for others': 'F'}
def check():
    """names that do not fit: laws without an entry, entries without a law, entries that name no theorem"""
    import re, os; from laws import LAWS
    T = set(re.findall(r'^theorem ([\w.]+)', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lean', 'Laws', 'Robot.lean')).read(), re.M))
    return [l for l in LAWS if l not in P], [l for l in P if l not in LAWS], sorted({v for v in P.values() if v not in ('D', 'F') and v not in T})
if __name__ == '__main__':
    import collections; from laws import LAWS; print(check(), collections.Counter('proved' if len(v) > 1 else v for v in P.values()))
    W = {'D': 'by definition of the model', 'F': 'file format'}
    t = '# The 29 laws of robot files\n\nWhat a URDF file means is taken from the [ROS description of URDF](https://wiki.ros.org/urdf/XML). Two files are the same robot when the mass matrix, the torques against gravity and the places of all links agree at every pose.\n\n| Law | What it says | Part of the file | Where it stands |\n| --- | --- | --- | --- |\n'
    for k, v in LAWS.items(): t += f"| {k} | {v['says']} | {v['rule']} | {W.get(P[k]) or '`Robot.' + P[k] + '` in Lean'} |\n"
    open('../LAWS-ROBOT.md', 'w').write(t + '\n`noughts written out` and `noughts on noughts` use `grams` with the factor 0. The theorems are about exact numbers. The checks allow for rounding.\n')
