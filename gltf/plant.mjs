/* Plant faults in three.js' GLTFLoader, one at a time, and see whether the laws notice.
   node plant.mjs prepare            pictures of the healthy engine, and the lines that the pairs reach
   node plant.mjs run PART OF N      every OFth of N planted faults
   A fault is caught when a law that the healthy engine keeps is broken. A fault that changes no picture of any file is set apart: nothing could be seen. */
import fs from'fs';import*as acorn from'acorn';import{full}from'acorn-walk';import{open}from'./run1.mjs';import{LAWS,pair}from'./laws.mjs';import{build,recipe}from'./scene.mjs';import{rng}from'./glb.mjs';
const W='plant',SRC=new URL('.',import.meta.url).pathname+'../node_modules/three/examples/jsm/loaders/GLTFLoader.js',src=fs.readFileSync(SRC,'utf8'),b64=u=>Buffer.from(u).toString('base64');fs.mkdirSync(W,{recursive:true});
const make=(from=0,to=1)=>{const out=[];for(const law of LAWS.keys())for(let s=0,k=0;s<200&&k<to;s++){const q=pair(build(recipe(law+s)),law,s);if(q&&k++>=from){out.push({law,a:b64(q.a.glb),b:b64(q.b.glb),ta:q.a.time,tb:q.b.time})}}return out};
const look=(p,P)=>p.evaluate(async P=>{const one=async(g,t)=>{try{const I=await draw(bytes(g),t);return I}catch(e){return String(e&&e.message||e)}};const a=await one(P.a,P.ta),b=await one(P.b,P.tb),ok=x=>typeof x!=='string';
 const was=async u=>{const i=new Image;i.src=u;await i.decode();const c=document.createElement('canvas');c.width=c.height=240;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(0,0,240,240)};
 let seen=0;if(P.pa)for(const[I,u]of[[a,P.pa],[b,P.pb]])seen=Math.max(seen,ok(I)?differ(I,await was(u)):9999);
 return{ea:ok(a)?'':a,eb:ok(b)?'':b,d:ok(a)&&ok(b)?differ(a,b):ok(a)===ok(b)?0:9999,seen,...(P.pa?{}:{pa:ok(a)?url(a):'',pb:ok(b)?url(b):''})}},P);
if(process.argv[2]==='prepare'){
 const p=await open('three'),all=make(),keep=[];await p.coverage.startJSCoverage();for(const q of all){const r=await look(p,q);if(r.d<16&&!r.ea&&!r.eb)keep.push({...q,pa:r.pa,pb:r.pb});else console.log('left out:',q.law,r.d,r.ea,r.eb)}
 // startJSCoverage misses what ran while loading; the loader's module code is counted from its functions
 const c=(await p.coverage.stopJSCoverage()).find(x=>/GLTFLoader/.test(x.url));fs.writeFileSync(W+'/pairs.json',JSON.stringify(keep));fs.writeFileSync(W+'/cover.json',JSON.stringify(c?.functions||null));console.log(keep.length,'pairs',c?.functions.length,'functions');await p.done()}
/* node plant.mjs again PART OF: what was seen but not caught gets three more pairs of every law */
else if(process.argv[2]==='again'){const[, , ,part,of]=process.argv,A=JSON.parse(fs.readFileSync(W+'/all.json')),mine=A.filter(f=>!f.law&&!f.stop&&f.seen>=16).filter((f,i)=>i%of==part),P=make(1,4),out=[];
 let h=await open('three');const good=new Map();for(const f of mine){const p=await open('three');await p.route('**/GLTFLoader.js',q=>q.fulfill({contentType:'text/javascript',body:src.slice(0,f.s)+f.to+src.slice(f.e)}));await p.reload();await p.waitForFunction('window.ready');
  for(const[i,q]of P.entries()){const x=await look(p,q);f.pairs++;if(x.d>=16){if(!good.has(i))good.set(i,(await look(h,q)).d);if(good.get(i)<16){f.law=q.law;f.d=x.d;break}}}await p.done();out.push(f);fs.writeFileSync(`${W}/again${part}.json`,JSON.stringify(out))}await h.done()}
else{
 const F=JSON.parse(fs.readFileSync(W+'/cover.json')),hit=new Uint8Array(src.length);const R=F.flatMap(f=>f.ranges).sort((a,b)=>(b.endOffset-b.startOffset)-(a.endOffset-a.startOffset));for(const r of R)hit.fill(r.count?1:0,r.startOffset,r.endOffset);
 const M=[],swap={'+':'-','-':'+','*':'/','/':'*','===':'!==','!==':'===','<':'<=','>':'>=','<=':'<','>=':'>','&&':'||','||':'&&','??':'&&'};
 full(acorn.parse(src,{ecmaVersion:'latest',sourceType:'module'}),n=>{if(!hit[n.start])return;const cut=(s,e,to,kind)=>M.push({s,e,to,kind});
  if((n.type==='BinaryExpression'||n.type==='LogicalExpression')&&swap[n.operator]){const s=n.left.end+src.slice(n.left.end,n.right.start).indexOf(n.operator);cut(s,s+n.operator.length,swap[n.operator],n.operator+' to '+swap[n.operator])}
  if(n.type==='Literal'&&typeof n.value==='number')cut(n.start,n.end,String(n.value===0?1:n.value===1?0:n.value+1),n.raw+' to '+(n.value===0?1:n.value===1?0:n.value+1));
  if(n.type==='Literal'&&typeof n.value==='boolean')cut(n.start,n.end,String(!n.value),n.raw+' to '+!n.value);
  if(n.type==='IfStatement')cut(n.test.start,n.test.end,'!('+src.slice(n.test.start,n.test.end)+')','condition turned round');
  if(n.type==='ExpressionStatement'&&(n.expression.type==='AssignmentExpression'||n.expression.type==='CallExpression')&&!/super/.test(src.slice(n.start,n.end)))cut(n.start,n.end,';','line left out')});
 const r=rng('faults'),L=r.mix(M),[, , ,part,of,N]=process.argv,mine=L.slice(0,+N).map((m,i)=>({...m,i})).filter(m=>m.i%of==part);if(part==0)console.log(M.length,'places for a fault');
 const P=JSON.parse(fs.readFileSync(W+'/pairs.json')),front=[];let p0=await open('three'),ctx=await p0.context().browser().newContext();const out=[];
 for(const m of mine){const at=src.slice(0,m.s).split('\n').length,bad=src.slice(0,m.s)+m.to+src.slice(m.e),p=await ctx.newPage(),res={i:m.i,s:m.s,e:m.e,to:m.to,line:at,kind:m.kind,code:src.split('\n')[at-1].trim().slice(0,140),law:null,pairs:0,seen:0};
  try{await p.route('**/GLTFLoader.js',q=>q.fulfill({contentType:'text/javascript',body:bad}));await p.goto(p0.url());await p.waitForFunction('window.ready||window.failed',null,{timeout:20000});const f=await p.evaluate('window.failed');if(f){res.stop=f.slice(0,120)}
   else{let dead=0;const order=[...P].sort((a,b)=>(front.indexOf(b.law)-front.indexOf(a.law)));for(const q of order){const x=await Promise.race([look(p,q),new Promise((_,n)=>setTimeout(()=>n(new Error('hang')),20000))]);res.pairs++;res.seen=Math.max(res.seen,x.seen);if(x.ea&&x.eb){if(++dead>=6&&dead===res.pairs){res.stop=x.ea.slice(0,120);break}}if(x.d>=16){res.law=q.law;res.d=x.d;const k=front.indexOf(q.law);if(k>=0)front.splice(k,1);front.push(q.law);break}}}
  }catch(e){res.stop='hang: '+String(e.message).slice(0,100)}if(/hang/.test(res.stop||'')){await Promise.race([p0.done().catch(()=>{}),new Promise(r=>setTimeout(r,3000))]);p0=await open('three');ctx=await p0.context().browser().newContext()}else await p.close().catch(()=>{});out.push(res);fs.writeFileSync(`${W}/part${part}.json`,JSON.stringify(out))}
 await p0.done()}
process.exit(0)
