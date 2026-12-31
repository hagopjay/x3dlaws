"""Each guest's own library opens the files that came back, and says where the parts are. The scene must have put them there."""
import json, os, subprocess, sys, numpy as np
from pathlib import Path
here = Path(__file__).parent; D = Path(sys.argv[1]); scene = sys.argv[2]
S = json.loads(subprocess.run(['node', here / 'guests.mjs', scene], capture_output=True, text=True, check=True).stdout); out = {}
def far(a, b): a, b = np.array(a), np.array(b); return float(np.abs(a - b).max() / max(1e-9, np.linalg.norm(b[3:] - b[:3])))
try:
    from pxr import Usd, UsdGeom, Gf
    w = 0; n = 0
    def box(stage):
        lo, hi, t = np.full(3, 1e99), np.full(3, -1e99), 0
        for p in Usd.PrimRange(stage.GetPseudoRoot(), Usd.TraverseInstanceProxies()):
            if p.IsA(UsdGeom.Mesh) and UsdGeom.Imageable(p).ComputeVisibility() != 'invisible':
                m = UsdGeom.Mesh(p); q = np.array(m.GetPointsAttr().Get(), float); i = np.unique(np.array(m.GetFaceVertexIndicesAttr().Get())); c = np.array(m.GetFaceVertexCountsAttr().Get()); M = np.array(UsdGeom.Xformable(p).ComputeLocalToWorldTransform(0)); q = q[i] @ M[:3, :3] + M[3, :3]; lo, hi, t = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0)), t + int((c - 2).sum())
        return [*lo, *hi], t
    st = Usd.Stage.Open(str(D / 'usd/assets/vehicles/vehicleVariants.usda')); vs = st.GetDefaultPrim().GetVariantSet('wheels')
    for v in vs.GetVariantNames():
        st.SetEditTarget(st.GetSessionLayer()); vs.SetVariantSelection(v); b, t = box(st); w = max(w, far(S['usd'][v][:6], b)); n += 1; assert t == S['usd'][v][6], (v, t, S['usd'][v][6])
    b, t = box(Usd.Stage.Open(str(D / 'usd/assets/vehicles/truckFlat/asset/truckFlatFullAsset.usda'))); w = max(w, far(S['usd']['truckFlatFullAsset.usda'][:6], b))
    out['usd'] = {'library': 'OpenUSD ' + '.'.join(map(str, Usd.GetVersion()[1:])), 'compared': n + 1, 'of': 'cars', 'worst': w}
except ImportError: pass
try:
    import ifcopenshell, ifcopenshell.geom
    w = 0; n = 0; no = []
    for b in ('Architecture', 'Structural', 'Landscaping'):
        f = ifcopenshell.open(str(D / f'ifc/Building-{b}.ifc')); s = ifcopenshell.geom.settings(); s.set('use-world-coords', True); s.set('disable-opening-subtractions', True); s.set('apply-default-materials', False)
        for e in f.by_type('IfcProduct'):
            k = f'{b}/{e.GlobalId}'
            if k not in S['ifc'] or not e.Representation: continue
            try: g = ifcopenshell.geom.create_shape(s, e).geometry
            except RuntimeError: no.append(k); continue
            v = np.array(g.verts).reshape(-1, 3) * 1000
            if not len(v): no.append(k); continue
            d = far(S['ifc'][k][:6], [*v.min(0), *v.max(0)]); n += 1
            if d > 1e-4: print('ifc', k, e.is_a(), d)
            w = max(w, d)
    out['ifc'] = {'library': 'IfcOpenShell ' + ifcopenshell.version, 'compared': n, 'of': 'elements', 'worst': w, 'none': len(no)}
except ImportError: pass
try:
    import yourdfpy
    r = yourdfpy.URDF.load(str(D / 'ros/xarm_description/urdf/xarm7.urdf'), load_meshes=False, build_scene_graph=True); w = 0
    for l, m in S['urdf'].items(): w = max(w, float(np.abs(np.array(m).reshape(4, 4).T - r.get_transform(l, r.base_link)).max()))
    out['ros'] = {'library': 'yourdfpy', 'compared': len(S['urdf']), 'of': 'links', 'worst': w}
except ImportError: pass
try:
    import trimesh
    t = trimesh.load(D / 'gltf/lantern.glb'); out['gltf'] = {'library': 'trimesh ' + trimesh.__version__, 'compared': 1, 'of': 'model', 'worst': far(S['gltf']['lantern'][:6], t.bounds.reshape(-1)), 'triangles': [sum(len(g.faces) for g in t.geometry.values()), S['gltf']['lantern'][6]]}
except ImportError: pass
print(json.dumps(out))
