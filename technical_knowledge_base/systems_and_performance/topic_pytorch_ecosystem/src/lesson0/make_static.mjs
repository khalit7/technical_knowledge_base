// Writes, as plain HTML (text for the buddy, the reading-time audit and the newcomer review), from the world's one copy (world/world_draw.js, PTW, with world/numbers.json):
// the place line's strip (11_strip), the course map with the earlier pages (20_read_v_map), the tables of the by-hand example and the coloured programs (lesson0/static/*.html, put in by build.sh for @@STATIC:name@@),
// and the figures' data (parts/22_js_l0_data.js). Run by build.sh.
// When a lesson publishes: add its page id to LINKS and its header time to TIMES, take its old page out of EARLIER, then rebuild.
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), src = path.join(here, '..'), read = f => fs.readFileSync(path.join(src, f), 'utf8');
vm.runInThisContext(read('world/world_draw.js'));
const D = globalThis.PTW, LINKS = { 1: '4405c17b0d0d81a2bb0af0b37e4bb590', 2: '4405c17b0d0d81ceb1dcc73bf09d99f7', 3: '4405c17b0d0d81e695cbca2c437ea873', 4: '4405c17b0d0d8135a208ca6e63cbd105', 5: '4405c17b0d0d81919d21fe2111b1440a', 6: '4405c17b0d0d812b905bda14693a8355', 7: '4405c17b0d0d818db272d27af5176f85', 8: '3f85c17b0d0d81138595c1c6cd52f795', 9: '4405c17b0d0d8182b431f5a9207aee68', 10: '4405c17b0d0d818e9c3ad541154903f9', 11: '4405c17b0d0d8176ace9fb53fc5a3a40', 12: '3c65c17b0d0d810d9e1fdf9ec942c20d', 13: '4405c17b0d0d819a8440ed9376bf5505', 14: '4405c17b0d0d81a1a7e6d4b3dfe2ab7d', 15: '4405c17b0d0d81f8b5dfd2bb0342592e', 16: '3c65c17b0d0d8123a232d75bd7339ecb', 17: '4415c17b0d0d8174af9fc0b24594afa7', 18: '3c65c17b0d0d815e85aff8decd8f35ab', 19: '4405c17b0d0d81d09b71dc420c3df337', 20: '4405c17b0d0d814eb546c22e9e3a3562', 21: '3f85c17b0d0d8158a7addcd3d601d72a', 22: '4405c17b0d0d81a6bd4dea99e8660ea4', 23: '4405c17b0d0d8156a5c7c06b2c71fe9e' }, TIMES = { 0: 'this page, __T0__', 1: '32 min', 2: '31 min', 3: '32 min', 4: '33 min', 5: '33 min', 6: '33 min', 7: '34 min', 8: '24 min', 9: '29 min', 10: '33 min', 11: '32 min', 12: '33 min', 13: '33 min', 14: '33 min', 15: '33 min', 16: '33 min', 17: '33 min', 18: '33 min', 19: '33 min', 20: '33 min', 21: '33 min', 22: '33 min', 23: '33 min' };
const EARLIER = [   // [title on the page, Notion id]
  ['Libraries on top of PyTorch: HF stack, torchtitan, Lightning, Axolotl, DeepSpeed', '3c65c17b0d0d81019d98f99978dc26f6']];
const head = read('parts/10_header.html'), t0 = (head.match(/Reading: (\d+) min/) || [])[1];
if (!head.includes(D.place(0))) throw new Error('10_header.html must say: ' + D.place(0));
const note = '<!-- written by src/lesson0/make_static.mjs; do not edit -->\n', put = (f, s) => fs.writeFileSync(path.join(src, 'parts', f), note + s + '\n');
put('11_strip.html', '<div id="l0-strip">' + D.strip({ lesson: 0, href: n => '#l0-part-' + n }) + '</div>');
let m = D.courseMap({ lesson: 0, href: n => LINKS[n] && 'https://app.notion.com/p/' + LINKS[n], time: n => TIMES[n] && TIMES[n].replace('__T0__', t0 + ' min') });
let k = 0; m = m.replace(/<div class="pt/g, () => (++k <= 5 ? '<div id="l0-part-' + k + '" class="pt' : '<div id="l0-last" class="pt'));
if (k !== 6) throw new Error('expected 6 cards, got ' + k);
m = m.replace(/<a href="https:/g, '<a target="_blank" rel="noopener noreferrer" href="https:').replace(/<h4>/g, '<h3>').replace(/<\/h4>/g, '</h3>').replace(/(<\/li>|<\/p>|<\/h3>|<ol>)/g, '$1\n');
const old = EARLIER.length ? '<details class="l0-why" id="l0-old"><summary>The earlier pages, until their lessons replace them</summary>\n<p>They teach much of the same material for a reader who already knows PyTorch from the inside. When a lesson is published, its page leaves this list.</p>\n<ul>\n' +
  EARLIER.map(([t, id]) => `<li>{{${t}|n:${id}}}</li>`).join('\n') + '\n</ul></details>\n' : '';
put('20_read_v_map.html', m + '\n' + old + '<p>The page that stood here before the course is in the {{Advanced|#t-adv}} tab.</p>\n</section>\n</div>');

// the by-hand table, as the world draws it
const st = path.join(here, 'static'); fs.mkdirSync(st, { recursive: true });
const w = (n, s) => fs.writeFileSync(path.join(st, n + '.html'), s + '\n');
const W = JSON.parse(read('world/numbers.json')).by_hand, L0 = JSON.parse(read('lesson0/l0.json')), C = Object.keys(W.characters), G = { rows: C, cols: C, rowName: 'the character you see', colName: 'the next one', width: 300, cell: 58 };
const up = [], down = []; W['slopes, decimal'].forEach((r, i) => r.forEach((v, j) => (v < 0 ? up : down).push([i, j])));
w('g_table', D.grid({ ...G, data: W.table, digits: 4, title: 'the scores', lit: [[0, 1]] })); w('g_slope', D.grid({ ...G, data: W['slopes, decimal'], digits: 4, title: 'their slopes', lit: [[0, 1]] }));
w('g_before', D.grid({ ...G, data: W.table, digits: 4, title: 'before the update' })); w('g_after', D.grid({ ...G, data: W['new table'], digits: 4, title: 'after the update', good: up, bad: down }));

w('g_second', D.grid({ data: [[1, 0, 2], [0, 1, 1], [1, -1, 1]], title: 'second', lit: [[0, 0], [0, 1], [0, 2]], width: 300, cell: 48 }));

// the programs, with piece 4 (the slopes) coloured, and the lines that a second layer adds
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const colour = f => { let p = ''; return read('lesson0/' + f).trimEnd().split('\n').map(l => { if (/^ {4}# /.test(l)) p = /slopes/.test(l) ? ' p4' : ''; else if (/^\S/.test(l)) p = ''; return `<span class="l0-ps${p}">${esc(l) || ' '}</span>` }).join('\n') };
w('code_numpy', colour('with_numpy.py')); w('code_torch', colour('with_torch.py'));
const was = new Set(read('lesson0/with_torch.py').split('\n')); let news = 0;
w('code_two', read('lesson0/two_torch.py').trimEnd().split('\n').map(l => { const n = !was.has(l); news += n; return n ? `<span class="new">${esc(l)}</span>` : esc(l) }).join('\n'));
if (news !== 5) throw new Error('two_torch.py: expected 5 new lines (the import, make, use, update, clear), got ' + news);
fs.writeFileSync(path.join(src, 'parts/22_js_l0_data.js'), '// written by src/lesson0/make_static.mjs from world/numbers.json and lesson0/scatter.json; do not edit by hand\nwindow.L0D=' +
  JSON.stringify({ chars: C, x: [...W['x as text'].join('')], y: [...W['y as text'].join('')], p: W['probability given to the right character'], losses: W.losses, mean: W['loss (mean of 8)'], exps: W['exp of the table'], table: W.table, scatter: JSON.parse(read('lesson0/scatter.json')) }) + ';\n');
