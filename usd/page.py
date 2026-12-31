"""python page.py DESK OUT: gathers what the page shows: the desk, the answers, the laws with their proofs, the runs."""
import sys, os, json
import desk, laws, proofs
D, out = sys.argv[1:3]; J = json.load(open(os.path.join(D, 'desk.json'))); H = os.path.dirname(os.path.abspath(__file__))
near = lambda a, b: a and abs(a[0][0] - b) < .02
def code(c, a):
    """lamp: s the shot's red, a the asset's green. clock: when its hand starts."""
    if isinstance(a, str): return None
    return [('s' if near(a['shade'], .62) else 'a' if near(a['shade'], .05) else '?'), ('b' if near(a['stem'], .83) else 'e' if near(a['stem'], .93) else '?'), a['hand']]
texts = []; idx = {}
def tid(t):
    if t not in idx: idx[t] = len(texts); texts.append(t)
    return idx[t]
F = [{f: tid(t) for f, t in desk.files(c).items()} for c in J['cases']]
runs = {e: json.load(open(os.path.join(H, 'run', e + '.json'))) for e in ('pixar', 'rust', 'rustfix', 'lightusd')}
L = [dict(name=n, fam=l['fam'], clause=l['clause'], says=l['says'], proof=proofs.P[n], got={e: [runs[e][n]['tried'], len(runs[e][n]['broken']), len(runs[e][n]['refused'])] for e in runs}) for n, l in laws.LAWS.items()]
json.dump(dict(ways=desk.WAYS, content=desk.CONTENT, cases=J['cases'], says={e: [code(c, a) for c, a in zip(J['cases'], J['says'][e])] for e in J['says']}, files=F, texts=texts, laws=L), open(out, 'w'), separators=(',', ':'))
print(len(texts), 'texts', os.path.getsize(out), 'bytes', sum(l['got']['pixar'][0] for l in L), 'pairs')
