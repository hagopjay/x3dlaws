/* Your own model against the laws: node gltf/model.mjs MODEL.glb [three,babylon,...] [--row] [--seed 1]
   --law NAME keeps to some laws. Each engine draws the model as every law rewrites it. --row applies 30 laws one after another and compares each step with the first picture.
   The exit code is 1 when a law is broken. */
import fs from'fs';import path from'path';import{parseArgs}from'util';import{open}from'./run1.mjs';import{gather,refuse,fit,chain}from'./own.mjs';import{G}from'./glb.mjs';import{LAWS,pair}from'./laws.mjs';
const{values:o,positionals:[file,list]}=parseArgs({allowPositionals:true,options:{law:{type:'string',multiple:true},row:{type:'boolean'},seed:{type:'string',default:'1'}}});if(!file){console.log('node gltf/model.mjs MODEL.glb [three,babylon,playcanvas,khronos,filament,cesium,xite] [--row] [--seed 1]');process.exit(2)}
const dir=path.dirname(file),read=f=>({name:path.basename(f),bytes:new Uint8Array(fs.readFileSync(f))}),files=[read(file)];
if(/\.gltf$/i.test(file)){const j=JSON.parse(fs.readFileSync(file,'utf8'));for(const x of[...j.buffers||[],...j.images||[]])if(x.uri&&!x.uri.startsWith('data:'))files.push({name:decodeURIComponent(x.uri),bytes:new Uint8Array(fs.readFileSync(path.join(dir,decodeURIComponent(x.uri))))})}
const{g:raw}=gather(files),no=refuse(raw);if(no){console.log(no);process.exit(2)}const g=G.parse(fit(raw).write()),base=g.write(),seed=+o.seed,b64=u=>Buffer.from(u).toString('base64');
const L=o.row?chain(g,30,seed).map(c=>({law:c.law,make:()=>({a:{glb:base,time:null},b:{glb:c.glb,time:null}})})):[...LAWS.keys()].filter(n=>{if(o.law&&!o.law.includes(n))return false;try{return!!pair(g,n,seed)}catch{return false}}).map(n=>({law:n,make:()=>pair(g,n,seed)}));
console.log(`${path.basename(file)}: ${o.row?L.length+' rewrites in a row':L.length+' of '+LAWS.size+' laws fit'}`);let broken=0;
for(const e of(list||'three,babylon,playcanvas,khronos,filament,xite').split(',')){const p=await open(e,320);let kept=0;const bad=[],refused=[];
 for(const l of L){if(e==='xite'&&LAWS.get(l.law).time||e==='filament'&&/^(second scene|left over)$/.test(l.law))continue;const q=l.make(),r=await p.evaluate(async([A,ta,B,tb])=>{let a,b,ea='',eb='';try{a=await draw(bytes(A),ta)}catch(x){ea=String(x&&x.message||x)}try{b=await draw(bytes(B),tb)}catch(x){eb=String(x&&x.message||x)}return{d:a&&b?differ(a,b):null,ea,eb}},[b64(q.a.glb),q.a.time,b64(q.b.glb),q.b.time]);
  if(r.d===null){if(r.ea&&r.eb||LAWS.get(l.law).ext)refused.push(l.law);else bad.push(`${l.law} (${(r.ea||r.eb).slice(0,80)})`)}else if(r.d>=24)bad.push(`${l.law} (${r.d} pixels)`);else kept++;if(o.row&&bad.length)break}
 console.log(`${(await p.evaluate('window.version')).padEnd(34)} ${kept} kept${refused.length?`, ${refused.length} refused`:''}${bad.length?`, ${bad.length} broken: ${bad.join('; ')}`:''}`);broken+=bad.length;await p.done()}
process.exit(broken?1:0)
