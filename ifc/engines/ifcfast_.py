from common import *; import ifcfast, numpy as np
def read(path, guids):
    M = ifcfast.open(path); Z = M.meshes(cut_openings=True); s = np.array(Z.global_shift, float); return {m.guid: [(m.vertices.astype(float) + s).ravel().tolist(), m.faces.ravel().tolist()] for m in Z if m.guid in guids}
serve(read)
