/* a .glb as text that a person can compare: one thing a line, and the numbers of small accessors */
import{G}from'./glb.mjs';
const f=x=>Number.isInteger(x)?String(x):String(+x.toFixed(3));
export function text(u8){const g=G.parse(u8),j=g.j,out=[];const js=x=>JSON.stringify(x,(k,v)=>typeof v==='number'?+v.toFixed(4):v).replace(/"(\w+)":/g,'$1: ').replace(/,(?=\S)/g,', ');
 for(const k of['extensionsUsed','extensionsRequired','scene'])if(j[k]!==undefined)out.push(`${k}: ${js(j[k])}`);
 for(const k of['scenes','nodes','meshes','skins','animations','materials','textures','samplers','images','accessors','bufferViews'])(j[k]||[]).forEach((x,i)=>{const y=structuredClone(x);if(k==='accessors'){delete y.min;delete y.max;delete y.target}if(k==='bufferViews'){delete y.target;delete y.buffer}
  if(k==='images'&&y.uri)y.uri=y.uri.slice(0,30)+'...';const b=js(y);const head=`${k}[${i}]: `;
  if(k==='nodes'&&y.extensions||b.length>150&&typeof y==='object'){out.push(head+'{');for(const[q,v]of Object.entries(y)){const t=js(v);if(Array.isArray(v)&&t.length>130&&typeof v[0]==='object'){out.push(`  ${q}: [`);for(const e of v)out.push('    '+js(e));out.push('  ]')}else out.push(`  ${q}: ${t}`)}out.push('}')}else out.push(head+b);
  if(k==='accessors'){try{const r=g.read(i),rows=[];for(let a=0;a<Math.min(r.count,r.n===1?18:5);a++)rows.push(Array.from(r.v.slice(a*r.n,a*r.n+r.n),f).join(' '));out.push(`    = ${rows.join(r.n===1?' ':', ')}${r.count>rows.length?' ...':''}`)}catch{}}});
 return out.join('\n')}
