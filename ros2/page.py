"""python page.py OUT   gathers what the runs found into the data of the page"""
import json, sys, os; from laws import LAWS; from proofs import P; from engines import ENGINES
load = lambda f: json.load(open(f'run/{f}.json')); short = lambda s: str(s)[-140:]
E = list(ENGINES); laws = []
for k, v in LAWS.items(): laws.append([k, v['says'], v['fam'], P[k], [[len(r['broken']), len(r['refused']), r['tried']] for r in (load(e)[k] for e in E)]])
R = load('real'); rep = load('real-repaired'); robots = []
def cell(v):
    if v[0] != 'differs': return [{'same': 0, 'refused': 2}[v[0]]]
    w = v[1]; num = isinstance(w, list) and len(w) > 2 and all(isinstance(x, (int, float)) for x in w[1:3]); return [1, w[0], float('%.4g' % w[1]), float('%.4g' % w[2])] if num else [1, str(w[0] if isinstance(w, list) else w)[:60]]
for n, i in sorted(R['robots'].items(), key=lambda x: (x[1][4] > 0, x[1][3] == 0, x[0].lower())): robots.append([n, i, [cell(R['says'][e][n]) for e in E]])
json.dump({'engines': E, 'laws': laws, 'robots': robots, 'repaired': {e: [sum(v[0] == s for v in r.values()) for s in ('same', 'differs', 'refused')] for e, r in rep.items()}, 'pairs': sum(r['tried'] for e in E for r in load(e).values())}, open(sys.argv[1], 'w'), separators=(',', ':')); print(os.path.getsize(sys.argv[1]))
