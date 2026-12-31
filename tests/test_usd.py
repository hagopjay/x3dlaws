"""Fast checks of the USD part. Those that need Pixar's library are skipped when PXR_PYTHON is not set."""
import os, sys, json, subprocess, pytest
U = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'usd'); PX = os.environ.get('PXR_PYTHON')
def run(code, py=sys.executable): return subprocess.run([py, '-c', f'import sys; sys.path.insert(0, {U!r})\n' + code], capture_output=True, text=True, cwd=U, timeout=100)
def test_every_law_has_a_place():
    r = run('import proofs; print(proofs.check())'); assert r.stdout.strip() == '([], [], [])', r.stderr
def test_pairs_can_be_made_again():
    r = run('import check\nfrom laws import *\na = [json.dumps(p, sort_keys=True) for *_, p in check.pairs(list(LAWS), 2)]; b = [json.dumps(p, sort_keys=True) for *_, p in check.pairs(list(LAWS), 2)]; print(a == b, len(a))'); assert r.stdout.startswith('True') and int(r.stdout.split()[1]) > 90, r.stderr
def test_a_law_changes_the_files():
    r = run('import check\nfrom laws import *\nprint(all(p[0] != p[1] for *_, p in check.pairs(list(LAWS), 2)))'); assert r.stdout.strip() == 'True', r.stderr
def test_desk_has_48_writings():
    r = run('import desk; c = list(desk.cases()); print(len(c), len({json.dumps(desk.files(x)) for x in c}))'.replace('import desk;', 'import desk, json;')); assert r.stdout.split() == ['192', '192'], r.stderr
@pytest.mark.skipif(not PX, reason='PXR_PYTHON is not set')
def test_a_false_law_is_caught():
    """a rewrite that is wrong must be seen: the harness is not blind"""
    r = run('''import check, copy; from laws import *; from engines import *; import tempfile
a, n, far = clean_with('references', random.Random(3)); far['attrs']['a'] = {'type': 'double', 'value': 1.}; n['attrs'].pop('a', None); n['arcs']['references'] = {'prepend': [['part.usda', '/Part', 0, 1]]}; a['files']['part.usda'] = layer([far]); b = cp(a); find(b['files']['part.usda'], 'Part')['attrs']['a']['value'] = 2.
d = tempfile.mkdtemp(); A, B = ask('pixar', [save(a, d + '/a'), save(b, d + '/b')]); print(len(check.verdict(A, B, {})) > 0, check.verdict(A, A, {}))''', PX); assert r.stdout.strip() == 'True []', r.stderr
@pytest.mark.skipif(not PX, reason='PXR_PYTHON is not set')
def test_pixar_keeps_a_few_laws():
    r = run("import check; o = check.run('pixar', ['split layer', 'strength order', 'sample on the line', 'arcs in two steps'], 5); print([k for k, v in o.items() if v['broken']])", PX); assert r.stdout.strip() == '[]', r.stderr
