// The page's own arithmetic in "Try it" against PyTorch (lab.json), for every pair of operations. usage: node lesson8/check_lab.mjs
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)); (0, eval)(fs.readFileSync(path.join(here, '../parts/52_js_sv_lab.js'), 'utf8'));
const L = JSON.parse(fs.readFileSync(path.join(here, 'lab.json'))), K = ['shape', 'stride', 'offset', 'pos', 'v', 'contiguous', 'shares', 'store'], pick = t => JSON.stringify(t.error ? { error: t.error } : Object.fromEntries(K.map(k => [k, t[k]]))); let n = 0, bad = 0;
if (Object.keys(L).join('|') !== SVL.OPS.join('|')) { console.log('other operations'); bad++ }
for (const a in L) for (const b in L[a]) { n++; const p = SVL.run(a, b), got = pick(p[p.length - 1]), want = pick(L[a][b]); if (got !== want) { bad++; console.log(a, '|', b, '\n page   ', got, '\n PyTorch', want) } }
console.log(n, 'cases, wrong', bad); process.exit(bad ? 1 : 0);
