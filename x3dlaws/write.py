"""Writes pairs: RUN/in/<law>-<number>-a.x3d and -b.x3d, and RUN/man.json. A name that ends in _t holds a clock."""
import os, re, json
from laws import LAWS, make
from tree import doc
slug = lambda law: re.sub(r'\W+', '_', law)
def write(run, per=6, only=None):
    os.makedirs(run + '/in', exist_ok=True); man = {}; order = list(LAWS)
    for law in only or order:
        made = tried = 0
        while made < per and tried < 400:
            seed = tried * 97 + order.index(law); tried += 1
            pair = make(law, seed)
            if not pair: continue
            a, b = map(doc, pair)
            if a == b: continue
            name = f'{slug(law)}-{made:02d}'; second = f'{name}-b' + ('_t' if LAWS[law]['kind'] == 'time' else ''); made += 1
            open(f'{run}/in/{name}-a.x3d', 'w').write(a); open(f'{run}/in/{second}.x3d', 'w').write(b)
            man[name] = dict(law=law, seed=seed, b=second)
        if made < per: print('only', made, 'pairs for', law)
    json.dump(man, open(run + '/man.json', 'w'), indent=0)
    return man
