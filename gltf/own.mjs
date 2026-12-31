/* A file that somebody brings: read it, bring it before the camera, and list the laws that have a place in it. */
import{G,mmul,ofNode,apply,colmajor,qmul,qaxis,rng}from'./glb.mjs';import{LAWS,pair}from'./laws.mjs';
const text=u=>new TextDecoder().decode(u),last=s=>decodeURIComponent(s).split(/[\\/]/).pop().toLowerCase();
/* files: [{name, bytes}], one .glb, or one .gltf with what it names */
export function gather(files){
 const main=files.find(f=>/\.glb$/i.test(f.name))||files.find(f=>/\.gltf$/i.test(f.name))||files.find(f=>f.bytes[0]===0x67&&f.bytes[1]===0x6c);
 if(!main)throw new Error('There is no .glb or .gltf file among these.');
 if(main.bytes[0]===0x67)return{g:G.parse(main.bytes),name:main.name};
 let j;try{j=JSON.parse(text(main.bytes))}catch{throw new Error(main.name+' is not glTF: its text is not JSON.')}
 if(!/^2/.test(j.asset?.version||''))throw new Error(main.name+' is glTF '+(j.asset?.version||'of no version')+'. Only glTF 2 is read.');
 const g=new G(j),at=[],lost=[],get=uri=>{if(/^data:/.test(uri))return Uint8Array.from(atob(uri.slice(uri.indexOf(',')+1)),c=>c.charCodeAt(0));const f=files.find(f=>last(f.name)===last(uri));if(!f)lost.push(last(uri));return f?.bytes};
 for(const b of j.buffers||[]){const u=b.uri?get(b.uri):null;at.push(g.len);if(u){const p=(u.length+3)&~3,q=new Uint8Array(p);q.set(u);g.chunks.push(q);g.len+=p}}
 for(const v of j.bufferViews||[]){v.byteOffset=(v.byteOffset||0)+at[v.buffer||0];v.buffer=0}
 for(const i of j.images||[])if(i.uri){const u=get(i.uri);if(!u)continue;i.mimeType??=u[0]===0x89?'image/png':u[0]===0xff?'image/jpeg':'image/webp';delete i.uri;i.bufferView=g.raw(u)}
 if(lost.length)throw new Error(main.name+' also needs '+[...new Set(lost)].slice(0,4).join(', ')+'. Choose all of its files together.');
 if(j.buffers)j.buffers=[{}];return{g,name:main.name}}
/* why a file can't be tested, or '' */
export function refuse(g){const j=g.j,r=j.extensionsRequired||[],bad=r.find(e=>/draco|meshopt|gaussian/i.test(e));
 if(bad)return'Its data is compressed with '+bad+'. Save it without compression and bring it again.';
 if(!(j.meshes||[]).length||!(j.scenes||[]).length)return'It has no scene with a mesh in it.';
 let n=0;for(const M of j.meshes)for(const p of M.primitives)n+=j.accessors[p.attributes.POSITION]?.count||0;
 return n>400000?`It has ${n.toLocaleString('en-US')} points. The check takes files of up to 400,000.`:''}
/* the box that the scene fills, skins at the pose of the nodes */
export function bounds(g){const j=g.j,W=[],lo=[1/0,1/0,1/0],hi=[-1/0,-1/0,-1/0],one=[[1,0,0,0],[0,1,0,0],[0,0,1,0]],go=(i,m,d)=>{if(d>99)return;W[i]=mmul(m,ofNode(j.nodes[i]));for(const c of j.nodes[i].children||[])go(c,W[i],d+1)};
 for(const i of j.scenes[j.scene??0]?.nodes||[])go(i,one,0);
 W.forEach((w,i)=>{const n=j.nodes[i];if(n.mesh===undefined)return;let S=null;if(n.skin!==undefined){const k=j.skins[n.skin],B=k.inverseBindMatrices!==undefined?g.read(k.inverseBindMatrices).v:null;S=k.joints.map((q,a)=>W[q]?mmul(W[q],B?[0,1,2].map(r=>[0,1,2,3].map(c=>B[a*16+c*4+r])):one):w)}
  for(const p of j.meshes[n.mesh].primitives){const a=p.attributes;if(a.POSITION===undefined)continue;const P=g.read(a.POSITION),J=S&&a.JOINTS_0!==undefined?g.read(a.JOINTS_0).v:null,U=J&&g.read(a.WEIGHTS_0).v,step=Math.max(1,Math.floor(P.count/20000));
   for(let k=0;k<P.count;k+=step){const x=P.v[k*3],y=P.v[k*3+1],z=P.v[k*3+2];let q=[0,0,0];if(J)for(let c=0;c<4;c++){const u=U[k*4+c];if(u){const t=apply(S[J[k*4+c]],x,y,z);q=q.map((v,e)=>v+u*t[e])}}else q=apply(w,x,y,z);for(let e=0;e<3;e++){if(q[e]<lo[e])lo[e]=q[e];if(q[e]>hi[e])hi[e]=q[e]}}}});
 return isFinite(lo[0])?{lo,hi}:null}
/* a node above everything, which puts the scene before the camera that every engine has: at 0 0 12, 45 degrees */
export function fit(g,yaw=.6,pitch=.24){const j=g.j,s=j.scenes[j.scene??0];let b=bounds(g);if(!b)throw new Error('Nothing in this scene can be drawn.');
 const mid=b=>[0,1,2].map(i=>(b.lo[i]+b.hi[i])/2),q=qmul(qaxis([1,0,0],pitch),qaxis([0,1,0],yaw));
 j.nodes.push({translation:mid(b).map(x=>-x),children:s.nodes});j.nodes.push({rotation:q,children:[j.nodes.length-1]});s.nodes=[j.nodes.length-1];
 b=bounds(g);const h=[0,1,2].map(i=>(b.hi[i]-b.lo[i])/2),w=Math.max(h[0],h[1])||1,k=54/(12*w+4.5*h[2]),n=j.nodes[s.nodes[0]];n.scale=[k,k,k];n.translation=mid(b).map(x=>-x*k);return g}
/* laws that change nothing but the second file can follow one another */
export const same=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
export function chain(base,n,seed,names=[...LAWS.keys()],skip=()=>false){const r=rng('chain'+seed),out=[];let g=base,at=base.write();
 for(let k=0;k<n*30&&out.length<n;k++){const law=r.pick(names);if(LAWS.get(law).time||skip(law))continue;let q;try{q=pair(g,law,seed*1000+k)}catch{continue}if(!q||!same(q.a.glb,at)||same(q.b.glb,at))continue;at=q.b.glb;g=G.parse(at);out.push({law,glb:at})}return out}
export function pairs(base,seed=0,names=[...LAWS.keys()]){const out=[];for(const law of names){let q=null;try{q=pair(base,law,seed)}catch(e){out.push({law,err:String(e.message||e)});continue}if(q)out.push({law,...q})}return out}
