"""Ways to write a building that change nothing about it. Each law takes chance and gives two buildings, and how closely they have to agree."""
import random; from world import *
LAWS = {}
def law(name, fam, part, says, **k):
    def d(f): LAWS[name] = dict(f=f, fam=fam, part=part, says=says, **k); return f
    return d
def two(r, e): a = building(r, e); return a, cp(a)
def by(name, fam, part, says, make, change, **k):
    """the usual law: one building, and the same with its first element changed"""
    @law(name, fam, part, says, **k)
    def _(r): a, b = two(r, make(r)); change(r, b['els'][0], b); return a, b
any_ = lambda r: r.choice([wall, slab, column, gable])(r); plain = lambda r: r.choice([lambda: wall(r, 0), lambda: column(r), lambda: slab(r, False)])(); holed = lambda r: wall(r, r.choice([1, 2])); block = lambda r: r.choice([lambda: wall(r, 0), lambda: column(r, 'rect')])()
def region_solid(e): """the element as one drawn region"""; return prism(e['is']['region'], e['is']['depth'], e['is']['M'] is not None and abs((np.linalg.inv(chain(e['place'])) @ e['is']['M'])[2, 1] - 1) < 1e-9)
standing = lambda e: abs((np.linalg.inv(chain(e['place'])) @ e['is']['M'])[2, 1] - 1) < 1e-9
def meshed(e): return mesh_of(e['is']['region'], e['is']['depth'], standing(e))
def fan(P, F):
    """triangles for faces that may have holes: cut into convex strips by shapely"""
    from shapely.ops import triangulate; from shapely import constrained_delaunay_triangles as cdt; T = []
    for f in F:
        if len(f) == 1 and len(f[0]) == 4: a, b, c, d = f[0]; T += [[a, b, c], [a, c, d]]; continue
        Q = np.array(P, float); n = sum(np.cross(Q[f[0][i]] - Q[f[0][0]], Q[f[0][(i + 1) % len(f[0])]] - Q[f[0][0]]) for i in range(len(f[0]))); k = int(np.argmax(abs(n))); u, v = [(1, 2), (2, 0), (0, 1)][k]; at = {(round(P[i][u], 7), round(P[i][v], 7)): i for l in f for i in l}; g = cdt(Polygon([(P[i][u], P[i][v]) for i in f[0]], [[(P[i][u], P[i][v]) for i in l] for l in f[1:]]))
        for t in g.geoms: c = list(t.exterior.coords)[:3]; c = c if t.exterior.is_ccw == (n[k] > 0) else c[::-1]; T.append([at[round(x, 7), round(y, 7)] for x, y in c])
    return T
# ---- openings
by('hole drawn in', 'openings', 'IfcRelVoidsElement', 'An opening may be drawn into the outline of the wall instead of being cut out.', lambda r: r.choice([holed, slab])(r), lambda r, e, b: e.update(items=[region_solid(e)], openings=[]))
def by_diff(r, e, b):
    g = e['items'][0]
    for o in e['openings']: h = cp(o['items'][0]); M = chain(o['place']) @ (matrix(h['at']) if h['at'] else np.eye(4)); h['at'] = frame(M); g = {'k': 'bool', 'op': 'DIFFERENCE', 'a': g, 'b': h}
    e.update(items=[g], openings=[])
by('hole by subtraction', 'openings', 'IfcBooleanResult', 'An opening may be a subtraction inside the shape.', holed, by_diff)
def deeper(r, e, b):
    for o in e['openings']: g = o['items'][0]; x = q(r, .1, 1); g['depth'] += 2 * x; g['at']['p'][1] += x
by('deeper hole', 'openings', 'IfcOpeningElement', 'An opening may reach out of the wall on both sides.', holed, deeper)
def halves(r, e, b, lap=0.):
    o = e['openings'].pop(0); a, c, u, v = o['cut']; t = e['size'][2]; m = q(r, a + (c - a) * .3, a + (c - a) * .7, .01); e['openings'] += [hole(a, m + lap, u, v, t, .1), hole(m - lap, c, u, v, t, .1)]
by('hole in two halves', 'openings', 'IfcRelVoidsElement', 'An opening may be two that touch.', holed, halves)
by('holes that overlap', 'openings', 'IfcRelVoidsElement', 'An opening may be two that overlap.', holed, lambda r, e, b: halves(r, e, b, .05))
by('same hole twice', 'openings', 'IfcRelVoidsElement', 'What is cut out twice is cut out once.', holed, lambda r, e, b: e['openings'].append(cp(e['openings'][0])))
by('hole beside the wall', 'openings', 'IfcRelVoidsElement', 'An opening that does not touch the wall does nothing.', any_, lambda r, e, b: e['openings'].append({'place': [{'p': [-3., 0, -2.]}], 'items': [ext(rect(1, 1), 1)]}))
by('hole that only touches', 'openings', 'IfcRelVoidsElement', 'An opening that only touches the face of the wall does nothing.', lambda r: wall(r), lambda r, e, b: e['openings'].append(hole(.5, 1.3, .5, 1.5, .1) | {'place': [{'p': [.5, -.1, .5]}]}))
def otherway(r, e, b):
    for o in e['openings']: g = o['items'][0]; d = g['depth']; y = g['at']['p'][1]; a, c, u, v = o['cut']; g['at'] = {'p': [0, y - d, 0], 'z': [0, 1, 0], 'x': [1, 0, 0]}; g['prof']['at'] = ((c - a) / 2, -(v - u) / 2)
by('hole from the other side', 'openings', 'IfcExtrudedAreaSolid', 'An opening may be drawn from the other side of the wall.', holed, otherway)
def alongwall(r, e, b):
    for o in e['openings']: a, c, u, v = o['cut']; g = o['items'][0]; d = g['depth']; y = g['at']['p'][1]; o['items'] = [ext(rect(c - a, d, ((c - a) / 2, y - d / 2)), v - u)]
by('hole drawn from above', 'openings', 'IfcExtrudedAreaSolid', 'An opening may be a block that grows upwards.', holed, alongwall)
by('holes in another order', 'openings', 'IfcRelVoidsElement', 'It does not matter which opening is cut first.', lambda r: wall(r, 2), lambda r, e, b: e['openings'].reverse())
def door(r): e = wall(r, 0); L, H, t = e['size']; a = q(r, .3, L / 2); c = a + q(r, .7, 1.1); v = q(r, 1.9, 2.2); g = box(0, 0, L, H).difference(box(a, 0, c, v)); e['is']['region'] = RING(g); e['openings'] = [hole(a, c, 0, v, t, r.choice([0., .1]))]; return e
by('door to the floor', 'openings', 'IfcRelVoidsElement', 'An opening that reaches the lower edge is a notch in the outline.', door, lambda r, e, b: e.update(items=[region_solid(e)], openings=[]))
def loose(r, e, b):
    W = chain(e['place'])
    for o in e['openings']: o['loose'] = True; o['place'] = [frame(W @ chain(o['place']))]
by('hole placed by itself', 'openings', 'IfcLocalPlacement', 'An opening may be placed in the world instead of in its wall.', holed, loose)
# ---- places
def steps(r, e, b): M = chain(e['place']); a = T((q(r, -3, 3), q(r, -3, 3), q(r, 0, 2)), turn(r.choice([.5, 1.2, math.pi / 2]))); e['place'] = [frame(a), frame(np.linalg.inv(a) @ M)]
by('place in two steps', 'places', 'IfcLocalPlacement', 'The way to an element may be walked in two steps.', any_, steps)
def worked(r, e, b):
    M = chain(e['place']); e['place'] = [{'p': [0, 0, 0]}]
    for g in e['items']: g['at'] = frame(M @ (matrix(g['at']) if g['at'] else np.eye(4)))
    for o in e['openings']: o['place'] = [frame(M @ chain(o['place']))]
by('place worked in', 'places', 'IfcExtrudedAreaSolid', 'The place of an element may be the place of its solid.', lambda r: r.choice([lambda: wall(r), lambda: slab(r), lambda: column(r)])(), worked)
def longdir(r, e, b):
    for f in e['place']: k = q(r, 2, 9); f['z'] = [x * k for x in f['z']]; f['x'] = [x * k for x in f['x']]
by('long directions', 'places', 'IfcDirection', 'A direction may have any length.', any_, longdir)
def crooked(r, e, b):
    for f in e['place']: k = q(r, .2, .8); f['x'] = [f['x'][0], f['x'][1], k]
by('crooked x axis', 'places', 'IfcAxis2Placement3D', 'The second axis need not be square to the first. It is made square.', any_, crooked)
def straight(r, make): e = make(r); f = {'p': e['place'][0]['p']}; M = matrix(e['place'][0]); e['is']['M'] = matrix(f) @ np.linalg.inv(M) @ e['is']['M']; e['place'] = [f]; return e
by('axes written out', 'places', 'IfcAxis2Placement3D', 'Axes that are left out are z and x.', lambda r: straight(r, any_), lambda r, e, b: e['place'][0].update(z=[0., 0., 1.], x=[1., 0., 0.]))
@law('storey carries the height', 'places', 'IfcBuildingStorey', 'The height may be in the place of the storey or of the element.')
def _(r):
    a, b = two(r, any_(r)); h = q(r, 2, 12); D = T((0, 0, h))
    for i in range(3):
        for w in (a, b): w['els'][i]['is']['M'] = D @ w['els'][i]['is']['M']
        a['els'][i]['place'][0]['p'][2] += h
    b['how']['spatial'] = [{'p': [0, 0, 0]}, {'p': [0, 0, 0]}, {'p': [0, 0, h]}]; return a, b
@law('far from the origin', 'places', 'IfcSite', 'A building on its map coordinates has the same quantities.', only=('volume', 'area'), tol=2e-3)
def _(r): a, b = two(r, any_(r)); b['how']['spatial'] = [{'p': [q(r, 1e5, 6e5), q(r, 4e6, 6e6), q(r, 0, 500)]}, {'p': [0, 0, 0]}, {'p': [0, 0, 0]}]; return a, b
def mapped(r, e, b): e['map'] = {'origin': None, 'to': {'p': [0., 0., 0.]}}
by('shape used by a map', 'places', 'IfcMappedItem', 'A shape may come from a map that is used in place.', any_, mapped)
def mapstart(r, e, b): M = chain(e['place']); K = T((q(r, -2, 2), q(r, -2, 2), 0.), turn(.6)); e['place'] = [frame(M @ np.linalg.inv(K))]; e['map'] = {'origin': frame(K), 'to': {'p': [0., 0., 0.]}}
# ISO 10303-43 can be read so that the origin is taken off again. All six engines put it on, and so does this law.
by('origin of the map', 'places', 'IfcRepresentationMap', 'A part of the way may be in the origin of the map.', lambda r: r.choice([lambda: gable(r), lambda: plain(r)])(), mapstart)
def mapmove(r, e, b): M = chain(e['place']); K = T((q(r, -2, 2), q(r, -2, 2), 0.), turn(.6)); e['place'] = [frame(M @ np.linalg.inv(K))]; e['map'] = {'origin': None, 'to': frame(K)}
by('map carries the place', 'places', 'IfcCartesianTransformationOperator3D', 'A part of the way may be in the target of the map.', lambda r: r.choice([lambda: gable(r), lambda: plain(r)])(), mapmove)
# ---- profiles
def outline(style=None, change=lambda r, p: p):
    def d(r, e, b): e['items'][0] = ext(poly(change(r, [list(p) for p in ring_of(e)]), style=style), e['items'][0]['depth'], e['items'][0]['at'])
    return d
def ring_of(e): f = e['items'][0]['prof']; return f['pts'] if f['k'] == 'poly' else e['is']['region'][0] if f['k'] != 'rect' else [[f['at'][0] + s * f['x'] / 2, f['at'][1] + t * f['y'] / 2] for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
drawn = lambda r: (lambda e: (e['items'].__setitem__(0, ext(poly(ring_of(e)), e['items'][0]['depth'], e['items'][0]['at'])), e)[1])(plain(r))
by('profile as a line', 'profiles', 'IfcRectangleProfileDef', 'A rectangle, an I or an L may be drawn as a closed line.', plain, outline())
by('line with an index', 'profiles', 'IfcIndexedPolyCurve', 'A closed line may be a list of points.', drawn, outline('indexed'))
by('line in segments', 'profiles', 'IfcLineIndex', 'The segments of a list of points may be named one by one.', drawn, outline('segments'))
by('other first corner', 'profiles', 'IfcPolyline', 'A closed line may start at any corner.', drawn, outline(None, lambda r, p: (lambda k: p[k:] + p[:k])(r.randrange(1, len(p)))))
by('line the other way', 'profiles', 'IfcPolyline', 'A closed line may run the other way round.', drawn, outline(None, lambda r, p: p[::-1]))
def extra(r, p): i = r.randrange(len(p)); a, b = p[i], p[(i + 1) % len(p)]; k = r.uniform(.3, .7); return p[:i + 1] + [[a[0] + k * (b[0] - a[0]), a[1] + k * (b[1] - a[1])]] + p[i + 1:]
by('extra corner', 'profiles', 'IfcPolyline', 'A corner in the middle of a straight edge changes nothing.', drawn, outline(None, extra))
by('last corner is a copy', 'profiles', 'IfcPolyline', 'The last point may be a copy of the first instead of the same point.', drawn, outline('apart'))
def profat(r, e, b): g = e['items'][0]; f = g['prof']; a = r.choice([.4, math.pi / 2]); d = np.array([q(r, -1, 1), q(r, -1, 1)]); R = turn(a)[:2, :2]; c = R @ np.array(f['at'][:2]) + d; f['at'] = (*c.tolist(), [math.cos(a), math.sin(a)]); M = np.eye(4); M[:2, :2] = R; M[:2, 3] = d; g['at'] = frame((matrix(g['at']) if g['at'] else np.eye(4)) @ np.linalg.inv(M))
by('profile moved', 'profiles', 'IfcParameterizedProfileDef', 'A profile may be moved and turned when the solid is moved back.', lambda r: r.choice([lambda: wall(r, 0), lambda: column(r)])(), profat)
def mirrored(r, e, b): g = e['items'][0]; f = g['prof']; p = ring_of(e); g['prof'] = {'k': 'moved', 'of': poly([[-x, y] for x, y in p]), 'x': (-1., 0.), 'y': (0., 1.), 'o': (0., 0.)}
by('mirrored twice', 'profiles', 'IfcDerivedProfileDef', 'The mirror image of a mirrored profile is the profile.', drawn, mirrored)
def pipe(r): e = column(r, 'rect'); R = q(r, .1, .3, .01); th = q(r, .01, .05, .01); n = 512; c = lambda s: [[s * math.cos(2 * math.pi * i / n), s * math.sin(2 * math.pi * i / n)] for i in range(n)]; e['is']['region'] = [c(R), c(R - th)]; e['items'][0]['prof'] = {'k': 'pipe', 'r': R, 't': th, 'at': (0, 0)}; e['name'] = 'pipe'; return e
by('pipe as two circles', 'profiles', 'IfcCircleHollowProfileDef', 'A pipe is a circle with a circle taken out.', pipe, lambda r, e, b: e['items'][0].update(prof={'k': 'ring', 'r': e['items'][0]['prof']['r'], 't': e['items'][0]['prof']['t']}), tol=.03, round=True)
# ---- solids
def down(r, e, b): g = e['items'][0]; d = g['depth']; g['at'] = frame((matrix(g['at']) if g['at'] else np.eye(4)) @ T((0, 0, d))); g['dir'] = [0., 0., -1.]
by('drawn downwards', 'solids', 'IfcExtrudedAreaSolid', 'A solid may grow down from its top.', any_x := (lambda r: r.choice([lambda: wall(r), lambda: column(r), lambda: slab(r)])()), down)
def upside(r, e, b): g = e['items'][0]; d = g['depth']; p = ring_of(e); g['prof'] = poly([[x, -y] for x, y in p]); g['at'] = frame((matrix(g['at']) if g['at'] else np.eye(4)) @ T((0, 0, d), np.diag([1., -1., -1.])))
by('drawn upside down', 'solids', 'IfcAxis2Placement3D', 'A solid may be drawn mirrored on a plane that looks down.', plain, upside)
by('long way up', 'solids', 'IfcExtrudedAreaSolid', 'Only the depth counts, not the length of the direction.', any_x, lambda r, e, b: e['items'][0].update(dir=[0., 0., q(r, 2, 8)]))
def asmesh(kind, closed=True):
    def d(r, e, b):
        P, F = meshed(e); e['openings'] = []; g = {'k': kind, 'P': P, 'F': F}
        if kind == 'tri': g['T'] = fan(P, F); g['closed'] = closed
        e['items'] = [g]
    return d
by('as faces', 'solids', 'IfcFacetedBrep', 'A solid may be written as its faces.', any_, asmesh('brep'))
by('as polygons', 'solids', 'IfcPolygonalFaceSet', 'A solid may be a set of polygons, also with holes.', any_, asmesh('poly'))
by('as triangles', 'solids', 'IfcTriangulatedFaceSet', 'A solid may be a set of triangles.', any_, asmesh('tri'))
def cut_brep(r, e, b): L, H, t = e['size']; P, F = mesh_of([[[0, 0], [L, 0], [L, H], [0, H]]], t, True); e['items'] = [{'k': 'brep', 'P': P, 'F': F}]
by('hole in faces', 'solids', 'IfcFacetedBrep', 'An opening cuts a wall made of faces like one that was drawn up.', holed, cut_brep)
def cut_tri(r, e, b): L, H, t = e['size']; P, F = mesh_of([[[0, 0], [L, 0], [L, H], [0, H]]], t, True); e['items'] = [{'k': 'tri', 'P': P, 'F': F, 'T': fan(P, F)}]
by('hole in triangles', 'solids', 'IfcTriangulatedFaceSet', 'An opening cuts a wall made of triangles in the same way.', holed, cut_tri)
def shuffled(r, e, b):
    P, F = meshed(e); n = len(P); k = list(range(n)); r.shuffle(k); e['openings'] = []; e['items'] = [{'k': 'tri', 'P': [P[i] for i in k], 'T': [[k.index(i) for i in t] for t in fan(P, F)], 'F': F}]; pn = list(range(n)); r.shuffle(pn); e['items'][0]['pn'] = pn
by('index over an index', 'solids', 'IfcTriangulatedFaceSet.PnIndex', 'The corners may be reached through a second list of numbers.', any_, shuffled)
def two_parts(r, e, b): g = e['items'][0]; d = g['depth']; k = q(r, .3, .7) * d; h = cp(g); g['depth'] = k; h['depth'] = d - k; h['at'] = frame((matrix(h['at']) if h['at'] else np.eye(4)) @ T((0, 0, k))); e['items'] = [g, h]
by('in two pieces', 'solids', 'IfcShapeRepresentation', 'A shape may be two solids that touch.', plain, two_parts, only=('volume', 'box', 'centre'))
by('joined pieces', 'solids', 'IfcBooleanResult', 'Two solids that touch may be joined by a union.', plain, lambda r, e, b: (two_parts(r, e, b), e.update(items=[{'k': 'bool', 'op': 'UNION', 'a': e['items'][0], 'b': e['items'][1]}]))[1])
def meet(r, e, b): g = e['items'][0]; d = g['depth']; h = cp(g); g['depth'] = d + .5; h['at'] = frame((matrix(h['at']) if h['at'] else np.eye(4)) @ T((0, 0, -.4))); h['depth'] = d + .4; e['items'] = [{'k': 'bool', 'op': 'INTERSECTION', 'a': g, 'b': h}]
by('common part', 'solids', 'IfcBooleanResult', 'A solid is what two longer ones have in common.', plain, meet)
# ---- cuts by planes
by('sloped top drawn', 'cuts', 'IfcHalfSpaceSolid', 'A wall cut by a sloping plane may be drawn with a sloping top.', gable, lambda r, e, b: e.update(items=[region_solid(e)]))
def flipped(r, e, b): h = e['items'][0]['b']; h['n'] = [-x for x in h['n']]; h['agree'] = not h['agree']
by('plane the other way', 'cuts', 'IfcHalfSpaceSolid', 'A plane may look the other way when the agreement flag is turned too.', gable, flipped)
def slid(r, e, b): h = e['items'][0]['b']; n = np.array(h['n']); L = e['size'][0]; u = np.array([n[2], 0, -n[0]]); h['p'] = (np.array(h['p']) + u * q(r, .3, L)).tolist()
by('plane moved along itself', 'cuts', 'IfcPlane', 'The point that places a plane may be anywhere on it.', gable, slid)
def bounded(r, e, b): h = e['items'][0]['b']; L, H, t, l = e['size']; h['bat'] = {'p': [0, 0, 0], 'z': [0, 0, 1], 'x': [1, 0, 0]}; h['bound'] = [[-1, -1], [L + 1, -1], [L + 1, t + 1], [-1, t + 1]]
by('half space with bounds', 'cuts', 'IfcPolygonalBoundedHalfSpace', 'A half space may be bounded, when the bounds lie outside the wall.', gable, bounded)
def wedge(r, e, b): L, H, t, h = e['size']; k = (H - h) / L; e['items'][0] = {'k': 'bool', 'op': 'DIFFERENCE', 'a': e['items'][0]['a'], 'b': ext(poly([[-1, H + k], [L + 1, h - k], [L + 1, H + 2], [-1, H + 2]]), t + 1, {'p': [0, t + .5, 0], 'z': [0, -1, 0], 'x': [1, 0, 0]})}
by('cut by a block', 'cuts', 'IfcBooleanResult', 'A half space may be a block that is large enough.', gable, wedge)
def kept(r, e, b): h = e['items'][0]['b']; e['items'][0] = {'k': 'bool', 'op': 'INTERSECTION', 'a': e['items'][0]['a'], 'b': {**h, 'agree': not h['agree']}}
by('kept instead of cut', 'cuts', 'IfcBooleanResult', 'To cut with one side of a plane is to keep the other side.', gable, kept)
def spare(r, e, b): L, H, t, h = e['size']; e['items'][0] = {'k': 'bool', 'op': 'DIFFERENCE', 'clip': True, 'a': e['items'][0], 'b': {'k': 'half', 'p': [0, 0, H + q(r, .1, 1)], 'n': [0., 0., 1.], 'agree': False}}
by('plane that misses', 'cuts', 'IfcBooleanClippingResult', 'A plane above the wall cuts nothing.', gable, spare)
# ---- units
def unit(u):
    def f(r): a, b = two(r, any_(r)); b['how']['unit'] = u; return a, b
    return f
law('millimetres', 'units', 'IfcSIUnit', 'Lengths may be in millimetres.')(unit('mm')); law('feet', 'units', 'IfcConversionBasedUnit', 'Lengths may be in feet.')(unit('ft'))
# ---- writing
def written(name, part, says, **how):
    @law(name, 'writing', part, says)
    def _(r): a, b = two(r, any_(r)); b['how'].update(how); return a, b
written('back to front', 'STEP file', 'Lines may stand in any order.', order='back'); written('shuffled lines', 'STEP file', 'Lines may be mixed up.', order='mixed'); written('numbers with gaps', 'STEP file', 'Line numbers may be large and have gaps.', first=70000, step=13)
written('exponents', 'STEP file', 'Numbers may be written with an exponent.', digits='exp'); written('shared lines', 'STEP file', 'Equal lines may be written once and used by all.', share=True); written('notes and blanks', 'STEP file', 'Notes, blanks and line breaks may stand between the parts.', notes=True)
written('IFC 4.3', 'FILE_SCHEMA', 'What is used here means the same in IFC 4.3.', schema='IFC4X3_ADD2'); written('other precision', 'IfcGeometricRepresentationContext', 'A finer precision does not change a clean shape.', precision='1.E-08')
@law('other class', 'writing', 'IfcBuildingElementProxy', 'What an element is called does not change its shape.')
def _(r):
    a, b = two(r, any_(r))
    for e in b['els']: e['cls'] = 'IFCBUILDINGELEMENTPROXY' if e['cls'] != 'IFCSLAB' else 'IFCPLATE'
    return a, b
