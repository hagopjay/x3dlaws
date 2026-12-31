"""One JSON question a line on stdin, one JSON answer a line on stdout. Question: {path, guids}. Answer: {els: {guid: [[x, y, z, ...], [i, j, k, ...]]}} in metres, z up."""
import sys, os, json
OUT = os.fdopen(os.dup(1), 'w'); os.dup2(2, 1)      # what the libraries print goes elsewhere
def serve(read):
    for l in sys.stdin:
        a = json.loads(l)
        try: r = {'els': read(a['path'], a['guids'])}
        except Exception as e: r = {'fail': (type(e).__name__ + ': ' + str(e))[-400:]}
        OUT.write(json.dumps(r) + '\n'); OUT.flush()
