/* Random models. A recipe is small and plain, so that it can be shrunk; build() turns it into a glTF file. */
import{G,png,qaxis,rng}from'./glb.mjs';
const V=(...a)=>a,HUES=[[1,0,0],[0,.8,0],[.1,.3,1],[1,.8,0],[0,.8,.8],[.9,0,.9],[1,.35,0],[1,1,1]];
/* a shape is faces with corners, each corner of a face its own vertex: flat normals */
function faces(F){const p=[],n=[],t=[],i=[];for(const f of F){const u=[0,1,2].map(k=>f[1][k]-f[0][k]),v=[0,1,2].map(k=>f[2][k]-f[0][k]);let N=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];const l=Math.hypot(...N);N=N.map(x=>x/l);const b=p.length/3,U=u.map(x=>x/Math.hypot(...u)),W=[N[1]*U[2]-N[2]*U[1],N[2]*U[0]-N[0]*U[2],N[0]*U[1]-N[1]*U[0]];
 for(const q of f){p.push(...q);n.push(...N);const d=[0,1,2].map(k=>q[k]-f[0][k]);t.push(d[0]*U[0]+d[1]*U[1]+d[2]*U[2],d[0]*W[0]+d[1]*W[1]+d[2]*W[2])}for(let k=1;k<f.length-1;k++)i.push(b,b+k,b+k+1)}
 for(const c of[0,1]){let lo=1e9,hi=-1e9;for(let k=c;k<t.length;k+=2){lo=Math.min(lo,t[k]);hi=Math.max(hi,t[k])}for(let k=c;k<t.length;k+=2)t[k]=(t[k]-lo)/(hi-lo)}return{p,n,t,i}}
const prism=(ring,h)=>{const a=ring.map(([x,y])=>V(x,y,h)),b=ring.map(([x,y])=>V(x,y,-h)),n=ring.length;return[a,[...b].reverse(),...a.map((_,k)=>[b[k],b[(k+1)%n],a[(k+1)%n],a[k]])]};
const ring=(n,r=1,t=0)=>Array.from({length:n},(_,k)=>[r*Math.cos(t+k*2*Math.PI/n),r*Math.sin(t+k*2*Math.PI/n)]);
export const SHAPES={
 tile:()=>faces([[V(-1,-1,0),V(1,-1,0),V(1,1,0),V(-1,1,0)]]),
 box:()=>faces(prism([[-.8,-.6],[.8,-.6],[.8,.6],[-.8,.6]],.7)),
 tetra:()=>{const a=V(1,1,1),b=V(-1,-1,1),c=V(-1,1,-1),d=V(1,-1,-1);return faces([[a,c,b],[a,b,d],[a,d,c],[b,c,d]])},
 wedge:()=>faces(prism([[-1,-.7],[1,-.7],[-1,.8]],.5)),
 nut:()=>faces(prism(ring(6,1,.2),.35)),
 pyramid:()=>{const r=ring(5,1),t=V(0,0,1.2);return faces([[...r].reverse().map(([x,y])=>V(x,y,-.5)),...r.map((a,k)=>{const b=r[(k+1)%5];return[V(a[0],a[1],-.5),V(b[0],b[1],-.5),t]})])},
 ball:()=>{const p=[],n=[],t=[],i=[],R=8,S=12;for(let a=0;a<=R;a++)for(let b=0;b<=S;b++){const th=a/R*Math.PI,ph=b/S*2*Math.PI,q=[Math.sin(th)*Math.cos(ph),Math.cos(th),-Math.sin(th)*Math.sin(ph)];p.push(...q);n.push(...q);t.push(b/S,a/R)}
  for(let a=0;a<R;a++)for(let b=0;b<S;b++){const k=a*(S+1)+b,l=k+S+1;if(a>0)i.push(k,l,k+1);if(a<R-1)i.push(k+1,l,l+1)}return{p,n,t,i}}};
export function recipe(seed){const g=rng(seed),n=3+g.int(3),cells=g.mix([[-2.6,1.8],[0,1.8],[2.6,1.8],[-2.6,-1.8],[0,-1.8],[2.6,-1.8],[0,0]]).slice(0,n);
 return{parts:cells.map(([x,y])=>{const q={shape:g.pick(Object.keys(SHAPES)),at:[g.num(x-.4,x+.4),g.num(y-.4,y+.4),g.num(-1,1)],color:[...g.pick(HUES),1]};
  q.turn=[[g.num(-1,1),g.num(-1,1),1],g.num(-2.6,2.6)];const s=g.num(.6,1.05);q.size=g.f()<.4?[s,g.num(.5,1.1),g.num(.5,1.1)]:[s,s,s];
  if(g.f()<.3)q.under={at:[g.num(-.4,.4),g.num(-.4,.4),0],turn:[[0,0,1],g.num(-.5,.5)]};if(g.f()<.35)q.tex=1+g.int(9999);if(g.f()<.25)q.tint=1+g.int(9999);if(g.f()<.25)q.metal=g.pick([.3,.6]);if(g.f()<.2)q.glow=g.pick(HUES).map(c=>c*.5);if(g.f()<.2)q.both=true;if(g.f()<.25)q.rough=g.pick([.4,.6]);return q})}}
export function picture(seed,n=4){const g=rng('t'+seed),u=new Uint8Array(n*n*4);for(let i=0;i<n*n;i++){const c=g.pick(HUES);u.set([...c.map(x=>x>.5?255:0),255],i*4)}return u}
export function image(G_,rgba,w,h,o={}){const v=G_.raw(png(w,h,rgba));G_.list('images').push({bufferView:v,mimeType:'image/png'});G_.list('samplers').push({magFilter:9728,minFilter:9728,...o});G_.list('textures').push({source:G_.j.images.length-1,sampler:G_.j.samplers.length-1});return G_.j.textures.length-1}
export const rotated=(t)=>qaxis(t[0],t[1]);
export function build(r){const g=new G({asset:{version:'2.0'},scene:0,scenes:[{nodes:[]}],nodes:[],meshes:[],materials:[]}),j=g.j;
 for(const q of r.parts){const s=SHAPES[q.shape](),A={POSITION:g.add(s.p,'VEC3',5126,{target:34962,minmax:true}),NORMAL:g.add(s.n,'VEC3',5126,{target:34962})};
  if(q.tex||q.uv)A.TEXCOORD_0=g.add(s.t,'VEC2',5126,{target:34962});
  if(q.tint){const c=rng('c'+q.tint),v=[];for(let k=0;k<s.p.length/3;k++)v.push(...[0,1,2].map(()=>c.pick([.25,.5,1])),1);A.COLOR_0=g.add(v,'VEC4',5126,{target:34962})}
  const m={pbrMetallicRoughness:{baseColorFactor:q.color,metallicFactor:q.metal||0,roughnessFactor:q.rough||1}};if(q.tex)m.pbrMetallicRoughness.baseColorTexture={index:image(g,picture(q.tex),4,4)};if(q.glow)m.emissiveFactor=q.glow;if(q.both)m.doubleSided=true;
  j.materials.push(m);j.meshes.push({primitives:[{attributes:A,indices:g.add(s.i,'SCALAR',5123,{target:34963}),material:j.materials.length-1}]});
  const n={mesh:j.meshes.length-1,translation:[...q.at]};if(q.turn)n.rotation=rotated(q.turn);if(q.size)n.scale=[...q.size];
  if(q.under){const p={translation:q.under.at,rotation:rotated(q.under.turn),children:[j.nodes.length]};j.nodes.push(n,p)}else j.nodes.push(n);j.scenes[0].nodes.push(j.nodes.length-1)}
 return g}
/* smaller recipes, for the shrinker */
export function*smaller(r){for(let i=0;i<r.parts.length;i++){if(r.parts.length>1)yield{parts:r.parts.filter((_,k)=>k!==i)};const q=r.parts[i],w=x=>({parts:r.parts.map((p,k)=>k===i?x:p)});
 for(const k of['under','tex','tint','metal','glow','both','rough','size','turn'])if(q[k]!==undefined){const x={...q};delete x[k];yield w(x)}
 if(q.shape!=='tile')yield w({...q,shape:'tile'});if(q.shape!=='tile'&&q.shape!=='box')yield w({...q,shape:'box'});if(q.color.join()!=='1,0.8,0,1')yield w({...q,color:[1,.8,0,1]});if(q.at.some(x=>x))yield w({...q,at:[0,0,0]})}}
export const weigh=r=>r.parts.reduce((s,q)=>s+100+Object.keys(q).length*10+({tile:0,box:5}[q.shape]??8)+(q.at.some(x=>x)?2:0)+(q.color.join()==='1,0.8,0,1'?0:1),0);
