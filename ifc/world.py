"""A small building as plain data, its IFC text, and what it is.
An element: {cls, guid, name, place: [frame, ...], items: [solid], openings: [{place, items}], map}. A frame: {p, z, x}, where z and x may be left out.
What it is (`is`): a flat region with holes, a depth, and a matrix that puts it in the world. That gives volume, surface, centre and box without any IFC."""
import numpy as np, copy, random, math
from shapely.geometry import Polygon, box
cp = copy.deepcopy
def T(p=(0, 0, 0), R=None): M = np.eye(4); M[:3, 3] = p; M[:3, :3] = np.eye(3) if R is None else R; return M
def turn(a, ax=2): c, s = math.cos(a), math.sin(a); R = np.eye(3); i, j = [(1, 2), (2, 0), (0, 1)][ax]; R[i, i] = R[j, j] = c; R[i, j] = -s; R[j, i] = s; return R
def matrix(f):
    z = np.array(f.get('z') or (0, 0, 1), float); z /= np.linalg.norm(z); x = f.get('x'); x = np.array(x if x else ((1, 0, 0) if abs(z[0]) < .999999 else (0, 1, 0) if False else (0, 0, 1)), float)
    x = x - z * (x @ z); x /= np.linalg.norm(x); return T(f['p'], np.array([x, np.cross(z, x), z]).T)
def frame(M): R = M[:3, :3]; return {'p': M[:3, 3].tolist(), 'z': R[:, 2].tolist(), 'x': R[:, 0].tolist()}
def chain(P): M = np.eye(4)[:]; [M := M @ matrix(f) for f in P]; return M
def what(e):
    """volume, surface, centre, box, from the definition"""
    g, d, M = e['is']['region'], e['is']['depth'], e['is']['M']; q = Polygon(g[0], g[1:]); c = q.centroid; P = np.array([(x, y, w) for x, y in g[0] for w in (0, d)]) @ M[:3, :3].T + M[:3, 3]
    return {'volume': q.area * d, 'area': 2 * q.area + q.length * d, 'centre': (M[:3, :3] @ [c.x, c.y, d / 2] + M[:3, 3]).tolist(), 'box': [P.min(0).tolist(), P.max(0).tolist()]}
RING = lambda q: [list(map(list, q.exterior.coords))[:-1]] + [list(map(list, r.coords))[:-1] for r in q.interiors]
# ---- solids and profiles
rect = lambda x, y, at=(0, 0), **k: {'k': 'rect', 'x': x, 'y': y, 'at': at, **k}                # at: the middle
poly = lambda pts, voids=(), **k: {'k': 'poly', 'pts': [list(p) for p in pts], 'voids': [[list(p) for p in v] for v in voids], **k}
ext = lambda prof, depth, at=None, dir=None, **k: {'k': 'ext', 'prof': prof, 'depth': depth, 'at': at, 'dir': dir, **k}
STAND = {'p': [0, 0, 0], 'z': [0, -1, 0], 'x': [1, 0, 0]}                                        # drawn on the face of a wall: x along, y up, and into -y
def prism(region, depth, up=False):
    """the region as one solid: flat on the ground, or standing with its thickness along y"""
    return ext(poly(region[0], region[1:]), depth, {'p': [0, depth, 0], 'z': [0, -1, 0], 'x': [1, 0, 0]} if up else None)
def mesh_of(region, depth, up=False):
    """corners and faces (loops, outer first) of the prism, looked at from outside"""
    P, F = [], []; put = lambda x, y, w: (P.append([x, w, y] if up else [x, y, w]), len(P) - 1)[1]
    ccw = lambda r, want: r if (Polygon(r).exterior.is_ccw == want) else r[::-1]; R = [ccw(region[0], not up)] + [ccw(v, up) for v in region[1:]]
    lo = [[put(x, y, 0) for x, y in r] for r in R]; hi = [[put(x, y, depth) for x, y in r] for r in R]; F.append([r[::-1] for r in lo]); F.append(hi)
    for a, b in zip(lo, hi): n = len(a); F += [[[a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]]] for i in range(n)]
    return P, F
# ---- the elements of a random building
GID = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$'
def gid(r): return r.choice('0123') + ''.join(r.choice(GID) for _ in range(21))
def el(r, cls, name, place, items, region, depth, M, openings=()): return {'cls': cls, 'guid': gid(r), 'name': name, 'place': place, 'items': items, 'openings': list(openings), 'is': {'region': region, 'depth': depth, 'M': M}}
UP = T((0, 0, 0), np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]))                                  # region (u, v) and depth w to x, z, y
def hole(a, b, c, d, t, over=0.): return {'place': [{'p': [a, 0, c]}], 'items': [ext(rect(b - a, d - c, ((b - a) / 2, (d - c) / 2)), t + 2 * over, {'p': [0, t + over, 0], 'z': [0, -1, 0], 'x': [1, 0, 0]})], 'cut': [a, b, c, d]}
q = lambda r, a, b, s=.05: round(round(r.uniform(a, b) / s) * s, 4)
def spot(r): a = r.choice([0, 0, 90, 180, 270, 30, 47.3]) * math.pi / 180; return {'p': [q(r, -8, 8), q(r, -8, 8), 0.], 'z': [0., 0., 1.], 'x': [math.cos(a), math.sin(a), 0.]}
def wall(r, n=None, over=None):
    L, H, t = q(r, 3, 7), q(r, 2.4, 3.2), q(r, .1, .4); n = r.choice([1, 2]) if n is None else n; O, w = [], L / max(n, 1); over = r.choice([0., .1]) if over is None else over
    for i in range(n): a = q(r, i * w + .2, i * w + w * .4); b = q(r, i * w + w * .55, i * w + w - .2); c = q(r, .3, 1.); O.append((a, b, c, q(r, 1.6, H - .2)))
    p = spot(r); g = box(0, 0, L, H)
    for a, b, c, d in O: g = g.difference(box(a, c, b, d))
    e = el(r, 'IFCWALL', 'wall', [p], [ext(rect(L, t, (L / 2, t / 2)), H)], RING(g), t, matrix(p) @ UP, [hole(*o, t, over) for o in O]); e['size'] = (L, H, t); return e
def slab(r, holed=True):
    a, b, t = q(r, 4, 8), q(r, 4, 8), q(r, .15, .3); c, d = q(r, 1, a / 2), q(r, 1, b / 2); P = r.choice([[(0, 0), (a, 0), (a, b), (0, b)], [(0, 0), (a, 0), (a, b - d), (a - c, b - d), (a - c, b), (0, b)], [(0, 0), (a, 0), (a + c / 2, b / 2), (a, b), (0, b)]]); p = spot(r); g = Polygon(P); O = []
    if holed: x, y = q(r, .4, 1), q(r, .4, 1); w, h = q(r, .6, 1.4), q(r, .6, 1.4); g = g.difference(box(x, y, x + w, y + h)); O = [{'place': [{'p': [x, y, 0.]}], 'items': [ext(rect(w, h, (w / 2, h / 2)), t)], 'cut': [x, x + w, y, y + h]}]
    e = el(r, 'IFCSLAB', 'slab', [p], [ext(poly(P), t)], RING(g), t, matrix(p), O); e['size'] = (a, b, t); return e
def istyle(r): h, b, w, f = q(r, .2, .5, .01), q(r, .15, .3, .01), q(r, .008, .02, .001), q(r, .01, .03, .001); return h, b, w, f
def iring(h, b, w, f): x, y, u, v = b / 2, h / 2, w / 2, h / 2 - f; return [(-x, -y), (x, -y), (x, -v), (u, -v), (u, v), (x, v), (x, y), (-x, y), (-x, v), (-u, v), (-u, -v), (-x, -v)]
def column(r, kind=None):
    H, p = q(r, 2.4, 4), spot(r); kind = kind or r.choice(['I', 'rect', 'L'])
    if kind == 'I': s = istyle(r); prof, ring = {'k': 'I', 's': s, 'at': (0, 0)}, iring(*s)
    elif kind == 'L': d, w, t = q(r, .1, .3, .01), q(r, .08, .2, .01), q(r, .008, .02, .001); prof = {'k': 'L', 's': (d, w, t), 'at': (0, 0)}; ring = [(x - w / 2, y - d / 2) for x, y in [(0, 0), (w, 0), (w, t), (t, t), (t, d), (0, d)]]
    else: x, y = q(r, .2, .6), q(r, .2, .6); prof, ring = rect(x, y), [(-x / 2, -y / 2), (x / 2, -y / 2), (x / 2, y / 2), (-x / 2, y / 2)]
    e = el(r, 'IFCCOLUMN', 'column', [p], [ext(prof, H)], [list(map(list, ring))], H, matrix(p)); e['size'] = (H,); return e
def gable(r):
    """a wall whose top slopes: a block, cut by a half space"""
    L, H, t = q(r, 3, 7), q(r, 2.8, 3.6), q(r, .1, .4); h = q(r, 1.6, H - .6); p = spot(r); g = [[0, 0], [L, 0], [L, h], [0, H]]; n = np.array([H - h, 0, L]) / math.hypot(H - h, L)
    e = el(r, 'IFCWALL', 'gable', [p], [{'k': 'bool', 'op': 'DIFFERENCE', 'clip': True, 'a': ext(rect(L, t, (L / 2, t / 2)), H), 'b': {'k': 'half', 'p': [0, 0, H], 'n': n.tolist(), 'agree': False}}], [g], t, matrix(p) @ UP); e['size'] = (L, H, t, h); return e
def building(r, first):
    """the element that a law is about, and two that only stand by"""
    out = [first, r.choice([lambda: slab(r), lambda: column(r)])(), wall(r)]
    return {'els': out, 'how': {}}
# ---- the text
class Text:
    def __init__(s, how, r=None): s.L, s.how, s.seen, s.n = [], how, {}, how.get('first', 1) - 1; s.k = {'m': 1., 'mm': 1000., 'ft': 1 / .3048}[how.get('unit', 'm')]
    def add(s, t):
        if s.how.get('share') and t in s.seen: return s.seen[t]
        s.n += s.how.get('step', 1); s.L.append((s.n, t)); s.seen[t] = f'#{s.n}'; return f'#{s.n}'
    def num(s, x):
        x = float(x) + 0.; m = s.how.get('digits')
        if m == 'exp': a = f'{x:.12E}'; return a
        t = f'{x:.12f}'.rstrip('0'); return t if t != '-0.' else '0.'
    def len(s, x): return s.num(x * s.k)
    def tup(s, v, f=None): return '(' + ','.join((f or s.num)(x) for x in v) + ')'
    def pt(s, p): return s.add(f'IFCCARTESIANPOINT({s.tup(p, s.len)})')
    def dir(s, d): return s.add(f'IFCDIRECTION({s.tup(d)})')
    def ax3(s, f): f = f or {'p': [0, 0, 0]}; z, x = f.get('z'), f.get('x'); return s.add(f"IFCAXIS2PLACEMENT3D({s.pt(f['p'])},{s.dir(z) if z else '$'},{s.dir(x) if x else '$'})")
    def ax2(s, p): return s.add(f"IFCAXIS2PLACEMENT2D({s.pt(p[:2])},{s.dir(p[2]) if len(p) > 2 else '$'})")
    def curve(s, pts, style=None):
        if style == 'indexed': c = s.add('IFCCARTESIANPOINTLIST2D((' + ','.join(s.tup(p, s.len) for p in pts + pts[:1]) + '))'); return s.add(f'IFCINDEXEDPOLYCURVE({c},$,.F.)')
        if style == 'segments': c = s.add('IFCCARTESIANPOINTLIST2D((' + ','.join(s.tup(p, s.len) for p in pts) + '))'); n = len(pts); return s.add(f"IFCINDEXEDPOLYCURVE({c},({','.join(f'IFCLINEINDEX(({i + 1},{(i + 1) % n + 1}))' for i in range(n))}),.F.)")
        q = [s.pt(p) for p in pts]; last = s.add(f'IFCCARTESIANPOINT({s.tup(pts[0], s.len)})') if style == 'apart' else q[0]; return s.add('IFCPOLYLINE((' + ','.join(q + [last]) + '))')
    def prof(s, f):
        k = f['k']; at = lambda: s.ax2(f['at']); nm = "$"
        if k == 'rect': return s.add(f"IFCRECTANGLEPROFILEDEF(.AREA.,{nm},{at()},{s.len(f['x'])},{s.len(f['y'])})")
        if k == 'I': h, b, w, t = f['s']; return s.add(f'IFCISHAPEPROFILEDEF(.AREA.,{nm},{at()},{s.len(b)},{s.len(h)},{s.len(w)},{s.len(t)},$,$,$)')
        if k == 'L': d, w, t = f['s']; return s.add(f'IFCLSHAPEPROFILEDEF(.AREA.,{nm},{at()},{s.len(d)},{s.len(w)},{s.len(t)},$,$,$)')
        if k == 'circle': return s.add(f"IFCCIRCLEPROFILEDEF(.AREA.,{nm},{at()},{s.len(f['r'])})")
        if k == 'pipe': return s.add(f"IFCCIRCLEHOLLOWPROFILEDEF(.AREA.,{nm},{at()},{s.len(f['r'])},{s.len(f['t'])})")
        if k == 'ring': c = lambda R: s.add(f"IFCCIRCLE({s.ax2((0, 0))},{s.len(R)})"); return s.add(f"IFCARBITRARYPROFILEDEFWITHVOIDS(.AREA.,{nm},{c(f['r'])},({c(f['r'] - f['t'])}))") if f['t'] else s.add(f"IFCARBITRARYCLOSEDPROFILEDEF(.AREA.,{nm},{c(f['r'])})")
        if k == 'moved': x, y = f['x'], f['y']; o = s.add(f"IFCCARTESIANTRANSFORMATIONOPERATOR2D({s.dir(x)},{s.dir(y)},{s.pt(f['o'])},$)"); return s.add(f"IFCDERIVEDPROFILEDEF(.AREA.,{nm},{s.prof(f['of'])},{o},$)")
        st = f.get('style'); o = s.curve(f['pts'], st)
        return s.add(f"IFCARBITRARYPROFILEDEFWITHVOIDS(.AREA.,{nm},{o},({','.join(s.curve(v, st) for v in f['voids'])}))") if f['voids'] else s.add(f'IFCARBITRARYCLOSEDPROFILEDEF(.AREA.,{nm},{o})')
    def solid(s, g):
        k = g['k']
        if k == 'ext': return s.add(f"IFCEXTRUDEDAREASOLID({s.prof(g['prof'])},{s.ax3(g['at'])},{s.dir(g['dir'] or (0, 0, 1))},{s.len(g['depth'])})")
        if k == 'bool': return s.add(f"{'IFCBOOLEANCLIPPINGRESULT' if g.get('clip') else 'IFCBOOLEANRESULT'}(.{g['op']}.,{s.solid(g['a'])},{s.solid(g['b'])})")
        if k == 'half': pl = s.add(f"IFCPLANE({s.ax3({'p': g['p'], 'z': g['n'], **({'x': g['x']} if g.get('x') else {})})})"); return s.add(f"IFCPOLYGONALBOUNDEDHALFSPACE({pl},.{'T' if g['agree'] else 'F'}.,{s.ax3(g['bat'])},{s.curve(g['bound'])})" if g.get('bound') else f"IFCHALFSPACESOLID({pl},.{'T' if g['agree'] else 'F'}.)")
        if k == 'brep':
            q = [s.pt(p) for p in g['P']]; F = []
            for f in g['F']: F.append(s.add('IFCFACE((' + ','.join(s.add(f"IFCFACE{'OUTER' if i == 0 else ''}BOUND({s.add('IFCPOLYLOOP((' + ','.join(q[j] for j in l) + '))')},.T.)") for i, l in enumerate(f)) + '))'))
            return s.add(f"IFCFACETEDBREP({s.add('IFCCLOSEDSHELL((' + ','.join(F) + '))')})")
        c = s.add('IFCCARTESIANPOINTLIST3D((' + ','.join(s.tup(p, s.len) for p in g['P']) + '))'); ix = lambda l: '(' + ','.join(str(g.get('pn', range(len(g['P']))).index(i) + 1 if 'pn' in g else i + 1) for i in l) + ')'; pn = '(' + ','.join(str(i + 1) for i in g['pn']) + ')' if 'pn' in g else '$'
        if k == 'tri': return s.add(f"IFCTRIANGULATEDFACESET({c},$,{'.T.' if g.get('closed', True) else '$'},({','.join(ix(t) for t in g['T'])}),{pn})")
        F = [s.add(f'IFCINDEXEDPOLYGONALFACE({ix(f[0])})' if len(f) == 1 else f"IFCINDEXEDPOLYGONALFACEWITHVOIDS({ix(f[0])},({','.join(ix(l) for l in f[1:])}))") for f in g['F']]; return s.add(f"IFCPOLYGONALFACESET({c},.T.,({','.join(F)}),{pn})")
def text(b, seed=1):
    how = b['how']; s = Text(how); r = random.Random(seed); A = s.add; own = '$'; sch = how.get('schema', 'IFC4'); u = how.get('unit', 'm')
    if u == 'ft': m = A('IFCSIUNIT(*,.LENGTHUNIT.,$,.METRE.)'); dim = A('IFCDIMENSIONALEXPONENTS(1,0,0,0,0,0,0)'); lu = A(f"IFCCONVERSIONBASEDUNIT({dim},.LENGTHUNIT.,'FOOT',{A(f'IFCMEASUREWITHUNIT(IFCRATIOMEASURE(0.3048),{m})')})")
    else: lu = A(f"IFCSIUNIT(*,.LENGTHUNIT.,{'.MILLI.' if u == 'mm' else '$'},.METRE.)")
    un = A(f"IFCUNITASSIGNMENT(({lu},{A('IFCSIUNIT(*,.AREAUNIT.,$,.SQUARE_METRE.)')},{A('IFCSIUNIT(*,.VOLUMEUNIT.,$,.CUBIC_METRE.)')},{A('IFCSIUNIT(*,.PLANEANGLEUNIT.,$,.RADIAN.)')}))")
    cx = A(f"IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,{how.get('precision', '1.E-05')},{s.ax3(how.get('wcs'))},$)"); sub = A(f"IFCGEOMETRICREPRESENTATIONSUBCONTEXT('Body','Model',*,*,*,*,{cx},$,.MODEL_VIEW.,$)")
    G = lambda n: "'" + gid(random.Random(f'{n}')) + "'"; pj = A(f"IFCPROJECT({G('project')},{own},'Building',$,$,$,$,({cx}),{un})")
    place = lambda rel, f: A(f'IFCLOCALPLACEMENT({rel},{s.ax3(f)})'); up = how.get('spatial') or [{'p': [0, 0, 0]}] * 3; S = '$'; P = []
    for f in up: S = place(S, f); P.append(S)
    site = A(f"IFCSITE({G('site')},{own},'Site',$,$,{P[0]},$,$,.ELEMENT.,$,$,$,$,$)"); bd = A(f"IFCBUILDING({G('building')},{own},'House',$,$,{P[1]},$,$,.ELEMENT.,$,$,$)"); st = A(f"IFCBUILDINGSTOREY({G('storey')},{own},'Ground',$,$,{P[2]},$,$,.ELEMENT.,0.)")
    for i, (a, c) in enumerate(((pj, site), (site, bd), (bd, st))): A(f"IFCRELAGGREGATES({G(('rel', i))},{own},$,$,{a},({c}))")
    def shape(items, m=None):
        c = {'ext': 'SweptSolid', 'bool': 'Clipping' if items[0].get('clip') else 'CSG', 'brep': 'Brep', 'tri': 'Tessellation', 'poly': 'Tessellation'}[items[0]['k']]; I = [s.solid(g) for g in items]
        if m: q = A(f"IFCSHAPEREPRESENTATION({sub},'Body','{c}',({','.join(I)}))"); mp = A(f"IFCREPRESENTATIONMAP({s.ax3(m['origin'])},{q})"); x = m['to']; o = A(f"IFCCARTESIANTRANSFORMATIONOPERATOR3D({s.dir(x['x'])},{s.dir(np.cross(x['z'], x['x']))},{s.pt(x['p'])},$,{s.dir(x['z'])})" if x.get('x') else f"IFCCARTESIANTRANSFORMATIONOPERATOR3D($,$,{s.pt(x['p'])},$,$)"); I, c = [A(f'IFCMAPPEDITEM({mp},{o})')], 'MappedRepresentation'
        return A(f"IFCPRODUCTDEFINITIONSHAPE($,$,({A(f'''IFCSHAPEREPRESENTATION({sub},'Body','{c}',({','.join(I)}))''')}))")
    def chained(rel, F):
        for f in F: rel = place(rel, f)
        return rel
    E = []
    for i, e in enumerate(b['els']):
        pl = chained(P[2] if not how.get('loose') else '$', e['place']); w = A(f"{e['cls']}('{e['guid']}',{own},'{e['name']}',$,$,{pl},{shape(e['items'], e.get('map'))},$,$)"); E.append(w)
        for j, o in enumerate(e['openings']): op = A(f"IFCOPENINGELEMENT({G((seed, i, j))},{own},'hole',$,$,{chained('$' if o.get('loose') else pl, o['place'])},{shape(o['items'], o.get('map'))},$,.OPENING.)"); A(f"IFCRELVOIDSELEMENT({G((seed, i, j, 'v'))},{own},$,$,{w},{op})")
    A(f"IFCRELCONTAINEDINSPATIALSTRUCTURE({G('in')},{own},$,$,({','.join(E)}),{st})"); L = s.L
    if how.get('order') == 'back': L = L[::-1]
    elif how.get('order') == 'mixed': L = L[:]; r.shuffle(L)
    D = [f'#{n}={t};' for n, t in L]
    if how.get('notes'): D = [d.replace('=', ' = ', 1).replace('(', '( ', 1).replace(',', ' ,\n  ', 1) + (' /* a note; with #1=IFCWALL( in it */' if i % 3 == 0 else '') for i, d in enumerate(D)]
    return f"ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('ViewDefinition [ReferenceView_V1.2]'),'2;1');\nFILE_NAME('b.ifc','2026-01-01T00:00:00',(''),(''),'','','');\nFILE_SCHEMA(('{sch}'));\nENDSEC;\nDATA;\n" + '\n'.join(D) + '\nENDSEC;\nEND-ISO-10303-21;\n'
