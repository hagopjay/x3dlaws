"""Lets an engine read a list of root files. Every engine is a program that takes paths on stdin and prints one JSON line for each."""
import subprocess, json, os, select, resource
HERE = os.path.dirname(os.path.abspath(__file__))
PXR = os.environ.get('PXR_PYTHON', 'python3')
ENGINES = {'pixar': [PXR, os.path.join(HERE, 'engines/pixar.py')], 'rust': [os.environ.get('USD_READ', 'usd-read')],
           'rustfix': [os.environ.get('USD_READFIX', 'usd-readfix')], 'lightusd': [PXR, os.path.join(HERE, 'engines/lightusd.py')], 'three': ['node', os.path.join(HERE, 'engines/three.mjs')]}
class Live:
    """an engine that stays open, one question at a time. A scene that it does not answer is stopped, and the engine starts again."""
    def __init__(s, name, *flags): s.cmd = ENGINES[name] + list(flags); s.p = None
    def path(s, f, wait=6):
        if s.p is None or s.p.poll() is not None: s.p = subprocess.Popen(s.cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (LIMIT, LIMIT)) if name_heavy(s.cmd) else None)
        try: s.p.stdin.write(f + '\n'); s.p.stdin.flush()
        except BrokenPipeError: s.p = None; return {'fail': 'crash'}
        if not select.select([s.p.stdout], [], [], wait)[0]: s.p.kill(); s.p.wait(); s.p = None; return {'fail': 'no answer'}
        l = s.p.stdout.readline()
        if not l: s.p = None; return {'fail': 'crash'}
        return json.loads(l)
    def close(s):
        if s.p: s.p.kill(); s.p.wait(); s.p = None
LIMIT = 6 << 30
def name_heavy(cmd): return 'pixar.py' in cmd[-1] or any('pixar.py' in c for c in cmd)
def ask(name, paths, *flags, jobs=2, wait=6):
    import concurrent.futures as C
    out = [None] * len(paths)
    def run(k):
        e = Live(name, *flags)
        for i in range(k, len(paths), jobs): out[i] = e.path(paths[i], wait)
        e.close()
    with C.ThreadPoolExecutor(jobs) as ex: list(ex.map(run, range(jobs)))
    return out
def near(a, b): return a == b or isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and abs(a - b) <= 1e-6 * max(1, abs(a))
def differ(a, b, at='', out=None, skip=()):
    """where two answers differ: a list of (place, first, second)"""
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted({*a, *b}):
            if k in skip: continue
            if k not in a or k not in b: out.append((f'{at}|{k}', a.get(k, 'nothing'), b.get(k, 'nothing')))
            else: differ(a[k], b[k], f'{at}|{k}', out, skip)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b) and a and not all(near(x, y) for x, y in zip(a, b)) and any(isinstance(x, list) for x in a):
        for i, (x, y) in enumerate(zip(a, b)): differ(x, y, f'{at}|{i}', out, skip)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b) or not all(near(x, y) for x, y in zip(a, b)): out.append((at, a, b))
    elif not near(a, b): out.append((at, a, b))
    return out
