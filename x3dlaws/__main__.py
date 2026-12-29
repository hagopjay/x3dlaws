"""Draw it twice, compare it with itself.

  python x3dlaws laws                                  list the laws, and how far each one is proved
  python x3dlaws write  RUN [PER] [--law LAW ...]      write PER random pairs for each law (6)
  bash   engines/ENGINE.sh RUN/in RUN/ENGINE           let an engine draw them
  python x3dlaws judge  RUN ENGINE [--allow LAW ...]   compare; the exit code is 1 when a law is broken
  python x3dlaws shrink RUN ENGINE LAW                 find the smallest pair that still breaks a law
  python x3dlaws exact  RUN ENGINE                     compare the plain scenes with the exact picture of the Lean model"""
import argparse, json, os, sys
import numpy as np
def main():
    p = argparse.ArgumentParser(prog='x3dlaws', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q = p.add_subparsers(dest='do', required=True)
    q.add_parser('laws')
    w = q.add_parser('write'); w.add_argument('run'); w.add_argument('per', type=int, nargs='?', default=6); w.add_argument('--law', action='append')
    j = q.add_parser('judge'); j.add_argument('run'); j.add_argument('engine'); j.add_argument('--allow', action='append', default=[])
    s = q.add_parser('shrink'); s.add_argument('run'); s.add_argument('engine'); s.add_argument('law')
    x = q.add_parser('exact'); x.add_argument('run'); x.add_argument('engine')
    a = p.parse_args()
    from laws import LAWS
    if a.do == 'laws':
        from proofs import P
        for n, l in LAWS.items(): print(f'{l["fam"]:7}{n:28}{l["clause"]:14}{dict(D="by the model", F="file format", O="not proved yet").get(P[n], P[n]):18}{l["say"]}')
        return 0
    if a.do == 'write':
        for l in a.law or []:
            if l not in LAWS: p.error(f'no law is called {l!r}')
        from write import write
        print(len(write(a.run, a.per, a.law)), 'pairs in', a.run + '/in'); return 0
    if a.do == 'judge':
        from judge import judge
        return 1 if judge(a.run, a.engine, set(a.allow)) else 0
    if a.do == 'shrink':
        if a.law not in LAWS: p.error(f'no law is called {a.law!r}')
        from shrink import main as shrink
        return 0 if shrink(a.run + '/shrink', a.engine, a.law) else 1
    from reference import picture; from laws import make; from judge import load, against
    man = json.load(open(a.run + '/man.json')); good = off = skipped = 0
    for n, m in man.items():
        f = f'{a.run}/{a.engine}/{n}-a.png'
        try:
            if LAWS[m['law']]['kind'] == 'lit' or not os.path.exists(f): raise KeyError
            d = against(picture(make(m['law'], m['seed'])[0]).astype(np.int16), load(f), a.engine == 'x3dom')
        except KeyError: skipped += 1; continue
        good += d < 12; off += d >= 12
        if d >= 12: print('off ', n, d)
    print(f'{a.engine}: {good} pictures match the exact one, {off} are off, {skipped} have no exact picture'); return 1 if off else 0
if __name__ == '__main__': sys.exit(main())
