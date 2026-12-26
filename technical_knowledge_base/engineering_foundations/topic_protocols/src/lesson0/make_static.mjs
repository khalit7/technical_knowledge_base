// Writes, as plain HTML (text for the buddy, the reading-time audit and the newcomer review), from the world's one copy (world/world_draw.js, NTW, with world/numbers.json):
// the place line's strip (11_strip), the course map with the earlier pages (20_read_v_map), the map of what can go wrong (static/wrong.html and wrong2.html, their texts from world/out), and the figures' data (parts/22_js_l0_data.js).
// Run by build.sh.
// When a lesson publishes: add its page id to LINKS and its header time to TIMES, take its old page out of EARLIER, then rebuild.
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), src = path.join(here, '..'), read = f => fs.readFileSync(path.join(src, f), 'utf8');
vm.runInThisContext(read('world/world_draw.js'));
const D = globalThis.NTW;
const LINKS = { 1: '4425c17b0d0d816a84c1e417801c9bc7', 2: '3c65c17b0d0d8117b21dcb9041879564', 3: '4425c17b0d0d81ffa332f1848df542ed', 4: '3c65c17b0d0d812387d8f92b546f07af', 5: '4425c17b0d0d811d9d9ae4fd3839edf6', 6: '3c65c17b0d0d8105a37ff2d2f602a421', 7: '4425c17b0d0d81f087b8d9032578d1e9', 8: '3c65c17b0d0d811bb035fa3f158b0889', 9: '4425c17b0d0d81f59aa9d670646819d3', 10: '4425c17b0d0d81eebc0aecc568a66a14', 11: '3c65c17b0d0d81cb88a3f1f63e85f27b', 12: '4425c17b0d0d819785d5d953a6064571', 13: '3c65c17b0d0d812daa9fdb38719fc82b', 14: '4425c17b0d0d8140b4f4cbf933fc0466', 15: '3c65c17b0d0d817692dcc8ebd59b5c2b', 16: '4425c17b0d0d81dfa366f6ff8f0f06da', 17: '3c65c17b0d0d813f9695dc4175c44cbb', 18: '4425c17b0d0d817e997be84cf287eb48', 20: '3c65c17b0d0d81f88f50e478c94ebdcd', 21: '4425c17b0d0d81c1ae34e8d4c1739fe8',  /* lesson number: 'page id' */ };
const TIMES = { 0: 'this page, __T0__', 1: '31 min', 2: '30 min', 3: '32 min', 4: '32 min', 5: '33 min', 6: '33 min', 7: '33 min', 8: '33 min', 9: '33 min', 10: '33 min', 11: '33 min', 12: '33 min', 13: '33 min', 14: '33 min', 15: '32 min', 16: '33 min', 17: '33 min', 18: '33 min', 20: '33 min', 21: '32 min' /* lesson number: '32 min' */ };
const EARLIER = [   // [title on the page, page id]
  ['Agent-to-agent and beyond: A2A, agent commerce, agents driving devices', '3f05c17b0d0d81199373d4d0b18706d8']];
const head = read('parts/10_header.html'), t0 = (head.match(/Reading: (\d+) min/) || [])[1];
if (!head.includes(D.place(0))) throw new Error('10_header.html must say: ' + D.place(0));
const note = '<!-- written by src/lesson0/make_static.mjs; do not edit -->\n', put = (f, s) => fs.writeFileSync(path.join(src, 'parts', f), note + s + '\n');
put('11_strip.html', '<div id="l0-strip">' + D.strip({ lesson: 0, href: n => '#l0-part-' + n }) + '</div>');
let m = D.courseMap({ lesson: 0, href: n => LINKS[n] && 'https://app.notion.com/p/' + LINKS[n], time: n => TIMES[n] && TIMES[n].replace('__T0__', t0 + ' min') });
let k = 0; m = m.replace(/<div class="pt/g, () => '<div id="l0-part-' + (++k) + '" class="pt');
if (k !== 7) throw new Error('expected 7 cards, got ' + k);
m = m.replace(/<a href="https:/g, '<a target="_blank" rel="noopener noreferrer" href="https:').replace(/<h4>/g, '<h3>').replace(/<\/h4>/g, '</h3>').replace(/(<\/li>|<\/p>|<\/h3>|<ol>)/g, '$1\n');
const old = EARLIER.length ? '<details class="l0-why" id="l0-old"><summary>The earlier pages, until their lessons replace them</summary>\n<p>They teach much of the same material for a reader who already knows networks. When a lesson is published, its page leaves this list.</p>\n<ul>\n' +
  EARLIER.map(([t, id]) => `<li>{{${t}|n:${id}}}</li>`).join('\n') + '\n</ul></details>\n' : '';
put('20_read_v_map.html', m + '\n' + old + '<p>The page that stood here before the course is in the {{Advanced|#t-adv}} tab.</p>\n</section>\n</div>');

// section 10: the world's own error texts; each must stand in the recorded output it is quoted from
const st = path.join(here, 'static'); fs.mkdirSync(st, { recursive: true });
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const said = (f, s) => { if (!read('world/out/' + f + '.txt').includes(s)) throw new Error(f + ' does not say: ' + s); return '<code>' + esc(s) + '</code>' };
const table = (id, head, rows) => '<div class="tw"><table class="l0-t" id="' + id + '">\n<tr>' + head.map(h => '<th>' + h + '</th>').join('') + '</tr>\n' + rows.map(r => '<tr>' + r.map(c => '<td>' + c + '</td>').join('') + '</tr>').join('\n') + '\n</table></div>\n';
const HEAD = ['', 'What the laptop says', 'Where it is noticed', 'A common cause', 'Lesson'];
fs.writeFileSync(path.join(st, 'wrong.html'), table('l0-wt', HEAD, [
  ['Not found', said('f01_name_not_found', 'Could not resolve host: chatt.test'), 'at the name lookup', 'A typing mistake in the name. (A laptop without any network says the same.)', '4'],
  ['No reply', said('f04_silence', 'Connection timed out after 13002 milliseconds'), 'at the connection', 'Something on the way throws the messages away. (If the computer is off, a router often reports that after about 3 s, and curl says "Could not connect to server".)', '5'],
  ['A reply, but an error', said('f13_504', '504 Gateway Time-out'), 'at the front proxy', 'The app and its model needed longer than the front proxy was willing to wait.', '10']]));
fs.writeFileSync(path.join(st, 'wrong2.html'), table('l0-wt2', HEAD, [
  ['No program there', said('f03_refused', 'Could not connect to server'), 'at the connection', 'The computer replies, but no program waits at this port. Python and others say "connection refused".', '5'],
  ['Name not proved', said('f08_expired', 'SSL certificate problem: certificate has expired'), 'at the encryption', 'The certificate is too old. (Or the laptop has a wrong clock.)', '7'],
  ['Unknown request', said('s08_http_by_hand', '404 Not Found'), 'at the app', 'A typing mistake in the path, here /v1/message without the s.', '8'],
  ['Answer breaks off', said('f15_cut_after_200', 'transfer closed with outstanding read data remaining'), 'during the answer', 'The app died after two words. The status was 200 all the same.', '13']]));

const W = JSON.parse(read('world/numbers.json')).by_hand, L = JSON.parse(read('lesson0/l0.json'));
fs.writeFileSync(path.join(src, 'parts/22_js_l0_data.js'), '// written by src/lesson0/make_static.mjs from world/numbers.json and lesson0/l0.json; do not edit by hand\nwindow.L0D=' +
  JSON.stringify({ first: L['first words, five runs'][2], second: +L.ask.match(/question 2: first word after (\d+)/)[1], pieces: W['word pieces'], at: W['whole trip'].pieces, again: W['whole trip'].again, request: W.request.text, bytes: W.request.http }) + ';\n');
