"""A small model of USD files: worlds are plain dictionaries that can be rewritten, written as .usda, and made at random.
world = {'root': file, 'files': {file: layer}}
layer = {'sub': [[file, offset, scale]], 'default': name|None, 'tcps': n|None, 'relocates': [[from, to]], 'prims': [prim], 'vars': {}}
prim  = {'name', 'spec', 'type', 'arcs': {kind: listop}, 'vsets': listop, 'sel': {set: choice}, 'variants': {set: {choice: body}},
         'attrs': {name: attr}, 'rels': {name: listop}, 'data': {}, 'kids': [prim], 'meta': {}}
listop = {'explicit': [...]} or any of {'prepend','append','delete'}.   item of references and payload = [file, path, offset, scale]"""
import random, copy, json, os
ARCS = ('inherits', 'references', 'payload', 'specializes')
TYPES = {'a': 'double', 'b': 'int', 'c': 'string', 'd': 'double[]'}
def prim(name, spec='def', type='', **k):
    p = {'name': name, 'spec': spec, 'type': type, 'arcs': {}, 'vsets': {}, 'sel': {}, 'variants': {}, 'attrs': {}, 'rels': {}, 'data': {}, 'kids': [], 'meta': {}}
    p.update(k); return p
def layer(prims=(), **k):
    l = {'sub': [], 'default': None, 'tcps': None, 'relocates': [], 'prims': list(prims), 'vars': {}}; l.update(k); return l
# ---------------------------------------------------------------- writing
def num(x): return repr(int(x)) if float(x).is_integer() else repr(x)
def q(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'
def lit(v):
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, str): return q(v)
    if isinstance(v, (list, tuple)): return '[' + ', '.join(lit(x) for x in v) + ']'
    if v is None: return 'None'
    return num(v)
def dic(d, ind):
    o = '{\n'
    for k, v in d.items():
        if isinstance(v, dict): o += f'{ind}    dictionary {k} = {dic(v, ind + "    ")}\n'
        else: o += f'{ind}    {"bool" if isinstance(v, bool) else "int" if isinstance(v, int) else "double" if isinstance(v, float) else "string"} {k} = {lit(v)}\n'
    return o + ind + '}'
def retime(off, sc):
    a = ([f'offset = {num(off)}'] if off else []) + ([f'scale = {num(sc)}'] if sc != 1 else [])
    return f' ({"; ".join(a)})' if a else ''
def item(kind, i):
    if kind in ('references', 'payload'):
        f, p, off, sc = i
        return (f'@{f}@' if f else '') + (f'<{p}>' if p else '') + ('<>' if not f and not p else '') + retime(off, sc)
    if kind == 'vsets': return q(i)
    return f'<{i}>'
def listop(kind, word, op, ind, pre=''):
    o = []
    for k in ('explicit', 'delete', 'add', 'prepend', 'append', 'reorder'):
        if k not in op: continue
        v = op[k]; w = '' if k == 'explicit' else k + ' '
        o.append(f'{ind}{w}{pre}{word} = ' + ('None' if not v else item(kind, v[0]) if len(v) == 1 else '[' + ', '.join(item(kind, x) for x in v) + ']'))
    return o
def attr(n, a, ind):
    o = []; t = a['type']; c = 'custom ' if a.get('custom') else ''; u = 'uniform ' if a.get('uniform') else ''
    if 'value' in a or not ('samples' in a or 'to' in a): o.append(f'{ind}{c}{u}{t} {n}' + (f' = {lit(a["value"])}' if 'value' in a else ''))
    if 'samples' in a: o.append(f'{ind}{c}{t} {n}.timeSamples = {{' + ', '.join(f'{num(k)}: {lit(v)}' for k, v in a['samples']) + '}')
    if 'to' in a: o += listop('rel', n + '.connect', a['to'], ind, f'{c}{t} ')
    return o
def body(p, ind):
    o = []
    if p['meta'].get('order'): o.append(f'{ind}reorder nameChildren = {lit(p["meta"]["order"])}')
    for n, a in p['attrs'].items(): o += attr(n, a, ind)
    for n, r in p['rels'].items(): o += listop('rel', n, r, ind, 'rel ') if r else [f'{ind}rel {n}']
    for s, vs in p['variants'].items():
        o.append(f'{ind}variantSet {q(s)} = {{')
        for v, b in vs.items():
            m = head(b, ind + '        '); o.append(f'{ind}    {q(v)}' + (' (\n' + '\n'.join(m) + f'\n{ind}    )' if m else '') + ' {'); o += body(b, ind + '        '); o.append(ind + '    }')
        o.append(ind + '}')
    for k in p['kids']: o += show(k, ind)
    return o
def head(p, ind):
    m = []
    for k in ('active', 'instanceable'):
        if k in p['meta']: m.append(f'{ind}{k} = {lit(p["meta"][k])}')
    if p['data']: m.append(f'{ind}customData = {dic(p["data"], ind)}')
    if 'kind' in p['meta']: m.append(f'{ind}kind = {q(p["meta"]["kind"])}')
    for k in ARCS:
        if p['arcs'].get(k): m += listop(k, k, p['arcs'][k], ind)
    if p['sel']: m.append(f'{ind}variants = {{\n' + ''.join(f'{ind}    string {s} = {q(v)}\n' for s, v in p['sel'].items()) + ind + '}')
    if p['vsets']: m += listop('vsets', 'variantSets', p['vsets'], ind)
    return m
def show(p, ind=''):
    m = head(p, ind + '    ')
    return [f'{ind}{p["spec"]} {p["type"] + " " if p["type"] else ""}{q(p["name"])}' + (' (\n' + '\n'.join(m) + f'\n{ind})' if m else ''), ind + '{'] + body(p, ind + '    ') + [ind + '}']
def text(l):
    m = []
    if l['default']: m.append(f'    defaultPrim = {q(l["default"])}')
    if l['tcps']: m.append(f'    timeCodesPerSecond = {num(l["tcps"])}')
    if l['vars']: m.append(f'    expressionVariables = {dic(l["vars"], "    ")}')
    if l['relocates']: m.append('    relocates = {\n' + ''.join(f'        <{a}>: <{b}>,\n' for a, b in l['relocates']) + '    }')
    if l['sub']: m.append('    subLayers = [\n' + ',\n'.join(f'        @{f}@{retime(o, s)}' for f, o, s in l['sub']) + '\n    ]')
    o = ['#usda 1.0'] + (['(', *m, ')'] if m else [])
    for p in l['prims']: o += [''] + show(p)
    return '\n'.join(o) + '\n'
def save(w, d):
    os.makedirs(d, exist_ok=True)
    for f, l in w['files'].items():
        p = os.path.join(d, f); os.makedirs(os.path.dirname(p), exist_ok=True); t = l['text'] if 'text' in l else text(l)
        if f.endswith('.usdc'):
            from pxr import Sdf
            x = Sdf.Layer.CreateAnonymous('.usda'); x.ImportFromString(t); x.Export(p)
        else: open(p, 'w').write(t)
    return os.path.join(d, w['root'])
# ---------------------------------------------------------------- walking
def walk(prims, base=''):
    for p in prims:
        path = f'{base}/{p["name"]}'; yield path, p; yield from walk(p['kids'], path)
        for s, vs in p['variants'].items():
            for v, b in vs.items(): yield from walk(b['kids'], f'{path}{{{s}={v}}}')
# ---------------------------------------------------------------- random worlds
class Maker:
    """Every value is a different number, so a wrong winner always shows. Times are whole and scales powers of two, so sums are exact."""
    def __init__(s, seed, **o):
        s.r = random.Random(seed); s.n = 0
        s.o = dict(assets=3, subs=2, relocates=0, instance=0, spread=1.0, arcs=1.0, variants=1.0, offsets=1.0, delete=1.0); s.o.update(o)
    def v(s): s.n += 1; return s.n
    def chance(s, p): return s.r.random() < p
    def attr(s, n):
        t = TYPES[n]; a = {'type': t}; r = s.r.random()
        mk = {'double': lambda: float(s.v()), 'int': s.v, 'string': lambda: f's{s.v()}', 'double[]': lambda: [float(s.v()), float(s.v())]}[t]
        if r < .62: a['value'] = mk()
        if r > .5: a['samples'] = [[k, mk()] for k in sorted(s.r.sample([-4, 0, 1, 2, 4, 6, 8, 10], s.r.randint(1, 3)))]
        if s.chance(.05): a = {'type': t, 'value': None}
        elif s.chance(.04) and 'samples' in a: a['samples'][-1][1] = None
        return a
    def op(s, items, solo=False):
        """a random list edit of these items, no item twice"""
        items = list(items); r = s.r.random()
        if not items: return {}
        if solo or r < .3: return {'explicit': items}
        if r < .65: return {'prepend': items}
        if r < .85: return {'append': items}
        k = s.r.randint(0, len(items)); o = {}
        if items[:k]: o['prepend'] = items[:k]
        if items[k:]: o[s.r.choice(['append', 'delete']) if s.o['delete'] else 'append'] = items[k:]
        return o
    def off(s): return (s.r.choice([0, 0, 2, -3, 10]), s.r.choice([1, 1, 2, .5])) if s.chance(.3 * s.o['offsets']) else (0, 1)
    def some(s, pool, k): pool = list(pool); s.r.shuffle(pool); return pool[:k]
    def pick(s, i, path, deep):
        """places that an arc of `path` in asset i may point to: always later ones, so there is no circle"""
        root = path.split('/')[1].split('{')[0]; rank = s.rank.get(root, 0)
        inner = [f'/{n}' for n in s.names if s.rank[n] > rank]
        outer = [(f'a{j}.usda', p) for j in range(i + 1, s.o['assets']) for p in ('/M0', '/M1', '/M0/x', '/_K0')]
        return inner, [] if root[0] == '_' else outer   # a class that pulls in a file which uses the class would be a circle
    def fill(s, i, path, p, deep, invar=False):
        o = s.o; inner, outer = s.pick(i, path, deep); ch = s.chance
        for n in TYPES:
            if ch(.3): p['attrs'][n] = s.attr(n)
        if ch(.2): p['data'] = {'k': s.v(), **({'m': {'u': s.v()}} if ch(.5) else {}), **({'w': f's{s.v()}'} if ch(.4) else {})}
        if ch(.15): p['rels']['r'] = s.op(s.some(sorted({path.split('{')[0], '/M1', '/_K0', '/M0/x', '/M0/x.a'}), s.r.randint(1, 2)))
        if ch(.05): p['meta']['kind'] = s.r.choice(['component', 'group', 'prop'])
        if ch(.02): p['meta']['active'] = False
        if o['instance'] and ch(o['instance']): p['meta']['instanceable'] = True
        k = o['arcs']; cls = [x for x in inner if x[1] == '_']
        if cls and ch(.16 * k): p['arcs']['inherits'] = s.op(s.some(cls, s.r.randint(1, 2)))
        if cls and ch(.12 * k): p['arcs']['specializes'] = s.op(s.some(cls, s.r.randint(1, 2)))
        for kind, pr in (('references', .22), ('payload', .1)):
            if ch(pr * k):
                its = [[f, q_, *s.off()] for f, q_ in s.some(outer, 1)] + ([['', x, *s.off()] for x in s.some(inner, 1)] if ch(.35) else [])
                its = its if ch(.5) else its[::-1]
                if its: p['arcs'][kind] = s.op(its)
        if ch(.12 * o['variants']) and not invar:
            st = s.r.choice(['v', 'v', 'w']); p['vsets'] = s.r.choice([{'prepend': [st]}, {'append': [st]}, {'explicit': [st]}]); p['variants'][st] = {}
            for c in ('one', 'two'):
                b = prim('', kids=[]); s.fill(i, f'{path}{{{st}={c}}}', b, deep + 1, True); p['variants'][st][c] = b
        if ch(.14 * o['variants']): p['sel'][s.r.choice(['v', 'v', 'w'])] = s.r.choice(['one', 'two'])
        if deep < 2:
            for n in ('x', 'y'):
                if ch(.32 if deep else .5): c = prim(n, s.r.choice(['def', 'over', 'def', 'class'] if ch(.2) else ['def', 'over']), s.r.choice(['', '', 'Xform', 'Scope'])); s.fill(i, f'{path}/{n}', c, deep + 1, invar); p['kids'].append(c)
        return p
    def layer(s, i):
        l = layer(); names = ['M0', 'M1', '_K0', '_K1', '_K2']
        for n in names:
            if s.chance(.72 * s.o['spread']): l['prims'].append(s.fill(i, '/' + n, prim(n, 'class' if n[0] == '_' else s.r.choice(['def', 'def', 'over']), s.r.choice(['', 'Xform', 'Scope'])), 0))
        return l
    def world(s):
        s.rank = {'M0': 0, 'M1': 1, '_K0': 2, '_K1': 3, '_K2': 4}; s.names = list(s.rank); w = {'root': 'a0.usda', 'files': {}}
        for i in range(s.o['assets']):
            l = s.layer(i); w['files'][f'a{i}.usda'] = l
            for n in ('M0', 'M1'):   # so that an arc always has a target
                if all(p['name'] != n for p in l['prims']): l['prims'].append(prim(n))
            if all(p['name'] != '_K0' for p in l['prims']): l['prims'].append(prim('_K0', 'class'))
            for k in range(s.r.randint(0, s.o['subs'])):
                f = f'a{i}s{k}.usda'; w['files'][f] = s.layer(i); l['sub'].append([f, *s.off()])
        for i in range(s.o['assets']):
            if s.o['relocates'] and s.chance(s.o['relocates']):
                src = s.r.choice(['/M0/x', '/M0/y', '/M1/x', '/M0/x/y']); dst = s.r.choice([src.rsplit('/', 1)[0] + '/z', '/M0/z', '/M1/z'])
                if not dst.startswith(src): w['files'][f'a{i}.usda']['relocates'].append([src, dst])
        return w
def world(seed, **o): return Maker(seed, **o).world()
