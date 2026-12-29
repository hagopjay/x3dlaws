"""What the picture of a plain scene must be: the tree goes to the Lean program, its faces come back, and a z-buffer paints them."""
import subprocess,math,numpy as np
from tree import *
import os
BIN=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lean','.lake','build','bin','x3d-mean')
I=lambda v:str(round(float(v)*1e12))
def ring(r,y,n=64): return [(r*math.cos(2*math.pi*i/n),y,r*math.sin(2*math.pi*i/n)) for i in range(n)]
def faces_of(n):
    from laws import box,faces,pts
    f=lambda k,d:float(floats(n.a.get(k,d))[0])
    if n.t=='Box': n=box(n)
    if n.t=='IndexedFaceSet':
        p=pts(n); out=[]
        for c in faces(n):
            if n.a.get('convex',True) in(False,'false'): r=min(range(len(c)),key=lambda i:p[c[i]][0]**2+p[c[i]][1]**2); c=c[r:]+c[:r]; out+=[[p[c[0]],p[c[i]],p[c[i+1]]] for i in range(1,len(c)-1)]
            else: out.append([p[i] for i in c])
        return out
    if n.t=='Cone': r,h=f('bottomRadius',1),f('height',2); b=ring(r,-h/2); return [b]+[[b[i],b[(i+1)%64],(0,h/2,0)] for i in range(64)]
    if n.t=='Cylinder': r,h=f('radius',1),f('height',2); a,b=ring(r,h/2),ring(r,-h/2); return [a,b]+[[a[i],a[(i+1)%64],b[(i+1)%64],b[i]] for i in range(64)]
    if n.t=='Sphere':
        r=f('radius',1); R=[ring(r*math.sin(math.pi*j/32),r*math.cos(math.pi*j/32)) for j in range(33)]; return [[R[j][i],R[j][(i+1)%64],R[j+1][(i+1)%64],R[j+1][i]] for j in range(32) for i in range(64)]
    if n.t=='ElevationGrid':
        X,Z=int(f('xDimension',0)),int(f('zDimension',0)); dx,dz=f('xSpacing',1),f('zSpacing',1); h=floats(n.a['height']); q=lambda i,j:(i*dx,h[i+j*X],j*dz)
        return [[q(i,j),q(i,j+1),q(i+1,j+1),q(i+1,j)] for j in range(Z-1) for i in range(X-1)]
    raise KeyError(n.t)
def term(n,cols):
    t=n.t; ks=[k for k in n.k if k.t in('Transform','Group','StaticGroup','Shape','Switch')]; many=lambda x:' '.join([str(len(x)),*x])
    if t in('Scene','Group','StaticGroup'): return 'G '+many([term(k,cols) for k in ks])
    if t=='Switch': return f'W {int(floats(n.a["whichChoice"])[0])} '+many([term(k,cols) for k in ks])
    if t=='Transform':
        r,o=get(n,'rotation',(0,0,1,0)),get(n,'scaleOrientation',(0,0,1,0)); v=[*get(n,'translation',(0,0,0)),*get(n,'center',(0,0,0)),*r,*o,*get(n,'scale',(1,1,1))]; return 'T '+' '.join(map(I,v))+' '+many([term(k,cols) for k in ks])
    m=n.k[0].k[0]; c=tuple(floats(m.a['emissiveColor'])); cols.append(c); return f'S {len(cols)-1} '+many([many([' '.join(map(I,p)) for p in f]) for f in faces_of(n.k[1])])
PLAIN={'Scene':'','Group':'','StaticGroup':'','Switch':'whichChoice','Transform':'translation center rotation scale scaleOrientation','Shape':'','Appearance':'','Material':'ambientIntensity diffuseColor specularColor emissiveColor',
 'Coordinate':'point','Box':'size','Sphere':'radius','Cone':'bottomRadius height','Cylinder':'radius height','IndexedFaceSet':'coordIndex solid convex','ElevationGrid':'xDimension zDimension xSpacing zSpacing height solid',
 'NavigationInfo':'type headlight','Background':'skyColor','Viewpoint':'position fieldOfView'}
def picture(s,size=240):
    for n,_ in s.walk():   # say no to everything that the exact picture does not know, instead of leaving it out
        if n.t not in PLAIN or set(n.a)-set(PLAIN[n.t].split()): raise KeyError(n.t)
        if n.t=='Viewpoint' and _ is not s: raise KeyError('a camera under a Transform')
        if n.t=='IndexedFaceSet' and n.a.get('solid',True) not in(False,'false') and list(floats(n.a['coordIndex'])).count(-1)<4: raise KeyError('a solid face that can be seen from behind')
    if getattr(s,'_head',''): raise KeyError('UNIT')
    cols=[]; out=subprocess.run([BIN],input=term(s,cols)+'\n',capture_output=True,text=True).stdout.split('\n'); vp=next(n for n,_ in s.walk() if n.t=='Viewpoint'); eye=get(vp,'position',(0,0,10)); k=size/2/math.tan(floats(vp.a['fieldOfView'])[0]/2)
    Zb=np.zeros((size,size)); im=np.zeros((size,size,3),np.uint8); Y,X=np.mgrid[0:size,0:size]+.5
    for l in out:
        if l in('end',''): continue
        w=l.split(); c=np.round(np.array(cols[int(w[0])])*255); p=np.array(w[1:],float).reshape(-1,3)-eye; d=-p[:,2]; P=np.stack([size/2+k*p[:,0]/d,size/2-k*p[:,1]/d,1/d],1)
        for i in range(1,len(P)-1):
            a,b,q=P[0],P[i],P[i+1]; A=(b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0])
            if abs(A)<1e-12: continue
            x0,x1=max(0,int(min(a[0],b[0],q[0]))-1),min(size,int(max(a[0],b[0],q[0]))+2); y0,y1=max(0,int(min(a[1],b[1],q[1]))-1),min(size,int(max(a[1],b[1],q[1]))+2)
            if x0>=x1 or y0>=y1: continue
            x,y=X[y0:y1,x0:x1],Y[y0:y1,x0:x1]; w1=((x-a[0])*(q[1]-a[1])-(y-a[1])*(q[0]-a[0]))/A; w2=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/A; z=a[2]+w1*(b[2]-a[2])+w2*(q[2]-a[2]); m=(w1>=0)&(w2>=0)&(w1+w2<=1)&(z>Zb[y0:y1,x0:x1]); Zb[y0:y1,x0:x1][m]=z[m]; im[y0:y1,x0:x1][m]=c
    return im
