from common import *; import subprocess
P = os.environ.get('KDL_READ', 'kdl_read')
def read(path, Q, links):
    o = subprocess.run([P, path], input=''.join(' '.join(f'{k} {v!r}' for k, v in (q or {'none': 0.}).items()) + '\n' for q in Q), capture_output=True, text=True, env={'AMENT_PREFIX_PATH': os.path.dirname(P) or '/', **os.environ}).stdout.split('\n')
    if o[0].startswith('fail') or not o[0]: raise ValueError('kdl_parser refused the file')
    N = o[0].split()[1:]; S = o[1].split()[1:]; at = []
    if not N: return {'joints': {}, 'at': [say(N, np.zeros((0, 0)), [], {}) for _ in Q]}      # a robot without joints has nothing to turn
    for i in range(len(Q)):
        g, m, x = ([float(v) for v in l.split()[1:]] for l in o[2 + 3 * i:5 + 3 * i]); X = {}
        for l in links:
            if l in S: k = S.index(l) * 12; X[l] = np.vstack([np.array(x[k:k + 12]).reshape(3, 4), [0, 0, 0, 1]])
        at.append(say(N, np.array(m).reshape(len(N), len(N)), g, X))
    return {'joints': {n: {} for n in N}, 'at': at}
serve(read)
