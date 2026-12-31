import sys, json
from shrink import *
a, b, seed, key = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; o = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
A, B = Asker(a, '--stacks'), Asker(b, '--stacks')
def D(w):
    x = A.ask(w)
    if 'fail' in x: return [('fail',)] if key == 'fail' else []
    y = B.ask(w); return [('fail2',)] if 'fail' in y else differ(x['prims'], y['prims'], skip=('stack',) if key != 'stack' else ())
def hit(w): return any(z[0].endswith(key) for z in D(w))
w = world(seed, **o); print('start', size(w), hit(w)); w = shrink(w, hit, 4); print_world(w); print(D(w)[:4]); s = A.ask(w), B.ask(w)
p = D(w)[0][0].split('|')
if len(p) > 1: print([x.get('prims', {}).get(p[1], {}).get('stack') for x in s])
