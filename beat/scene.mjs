// A small language for scenes that show what happened: a coloured square stands on a row, and what it says is where it stands.
export const COL = { r: '1 0 0', g: '0 1 0', b: '0 0 1', y: '1 1 0', m: '1 0 1', c: '0 1 1' }, BIT = { r: 1, g: 2, y: 3, b: 4, m: 5, c: 6 }, ROW = { r: 3, g: 1.5, b: 0, y: -1.5, m: -3, c: -3.6 };
const fmt = v => Array.isArray(v) ? v.join(' ') : String(v);
export const n = (t, a = {}, ...k) => `<${t}${Object.entries(a).map(([k, v]) => ` ${k}='${fmt(v)}'`).join('')}>${k.flat(9).join('')}</${t}>`;
export const square = (c, w = .35) => n('Shape', {}, n('Appearance', {}, n('Material', { diffuseColor: '0 0 0', emissiveColor: COL[c] })), n('IndexedFaceSet', { solid: 'false', coordIndex: '0 1 2 3 -1' }, n('Coordinate', { point: [-w, -w, 0, w, -w, 0, w, w, 0, -w, w, 0] })));
export const mark = (c, x = 0, d = 'W' + c) => n('Transform', { DEF: d, translation: [x, ROW[c], 0] }, square(c));
export const route = (a, b, c, d) => n('ROUTE', { fromNode: a, fromField: b, toNode: c, toField: d });
export const wrap = (...k) => `<?xml version="1.0" encoding="UTF-8"?>\n<X3D profile='Immersive' version='4.0'><head><component name='Followers' level='1'/><component name='EventUtilities' level='1'/></head><Scene>${n('NavigationInfo', { type: '"NONE"', headlight: 'false', timeOriginAtLoad: undefined }).replace(" timeOriginAtLoad='undefined'", '')}${n('Viewpoint', { position: '0 0 10', fieldOfView: '.785398' })}${k.flat(9).join('')}</Scene></X3D>`;
export const script = (d, fields, code) => `<Script DEF='${d}' directOutput='true'>${fields.map(([a, t, m, v]) => n('field', { accessType: a, type: t, name: m, ...(v !== undefined ? { value: v } : {}) })).join('')}<![CDATA[ecmascript:\n${code}\n]]></Script>`;
