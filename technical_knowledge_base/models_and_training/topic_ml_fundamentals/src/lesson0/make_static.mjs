// Writes, as plain HTML (text for the buddy, the reading-time audit and the newcomer review), from the world's one copy (world/world_draw.js, MLW):
// the place line's strip (11_strip), the eight message cards and the ninth (20_read_b_cards, 20_read_d_ninth), and the course map (20_read_v_map). Run by build.sh.
// When a lesson publishes: add its page id to LINKS and its header time to TIMES, take its old page out of 20_read_w_old.html, then rebuild.
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), src = path.join(here, '..');
vm.runInThisContext(fs.readFileSync(path.join(src, 'world/world_draw.js'), 'utf8'));
const D = globalThis.MLW, LINKS = { 1: '43e5c17b0d0d811a8c4ec4f2b3685ad8', 2: '43e5c17b0d0d81719e24dce5c50683ca', 3: '3c65c17b0d0d81a29acef722e842a29b', 4: '3c65c17b0d0d8161a72bc8c572f37d55', 5: '3c65c17b0d0d81ffb886ff30176bc6ce', 6: '43e5c17b0d0d815fa955ecaae4d8b57c', 7: '3c65c17b0d0d819f8049c255e6f206e2', 8: '3c65c17b0d0d81369e1cc38ed4e11d48', 9: '3c65c17b0d0d817080bbc90954681d09', 10: '3c65c17b0d0d81e988b5c3cb5e197f98', 11: '43e5c17b0d0d8192821ac68b442967ed', 12: '43e5c17b0d0d81d8a192c7e06d75d89b', 13: '3c65c17b0d0d818da4ded61ace6847ce', 14: '3c65c17b0d0d811db6a7d02d0ee7215c', 15: '43e5c17b0d0d8141a41dd514ecd8e047' }, TIMES = { 0: 'this page, __T0__', 1: '35 min', 2: '32 min', 3: '33 min', 4: '35 min', 5: '35 min', 6: '35 min', 7: '35 min', 8: '35 min', 9: '35 min', 10: '34 min', 11: '34 min', 12: '34 min', 13: '34 min', 14: '34 min', 15: '24 min' };
const head = fs.readFileSync(path.join(src, 'parts/10_header.html'), 'utf8'), t0 = (head.match(/Reading: (\d+) min/) || [])[1];
if (!head.includes(D.place(0))) throw new Error('10_header.html must say: ' + D.place(0));
const note = '<!-- written by src/lesson0/make_static.mjs; do not edit -->\n', put = (f, s) => fs.writeFileSync(path.join(src, 'parts', f), note + s + '\n');
put('11_strip.html', '<div id="l0-strip">' + D.strip({ lesson: 0, href: n => '#l0-part-' + n }) + '</div>');
put('20_read_b_cards.html', D.card());
put('20_read_d_ninth.html', D.card({ messages: [D.DATA.newMessages[0]], hide: 'label' }));
let m = D.courseMap({ lesson: 0, href: n => LINKS[n] && 'https://app.notion.com/p/' + LINKS[n], time: n => TIMES[n] && TIMES[n].replace('__T0__', t0 + ' min') });
let k = 0; m = m.replace(/<div class="pt/g, () => (++k <= 4 ? '<div id="l0-part-' + k + '" class="pt' : '<div id="l0-last" class="pt'));
if (k !== 5) throw new Error('expected 5 cards, got ' + k);
m = m.replace(/<a href="https:/g, '<a target="_blank" rel="noopener noreferrer" href="https:').replace(/<h4>/g, '<h3>').replace(/<\/h4>/g, '</h3>').replace(/(<\/li>|<\/p>|<\/h3>|<ol>)/g, '$1\n');
put('20_read_v_map.html', m);
