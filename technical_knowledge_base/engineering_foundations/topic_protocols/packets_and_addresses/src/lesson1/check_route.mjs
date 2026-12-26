// The live box against Linux: the same winning line for every case in out/lines.json (nine example addresses, 200 random tables).  node lesson1/check_route.mjs
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)); (0, eval)(fs.readFileSync(here + '/../parts/45_js_pk_route.js', 'utf8'));
let bad = 0, several = 0, none = 0; const L = JSON.parse(fs.readFileSync(here + '/out/lines.json', 'utf8'));
for (const c of L) { const r = PKR.route(c.table, c.address), w = r.err ? r.err : r.win < 0 ? null : r.win; if (w !== c.win) { bad++; console.log('differs', c, w) } if (!r.err) { several += r.rows.filter(x => x.fits).length > 1; none += r.win < 0 } }
console.log(`${L.length} cases (${L.filter(c => c.kind === 'random').length} random), ${several} with more than one fitting line, ${none} with none, different from Linux: ${bad}`); process.exit(bad ? 1 : 0);
