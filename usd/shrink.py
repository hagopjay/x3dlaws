"""Makes a world smaller while something about it stays true."""
import copy, os, subprocess, json, select, tempfile, itertools
from world import *; from engines import *
class Asker:
    """asks about worlds: each goes into a new folder, because engines keep files that they have read"""
    def __init__(s, name, *flags): s.e = Live(name, *flags); s.d = tempfile.mkdtemp(prefix='ux-'); s.i = 0
    def ask(s, w, wait=6): s.i += 1; return s.e.path(save(w, f'{s.d}/{s.i}'), wait)
def bodies(w):
    """every prim or variant body, each with the list or table that holds it"""
    def go(p):
        yield p
        for k in p['kids']: yield from go(k)
        for vs in p['variants'].values():
            for b in vs.values(): yield from go(b)
    for l in w['files'].values():
        for p in l['prims']: yield from go(p)
def cuts(w):
    """all ways to take one thing away, as functions that change a copy"""
    fs = list(w['files'])
    for f in fs:
        if f != w['root']: yield lambda w, f=f: (w['files'].pop(f), [l['sub'].__setitem__(slice(None), [x for x in l['sub'] if x[0] != f]) for l in w['files'].values()])
        for i in range(len(w['files'][f]['prims'])): yield lambda w, f=f, i=i: w['files'][f]['prims'].pop(i)
    n = len(list(bodies(w)))
    for j in range(n):
        b = next(itertools.islice(bodies(w), j, None)); at = lambda w, j=j: next(itertools.islice(bodies(w), j, None))
        for i in range(len(b['kids'])): yield lambda w, i=i, at=at: at(w)['kids'].pop(i)
        for t in ('arcs', 'variants', 'sel', 'attrs', 'rels', 'data', 'meta'):
            for k in list(b[t]): yield lambda w, t=t, k=k, at=at: at(w)[t].pop(k)
        for s in b['variants']:
            for v in b['variants'][s] if len(b['variants'][s]) > 1 else (): yield lambda w, s=s, v=v, at=at: at(w)['variants'][s].pop(v)
        if b['vsets']: yield lambda w, at=at: at(w).__setitem__('vsets', {})
        for t in ('arcs', 'rels'):
            for k, op in b[t].items():
                for e, its in op.items():
                    if len(op) > 1: yield lambda w, t=t, k=k, e=e, at=at: at(w)[t][k].pop(e)
                    if e != 'explicit': yield lambda w, t=t, k=k, e=e, at=at: at(w)[t].__setitem__(k, {'explicit': at(w)[t][k][e]}) if e != 'delete' else 1 / 0
                    for i in range(len(its)):
                        if len(its) > 1: yield lambda w, t=t, k=k, e=e, i=i, at=at: at(w)[t][k][e].pop(i)
                        if k in ('references', 'payload') and (its[i][2] or its[i][3] != 1): yield lambda w, t=t, k=k, e=e, i=i, at=at: at(w)[t][k][e][i].__setitem__(slice(2, 4), [0, 1])
        for k, a in b['attrs'].items():
            if 'samples' in a and 'value' in a: yield lambda w, k=k, at=at: at(w)['attrs'][k].pop('samples'); yield lambda w, k=k, at=at: at(w)['attrs'][k].pop('value')
            for i in range(len(a.get('samples', []))):
                if len(a['samples']) > 1: yield lambda w, k=k, i=i, at=at: at(w)['attrs'][k]['samples'].pop(i)
        if b['type']: yield lambda w, at=at: at(w).__setitem__('type', '')
        if b['spec'] != 'def' : yield lambda w, at=at: at(w).__setitem__('spec', 'def')
    for f in fs:
        l = w['files'][f]
        for i in range(len(l['sub'])):
            if l['sub'][i][1] or l['sub'][i][2] != 1: yield lambda w, f=f, i=i: w['files'][f]['sub'][i].__setitem__(slice(1, 3), [0, 1])
        for i in range(len(l['relocates'])): yield lambda w, f=f, i=i: w['files'][f]['relocates'].pop(i)
def shrink(w, holds, rounds=6):
    for _ in range(rounds):
        did = False; i = 0
        while True:
            c = next(itertools.islice(cuts(w), i, None), None)
            if c is None: break
            v = copy.deepcopy(w)
            try: c(v)
            except (KeyError, IndexError, ZeroDivisionError, StopIteration): i += 1; continue
            if v != w and holds(v): w = v; did = True
            else: i += 1
        if not did: break
    return w
def size(w): return sum(1 for _ in bodies(w))
def print_world(w):
    for f, l in w['files'].items(): print(f'--- {f}'); print('\n'.join(x for x in text(l).splitlines()[1:] if x.strip() not in ('', '{')))
