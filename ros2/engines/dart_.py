from common import *; import dartpy as dart
def read(path, Q, links):
    L = dart.utils.DartLoader(); s = L.parseSkeleton(path)
    if s is None: raise ValueError('DART refused the file')
    s.setGravity([0, 0, -G9]) ; D = [s.getDof(i) for i in range(s.getNumDofs())]; N = [d.getName() for d in D]; J = {}; at = []; js = [s.getJoint(i) for i in range(s.getNumJoints())]
    for d in D: lo, hi = d.getPositionLowerLimit(), d.getPositionUpperLimit(); J[d.getName()] = {'lo': limit(lo), 'hi': limit(hi), 'damping': d.getDampingCoefficient(), 'friction': d.getCoulombFriction()}
    for q in Q:
        s.setPositions(np.array([q[n] for n in N])); at.append(say(N, s.getMassMatrix(), s.getGravityForces(), {l: s.getBodyNode(l).getWorldTransform().matrix() for l in links}))
    return {'joints': J, 'at': at}
serve(read)
