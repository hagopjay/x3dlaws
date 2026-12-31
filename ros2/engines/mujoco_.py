from common import *; import mujoco as mj
def model(path): return mj.MjModel.from_xml_path(path)
def answer(m, Q, links):
    d = mj.MjData(m); N = [mj.mj_id2name(m, mj.mjtObj.mjOBJ_JOINT, i) for i in range(m.njnt)]; J = {}; at = []
    for i, n in enumerate(N): v = m.jnt_dofadr[i]; J[n] = {'lo': float(m.jnt_range[i][0]) if m.jnt_limited[i] else None, 'hi': float(m.jnt_range[i][1]) if m.jnt_limited[i] else None, 'damping': float(np.ravel(m.dof_damping[v])[0]), 'friction': float(m.dof_frictionloss[v])}
    m.opt.gravity[:] = (0, 0, -G9)
    for q in Q:
        mj.mj_resetData(m, d)
        for i, n in enumerate(N): d.qpos[m.jnt_qposadr[i]] = q[n]
        mj.mj_forward(m, d); M = np.zeros((m.nv, m.nv)); mj.mj_fullM(m, d, M) if len(mj.mj_fullM.__doc__.split('dst')) > 1 and 'd:' in mj.mj_fullM.__doc__ else mj.mj_fullM(m, M, d.qM); X = {}
        for l in links:
            b = mj.mj_name2id(m, mj.mjtObj.mjOBJ_BODY, l)
            if b >= 0: Y = np.eye(4); Y[:3, :3] = d.xmat[b].reshape(3, 3); Y[:3, 3] = d.xpos[b]; X[l] = Y
        o = [m.jnt_dofadr[i] for i in range(m.njnt)]; at.append(say(N, (M - np.diag(m.dof_armature))[np.ix_(o, o)], d.qfrc_bias[o], X))
    return {'joints': J, 'at': at}
if __name__ == '__main__': serve(lambda p, Q, L: answer(model(p), Q, L))
