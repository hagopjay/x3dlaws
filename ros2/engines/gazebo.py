"""Gazebo's own step from URDF to SDFormat. Masses, places and axes are read back with the library's resolved poses, and robot.matter does the sums."""
from common import *; import sdformat as sdf, robot as rb, tempfile
def mat(p): Y = np.eye(4); q = p.rot(); Y[:3, 3] = [p.pos().x(), p.pos().y(), p.pos().z()]; w, x, y, z = q.w(), q.x(), q.y(), q.z(); Y[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]; return Y
def read(path, Q, links):
    r = sdf.Root(); r.load(path); m = r.model(); pose = lambda o, to='__model__': mat(o.semantic_pose().resolve(to) if to else o.semantic_pose().resolve())
    B, home, J, info = {}, {}, [], {}
    for i in range(m.link_count()):
        l = m.link_by_index(i); I = l.inertial(); home[l.name()] = pose(l); mm = I.moi(); A = np.array([[mm(a, b) for b in range(3)] for a in range(3)]); c = I.pose(); B[l.name()] = (I.mass_matrix().mass(), [c.pos().x(), c.pos().y(), c.pos().z()], A)
    for i in range(m.joint_count()):
        j = m.joint_by_index(i); t = str(j.type()).split('.')[-1]; ch, pa = j.resolve_child_link(), j.resolve_parent_link(); ch = ch if isinstance(ch, str) else ch[-1]; pa = pa if isinstance(pa, str) else pa[-1]; f = pose(j)
        if t == 'FIXED': J.append((j.name(), None, pa, ch, f, None)); continue
        a = j.axis(0); v = a.resolve_xyz('__model__'); v = np.array([v.x(), v.y(), v.z()]); J.append((j.name(), t, pa, ch, f, v)); info[j.name()] = {'lo': limit(a.lower()), 'hi': limit(a.upper()), 'damping': a.damping(), 'friction': a.friction()}
        if t == 'CONTINUOUS': info[j.name()].update(lo=None, hi=None)
    def fk(q):
        D = {'world': np.eye(4)}; left = list(J)           # the motion of each link away from its home, in the model's frame
        for l in home:
            if l not in [j[3] for j in J]: D[l] = np.eye(4)
        while left:
            n = len(left)
            for j in list(left):
                if j[2] not in D: continue
                name, t, pa, ch, f, v = j; K = np.eye(4)
                if t == 'PRISMATIC': K[:3, 3] = v * q[name]
                elif t: p = f[:3, 3]; K = rb.about(v, q[name]); K[:3, 3] = p - K[:3, :3] @ p
                D[ch] = D[pa] @ K; left.remove(j)
            if len(left) == n: raise ValueError('joints that lead nowhere')
        return {l: D[l] @ home[l] for l in home}
    N = list(info); at = []
    for q in Q: M, G = rb.matter(B, fk, N, {k: q[k] for k in N}); X = fk(q); at.append(say(N, M, G, {l: X[l] for l in links if l in X}))
    return {'joints': info, 'at': at}
serve(read)
