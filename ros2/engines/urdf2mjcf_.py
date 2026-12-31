from common import *; import mujoco as mj, tempfile, shutil, importlib.util, logging; from urdf2mjcf import run; from urdf2mjcf.model import ConversionMetadata
s = importlib.util.spec_from_file_location('mjr', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mujoco_.py')); mjr = importlib.util.module_from_spec(s); s.loader.exec_module(mjr); logging.disable(50)
def read(path, Q, links):
    d = tempfile.mkdtemp(prefix='u2m-')
    # a root link of the name world, as ROS has it, gives an MJCF that MuJoCo refuses ("repeated name"), so it gets another name here
    g = os.path.join(d, 'r.urdf'); open(g, 'w').write(open(path).read().replace('"world"', '"ground"'))
    try:
        f = os.path.join(d, 'r.mjcf'); run(g, f, metadata=ConversionMetadata(floating_base=False)); a = mjr.answer(mj.MjModel.from_xml_path(f), Q, links + ['ground'])
        for x in a['at']:     # it lifts the robot until it stands on the floor, which is by design, so places count from the root
            z = np.linalg.inv(np.array(x['X'].pop('ground'))); x['X'] = {k: (z @ np.array(v)).tolist() for k, v in x['X'].items()}
        return a
    finally: shutil.rmtree(d)
serve(read)
