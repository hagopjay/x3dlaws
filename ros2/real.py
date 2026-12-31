"""python real.py FOLDER [ENGINE ...]   reads every .urdf below FOLDER on every route and compares it with the definition.
The files keep their own writing. Only pictures and collision shapes are taken out, mimic tags are dropped, the root is fixed to a link 'world', and joints that float or slide in a plane are fixed."""
import sys, os, json, glob, tempfile, shutil, concurrent.futures as C
import xml.etree.ElementTree as ET
from robot import *; from engines import *; from check import verdict, truth
def nums(s, d): return [float(x) for x in s.split()] if s else list(d)
def org(e): o = e.find('origin') if e is not None else None; return {'xyz': nums(o.get('xyz') if o is not None else '', [0, 0, 0]), 'rpy': nums(o.get('rpy') if o is not None else '', [0, 0, 0])}
def load(path):
    t = ET.parse(path).getroot(); L, J, kids = {}, [], set()
    for l in t.findall('link'):
        for k in ('visual', 'collision'):
            for v in l.findall(k): l.remove(v)
        i = l.find('inertial'); L[l.get('name')] = {'shapes': [], 'inertial': None}
        if i is not None:
            a = i.find('inertia'); g = lambda k: float(a.get(k, 0)) if a is not None else 0.
            m = i.find('mass'); L[l.get('name')]['inertial'] = {'m': float(m.get('value')) if m is not None else 0., **org(i), 'I': [[g('ixx'), g('ixy'), g('ixz')], [g('ixy'), g('iyy'), g('iyz')], [g('ixz'), g('iyz'), g('izz')]]}
    for j in t.findall('joint'):
        if j.find('mimic') is not None: j.remove(j.find('mimic'))
        if j.get('type') in ('floating', 'planar'): j.set('type', 'fixed')
        d = {'name': j.get('name'), 'type': j.get('type'), 'parent': j.find('parent').get('link'), 'child': j.find('child').get('link'), **org(j)}; kids.add(d['child'])
        if d['type'] in MOVES:
            a, l, y = j.find('axis'), j.find('limit'), j.find('dynamics'); d['axis'] = nums(a.get('xyz') if a is not None else '', [1, 0, 0]); d['lo'], d['hi'] = (float(l.get('lower', 0)), float(l.get('upper', 0))) if l is not None else (0., 0.); d['damping'], d['friction'] = (float(y.get('damping', 0)), float(y.get('friction', 0))) if y is not None else (0., 0.)
        J.append(d)
    root = [n for n in L if n not in kids]
    if root != ['world']:
        if 'world' in L: raise ValueError('a link world that is not the root')
        L['world'] = {'inertial': None, 'shapes': []}; J.append({'name': 'world_fixed', 'type': 'fixed', 'parent': 'world', 'child': root[0], 'xyz': [0, 0, 0], 'rpy': [0, 0, 0]}); t.insert(0, ET.Element('link', name='world')); j = ET.SubElement(t, 'joint', name='world_fixed', type='fixed'); ET.SubElement(j, 'parent', link='world'); ET.SubElement(j, 'child', link=root[0])
    return {'links': L, 'joints': J}, ET.tostring(t, encoding='unicode')
def ball(txt):          # urdf2mjcf needs a collision shape somewhere
    t = ET.fromstring(txt)
    for l in t.findall('link'):
        if l.get('name') != 'world': c = ET.SubElement(ET.SubElement(ET.SubElement(l, 'collision'), 'geometry'), 'sphere'); c.set('radius', '0.01')
    return ET.tostring(t, encoding='unicode')
def unreal(r):
    """links whose tensor no body can have: not positive, or one main value above the sum of the other two"""
    o = []
    for n, l in r['links'].items():
        i = l['inertial']
        if i: v = np.linalg.eigvalsh(np.array(i['I'])); 
        if i and i['m'] > 0 and (v[0] <= 0 or v[2] > v[0] + v[1] + 1e-9 + 1e-3 * v[2]): o.append(n)
    return o
def total(r): return sum(l['inertial']['m'] for l in r['links'].values() if l['inertial'])
if __name__ == '__main__':
    F = sorted(glob.glob(sys.argv[1] + '/**/*.urdf', recursive=True)); E = sys.argv[2:] or list(ENGINES); d = tempfile.mkdtemp(prefix='real-'); W = {}
    for f in F:
        n = os.path.basename(f)[:-5]; n = n if n not in W else os.path.basename(os.path.dirname(os.path.dirname(f))) + '/' + n
        try: r, t = load(f); W[n] = r; o = f"{d}/{len(W)}"; open(o + '.urdf', 'w').write(t); open(o + 'b.urdf', 'w').write(ball(t)); W[n]['file'] = o
        except Exception as x: print('left out', n, x)
    def go(e):
        L = Live(e); out = {}
        for n, r in W.items():
            N = [j['name'] for j in movable(r)]; Q = [{k: 0. for k in N}, {k: .1 * (-1) ** i for i, k in enumerate(N)}]; a = L.ask({'path': r['file'] + ('b' if e == 'urdf2mjcf' else '') + '.urdf', 'q': Q, 'links': [j['child'] for j in movable(r)]})
            if 'fail' in a: out[n] = ['refused', a['fail'][-200:]]; continue
            for j in a['joints'].values(): j.clear()          # limits of real files are often left at 0 0, and say little
            v = truth(r, a, Q)
            if v and v[0] != 'joints':
                Nn, M, G = own(r, Q[0]); worst = max(((a['at'][0]['M'][k][k] - M[i][i]) / max(M[i][i], 1e-9), k) for i, k in enumerate(Nn)); g = max((abs(a['at'][0]['G'][k] - G[i]), k) for i, k in enumerate(Nn)); out[n] = ['differs', v, worst, g]
            else: out[n] = ['differs', v] if v else ['same']
        L.close(); return e, out
    with C.ThreadPoolExecutor(4) as ex: R = dict(ex.map(go, E))
    os.makedirs('run', exist_ok=True); json.dump({'robots': {n: [len(movable(r)), len(r['links']), round(total(r), 3), sum(not l['inertial'] for k, l in r['links'].items() if k != 'world'), len(unreal(r))] for n, r in W.items()}, 'says': R}, open('run/real.json', 'w'), default=float); shutil.rmtree(d)
    for e in E:
        k = [v[0] for v in R[e].values()]; print(e, len(k), 'same', k.count('same'), 'differs', k.count('differs'), 'refused', k.count('refused'))
        for n, v in list(R[e].items()):
            if v[0] != 'same' and len(E) < 4: print('   ', n, str(v)[:200])
