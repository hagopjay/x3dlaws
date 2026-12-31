"""The laws. Each one takes a world and gives back the same world written in another way, or None when it does not fit.
A law returns (first, second, how); how may hold  drop: prims that only exist in one of the two,  ren: [old, new] name,
loose: the order of children may differ,  open: the standard does not decide it,  skip: fields that may differ."""
import random, copy, re
from world import *
LAWS = {}
def law(name, fam, clause, says, clean=False, **mk):
    def d(f): LAWS[name] = dict(f=f, fam=fam, clause=clause, says=says, clean=clean, mk=mk); return f
    return d
cp = copy.deepcopy
# ---------------------------------------------------------------- helpers
def stackof(w, f):
    """the files of the layer stack that starts at f, strongest first"""
    o = [f]
    for g, *_ in w['files'][f]['sub']: o += stackof(w, g)
    return o
def all_bodies(p):
    yield p
    for k in p['kids']: yield from all_bodies(k)
    for vs in p['variants'].values():
        for b in vs.values(): yield from all_bodies(b)
def bodies(w, f=None):
    for g, l in w['files'].items():
        if f in (None, g):
            for p in l['prims']:
                for b in all_bodies(p): yield g, b
def find(l, path):
    ps = l['prims']; p = None
    for n in path.strip('/').split('/'):
        p = next((x for x in ps if x['name'] == n), None)
        if p is None: return None
        ps = p['kids']
    return p
def choose(r, it): it = list(it); return r.choice(it) if it else None
def shell(p, spec='over'): return prim(p['name'], spec, kids=[shell(k, spec) for k in p['kids']], meta=cp({k: v for k, v in p['meta'].items() if k == 'order'}))
def below(w, f, g, l): """puts layer l as file g right below f, above all that f had below it"""; w['files'][g] = l; w['files'][f]['sub'].insert(0, [g, 0, 1])
def maptimes(x, o, s):
    for b in all_bodies(x):
        for a in b['attrs'].values():
            if 'samples' in a: a['samples'] = [[o + s * t, v] for t, v in a['samples']]
def then(a, b): """first b, then a"""; return [a[0] + a[1] * b[0], a[1] * b[1]]
def items(w, kinds=('references', 'payload')):
    for f, b in bodies(w):
        for k in kinds:
            for e, its in b['arcs'].get(k, {}).items():
                for i in range(len(its)): yield f, b, k, e, its, i
def nofile(w, base): i = 0; return base if base not in w['files'] else base.replace('.', '_1.')
# ---------------------------------------------------------------- layers
@law('empty layer', 'layers', '10.3.1', 'A layer that says nothing changes nothing.')
def _(w, r):
    b = cp(w); f = r.choice(list(b['files'])); b['files']['empty.usda'] = layer(); s = b['files'][f]['sub']; s.insert(r.randint(0, len(s)), ['empty.usda', *r.choice([(0, 1), (7, 2)])]); return w, b, {}
@law('split layer', 'layers', '10.3.1', 'One layer may be cut into two, the second right below the first.')
def _(w, r):
    b = cp(w); f = r.choice(list(b['files'])); up = b['files'][f]; lo = layer([cp(p) for p in up['prims']]); n = 0
    for p, q_ in zip(up['prims'], lo['prims']):
        for x, y in zip(all_bodies(p), all_bodies(q_)):
            for t in ('arcs', 'attrs', 'rels', 'sel'):
                for k in list(x[t]):
                    (x if r.random() < .5 else y)[t].pop(k); n += 1
            for t in ('data', 'vsets'):
                if x[t]: (x if r.random() < .5 else y)[t] = {}; n += 1
    if n < 2: return
    below(b, f, 'lower.usda', lo); return w, b, {}
@law('nested layers', 'layers', '10.3.1', 'A layer inside a layer may be listed by the outer one.')
def _(w, r):
    b = cp(w); c = [f for f in b['files'] if b['files'][f]['sub']]
    if not c: return
    f = r.choice(c); L = b['files'][f]; k = r.randint(1, len(L['sub'])); g = nofile(b, 'group.usda'); o = r.choice([(0, 1), (4, 2), (-3, 1)])
    a = cp(w); a['files'][g] = layer(sub=cp(L['sub'][:k])); a['files'][f]['sub'][:k] = [[g, *o]]
    L['sub'][:k] = [[x, *then(o, (y, z))] for x, y, z in L['sub'][:k]]; return a, b, {}
@law('beaten opinion', 'layers', '10.4', 'What a weaker layer says about a value that is already set does not matter.')
def _(w, r):
    b = cp(w); f = r.choice(list(b['files'])); lo = layer([shell(p) for p in b['files'][f]['prims']]); n = 0
    for p, q_ in zip(b['files'][f]['prims'], lo['prims']):
        def go(x, y):
            nonlocal n
            for k, a in x['attrs'].items():
                if 'value' in a and a['value'] is not None:
                    v = {'double': -5., 'int': -5, 'string': 'beaten', 'double[]': [-5., -6., -7.]}[a['type']]; y['attrs'][k] = {'type': a['type'], **r.choice([{'value': v}, {'value': v, 'samples': [[0, v], [5, v]]}, {'samples': [[1, v]]}])}; n += 1
            for i, j in zip(x['kids'], y['kids']): go(i, j)
        go(p, q_)
    if not n: return
    below(b, f, 'weak.usda', lo); return w, b, {}
@law('said twice', 'layers', '10.3.1', 'A layer may be repeated right below itself.')
def _(w, r):
    b = cp(w); f = r.choice(list(b['files'])); l = cp(b['files'][f]); l['sub'] = []; l['relocates'] = []; below(b, f, 'again.usda', l); return w, b, {}
@law('other folder', 'layers', '9.4', 'Files may move to other folders when their paths follow.')
def _(w, r):
    b = cp(w); m = {f: f if f == b['root'] else r.choice(['parts/', 'parts/deep/', '']) + f for f in b['files']}; rel = lambda a, c: './' + os.path.relpath(c, os.path.dirname(a) or '.')
    if all(k == v for k, v in m.items()): return
    for f in list(b['files']):
        for s in b['files'][f]['sub']: s[0] = rel(m[f], m[s[0]])
    for f, x, k, e, its, i in items(b):
        if its[i][0]: its[i][0] = rel(m[f], m[its[i][0]])
    b['files'] = {m[f]: l for f, l in b['files'].items()}; return w, b, {}
@law('spare layer order', 'layers', '10.3.1', 'Two layers that speak about different prims may change places.')
def _(w, r):
    a = cp(w); f = r.choice(list(a['files'])); mk = Maker(r.random(), arcs=0, variants=0); mk.rank = {}; mk.names = []
    for g in 'PQ': a['files'][f'{g}.usda'] = layer([mk.fill(0, f'/{g}', prim(g), 0)])
    b = cp(a); a['files'][f]['sub'] += [['P.usda', 0, 1], ['Q.usda', 0, 1]]; b['files'][f]['sub'] += [['Q.usda', 0, 1], ['P.usda', 0, 1]]; return a, b, {'loose': True}
# ---------------------------------------------------------------- time
@law('times by hand', 'time', '10.3.1.1', 'A layer offset may be worked into the sample times.')
def _(w, r):
    c = [(f, i) for f in w['files'] for i, s in enumerate(w['files'][f]['sub']) if (s[1] or s[2] != 1) and not any(b['arcs'].get(k) for g in stackof(w, s[0]) for _, b in bodies(w, g) for k in ('references', 'payload'))]
    if not c: return
    f, i = r.choice(c); b = cp(w); s = b['files'][f]['sub'][i]; l = cp(b['files'][s[0]])
    for p in l['prims']: maptimes(p, s[1], s[2])
    l['sub'] = [[g, *then(s[1:], (o, k))] for g, o, k in l['sub']]
    if not any('samples' in a for p in l['prims'] for x in all_bodies(p) for a in x['attrs'].values()) : return
    b['files']['timed.usda'] = l; b['files'][f]['sub'][i] = ['timed.usda', 0, 1]; return w, b, {}
@law('offset carried by a reference', 'time', '10.3.1.1', 'The offset of a layer also moves what its references bring in.')
def _(w, r):
    c = [(f, i) for f in w['files'] for i, s in enumerate(w['files'][f]['sub']) if (s[1] or s[2] != 1) and any(its[j][0] for g, x, k, e, its, j in items(w) if g == s[0]) and not any(not its[j][0] for g, x, k, e, its, j in items(w) if g in stackof(w, s[0]))]
    if not c: return
    f, i = r.choice(c); b = cp(w); s = b['files'][f]['sub'][i]; l = cp(b['files'][s[0]]); b['files']['timed.usda'] = l
    for p in l['prims']: maptimes(p, s[1], s[2])
    for g, x, k, e, its, j in items(b):
        if g == 'timed.usda': its[j][2:] = then(s[1:], its[j][2:])
    l['sub'] = [[g, *then(s[1:], (o, k))] for g, o, k in l['sub']]
    b['files'][f]['sub'][i] = ['timed.usda', 0, 1]; return w, b, {}
@law('offset and a reference at home', 'time', '10.3.1.1', 'An offset on the layer that holds a reference to a prim of the same file moves that prim only by its own layer.')
def _(w, r):
    c = [(f, i) for f in w['files'] for i, s in enumerate(w['files'][f]['sub']) if (s[1] or s[2] != 1) and any(not its[j][0] for g, x, k, e, its, j in items(w) if g == s[0]) and not any(its[j][0] for g, x, k, e, its, j in items(w) if g in stackof(w, s[0]))]
    if not c: return
    f, i = r.choice(c); b = cp(w); s = b['files'][f]['sub'][i]; l = cp(b['files'][s[0]]); b['files']['timed.usda'] = l
    for p in l['prims']: maptimes(p, s[1], s[2])
    l['sub'] = [[g, *then(s[1:], (o, k))] for g, o, k in l['sub']]
    b['files'][f]['sub'][i] = ['timed.usda', 0, 1]; return w, b, {}
@law('reference times by hand', 'time', '10.3.2.1.2', 'The offset of a reference may be worked into the file.')
def _(w, r):
    c = [z for z in items(w) if z[4][z[5]][0] and (z[4][z[5]][2] or z[4][z[5]][3] != 1) and not any(y[0] in stackof(w, z[4][z[5]][0]) for y in items(w))]
    if not c: return
    k = r.randrange(len(c)); b = cp(w); c = [z for z in items(b) if z[4][z[5]][0] and (z[4][z[5]][2] or z[4][z[5]][3] != 1) and not any(y[0] in stackof(b, z[4][z[5]][0]) for y in items(b))]
    it = c[k][4][c[k][5]]; l = cp(b['files'][it[0]])
    for p in l['prims']: maptimes(p, it[2], it[3])
    l['sub'] = [[g, *then(it[2:], (o, s))] for g, o, s in l['sub']]; b['files']['timed.usda'] = l; it[0] = 'timed.usda'; it[2:] = [0, 1]; return w, b, {}
@law('other clock', 'time', '11.3', 'A file with twice the time codes per second and doubled times is the same file.', arcs=.6)
def _(w, r):
    c = [z for z in items(w) if z[4][z[5]][0]]
    c = sorted({z[4][z[5]][0] for z in c if not w['files'][z[4][z[5]][0]]['sub'] and not any(y[0] == z[4][z[5]][0] for y in items(w))})
    if not c: return
    f = r.choice(c); b = cp(w); l = b['files'][f]; l['tcps'] = 48
    for p in l['prims']: maptimes(p, 0, 2)
    if l == {**w['files'][f], 'tcps': 48}: return
    return w, b, {}
def smooth(a): return a['type'] in ('double', 'double[]')
def tween(x, y): return (x + y) / 2 if not isinstance(x, list) else [(i + j) / 2 for i, j in zip(x, y)]
def sampled(w, r, ok, act):
    b = cp(w); c = [(x, k) for _, x in bodies(b) for k, a in x['attrs'].items() if 'samples' in a and all(v is not None for _, v in a['samples']) and ok(a)]
    if not c: return
    for x, k in r.sample(c, max(1, len(c) // 2)): act(x['attrs'][k])
    return w, b, {'skip': ['times']}
@law('sample on the line', 'time', '12.5.2', 'A sample half way between two others, with the value half way, adds nothing.')
def _(w, r):
    def act(a): i = r.randrange(len(a['samples']) - 1); (t, v), (u, z) = a['samples'][i:i + 2]; a['samples'].insert(i + 1, [(t + u) / 2, tween(v, z)])
    return sampled(w, r, lambda a: smooth(a) and len(a['samples']) > 1, act)
@law('sample held', 'time', '12.5.1', 'A whole number holds until the next sample, so it may be said again.')
def _(w, r):
    def act(a): i = r.randrange(len(a['samples'])); t, v = a['samples'][i]; u = a['samples'][i + 1][0] if i + 1 < len(a['samples']) else t + 4; a['samples'].insert(i + 1, [(t + u) / 2, v])
    return sampled(w, r, lambda a: not smooth(a), act)
@law('before the first sample', 'time', '12.5', 'Before the first sample its value holds, and after the last one the last.')
def _(w, r):
    def act(a): a['samples'] = [[a['samples'][0][0] - 3, a['samples'][0][1]]] + a['samples'] + [[a['samples'][-1][0] + 3, a['samples'][-1][1]]]
    return sampled(w, r, lambda a: True, act)
@law('default beside samples', 'time', '12.3', 'At any time, samples win over the default beside them.')
def _(w, r):
    def act(a): a['value'] = {'double': -9., 'int': -9, 'string': 'beside', 'double[]': [-9.]}[a['type']]
    x = sampled(w, r, lambda a: 'value' not in a, act); return x and (x[0], x[1], {'skip': ['default']})
# ---------------------------------------------------------------- lists
def two_steps(field, kinds):
    def f(w, r):
        b = cp(w); c = []
        for g, l in b['files'].items():
            def go(p, path):
                for k, op in (p[field].items() if field != 'vsets' else [('vsets', p['vsets'])]):
                    for e in ('explicit', 'prepend', 'append'):
                        if len(op.get(e, [])) > 1 and len(op) == 1 and (kinds is None or k in kinds): c.append((g, path, k, e))
                for q_ in p['kids']: go(q_, path + [q_['name']])
            for p in l['prims']: go(p, [p['name']])
        if not c: return
        g, path, k, e = r.choice(c); p = find(b['files'][g], '/'.join(path)); op = p[field][k]; its = op.pop(e); n = r.randint(1, len(its) - 1)
        up, lo = {'explicit': ({'append': its[n:]}, {'explicit': its[:n]}), 'prepend': ({'prepend': its[:n]}, {'prepend': its[n:]}), 'append': ({'append': its[n:]}, {'append': its[:n]})}[e]
        p[field][k] = up; l = layer(); q_ = None
        for i, nme in enumerate(path): x = prim(nme, 'over'); (l['prims'] if q_ is None else q_['kids']).append(x); q_ = x
        q_[field][k] = lo; below(b, g, 'step.usda', l); return w, b, {'loose': True}
    return f
law('arcs in two steps', 'lists', '6.6.3', 'A list of references, payloads, inherits or specializes may be edited in two layers.', arcs=1.6)(two_steps('arcs', None))
law('targets in two steps', 'lists', '6.6.3', 'The targets of a relationship may be edited in two layers.')(two_steps('rels', None))
@law('added and deleted', 'lists', '6.6.3', 'A reference that a weaker layer adds and a stronger one deletes was never there.')
def _(w, r):
    b = cp(w); f = r.choice(list(b['files'])); c = [p for p in b['files'][f]['prims'] if 'explicit' not in p['arcs'].get('references', {}) and 'delete' not in p['arcs'].get('references', {})]
    if not c: return
    p = r.choice(c); g = nofile(b, 'gone.usda'); b['files'][g] = layer([prim('Gone', attrs={'a': {'type': 'double', 'value': -1.}, 'b': {'type': 'int', 'value': -1}})]); it = [g, '/Gone', 0, 1]
    if p['arcs'].get('references') == {}: return
    p['arcs'].setdefault('references', {})['delete'] = [it]; l = layer([prim(p['name'], 'over', arcs={'references': {r.choice(['prepend', 'append']): [list(it)]}})])
    b['files']['step.usda'] = l; b['files'][f]['sub'].insert(0, ['step.usda', 0, 1]); return w, b, {'loose': True}
@law('nothing to delete', 'lists', '6.6.3', 'Deleting what is not in the list changes nothing.')
def _(w, r):
    b = cp(w); c = [(x, k) for _, x in bodies(b) for k in ('references', 'payload', 'inherits', 'specializes') if 'explicit' not in x['arcs'].get(k, {}) and 'delete' not in x['arcs'].get(k, {})]; n = 0
    for x, k in r.sample(c, min(3, len(c))): x['arcs'].setdefault(k, {})['delete'] = [['nowhere.usda', '/Nothing', 0, 1] if k in ('references', 'payload') else '/Nothing']; n += 1
    return (w, b, {}) if n else None
# ---------------------------------------------------------------- arcs
@law('go-between file', 'arcs', '10.3.2.1', 'A reference may pass through a file that only refers on.')
def _(w, r):
    b = cp(w); c = [z for z in items(b) if z[4][z[5]][0]]
    if not c: return
    _, _, k, _, its, i = r.choice(c); f, p, o, s = its[i]; o1, s1, o2 = r.choice([(o, s, 0), (o, 1, 0), (0, 1, o)]); s2 = s / s1 if s1 else 1
    if [round(x, 9) for x in then((o1, s1), (o2, s2))] != [round(float(x), 9) for x in (o, s)]: return
    b['files']['between.usda'] = layer([prim('Pass', 'over', arcs={k: {'explicit': [[f, p, o2, s2]]}})]); its[i] = ['between.usda', '/Pass', o1, s1]; return w, b, {}
@law('go-between prim', 'arcs', '10.3.2.1', 'A reference to a child may go to a root prim that refers to that child.', arcs=1.4)
def _(w, r):
    b = cp(w); c = [z for z in items(b) if z[4][z[5]][0] and z[4][z[5]][1].count('/') > 1]
    if not c: return
    _, _, k, _, its, i = r.choice(c); f, p, o, s = its[i]; b['files'][f]['prims'].append(prim('Hall', 'over', arcs={'references': {'explicit': [['', p, 0, 1]]}})); its[i][1] = '/Hall'
    if f in stackof(b, b['root']): return
    return w, b, {}
@law('default prim', 'arcs', '10.3.2.1', 'A reference may leave out the path when the file names a default prim.')
def _(w, r):
    b = cp(w); c = [z for z in items(b) if z[4][z[5]][0] and z[4][z[5]][1].count('/') == 1 and not b['files'][z[4][z[5]][0]]['default']]
    if not c: return
    _, _, _, _, its, i = r.choice(c); f, p = its[i][:2]; its2 = [z[4][z[5]] for z in items(b)]
    b['files'][f]['default'] = p[1:]
    for x in its2:
        if x[0] == f and x[1] == p: x[1] = ''
    return w, b, {}
@law('empty reference', 'arcs', '10.3.2.1', 'A reference to a prim that says nothing adds nothing.')
def _(w, r):
    b = cp(w); c = [x for _, x in bodies(b) if x['arcs'].get('references')]
    if not c: return
    op = r.choice(c)['arcs']['references']; e = r.choice([k for k in op if k != 'delete'] or ['prepend']); l = op.setdefault(e, []); l.insert(r.randint(0, len(l)), ['blank.usda', '/Blank', 0, 1]); b['files']['blank.usda'] = layer([prim('Blank', 'over')]); return w, b, {}
@law('unused class', 'arcs', '10.3.2.3', 'A class that nobody inherits changes nothing else.')
def _(w, r):
    b = cp(w); f = r.choice(list(b['files'])); b['files'][f]['prims'].append(prim('_Spare', 'class', attrs={'a': {'type': 'double', 'value': 1.}}, kids=[prim('x', attrs={'b': {'type': 'int', 'value': 3}})])); return w, b, {'drop': '^/_Spare'}
@law('new name', 'arcs', '8', 'A prim may be renamed when every path follows.')
def _(w, r):
    old, new = r.choice([('x', 'xylophone'), ('_K0', '_Kind'), ('M1', 'Model'), ('y', 'yard')])
    t = json.dumps(w['files']); t2 = re.sub(r'"name": "%s"' % old, f'"name": "{new}"', t); t2 = re.sub(r'(/)%s(?=["/{.\\])' % re.escape(old), r'\1' + new, t2)
    if t == t2: return
    return w, {'root': w['root'], 'files': json.loads(t2)}, {'ren': [old, new]}
def clean_with(kind, r, item=None):
    """a small world with one arc of this kind, and nothing else in its way"""
    mk = Maker(r.random(), arcs=0, variants=0, subs=1); mk.rank = {}; mk.names = []
    one = lambda n, s='def': mk.fill(0, '/' + n, prim(n, s), 0)
    def strip(p):
        for b in all_bodies(p): b['rels'] = {}; b['meta'].pop('active', None)
        return p
    far = strip(one('Part')); near_ = strip(one('Thing')); near_['type'] = near_['type'] or 'Xform'
    w = {'root': 'a0.usda', 'files': {'a0.usda': layer([near_])}}; return w, near_, far
def pasted(near_, far):
    lo = cp(far); lo['name'] = near_['name']
    def over(p): p['spec'] = 'over' if p is lo and False else p['spec']; return p
    return layer([lo])
@law('reference pasted in', 'by hand', '10.4', 'A reference is the same as writing its prim into the weakest layer.', clean=True)
def _(w, r):
    a, n, far = clean_with('references', r); b = cp(a); n['arcs']['references'] = {'prepend': [['part.usda', '/Part', 0, 1]]}; a['files']['part.usda'] = layer([far]); b['files']['paste.usda'] = pasted(n, far); b['files']['a0.usda']['sub'].append(['paste.usda', 0, 1]); return a, b, {}
@law('payload pasted in', 'by hand', '10.4', 'A loaded payload is the same as writing its prim into the weakest layer.', clean=True)
def _(w, r):
    a, n, far = clean_with('payload', r); b = cp(a); n['arcs']['payload'] = {'prepend': [['part.usda', '/Part', 0, 1]]}; a['files']['part.usda'] = layer([far]); b['files']['paste.usda'] = pasted(n, far); b['files']['a0.usda']['sub'].append(['paste.usda', 0, 1]); return a, b, {}
@law('payload or reference', 'by hand', '10.3.2.2', 'A payload that is loaded does what a reference does, when it is the only one.', clean=True)
def _(w, r):
    a, n, far = clean_with('payload', r); a['files']['part.usda'] = layer([far]); b = cp(a); n['arcs']['payload'] = {'prepend': [['part.usda', '/Part', 3, 2]]}; b['files']['a0.usda']['prims'][0]['arcs']['references'] = {'prepend': [['part.usda', '/Part', 3, 2]]}; return a, b, {}
@law('inherit or reference', 'by hand', '10.4', 'To inherit from a prim is to refer to it, when there is no other arc.', clean=True)
def _(w, r):
    a, n, far = clean_with('inherits', r); a['files']['a0.usda']['prims'].append(far); b = cp(a); n['arcs']['inherits'] = {'prepend': ['/Part']}; b['files']['a0.usda']['prims'][0]['arcs']['references'] = {'prepend': [['', '/Part', 0, 1]]}; return a, b, {}
@law('inherit or specialize', 'by hand', '10.4.1', 'To specialize a prim is to inherit from it, when there is no other arc.', clean=True)
def _(w, r):
    a, n, far = clean_with('inherits', r); a['files']['a0.usda']['prims'].append(far); b = cp(a); n['arcs']['inherits'] = {'prepend': ['/Part']}; b['files']['a0.usda']['prims'][0]['arcs']['specializes'] = {'prepend': ['/Part']}; return a, b, {}
@law('chain of classes', 'by hand', '10.4', 'A class of a class may be named directly, after the first.', clean=True)
def _(w, r):
    a, n, far = clean_with('inherits', r); _, _, far2 = clean_with('inherits', r); far2['name'] = 'Base'; far['spec'] = far2['spec'] = 'class'; a['files']['a0.usda']['prims'] += [far, far2]; k = r.choice(['inherits', 'specializes']); b = cp(a)
    n['arcs'][k] = {'prepend': ['/Part']}; far['arcs'][k] = {'prepend': ['/Base']}; b['files']['a0.usda']['prims'][0]['arcs'][k] = {'prepend': ['/Part', '/Base']}; return a, b, {'drop': '^/Part'}
@law('strength order', 'by hand', '10.4', 'Inherit, variant, reference, payload and specialize give the same as five layers in that order.', clean=True)
def _(w, r):
    a, n, _ = clean_with('all', r); b = cp(a); F = a['files']; top = F['a0.usda']; order = ['inherits', 'variant', 'references', 'payload', 'specializes']
    for i, k in enumerate(order):
        p = clean_with(k, r)[2]; p['type'] = ''
        if p['spec'] == 'class': p['spec'] = 'def'
        b['files'][f'step{i}.usda'] = pasted(n, p); b['files']['a0.usda']['sub'].append([f'step{i}.usda', 0, 1])
        if k == 'variant': q_ = cp(p); q_['spec'] = 'over'; n['variants'] = {'v': {'one': q_, 'two': prim('')}}; n['vsets'] = {'prepend': ['v']}; n['sel'] = {'v': 'one'}
        elif k in ('inherits', 'specializes'): p['name'] = 'C_' + k; top['prims'].append(p); n['arcs'][k] = {'prepend': ['/' + p['name']]}
        else: F[k + '.usda'] = layer([p]); n['arcs'][k] = {'prepend': [[k + '.usda', '/Part', 0, 1]]}
    return a, b, {'drop': '^/C_', 'loose': True, 'skip': ['sel', 'spec']}
@law('class reached from outside', 'by hand', '10.3.2.3', 'What the outer file says about a class of a referenced file is as strong as an inherit written there.', clean=True)
def _(w, r):
    a, n, far = clean_with('x', r); c1, c2 = clean_with('x', r)[2], clean_with('x', r)[2]
    for c in (c1, c2): c['name'] = '_Class'; c['spec'] = 'class'
    n['arcs']['references'] = {'prepend': [['part.usda', '/Part', 0, 1]]}; far['arcs']['inherits'] = {'prepend': ['/_Class']}; a['files']['part.usda'] = layer([far, c1]); a['files']['a0.usda']['prims'].append(c2)
    b = cp(a); b['files']['a0.usda']['prims'][0]['arcs']['inherits'] = {'prepend': ['/_Class']}; return a, b, {}
@law('moved child', 'by hand', '10.3.2.6', 'A relocate is the same as the other name in the referenced file.', clean=True)
def _(w, r):
    a, n, far = clean_with('x', r); n['kids'] = []; far['kids'] = [k for k in far['kids'] if k['name'] != 'x'] + [Maker(r.random(), arcs=0, variants=0).__class__ and clean_with('x', r)[2]]; far['kids'][-1]['name'] = 'x'
    n['arcs']['references'] = {'prepend': [['part.usda', '/Part', 0, 1]]}; a['files']['part.usda'] = layer([far]); b = cp(a); a['files']['a0.usda']['relocates'] = [['/Thing/x', '/Thing/z']]; b['files']['part.usda']['prims'][0]['kids'][-1]['name'] = 'z'; return a, b, {'loose': True}
@law('instance', 'by hand', '11.3.3', 'To mark a prim as an instance does not change what one sees in it.', clean=True)
def _(w, r):
    a, n, far = clean_with('x', r); n['kids'] = []; n['arcs']['references'] = {'prepend': [['part.usda', '/Part', 0, 1]]}; a['files']['part.usda'] = layer([far]); m = cp(n); m['name'] = 'Other'; a['files']['a0.usda']['prims'].append(m); b = cp(a)
    for p in b['files']['a0.usda']['prims']: p['meta']['instanceable'] = True
    return a, b, {}
# ---------------------------------------------------------------- variants
def chosen(b): return [(x, s) for _, x in bodies(b) for s in x['variants'] if x['sel'].get(s) in x['variants'][s]]
@law('variant not chosen', 'variants', '10.3.2.5', 'What a variant says that is not chosen does not matter.', variants=2.5)
def _(w, r):
    b = cp(w); n = 0
    for _, x in bodies(b):
        for s, vs in x['variants'].items():
            if 'three' not in vs: q_ = prim('', attrs={'a': {'type': 'double', 'value': -3.}, 'b': {'type': 'int', 'value': -3}}, kids=[prim('x', attrs={'b': {'type': 'int', 'value': -3}}), prim('unseen')]); vs['three'] = q_; n += 1
    return (w, b, {}) if n else None
@law('variant renamed', 'variants', '10.3.2.5', 'A variant may have another name when every choice follows.', variants=2.5)
def _(w, r):
    b = cp(w); n = 0
    for _, x in bodies(b):
        for s, vs in x['variants'].items(): x['variants'][s] = {('uno' if k == 'one' else k): v for k, v in vs.items()}; n += 1
        x['sel'] = {s: 'uno' if v == 'one' else v for s, v in x['sel'].items()}
    return (w, b, {'skip': ['sel']}) if n else None
@law('empty set of variants', 'variants', '10.3.2.5', 'A variant set whose chosen variant says nothing adds nothing.', variants=1.5)
def _(w, r):
    b = cp(w); c = [x for _, x in bodies(b) if x['name'] and 'explicit' not in x['vsets'] and not x['variants']]
    if not c: return
    x = r.choice(c); x['variants']['spare'] = {'none': prim('')}; x['vsets'].setdefault('append', []).append('spare'); x['sel']['spare'] = 'none'; return w, b, {'skip': ['sel']}
@law('variant pasted in', 'variants', '10.4', 'The chosen variant is the same as writing it into the weakest layer.', clean=True)
def _(w, r):
    a, n, far = clean_with('v', r); b = cp(a); q_ = cp(far); q_['spec'] = 'over'; other = prim('', attrs={'a': {'type': 'double', 'value': -4.}}); far['spec'] = 'over'; far['type'] = ''
    n['variants'] = {'v': {'one': other, 'two': q_}}; n['vsets'] = {'prepend': ['v']}; n['sel'] = {'v': 'two'}; b['files']['paste.usda'] = pasted(n, far); b['files']['a0.usda']['sub'].append(['paste.usda', 0, 1]); return a, b, {'skip': ['sel']}
@law('choice from outside', 'variants', '10.3.2.5.1', 'The strongest choice counts, so the one in the referenced file may be anything.', clean=True)
def _(w, r):
    a, n, far = clean_with('v', r); k1, k2 = clean_with('v', r)[2], clean_with('v', r)[2]
    for k in (k1, k2): k['type'] = ''
    far['variants'] = {'v': {'one': k1, 'two': k2}}; far['vsets'] = {'prepend': ['v']}; far['sel'] = {'v': 'one'}; n['sel'] = {'v': 'two'}; n['arcs'][r.choice(['references', 'payload'])] = {'prepend': [['part.usda', '/Part', 0, 1]]}; a['files']['part.usda'] = layer([far]); b = cp(a)
    q_ = b['files']['part.usda']['prims'][0]; q_['sel'] = r.choice([{}, {'v': 'two'}]); return a, b, {}
# ---------------------------------------------------------------- values
@law('dictionary in two halves', 'values', '12.2.5', 'The entries of customData may come from two layers.')
def _(w, r):
    b = cp(w); f = r.choice(list(b['files'])); up = b['files'][f]; lo = layer([shell(p) for p in up['prims']]); n = 0
    def go(x, y):
        nonlocal n
        if len(x['data']) > 1: k = r.choice(list(x['data'])); y['data'] = {k: x['data'].pop(k)}; n += 1
        elif isinstance(x['data'].get('m'), dict): pass
        for i, j in zip(x['kids'], y['kids']): go(i, j)
    for p, q_ in zip(up['prims'], lo['prims']): go(p, q_)
    if not n: return
    below(b, f, 'half.usda', lo); return w, b, {}
@law('nothing to block', 'values', '12.3.6', 'To block a value that nobody set is the same as not to set it.', clean=True)
def _(w, r):
    a, n, far = clean_with('x', r); n['attrs'].pop('a', None); a['files']['a0.usda']['sub'] = []; b = cp(a); n['attrs']['a'] = {'type': 'double'}; b['files']['a0.usda']['prims'][0]['attrs']['a'] = {'type': 'double', 'value': None}; return a, b, {}
@law('blocked is gone', 'values', '12.3.6', 'Behind a block, a weaker value does not matter.', clean=True)
def _(w, r):
    a, n, far = clean_with('x', r); n['attrs']['a'] = {'type': 'double', 'value': None}; b = cp(a); n['arcs']['references'] = {'prepend': [['part.usda', '/Part', 0, 1]]}; far['attrs'].pop('a', None); b['files']['a0.usda']['prims'][0]['arcs']['references'] = {'prepend': [['part.usda', '/Part', 0, 1]]}
    a['files']['part.usda'] = layer([cp(far)]); far['attrs']['a'] = r.choice([{'type': 'double', 'value': 5.}, {'type': 'double', 'samples': [[0, 1.], [4, 9.]]}]); b['files']['part.usda'] = layer([far]); return a, b, {}
@law('switched off', 'values', '11.3', 'What is below a prim that is switched off does not matter.')
def _(w, r):
    c = [p for p in w['files'][w['root']]['prims'] if p['kids']]
    if not c: return
    n = r.choice(c)['name']; a = cp(w); find(a['files'][a['root']], n)['meta']['active'] = False; b = cp(a); find(b['files'][b['root']], n)['kids'] = []; return a, b, {}
@law('bare over', 'values', '7', 'An over that says nothing about a prim that exists adds nothing.')
def _(w, r):
    b = cp(w); f = r.choice(list(b['files'])); lo = layer([shell(p) for p in b['files'][f]['prims']]); b['files']['bare.usda'] = lo; b['files']['hold.usda'] = b['files'][f]; i = f == b['root']
    b['files'][f] = layer(sub=[['bare.usda', 0, 1], ['hold.usda', 0, 1]], default=b['files'][f]['default'], tcps=b['files'][f]['tcps']); return w, b, {}
# ---------------------------------------------------------------- the way it is written
@law('other spelling', 'writing', '16', 'Comments, blank lines, brackets around one item and the order of the attributes do not matter.')
def _(w, r):
    b = cp(w)
    for _, x in bodies(b): k = list(x['attrs']); r.shuffle(k); x['attrs'] = {i: x['attrs'][i] for i in k}
    for f, l in b['files'].items():
        t = text(l); t = re.sub(r' = (<[^<>\n]+>)$', r' = [\1,]', t, flags=re.M); t = re.sub(r'^( *)(over|def|class) (.*)$', r'\1# a note\n\n\1\2   \3', t, flags=re.M); l['text'] = t.replace(' = {\n', ' = { # open\n').replace('    ', '\t')
    return w, b, {}
@law('binary file', 'writing', '16', 'A file may be written as text or as crate, the binary form.')
def _(w, r):
    b = cp(w); m = {f: f if f == b['root'] else f.replace('.usda', '.usdc') for f in b['files']}
    if len(m) < 2: return
    for l in b['files'].values():
        for s in l['sub']: s[0] = m[s[0]]
    for f, x, k, e, its, i in items(b):
        if its[i][0]: its[i][0] = m[its[i][0]]
    b['files'] = {m[f]: l for f, l in b['files'].items()}; return w, b, {}
def make(name, seed):
    """a pair of worlds for a law, or None"""
    L = LAWS[name]; r = random.Random(f'{name}/{seed}'); o = dict(assets=2, subs=2, spread=.85); o.update(L['mk'])
    w = None if L['clean'] else world(r.randrange(1 << 30), **o); return L['f'](w, r)
