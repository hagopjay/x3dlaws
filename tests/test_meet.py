"""The meeting place: files go into X3D and come back. Needs Node."""
import os, subprocess
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'meet')
def node(*a):
    r = subprocess.run(['node', *a], capture_output=True, text=True, cwd=M, timeout=100); assert r.returncode == 0, r.stderr; return r.stdout
def test_all_files_come_back():
    assert node('build.mjs').startswith('68 of 68 files back')
def test_every_edit_reaches_its_place():
    assert '677 edits, 677 right' in node('edits.mjs')
def test_edits_survive_a_second_reading():
    assert node('reread.mjs').startswith('143 of 143')
def test_a_changed_number_is_not_hidden():
    """the check is not blind: a scene with one changed field must not give the same file"""
    out = node('--input-type=module', '-e', "import fs from 'fs'; import { parse, giveBack } from './scene.mjs'; const t = fs.readFileSync('out/meeting-place.x3d', 'utf8'), f = 'gltf/lantern.glb', a = Buffer.from(giveBack(parse(t)).get(f)), P = parse(t); P.set('LanternPole_Lantern_2', 'translation', '0 1 2'); const b = Buffer.from(giveBack(P).get(f)); console.log(a.equals(b), b.length % 4, b.readUInt32LE(8) === b.length)")
    assert out.split() == ['false', '0', 'true']
