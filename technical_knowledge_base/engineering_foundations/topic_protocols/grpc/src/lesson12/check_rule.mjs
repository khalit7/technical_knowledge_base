// The live box's rule (45_js_h12_rule.js) against the protobuf library: 1,500 random messages, the bytes and what the other contract reads.  node lesson12/check_rule.mjs
import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), m = { exports: {} }; new Function('module', fs.readFileSync(path.join(here, '../parts/45_js_h12_rule.js'), 'utf8'))(m);
const R = m.exports, B = JSON.parse(fs.readFileSync(path.join(here, 'out/box.json'))); let bad = 0;
for (const [text, value, field, hex, t2, max] of B) { const b = R.flat(R.write(text, field, value)), h = b.map(x => x.toString(16).padStart(2, '0')).join(''), r = R.read(b); if (h !== hex || r.text !== t2 || r.max_pieces !== max) { bad++; if (bad < 5) console.log('differs', JSON.stringify([text, value, field, hex, h, r, max])) } }
console.log(B.length, 'messages, problems', bad); process.exit(bad ? 1 : 0);
