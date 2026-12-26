// The live box's rule (45_js_h14_rule.js) against Python's hmac on 1,000 random messages, and against the message recorded in the world.  node lesson14/check_rule.mjs
import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), m = { exports: {} }; new Function('module', fs.readFileSync(path.join(here, '../parts/45_js_h14_rule.js'), 'utf8'))(m);
const R = m.exports, J = n => JSON.parse(fs.readFileSync(path.join(here, `out/${n}.json`))), S = 'whsec_demo/webhook/secret/not/a/real/one/1'; let bad = 0;
for (const [n, t, b, k, s] of J('box')) if (R.mark(n, t, b, k) !== s) { bad++; if (bad < 4) console.log('differs', JSON.stringify([n, t, b, k])) }
const p = J('post').post, h = n => p.match(new RegExp('^' + n + ': (.*)$', 'mi'))[1], body = p.split('\n\n')[1].trimEnd(); if (R.mark(h('webhook-id'), h('webhook-timestamp'), body, S) !== h('webhook-signature')) { bad++; console.log('the recorded message differs') }
const now = 1e9, ok = R.mark('a', now, body, S), go = (o, seen = []) => R.receive({ number: 'a', time: now, body, mark: ok, ...o }, now, S, seen);
const W = [[go({}), 200, true], [go({}, ['a']), 200, false], [go({ body: body + ' ' }), 401, false], [go({ time: now - 600, mark: R.mark('a', now - 600, body, S) }), 401, false], [go({ number: 'b' }), 401, false]]; W.forEach(([r, s, f], i) => { if (r.status !== s || r.fresh !== f) { bad++; console.log('receiver, case', i + 1) } });
console.log('1,000 messages, one recorded, 5 receiver cases; problems', bad); process.exit(bad ? 1 : 0);
