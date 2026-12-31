// node make.mjs OUTDIR : writes the scenes of all laws, at 10 and at 25 frames a second, for the recorders
import fs from 'fs'; import { LAWS } from './laws.mjs'; const o = process.argv[2], N = 40; fs.mkdirSync(o, { recursive: true });
// node make.mjs OUTDIR A1,B2 : only those laws
const only = process.argv[3]?.split(',');
const S = {}, F = {}; for (const l of LAWS) { if (only && !only.includes(l.id)) continue; S[l.id + 'a'] = { xml: l.a, acts: l.acts }; if (l.b) S[l.id + 'b'] = { xml: l.b }; F[l.id + 'a'] = { xml: l.a, acts: l.acts?.map(([k, ...r]) => [k * 4 - 2, ...r]) }; }
fs.writeFileSync(o + '/slow.json', JSON.stringify({ dt: .1, off: .037, n: N, scenes: S })); fs.writeFileSync(o + '/fast.json', JSON.stringify({ dt: .025, off: .037, n: N * 4, scenes: F })); console.log(LAWS.length, 'laws', Object.keys(S).length, 'scenes');
