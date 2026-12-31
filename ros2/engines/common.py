"""What every reader shares: one JSON question a line on stdin, one JSON answer a line on stdout.
Question: {path, q: [{joint: value}, ...], links: [...]}. Answer: {joints: {name: {lo, hi, damping, friction}}, at: [{M: {a: {b: x}}, G: {a: x}, X: {link: 4x4}}]}."""
import sys, os, json, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
G9 = 9.81
OUT = os.fdopen(os.dup(1), 'w'); os.dup2(2, 1)      # what the libraries print goes elsewhere
def say(names, M, G, X): return {'M': {a: {b: float(M[i][k]) for k, b in enumerate(names)} for i, a in enumerate(names)}, 'G': {a: float(G[i]) for i, a in enumerate(names)}, 'X': {k: np.array(v).tolist() for k, v in X.items()}}
def limit(x): x = float(x); return None if not np.isfinite(x) or abs(x) > 1e6 else x
def serve(read):
    for l in sys.stdin:
        t = time.time(); a = json.loads(l)
        try: r = read(a['path'], a['q'], a['links'])
        except Exception as e: r = {'fail': (type(e).__name__ + ': ' + str(e))[-400:]}
        r['ms'] = round((time.time() - t) * 1000); OUT.write(json.dumps(r) + '\n'); OUT.flush()
