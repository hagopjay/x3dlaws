"""IfcOpenShell with the kernel named on the command line: opencascade, cgal, hybrid-cgal-simple-opencascade"""
from common import *; import ifcopenshell, ifcopenshell.geom as G
s = G.settings(); s.set('use-world-coords', True); s.set('weld-vertices', True); s.set('no-normals', True); s.set('apply-default-materials', False); s.set('mesher-linear-deflection', .0005); s.set('mesher-angular-deflection', .1)
for a in sys.argv[2:]: k, v = a.split('='); s.set(k, {'True': True, 'False': False}.get(v) if v in ('True', 'False') else type(s.get(k))(v))
def read(path, guids):
    f = ifcopenshell.open(path); o = {}
    for g in guids:
        try: x = G.create_shape(s, f.by_guid(g), geometry_library=sys.argv[1]); o[g] = [list(x.geometry.verts), list(x.geometry.faces)]
        except RuntimeError as e: pass
    return o
serve(read)
