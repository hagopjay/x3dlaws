"""A tiny X3D tree, exact enough numbers, and the random scenes."""
import math, random, copy
class N:
    __slots__=('t','a','k')
    def __init__(s,t,a=None,k=None,**kw): s.t=t; s.a=dict(a or {}); s.a.update(kw); s.k=list(k or [])
    def walk(s,up=None):
        yield s,up
        for c in s.k: yield from c.walk(s)
    def copy(s): return copy.deepcopy(s)
    def xml(s,d=0):
        q=lambda v:"'"+v+"'" if '"' in v else '"'+v+'"'
        at=''.join(f' {k}={q(v if isinstance(v,str) else num(v))}' for k,v in s.a.items()); p=' '*d
        return f'{p}<{s.t}{at}/>\n' if not s.k else f'{p}<{s.t}{at}>\n'+''.join(c.xml(d+1) for c in s.k)+f'{p}</{s.t}>\n'
def f1(x):
    r=f'{x:.10f}'.rstrip('0').rstrip('.'); return '0' if r in('-0','') else r
def num(v):
    if isinstance(v,bool): return 'true' if v else 'false'
    if isinstance(v,int): return str(v)
    if isinstance(v,float): return f1(v)
    return ' '.join(num(x) for x in v)
def parse(e):
    return N(e.tag,{k:v for k,v in e.attrib.items()},[parse(c) for c in e])
def floats(s): return [float(x) for x in (s.replace(',',' ').split() if isinstance(s,str) else flat(s) if isinstance(s,(tuple,list)) else [s])]
def flat(v):
    out=[]
    for x in v: out+=flat(x) if isinstance(x,(tuple,list)) else [x]
    return out
def get(n,k,d): return floats(n.a[k]) if k in n.a else list(d)
# --- linear algebra
def rot(r):
    x,y,z,a=r; l=math.sqrt(x*x+y*y+z*z) or 1; x,y,z=x/l,y/l,z/l; c,s,t=math.cos(a),math.sin(a),1-math.cos(a)
    return [[t*x*x+c,t*x*y-s*z,t*x*z+s*y],[t*x*y+s*z,t*y*y+c,t*y*z-s*x],[t*x*z-s*y,t*y*z+s*x,t*z*z+c]]
def mul(a,b): return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def app(m,v): return [sum(m[i][k]*v[k] for k in range(3)) for i in range(3)]
def trs(n):
    """The seven factors of clause 10.4.4, as (matrix, offset)"""
    T,C,S=get(n,'translation',(0,0,0)),get(n,'center',(0,0,0)),get(n,'scale',(1,1,1)); R,O=get(n,'rotation',(0,0,1,0)),get(n,'scaleOrientation',(0,0,1,0))
    o=rot(O); oi=[list(r) for r in zip(*o)]; d=[[S[0],0,0],[0,S[1],0],[0,0,S[2]]]; m=mul(rot(R),mul(o,mul(d,oi)))
    return m,[T[i]+C[i]-app(m,C)[i] for i in range(3)]
# --- random scenes
PAL=[(1,0,0),(0,1,0),(0.2,0.4,1),(1,0.6,0),(1,0,1),(0,0.8,0.8),(1,1,0),(1,1,1),(0.6,0.2,1),(0.6,0.4,0.2)]
TIDY=[False]   # the shrinker asks for round numbers
def r2(g,a,b):
    v=g.uniform(a,b); return round(v,2) if not TIDY[0] else (round(v*2)/2 or (.5 if b>=.5 else -.5))
def unit(g):
    if TIDY[0]: return list(g.choice(AX[:3]))
    while 1:
        v=[g.gauss(0,1) for _ in range(3)]; l=math.sqrt(sum(x*x for x in v))
        if l>.1: return [round(x/l,6) for x in v]
AX=[(1,0,0),(0,1,0),(0,0,1),(0,0.6,0.8),(0.6,0.8,0),(-0.8,0,0.6)]
def rotation(g):
    if TIDY[0]: return [*g.choice(AX[:3]),g.choice([.7854,-.7854])]
    return [*(g.choice(AX) if g.random()<.6 else unit(g)),r2(g,-3,3)]
def appearance(c,lit=False):
    m=dict(diffuseColor=c,specularColor=(0,0,0),ambientIntensity=0) if lit else dict(ambientIntensity=0,diffuseColor=(0,0,0),specularColor=(0,0,0),emissiveColor=c)
    return N('Appearance',k=[N('Material',m)])
def polygon(g,n,concave=False):
    a0=g.uniform(0,6.28); p=[]
    for i in range(n):
        r=g.uniform(.9,1.2); a=a0+2*math.pi*(i+g.uniform(-.1,.1))/n; p.append((round(r*math.cos(a),2),round(r*math.sin(a),2),0))
    if concave: i=g.randrange(n); p[i]=tuple(round(-.05*x,2) for x in p[i])
    return p
HULL={'tet':([(-1,-1,-1),(1,1,-1),(1,-1,1),(-1,1,1)],[(0,1,2),(0,2,3),(0,3,1),(1,3,2)]),
 'pyr':([(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1),(0,1,0)],[(0,1,2,3),(0,4,1),(1,4,2),(2,4,3),(3,4,0)]),
 'prism':([(-1,-1,1),(1,-1,1),(0,1,1),(-1,-1,-1),(1,-1,-1),(0,1,-1)],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)])}
def mesh(pts,faces,**a): return N('IndexedFaceSet',dict(coordIndex=flat([(*f,-1) for f in faces]),**a),[N('Coordinate',point=flat(pts))])
def geometry(g):
    k=g.choice(['Box','Sphere','Cone','Cylinder','hull','hull','poly','poly','concave','grid'])
    if k=='Box': return N(k,size=[r2(g,.7,2) for _ in range(3)])
    if k=='Sphere': return N(k,radius=r2(g,.5,1))
    if k=='Cone': return N(k,bottomRadius=r2(g,.5,1),height=r2(g,1,2))
    if k=='Cylinder': return N(k,radius=r2(g,.4,.9),height=r2(g,1,2))
    if k=='hull':
        p,f=HULL[g.choice(list(HULL))]; s=[r2(g,.6,1.1) for _ in range(3)]; return mesh([[round(x*y,2) for x,y in zip(q,s)] for q in p],f)
    if k=='poly': n=g.randint(3,7); return mesh(polygon(g,n),[tuple(range(n))],solid=False)
    if k=='concave': n=g.randint(5,7); return mesh(polygon(g,n,True),[tuple(range(n))],solid=False,convex=False)
    x,z=g.randint(2,4),g.randint(2,3); return N('ElevationGrid',xDimension=x,zDimension=z,xSpacing=round(2/(x-1),2),zSpacing=round(2/(z-1),2),height=[r2(g,-.4,.4) for _ in range(x*z)],solid=False)
def shape(g,lit): return N('Shape',k=[appearance(g.choice(PAL),lit),geometry(g)])
def transform(g,kids,pos=None,full=True):
    a={}
    if pos: a['translation']=pos
    elif g.random()<.6: a['translation']=[r2(g,-.6,.6) for _ in range(3)]
    if full:
        if g.random()<.35: a['center']=[r2(g,-.6,.6) for _ in range(3)]
        if g.random()<.75: a['rotation']=rotation(g)
        if g.random()<.5: a['scale']=[r2(g,.6,1.4)]*3 if g.random()<.35 else [r2(g,.5,1.5) for _ in range(3)]
        if 'scale' in a and g.random()<.5: a['scaleOrientation']=rotation(g)
    return N('Transform',a,kids)
def scene(seed,lit=False,n=None):
    g=random.Random(seed); cells=[(-2,1.9),(2,1.9),(-2,-1.9),(2,-1.9),(0,0)]; g.shuffle(cells); kids=[]
    for x,y in cells[:n or g.randint(2,4)]:
        s=shape(g,lit)
        if g.random()<.5: s=transform(g,[s])
        if g.random()<.25: s=N('Group',k=[s])
        kids.append(transform(g,[s],pos=[round(x+g.uniform(-.3,.3),2),round(y+g.uniform(-.3,.3),2),r2(g,-1,1)]))
    if lit: kids.insert(0,N('DirectionalLight',{'direction':[r2(g,-.5,.5),r2(g,-.5,.5),-1.0],'intensity':0.8,'global':True}))
    return N('Scene',k=[N('NavigationInfo',type='"NONE"',headlight=False),N('Background',skyColor=(0,0,0)),N('Viewpoint',position=(0,0,12),fieldOfView=0.7854),*kids])
def doc(s):
    h=getattr(s,'_head',''); return '<?xml version="1.0" encoding="UTF-8"?>\n<X3D profile="Full" version="4.0">\n'+(f' <head>{h}</head>\n' if h else '')+s.xml(1)+'</X3D>\n'
