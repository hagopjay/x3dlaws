"""python check.py ENGINE [N] [--law NAME]   asks one reader about N pairs of every law and says which laws it breaks."""
import sys, os, json, tempfile, shutil, time
from laws import *; from engines import *
def close(a, b, tol, size): return abs(a - b) <= tol * max(1e-2, size)
def questions(w, how, s):
    """joint values for the first writing, and the same places in the second"""
    r = random.Random(s); N = [j['name'] for j in movable(w)]; Q = [{n: 0. for n in N}, {n: round(r.uniform(-.28, .28), 3) for n in N}]; m = how.get('name', {})
    return Q, [{m.get(n, n): how.get('sign', {}).get(n, 1) * v + how.get('zero', {}).get(n, 0) for n, v in q.items()} for q in Q]
def verdict(a, b, how, w, tol=2e-4):
    """the first difference as (what, first, second), or None. Refusals are not judged here."""
    m, sg, z, sc = how.get('name', {}), how.get('sign', {}), how.get('zero', {}), how.get('scale', 1); N = [j['name'] for j in movable(w)]
    for x, nm in ((a, N), (b, [m.get(n, n) for n in N])):
        if sorted(x['at'][0]['G']) != sorted(nm): return 'joints', sorted(nm), sorted(x['at'][0]['G'])
    for k, (p, q) in enumerate(zip(a['at'], b['at'])):
        big = max([abs(p['M'][n][n]) for n in N] + [1e-6]); gb = max([abs(v) for v in p['G'].values()] + [1.])
        for n in N:
            for o in N:
                x, y = p['M'][n][o], q['M'][m.get(n, n)][m.get(o, o)] * sg.get(n, 1) * sg.get(o, 1) * sc
                if not close(x, y, tol, (abs(p['M'][n][n] * p['M'][o][o])) ** .5): return f'mass {n} {o}', x, y
            x, y = p['G'][n], q['G'][m.get(n, n)] * sg.get(n, 1) * sc
            if not close(x, y, tol, gb): return f'weight {n}', x, y
        for l in p['X']:
            o = m.get(l, l)
            if o not in q['X']: return f'place {l}', 'there', 'missing'
            X, Y = np.array(p['X'][l]) @ np.array(how.get('tip', {}).get(l, np.eye(4))), np.array(q['X'][o])
            if np.abs(X - Y).max() > 1e-3: return f'place {l}', X.round(4).tolist(), Y.round(4).tolist()
    for n in N:
        x, y = a['joints'][n], b['joints'][m.get(n, n)]
        for k in ('damping', 'friction'):
            if x.get(k) is not None and y.get(k) is not None and abs(x[k] - y[k]) > 1e-5: return f'{k} {n}', x[k], y[k]
        if 'lo' in x and not how.get('nolimit'):
            lo, hi = y['lo'], y['hi']
            if sg.get(n, 1) < 0: lo, hi = (None if hi is None else -hi), (None if lo is None else -lo)
            if z.get(n): lo, hi = (v if v is None else v - z[n] for v in (lo, hi))
            for u, v, k in ((x['lo'], lo, 'lower'), (x['hi'], hi, 'upper')):
                if (u is None) != (v is None) or u is not None and abs(u - v) > 1e-4: return f'{k} limit {n}', u, v
def truth(w, x, Q):
    """does the answer fit the definition of the robot itself? The first difference or None"""
    a = {'joints': {}, 'at': []}; L = [j['child'] for j in movable(w)]
    for j in movable(w): a['joints'][j['name']] = {'damping': j.get('damping', 0), 'friction': j.get('friction', 0), **({} if False else {'lo': None, 'hi': None} if j['type'] == 'continuous' else {'lo': j['lo'], 'hi': j['hi']})}
    for q in Q: N, M, G = own(w, q); X = poses(w, q); a['at'].append({'M': {n: {o: M[i][k] for k, o in enumerate(N)} for i, n in enumerate(N)}, 'G': dict(zip(N, G)), 'X': {l: X[l].tolist() for l in L if l in x['at'][0]['X']}})
    return verdict(a, x, {'nolimit': 'lo' not in next(iter(x['joints'].values()), {})}, w)
def one(E, d, i, p, s):
    a, b, how = p; Q = questions(a, how, s); m = how.get('name', {}); L = [j['child'] for j in movable(a)]; out = []
    for w, q, k in ((a, Q[0], 'a'), (b, Q[1], 'b')):
        f = f'{d}/{i}{k}.urdf'; open(f, 'w').write(text(w)); out.append(E.ask({'path': f, 'q': q, 'links': L if k == 'a' else [m.get(l, l) for l in L]}))
    return out, Q
def run(engine, names, n, start=0):
    E = Live(engine); d = tempfile.mkdtemp(prefix='rlaws-'); R = {}
    for name in names:
        o = R[name] = {'tried': 0, 'broken': [], 'refused': [], 'wrong': []}; s = start
        while o['tried'] < n and s < start + 6 * n + 20:
            p = make(name, s); s += 1
            if not p: continue
            o['tried'] += 1; (x, y), Q = one(E, d, 0, p, s - 1)
            if 'fail' in x or 'fail' in y: o['refused'].append([s - 1, x.get('fail'), y.get('fail')]); continue
            v = verdict(x, y, p[2], p[0])
            if v: o['broken'].append([s - 1, v])
            for w, z, q in ((p[0], x, Q[0]), (p[1], y, Q[1])):
                t = truth(w, z, q)
                if t: o['wrong'].append([s - 1, t]); break
    E.close(); shutil.rmtree(d); return R
if __name__ == '__main__':
    a = sys.argv[1:]; names = [a[a.index('--law') + 1]] if '--law' in a else list(LAWS); n = int(a[1]) if len(a) > 1 and a[1].isdigit() else 10; t = time.time(); o = run(a[0], names, n)
    if '--law' not in a: os.makedirs('run', exist_ok=True); json.dump(o, open(f'run/{a[0]}.json', 'w'))
    for k, v in o.items():
        if v['broken'] or v['refused'] or v['wrong']: print(f"{k}: {len(v['broken'])} of {v['tried']} differ, {len(v['refused'])} refused, {len(v['wrong'])} not as written", str((v['broken'] or v['refused'] or v['wrong'])[0])[:260])
    print(f"{a[0]}: {sum(bool(v['broken']) for v in o.values())} of {len(o)} laws broken, {sum(v['tried'] for v in o.values())} pairs, {time.time() - t:.0f} s")
