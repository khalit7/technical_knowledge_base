// Writes the course strip and the course map as plain HTML (so they are text for the buddy, the reading-time audit and the newcomer review),
// from the world's one copy of the course (world/world_draw.js, MWD.COURSE). Run by build.sh.
// When a lesson publishes: add its page id to LINKS and its header time to TIMES, then rebuild.
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), src = path.join(here, '..');
vm.runInThisContext(fs.readFileSync(path.join(src, 'world/world_draw.js'), 'utf8'));
const D = globalThis.MWD, LINKS = { 1: '43e5c17b0d0d81319bf8c4dcb308ff6f', 2: '43e5c17b0d0d81fda44addf0b5dee0b2', 3: '43e5c17b0d0d8141a8fdf05fd620dd38', 4: '43e5c17b0d0d81c1afe3cc9cd94a5851', 5: '3f05c17b0d0d817e9892e01088179c93', 6: '43e5c17b0d0d81a982d2cb7550f5ceae', 7: '43e5c17b0d0d81129126fcd5c0587d0f', 8: '43e5c17b0d0d81eabd09d5fbd321c19a', 9: '3c65c17b0d0d81d89c26e1dab2fcb701', 10: '3c65c17b0d0d81eb8b49ed6a0f897f3b', 11: '43e5c17b0d0d814ca2c6f92d7bd9a7aa', 12: '3c65c17b0d0d815f9a47d613409b5a0c', 13: '43e5c17b0d0d8123b68eefea3b3a1314', 14: '3c65c17b0d0d81c6baf3f778a62e14e5', 15: '43e5c17b0d0d8182a9ead034b26bef17', 16: '3f05c17b0d0d810f896cf688ce9aed1b', 17: '43e5c17b0d0d81a395bfe4bafb4ef184', 18: '3f05c17b0d0d81d6af0be4a9a2edba8d', 19: '43e5c17b0d0d81d9b6eef300ebb6e395', 20: '43e5c17b0d0d811eb643e2853fa51604' }, TIMES = { 0: 'this page, __T0__', 1: '34 min', 2: '30 min', 3: '35 min', 4: '35 min', 5: '35 min', 6: '35 min', 7: '34 min', 8: '35 min', 9: '35 min', 10: '35 min', 11: '35 min', 12: '35 min', 13: '35 min', 14: '33 min', 15: '35 min', 16: '35 min', 17: '35 min', 18: '35 min', 19: '35 min', 20: '35 min' };
const t0 = (fs.readFileSync(path.join(src, 'parts/10_header.html'), 'utf8').match(/Reading: (\d+) min/) || [])[1];
fs.writeFileSync(path.join(src, 'parts/11_strip.html'), '<!-- written by src/lesson0/make_static.mjs; do not edit -->\n<div id="m0-strip">' + D.strip({ lesson: 0, href: n => '#m0-part-' + n }) + '</div>\n');
let m = D.courseMap({ lesson: 0, href: n => LINKS[n] && 'https://app.notion.com/p/' + LINKS[n], time: n => TIMES[n] && TIMES[n].replace('__T0__', t0 + ' min') });
let k = 0; m = m.replace(/<div class="pt/g, s => (++k <= 7 ? '<div id="m0-part-' + k + '" class="pt' : '<div id="m0-last" class="pt'));
m = m.replace(/<a href="https:/g, '<a target="_blank" rel="noopener noreferrer" href="https:').replace(/<h4>/g, '<h3>').replace(/<\/h4>/g, '</h3>').replace(/(<\/li>|<\/p>|<\/h3>|<ol>)/g, '$1\n');
fs.writeFileSync(path.join(src, 'parts/20_read_k_map.html'), '<!-- written by src/lesson0/make_static.mjs; do not edit -->\n' + m + '\n');
if (k !== 8) throw new Error('expected 8 cards, got ' + k);
