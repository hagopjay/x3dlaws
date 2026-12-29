"""Compares the two pictures of each pair. A pixel counts only if nothing like it is within one pixel in the other picture."""
import os, json, numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
TOL, LEAST = 40, 12   # colour steps of 255; pixels of a 240 by 240 picture
def load(path): return np.asarray(Image.open(path).convert('RGB')).astype(np.int16)
def around(a):
    P = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode='edge')
    for y in range(3):
        for x in range(3): yield P[y:y + a.shape[0], x:x + a.shape[1]]
def miss(a, b):
    m = np.full(a.shape[:2], 999)
    for n in around(b): m = np.minimum(m, np.abs(a - n).max(2))
    return m > TOL
def differ(a, b): return int((miss(a, b) | miss(b, a)).sum())
def inner(a): return np.all([np.abs(a - n).max(2) <= 8 for n in around(a)], 0)
def against(ref, b, curve=False):
    """Distance from the exact picture. Its edges are hard and an engine's are soft, so only the inside of an area counts.
    `curve`: X3DOM shows an emissive colour through a gamma curve."""
    if curve: ref = (255 * (ref / 255) ** (1 / 2.2)).round().astype(np.int16)
    return int((miss(ref, b) & inner(ref) | miss(b, ref) & inner(b)).sum())
def one(job):
    run, engine, name, b = job; A, B = f'{run}/{engine}/{name}-a.png', f'{run}/{engine}/{b}.png'
    return name, differ(load(A), load(B)) if os.path.exists(A) and os.path.exists(B) else None
def judge(run, engine, allow=()):
    man = json.load(open(run + '/man.json'))
    with ProcessPoolExecutor() as pool: D = dict(pool.map(one, [(run, engine, n, m['b']) for n, m in man.items()], chunksize=40))
    if all(d is None for d in D.values()): print(f'{engine} has drawn nothing in {run}/{engine}'); return len(D)
    laws = {}
    for n, d in D.items(): laws.setdefault(man[n]['law'], []).append((n, d))
    broken = kept = 0
    for law, r in laws.items():
        bad = [n for n, d in r if d is None or d >= LEAST]
        if bad: print(f'{"allowed " if law in allow else "BROKEN  "}{law:28}{len(bad)} of {len(r)}   {bad[0]}' + ('   (no picture)' if any(d is None for _, d in r) else '')); broken += law not in allow
        else: kept += 1
    print(f'{engine}: {kept} of {len(laws)} laws kept, {len(D)} pairs')
    json.dump([dict(pair=n, law=man[n]['law'], pixels=d) for n, d in D.items()], open(f'{run}/{engine}.json', 'w'), indent=0)
    return broken
