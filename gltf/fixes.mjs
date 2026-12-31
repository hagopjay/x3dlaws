/* A repair for each find, tried on the engine itself: node fixes.mjs [engine ...]. The build that people get is read, the lines are changed on the way to the browser, and the laws are run again. */
import fs from'fs';import{open}from'./run1.mjs';import{LAWS,pair}from'./laws.mjs';import{build,recipe}from'./scene.mjs';const H=new URL('.',import.meta.url).pathname,N=H+'../node_modules/';
export const FIX={
 three:{file:N+'three/examples/jsm/loaders/GLTFLoader.js',at:'**/GLTFLoader.js',laws:['sparse with steps','sparse','sparse from nothing','wide steps','one buffer view'],edits:[
  ['bufferAttribute = new BufferAttribute( bufferAttribute.array.slice(), bufferAttribute.itemSize, bufferAttribute.normalized );','bufferAttribute = bufferAttribute.isInterleavedBufferAttribute ? bufferAttribute.clone() : new BufferAttribute( bufferAttribute.array.slice(), bufferAttribute.itemSize, bufferAttribute.normalized );']]},
 khronos:{file:H+'lib/khronos/gltf-viewer.module.js',at:'**/gltf-viewer.module.js',laws:['sparse with steps','sparse','sparse from nothing','sparse morph','skinned mesh stays','one bone','bind pose','shared weight'],edits:[
  ['if (this.sparse !== void 0) this.applySparse(gltf, this.typedView);','if (this.sparse !== void 0) { this.typedView = this.typedView.slice(); this.applySparse(gltf, this.typedView, (this.bufferView !== void 0 && gltf.bufferViews[this.bufferView].byteStride / this.getComponentSize(this.componentType)) || this.getComponentCount(this.type)); }'],
  ['applySparse(gltf, view) {','applySparse(gltf, view, step = this.getComponentCount(this.type)) {'],
  ['view[indicesTypedView[i] * valuesComponentCount + k]','view[indicesTypedView[i] * step + k]'],
  ['#ifdef USE_SKINNING\\nvec4 pos = getPosition();\\n#else','#ifdef USE_SKINNING\\nvec4 pos = getPosition();\\nmodelMatrix = mat4(1.0);\\nnormalMatrix = mat4(1.0);\\n#else']]},
 playcanvas:{file:N+'playcanvas/build/playcanvas.mjs',at:'**/playcanvas.js',laws:['sparse with steps','sparse','weights of the node','morph all the way','transform picks the coordinates','second coordinates','one picture, two transforms','colour or strength','two half lamps','steady turn','short way round','between two keys'],edits:[
  [/const stride = bufferView && bufferView\.hasOwnProperty\(["']byteStride["']\) \? bufferView\.byteStride : size;/,'const stride = !accessor.sparse && bufferView && bufferView.hasOwnProperty("byteStride") ? bufferView.byteStride : size;'],
  ['meshInstance.morphInstance = new MorphInstance(mesh.morph);\n\t\t\t}\n\t\t\tif (gltfNode','meshInstance.morphInstance = new MorphInstance(mesh.morph);\n\t\t\t\tgltfNode.weights?.forEach((w, i) => meshInstance.morphInstance.setWeight(i, w));\n\t\t\t}\n\t\t\tif (gltfNode'],
  ['const texCoord = source.texCoord;','const texCoord = source.extensions?.KHR_texture_transform?.texCoord ?? source.texCoord;'],
  [/color: gltfLight\.hasOwnProperty\(["']color["']\) \? new Color\(gltfLight\.color\)/,'color: gltfLight.hasOwnProperty("color") ? new Color(gltfLight.color).gamma()'],
  [/case INTERPOLATION_LINEAR:\n(\s*)for/,'case INTERPOLATION_LINEAR:\n$1if (comp === 4) { const q = new Quat().slerp(new Quat(data2[idx0], data2[idx0 + 1], data2[idx0 + 2], data2[idx0 + 3]), new Quat(data2[idx1], data2[idx1 + 1], data2[idx1 + 2], data2[idx1 + 3]), t); result[0] = q.x; result[1] = q.y; result[2] = q.z; result[3] = q.w; break; }\n$1for']]},
 xite:{file:H+'lib/xite/x_ite.mjs',at:'**/x_ite.min.mjs',laws:['sparse from nothing','sparse morph','sparse','no material','defaults of a material'],edits:[
  [/array\s*=\s*new TypedArray \(bufferView \.getBuffer \(accessor \.componentType\), byteOffset, length\);/,'array = accessor .bufferView === undefined ? new TypedArray (components * count) : new TypedArray (bufferView .getBuffer (accessor .componentType), byteOffset, length);'],
  [/stride\s*=\s*byteStride \? byteStride \/ TypedArray \.BYTES_PER_ELEMENT : components,/,'stride = byteStride && accessor .bufferView !== undefined ? byteStride / TypedArray .BYTES_PER_ELEMENT : components,'],
  [/materialNode\s*\._metallic\s*= 0;/,'']]},
 cesium:{file:N+'cesium/Build/CesiumUnminified/Cesium.js',at:'**/Cesium.js',laws:['small quaternions','opposite quaternion','steady turn','mirror','mirrored shape','two sides','no normals'],edits:[
  ['material4.unlit || !hasNormals ||','material4.unlit || !hasNormals && primitive.primitiveType !== 4 ||'],
  [/if \(czm_backFacing\(\)\) \{/g,'if (czm_backFacing() != (determinant(mat3(czm_modelView)) < 0.0)) {'],
  ['#elif defined(HAS_NORMALS)\\n        material.normalEC = computeNormal(attributes);\\n','#elif defined(HAS_NORMALS)\\n        material.normalEC = computeNormal(attributes);\\n    #else\\n        material.normalEC = normalize(cross(dFdx(attributes.positionEC), dFdy(attributes.positionEC)));\\n'],
  ['#if defined(LIGHTING_PBR) && defined(HAS_NORMALS)','#if defined(LIGHTING_PBR)'],
  ['#ifdef LIGHTING_PBR\\n        #ifdef HAS_NORMALS','#ifdef LIGHTING_PBR\\n        #if 1'],
  [/loadAccessorValues\(accessor, typedArray, values, useQuaternion\);/,'loadAccessorValues(accessor, accessor.normalized ? Float32Array.from(typedArray, (x) => Math.max(x / {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}[accessor.componentType], -1)) : typedArray, values, useQuaternion);']]}};
/* which edits belong to which find, and what they change */
export const OF={g3:[0],g4:[0,1,2],g2:[3],g5:[0],g10:[1],g12:[2],g15:[3],g17:[4],g11:[0,1],g14:[2],g16:[0,2,3,4],g7:[1],g9:[5]};
export const lines=(id,e)=>{const src=fs.readFileSync(FIX[e].file,'utf8'),tidy=t=>t.replace(/\\n/g,'\n').replace(/^\s*\n/,'').split('\n').map(l=>l.replace(/\s+$/,'').replace(/^\s+/,m=>' '.repeat(Math.min(8,m.replace(/\t/g,'  ').length)))).join('\n').trim();
 return OF[id].map(i=>{const[a,b]=FIX[e].edits[i],m=typeof a==='string'?a:src.match(new RegExp(a.source))[0];return[tidy(m),tidy(typeof a==='string'?b:m.replace(new RegExp(a.source),b))]})};
export const mended=e=>{const F=FIX[e];let s=fs.readFileSync(F.file,'utf8');for(const[a,b]of F.edits){const n=typeof a==='string'?s.split(a).length-1:(s.match(new RegExp(a.source,'g'))||[]).length;if(!n){console.log(e,'NOT FOUND:',String(a).slice(0,80));continue}s=s.replace(a,typeof b==='string'&&typeof a==='string'?()=>b:b)}return s};
const go=async e=>{const F=FIX[e],s=mended(e);
 const b64=u=>Buffer.from(u).toString('base64');for(const fixed of[false,true]){const p=await open(e);if(fixed){await p.route(F.at,r=>r.fulfill({contentType:'text/javascript',body:s}));await p.reload();await p.waitForFunction('window.ready||window.failed',null,{timeout:60000});const f=await p.evaluate('window.failed');if(f)console.log(e,'FAILED',f.slice(0,300))}
  const bad=[];let n=0;for(const law of F.laws){if(!LAWS.has(law)||e==='xite'&&LAWS.get(law).time)continue;const D=[];for(let q=0;q<200&&D.length<4;q++){const P=pair(build(recipe(law+q)),law,q);if(!P)continue;n++;D.push(await p.evaluate(async([A,ta,B,tb])=>{try{return differ(await draw(bytes(A),ta),await draw(bytes(B),tb))}catch(x){return'error'}},[b64(P.a.glb),P.a.time,b64(P.b.glb),P.b.time]))}if(D.some(d=>d==='error'||d>=16))bad.push(law+' '+D)}
  console.log(e,fixed?'repaired':'as found',n,'pairs; broken:',bad.join('; ')||'none');await p.done()}};
if(process.argv[1]?.endsWith('fixes.mjs')){await Promise.all((process.argv.slice(2).length?process.argv.slice(2):Object.keys(FIX)).map(go));process.exit(0)}
