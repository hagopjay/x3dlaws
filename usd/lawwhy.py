"""python lawwhy.py ENGINE LAW SEED: makes the first file of a pair smaller; the law is applied again at every step."""
import sys, json
from shrink import *; from laws import *; from check import verdict
class Fixed(random.Random): pass
def again(law, seed, w):
    try: return LAWS[law]['f'](w, random.Random(seed))
    except Exception: return None
if __name__ == '__main__':
    e, name, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]); E = Asker(e, '--stacks'); p = make(name, seed)
    if LAWS[name]['clean']: pass
    def whole(w):
        """every arc leads somewhere"""
        for f, _, k, e, its, i in items(w):
            g, t = its[i][0] or None, its[i][1]
            if e == 'delete': continue
            for r_ in ([g] if g else [f]):
                if r_ not in w['files'] or not any(find(w['files'][x], t) for x in (stackof(w, r_) if g else w['files']) if x in w['files']): return False
        return True
    def hit(w, want=[None]):
        if not whole(w): return False
        for s in range(6):
            q_ = again(name, s, copy.deepcopy(w))
            if q_ and q_[0] != q_[1]:
                try: v = verdict(E.ask(q_[0]), E.ask(q_[1]), q_[2])
                except Exception: v = None
                if v: hit.last = q_, v; return True
        return False
    w = p[0]; print('again', hit(w)); w = shrink(w, hit, 3); hit(w); (a, b, how), v = hit.last; print_world(a); print('=========== the same, written another way'); print_world({'root': b['root'], 'files': {f: l for f, l in b['files'].items() if a['files'].get(f) != l}}); print(v[:3])
    at = v[0][0].split('|')[1]; print([E.ask(x)['prims'].get(at, {}).get('stack') for x in (a, b)])
