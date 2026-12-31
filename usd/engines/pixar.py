"""Reads root files (one path a line on stdin) with Pixar's library and prints one JSON line for each: what the stage says."""
import sys, json, math
from pxr import Usd, Sdf, Pcp, Tf
TIMES = [-8., -1., 0., 1., 2.5, 4., 7., 12., 30., 100.]
def val(v):
    if v is None: return None
    if isinstance(v, (bool, int, str)): return v
    if isinstance(v, float): return round(v, 7) + 0.0
    if isinstance(v, Sdf.AssetPath): return v.path
    if isinstance(v, Sdf.ValueBlock): return 'blocked'
    if isinstance(v, dict): return {k: val(x) for k, x in v.items()}
    try: return [val(x) for x in v]
    except TypeError: return str(v)
def spec(s): return {Sdf.SpecifierDef: 'def', Sdf.SpecifierOver: 'over', Sdf.SpecifierClass: 'class'}[s]
def read(path, load=True, stacks=True):
    st = Usd.Stage.Open(path, Usd.Stage.LoadAll if load else Usd.Stage.LoadNone)
    out = {}
    for p in Usd.PrimRange(st.GetPseudoRoot(), Usd.TraverseInstanceProxies(Usd.PrimAllPrimsPredicate)):
        d = {'spec': spec(p.GetSpecifier()), 'type': p.GetTypeName(), 'active': p.IsActive(), 'kids': [c.GetName() for c in p.GetFilteredChildren(Usd.TraverseInstanceProxies(Usd.PrimAllPrimsPredicate))]}
        if p.IsPseudoRoot(): out['/'] = {'kids': d['kids']}; continue
        cd = p.GetMetadata('customData')
        if cd:
            cd = {k: v for k, v in cd.items() if k != 'userDocBrief'}   # comes from the schema, not from the files
            if cd: d['data'] = val(cd)
        k = p.GetMetadata('kind')
        if k: d['kind'] = k
        doc = p.GetMetadata('documentation')
        if doc: d['doc'] = doc
        s = {n: p.GetVariantSets().GetVariantSelection(n) for n in p.GetVariantSets().GetNames()}
        if s: d['sel'] = s
        a = {}
        for x in p.GetAuthoredAttributes():
            ts = x.GetTimeSamples()
            a[x.GetName()] = {'type': str(x.GetTypeName()), 'default': val(x.Get()), 'times': [val(t) for t in ts], 'at': [val(x.Get(t)) for t in TIMES]}
            if x.HasAuthoredConnections(): a[x.GetName()]['to'] = [str(c) for c in x.GetConnections()]
        if a: d['attr'] = a
        r = {x.GetName(): [str(t) for t in x.GetTargets()] for x in p.GetAuthoredRelationships()}
        if r: d['rel'] = r
        if stacks: d['stack'] = [s.layer.identifier.rsplit('/', 1)[-1] + str(s.path) for s in p.GetPrimStack()]
        out[str(p.GetPath())] = d
    errs = sorted({type(e).__name__ for e in st.GetCompositionErrors()})
    return out, errs
if __name__ == '__main__':
    load = '--no-payloads' not in sys.argv; stacks = '--stacks' in sys.argv
    for l in sys.stdin:
        l = l.strip()
        import time; t0 = time.time()
        try: o, e = read(l, load, stacks); r = {'prims': o, 'errors': e}
        except Exception as x: r = {'fail': str(x)[-300:]}
        r["ms"] = round((time.time() - t0) * 1000)
        print(json.dumps(r, sort_keys=True), flush=True)
