import os, sys, xml.etree.ElementTree as ET
import numpy as np, pytest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'x3dlaws'))
from laws import LAWS, make; from proofs import P; from tree import doc; from judge import differ; import reference
def some(law, n=4):
    out = []
    for seed in range(200):
        p = make(law, seed)
        if p and doc(p[0]) != doc(p[1]): out.append(p)
        if len(out) == n: break
    return out
@pytest.mark.parametrize('law', LAWS)
def test_every_law_makes_two_different_files_that_parse(law):
    pairs = some(law); assert len(pairs) == 4
    for a, b in pairs: assert ET.fromstring(doc(a)).tag == ET.fromstring(doc(b)).tag == 'X3D'
def test_same_seed_same_pair(): assert [doc(x) for x in some('center')[0]] == [doc(x) for x in some('center')[0]]
def test_every_law_says_where_it_stands():
    names = set(__import__('re').findall(r'^theorem (\w+)', ''.join(open(os.path.join(HERE, '..', 'lean', 'Laws', f)).read() for f in os.listdir(os.path.join(HERE, '..', 'lean', 'Laws'))), 8))
    assert set(P) == set(LAWS); assert {v for v in P.values() if len(v) > 1} <= names
def test_no_proof_is_left_open():
    for f in os.listdir(os.path.join(HERE, '..', 'lean', 'Laws')): assert 'sorry' not in open(os.path.join(HERE, '..', 'lean', 'Laws', f)).read()
def test_a_moved_square_is_seen_and_a_moved_edge_is_not():
    a = np.zeros((240, 240, 3), np.int16); a[50:90, 50:90] = 255; b = np.roll(a, 1, 1); c = np.roll(a, 6, 1)
    assert differ(a, a) == 0 and differ(a, b) == 0 and differ(a, c) > 200
@pytest.mark.skipif(not os.path.exists(reference.BIN), reason='run `lake build` in lean/ first')
@pytest.mark.parametrize('law', [l for l in LAWS if LAWS[l]['fam'] in ('place', 'build', 'mesh') and LAWS[l]['kind'] == 'plain'])
def test_the_exact_pictures_of_both_files_agree(law):
    seen = 0
    for a, b in some(law):
        try: A, B = reference.picture(a), reference.picture(b)
        except KeyError: continue   # a node that the exact picture does not know
        assert differ(A.astype(np.int16), B.astype(np.int16)) < 12; seen += 1
    if not seen: pytest.skip('no exact picture for these nodes')
