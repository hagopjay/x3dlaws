"""python check.py ENGINE [N] [--law NAME]   tries every law N times on one engine. Writes run/ENGINE.json."""
import sys, os, json, time, tempfile, shutil, random; from laws import LAWS; from world import *; from engines import *
def differ(a, b, tol=1e-3, only=('volume', 'area', 'centre', 'box'), size=1.):
    """the first quantity in which two measures of an element differ"""
    for k in only:
        x, y = np.ravel(a[k]).astype(float), np.ravel(b[k]).astype(float); d = np.abs(x - y).max()
        if k in ('volume', 'area'):
            if d > tol * max(abs(x[0]), 1e-9): return [k, float(x[0]), float(y[0])]
        elif d > max(.001, tol): i = int(np.abs(x - y).argmax()); return [k, float(x[i]), float(y[i])]
def judge(l, w, got):
    """the elements that are not what they are by definition"""
    k = LAWS[l]; o = []
    for e in w['els']:
        g = got.get(e['guid']); d = ['missing', what(e)['volume'], 0.] if g is None else differ(what(e), g, k.get('tol', 1e-3), k.get('only', ('volume', 'area', 'centre', 'box')))
        if d: o.append([e['name'], *d])
    return o
def ask(L, w, f):
    open(f, 'w').write(text(w)); a = L.ask(f, [e['guid'] for e in w['els']]); return a if 'fail' in a else {g: measure(*m) for g, m in a['els'].items() if m[1]}
def run(engine, names, n):
    L = Live(engine); d = tempfile.mkdtemp(prefix='blaws-'); R = {}
    for l in names:
        o = R[l] = {'tried': 0, 'broken': [], 'refused': [], 'wrong': []}
        for s in range(n):
            a, b = LAWS[l]['f'](random.Random(f'{l} {s}')); x, y = ask(L, a, d + '/a.ifc'), ask(L, b, d + '/b.ifc'); o['tried'] += 1
            if 'fail' in x or 'fail' in y: o['refused'].append([s, x.get('fail'), y.get('fail')]); continue
            u, v = judge(l, a, x), judge(l, b, y); T = []; k = LAWS[l]
            for e in a['els']:
                p, q_ = x.get(e['guid']), y.get(e['guid']); z = None if p is None and q_ is None else [e['name'], 'missing', *(0. if m is None else m['volume'] for m in (p, q_))] if p is None or q_ is None else (lambda t: t and [e['name'], *t])(differ(p, q_, k.get('tol', 1e-3), k.get('only', ('volume', 'area', 'centre', 'box'))))
                if z: T.append(z)
            if T: o['broken'].append([s, T])
            if u or v: o['wrong'].append([s, u, v])
    L.close(); shutil.rmtree(d); return R
if __name__ == '__main__':
    a = sys.argv[1:]; names = [a[a.index('--law') + 1]] if '--law' in a else list(LAWS); n = int(a[1]) if len(a) > 1 and a[1].isdigit() else 10; t = time.time(); o = run(a[0], names, n)
    if '--law' not in a: os.makedirs('run', exist_ok=True); json.dump(o, open(f'run/{a[0]}.json', 'w'))
    for k, v in o.items():
        if v['broken'] or v['refused'] or v['wrong']: print(f"{k}: {len(v['broken'])} of {v['tried']} differ, {len(v['refused'])} refused, {len(v['wrong'])} not as written", str((v['broken'] or v['refused'] or v['wrong'])[0])[:230])
    print(f"{a[0]}: {sum(bool(v['broken']) for v in o.values())} of {len(o)} laws broken, {sum(v['tried'] for v in o.values())} pairs, {time.time() - t:.0f} s")
