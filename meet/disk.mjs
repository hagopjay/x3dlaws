// A folder as a Map of path to bytes.
import fs from 'fs'; import path from 'path';
export const all = (D, pre = '') => { const F = new Map(); (function go(d) { for (const e of fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => a.name < b.name ? -1 : 1)) { const p = path.join(d, e.name), r = pre + path.relative(D, p); if (e.isDirectory()) go(p); else F.set(r, new Uint8Array(fs.readFileSync(p))); } })(D); return F; };
export const same = (g, F) => { let ok = 0; const bad = []; for (const [p, v] of F) Buffer.compare(Buffer.from(g.get(p) || []), Buffer.from(v)) === 0 ? ok++ : bad.push(p); return { ok, bad }; };
