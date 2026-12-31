from common import *; import pybullet as p
C = p.connect(p.DIRECT)
def read(path, Q, links):
    p.resetSimulation(); p.setPhysicsEngineParameter(enableFileCaching=0); p.setGravity(0, 0, -G9); b = p.loadURDF(path, useFixedBase=True, flags=p.URDF_USE_INERTIA_FROM_FILE); I = [p.getJointInfo(b, i) for i in range(p.getNumJoints(b))]; mv = [i for i in I if i[2] != p.JOINT_FIXED]; N = [i[1].decode() for i in mv]; J = {}; at = []
    for i in mv: free = i[8] > i[9] or (i[8] == 0 and i[9] == -1); J[i[1].decode()] = {'lo': None if free else i[8], 'hi': None if free else i[9], 'damping': i[6], 'friction': i[7]}
    id_ = {i[12].decode(): i[0] for i in I}; o = sorted(range(len(mv)), key=lambda k: mv[k][3])
    for q in Q:
        for i, n in zip(mv, N): p.resetJointState(b, i[0], q[n])
        v = [q[N[k]] for k in o]; z = [0.] * len(v); M = np.array(p.calculateMassMatrix(b, v)) if v else np.zeros((0, 0)); G = p.calculateInverseDynamics(b, v, z, z) if v else []; X = {}
        for l in links:
            s = p.getLinkState(b, id_[l], computeForwardKinematics=1); Y = np.eye(4); Y[:3, :3] = np.array(p.getMatrixFromQuaternion(s[5])).reshape(3, 3); Y[:3, 3] = s[4]; X[l] = Y
        at.append(say([N[k] for k in o], M, G, X))
    return {'joints': J, 'at': at}
serve(read)
