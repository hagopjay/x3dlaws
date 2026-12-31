from common import *; from pydrake.all import MultibodyPlant, Parser
def read(path, Q, links):
    pl = MultibodyPlant(0.); Parser(pl).AddModels(path); pl.mutable_gravity_field().set_gravity_vector([0, 0, -G9]); pl.Finalize(); c = pl.CreateDefaultContext(); js = [pl.get_joint(i) for i in pl.GetJointIndices()]; js = [j for j in js if j.num_velocities() == 1]; N = [j.name() for j in js]; J = {}; at = []
    if pl.num_velocities() != len(js): raise ValueError(f'{pl.num_velocities()} degrees of freedom for {len(js)} joints')
    for j in js:
        try: dm = float(j.default_damping())
        except Exception: dm = None
        J[j.name()] = {'lo': limit(j.position_lower_limits()[0]), 'hi': limit(j.position_upper_limits()[0]), 'damping': dm, 'friction': None}
    o = [j.velocity_start() for j in js]
    for q in Q:
        for j in js: pl.SetPositions(c, j.model_instance(), pl.GetPositions(c, j.model_instance())); v = pl.GetPositions(c).copy(); v[j.position_start()] = q[j.name()]; pl.SetPositions(c, v)
        M = pl.CalcMassMatrix(c); G = -pl.CalcGravityGeneralizedForces(c); at.append(say(N, M[np.ix_(o, o)], G[o], {l: pl.EvalBodyPoseInWorld(c, pl.GetBodyByName(l)).GetAsMatrix4() for l in links}))
    return {'joints': J, 'at': at}
serve(read)
