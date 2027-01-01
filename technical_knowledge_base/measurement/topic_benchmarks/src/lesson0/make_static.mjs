// Writes, as plain HTML (text for the buddy, the reading-time audit and the newcomer review): the strip of the six parts (parts/11_strip), the course map with the earlier pages (parts/20_read_v_map),
// both from the world's one copy (world/world_draw.js, BMW); the release card and its row 5 (world/card_data.js), the ten questions and the two ways (lesson0/out) into lesson0/static; the figures' data (parts/22_js_l0_data.js).
// Run by build.sh. When a lesson publishes: add its page id to LINKS and its header time to TIMES, take its old page out of EARLIER, then rebuild.
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), src = path.join(here, '..'), read = f => fs.readFileSync(path.join(src, f), 'utf8');
globalThis.window = globalThis; vm.runInThisContext(read('world/world_draw.js')); vm.runInThisContext(read('world/card_data.js') + ';globalThis.BM_CARD=BM_CARD');
const D = globalThis.BMW, C = globalThis.BM_CARD;
const LINKS = { 1: '4485c17b0d0d81ceb249f558580bf4af', 2: '4485c17b0d0d818fb0d5e670d7de9f83', 3: '3c65c17b0d0d810f8574da3ffb860be5', 4: '4485c17b0d0d81d0b12ec87a070f22f3', 5: '4485c17b0d0d8113aaadcab63edc02d3', 15: '3ef5c17b0d0d814db49ff3b5c9fc3034' /* lesson number: 'page id' */ };
const TIMES = { 0: 'this page, __T0__', 1: '28 min', 2: '29 min', 3: '30 min', 4: '31 min', 5: '31 min', 15: '29 min' /* lesson number: '32 min' */ };
const EARLIER = [   // [title on the page, page id, the lessons that replace it]
  ['Math benchmarks: GSM8K to FrontierMath', '3ef5c17b0d0d81ec942edf0040a2f596', '6 and 7'],
  ['Coding benchmarks: HumanEval to SWE-bench Pro', '3ef5c17b0d0d81bfa09ad4ba5eef0c4e', '8 and 9'], ['Agentic benchmarks: GAIA, OSWorld, WebArena, tau2, Terminal-Bench, MCP evals', '3c65c17b0d0d811fb926d7b91ef8234e', '10, 11 and 12'],
  ['Long-context and multimodal benchmarks', '3ef5c17b0d0d810bb4dfc98919c9be8a', '13 and 14'], ['Safety and honesty benchmarks', '3ef5c17b0d0d818da9d5efda1a443166', '16, 17 and 18']];
const head = read('parts/10_header.html'), t0 = (head.match(/Reading: (\d+) min/) || [])[1];
if (!head.includes(D.place(0))) throw new Error('10_header.html must say: ' + D.place(0));
const note = '<!-- written by src/lesson0/make_static.mjs; do not edit -->\n', put = (f, s) => fs.writeFileSync(path.join(src, 'parts', f), note + s + '\n');
put('11_strip.html', '<div id="l0-strip">' + D.strip({ lesson: 0, href: n => '#l0-part-' + n }) + '</div>');
let m = D.courseMap({ lesson: 0, href: n => LINKS[n] && 'https://app.notion.com/p/' + LINKS[n], time: n => TIMES[n] && TIMES[n].replace('__T0__', t0 + ' min') }), k = 0;
m = m.replace(/<div class="pt/g, () => '<div id="l0-part-' + (++k) + '" class="pt'); if (k !== 6) throw new Error('expected 6 cards, got ' + k);
m = m.replace(/<a href="https:/g, '<a target="_blank" rel="noopener noreferrer" href="https:').replace(/<h4>/g, '<h3>').replace(/<\/h4>/g, '</h3>').replace(/(<\/li>|<\/p>|<\/h3>|<ol>)/g, '$1\n');
const old = EARLIER.length ? '<details class="l0-why" id="l0-old"><summary>The earlier pages, until their lessons replace them</summary>\n<p>They teach much of the same material for a reader who already knows the famous tests.</p>\n<ul>\n' +
  EARLIER.map(([t, id, l]) => `<li>{{${t}|n:${id}}}: lesson${/ /.test(l) ? 's' : ''} ${l}</li>`).join('\n') + '\n</ul></details>\n' : '';
put('20_read_v_map.html', m + '\n' + old + '</section>\n</div>');

// ---- the card, the runs
const st = path.join(here, 'static'); fs.mkdirSync(st, { recursive: true });
const save = (n, s) => fs.writeFileSync(path.join(st, n + '.html'), s + '\n'), esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'), br = s => s.replace(/(<\/details>|<\/summary>|<\/p>)/g, '$1\n');
save('card', br(D.card({ card: C, mark: 5, open: 5 }))); save('row3', br(D.row({ card: C, row: 5, upTo: 3 })));
const NICE = { 'What is three fifth of 100?': 'What is three fifth of 100?', 'In Python 3, b = [11,13,15,17,19,21]; print(b[::2]) outputs what?': 'In Python 3, <code>b = [11,13,15,17,19,21]; print(b[::2])</code> outputs what?', 'How many positive and negative integers is $12$ a multiple of?': 'How many positive and negative integers is 12 a multiple of?',
  'The quadratic $2x^2+5x+12=19-7x$ has two solutions. What is the positive difference between these solutions?': 'The quadratic 2x<sup>2</sup> + 5x + 12 = 19 &minus; 7x has two solutions. What is the positive difference between these solutions?' }, OPT = s => esc(s).replace('5\\sqrt{2}', '5&radic;2').replace('\\sqrt{2}', '&radic;2');
const ten = JSON.parse(read('lesson0/out/ten.json')).map(t => { const [q, o] = t.prompt.replace(/\n\nReply with.*$/s, '').split('\n\n'); return { q: NICE[q] || esc(q), o: o.trim().split('\n').map(s => s.replace(/\.$/, '')), key: t.key, a: t.letter.trim()[0], s: t.steps_letter, math: /math/.test(t.subject) } });
const keys = ten.map(t => t.key).join(''), reps = ten.map(t => t.a).join(''), code = read('lesson0/ten.py'); if (!code.includes(`"${keys}"`) || !code.includes(`"${reps}"`)) throw new Error('ten.py: ' + keys + ' ' + reps);
const right = ten.filter(t => t.a === t.key).length; if (right !== 7 || ten.filter(t => t.math).length !== 3 || ten.some(t => t.math !== (t.a !== t.key)) || ten.some(t => t.s !== t.key)) throw new Error('the ten questions changed');
save('ten', '<div class="tw"><table class="l0-t l0-ten">\n<tr><th></th><th>Question and options</th><th>Key</th><th>Model</th><th>Grade</th></tr>\n' + ten.map((t, i) => `<tr><td>${i + 1}</td><td>${t.q}<br><span class="op">${t.o.map(s => `<span>${OPT(s)}</span>`).join(' &nbsp; ')}</span></td><td>${t.key}</td><td>${t.a}</td><td class="${t.a === t.key ? 'ok' : 'no'}">${+(t.a === t.key)}</td></tr>`).join('\n') + `\n<tr class="sum"><td></td><td>Together</td><td></td><td></td><td>${right} of 10</td></tr>\n</table></div>`);
const W = read('lesson0/out/two_ways.txt'), g = (re) => { const x = W.match(re); if (!x) throw new Error('two_ways: ' + re); return x.slice(1) };
const [lk, , lp, lm] = g(/letter only: (\d+) of (\d+) right = ([\d.]+)%, error bar \+- ([\d.]+)/), [sk, , sp, sm] = g(/step by step: (\d+) of (\d+) right = ([\d.]+)%, error bar \+- ([\d.]+)/), [up] = g(/wrong by letter, right by steps (\d+)/), [down] = g(/right by letter, wrong by steps (\d+)/);
const two = { letter: { k: +lk, v: +lp, pm: +lm }, steps: { k: +sk, v: +sp, pm: +sm }, up: +up, down: +down }; if (two.letter.k + two.up - two.down !== two.steps.k) throw new Error('two ways do not add up');
fs.writeFileSync(path.join(src, 'parts/22_js_l0_data.js'), '// written by src/lesson0/make_static.mjs from lesson0/out; do not edit by hand\nwindow.L0D=' + JSON.stringify(two) + ';\n');
