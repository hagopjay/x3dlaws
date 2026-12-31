"""Laws of behaviour: the laws are whole, the judge is not blind, and the results in the repository are the ones the text speaks of. Needs Node."""
import json, os, subprocess, collections
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'beat')
def node(*a):
    r = subprocess.run(['node', *a], capture_output=True, text=True, cwd=B, timeout=100); assert r.returncode == 0, r.stderr; return r.stdout
def tally(e):
    return collections.Counter(r['state'] for r in json.load(open(f'{B}/out/verdict.json'))[e]['laws'].values())
SYNTH = """import fs from 'fs'; import { LAWS } from './laws.mjs'; const [D, S, W] = process.argv.slice(1), BIT = { r: 1, g: 2, b: 4 };
const mk = (dt, n) => { const tapes = {}, logs = {}; for (const l of LAWS) for (const s of ['a', 'b']) tapes[l.id + s] = Array.from({ length: n + 1 }, (_, i) => { const row = Array(8).fill(null); for (const c in l.want) { const w = l.want[c](.037 + i * dt - +S * dt); if (w !== null) row[BIT[c]] = [(Array.isArray(w) ? (w[0] + w[1]) / 2 : w) + +W, 0, 400]; } return row; }); return { engine: 'made up', tapes, logs }; };
fs.writeFileSync(D + '/slow_xite.json', JSON.stringify(mk(.1, 40))); fs.writeFileSync(D + '/fast_xite.json', JSON.stringify(mk(.025, 160)));"""
def judged(tmp, shift, off):
    node('--input-type=module', '-e', SYNTH, str(tmp), str(shift), str(off)); node('judge.mjs', str(tmp))
    return collections.Counter(r['state'] for r in json.load(open(tmp / 'verdict.json'))['xite']['laws'].values())
def test_every_law_makes_two_scenes(tmp_path):
    node('make.mjs', str(tmp_path)); assert len(json.load(open(f'{B}/out/laws.json'))) == 58
def test_the_curve_itself_passes(tmp_path):
    assert judged(tmp_path, 0, 0) == {'exact': 58}
def test_a_wrong_value_fails(tmp_path):
    c = judged(tmp_path, 0, .3); assert c['exact'] == 0 and c['breaks'] >= 50, c
def test_one_frame_late_is_late(tmp_path):
    c = judged(tmp_path, 1, 0); assert c['a frame late'] >= 40 and c['breaks'] == 0, c
def test_the_repaired_engines_keep_every_recorded_law():
    assert tally('three-kept') == tally('babylon-kept') == {'exact': 54, 'a frame late': 4} and tally('wgpu-kept') == {'exact': 46, 'a frame late': 3, 'not recorded': 9}
def test_the_others():
    assert [tally(e)['breaks'] for e in ('xite', 'x3dom', 'castle', 'three', 'babylon', 'wgpu')] == [2, 5, 8, 8, 9, 3]
