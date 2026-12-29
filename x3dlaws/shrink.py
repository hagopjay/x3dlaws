"""The smallest pair with which an engine still breaks a law.
The scene is made smaller, never the pair: the law is applied again to every candidate, so both files of each one still mean the same."""
import sys,os,json,shutil,subprocess,random,hashlib
from judge import load,differ; import tree as x3; from tree import *; import laws; from laws import LAWS,pair,FIXED
E=os.path.dirname(os.path.abspath(__file__)); BIG=60
def draw(eng,d):
    subprocess.run(['bash',f'{E}/../engines/{eng}.sh',d+'/in',d+'/o'],stdout=subprocess.DEVNULL)
def smaller(s):
    """Every scene that is one step simpler."""
    out=[]; n=len(list(s.walk()))
    def each(f):
        for i in range(n):
            c=s.copy(); W=list(c.walk()); q,up=W[i]
            for r in f(q,up) or []:
                if r=='yes': out.append(c); break
                c2=s.copy(); W2=list(c2.walk()); r(*W2[i]); out.append(c2)
    def ideas(q,up):
        if up is None: return
        if q.t in('Transform','Group') and q.k:
            yield lambda q,up: up.k.__setitem__(slice(up.k.index(q),up.k.index(q)+1),q.k)
        if q.t in('Transform','Group','Shape'):
            yield lambda q,up: up.k.remove(q)
        if q.t=='Transform':
            for a in list(q.a): yield lambda q,up,a=a: q.a.pop(a)
            for a,v in dict(translation=(0,0,0),rotation=(0,0,1,.7854),scale=(2,1,1),center=(1,0,0),scaleOrientation=(0,0,1,.7854)).items():
                if a in q.a and tuple(get(q,a,()))!=tuple(v): yield lambda q,up,a=a,v=v: q.a.__setitem__(a,v)
        if up.t=='Shape' and q.t!='Appearance' and not(q.t=='Box'):
            def box(q,up): q.t='Box'; q.a=dict(size=(2,2,2)); q.k=[]
            yield box
        if q.t=='Box' and tuple(get(q,'size',()))!=(2,2,2): yield lambda q,up: q.a.__setitem__('size',(2,2,2))
        if q.t=='Cone': yield lambda q,up: q.a.clear()
        if q.t=='Cylinder' and q.a: yield lambda q,up: q.a.clear()
        if q.t=='Sphere' and q.a: yield lambda q,up: q.a.clear()
        if q.t=='IndexedFaceSet' and len(floats(q.a['coordIndex']))>5:
            def tri(q,up): q.a=dict(coordIndex=(0,1,2,-1),solid=False); q.k=[N('Coordinate',point=(-1,-1,0,1,-1,0,0,1,0))]
            yield tri
            def quad(q,up): q.a=dict(coordIndex=(0,1,2,3,-1),solid=False); q.k=[N('Coordinate',point=(-1,-1,0,1,-1,0,1,1,0,-1,1,0))]
            yield quad
        if q.t=='Material' and 'emissiveColor' in q.a and tuple(q.a['emissiveColor'])!=(1,.6,0): yield lambda q,up: q.a.__setitem__('emissiveColor',(1,.6,0))
    for i,(q,up) in enumerate(s.walk()):
        for r in ideas(q,up): c=s.copy(); r(*list(c.walk())[i]); out.append(c)
    return out
def cost(p): t=doc(p[0])+doc(p[1]); return len(t)+40*t.count('<')+3*sum(c.isdigit() for c in t)
def main(work,eng,law):
    d=f'{work}/{eng}/{re_slug(law)}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/in'); T='_t' if LAWS[law]['kind']=='time' else ''; drawn=0; shows=None; seen=set()
    def test(cs):
        nonlocal drawn,shows; ps=[]
        for tidy,seed,s in cs:
            x3.TIDY[0]=tidy
            try: p=pair(law,s,seed)
            except Exception: p=None
            x3.TIDY[0]=False
            if not p: continue
            a,b=map(doc,p); h=hashlib.md5((a+b).encode()).hexdigest()[:10]
            if a==b or h in seen: continue
            seen.add(h); open(f'{d}/in/{h}-a.x3d','w').write(a); open(f'{d}/in/{h}-b{T}.x3d','w').write(b); ps.append((cost(p),h,(tidy,seed,s)))
        draw(eng,d); drawn+=2*len(ps); bad=[]
        for c,h,x in ps:
            A,B=f'{d}/o/{h}-a.png',f'{d}/o/{h}-b{T}.png'
            if os.path.exists(A) and os.path.exists(B) and differ(load(A),load(B))>=BIG: bad.append((c,h,x,int((load(A).max(2)>90).sum())>=200))
        if shows is None and bad: shows=any(b[3] for b in bad)
        return sorted([b[:3] for b in bad if b[3] or not shows],key=lambda x:x[:2])   # a scene that showed something must go on showing something
    lit=LAWS[law]['kind']=='lit'; first=[]
    for n,tidy in((1,True),(1,False),(2,False)):
        cs=[]
        for sd in range(6): x3.TIDY[0]=tidy; s=scene(sd,lit,n); x3.TIDY[0]=False; cs.append((tidy,sd,s))
        first=test(cs)
        if first: break
    if not first: print(eng,law,'NOT FOUND'); return
    best=first[0]; start=best[0]; rounds=0
    while rounds<9:
        cs=[(best[2][0],best[2][1],c) for c in smaller(best[2][2])]
        if best[2][0]: cs+=[(True,sd,best[2][2]) for sd in range(100+10*rounds,104+10*rounds)]
        bad=[b for b in test(cs) if b[0]<best[0]]; rounds+=1
        if not bad: break
        best=bad[0]; print(f'round {rounds}: {drawn} pictures drawn, still differs at size {best[0]}',flush=True)
    c,h,x=best; r=dict(engine=eng,law=law,cost=c,start=start,rounds=rounds,drawn=drawn,id=h,b=f'{h}-b{T}',d=differ(load(f'{d}/o/{h}-a.png'),load(f'{d}/o/{h}-b{T}.png')))
    json.dump(r,open(d+'/min.json','w')); print(f'{law}: {rounds} rounds, {drawn} pictures\n{d}/in/{h}-a.x3d\n{d}/in/{h}-b{T}.x3d')
    return f'{d}/in/{h}-a.x3d',f'{d}/in/{h}-b{T}.x3d'
def re_slug(l): import re; return re.sub(r'\W+','_',l)
