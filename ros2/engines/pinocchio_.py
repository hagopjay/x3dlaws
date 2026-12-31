from common import *; import pinocchio as pin, math
def read(path, Q, links):
    m = pin.buildModelFromUrdf(path); d = m.createData(); N = [n for n in m.names if n != 'universe']; J = {}
    for n in N:
        j = m.joints[m.getJointId(n)]; free = j.nq == 2
        J[n] = {'lo': None if free else limit(m.lowerPositionLimit[j.idx_q]), 'hi': None if free else limit(m.upperPositionLimit[j.idx_q]), 'damping': float(m.damping[j.idx_v]) if hasattr(m, 'damping') else None, 'friction': None}
    if hasattr(m, 'damping') is False: [x.pop('damping') for x in J.values()]
    at = []; N = sorted(N, key=lambda n: m.joints[m.getJointId(n)].idx_v)
    for q in Q:
        v = pin.neutral(m)
        for n in N:
            j = m.joints[m.getJointId(n)]
            if j.nq == 2: v[j.idx_q], v[j.idx_q + 1] = math.cos(q[n]), math.sin(q[n])
            else: v[j.idx_q] = q[n]
        M = np.triu(pin.crba(m, d, v).copy()); M = M + np.triu(M, 1).T; G = pin.computeGeneralizedGravity(m, d, v).copy(); pin.framesForwardKinematics(m, d, v); at.append(say(N, M, G, {l: d.oMf[m.getFrameId(l, pin.FrameType.BODY)].homogeneous for l in links}))
    return {'joints': J, 'at': at}
serve(read)
