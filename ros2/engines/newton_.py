"""Newton, from URDF or, with --usd, from the USD file that urdf-usd-converter makes. Newton gives places and the mass matrix; the weight torque is the sum of m g dz/dq."""
from common import *; import warp as wp; wp.config.quiet = True; import newton, tempfile, contextlib, robot as rb, shutil
USD = '--usd' in sys.argv; MJC = '--mjcf' in sys.argv; LU = '--lightusd' in sys.argv; wp.init()
if USD: import urdf_usd_converter
if MJC: import mujoco, mujoco_usd_converter
def own_names(lab, q):
    """USD allows fewer letters in names, so the converters rewrite some (joint_0.0). Those are matched to the names of the file."""
    import re; plain = lambda s: re.sub('[^A-Za-z0-9]', '', s); out = []
    for l in lab:
        c = [n for n in q if n not in lab and plain(l.removeprefix('tn__')).startswith(plain(n))]; c.sort(key=lambda n: len(plain(n))); out.append(l if l in q or not c else c[-1])
    return out
def read(path, Q, links):
    b = newton.ModelBuilder()
    if USD:
        d = tempfile.mkdtemp(prefix='conv-'); a = urdf_usd_converter.Converter(layer_structure=False, scene=False).convert(path, d); f = a.path if hasattr(a, 'path') else str(a); b.add_usd(f)
        shutil.rmtree(d)
    elif MJC:          # URDF to MJCF with MuJoCo, MJCF to USD with mujoco-usd-converter
        d = tempfile.mkdtemp(prefix='conv-'); s = mujoco.MjSpec.from_file(path); s.compiler.fusestatic = False; s.compile(); x = os.path.join(d, 'r.xml'); open(x, 'w').write(s.to_xml()); a = mujoco_usd_converter.Converter(layer_structure=False, scene=False).convert(x, os.path.join(d, 'o')); b.add_usd(a.path if hasattr(a, 'path') else str(a)); shutil.rmtree(d)
    elif LU:
        import subprocess; d = tempfile.mkdtemp(prefix='conv-'); f = os.path.join(d, 'r.usda'); o = subprocess.run([os.environ['URDF_TO_USD'], path, '--input-format', 'urdf', '--format', 'usda', '-o', f], capture_output=True, text=True)
        if not os.path.exists(f): raise ValueError((o.stderr or o.stdout)[-200:])
        b.add_usd(f); shutil.rmtree(d)
    else: b.add_urdf(path, floating=False)
    with wp.ScopedDevice('cpu'): m = b.finalize(device='cpu')
    lab = [str(x).split('/')[-1] for x in m.joint_label]; ty = m.joint_type.numpy(); qs, ds = m.joint_q_start.numpy(), m.joint_qd_start.numpy(); lab = own_names(lab, Q[0]); mv = [i for i in range(m.joint_count) if ds[i + 1] - ds[i] == 1]; N = [lab[i] for i in mv]; nd = m.joint_dof_count
    if nd != len(mv): raise ValueError(f'{nd} degrees of freedom for {len(mv)} joints')
    lo, hi = m.joint_limit_lower.numpy(), m.joint_limit_upper.numpy(); fr = m.joint_friction.numpy() if hasattr(m, 'joint_friction') else None; bl = [str(x).split('/')[-1] for x in m.body_label]; J = {n: {'lo': limit(lo[ds[i]]), 'hi': limit(hi[ds[i]])} for i, n in zip(mv, N)}
    for i, n in zip(mv, N):
        if fr is not None: J[n]['friction'] = float(fr[ds[i]])
        if hasattr(m, 'joint_damping'): J[n]['damping'] = float(m.joint_damping.numpy()[ds[i]])
    mass, com, inr = m.body_mass.numpy(), m.body_com.numpy(), m.body_inertia.numpy(); st = m.state(); B = {i: (float(mass[i]), com[i].astype(float).tolist(), inr[i].astype(float).tolist()) for i in range(m.body_count)}
    # the bodies are placed in double numbers from the joint frames, since steps of 1e-5 are too small for single ones
    par, ch, Xp, Xc, ax = m.joint_parent.numpy(), m.joint_child.numpy(), m.joint_X_p.numpy().astype(float), m.joint_X_c.numpy().astype(float), m.joint_axis.numpy().astype(float)
    def tf(v): x, y, z, w = v[3:7] / np.linalg.norm(v[3:7]); Y = np.eye(4); Y[:3, 3] = v[:3]; Y[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]; return Y
    sl = int(newton.JointType.PRISMATIC)
    def fk(q):
        X = {-1: np.eye(4)}
        for i in range(m.joint_count):
            K = np.eye(4)
            if i in mv: a = ax[ds[i]]; v = q[lab[i]]; K = rb.T(a * v) if ty[i] == sl else rb.about(a, v)
            X[int(ch[i])] = X[int(par[i])] @ tf(Xp[i]) @ K @ rb.inv(tf(Xc[i]))
        return X
    at = []
    for q in Q:
        jq = m.joint_q.numpy().copy()
        for i, n in zip(mv, N): jq[qs[i]] = q[n]
        a = wp.array(jq, dtype=float, device='cpu'); newton.eval_fk(m, a, m.joint_qd, st); X = fk({k: q[k] for k in N}); W = st.body_q.numpy()
        for i in range(m.body_count): assert np.allclose(tf(W[i].astype(float)), X[i], atol=2e-4), 'places of Newton and of this reader differ'
        M, G = rb.matter(B, fk, N, {k: q[k] for k in N}); at.append(say(N, M, G, {l: X[bl.index(l)] for l in links if l in bl}))
    return {'joints': J, 'at': at}
serve(read)
