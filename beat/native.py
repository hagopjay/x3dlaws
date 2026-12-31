# native.py wgpu|castle IN.json OUT.json : the same tapes from the two engines that are not in a browser. Their clock begins at 0.
import json,re,sys,os,subprocess,tempfile,glob
from concurrent.futures import ThreadPoolExecutor
import numpy as np; from PIL import Image
eng,IN,OUT=sys.argv[1:4]; J=json.load(open(IN)); d=tempfile.mkdtemp(prefix='beat-'); V=os.environ.get('X3D_VIEW','x3d-view'); BASE={'wgpu':40,'castle':120}[eng]; PRE=12
def scene(x,off,z=0): return re.sub(r'@([-\d.]+)@',lambda m:'%.6f'%(float(m[1])+BASE+z-off),x)
def wgpu(k,x):
    f=f'{d}/{k}.x3d'; open(f,'w').write(scene(x['xml'],J['off'],1e9)); dt=J['dt']*1000; x3=x['xml']; colours={'1 0 0':1,'0 1 0':2,'0 0 1':4}
    marks={m[1]:colours[m[2]] for m in re.finditer(r"<Transform DEF='(W\w+|D)'[^>]*>(?:<Transform[^>]*>)?<Shape><Appearance><Material diffuseColor='0 0 0' emissiveColor='([^']+)'",x3)}
    lamps={m[1]:(colours[m[3]],[float(t) for t in re.findall(r"<Transform translation='([-\d.]+) ",m[2].split('</Switch>')[0])]) for m in re.finditer(r"<Switch DEF='(V\w)'[^>]*>((?:(?!</Switch>).)*?emissiveColor='([^']+)'.*?)</Switch>",x3)}
    ptr=[{'id':f'{s}:{i}','kind':'vis','def':s,'field':'whichChoice','eq':i,'childVisible':True} for s,(c,xs) in lamps.items() for i in range(len(xs))]
    a=[V,'behaviour',f,'--dt-ms',str(dt),'--dur-ms',str(BASE*1000+dt*J['n']+1)]
    if marks:a+=['--targets',','.join(marks)]
    if ptr:a+=['--ptr',json.dumps(ptr)]
    if x.get('acts'): a+=['--click','B@%d'%(BASE*1000+863)]
    r=subprocess.run(a,capture_output=True,text=True,timeout=30)
    if r.returncode: return None,r.stderr[-200:]
    o=json.loads(r.stdout); t=[]
    if 'ProtoInstance' in x3 and not marks: return None,'the recorder cannot see inside a prototype'
    still={m[1]:[float(v) for v in m[2].split()] for m in re.finditer(r"<Transform DEF='(W\w+)' translation='([^']+)'",x3) if m[1] in o['missing']}   # a square that no event reaches stands where the file puts it
    i0=round(BASE*1000/dt)
    for s in o['samples'][i0:i0+J['n']+1]:
        fr=[None]*8
        for m,c in marks.items():
            if m in still: fr[c]=still[m][:2]+[0]
            if m in s and m!='W2': fr[c]=[round(s[m]['translation'][0],3),round(s[m]['translation'][1],3),0]
        for q,(c,xs) in lamps.items():
            p=s
            for i,v in enumerate(xs):
                z=p.get(f'ptr:{q}:{i}'); z=z.get('v',z.get('value')) if isinstance(z,dict) else z
                z=z[0] if isinstance(z,list) else z
                if z in(True,1): fr[c]=[v,0,0]
        t.append(fr)
    return t,json.dumps(o['report']) if any(o['report'].values()) else None
def castle(k,x):
    f=f'{d}/{k}.x3d'; open(f,'w').write(scene(x['xml'],0).replace("type='\"NONE\"'","type='\"NONE\"' timeOriginAtLoad='true'")); p=f'{d}/{k}@counter(4).png'
    try: r=subprocess.run(['view3dscene',f,'--geometry','240x240','--screenshot-range',str(BASE+J['off']-PRE*J['dt']),str(J['dt']),str(J['n']+1+PRE),p],capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired: return None,'no answer'
    t=[]
    for g in sorted(glob.glob(f'{d}/{k}[0-9][0-9][0-9][0-9].png')):
        a=np.asarray(Image.open(g).convert('RGB'))>110; c=a[...,0]+2*a[...,1]+4*a[...,2]; fr=[None]*8
        for i in range(1,7):
            ys,xs=np.nonzero(c==i)
            if len(xs)>30: fr[i]=[round(float((xs.mean()+.5-120)/28.97),3),round(float((119.5-ys.mean())/28.97),3),len(xs)]
        t.append(fr); os.remove(g)
    return t[PRE:] or None,(r.stdout+r.stderr)[-300:] or None
out={'engine':{'wgpu':'x3d.wgpu','castle':'view3dscene 4.2.0'}[eng],'tapes':{},'logs':{}}
S={k:x for k,x in J['scenes'].items() if not x.get('acts') or (eng=='wgpu' and k=='G1a')}
with ThreadPoolExecutor(2) as ex:
    for k,(t,l) in zip(S,ex.map(lambda q:globals()[eng](*q),S.items())):
        out['tapes'][k]=t
        if l: out['logs'][k]=[l]
json.dump(out,open(OUT,'w'),separators=(',',':')); print(eng,len(S),'scenes')
