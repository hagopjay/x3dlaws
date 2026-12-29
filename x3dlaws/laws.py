"""The laws. Each takes a scene and a random source, changes one spot, and must not change the picture.
LAW(name, family, clause, needs)(f): f(scene, g) edits the scene in place and returns False when it finds no spot."""
import math
from tree import *
LAWS={}
def LAW(name,fam,clause,say,kind='plain',uses=()):
    def d(f): LAWS[name]=dict(f=f,fam=fam,clause=clause,say=say,kind=kind,uses=uses); return f
    return d
FIXED={'NavigationInfo','Background','Viewpoint','DirectionalLight','ROUTE','ProtoDeclare','TimeSensor'}
def pick(s,g,ok):
    L=[(n,u) for n,u in s.walk() if u is not None and ok(n,u)]; return g.choice(L) if L else (None,None)
def swap(up,old,new): i=next(i for i,c in enumerate(up.k) if c is old); up.k[i:i+1]=new if isinstance(new,list) else [new]
child=lambda n,u:n.t in('Shape','Transform','Group') and u.t in('Scene','Transform','Group')
T=lambda n,u:n.t=='Transform'
has=lambda *k:(lambda n,u:n.t=='Transform' and all(x in n.a for x in k))
def wrapper(tag,**a):
    def f(s,g):
        n,u=pick(s,g,child); 
        if not n: return False
        swap(u,n,N(tag,a,[n]))
    return f
# ---- where things stand
@LAW('identity','place','10.4.4','A Transform with no fields set changes nothing')
def _(s,g): return wrapper('Transform')(s,g)
@LAW('seven factors','place','10.4.4','One Transform is seven simple ones: translation, center, rotation, scaleOrientation, scale, and two undone')
def _(s,g):
    n,u=pick(s,g,lambda n,u:T(n,u) and len(set(n.a)&{'center','rotation','scale','scaleOrientation'})>0)
    if not n: return False
    t,c,r,o,k=get(n,'translation',(0,0,0)),get(n,'center',(0,0,0)),get(n,'rotation',(0,0,1,0)),get(n,'scaleOrientation',(0,0,1,0)),get(n,'scale',(1,1,1))
    x=n.k
    for a in [dict(translation=[-v for v in c]),dict(rotation=[*o[:3],-o[3]]),dict(scale=k),dict(rotation=o),dict(rotation=r),dict(translation=c),dict(translation=t)]: x=[N('Transform',a,x)]
    swap(u,n,x)
@LAW('scale axes','place','10.4.4','scaleOrientation turns the axes of the scale, so it can be written as a turn, a scale and a turn back')
def _(s,g):
    n,u=pick(s,g,T)
    if not n: return False
    k=[r2(g,.5,1.5) for _ in range(3)]; o=rotation(g); kids=n.k
    n.k=[N('Transform',dict(rotation=o),[N('Transform',dict(scale=k),[N('Transform',dict(rotation=[*o[:3],-o[3]]),kids)])])]
    b=s.copy(); n.k=[N('Transform',dict(scale=k,scaleOrientation=o),kids)]; s._pair=b
@LAW('center','place','10.4.4','A center is a move there and a move back')
def _(s,g):
    n,u=pick(s,g,T)
    if not n: return False
    c=get(n,'center',(0,0,0)) if 'center' in n.a else None
    if not c: return False
    t=get(n,'translation',(0,0,0)); n.a['translation']=[x+y for x,y in zip(t,c)]; del n.a['center']; n.k=[N('Transform',dict(translation=[-x for x in c]),n.k)]
@LAW('opposite axis','place','10.4.4','Turning about an axis is turning backwards about its opposite')
def _(s,g):
    n,u=pick(s,g,has('rotation'))
    if not n: return False
    n.a['rotation']=[-x for x in get(n,'rotation',())]
@LAW('full turn','place','5.3.14','A full turn more changes nothing')
def _(s,g):
    n,u=pick(s,g,has('rotation'))
    if not n: return False
    r=get(n,'rotation',()); n.a['rotation']=[*r[:3],r[3]+g.choice([-1,1])*2*math.pi]
@LAW('even scale','place','10.4.4','With the same scale on every axis, scaleOrientation does nothing')
def _(s,g):
    n,u=pick(s,g,lambda n,u:T(n,u) and len(set(get(n,'scale',(1,1,1))))==1)
    if not n: return False
    n.a['scaleOrientation']=rotation(g)
@LAW('half turn','place','10.4.4','Mirroring two axes is a half turn about the third')
def _(s,g):
    n,u=pick(s,g,child)
    if not n: return False
    i=g.randrange(3); b=s.copy(); ax=[0,0,0]; ax[i]=1; sc=[-1,-1,-1]; sc[i]=1
    w=N('Transform',dict(rotation=[*ax,math.pi]),[n]); swap(u,n,w); s2=s.copy(); w.a={'scale':sc}; s._pair=s2
@LAW('nested moves','place','10.4.4','A move split over two Transforms is the same move')
def _(s,g):
    n,u=pick(s,g,has('translation'))
    if not n: return False
    t=get(n,'translation',()); d=[r2(g,-1,1) for _ in range(3)]; n.a['translation']=[x-y for x,y in zip(t,d)]; m=N('Transform',dict(translation=d),[n]); swap(u,n,m)
@LAW('camera and world','place','23.4.6','Moving the camera and the whole world together changes nothing')
def _(s,g):
    head=[k for k in s.k if k.t in('NavigationInfo','Background')]; rest=[k for k in s.k if k not in head]
    s.k=head+[N('Transform',dict(translation=[r2(g,-5,5) for _ in range(3)],rotation=rotation(g)),rest)]
@LAW('camera carried','place','23.4.6','A Viewpoint can take its place from a Transform above it')
def _(s,g):
    v,u=pick(s,g,lambda n,u:n.t=='Viewpoint'); p=v.a.pop('position'); v.a['position']=(0,0,0); swap(u,v,N('Transform',dict(translation=p),[v]))
@LAW('move the points','place','10.4.4','Moving a mesh is moving its points')
def _(s,g):
    n,u=pick(s,g,lambda n,u:T(n,u) and len(n.k)==1 and n.k[0].t=='Shape' and any(x.t=='IndexedFaceSet' for x in n.k[0].k))
    if not n: return False
    m,o=trs(n); c=next(x for x in n.k[0].k if x.t=='IndexedFaceSet').k[0]; p=floats(c.a['point']); q=[]
    for i in range(0,len(p),3): q+=[a+b for a,b in zip(app(m,p[i:i+3]),o)]
    c.a['point']=q; swap(u,n,n.k[0])
# ---- how a scene is put together
for tag,cl,a in [('Group','10.4.2',{}),('StaticGroup','10.4.3',{}),('Collision','23.4.2',dict(enabled=False)),('Anchor','9.4.1',{}),('CADLayer','32.4.4',{}),('CADAssembly','32.4.1',{}),('CADPart','32.4.5',{})]:
    LAW('wrap in '+tag,'build',cl,f'Putting a node inside a {tag} does not change how it looks',uses=(tag,))(wrapper(tag,**a))
@LAW('chosen child','build','10.4.5','A Switch shows the child it names')
def _(s,g):
    n,u=pick(s,g,child); k=g.randint(0,2); swap(u,n,N('Switch',dict(whichChoice=k),[shape(g,False) for _ in range(k)]+[n]+[shape(g,False)]))
@LAW('no choice','build','10.4.5','A Switch that names no child shows nothing')
def _(s,g):
    n,u=pick(s,g,child); u.k.append(N('Switch',dict(whichChoice=g.choice([-1,5])),[shape(g,False)]))
@LAW('used twice','build','4.4.3','A node used again by name looks like a copy of it')
def _(s,g):
    n,u=pick(s,g,lambda n,u:child(n,u) and u.t=='Scene'); d=dict(translation=[r2(g,-1,1),r2(g,-1,1),r2(g,-3,-2)],rotation=rotation(g)); c=N('Transform',d,[n.copy()]); s.k.append(c); s._pair=s.copy(); n.a={'DEF':'A',**n.a}; c.k=[N(n.t,USE='A')]
@LAW('shared material','build','4.4.3','Two shapes can share one Appearance')
def _(s,g):
    n,u=pick(s,g,lambda n,u:n.t=='Shape'); c=N('Transform',dict(translation=[r2(g,-2,2),r2(g,-2,2),-2.5]),[N('Shape',k=[n.k[0].copy(),N('Sphere',radius=.8)])]); s.k.append(c); s._pair=s.copy(); n.k[0].a['DEF']='M'; c.k[0].k[0]=N('Appearance',USE='M')
@LAW('order of siblings','build','4.3.2','Solid siblings can stand in any order')
def _(s,g):
    b=[k for k in s.k if k.t not in FIXED]; h=[k for k in s.k if k.t in FIXED]; s.k=h+b[::-1]
@LAW('hidden','build','10.2.1','A node with visible FALSE shows nothing')
def _(s,g):
    n,u=pick(s,g,child); u.k.append(N(g.choice(['Transform','Group']),dict(visible=False),[shape(g,False)]))
@LAW('hidden shape','build','12.4.5','A Shape with visible FALSE shows nothing')
def _(s,g):
    n,u=pick(s,g,child); x=shape(g,False); x.a['visible']=False; u.k.append(x)
@LAW('near level','build','23.4.3','Inside the first range an LOD shows its first child')
def _(s,g):
    n,u=pick(s,g,child); swap(u,n,N('LOD',dict(range=[1000]),[n,shape(g,False)]))
@LAW('far level','build','23.4.3','Beyond the last range an LOD shows its last child')
def _(s,g):
    n,u=pick(s,g,child); swap(u,n,N('LOD',dict(range=[0.5,1]),[shape(g,False),shape(g,False),n]))
@LAW('prototype','build','4.4.4','A prototype stands for its body')
def _(s,g):
    n,u=pick(s,g,child); body=n; s2=N('ProtoDeclare',dict(name='P'),[N('ProtoBody',k=[body])]); swap(u,n,N('ProtoInstance',name='P')); s.k.insert(0,s2)
@LAW('prototype field','build','4.4.4','A field handed to a prototype arrives in its body')
def _(s,g):
    n,u=pick(s,g,has('translation')); 
    if not n: return False
    t=n.a.pop('translation'); swap(u,n,N('ProtoInstance',dict(name='P'),[N('fieldValue',name='t',value=t)])); n.k.insert(0,N('IS',k=[N('connect',nodeField='translation',protoField='t')]))
    s.k.insert(0,N('ProtoDeclare',dict(name='P'),[N('ProtoInterface',k=[N('field',accessType='inputOutput',name='t',type='SFVec3f',value=(9,9,9))]),N('ProtoBody',k=[n])]))
DEFAULTS={'Transform':dict(translation='0 0 0',rotation='0 0 1 0',scale='1 1 1',scaleOrientation='0 0 1 0',center='0 0 0',bboxCenter='0 0 0',bboxSize='-1 -1 -1'),'IndexedFaceSet':dict(ccw='true',solid='true',convex='true',creaseAngle='0',colorPerVertex='true',normalPerVertex='true'),'Material':dict(transparency='0',shininess='0.2',emissiveColor='0 0 0'),'Box':dict(solid='true'),'Cone':dict(side='true',bottom='true',solid='true'),'Cylinder':dict(side='true',top='true',bottom='true',solid='true'),'Sphere':dict(solid='true'),'ElevationGrid':dict(ccw='true',colorPerVertex='true',creaseAngle='0'),'Group':dict(bboxCenter='0 0 0',bboxSize='-1 -1 -1')}
@LAW('defaults written out','build','4.4.2','Writing down a default value changes nothing')
def _(s,g):
    for n,u in s.walk():
        for k,v in DEFAULTS.get(n.t,{}).items(): n.a.setdefault(k,v)
@LAW('commas','build','19776-1 5.1','Commas between numbers are white space')
def _(s,g):
    for n,u in s.walk():
        for k in('point','translation','rotation','scale','height'):
            if k in n.a: v=floats(n.a[k]); w=4 if k=='rotation' else 1 if k=='height' else 3; n.a[k]=', '.join(num(v[i:i+w]) for i in range(0,len(v),w))
# ---- what a mesh is
face=lambda *t:(lambda n,u:n.t in t)
ifs=lambda n,u:n.t=='IndexedFaceSet'
convex=lambda n,u:ifs(n,u) and n.a.get('convex',True) not in(False,'false')
def faces(n):
    out=[[]]
    for i in floats(n.a['coordIndex']): out.append([]) if i<0 else out[-1].append(int(i))
    return [f for f in out if f]
def setf(n,fs): n.a['coordIndex']=flat([(*f,-1) for f in fs])
def pts(n): p=floats(n.k[0].a['point']); return [p[i:i+3] for i in range(0,len(p),3)]
def common(n): return {k:n.a[k] for k in('solid','ccw') if k in n.a}
def fans(n): return [(f[0],f[i],f[i+1]) for f in faces(n) for i in range(1,len(f)-1)]
@LAW('first corner','mesh','13.3.6','A face can start at any corner')
def _(s,g):
    n,u=pick(s,g,ifs)
    if not n: return False
    setf(n,[f[k:]+f[:k] for f in faces(n) for k in [g.randrange(1,len(f))]])
@LAW('other side','mesh','11.2.3','Corners listed backwards with ccw FALSE are the same front')
def _(s,g):
    n,u=pick(s,g,ifs)
    if not n: return False
    setf(n,[f[::-1] for f in faces(n)]); n.a['ccw']=False
@LAW('two-sided','mesh','11.2.3','With solid FALSE the direction of the corners does not matter')
def _(s,g):
    n,u=pick(s,g,ifs)
    if not n: return False
    n.a['solid']=False; s._pair=s.copy(); setf(n,[f[::-1] for f in faces(n)])
@LAW('open end','mesh','13.3.6','The last -1 may be left out')
def _(s,g):
    n,u=pick(s,g,ifs)
    if not n: return False
    n.a['coordIndex']=n.a['coordIndex'][:-1]
@LAW('spare points','mesh','13.3.6','Points that no face names do not show')
def _(s,g):
    n,u=pick(s,g,ifs)
    if not n: return False
    n.k[0].a['point']=floats(n.k[0].a['point'])+[r2(g,-3,3) for _ in range(6)]
@LAW('own points','mesh','13.3.6','Each face may bring its own copy of its points')
def _(s,g):
    n,u=pick(s,g,ifs)
    if not n: return False
    p=pts(n); q=[]; fs=[]
    for f in faces(n): fs.append(list(range(len(q),len(q)+len(f)))); q+=[p[i] for i in f]
    n.k[0].a['point']=flat(q); setf(n,fs)
@LAW('dented face','mesh','13.3.6','A dented face with convex FALSE is the sum of its triangles')
def _(s,g):
    n,u=pick(s,g,lambda n,u:ifs(n,u) and not convex(n,u))
    if not n: return False
    p=pts(n); f=faces(n)[0]; r=min(range(len(f)),key=lambda i:p[f[i]][0]**2+p[f[i]][1]**2); f=f[r:]+f[:r]; n.a.pop('convex'); setf(n,[(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)])
def to(tag,build,clause,say,ok=convex):
    @LAW('as '+tag,'mesh',clause,say,uses=(tag,))
    def _(s,g):
        n,u=pick(s,g,ok)
        if not n: return False
        m=build(n)
        if m is None: return False
        swap(u,n,m)
to('IndexedTriangleSet',lambda n:N('IndexedTriangleSet',dict(index=flat(fans(n)),**common(n)),n.k),'11.4.7','A convex face is a fan of triangles')
to('TriangleSet',lambda n:N('TriangleSet',common(n),[N('Coordinate',point=flat([pts(n)[i] for t in fans(n) for i in t]))]),'11.4.12','Triangles can be written with no index at all')
to('IndexedTriangleFanSet',lambda n:N('IndexedTriangleFanSet',dict(index=n.a['coordIndex'],**common(n)),n.k),'11.4.6','A convex face is one fan')
to('TriangleFanSet',lambda n:N('TriangleFanSet',dict(fanCount=[len(f) for f in faces(n)],**common(n)),[N('Coordinate',point=flat([pts(n)[i] for f in faces(n) for i in f]))]),'11.4.11','Fans can be written with no index')
def strip(f):
    o=[f[0]]; i,j=1,len(f)-1; o=[f[0],f[1]]; i=2; 
    while i<=j: 
        o.append(f[j]); j-=1
        if i<=j: o.append(f[i]); i+=1
    return o
to('IndexedTriangleStripSet',lambda n:N('IndexedTriangleStripSet',dict(index=flat([(*strip(f),-1) for f in faces(n)]),**common(n)),n.k),'11.4.8','A convex face is one strip, zigzag from side to side')
to('TriangleStripSet',lambda n:N('TriangleStripSet',dict(stripCount=[len(f) for f in faces(n)],**common(n)),[N('Coordinate',point=flat([pts(n)[i] for f in faces(n) for i in strip(f)]))]),'11.4.13','Strips can be written with no index')
def box(n):
    x,y,z=[v/2 for v in get(n,'size',(2,2,2))]; p=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    return mesh(p,[(4,5,6,7),(1,0,3,2),(0,4,7,3),(5,1,2,6),(7,6,2,3),(0,1,5,4)])
@LAW('box by hand','mesh','13.3.1','A Box is six faces')
def _(s,g):
    n,u=pick(s,g,face('Box'))
    if not n: return False
    swap(u,n,box(n))
@LAW('grid by hand','mesh','13.3.4','An ElevationGrid is a mesh of its squares')
def _(s,g):
    n,u=pick(s,g,face('ElevationGrid'))
    if not n: return False
    X,Z=int(n.a['xDimension']),int(n.a['zDimension']); dx,dz=float(n.a['xSpacing']),float(n.a['zSpacing']); h=floats(n.a['height']); h=[v for v in h]
    s._pair=None; p=[(i*dx,h[i+j*X],j*dz) for j in range(Z) for i in range(X)]; q=[(i+j*X,i+(j+1)*X,i+1+(j+1)*X,i+1+j*X) for j in range(Z-1) for i in range(X-1)]
    # the diagonal of a bent square is free in the standard, so the grid is flattened to a tilted plane first
    a,b=(h[1]-h[0])/2,(h[X]-h[0])/2; H=[round(a*i+b*j,4) for j in range(Z) for i in range(X)]; n.a['height']=H; s._pair=s.copy()
    swap(u,n,mesh([(i*dx,H[i+j*X],j*dz) for j in range(Z) for i in range(X)],q,solid=False))
@LAW('extruded prism','mesh','13.3.5','A square pulled along a straight line is a box')
def _(s,g):
    n,u=pick(s,g,face('Box'))
    if not n: return False
    x,y,z=[v/2 for v in get(n,'size',(2,2,2))]; swap(u,n,N('Extrusion',crossSection=[x,z,x,-z,-x,-z,-x,z,x,z],spine=[0,-y,0,0,0,0,0,y,0]))
@LAW('extrusion scale','mesh','13.3.5','An Extrusion scales its outline before it pulls')
def _(s,g):
    n,u=pick(s,g,face('Box'))
    if not n: return False
    x,y,z=[v/2 for v in get(n,'size',(2,2,2))]; swap(u,n,N('Extrusion',crossSection=[1,1,1,-1,-1,-1,-1,1,1,1],spine=[0,-y,0,0,y,0],scale=[x,z,x,z]))
@LAW('coloured faces','mesh','13.3.6','Faces with their own colours are shapes with their own colours')
def _(s,g):
    n,u=pick(s,g,convex)
    if not n: return False
    fs=faces(n); cs=[g.choice(PAL) for _ in fs]; _,sh=next((x,y) for x,y in s.walk() if any(k is n for k in x.k) for y in [x]); up=next(x for x,_ in s.walk() if any(k is sh for k in x.k))
    un=lambda c:N('Appearance',k=[N('Material',dict(ambientIntensity=0,diffuseColor=(0,0,0),specularColor=(0,0,0),emissiveColor=c))])
    parts=[]
    for f,c in zip(fs,cs): m=n.copy(); setf(m,[f]); parts.append(N('Shape',k=[un(c),m]))
    new=n.copy(); new.a['colorPerVertex']=False; new.k.append(N('Color',color=flat(cs))); sh.k=[N('Appearance',k=[N('UnlitMaterial')]),new]; b=s.copy(); swap(up,sh,parts); a=s.copy(); s.k=b.k; s._pair=a
@LAW('flat rectangle','mesh','14.3.6','A Rectangle2D is a flat face',uses=('Rectangle2D',))
def _(s,g):
    w,h=r2(g,.5,1.5),r2(g,.5,1.5); sh=shape(g,False); s.k.append(N('Transform',dict(rotation=rotation(g),translation=(0,0,2.5)),[sh])); sh.k[1]=mesh([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],solid=False); s._pair=s.copy(); sh.k[1]=N('Rectangle2D',size=(w,h),solid=False)
to('IndexedQuadSet',lambda n:N('IndexedQuadSet',dict(index=flat([f if len(f)==4 else (*f,f[2]) for f in faces(n)]),**common(n)),n.k) if all(len(f)<=4 for f in faces(n)) else None,'32.4.7','A triangle is a quad with two corners in one place')
# ---- colour and light
@LAW('unlit','light','12.4.7','An unlit colour is a material that only glows',uses=('UnlitMaterial',))
def _(s,g):
    n,u=pick(s,g,lambda n,u:n.t=='Material' and 'emissiveColor' in n.a)
    if not n: return False
    swap(u,n,N('UnlitMaterial',emissiveColor=n.a['emissiveColor']))
@LAW('clear glass','light','12.4.4','A fully transparent shape shows nothing')
def _(s,g):
    x=shape(g,False); x.k[0].k[0].a['transparency']=1; s.k.append(N('Transform',dict(translation=(r2(g,-2,2),r2(g,-2,2),2.5)),[x]))
@LAW('no fog','light','24.4.1','Fog with no range is no fog')
def _(s,g): s.k.insert(2,N('Fog',color=(1,1,1),visibilityRange=0))
lamp=lambda s:next((k for k in s.k if k.t=='DirectionalLight'),None)
@LAW('two half lamps','light','17.2.2','Two lamps of half strength are one lamp','lit')
def _(s,g):
    l=lamp(s); l.a['intensity']=0.4; s.k.insert(0,l.copy())
@LAW('lamp off','light','17.2.1','A lamp that is off gives no light','lit')
def _(s,g): s.k.insert(0,N('DirectionalLight',dict(direction=(0,0,-1),color=(1,0,1),on=False)))
@LAW('lamp next door','light','17.2.1','A lamp with global FALSE lights only its own group','lit')
def _(s,g): s.k.append(N('Group',k=[N('DirectionalLight',{'direction':(0,0,-1),'color':(1,0,1),'global':False})]))
@LAW('lamp with company','light','17.2.1','A lamp with global FALSE stays in its group when the group holds a shape too','lit')
def _(s,g):
    x=N('Transform',dict(translation=(0,0,-3)),[shape(g,False)]); k=N('Group',k=[x]); s.k.append(k); s._pair=s.copy(); k.k.insert(0,N('DirectionalLight',{'direction':(0,0,-1),'color':(1,0,1),'global':False}))
@LAW('lamp at home','light','17.2.1','A lamp with global FALSE lights all of its own group','lit')
def _(s,g):
    l=lamp(s); rest=[k for k in s.k if k.t not in FIXED]; head=[k for k in s.k if k.t in FIXED and k is not l]; l.a['global']=False; s.k=head+[N('Group',k=[l,*rest])]
@LAW('long ray','light','17.4.1','Only the direction of the ray counts, not its length','lit')
def _(s,g): l=lamp(s); l.a['direction']=[3*x for x in get(l,'direction',())]
@LAW('lamp turned','light','17.4.1','A Transform above a lamp turns its ray','lit')
def _(s,g):
    l=lamp(s); r=rotation(g); d=get(l,'direction',()); m=rot(r); i=[list(q) for q in zip(*m)]; l.a['direction']=app(i,d); swap(s,l,N('Transform',dict(rotation=r),[l]))
# ---- events: the still scene is what the moving one must show
def clock(s,f,steady=False):
    # a ripple of a hundred-thousandth: some engines pass a value on only when it changes, which is a law of its own below
    e=0 if steady else .00001
    s.k+= [N('TimeSensor',DEF='K',cycleInterval=0.3,loop=True),N('ScalarInterpolator',DEF='F',key=(0,1),keyValue=(f-e,f+e)),N('ROUTE',fromNode='K',fromField='fraction_changed',toNode='F',toField='set_fraction')]
def route(s,a,b,c,d): s.k.append(N('ROUTE',fromNode=a,fromField=b,toNode=c,toField=d))
lerp=lambda a,b,f:[x+(y-x)*f for x,y in zip(a,b)]
def moved(s,g,keys,vals,f,field='translation',want=None,out='value_changed',into=None,src='F'):
    n,u=pick(s,g,T)
    if not n: return False
    n.a[field]=want; s._pair=s.copy(); n.a={'DEF':'X',**n.a}; n.a.pop(field); clock(s,f); s.k.append(N('OrientationInterpolator' if field=='rotation' else 'PositionInterpolator',DEF='I',key=keys,keyValue=flat(vals)))
    route(s,src,'value_changed','I','set_fraction'); route(s,'I',out,'X',into or field)
V=lambda g:[r2(g,-2,2),r2(g,-2,2),r2(g,-1,1)]
def interp(name,keys,f,say,**kw):
    @LAW(name,'events','19.2.3',say,'time')
    def _(s,g):
        v=[V(g) for _ in keys]; ks=list(keys)
        if f<=ks[0]: w=v[0]
        elif f>=ks[-1]: w=v[-1]
        else: i=max(i for i,k in enumerate(ks) if k<=f); w=lerp(v[i],v[i+1],(f-ks[i])/(ks[i+1]-ks[i]))
        return moved(s,g,ks,v,f,want=w,**kw)
interp('between keys',(0,.25,1),.4,'Between two keys a position lies on the straight line')
interp('on a key',(0,.25,1),.25,'On a key a position is the value of that key')
interp('before the first key',(.3,.6,1),.1,'Before the first key the first value holds')
interp('after the last key',(0,.3,.6),.9,'After the last key the last value holds')
interp('long names',(0,.25,1),.4,'set_translation is translation',into='set_translation')
@LAW('one key more','events','19.2.3','A key added on the line changes nothing','time')
def _(s,g):
    a,b,c=V(g),V(g),V(g); f=.4; w=lerp(b,c,(f-.25)/.75); return moved(s,g,[0,.25,.7,1],[a,b,lerp(b,c,.6),c],f,want=w)
@LAW('turning','events','19.4.5','Between two turns about one axis the angle runs evenly','time')
def _(s,g):
    ax=g.choice(AX); a,b=r2(g,-1,0),r2(g,.3,1.5); return moved(s,g,[0,1],[[*ax,a],[*ax,b]],.3,field='rotation',want=[*ax,a+(b-a)*.3])
@LAW('short way round','events','19.4.5','A turn takes the short way round','time')
def _(s,g):
    ax=g.choice(AX); return moved(s,g,[0,1],[[*ax,2.8],[*ax,-2.8]],.25,field='rotation',want=[*ax,2.8+.25*(2*math.pi-5.6)])
@LAW('growing','events','19.4.6','A scale can be driven like a position','time')
def _(s,g): a,b=[.5,.5,.5],[r2(g,1,1.6) for _ in range(3)]; return moved(s,g,[0,1],[a,b],.6,field='scale',want=lerp(a,b,.6))
@LAW('colour on a key','events','19.4.1','On a key a colour is the colour of that key','time',uses=('ColorInterpolator',))
def _(s,g):
    n,u=pick(s,g,lambda n,u:n.t=='Material'); c=[g.choice(PAL) for _ in range(3)]; n.a['emissiveColor']=c[1]; s._pair=s.copy(); n.a={'DEF':'X',**n.a}; n.a.pop('emissiveColor'); clock(s,.5); s.k.append(N('ColorInterpolator',DEF='I',key=(0,.5,1),keyValue=flat(c))); route(s,'F','value_changed','I','set_fraction'); route(s,'I','value_changed','X','emissiveColor')
@LAW('moving points','events','19.4.3','Points of a mesh can be driven','time',uses=('CoordinateInterpolator',))
def _(s,g):
    n,u=pick(s,g,ifs)
    if not n: return False
    c=n.k[0]; p=floats(c.a['point']); a=[.5*x for x in p]; b=[1.3*x for x in p]; c.a['point']=lerp(a,b,.6); s._pair=s.copy(); c.a={'DEF':'X','point':p}; clock(s,.6); s.k.append(N('CoordinateInterpolator',DEF='I',key=(0,1),keyValue=a+b)); route(s,'F','value_changed','I','set_fraction'); route(s,'I','value_changed','X','point')
@LAW('driven switch','events','30.4.5','An IntegerSequencer can choose the child of a Switch','time',uses=('IntegerSequencer',))
def _(s,g):
    n,u=pick(s,g,child); w=N('Switch',dict(whichChoice=1),[shape(g,False),n,shape(g,False)]); swap(u,n,w); s._pair=s.copy(); w.a={'DEF':'X','whichChoice':0}; clock(s,.5); s.k.append(N('IntegerSequencer',DEF='I',key=(0,.4,.8),keyValue=(2,1,0))); route(s,'F','value_changed','I','set_fraction'); route(s,'I','value_changed','X','whichChoice')
@LAW('no ease','events','19.4.4','An ease of nothing passes the fraction on unchanged','time',uses=('EaseInEaseOut',))
def _(s,g):
    a,b=V(g),V(g); r=moved(s,g,[0,1],[a,b],.35,want=lerp(a,b,.35),src='E')
    if r is False: return r
    s.k.insert(-2,N('EaseInEaseOut',DEF='E',key=(0,1),easeInEaseOut=(0,0,0,0))); s.k.append(N('ROUTE',fromNode='F',fromField='value_changed',toNode='E',toField='set_fraction'))
    for k in s.k:
        if k.t=='ROUTE' and k.a['fromNode']=='E': k.a['fromField']='modifiedFraction_changed'
@LAW('clock switched off','events','8.4.1','A TimeSensor with enabled FALSE sends nothing','time')
def _(s,g):
    n,u=pick(s,g,has('translation'))
    if not n: return False
    n.a={'DEF':'X',**n.a}; clock(s,.5); next(k for k in s.k if k.t=='TimeSensor').a['enabled']=False; s.k.append(N('PositionInterpolator',DEF='I',key=(0,1),keyValue=(3,3,0,3,3,0))); route(s,'F','value_changed','I','set_fraction'); route(s,'I','value_changed','X','translation')
@LAW('clock long over','events','8.2.4','A TimeSensor whose one cycle ended before the scene began sends nothing','time')
def _(s,g):
    r=LAWS['clock switched off']['f'](s,g)
    if r is False: return r
    k=next(k for k in s.k if k.t=='TimeSensor'); k.a.pop('enabled'); k.a['loop']=False; k.a['startTime']=1
# ---- second round: the corners
@LAW('notes','build','7.2.4','Metadata and WorldInfo change nothing that shows')
def _(s,g):
    n,u=pick(s,g,child); n.k.insert(0,N('MetadataSet',dict(name='note'),[N('MetadataString',containerField='value',name='who',value='"me"')])); s.k.append(N('WorldInfo',title='x',info='"y"'))
@LAW('second camera','place','23.3.1','The first Viewpoint is the one in use')
def _(s,g): s.k.append(N('Viewpoint',position=(5,5,30),description='other'))
@LAW('second sky','build','24.4.1','The first Background is the one in use')
def _(s,g): s.k.append(N('Background',skyColor=(0,0,1)))
@LAW('camera turned','place','23.4.6','A turned Viewpoint is a Viewpoint in a turned Transform')
def _(s,g):
    v,u=pick(s,g,lambda n,u:n.t=='Viewpoint'); r=rotation(g); r[3]=round(r[3]/8,3); v.a['orientation']=r; s._pair=s.copy(); p=v.a.pop('position'); v.a.pop('orientation'); v.a['position']=(0,0,0); swap(u,v,N('Transform',dict(translation=p,rotation=r),[v]))
@LAW('camera rolled','place','23.4.6','A camera on its side sees the world on its side')
def _(s,g):
    v,u=pick(s,g,lambda n,u:n.t=='Viewpoint'); a=r2(g,.8,3); head=[k for k in s.k if k.t in FIXED]; rest=[k for k in s.k if k.t not in FIXED]; b=s.copy(); s.k=head+[N('Transform',dict(rotation=(0,0,1,-a)),rest)]; a_=s.copy(); s.k=b.k; next(k for k in s.k if k.t=='Viewpoint').a['orientation']=(0,0,1,a); s._pair=a_
@LAW('mirror','place','10.4.4','A mirrored mesh is a mesh of mirrored points')
def _(s,g):
    n,u=pick(s,g,ifs)
    if not n: return False
    sh=next(x for x,_ in s.walk() if any(k is n for k in x.k)); up=next(x for x,_ in s.walk() if any(k is sh for k in x.k)); n.a['solid']=False
    i=g.randrange(3); sc=[1,1,1]; sc[i]=-1; c=n.k[0]; p=floats(c.a['point']); q=[v*sc[j%3] for j,v in enumerate(p)]; c.a['point']=q; s._pair=s.copy(); c.a['point']=p; swap(up,sh,N('Transform',dict(scale=sc),[sh]))
@LAW('back of a face','mesh','11.2.3','A solid face seen from behind does not show')
def _(s,g):
    c=polygon(g,5); s.k.append(N('Transform',dict(translation=(r2(g,-2,2),r2(g,-2,2),2.5),rotation=(0,1,0,round(math.pi+g.uniform(-.4,.4),2))),[N('Shape',k=[appearance(g.choice(PAL)),mesh(c,[(0,1,2,3,4)])])]))
@LAW('front by ccw','mesh','11.2.3','With ccw FALSE a face shows on the side where its corners run clockwise')
def _(s,g):
    c=polygon(g,5); w=N('Transform',dict(translation=(r2(g,-2,2),r2(g,-2,2),2.5),rotation=(0,1,0,round(math.pi+g.uniform(-.4,.4),2))),[N('Shape',k=[appearance(g.choice(PAL)),mesh(c,[(0,1,2,3,4)],solid=False)])]); s.k.append(w); s._pair=s.copy(); w.k[0].k[1].a.update(solid=True,ccw=False)
@LAW('open cylinder','mesh','13.3.3','A Cylinder without its caps and side shows nothing')
def _(s,g): s.k.append(N('Transform',dict(translation=(0,0,2)),[N('Shape',k=[appearance(g.choice(PAL)),N('Cylinder',top=False,bottom=False,side=False)])]))
@LAW('cone from below','mesh','13.3.2','A Cone without its base, seen from below, shows nothing')
def _(s,g): s.k.append(N('Transform',dict(translation=(0,0,2),rotation=(1,0,0,round(-math.pi/2,6))),[N('Shape',k=[appearance(g.choice(PAL)),N('Cone',bottom=False)])]))
@LAW('one colour per corner','mesh','13.3.6','A face whose corners share a colour has that colour')
def _(s,g):
    n,u=pick(s,g,convex)
    if not n: return False
    sh=next(x for x,_ in s.walk() if any(k is n for k in x.k)); c=g.choice(PAL); sh.k[0]=appearance(c); s._pair=s.copy(); sh.k[0]=N('Appearance',k=[N('UnlitMaterial')]); n.k.append(N('Color',color=flat([c for _ in pts(n)])))
@LAW('colour index','mesh','13.3.6','colorIndex says which colour a face takes')
def _(s,g):
    n,u=pick(s,g,convex)
    if not n: return False
    sh=next(x for x,_ in s.walk() if any(k is n for k in x.k)); fs=faces(n); c=[g.choice(PAL) for _ in fs]; sh.k[0]=N('Appearance',k=[N('UnlitMaterial')]); n.a['colorPerVertex']=False; n.k.append(N('Color',color=flat(c))); s._pair=s.copy(); n.k[1]=N('Color',color=flat(c[::-1])); n.a['colorIndex']=[len(fs)-1-i for i in range(len(fs))]
def pixels(g,n=4): return N('PixelTexture',dict(image=f'{n} {n} 3 '+' '.join('0x%02X%02X%02X'%tuple(round(255*v) for v in g.choice(PAL)) for _ in range(n*n))),[N('TextureProperties',magnificationFilter='NEAREST_PIXEL',minificationFilter='NEAREST_PIXEL')])
def textured(g):
    w,h=1.6,1.6; return N('Shape',k=[N('Appearance',k=[N('Material',diffuseColor=(1,1,1),specularColor=(0,0,0),ambientIntensity=0),pixels(g)]),N('IndexedFaceSet',dict(coordIndex=(0,1,2,3,-1),texCoordIndex=(0,1,2,3,-1),solid=False),[N('Coordinate',point=(-w,-h,0,w,-h,0,w,h,0,-w,h,0)),N('TextureCoordinate',point=(0,0,1,0,1,1,0,1))])])
def tex(name,say,make):
    @LAW(name,'light','18.4.8',say,'lit',uses=('PixelTexture',))
    def _(s,g):
        s.k=[N('NavigationInfo',type='"NONE"',headlight=False),N('Background',skyColor=(0,0,0)),N('Viewpoint',position=(0,0,6),fieldOfView=.7854),N('DirectionalLight',{'direction':(0,0,-1),'global':True})]; x=textured(g); s.k.append(x); a=make(g); t,r,k,c=a.get('translation',(0,0)),a.get('rotation',0),a.get('scale',(1,1)),a.get('center',(0,0)); q=floats(x.k[1].k[1].a['point']); o=[]; C,S=math.cos(r),math.sin(r)
        for i in range(0,8,2):
            u,v=q[i]+t[0]+c[0],q[i+1]+t[1]+c[1]; u,v=C*u-S*v,S*u+C*v; o+=[u*k[0]-c[0],v*k[1]-c[1]]
        b=s.copy(); x.k[1].k[1].a['point']=o; s._pair=s.copy(); s.k=b.k; next(n for n,_ in s.walk() if n.t=='Appearance').k.append(N('TextureTransform',a))
tex('picture moved','Moving a texture is moving its coordinates',lambda g:dict(translation=(r2(g,.1,.9),r2(g,.1,.9))))
tex('picture scaled','Scaling a texture is scaling its coordinates',lambda g:dict(scale=(r2(g,.4,2.5),r2(g,.4,2.5))))
tex('picture turned','Turning a texture about a center is turning its coordinates about it',lambda g:dict(rotation=r2(g,.3,2.8),center=(.5,.5)))
tex('picture, all at once','Move, turn, scale and center of a texture act in the order that the standard gives',lambda g:dict(translation=(r2(g,-.5,.5),r2(g,-.5,.5)),rotation=r2(g,-2,2),scale=(r2(g,.5,2),r2(g,.5,2)),center=(r2(g,0,1),r2(g,0,1))))
@LAW('clip nothing','build','11.4.2','A ClipPlane with everything on its good side cuts nothing',uses=('ClipPlane',))
def _(s,g): s.k.insert(3,N('ClipPlane',plane=(0,1,0,50)))
@LAW('clip all','build','11.4.2','A ClipPlane with a shape on its bad side cuts the shape away',uses=('ClipPlane',))
def _(s,g): s.k.append(N('Group',k=[N('ClipPlane',plane=(0,1,0,-50)),N('Transform',dict(translation=(0,0,2)),[shape(g,False)])]))
@LAW('clip switched off','build','11.4.2','A ClipPlane with enabled FALSE cuts nothing',uses=('ClipPlane',))
def _(s,g): s.k.insert(3,N('ClipPlane',plane=(0,1,0,-50),enabled=False))
@LAW('degrees','build','7.2.5.13','With a UNIT statement angles can be written in degrees')
def _(s,g):
    n=0
    for x,u in s.walk():
        for k in('rotation','scaleOrientation'):
            if k in x.a: r=floats(x.a[k]); x.a[k]=[*r[:3],r[3]*180/math.pi]; n+=1
    if not n: return False
    v=next(x for x,_ in s.walk() if x.t=='Viewpoint'); v.a['fieldOfView']=.7854*180/math.pi; s._head='<unit category="angle" name="degree" conversionFactor="0.017453292519943295"/>'
@LAW('two instances','build','4.4.4','Each instance of a prototype keeps its own fields')
def _(s,g):
    a,b=shape(g,False),None; c1,c2=g.sample(PAL,2); G=a.k[1]; w=lambda c,x:N('Transform',dict(translation=(x,0,2)),[N('Shape',k=[appearance(c),G.copy()])]); s.k+=[w(c1,-1.5),w(c2,1.5)]; s._pair=s.copy(); m=appearance(c1); m.k[0].a.pop('emissiveColor'); m.k[0].k=[N('IS',k=[N('connect',nodeField='emissiveColor',protoField='c')])]
    s.k=[N('ProtoDeclare',dict(name='P'),[N('ProtoInterface',k=[N('field',accessType='inputOutput',name='c',type='SFColor',value=(0,0,0))]),N('ProtoBody',k=[N('Shape',k=[m,G.copy()])])])]+s.k[:-2]+[N('Transform',dict(translation=(x,0,2)),[N('ProtoInstance',dict(name='P'),[N('fieldValue',name='c',value=c)])]) for c,x in((c1,-1.5),(c2,1.5))]
def trig(name,clause,say,nodes,links):
    @LAW(name,'events',clause,say,'time',uses=tuple(n.t for n in nodes()))
    def _(s,g):
        n,u=pick(s,g,child); w=N('Switch',dict(whichChoice=1),[shape(g,False),n,shape(g,False)]); swap(u,n,w); s._pair=s.copy(); w.a={'DEF':'X','whichChoice':0}; s.k.append(N('TimeSensor',DEF='K',cycleInterval=.3,loop=True)); s.k+=nodes()
        for l in links: route(s,*l)
trig('trigger','30.4.6','TRUE makes an IntegerTrigger send its number',lambda:[N('IntegerTrigger',DEF='I',integerKey=1)],[('K','isActive','I','set_boolean'),('I','triggerValue','X','whichChoice')])
trig('true gate','30.4.1','A BooleanFilter passes TRUE on',lambda:[N('BooleanFilter',DEF='B'),N('IntegerTrigger',DEF='I',integerKey=1)],[('K','isActive','B','set_boolean'),('B','inputTrue','I','set_boolean'),('I','triggerValue','X','whichChoice')])
trig('false gate','30.4.1','For TRUE a BooleanFilter sends nothing at its FALSE exit',lambda:[N('BooleanFilter',DEF='B'),N('IntegerTrigger',DEF='J',integerKey=1),N('IntegerTrigger',DEF='I',integerKey=2)],[('K','isActive','B','set_boolean'),('B','inputTrue','J','set_boolean'),('B','inputFalse','I','set_boolean'),('J','triggerValue','X','whichChoice'),('I','triggerValue','X','whichChoice')])
trig('time to number','30.4.7','A TimeTrigger turns TRUE into a time, and a BooleanTrigger turns it back',lambda:[N('TimeTrigger',DEF='T'),N('BooleanTrigger',DEF='B'),N('IntegerTrigger',DEF='I',integerKey=1)],[('K','isActive','T','set_boolean'),('T','triggerTime','B','set_triggerTime'),('B','triggerTrue','I','set_boolean'),('I','triggerValue','X','whichChoice')])
@LAW('one source, two targets','events','4.4.8.3','One event can drive two nodes','time')
def _(s,g):
    r=moved(s,g,[0,1],[V(g)]*2,.5,want=None)
    if r is False: return r
    p=s._pair; v=floats(next(k for k in s.k if k.t=='PositionInterpolator').a['keyValue'])[:3]
    next(n for n,_ in s.walk() if n.a.get('DEF')=='X'); t=p.copy(); x=next(n for n,_ in t.walk() if n.a.get('translation',0) is None); x.a['translation']=v
    sh=shape(g,False); i=next(i for i,k in enumerate(s.k) if k.t=='TimeSensor'); s.k.insert(i,N('Transform',dict(DEF='Y'),[N('Transform',dict(translation=(0,0,-2.5)),[sh])])); t.k.append(N('Transform',dict(translation=v),[N('Transform',dict(translation=(0,0,-2.5)),[sh.copy()])])); route(s,'I','value_changed','Y','translation'); s._pair=t
@LAW('repeated key','events','19.2.3','Two values on one key make a jump','time')
def _(s,g):
    a,b,c,d=V(g),V(g),V(g),V(g); return moved(s,g,[0,.5,.5,1],[a,b,c,d],.7,want=lerp(c,d,.4))
@LAW('no event, no answer','events','19.2.2','An interpolator that receives nothing sends nothing')
def _(s,g):
    n,u=pick(s,g,has('translation'))
    if not n: return False
    n.a={'DEF':'X',**n.a}; s.k.append(N('PositionInterpolator',DEF='I',key=(0,1),keyValue=(3,3,0,3,3,0))); route(s,'I','value_changed','X','translation')
@LAW('steady value','events','19.2.2','A fraction that stays the same is still sent on every tick','time')
def _(s,g):
    r=moved(s,g,[0,.25,1],[V(g) for _ in range(3)],.25,want=None)
    if r is False: return r
    v=floats(next(k for k in s.k if k.t=='PositionInterpolator').a['keyValue'])[3:6]; next(n for n,_ in s._pair.walk() if n.a.get('translation',0) is None).a['translation']=v; next(k for k in s.k if k.t=='ScalarInterpolator').a['keyValue']=(.25,.25)
def pair(name,s,seed):
    """The law applied to a scene that is given"""
    L=LAWS[name]; a=s.copy(); g=random.Random(f'{name}/{seed}')
    class S(N): __slots__=('_pair','_head')
    x=S('Scene',s.a,s.copy().k); x._pair=None; x._head=''
    if L['f'](x,g) is False: return None
    r=S('Scene',x.a,x.k); r._head=x._head; return (x._pair or a),r
def make(name,seed,n=None):
    """The pair (as written, as rewritten), or None"""
    return pair(name,scene(seed,LAWS[name]['kind']=='lit',n),seed)
