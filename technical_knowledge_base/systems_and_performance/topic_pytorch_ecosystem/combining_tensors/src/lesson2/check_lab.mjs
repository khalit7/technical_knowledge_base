// The page's own rule in "Try it" against PyTorch (lab.json), for every pair of shapes. usage: node lesson2/check_lab.mjs
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)); (0, eval)(fs.readFileSync(path.join(here, '../parts/52_js_ct_lab.js'), 'utf8'));
const L = JSON.parse(fs.readFileSync(path.join(here, 'lab.json'))); let n = 0, bad = 0, no = 0;
if (JSON.stringify(L.shapes) !== JSON.stringify(CTL.SHAPES)) { console.log('other shapes'); bad++ }
L.shapes.forEach((a, i) => L.shapes.forEach((b, j) => { n++; const r = CTL.add(a, b), got = JSON.stringify(r.error ? { error: r.error } : { shape: r.shape }), want = JSON.stringify(L.add[i][j]); if (r.error) no++; if (got !== want) { bad++; console.log(a, b, got, want) } }));
console.log(n, 'pairs,', no, 'refused, wrong', bad); process.exit(bad ? 1 : 0);
