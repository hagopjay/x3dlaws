"""python arm.py OUT   one arm in five writings, let go from the same pose on every route. The routes that agree with the definition share one motion.
Every route gives its own mass matrix, weight and places; the same small integrator (240 steps a second) moves them all."""
import sys, json, os, tempfile
import numpy as np
from robot import *; from engines import *; from laws import LAWS, shift; from check import truth, verdict
def cyl(m, r, h, at, a=(0, 0, 0)): return {'m': m, 'xyz': list(at), 'rpy': list(a), 'I': (np.diag([3 * r * r + h * h, 3 * r * r + h * h, 6 * r * r]) * m / 12).tolist()}
def arm():
    L = {'world': {'inertial': None, 'shapes': []}, 'base': {'inertial': cyl(6, .11, .16, (0, 0, .08)), 'shapes': []}}; J = [{'name': 'mount', 'type': 'fixed', 'parent': 'world', 'child': 'base', 'xyz': [0, 0, 0], 'rpy': [0, 0, 0]}]; s = lambda size, at, a=(0, 0, 0): {'type': 'cylinder', 'size': size, 'xyz': list(at), 'rpy': list(a)}
    L['turret'] = {'inertial': cyl(3.2, .08, .18, (0, 0, .09)), 'shapes': [s([.08, .18], (0, 0, .09))]}; L['upper'] = {'inertial': cyl(2.6, .055, .46, (0, 0, .2)), 'shapes': [s([.055, .46], (0, 0, .2))]}; L['fore'] = {'inertial': cyl(1.5, .042, .4, (0, 0, .17)), 'shapes': [s([.042, .4], (0, 0, .17))]}; L['wrist'] = {'inertial': {**cyl(.7, .035, .12, (0, .012, .05)), 'I': [[.0014, .0002, 0], [.0002, .0012, .0001], [0, .0001, .0006]]}, 'shapes': [s([.035, .12], (0, 0, .05))]}
    for n, p, c, z, ax, lo, hi, d in (('turn', 'base', 'turret', .16, [0, 0, 1], -3, 3, .25), ('shoulder', 'turret', 'upper', .2, [0, 1, 0], -2.6, 2.6, .28), ('elbow', 'upper', 'fore', .42, [0, 1, 0], -2.7, 2.7, .16), ('wrist_tilt', 'fore', 'wrist', .36, [1, 0, 0], -2, 2, .03)): J.append({'name': n, 'type': 'revolute', 'parent': p, 'child': c, 'xyz': [0, 0, z] if n != 'shoulder' else [0, .17, z], 'rpy': [0, 0, 0], 'axis': ax, 'lo': lo, 'hi': hi, 'damping': d, 'friction': 0})
    return {'links': L, 'joints': J}
def frames(w):
    b = cp(w)
    for n, p, z, x in (('flange', 'wrist', .11, 0), ('tool0', 'flange', 0, 0), ('camera_frame', 'wrist', .06, .05)): b['links'][n] = {'inertial': None, 'shapes': []}; b['joints'].append({'name': n + '_fixed', 'type': 'fixed', 'parent': p, 'child': n, 'xyz': [x, 0, z], 'rpy': [0, 0, 0]})
    return b
def tensors(w): import random; return LAWS['turned mass frame']['f'](w, random.Random(4))[1]
def unmixed(w):
    b = cp(w)
    for n, l in b['links'].items():
        i = l['inertial']
        if i and n != 'base': R = about([1, .3, .2], .75)[:3, :3]; X = T(i['xyz'], i['rpy']); X[:3, :3] = X[:3, :3] @ R; put(i, X); i['I'] = (R.T @ np.array(i['I']) @ R).tolist()
    return b
A = arm(); alongx, how = LAWS['axis along x']['f'](A, None)[1:]
WRITINGS = [('plain', 'The plain file', A, {}), ('frames', 'With a flange, a tool frame and a camera frame', frames(A), {}), ('axis', 'Every axis along x, which need not be written', alongx, how), ('tensor', 'Mass tensors on turned frames', unmixed(A), {}), ('all', 'All three at once', None, None)]
_x = LAWS['axis along x']['f'](unmixed(A), None); WRITINGS[4] = ('all', 'All three at once', frames(_x[1]), _x[2])
START = {'turn': .5, 'shoulder': .55, 'elbow': .9, 'wrist_tilt': .5}; LINKS = ['turret', 'upper', 'fore', 'wrist']
def fall(E, f, N, damp, seconds=6, fps=30, hz=240):
    q = np.array([START[n] for n in N]); v = np.zeros(len(N)); D = np.array([damp[n] for n in N]); n = len(N); e = 1e-4; out = []
    for s in range(seconds * hz + 1):
        Q = [q] + [q + e * np.eye(n)[k] for k in range(n)]; a = E.ask({'path': f, 'q': [dict(zip(N, map(float, x))) for x in Q], 'links': LINKS})['at']; M = np.array([[[x['M'][i][j] for j in N] for i in N] for x in a]); G = np.array([a[0]['G'][i] for i in N]); dM = (M[1:] - M[0]) / e
        if s % (hz // fps) == 0: out.append([np.array(a[0]['X'][l]) for l in LINKS])
        c = np.einsum('kij,k,j->i', dM, v, v) - .5 * np.einsum('ijk,j,k->i', dM, v, v); h = 1 / hz; v = np.linalg.solve(M[0] + h * np.diag(D), M[0] @ v - h * (c + G)); q = q + h * v      # damping taken at the end of the step
    return out
def quat(R):
    w = max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2]) ** .5 / 2
    if w > .1: return [(R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w]
    i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3; t = (1 + R[i, i] - R[j, j] - R[k, k]) ** .5; o = [0, 0, 0, (R[k, j] - R[j, k]) / (2 * t)]; o[i] = t / 2; o[j] = (R[j, i] + R[i, j]) / (2 * t); o[k] = (R[k, i] + R[i, k]) / (2 * t); return o
if __name__ == '__main__' and len(sys.argv) == 2:                                    # one process per writing
    import subprocess; d = tempfile.mkdtemp(); P = [subprocess.Popen([sys.executable, __file__, f'{d}/{k}.json', k]) for k, *_ in WRITINGS]; bad = [p.wait() for p in P]
    if any(bad): sys.exit(1)
    D = [json.load(open(f'{d}/{k}.json')) for k, *_ in WRITINGS]
    for x in D:
        m = x['writings'][0]['motions']
        if 'dart' in m and np.abs(np.array(m['dart']) - np.array(m['bullet'])).max() < .002: del m['dart']        # one motion, drawn once
    json.dump({**D[0], 'writings': [x['writings'][0] for x in D]}, open(sys.argv[1], 'w'), separators=(',', ':')); print(os.path.getsize(sys.argv[1]))
elif __name__ == '__main__':
    d = tempfile.mkdtemp(); res = []; N = [j['name'] for j in movable(A)]; Q = [{n: 0. for n in N}, START]
    for key, label, w, how in [x for x in WRITINGS if x[0] == sys.argv[2]]:
        f = f'{d}/{key}.urdf'; open(f, 'w').write(text(w)); W = {'key': key, 'label': label, 'urdf': text(w), 'agree': [], 'refused': [], 'motions': {}}; tip = how.get('tip', {})
        for e in ENGINES:
            L = Live(e); a = L.ask({'path': f, 'q': Q, 'links': LINKS})
            if 'fail' in a: W['refused'].append([e, a['fail'][-160:]]); L.close(); continue
            jd = {n: a['joints'][n].get('damping') for n in N}; dm = {j['name']: j['damping'] for j in movable(w)}; t = truth(w, a, Q)
            if not t: W['agree'].append(e)
            if t or e == 'pinocchio':
                X = fall(L, f, N, {n: dm[n] if jd[n] is None else jd[n] for n in N}); W['motions']['agree' if not t else e] = [[x for M, l in zip(F, LINKS) for x in (lambda Y: [*np.round(Y[:3, 3], 4).tolist(), *np.round(quat(Y[:3, :3]), 4).tolist()])(M @ inv(np.array(tip.get(l, np.eye(4)))))] for F in X]
                m = {n: a['at'][1]['M'][n][n] for n in N}; W.setdefault('why', {})[e] = [str(t[0]) if t else '', {n: round(m[n], 4) for n in N}, sum(1 for _ in [0]) and {n: round(a['at'][1]['G'][n], 3) for n in N}]
            L.close()
        res.append(W); print(key, 'agree', len(W['agree']), 'motions', list(W['motions']), 'refused', W['refused'], {k: v[0] for k, v in W['why'].items()})
    json.dump({'links': LINKS, 'fps': 30, 'writings': res}, open(sys.argv[1], 'w'), separators=(',', ':'))
