"""Fast checks of the robot part. Those that need simulators are skipped when SIM_PYTHON is not set."""
import os, sys, json, subprocess, pytest
U = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ros2'); SIM = os.environ.get('SIM_PYTHON'); PY = SIM or sys.executable
def run(code): return subprocess.run([PY, '-c', f'import sys; sys.path.insert(0, {U!r})\n' + code], capture_output=True, text=True, cwd=U, timeout=100)
sim = pytest.mark.skipif(not SIM, reason='SIM_PYTHON is not set')
def test_every_law_has_a_place():
    r = run('import proofs; from laws import LAWS; print(proofs.check(), len(LAWS))'); assert r.stdout.strip() == '([], [], []) 29', r.stderr
def test_mended_file_says_the_mass():
    r = run('from bare import bare; t, n = bare(\'<robot name="r"><link name="a"/><!-- kept --><link name="b"><inertial><mass value="2"/></inertial></link></robot>\'); print(n, t.count("<inertial>"), "kept" in t)'); assert r.stdout.split() == ['1', '2', 'True'], r.stderr
@sim
def test_a_false_law_is_caught():
    """a heavier link must be seen: the harness is not blind"""
    r = run('''import arm, tempfile; from robot import *; from engines import *; from check import truth
b = cp(arm.A); b['links']['fore']['inertial']['m'] *= 1.001; f = tempfile.mktemp('.urdf'); open(f, 'w').write(text(b)); L = Live('pinocchio'); Q = [arm.START]; a = L.ask({'path': f, 'q': Q, 'links': arm.LINKS}); L.close(); print(bool(truth(arm.A, a, Q)), bool(truth(b, a, Q)))'''); assert r.stdout.split() == ['True', 'False'], r.stderr
@sim
def test_pinocchio_and_mujoco_keep_all_laws():
    r = run("import check; from laws import LAWS\nfor e in ('pinocchio', 'mujoco'): o = check.run(e, list(LAWS), 3); print(sum(len(v['broken']) + len(v['refused']) + len(v['wrong']) for v in o.values()))"); assert r.stdout.split() == ['0', '0'], r.stderr
@sim
def test_a_bare_frame_weighs_a_kilogram_in_bullet_and_the_mended_file_does_not():
    r = run('''import arm, tempfile; from robot import *; from engines import *; from check import truth; from bare import bare
w = arm.frames(arm.A); L = Live('bullet'); Q = [arm.START]
for t in (text(w), bare(text(w))[0]):
    f = tempfile.mktemp('.urdf'); open(f, 'w').write(t); print(bool(truth(w, L.ask({'path': f, 'q': Q, 'links': arm.LINKS}), Q)))
L.close()'''); assert r.stdout.split() == ['True', 'False'], r.stderr
