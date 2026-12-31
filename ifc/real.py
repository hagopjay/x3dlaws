"""python real.py FOLDER [ENGINE...]   every engine on every element of real files. There is no right answer here, so the engines are compared with the one most of them give.
Writes run/real.json: per file and element, for each engine: volume, surface."""
import sys, os, json, glob, concurrent.futures as C, numpy as np, ifcopenshell; from engines import *
def elements(path):
    f = ifcopenshell.open(path); return f.schema, [(e.GlobalId, e.is_a(), len(getattr(e, 'HasOpenings', ()) or ())) for e in f.by_type('IfcElement') if e.Representation and not e.is_a('IfcFeatureElementSubtraction') and any(r.RepresentationIdentifier == 'Body' for r in e.Representation.Representations)]
def go(a):
    n, F = a; L = Live(n); o = {}
    for p, (sch, E) in F.items():
        r = L.ask(p, [e[0] for e in E], 100); o[p] = {'fail': r['fail']} if 'fail' in r else {g: (lambda q: [q['volume'], q['area'], loose(*m)])(measure(*m)) for g, m in r['els'].items() if m[1]}
    L.close(); return n, o
def near(a, b, tol=.02):
    """surfaces have to agree, and volumes where both shells are closed. An open shell has no volume."""
    f = lambda x, y: abs(x - y) <= tol * max(abs(x), abs(y), 1e-6) + 1e-7; return f(a[1], b[1]) and (a[2] > 0 or b[2] > 0 or f(abs(a[0]), abs(b[0])))
def judge(v):
    """v: {engine: [volume, surface] or None}; the largest group that agrees, if it has more than half of those that answered and at least 3"""
    A = {k: x for k, x in v.items() if x}; best = max(([k for k in A if near(A[k], A[j])] for j in A), key=len, default=[]); return best if len(best) >= 3 and 2 * len(best) > len(A) else None
if __name__ == '__main__':
    P = sorted(glob.glob(sys.argv[1] + '/*.ifc')); N = sys.argv[2:] or list(ENGINES); F = {p: elements(p) for p in P}
    with C.ThreadPoolExecutor(4) as x: R = dict(x.map(go, [(n, F) for n in N]))
    out = {os.path.basename(p)[:-4]: {'schema': s, 'els': [[g, c, h, {n: R[n][p].get(g) if 'fail' not in R[n][p] else None for n in N}] for g, c, h in E], 'fail': {n: R[n][p]['fail'] for n in N if 'fail' in R[n][p]}} for p, (s, E) in F.items()}
    os.makedirs('run', exist_ok=True); json.dump(out, open('run/real.json', 'w'))
    for f, d in out.items():
        T = {n: [0, 0, 0] for n in N}; open_ = 0
        for g, c, h, v in d['els']:
            b = judge(v)
            if not b: open_ += 1; continue
            for n in N: T[n][0 if n in b else 1 if v[n] else 2] += 1
        print(f, d['schema'], len(d['els']), 'undecided', open_, {n: '/'.join(map(str, t)) for n, t in T.items()}, {k: v[:50] for k, v in d['fail'].items()})
