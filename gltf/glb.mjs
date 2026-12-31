/* A glTF file in the hand: read it, change it, write it. Runs in Node and in a browser, with no library. */
export const SIZE={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT2:4,MAT3:9,MAT4:16};
const CT={5120:[Int8Array,1,127,-1],5121:[Uint8Array,1,255,0],5122:[Int16Array,2,32767,-1],5123:[Uint16Array,2,65535,0],5125:[Uint32Array,4,4294967295,0],5126:[Float32Array,4,1,0]};
const GET={5120:'getInt8',5121:'getUint8',5122:'getInt16',5123:'getUint16',5125:'getUint32',5126:'getFloat32'};
const SET={5120:'setInt8',5121:'setUint8',5122:'setInt16',5123:'setUint16',5125:'setUint32',5126:'setFloat32'};
export const bytesOf=ct=>CT[ct][1];
const pad=n=>(n+3)&~3;
export class G{
 constructor(json,bin=new Uint8Array(0)){this.j=json;this.chunks=[bin];this.len=bin.length;this.pair=null;this.time=null;this.side=null}
 get bin(){if(this.chunks.length>1||this.chunks[0].length!==this.len){const o=new Uint8Array(this.len);let p=0;for(const c of this.chunks){o.set(c,p);p+=c.length}this.chunks=[o]}return this.chunks[0]}
 copy(){const g=new G(structuredClone(this.j),this.bin.slice());g.time=this.time;g.side=this.side&&this.side.slice();return g}
 list(k){return this.j[k]??=[]}
 ext(name,required=true){const u=this.list('extensionsUsed');if(!u.includes(name))u.push(name);if(required){const r=this.list('extensionsRequired');if(!r.includes(name))r.push(name)}}
 raw(u8,o={}){const at=this.len,b={buffer:0,byteOffset:at,byteLength:u8.length,...o};this.chunks.push(u8);this.len+=u8.length;const p=pad(this.len)-this.len;if(p){this.chunks.push(new Uint8Array(p));this.len+=p}this.list('bufferViews').push(b);return this.j.bufferViews.length-1}
 view(i){const b=this.j.bufferViews[i],src=b.buffer?this.side:this.bin,o=b.byteOffset||0;return{u8:src.subarray(o,o+b.byteLength),stride:b.byteStride||0}}
 /* the numbers of an accessor, as the standard says to read them: stride, offset, sparse, normalized */
 read(i,plain=false){const a=this.j.accessors[i],n=SIZE[a.type],[,w,max,lo]=CT[a.componentType],v=new Float64Array(a.count*n);
  if(a.type.startsWith('MAT')&&w<4)throw new Error('packed matrices are not read');
  if(a.bufferView!==undefined){const{u8,stride}=this.view(a.bufferView),d=new DataView(u8.buffer,u8.byteOffset,u8.byteLength),s=stride||n*w;for(let k=0;k<a.count;k++)for(let c=0;c<n;c++)v[k*n+c]=d[GET[a.componentType]]((a.byteOffset||0)+k*s+c*w,true)}
  if(a.sparse){const S=a.sparse,I=this.view(S.indices.bufferView).u8,V=this.view(S.values.bufferView).u8,di=new DataView(I.buffer,I.byteOffset,I.byteLength),dv=new DataView(V.buffer,V.byteOffset,V.byteLength),iw=CT[S.indices.componentType][1];
   for(let k=0;k<S.count;k++){const t=di[GET[S.indices.componentType]]((S.indices.byteOffset||0)+k*iw,true);for(let c=0;c<n;c++)v[t*n+c]=dv[GET[a.componentType]]((S.values.byteOffset||0)+(k*n+c)*w,true)}}
  if(a.normalized&&!plain)for(let k=0;k<v.length;k++)v[k]=lo<0?Math.max(v[k]/max,-1):v[k]/max;
  return{v,n,count:a.count,type:a.type,ct:a.componentType,normalized:!!a.normalized}}
 static pack(v,ct){const w=CT[ct][1],u=new Uint8Array(v.length*w),d=new DataView(u.buffer);for(let i=0;i<v.length;i++)d[SET[ct]](i*w,v[i],true);return u}
 /* numbers become an accessor. normalized: v holds the real numbers, and they are packed as whole ones */
 add(v,type,ct=5126,o={}){const n=SIZE[type],[,w,max]=CT[ct];if(o.normalized)v=Array.from(v,x=>Math.round(x*max));let u=G.pack(v,ct);const vert=o.target===34962,row=n*w;let stride=0;
  if(vert&&row%4){stride=pad(row);const p=new Uint8Array(v.length/n*stride);for(let k=0;k<v.length/n;k++)p.set(u.subarray(k*row,(k+1)*row),k*stride);u=p}
  const b=this.raw(u,{...(o.target?{target:o.target}:{}),...(stride?{byteStride:stride}:{})}),a={bufferView:b,componentType:ct,count:v.length/n,type};if(o.normalized)a.normalized=true;if(o.minmax)Object.assign(a,range(v,n,ct));this.list('accessors').push(a);return this.j.accessors.length-1}
 write(){const j=structuredClone(this.j);if(this.len){j.buffers??=[{}];j.buffers[0]={byteLength:this.len}}else if(!this.side)delete j.buffers;
  const t=new TextEncoder().encode(JSON.stringify(j)),tl=pad(t.length),bl=this.len?pad(this.len):0,out=new Uint8Array(12+8+tl+(bl?8+bl:0)),d=new DataView(out.buffer);
  d.setUint32(0,0x46546C67,true);d.setUint32(4,2,true);d.setUint32(8,out.length,true);d.setUint32(12,tl,true);d.setUint32(16,0x4E4F534A,true);out.fill(32,20,20+tl);out.set(t,20);
  if(bl){d.setUint32(20+tl,bl,true);d.setUint32(24+tl,0x004E4942,true);out.set(this.bin,28+tl)}return out}
 static parse(u8){const d=new DataView(u8.buffer,u8.byteOffset,u8.byteLength);
  if(d.byteLength<12||d.getUint32(0,true)!==0x46546C67){let j;try{j=JSON.parse(new TextDecoder().decode(u8))}catch{throw new Error('This is neither a .glb file nor glTF as JSON.')}
   const B=j.buffers||[];if(B.length>1||B.some(b=>!/^data:/.test(b.uri||'')))throw new Error('This .gltf keeps its data in other files. A .glb holds everything in one.');
   let bin=new Uint8Array(0);if(B[0]){bin=unb64(B[0].uri.split(',')[1]);delete B[0].uri}return new G(j,bin)}
  if(d.getUint32(4,true)!==2)throw new Error('This is a .glb of glTF '+d.getUint32(4,true)+'. Only glTF 2 is read.');
  let p=12,j=null,bin=new Uint8Array(0);while(p+8<=u8.length){const l=d.getUint32(p,true),t=d.getUint32(p+4,true),c=u8.subarray(p+8,p+8+l);if(t===0x4E4F534A)j=JSON.parse(new TextDecoder().decode(c));else if(t===0x004E4942)bin=c.slice();p+=8+pad(l)}
  if(!j)throw new Error('This .glb has no JSON part.');if((j.buffers||[]).length>1||(j.buffers||[])[0]?.uri)throw new Error('This .glb keeps data in other files.');
  const g=new G(j,bin);return g}
}
export function range(v,n,ct){const min=Array(n).fill(Infinity),max=Array(n).fill(-Infinity),f=ct===5126?Math.fround:x=>x;for(let i=0;i<v.length;i++){const c=i%n,x=f(v[i]);if(x<min[c])min[c]=x;if(x>max[c])max[c]=x}return{min,max}}
export function b64(u8){let s='';for(let i=0;i<u8.length;i+=0x8000)s+=String.fromCharCode(...u8.subarray(i,i+0x8000));return btoa(s)}
export function unb64(s){return Uint8Array.from(atob(s),c=>c.charCodeAt(0))}
/* a PNG without compression, so that the same bytes come out everywhere */
export function png(w,h,rgba){const crcT=png.t??=Array.from({length:256},(_,n)=>{for(let k=0;k<8;k++)n=n&1?0xEDB88320^n>>>1:n>>>1;return n>>>0}),crc=u=>{let c=~0;for(const b of u)c=crcT[(c^b)&255]^c>>>8;return~c>>>0};
 const raw=new Uint8Array(h*(1+w*4));for(let y=0;y<h;y++)raw.set(rgba.subarray(y*w*4,(y+1)*w*4),y*(1+w*4)+1);let a=1,b=0;for(const x of raw){a=(a+x)%65521;b=(b+a)%65521}
 const be=n=>[n>>>24,n>>>16&255,n>>>8&255,n&255],z=[0x78,1],B=65535;for(let i=0;i<raw.length||i===0;i+=B){const c=raw.subarray(i,i+B),l=c.length;z.push(i+B>=raw.length?1:0,l&255,l>>8,~l&255,~l>>8&255);for(const x of c)z.push(x)}z.push(...be((b<<16|a)>>>0));
 const ch=(t,d)=>{const u=[...t].map(c=>c.charCodeAt(0)).concat(d);return[...be(d.length),...u,...be(crc(u))]};
 return Uint8Array.from([137,80,78,71,13,10,26,10,...ch('IHDR',[...be(w),...be(h),8,6,0,0,0]),...ch('IDAT',z),...ch('IEND',[])])}
export function rng(seed){let h=2166136261;for(const c of String(seed))h=Math.imul(h^c.charCodeAt(0),16777619);h>>>=0;const f=()=>{h=h+0x6D2B79F5|0;let t=Math.imul(h^h>>>15,1|h);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 return{f,int:n=>Math.floor(f()*n),pick:a=>a[Math.floor(f()*a.length)],num:(a,b)=>Math.round((a+f()*(b-a))*100)/100,mix:a=>{a=[...a];for(let i=a.length;i-->1;){const k=Math.floor(f()*(i+1));[a[i],a[k]]=[a[k],a[i]]}return a}}}
/* rotations */
export const qmul=([a,b,c,d],[e,f,g,h])=>[d*e+a*h+b*g-c*f,d*f-a*g+b*h+c*e,d*g+a*f-b*e+c*h,d*h-a*e-b*f-c*g];
export const qaxis=(ax,t)=>{const l=Math.hypot(...ax)||1,s=Math.sin(t/2)/l;return[...ax.map(x=>x*s),Math.cos(t/2)]};
export const qmat=([x,y,z,w])=>[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]];
export const trs=n=>{const R=qmat(n.rotation||[0,0,0,1]),s=n.scale||[1,1,1],t=n.translation||[0,0,0];return[0,1,2].map(i=>[R[i][0]*s[0],R[i][1]*s[1],R[i][2]*s[2],t[i]])};
export const colmajor=m=>[m[0][0],m[1][0],m[2][0],0,m[0][1],m[1][1],m[2][1],0,m[0][2],m[1][2],m[2][2],0,m[0][3],m[1][3],m[2][3],1];
export const ofNode=n=>n.matrix?[0,1,2].map(i=>[0,1,2,3].map(k=>n.matrix[k*4+i])):trs(n);
export const mmul=(a,b)=>[0,1,2].map(i=>[0,1,2,3].map(k=>a[i][0]*b[0][k]+a[i][1]*b[1][k]+a[i][2]*b[2][k]+(k===3?a[i][3]:0)));
export const apply=(m,x,y,z,w=1)=>m.map(r=>r[0]*x+r[1]*y+r[2]*z+(w?w*r[3]:0));
export const det=m=>m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])-m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])+m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]);
export const cof=m=>[0,1,2].map(i=>[0,1,2].map(k=>{const a=(i+1)%3,b=(i+2)%3,c=(k+1)%3,d=(k+2)%3;return m[a][c]*m[b][d]-m[a][d]*m[b][c]}));
