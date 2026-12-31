"""The laws. Each takes a robot and gives back the same robot written in another way, or None when it does not fit.
A law returns (first, second, how). how: sign {joint: -1}, zero {joint: shift} (value in the second = sign * value in the first + shift),
tip {link: T} (place in the second = place in the first * T), name {old: new}."""
import random, math
import numpy as np
from robot import *
LAWS = {}
def law(name, fam, rule, says):
    def d(f): LAWS[name] = dict(f=f, fam=fam, rule=rule, says=says); return f
    return d
def some(r, w, kinds=None): c = [j for j in w['joints'] if (j['type'] in (kinds or MOVES))]; return r.choice(c) if c else None
def heavy(r, w): c = [n for n, l in w['links'].items() if l['inertial']]; return r.choice(c)
def turn(r): return about(r.choice([[1, 0, 0], [0, 1, 0], [0, 0, 1], [r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(.1, 1)]]), r.choice([math.pi / 2, math.pi, -math.pi / 2, r.uniform(-3, 3)]))
def shift(w, n, M):
    """link n gets another frame: M is the new frame in the old one"""
    N = inv(M)
    for o in [w['links'][n]['inertial'], *w['links'][n]['shapes']]:
        if o: put(o, N @ T(o['xyz'], o['rpy']))
    for j in w['joints']:
        if j['parent'] == n: put(j, N @ T(j['xyz'], j['rpy']))
        if j['child'] == n: put(j, T(j['xyz'], j['rpy']) @ M)
def plus(parts):
    """several bodies as one, in one frame: masses add, and the tensor of each is moved to the common centre"""
    m = sum(p[0] for p in parts); c = sum(p[0] * np.array(p[1]) for p in parts) / m; I = np.zeros((3, 3))
    for k, x, A in parts: d = np.array(x) - c; I += np.array(A) + k * (d @ d * np.eye(3) - np.outer(d, d))
    return m, c, I
def body(i, M=np.eye(4)): X = M @ T(i['xyz'], i['rpy']); return i['m'], X[:3, 3], X[:3, :3] @ np.array(i['I']) @ X[:3, :3].T
# ---------------------------------------------------------------- frames
@law('turned mass frame', 'mass', 'inertial/origin', 'The frame of a tensor may be turned, when the tensor is turned back.')
def _(w, r):
    b = cp(w); i = b['links'][heavy(r, b)]['inertial']; R = turn(r)[:3, :3]; X = T(i['xyz'], i['rpy']); X[:3, :3] = X[:3, :3] @ R; put(i, X); i['I'] = (R.T @ np.array(i['I']) @ R).tolist(); return w, b, {}
@law('straight mass frame', 'mass', 'inertial/origin', 'A tensor may be written without a turn, with its mixed terms.')
def _(w, r):
    b = cp(w); n = 0
    for l in b['links'].values():
        i = l['inertial']
        if i and any(i['rpy']): R = rot(i['rpy']); i['I'] = (R @ np.array(i['I']) @ R.T).tolist(); i['rpy'] = [0., 0., 0.]; n += 1
    return (w, b, {}) if n else None
@law('main axes', 'mass', 'inertial/inertia', 'A tensor may be written along its main axes, without mixed terms.')
def _(w, r):
    a = cp(w)
    for l in a['links'].values():
        i = l['inertial']
        if i: R = turn(r)[:3, :3]; X = T(i['xyz'], i['rpy']); X[:3, :3] = X[:3, :3] @ R; put(i, X); i['I'] = (R.T @ np.array(i['I']) @ R).tolist()
    b = cp(a)
    for l in b['links'].values():
        i = l['inertial']
        if i:
            v, V = np.linalg.eigh(np.array(i['I'])); V = V if np.linalg.det(V) > 0 else V * [1, 1, -1]; X = T(i['xyz'], i['rpy']); X[:3, :3] = X[:3, :3] @ V; put(i, X); i['I'] = np.diag(v).tolist()
    return a, b, {}
@law('body in two', 'mass', 'joint/fixed', 'A body may be cut in two, held together by a fixed joint, when the masses and tensors add up.')
def _(w, r):
    b = cp(w); n = heavy(r, b); l = b['links'][n]; m, c, I = body(l['inertial']); f = r.uniform(.2, .8); d = np.array([r.uniform(-.05, .05) for _ in 'xyz']); m1, m2 = f * m, (1 - f) * m
    c1, c2 = c + d * (1 - f), c - d * f; rest = I - sum(k * ((x - c) @ (x - c) * np.eye(3) - np.outer(x - c, x - c)) for k, x in ((m1, c1), (m2, c2)))
    if np.linalg.eigvalsh(np.trace(rest) / 2 * np.eye(3) - rest).min() < 1e-6: return
    X = T([r.uniform(-.2, .2) for _ in 'xyz']) @ turn(r); Y = inv(X); l['inertial'] = {'m': m1, 'xyz': c1.tolist(), 'rpy': [0., 0., 0.], 'I': (f * rest).tolist()}
    q = {'m': m2, 'I': ((1 - f) * Y[:3, :3] @ rest @ Y[:3, :3].T).tolist(), 'rpy': [0., 0., 0.], 'xyz': (Y @ [*c2, 1])[:3].tolist()}; b['links']['half'] = {'inertial': q, 'shapes': []}; j = {'name': 'glue', 'type': 'fixed', 'parent': n, 'child': 'half'}; put(j, X); b['joints'].append(j); return w, b, {}
@law('fixed joint melted', 'mass', 'joint/fixed', 'What a fixed joint holds may be written into the link that holds it.')
def _(w, r):
    b = cp(w); c = [j for j in b['joints'] if j['type'] == 'fixed' and j['parent'] != 'world']
    if not c: return
    for j in c:
        X = T(j['xyz'], j['rpy']); p, k = b['links'][j['parent']], b['links'].pop(j['child']); m, x, I = plus([body(p['inertial']), body(k['inertial'], X)]); p['inertial'] = {'m': m, 'xyz': x.tolist(), 'rpy': [0., 0., 0.], 'I': I.tolist()}
        for s in k['shapes']: put(s, X @ T(s['xyz'], s['rpy'])); p['shapes'].append(s)
        b['joints'].remove(j)
        for o in b['joints']:
            if o['parent'] == j['child']: o['parent'] = j['parent']; put(o, X @ T(o['xyz'], o['rpy']))
    return w, b, {}
@law('bare frame', 'mass', 'link', 'A link without mass on a fixed joint is only a name for a place.')
def _(w, r):
    b = cp(w); n = heavy(r, b); j = {'name': 'tool_mount', 'type': 'fixed', 'parent': n, 'child': 'tool'}; put(j, T(spot(r)) @ turn(r)); b['links']['tool'] = {'inertial': None, 'shapes': []}; b['joints'].append(j); return w, b, {}
@law('bare frame between', 'mass', 'link', 'A joint may hang on a link without mass that is fixed to the body.')
def _(w, r):
    b = cp(w); j = some(r, b); X = T(spot(r)) @ turn(r); k = {'name': 'arm_mount', 'type': 'fixed', 'parent': j['parent'], 'child': 'between'}; put(k, X); b['links']['between'] = {'inertial': None, 'shapes': []}; put(j, inv(X) @ T(j['xyz'], j['rpy'])); j['parent'] = 'between'; b['joints'].append(k); return w, b, {}
# ---------------------------------------------------------------- joints
@law('link frame moved', 'joints', 'joint/origin', 'The frame of a link may be put elsewhere along its axis and turned, when all it holds and the axis follow.')
def _(w, r):
    b = cp(w); j = some(r, b, ('revolute', 'continuous')); 
    if not j: return
    a = np.array(j['axis'], float); a /= np.linalg.norm(a); M = turn(r); M[:3, 3] = a * r.uniform(-.3, .3); n = j['child']; shift(b, n, M); j['axis'] = (M[:3, :3].T @ a).tolist(); return w, b, {'tip': {n: M.tolist()}}
@law('slider frame moved', 'joints', 'joint/origin', 'The frame of a link on a slider may be put anywhere.')
def _(w, r):
    b = cp(w); j = some(r, b, ('prismatic',))
    if not j: return
    a = np.array(j['axis'], float); M = T(spot(r)) @ turn(r); n = j['child']; shift(b, n, M); j['axis'] = (M[:3, :3].T @ a).tolist(); return w, b, {'tip': {n: M.tolist()}}
@law('axis along x', 'joints', 'joint/axis', 'Every axis may be x, when the frames are turned to it.')
def _(w, r):
    b = cp(w); tip = {}
    for j in b['joints']:
        if j['type'] in MOVES:
            a = np.array(j['axis'], float); a /= np.linalg.norm(a); u = np.cross(a, [0, 0, 1.] if abs(a[2]) < .8 else [0, 1., 0]); u /= np.linalg.norm(u); M = np.eye(4); M[:3, :3] = np.column_stack([a, u, np.cross(a, u)]); shift(b, j['child'], M); j['axis'] = [1, 0, 0]; tip[j['child']] = M.tolist()
    return w, b, {'tip': tip}
@law('axis the other way', 'joints', 'joint/axis', 'An axis may point the other way, when the limits change places and sign.')
def _(w, r):
    b = cp(w); j = some(r, b); j['axis'] = [-x + 0. for x in j['axis']]
    if 'lo' in j: j['lo'], j['hi'] = -j['hi'], -j['lo']
    return w, b, {'sign': {j['name']: -1}}
@law('other zero', 'joints', 'joint/limit', 'The zero of a joint may be elsewhere, when its origin and its limits move along.')
def _(w, r):
    b = cp(w); j = some(r, b); a = np.array(j['axis'], float); a /= np.linalg.norm(a); t = r.uniform(-.2, .2); M = T(a * t) if j['type'] == 'prismatic' else about(a, t); put(j, T(j['xyz'], j['rpy']) @ M); j['lo'] -= t; j['hi'] -= t; return w, b, {'zero': {j['name']: -t}}
@law('other angles', 'joints', 'origin/rpy', 'Roll, pitch and yaw have a second set for the same turn.')
def _(w, r):
    b = cp(w)
    for o in [*b['joints'], *[x for l in b['links'].values() for x in ([l['inertial']] if l['inertial'] else []) + l['shapes']]]: a, p, y = o['rpy']; o['rpy'] = [a + math.pi, math.pi - p, y + math.pi]
    return w, b, {}
@law('full turn', 'joints', 'origin/rpy', 'A full turn more changes nothing.')
def _(w, r):
    b = cp(w)
    for j in b['joints']: j['rpy'] = [x + 2 * math.pi * r.choice([-1, 0, 1, 2]) for x in j['rpy']]
    return w, b, {}
@law('joint in two', 'joints', 'joint/fixed', 'The way to a joint may be walked in two steps.')
def _(w, r):
    b = cp(w); j = some(r, b); X = T(j['xyz'], j['rpy']); b['links']['halfway'] = {'inertial': None, 'shapes': []}; k = {'name': 'step', 'type': 'fixed', 'parent': j['parent'], 'child': 'halfway', 'xyz': list(j['xyz']), 'rpy': [0., 0., 0.]}; j['xyz'] = [0., 0., 0.]; j['parent'] = 'halfway'; b['joints'].append(k); return w, b, {}
# ---------------------------------------------------------------- shapes, which must not matter when masses are given
@law('box on its side', 'shapes', 'geometry/box', 'A box may lie on its side with its sizes changed round.')
def _(w, r):
    b = cp(w); n = 0
    for l in b['links'].values():
        for s in l['shapes']:
            if s['type'] == 'box': x, y, z = s['size']; s['size'] = [z, y, x]; put(s, T(s['xyz'], s['rpy']) @ about([0, 1, 0], math.pi / 2)); n += 1
    return (w, b, {}) if n else None
@law('no shapes', 'shapes', 'link/inertial', 'When a link gives its mass, what it looks like does not matter for how it moves.')
def _(w, r):
    b = cp(w)
    for l in b['links'].values(): l['shapes'] = []
    return w, b, {}
@law('box in two', 'shapes', 'geometry/box', 'A box may be two boxes side by side.')
def _(w, r):
    b = cp(w); n = 0
    for l in b['links'].values():
        o = []
        for s in l['shapes']:
            if s['type'] != 'box': o.append(s); continue
            for k in (-1, 1): t = cp(s); t['size'][0] /= 2; put(t, T(s['xyz'], s['rpy']) @ T([k * s['size'][0] / 4, 0, 0])); o.append(t)
            n += 1
        l['shapes'] = o
    return (w, b, {}) if n else None
# ---------------------------------------------------------------- the way it is written
@law('other order', 'writing', 'robot', 'Links and joints may stand in any order.')
def _(w, r): b = cp(w); b['how'] = {'order': r.randrange(1 << 20), 'mixed': r.random() < .5}; return w, b, {}
@law('new names', 'writing', 'name', 'Links and joints may have other names.')
def _(w, r):
    b = cp(w); m = {n: f'part_{i}' for i, n in enumerate(sorted(w['links'], key=lambda _: r.random())) if n != 'world'}; g = {j['name']: f'axis_{i}' for i, j in enumerate(sorted(w['joints'], key=lambda _: r.random()))}
    b['links'] = {m.get(k, k): v for k, v in b['links'].items()}
    for j in b['joints']: j['parent'], j['child'], j['name'] = m.get(j['parent'], j['parent']), m[j['child']], g[j['name']]
    return w, b, {'name': {**m, **g}}
@law('same name twice', 'writing', 'name', 'A joint may have the name of its link.')
def _(w, r):
    b = cp(w)
    for j in b['joints']: j['name'] = j['child']
    return w, b, {'name': {j['name']: j['child'] for j in w['joints']}}
@law('defaults written out', 'writing', 'schema', 'What is left out may be written: origin 0 0 0, axis 1 0 0, damping 0, friction 0.')
def _(w, r):
    a = cp(w); j = some(r, a); a, _, how = LAWS['axis along x']['f'](a, r)[0:3]; a = LAWS['axis along x']['f'](w, r)[1]; b = cp(a); b['how'] = {'full': True}; return a, b, {}
@law('numbers and notes', 'writing', 'XML', 'Numbers may be written with an exponent, and notes and blanks may stand between.')
def _(w, r): b = cp(w); b['how'] = {'spelling': True}; return w, b, {}
@law('free joint', 'joints', 'joint/continuous', 'A continuous joint is a revolute joint without limits. Inside them both move alike.')
def _(w, r):
    b = cp(w); c = [j for j in b['joints'] if j['type'] == 'revolute']
    if not c: return
    r.choice(c)['type'] = 'continuous'; return w, b, {'nolimit': True}
@law('noughts written out', 'mass', 'inertial/mass', 'A link without mass may also say so: a mass of 0 and a tensor of 0.')
def _(w, r):
    x = LAWS['bare frame']['f'](w, r)[1]; b = cp(x); b['links']['tool']['inertial'] = {'m': 0., 'xyz': [0., 0., 0.], 'rpy': [0., 0., 0.], 'I': np.zeros((3, 3)).tolist()}; return x, b, {}
@law('noughts on noughts', 'mass', 'inertial/mass', 'The same holds when a link without mass is fixed to another one without mass, such as a flange and a tool frame.')
def _(w, r):
    x = LAWS['bare frame']['f'](w, r)[1]; x['links']['tip'] = {'inertial': None, 'shapes': []}; x['joints'].append({'name': 'tip_fixed', 'type': 'fixed', 'parent': 'tool', 'child': 'tip', 'xyz': [0., .02, .05], 'rpy': [0., 0., 0.]}); b = cp(x)
    for n in ('tool', 'tip'): b['links'][n]['inertial'] = {'m': 0., 'xyz': [0., 0., 0.], 'rpy': [0., 0., 0.], 'I': np.zeros((3, 3)).tolist()}
    return x, b, {}
@law('origin left out', 'mass', 'inertial/origin', 'A centre of mass at the origin of the link need not be written.')
def _(w, r):
    a = cp(w); i = a['links'][some(r, a)['child']]['inertial']; i['xyz'] = [0., 0., 0.]; i['rpy'] = [0., 0., 0.]; b = cp(a); b['how'] = {'short': True}; return a, b, {}
@law('grams', 'mass', 'inertial/mass', 'A robot a thousand times lighter has a thousandth of the mass matrix and of the weight.')
def _(w, r):
    b = cp(w)
    for l in b['links'].values():
        if l['inertial']: i = l['inertial']; i['m'] /= 1000; i['I'] = (np.array(i['I']) / 1000).tolist()
    return w, b, {'scale': 1000.}
@law('tags for others', 'writing', 'robot', 'What is written for Gazebo or for ros2_control does not change the robot.')
def _(w, r): b = cp(w); b['how'] = {'others': True}; return w, b, {}
def make(name, seed): r = random.Random(f'{name}/{seed}'); w = robot(r.randrange(1 << 30)); return LAWS[name]['f'](w, r)
