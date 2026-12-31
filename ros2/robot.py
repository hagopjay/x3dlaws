"""A robot as plain data, its URDF text, and random robots.
robot = {links: {name: {inertial: {m, xyz, rpy, I} | None, shapes: [...]}}, joints: [{name, type, parent, child, xyz, rpy, axis, lo, hi, damping, friction}]}.
I is the full 3 by 3 tensor about the centre of mass, in the frame that rpy turns."""
import math, random, copy
import numpy as np
cp = copy.deepcopy; MOVES = ('revolute', 'continuous', 'prismatic')
def rot(rpy):
    r, p, y = rpy; cr, sr, cp_, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    return np.array([[cy * cp_, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr], [sy * cp_, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr], [-sp, cp_ * sr, cp_ * cr]])
def rpy(R):
    p = math.atan2(-R[2, 0], math.hypot(R[0, 0], R[1, 0]))
    if math.cos(p) > 1e-9: return [math.atan2(R[2, 1], R[2, 2]), p, math.atan2(R[1, 0], R[0, 0])]
    return [math.atan2(math.sin(p) * R[0, 1], R[1, 1]), p, 0.]
def T(xyz=(0, 0, 0), a=(0, 0, 0)): M = np.eye(4); M[:3, :3] = rot(a); M[:3, 3] = xyz; return M
def inv(M): N = np.eye(4); N[:3, :3] = M[:3, :3].T; N[:3, 3] = -M[:3, :3].T @ M[:3, 3]; return N
def about(axis, t):
    a = np.array(axis, float) / np.linalg.norm(axis); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); M = np.eye(4); M[:3, :3] = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K; return M
def put(o, M): o['xyz'] = [float(x) for x in M[:3, 3]]; o['rpy'] = [float(x) for x in rpy(M[:3, :3])]
def num(x, how='%.10g'): s = how % (x + 0.0); return '0' if s in ('-0', '-0.0') else s
def vec(v): return ' '.join(num(x) for x in v)
def origin(o, always=False):
    if not always and not any(o['xyz']) and not any(o['rpy']): return ''
    return f'<origin xyz="{vec(o["xyz"])}" rpy="{vec(o["rpy"])}"/>'
def text(r):
    """the URDF. r['how'] may ask for another spelling of the same data"""
    how = r.get('how', {}); full = how.get('full'); o = ['<?xml version="1.0"?>', f'<robot name="{r.get("name", "robot")}">']; links = list(r['links'].items()); joints = list(r['joints'])
    if 'order' in how: q = random.Random(how['order']); q.shuffle(links); q.shuffle(joints)
    L, J = [], []
    for n, l in links:
        L.append(f'  <link name="{n}">'); i = l['inertial']
        if i:
            I = i['I']; L.append(f'    <inertial>{origin(i, not how.get('short'))}<mass value="{num(i["m"])}"/><inertia ' + ' '.join(f'{k}="{num(I[a][b])}"' for k, a, b in (('ixx', 0, 0), ('ixy', 0, 1), ('ixz', 0, 2), ('iyy', 1, 1), ('iyz', 1, 2), ('izz', 2, 2))) + '/></inertial>')
        for s in l['shapes']:
            g = {'box': lambda: f'<box size="{vec(s["size"])}"/>', 'cylinder': lambda: f'<cylinder radius="{num(s["size"][0])}" length="{num(s["size"][1])}"/>', 'sphere': lambda: f'<sphere radius="{num(s["size"][0])}"/>'}[s['type']]()
            for k in ('visual', 'collision'): L.append(f'    <{k}>{origin(s, full)}<geometry>{g}</geometry></{k}>')
        L.append('  </link>')
    for j in joints:
        J.append(f'  <joint name="{j["name"]}" type="{j["type"]}">{origin(j, full)}<parent link="{j["parent"]}"/><child link="{j["child"]}"/>')
        if j['type'] in MOVES:
            if full or list(j['axis']) != [1, 0, 0]: J.append(f'    <axis xyz="{vec(j["axis"])}"/>')
            lim = f'effort="{num(j.get("effort", 100))}" velocity="{num(j.get("vel", 10))}"'
            J.append(f'    <limit {lim}/>' if j['type'] == 'continuous' else f'    <limit lower="{num(j["lo"])}" upper="{num(j["hi"])}" {lim}/>')
            if full or j.get('damping') or j.get('friction'): J.append(f'    <dynamics damping="{num(j.get("damping", 0))}" friction="{num(j.get("friction", 0))}"/>')
        J.append('  </joint>')
    if how.get('mixed'): L, J = J, L
    if how.get('others'):
        n = next(j['name'] for j in r['joints'] if j['type'] in MOVES); l = next(k for k in r['links'] if k != 'world')
        J += [f'  <gazebo reference="{l}"><mu1>0.3</mu1></gazebo>', f'  <ros2_control name="arm" type="system"><hardware><plugin>mock_components/GenericSystem</plugin></hardware><joint name="{n}"><command_interface name="position"/><state_interface name="position"/></joint></ros2_control>', f'  <transmission name="t1"><type>transmission_interface/SimpleTransmission</type><joint name="{n}"><hardwareInterface>PositionJointInterface</hardwareInterface></joint><actuator name="m1"><mechanicalReduction>50</mechanicalReduction></actuator></transmission>']
    out = '\n'.join(o + L + J + ['</robot>', ''])
    if how.get('spelling'):
        import re
        out = re.sub(r'(?<=[ "])(-?\d+\.\d+)(?=[ "])', lambda m: '%.12e' % float(m[1]), out).replace('version="1.000000000000e+00"', 'version="1.0"'); out = out.replace(' xyz="', '\n      xyz="  ').replace('<link', '<!-- a note --><link').replace('/>', ' />')
    return out
# ---------------------------------------------------------------- random robots
def brick(q, m, size, a=(0, 0, 0)):
    """the tensor of a box of even mass"""
    x, y, z = size; return (np.diag([y * y + z * z, x * x + z * z, x * x + y * y]) * m / 12).tolist()
def angles(q): return [q.choice([0, 0, math.pi / 2, -math.pi / 2, math.pi, round(q.uniform(-3, 3), 3)]) for _ in 'rpy']
def spot(q, s=.4): return [round(q.uniform(-s, s), 3) for _ in 'xyz']
def link(q, plain=False):
    size = [round(q.uniform(.04, .3), 3) for _ in 'xyz']; m = round(q.uniform(.3, 4), 3); at = {'xyz': spot(q, .2), 'rpy': [0, 0, 0] if plain or q.random() < .4 else angles(q)}
    return {'inertial': {'m': m, **cp(at), 'I': brick(q, m, size)}, 'shapes': [{'type': 'box', 'size': size, **cp(at)}] if q.random() < .8 else [{'type': 'cylinder', 'size': [size[0] / 2, size[2]], **cp(at)}]}
def robot(seed, joints=4, fixed=2):
    q = random.Random(seed); L = {'world': {'inertial': None, 'shapes': []}, 'base': link(q)}; J = [{'name': 'mount', 'type': 'fixed', 'parent': 'world', 'child': 'base', 'xyz': [0, 0, 0], 'rpy': [0, 0, 0]}]; names = ['base']
    kinds = [q.choice(['revolute'] * 5 + ['prismatic'] * 2 + ['continuous'] * 2) for _ in range(q.randint(2, joints))] + ['fixed'] * q.randint(0, fixed); q.shuffle(kinds)
    for i, k in enumerate(kinds):
        n = f'l{i}'; L[n] = link(q); up = q.choice(names[-2:]); names.append(n); j = {'name': f'j{i}', 'type': k, 'parent': up, 'child': n, 'xyz': spot(q), 'rpy': angles(q) if q.random() < .7 else [0, 0, 0]}
        if k in MOVES:
            a = q.choice([[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, -1], 'any']); j['axis'] = a if a != 'any' else (lambda v: (v / np.linalg.norm(v)).round(9).tolist())(np.array([q.uniform(-1, 1) for _ in 'xyz']))
            w = .4 if k == 'prismatic' else 2.6; j['lo'] = -round(q.uniform(.3, 1) * w, 3); j['hi'] = round(q.uniform(.3, 1) * w, 3); j['damping'] = q.choice([0, round(q.uniform(.01, 1), 3)]); j['friction'] = q.choice([0, 0, round(q.uniform(.01, .5), 3)])
        J.append(j)
    return {'links': L, 'joints': J}
def movable(r): return [j for j in r['joints'] if j['type'] in MOVES]
def poses(r, q):
    """where every link is, for the joint values q"""
    X = {'world': np.eye(4)}; left = list(r['joints'])
    while left:
        for j in list(left):
            if j['parent'] in X:
                M = X[j['parent']] @ T(j['xyz'], j['rpy']); v = q.get(j['name'], 0.)
                if j['type'] == 'prismatic': a = np.array(j['axis'], float); M = M @ T(a / np.linalg.norm(a) * v)
                elif j['type'] in MOVES: M = M @ about(j['axis'], v)
                X[j['child']] = M; left.remove(j)
    return X
# ---------------------------------------------------------------- what a robot is, from masses and places
def matter(bodies, fk, names, q, g=9.81, h=1e-5):
    """mass matrix and weight torque from bodies {name: (m, com, I about com in the body's frame)} and a function fk(q) -> {name: 4x4}.
    The speed of each body comes from small steps of the joints."""
    X = fk(q); n = len(names); M = np.zeros((n, n)); G = np.zeros(n); J = {b: np.zeros((6, n)) for b in bodies}
    for k, nm in enumerate(names):
        up, dn = fk({**q, nm: q[nm] + h}), fk({**q, nm: q[nm] - h})
        for b, (m, c, I) in bodies.items():
            cu, cd = (up[b] @ [*c, 1])[:3], (dn[b] @ [*c, 1])[:3]; J[b][:3, k] = (cu - cd) / (2 * h); W = (up[b][:3, :3] - dn[b][:3, :3]) / (2 * h) @ X[b][:3, :3].T; J[b][3:, k] = [W[2, 1], W[0, 2], W[1, 0]]
    for b, (m, c, I) in bodies.items():
        R = X[b][:3, :3]; A = np.zeros((6, 6)); A[:3, :3] = m * np.eye(3); A[3:, 3:] = R @ np.array(I) @ R.T; M += J[b].T @ A @ J[b]; G += J[b][2] * m * g
    return M, G
def own(r, q):
    """the answer of the definition itself"""
    N = [j['name'] for j in movable(r)]; B = {}
    for n, l in r['links'].items():
        i = l['inertial']
        if i: R = rot(i['rpy']); B[n] = (i['m'], i['xyz'], R @ np.array(i['I']) @ R.T)
    M, G = matter(B, lambda x: poses(r, x), N, q); return N, M, G
