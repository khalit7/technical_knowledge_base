// Writes, as plain HTML (text for the buddy, the reading-time audit and the newcomer review), from the world's one copy (world/world_draw.js, CUW, and world/runs) and this lesson's own output (lesson0/out):
// the place line's strip (11_strip), the course map with the earlier pages (20_read_v_map), the tables of sections 7 and 8 and the printed output (static/*.html), and the figures' data (parts/22_js_l0_data.js).
// Run by build.sh.
// When a lesson publishes: add its page id to LINKS and its header time to TIMES, take its old page out of EARLIER, then rebuild.
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), src = path.join(here, '..'), read = f => fs.readFileSync(path.join(src, f), 'utf8');
vm.runInThisContext(read('world/world_draw.js'));
const D = globalThis.CUW;
const LINKS = { 1: '3c65c17b0d0d8162865eec15d9dae87e', 2: '4435c17b0d0d81928dc9ca03272e6c3d', 3: '4435c17b0d0d81ef8a29c7dfda460d86', 4: '4435c17b0d0d819d9a23f61a7cca5796', 5: '4435c17b0d0d81fca722f42dd19fa90b', 6: '3c65c17b0d0d813da895ffee55b0457c', 7: '3c65c17b0d0d814a8edef7bd21c303d3', 8: '4445c17b0d0d81da85e7ed5b575494ab', 9: '4445c17b0d0d81849108d39602591c67', 10: '4445c17b0d0d816dbec7cc471f65898a', 11: '3f05c17b0d0d81ddbc00fac9e8a2ff89', 12: '3c65c17b0d0d81b9ab89c1bb7238cb6c', 13: '4445c17b0d0d81549d04f194812c50c2', 14: '3c65c17b0d0d81a7adcaebee2f44a087', 15: '4445c17b0d0d813c99b6eb2f444c0bd7', 16: '4445c17b0d0d818f9c95d02bd90ce100', 17: '4445c17b0d0d81d7ae38e046b948b2e1', 18: '3c65c17b0d0d81729d15ed4d1a4461b3', 19: '4445c17b0d0d813983c4d23c3dafffe9', 20: '4445c17b0d0d817789b1e81ae4704c5f', 21: '3f05c17b0d0d81b19a6acab65c370b75', 22: '4445c17b0d0d81fa8e5ec99c7850c9e0', 23: '4445c17b0d0d81808033e2d593848771', 24: '4445c17b0d0d81ebbe33cbac0d8ae32f' /* lesson number: 'page id' */ };
const TIMES = { 0: 'this page, __T0__', 1: '33 min', 2: '33 min', 3: '31 min', 4: '31 min', 5: '33 min', 6: '31 min', 7: '33 min', 8: '33 min', 9: '30 min', 10: '33 min', 11: '31 min', 12: '33 min', 13: '33 min', 14: '33 min', 15: '33 min', 16: '31 min', 17: '33 min', 18: '33 min', 19: '33 min', 20: '33 min', 21: '33 min', 22: '32 min', 23: '33 min', 24: '30 min' /* lesson number: '32 min' */ };
const EARLIER = [   // [title on the page, page id, the lesson that replaces it]
];
const head = read('parts/10_header.html'), t0 = (head.match(/Reading: (\d+) min/) || [])[1];
if (!head.includes(D.place(0))) throw new Error('10_header.html must say: ' + D.place(0));
const note = '<!-- written by src/lesson0/make_static.mjs; do not edit -->\n', put = (f, s) => fs.writeFileSync(path.join(src, 'parts', f), note + s + '\n');
put('11_strip.html', '<div id="l0-strip">' + D.strip({ lesson: 0, href: n => '#l0-part-' + n }) + '</div>');
let m = D.courseMap({ lesson: 0, href: n => LINKS[n] && 'https://app.notion.com/p/' + LINKS[n], time: n => TIMES[n] && TIMES[n].replace('__T0__', t0 + ' min') });
let k = 0; m = m.replace(/<div class="pt/g, () => '<div id="l0-part-' + (++k) + '" class="pt');
if (k !== 5) throw new Error('expected 5 cards, got ' + k);
m = m.replace(/<a href="https:/g, '<a target="_blank" rel="noopener noreferrer" href="https:').replace(/<h4>/g, '<h3>').replace(/<\/h4>/g, '</h3>').replace('slopes', 'slopes (gradients)').replace(/(<\/li>|<\/p>|<\/h3>|<ol>)/g, '$1\n');
const old = EARLIER.length ? '<details class="l0-why" id="l0-old"><summary>The earlier pages, until their lessons replace them</summary>\n<p>They treat much of the same material for a reader who already writes kernels.</p>\n<ul>\n' +
  EARLIER.map(([t, id, l]) => `<li>{{${t}|n:${id}}} (lesson ${l})</li>`).join('\n') + '\n</ul></details>\n' : '';
put('20_read_v_map.html', m + '\n' + old + '<p>The page that stood here before the course is in the {{Advanced|#t-adv}} tab.</p>\n</section>\n</div>');

const st = path.join(here, 'static'); fs.mkdirSync(st, { recursive: true });
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'), save = (f, s) => fs.writeFileSync(path.join(st, f + '.html'), s + '\n');
const table = (id, cls, head, rows) => '<div class="tw"><table class="l0-t' + cls + '" id="' + id + '">\n<tr>' + head.map(h => '<th>' + h + '</th>').join('') + '</tr>\n' + rows.map(r => '<tr>' + r.map(c => '<td>' + c + '</td>').join('') + '</tr>').join('\n') + '\n</table></div>';
const need = (f, re) => { const x = read(f).match(re); if (!x) throw new Error(f + ' does not say: ' + re); return x };

// section 8: each quoted result must stand in the world's recorded output
need('world/runs/f04_race.txt', /512 ones, +2 thread blocks, ten launches: (256 ){10} *right: 0 of 10/);
need('world/runs/s10_three_slow.txt', /A slow: the list is mixed +\| +8326\.08/); if (![...(read('world/runs/s10_three_slow.txt') + read('world/runs/s10_three_slow.again.txt')).matchAll(/A cured: the list is in order +\| +([\d.]+)/g)].map(m => Math.round(m[1])).includes(1019)) throw new Error('s10: 1,019');

need('world/runs/f02_wrong_address.txt', /waiting says 700, "an illegal memory access was encountered"/);
save('wrong', table('l0-xt', '', ['', 'What we saw', 'The cause', 'Lesson'], [
  ['<b>Wrong</b>', 'A kernel adds up 512 ones with two thread blocks of 256 threads. The answer is 256, ten times out of ten, and no error.', 'Each thread block adds up its own 256 ones. The total is one place in the card\'s memory. Both thread blocks read it while it is still 0. One writes 256, and the other writes 256 over it. The cure (nobody may read before the other has written) is in lesson 4.', '4, 5'],
  ['<b>Slow</b>', 'A kernel copies 134 million numbers in the order of a list: <code>y[i] = x[list[i]]</code>. With the list in order: 1,019 µs. With the list mixed: 8,326 µs. Both answers are right.', 'In order, neighbouring threads read neighbouring numbers. Mixed, each jumps to another place in the memory. Why that costs so much is lesson 7.', '7, 10'],
  ['<b>Crashed</b>', 'The square kernel, for 16.8 million numbers, gets the place 0 instead of the place where <code>x</code> begins: "an illegal memory access was encountered".', 'The kernel touched a place in memory that is not its own. The program sees this message only if it asks; PyTorch asks for you, but often later (lesson 1).', '1, 5']]));

// section 6: one start of squares.cu, as printed
const sq = read('lesson0/out/squares.txt'), one = sq.split('\n\n')[1]; if (!/^1000000 numbers/.test(one)) throw new Error('squares.txt has another shape');
save('squares', esc(one));

// section 7: the counts of launches.py
const L = read('lesson0/out/launches.txt'), cnt = s => { const l = L.split('\n').find(x => x.startsWith(s)); if (!l) throw new Error('launches.txt has no line ' + s); return +l.slice(s.length).match(/\d+/)[0] };
const LINES = JSON.parse(fs.readFileSync(path.join(here, 'lines.json'), 'utf8'));
save('lines', table('l0-lt', ' l0-num', ['Your line', 'kernels'], LINES.map(([show, key]) => ['<code>' + esc(show) + '</code>', cnt(key)])));

const row = (f, re) => read(f).split('\n').map(l => l.match(re)).filter(Boolean), mid = a => a.map(Number).sort((x, y) => x - y)[Math.floor(a.length / 2)];
const steps = {}; for (const r of row('lesson0/out/steps.txt', /^steps +(\d+) \| loops +([\d.]+) us \| copy, kernels, copy back +([\d.]+) us/)) (steps[r[1]] = steps[r[1]] || []).push([r[2], r[3]]);
const part = l => mid(row('lesson0/out/squares.txt', new RegExp('^' + l + ' +([\\d.]+) us')).slice(0, 3).map(r => r[1]));
fs.writeFileSync(path.join(src, 'parts/22_js_l0_data.js'), '// written by src/lesson0/make_static.mjs from lesson0/out; do not edit by hand\nwindow.L0D=' + JSON.stringify({
  steps: Object.entries(steps).map(([n, v]) => [+n, mid(v.map(a => a[0])), mid(v.map(a => a[1]))]), copyThere: part('  copy there, waited for'), kernel: part('  kernel, waited for'), copyBack: part('  copy back'),
  core: mid(row('lesson0/out/workers.txt', /^one core, one chain: ([\d.]+)/).map(r => r[1])), one: mid(row('lesson0/out/workers.txt', /^card, 1 thread, one chain: ([\d.]+)/).map(r => r[1])), all: mid(row('lesson0/out/workers.txt', /^card, 261120 threads, one chain each: ([\d.]+)/).map(r => r[1])) }) + ';\n');
