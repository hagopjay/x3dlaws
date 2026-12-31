"""The readers of a robot. Every one is a program that answers questions, see engines/common.py."""
import subprocess, json, os, select
H = os.path.dirname(os.path.abspath(__file__)); PY = os.environ.get('SIM_PYTHON', 'python3'); RP = os.environ.get('ROS_PYTHON', 'python3'); e = lambda f: os.path.join(H, 'engines', f)
ENGINES = {'kdl': [PY, e('kdl_.py')], 'gazebo': [RP, e('gazebo.py')], 'mujoco': [PY, e('mujoco_.py')], 'drake': [PY, e('drake_.py')], 'pinocchio': [PY, e('pinocchio_.py')], 'bullet': [PY, e('bullet.py')], 'newton': [PY, e('newton_.py')], 'usd': [PY, e('newton_.py'), '--usd'], 'mjcfusd': [PY, e('newton_.py'), '--mjcf'], 'lightusd': [PY, e('newton_.py'), '--lightusd'], 'dart': [PY, e('dart_.py')], 'urdf2mjcf': [PY, e('urdf2mjcf_.py')]}
class Live:
    def __init__(s, name): s.cmd = ENGINES[name]; s.p = None
    def ask(s, q, wait=60):
        if s.p is None or s.p.poll() is not None: s.p = subprocess.Popen(s.cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open(os.environ.get('ENGINE_LOG', os.devnull), 'a'), text=True, env={**os.environ, 'OMP_NUM_THREADS': '1'})
        try: s.p.stdin.write(json.dumps(q) + '\n'); s.p.stdin.flush()
        except BrokenPipeError: s.p = None; return {'fail': 'crash'}
        if not select.select([s.p.stdout], [], [], wait)[0]: s.close(); return {'fail': 'no answer'}
        l = s.p.stdout.readline()
        if not l: s.p = None; return {'fail': 'crash'}
        return json.loads(l)
    def close(s):
        if s.p: s.p.kill(); s.p.wait(); s.p = None
