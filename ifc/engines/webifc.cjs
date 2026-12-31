// web-ifc by That Open: triangles come in one block per colour, y up, so they are turned back
const W = require(process.env.IFC_JS + '/node_modules/web-ifc'), fs = require('fs');
(async () => {
  const api = new W.IfcAPI(); await api.Init(); api.SetLogLevel(6); const rl = require('readline').createInterface({ input: process.stdin });
  for await (const l of rl) {
    const q = JSON.parse(l); let r; try {
      const m = api.OpenModel(new Uint8Array(fs.readFileSync(q.path)), { COORDINATE_TO_ORIGIN: false, CIRCLE_SEGMENTS: 128 }), els = {};
      if (m < 0) throw Error('not opened');
      api.StreamAllMeshes(m, F => { const g = api.GetLine(m, F.expressID).GlobalId?.value; if (!q.guids.includes(g)) return; const o = els[g] ||= [[], []];
        for (let i = 0; i < F.geometries.size(); i++) { const p = F.geometries.get(i), G = api.GetGeometry(m, p.geometryExpressID), V = api.GetVertexArray(G.GetVertexData(), G.GetVertexDataSize()), I = api.GetIndexArray(G.GetIndexData(), G.GetIndexDataSize()), T = p.flatTransformation, b = o[0].length / 3; for (let k = 0; k < V.length; k += 6) { const [x, y, z] = [0, 1, 2].map(j => T[j] * V[k] + T[4 + j] * V[k + 1] + T[8 + j] * V[k + 2] + T[12 + j]); o[0].push(x, -z, y); } for (const k of I) o[1].push(b + k); } });
      api.CloseModel(m); r = { els };
    } catch (e) { r = { fail: String(e).slice(-300) }; }
    process.stdout.write(JSON.stringify(r) + '\n');
  }
})();
