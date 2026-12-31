"""The readers of a building. Every one is a program that answers questions, see engines/common.py."""
import subprocess, json, os, select, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); V = os.environ; PY = V.get('IFC_PYTHON', 'python3'); e = lambda f: os.path.join(H, 'engines', f)
ENGINES = {'occ': [PY, e('ifcopenshell_.py'), 'opencascade'], 'cgal': [PY, e('ifcopenshell_.py'), 'cgal'], 'webifc': ['node', e('webifc.cjs')], 'ifclite': [V.get('IFCLITE', 'ifl')], 'ifcfast': [PY, e('ifcfast_.py')], 'ifcpp': [V.get('IFCPP', 'ifcpp_read')]}
class Live:
    def __init__(s, name): s.name, s.cmd, s.p = name, ENGINES[name], None
    def ask(s, path, guids, wait=30):
        if s.p is None or s.p.poll() is not None: s.p = subprocess.Popen(s.cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open(V.get('ENGINE_LOG', os.devnull), 'a'), text=True, env={**V, 'OMP_NUM_THREADS': '1', 'RAYON_NUM_THREADS': '1'})
        try: s.p.stdin.write((' '.join([path, *guids]) if s.name == 'ifcpp' else json.dumps({'path': path, 'guids': guids})) + '\n'); s.p.stdin.flush()
        except BrokenPipeError: s.p = None; return {'fail': 'crash'}
        if not select.select([s.p.stdout], [], [], wait)[0]: s.close(); return {'fail': 'no answer'}
        l = s.p.stdout.readline()
        if not l: s.p = None; return {'fail': 'crash'}
        return json.loads(l)
    def close(s):
        if s.p: s.p.kill(); s.p.wait(); s.p = None
def measure(v, f):
    """volume, surface, centre and box of triangles"""
    X = np.array(v, float).reshape(-1, 3); F = np.array(f, int).reshape(-1, 3); o = X.mean(0); a, b, c = (X[F[:, i]] - o for i in range(3)); d = np.einsum('ij,ij->i', a, np.cross(b, c)); V = d.sum() / 6; C = (d[:, None] * (a + b + c)).sum(0) / 24
    return {'volume': float(V), 'area': float(np.linalg.norm(np.cross(b - a, c - a), axis=1).sum() / 2), 'centre': (C / V + o).tolist() if abs(V) > 1e-9 else o.tolist(), 'box': [X[F].min((0, 1)).tolist(), X[F].max((0, 1)).tolist()]}
def loose(v, f, grid=1e-4):
    """edges that have no partner running the other way, after corners in the same place are made one. None means a closed shell that looks outwards or inwards as a whole."""
    X = np.round(np.array(v, float).reshape(-1, 3) / grid).astype(np.int64); _, k = np.unique(X, axis=0, return_inverse=True); F = k.ravel()[np.array(f, int).reshape(-1, 3)]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]; n = int(k.max()) + 1
    a = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); s = np.where(a[:, 0] < a[:, 1], 1, -1); lo, hi = a.min(1), a.max(1); u, j = np.unique(lo * n + hi, return_inverse=True); return int(np.abs(np.bincount(j.ravel(), s)).sum())
