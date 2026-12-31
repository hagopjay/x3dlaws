"""python house.py OUT   one small house in nine writings, built by six engines. The page draws the triangles that they gave."""
import sys, json, tempfile; from laws import *; from engines import *; from check import differ
R0 = random.Random(7); NONE = {'p': [0., 0., 0.], 'z': [0., 0., 1.], 'x': [1., 0., 0.]}
def part(cls, name, kind, place, region, depth, up=False, items=None, openings=()):
    p = {'p': list(map(float, place[0])), 'z': [0., 0., 1.], 'x': [float(math.cos(place[1])), float(math.sin(place[1])), 0.]} if isinstance(place, tuple) else place
    e = el(R0, cls, name, [p], items or [prism(region, depth, up)], [list(map(list, r)) for r in region], depth, matrix(p) @ (UP if up else np.eye(4)), openings); e['kind'] = kind; return e
def wall_(name, at, a, L, H, t, holes=()):
    g = box(0, 0, L, H)
    for x, y, u, v in holes: g = g.difference(box(x, u, y, v))
    e = part('IFCWALL', name, 'wall', (at, a), RING(g), t, True, [ext(rect(L, t, (L / 2, t / 2)), H)], [hole(*o, t, .05) for o in holes]); e['size'] = (L, H, t); return e
def gable_(name, at, a, W, H, h, t, holes=()):
    g = Polygon([(0, 0), (W, 0), (W, h), (W / 2, H), (0, h)]); k = (H - h) / (W / 2); n = math.hypot(1, k); N = [[-k / n, 0, 1 / n], [k / n, 0, 1 / n]]; s = ext(rect(W, t, (W / 2, t / 2)), H)
    for x, y, u, v in holes: g = g.difference(box(x, u, y, v))
    for m in N: s = {'k': 'bool', 'op': 'DIFFERENCE', 'clip': True, 'a': s, 'b': {'k': 'half', 'p': [W / 2, 0, H], 'n': m, 'agree': False}}
    e = part('IFCWALL', name, 'wall', (at, a), RING(g), t, True, [s], [hole(*o, t, .05) for o in holes]); e['size'] = (W, H, t); return e
bx = lambda x, y: [[(0, 0), (x, 0), (x, y), (0, y)]]
def house():
    Hf = math.pi / 2; E = [part('IFCSLAB', 'floor', 'floor', ((-.3, -.3, -.2), 0), bx(8.6, 6.6), .2)]
    E.append(wall_('front wall', (0, 0, 0), 0, 8, 2.6, .3, [(.8, 2.2, .9, 2.2), (3.4, 4.5, 0, 2.2), (5.6, 7.2, .9, 2.2)])); E.append(wall_('back wall', (0, 5.7, 0), 0, 8, 2.6, .3, [(1, 3, .5, 2.2), (5, 6.4, .9, 2.2)]))
    E.append(gable_('left gable', (.3, .3, 0), Hf, 5.4, 4.45, 2.6, .3, [(1.9, 3.5, .9, 2.2)])); E.append(gable_('right gable', (8, .3, 0), Hf, 5.4, 4.45, 2.6, .3, [(2.2, 3.2, 2.5, 3.5)]))
    E.append(wall_('inner wall', (4.9, .3, 0), Hf, 5.4, 2.4, .12, [(3.6, 4.5, 0, 2.1)]))
    s = (4.45 - 2.6) / 2.7; L = math.hypot(1, s); c, z = 1 / L, s / L; rl = 3.62 * L                                                      # the two halves of the roof, drawn on their own slope
    for nm, y, k in (('front roof', 3., -1), ('back roof', 3., 1)): x = [float(-k), 0., 0.]; zz = [0., -s * -k / L * -1 * -1, c]; zz = [0., k * z, c]; E.append(part('IFCSLAB', nm, 'roof', {'p': [-.35 if k < 0 else 8.35, y, 4.45], 'z': zz, 'x': x}, [[(0, -rl), (8.7, -rl), (8.7, 0), (0, 0)]], .18))
    E.append(part('IFCCOLUMN', 'chimney', 'brick', ((5.9, 3.7, 2.4), 0), bx(.62, .62), 2.75))
    for i, x in enumerate((3.05, 4.7)): e = part('IFCCOLUMN', f'porch post {i + 1}', 'steel', ((x + .05, -1.25, 0), 0), [[(a - .05, b - .05) for a, b in [(0, 0), (.1, 0), (.1, .012), (.012, .012), (.012, .1), (0, .1)]]], 2.3, items=[ext({'k': 'L', 's': (.1, .1, .012), 'at': (0, 0)}, 2.3)]); E.append(e)
    E.append(part('IFCSLAB', 'canopy', 'steel', ((2.8, -1.4, 2.3), 0), bx(2.2, 1.4), .1)); E.append(part('IFCSLAB', 'step', 'floor', ((2.95, -1.3, -.2), 0), bx(1.9, 1.), .15)); return E
r1 = lambda: random.Random(3)
def solid_of(e): return e['items'][0]
def tri(e): shuffled(r1(), e, None)
def fcs(e): asmesh('brep')(r1(), e, None)
def drawnin(e): e.update(items=[region_solid(e)], openings=[]) if e['openings'] else None
def keep(e):
    g = solid_of(e)
    def f(s): return s if s['k'] != 'bool' else {'k': 'bool', 'op': 'INTERSECTION', 'a': f(s['a']), 'b': {**s['b'], 'agree': True}}
    e['items'] = [f(g)]
def longer(e):
    def f(s): s.update(dir=[0., 0., 2.]) if s['k'] == 'ext' else f(s['a'])
    f(solid_of(e))
def join_(e): g = solid_of(e); (two_parts(random.Random(e['name']), e, None), e.update(items=[{'k': 'bool', 'op': 'UNION', 'a': e['items'][0], 'b': e['items'][1]}])) if g['k'] == 'ext' else None
def mirr(e):
    g = solid_of(e)
    if g['k'] == 'ext': p = ring_of(e); m = min(x for x, y in p) + max(x for x, y in p) + 1.4; g['prof'] = {'k': 'moved', 'of': poly([[m - x, y] for x, y in p]), 'x': (-1., 0.), 'y': (0., 1.), 'o': (m, 0.)}   # the mirror stands 0.7 m beside the middle
def each(f): return lambda E: [f(e) for e in E]
def mixed(E):
    F = {'front wall': tri, 'back wall': longer, 'left gable': keep, 'right gable': keep, 'back roof': longer, 'front roof': mirr, 'chimney': join_, 'canopy': mirr, 'floor': join_, 'inner wall': fcs}
    for e in E: F.get(e['name'], lambda e: None)(e)
W = [('plain', 'Plain', 'Drawn upwards, with openings and planes that cut.', lambda E: None, {}), ('drawn', 'Holes in the outline', 'Windows are part of the drawn outline.', each(drawnin), {}), ('faces', 'As faces', 'Every part is a shell of flat faces.', each(fcs), {}), ('feet', 'In feet', 'Every length is in feet.', lambda E: None, {'unit': 'ft'}),
     ('index', 'Triangles with an index', 'Corners are reached through a second list of numbers.', each(tri), {}), ('keep', 'Kept, not cut', 'Gables keep what is below the roof instead of losing what is above.', each(keep), {}), ('long', 'Direction of length 2', 'The arrow that says “upwards” is twice as long. The depth is the same.', each(longer), {}), ('join', 'Joined from two', 'Every part is the union of a lower and an upper piece.', each(join_), {}), ('mirror', 'Mirrored twice', 'Every outline is the mirror image of its mirror image.', each(mirr), {}), ('mixed', 'A bit of each', 'Each part in another of these ways, as in a file that many hands have worked on.', mixed, {})]
if __name__ == '__main__':
    d = tempfile.mkdtemp(); M, key, out = [], {}, {'engines': list(ENGINES), 'parts': [[e['name'], e['kind'], round(what(e)['volume'], 4), round(what(e)['area'], 3)] for e in house()], 'writings': []}
    LV = {n: Live(n) for n in ENGINES}
    for k, name, says, f, how in W:
        R0.seed(7); E = house(); f(E); t = text({'els': E, 'how': how}); p = f'{d}/{k}.ifc'; open(p, 'w').write(t); G = [e['guid'] for e in E]; w = {'key': k, 'name': name, 'says': says, 'got': {}, 'lines': [s for s in t.split('\n') if s.startswith('#')]}
        for n, L in LV.items():
            a = L.ask(p, G); row = []
            for e in E:
                m = a.get('els', {}).get(e['guid'])
                if not m or not m[1]: row.append(None); continue
                q_ = measure(*m); bad = differ(what(e), q_, 2e-3); X, F = np.array(m[0]).reshape(-1, 3).round(3), np.array(m[1]); u, j = np.unique(X, axis=0, return_inverse=True); T = j.ravel()[F].tolist(); s = json.dumps([u.ravel().tolist(), T], separators=(',', ':'))
                if s not in key: key[s] = len(M); M.append(json.loads(s))
                row.append([key[s], round(abs(q_['volume']), 4), round(q_['area'], 3), bad[0] if bad else 0])
            w['got'][n] = row
        out['writings'].append(w); print(k, {n: [E[i]['name'] if r is None else f"{E[i]['name']}:{r[3]}" for i, r in enumerate(v) if r is None or r[3]] for n, v in w['got'].items() if any(r is None or r[3] for r in v)})
    for w in out['writings']: w['lines'] = [len(w['lines'])]
    out['meshes'] = M; json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':')); print(len(M), os.path.getsize(sys.argv[1])); [L.close() for L in LV.values()]
