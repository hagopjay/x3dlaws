"""Reads root files with LightUSD: `lusdcat -f` composes and writes one flat file, and that flat file is read back."""
import sys, os, json, subprocess, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pixar
CAT = os.environ.get('LUSDCAT', 'lusdcat')
for l in sys.stdin:
    l = l.strip(); t = time.time()
    try:
        r = subprocess.run([CAT, '-f', l], capture_output=True, text=True, timeout=5)
        if r.returncode: j = {'fail': f'exit {r.returncode} ' + (r.stderr or r.stdout)[-200:]}
        else:
            f = tempfile.mktemp('.usda'); open(f, 'w').write(r.stdout[r.stdout.index('#usda'):]); o, _ = pixar.read(f, True, False); os.remove(f); j = {'prims': o, 'errors': 0}
    except subprocess.TimeoutExpired: j = {'fail': 'no answer'}
    except Exception as x: j = {'fail': 'unreadable ' + str(x)[-200:]}
    j['ms'] = round((time.time() - t) * 1000); print(json.dumps(j, sort_keys=True), flush=True)
