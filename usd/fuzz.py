import sys, collections, shutil, json
from world import *; from engines import *
a, b = sys.argv[1:3]; lo, hi = int(sys.argv[3]), int(sys.argv[4]); o = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
W = [world(s, **o) for s in range(lo, hi)]; d = f'/tmp/uf{lo}'; shutil.rmtree(d, True) if d.startswith('/tmp/uf') else 0
P = [save(w, f'{d}/{i}') for i, w in enumerate(W)]
A, B = ask(a, P, '--stacks'), ask(b, P, '--stacks'); c = collections.Counter(); ex = {}
for i, (x, y) in enumerate(zip(A, B)):
    if 'fail' in x or 'fail' in y: k = ('fail', str(x.get('fail'))[:90], str(y.get('fail'))[:90]); c[k] += 1; ex.setdefault(k, (lo + i, x.get('fail'), y.get('fail'))); continue
    D = differ(x["prims"], y["prims"], skip=('sel', 'stack', 'times') if 'lightusd' in (a, b) else ('stack', 'times'))
    if D:
        k = '+'.join(sorted({z[0].split('|')[-1] if '|attr' not in z[0] else 'attr.' + z[0].split('|')[-1] for z in D}))[:80]; c[k] += 1
        if k not in ex or len(D) < ex[k][0]: ex[k] = (len(D), lo + i, D[:2])
    else: c['same'] += 1
for k, n in c.most_common(14): print(n, k, str(ex.get(k))[:420])
