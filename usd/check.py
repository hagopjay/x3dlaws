"""python check.py ENGINE [N] [--law NAME]   asks one engine about N pairs of every law and says which laws it breaks."""
import sys, os, json, re, tempfile, shutil, time
from laws import *; from engines import *
def tidy(o, how):
    """the answer without what the law allows to differ"""
    o = json.loads(json.dumps(o)); drop = how.get('drop'); skip = set(how.get('skip', ())) | {'stack'}
    if drop: o = {k: v for k, v in o.items() if not re.match(drop, k)}
    for d in o.values():
        for k in skip: d.pop(k, None)
        for a in d.get('attr', {}).values():
            for k in skip: a.pop(k, None)
        if how.get('loose') : d['kids'] = sorted(d['kids'])
        if drop: d['kids'] = [k for k in d['kids'] if not re.match(drop, '/' + k)]
    return o
def renamed(o, how):
    old, new = how['ren']; return json.loads(re.sub(r'(?<=["/])%s(?=["/.])' % re.escape(old), new, json.dumps(o)))
def verdict(x, y, how):
    """[] when both answers say the same, a list of differences, or None when the engine refused one of the files"""
    if 'fail' in x or 'fail' in y: return None
    a, b = tidy(x['prims'], how), tidy(y['prims'], how)
    if 'ren' in how: a = renamed(a, how)
    return differ(a, b)
def pairs(names, n, start=0):
    for name in names:
        k = 0; s = start
        while k < n and s < start + 12 * n + 60:
            p = make(name, s)
            if p and p[0] != p[1]: yield name, s, p; k += 1
            s += 1
def run(engine, names, n, start=0, jobs=2):
    d = tempfile.mkdtemp(prefix='ulaws-'); P = list(pairs(names, n, start)); F = []
    for i, (_, _, (a, b, _)) in enumerate(P): F += [save(a, f'{d}/{i}a'), save(b, f'{d}/{i}b')]
    R = ask(engine, F, jobs=jobs); out = {}
    for i, (name, s, (a, b, how)) in enumerate(P):
        o = out.setdefault(name, {'tried': 0, 'broken': [], 'refused': []}); v = verdict(R[2 * i], R[2 * i + 1], how); o['tried'] += 1
        if v is None: o['refused'].append([s, R[2 * i].get('fail'), R[2 * i + 1].get('fail')])
        elif v: o['broken'].append([s, v[0]])
    shutil.rmtree(d); return out
if __name__ == '__main__':
    a = sys.argv[1:]; names = [a[a.index('--law') + 1]] if '--law' in a else list(LAWS); n = int(a[1]) if len(a) > 1 and a[1].isdigit() else 10; t = time.time()
    o = run(a[0], names, n); os.makedirs('run', exist_ok=True); json.dump(o, open(f'run/{a[0]}.json', 'w'))
    for k, v in o.items():
        if v['broken'] or v['refused']: print(f"{k}: {len(v['broken'])} of {v['tried']} differ, {len(v['refused'])} refused", str(v['broken'][:1] or v['refused'][:1])[:330])
    bad = sum(bool(v['broken']) for v in o.values()); print(f'{a[0]}: {bad} of {len(o)} laws broken, {sum(v["tried"] for v in o.values())} pairs, {time.time() - t:.0f} s'); sys.exit(bool(bad))
