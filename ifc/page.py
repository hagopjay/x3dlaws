"""python page.py OUT   the numbers of the page: laws by engine, real files by engine"""
import sys, json; from laws import LAWS; from engines import ENGINES; from proofs import P; from real import judge
R = {n: json.load(open(f'run/{n}.json')) for n in ENGINES}; real = json.load(open('run/real.json')); F, odd = [], []
for f, d in real.items():
    row = {n: [0, 0, 0] for n in ENGINES}; tot = 0
    for g, c, h, v in d['els']:
        b = judge(v); tot += 1
        for n in ENGINES: row[n][0 if n in b else 1 if v[n] else 2] += 1
        if len(b) < len(ENGINES): odd.append([f, c, g, v])
    F.append([f, d.get('schema', ''), tot, [row[n] for n in ENGINES]])
out = {'engines': list(ENGINES), 'laws': [[k, v['fam'], v['says'], P[k], [[len(R[n][k]['broken']), len(R[n][k]['refused'])] for n in ENGINES]] for k, v in LAWS.items()], 'pairs': sum(x['tried'] for r in R.values() for x in r.values()), 'real': F, 'odd': odd}
json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':')); print(out['pairs'], [sum(1 for l in out['laws'] if l[4][i][0]) for i in range(6)], sum(x[2] for x in F), odd)
