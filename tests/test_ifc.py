"""Fast checks of the IFC part. Those that need engines are skipped when IFC_PYTHON is not set."""
import os, sys, subprocess, pytest
U = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ifc'); IFC = os.environ.get('IFC_PYTHON'); PY = IFC or sys.executable
def run(code): return subprocess.run([PY, '-c', f'import sys; sys.path.insert(0, {U!r})\n' + code], capture_output=True, text=True, cwd=U, timeout=100)
ifc = pytest.mark.skipif(not IFC, reason='IFC_PYTHON is not set')
HOUSE = '''import tempfile, subprocess; from house import *
def bad(L, p, E):
    a = L.ask(p, [e['guid'] for e in E]).get('els', {}); return sum(not a.get(e['guid']) or not a[e['guid']][1] or bool(differ(what(e), measure(*a[e['guid']]), 2e-3)) for e in E)
def write(f, k=None):
    R0.seed(7); E = house(); f(E); p = tempfile.mktemp('.ifc'); open(p, 'w').write(text({'els': E, 'how': {}})); return p, E
'''
@ifc
def test_every_law_has_a_place():
    r = run('import proofs; from laws import LAWS; print(proofs.check(), len(LAWS))'); assert r.stdout.strip() == '([], [], []) 63', r.stderr
@ifc
def test_a_false_law_is_caught():
    """a wall that is 1 % thicker must be seen: the harness is not blind"""
    r = run(HOUSE + '''p, E = write(lambda E: None); L = Live('occ'); print(bad(L, p, E)); E[1]['is']['depth'] *= 1.01; print(bad(L, p, E)); L.close()'''); assert r.stdout.split() == ['0', '1'], r.stderr
@ifc
def test_two_engines_keep_the_plain_laws():
    r = run("import check; from laws import LAWS\nfor e in ('occ', 'webifc'): o = check.run(e, [l for l in LAWS if LAWS[l]['fam'] in ('openings', 'places')], 2); print(sum(len(v['broken']) + len(v['refused']) for v in o.values()))"); assert r.stdout.split() == ['0', '0'], r.stderr
@ifc
def test_the_mended_house_is_read_right():
    r = run(HOUSE + '''L = Live('cgal'); p, E = write(mixed); q = p + '.out.ifc'; subprocess.run(['node', 'mend.mjs', p, q], check=True, stdout=subprocess.DEVNULL); print(bad(L, p, E), bad(L, q, E)); L.close()'''); assert r.stdout.split() == ['4', '0'], r.stderr
