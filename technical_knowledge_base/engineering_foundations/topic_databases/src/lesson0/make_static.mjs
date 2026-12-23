// Writes, as plain HTML (text for the buddy, the reading-time audit and the newcomer review), from the world's one copy (world/world_draw.js, DBW, with small_data.js):
// the place line's strip (11_strip), the course map with the earlier pages (20_read_v_map), the tables and recorded answers inside the Reading tab (lesson0/static/*.html, put in by build.sh for @@STATIC:name@@),
// the code shown on the page (taken from the scripts that ran) and the figures' data (parts/22_js_l0_data.js). Run by build.sh.
// When a lesson publishes: add its page id to LINKS and its header time to TIMES, take its old page out of EARLIER, then rebuild.
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), src = path.join(here, '..'), read = f => fs.readFileSync(path.join(src, f), 'utf8');
for (const f of ['world/small_data.js', 'world/world_draw.js']) vm.runInThisContext(read(f));
const D = globalThis.DBW, LINKS = { 1: '3ef5c17b0d0d813980dcd474e19f6c3f', 2: '43f5c17b0d0d81459c1be7dd9b464d7e', 3: '43f5c17b0d0d81d6bdbeffc38487a3a8', 6: '43f5c17b0d0d81cf901ecac2353f4905', 7: '43f5c17b0d0d81f78d2ae4e3593ad6d3', 8: '43f5c17b0d0d81ccac97cc5c3afb42f1', 9: '3ef5c17b0d0d8155aa64ddeb09da144e', 10: '43f5c17b0d0d81ea8622e240fdb78ac6', 4: '3cd5c17b0d0d8102bc1fd11b22606e1a', 5: '3ef5c17b0d0d817f9e15f445b079e9c8', 12: '3cd5c17b0d0d817ebd6ccadd4750c23a', 11: '3ef5c17b0d0d8149a0c9d3e2083ed0de', 14: '3ef5c17b0d0d8157814ec5dd8a0d4fb5', 16: '3ef5c17b0d0d81ec8456c41e4e8f5f6b', 17: '3ef5c17b0d0d815eb4caef9b4cd4d732', 13: '3ef5c17b0d0d81f0aaceee1e21b972be', 15: '43f5c17b0d0d815f9c9ed9251a2c3642', 18: '43f5c17b0d0d8110a051d5a76412d63d' }, TIMES = { 0: 'this page, __T0__', 1: '30 min', 2: '33 min', 3: '35 min', 6: '32 min', 7: '32 min', 8: '31 min', 9: '33 min', 10: '34 min', 4: '32 min', 5: '31 min', 12: '34 min', 11: '33 min', 14: '31 min', 16: '31 min', 17: '29 min', 13: '34 min', 15: '32 min', 18: '27 min' };
const EARLIER = [   /* [title on the page, Notion id] */];
const head = read('parts/10_header.html'), t0 = (head.match(/Reading: (\d+) min/) || [])[1];
if (!head.includes(D.place(0))) throw new Error('10_header.html must say: ' + D.place(0));
const note = '<!-- written by src/lesson0/make_static.mjs; do not edit -->\n', put = (f, s) => fs.writeFileSync(path.join(src, 'parts', f), note + s + '\n');
put('11_strip.html', '<div id="l0-strip">' + D.strip({ lesson: 0, href: n => '#l0-part-' + n }) + '</div>');
let m = D.courseMap({ lesson: 0, href: n => LINKS[n] && 'https://app.notion.com/p/' + LINKS[n], time: n => TIMES[n] && TIMES[n].replace('__T0__', t0 + ' min') });
let k = 0; m = m.replace(/<div class="pt/g, () => (++k <= 5 ? '<div id="l0-part-' + k + '" class="pt' : '<div id="l0-last" class="pt'));
if (k !== 6) throw new Error('expected 6 cards, got ' + k);
m = m.replace(/<a href="https:/g, '<a target="_blank" rel="noopener noreferrer" href="https:').replace(/<h4>/g, '<h3>').replace(/<\/h4>/g, '</h3>').replace(/(<\/li>|<\/p>|<\/h3>|<ol>)/g, '$1\n');
const old = EARLIER.length ? '<details class="l0-why" id="l0-old"><summary>The earlier pages, until their lessons replace them</summary>\n<p>They teach much of the same material for a reader who already knows databases, each on its own example. When a lesson is published, its page leaves this list.</p>\n<ul>\n' +
  EARLIER.map(([t, id]) => `<li>{{${t}|n:${id}}}</li>`).join('\n') + '\n</ul></details>\n' : '';
put('20_read_v_map.html', m + '\n' + old + '<p>The page that stood here before the course is in the {{Advanced|#t-adv}} tab.</p>\n</section>\n</div>');
// the drawings that are tables, and PostgreSQL's recorded answers
const st = path.join(here, 'static'); fs.mkdirSync(st, { recursive: true });
const file = JSON.parse(read('world/chats_file/chats.json')), box = JSON.parse(read('lesson0/l0_box.json')), runs = JSON.parse(read('lesson0/l0.json'));
const FIG = {
  scan: { title: 'chats.json, all 8 messages', columns: ['id', 'user_name', 'title', 'body'], rows: file.map(x => [x.id, x.user_name, x.title, x.body]), lit: file.filter(x => x.user_name === 'Karim' && x.title === 'Money back').map(x => x.id) },
  users: { name: 'users', cols: ['id', 'user_name', 'city'], lit: [2] }, chats: { name: 'chats', cols: ['id', 'user_id', 'title'], lit: [4] }, messages: { name: 'messages', cols: ['id', 'chat_id', 'sender', 'body'], lit: [7] } };
const w = (n, s) => fs.writeFileSync(path.join(st, n + '.html'), s + '\n');
for (const [n, o] of Object.entries(FIG)) w(n, D.table({ ...o, width: 460 }));
const ans = r => '<div class="l0-rec"><pre class="l0-code">' + r.sql.replace(/</g, '&lt;') + ';</pre>' + D.table({ columns: r.cols, rows: r.rows, width: 460 }) + '</div>';
// section 11: the world's recorded run at PostgreSQL's default level, without the two BEGINs, steps numbered from 1
const lost = JSON.parse(read('world/numbers.json')).sessions['lost update, READ COMMITTED'].steps.slice(2).map(s => ({ ...s, step: s.step - 2, ...(s['goes on at step'] ? { 'goes on at step': s['goes on at step'] - 2 } : {}) }));
const CRED = { steps: lost, names: { first: 'Request 1: costs 50', second: 'Request 2: costs 30' }, label: 'Two requests read the balance 90, then both write it back' };
w('credits', D.timeline({ ...CRED, width: 460 }));
// section 5: at which byte of chats.json each message starts, by chat
const raw = read('world/chats_file/chats.json'), at = {}; let pos = 0;
for (const x of file) { pos = raw.indexOf('{', pos); if (JSON.parse(raw.slice(pos, raw.indexOf('}', pos) + 1)).id !== x.id) throw new Error('byte positions'); (at[x.user_name + ', ' + x.title] ??= []).push(pos); pos++ }
fs.writeFileSync(path.join(here, 'note.txt'), Object.entries(at).map(([c, p]) => c.padEnd(24) + 'bytes ' + p.join(', ')).join('\n') + '\n');
fs.writeFileSync(path.join(here, 'note7.txt'), at['Karim, Money back'][0] + '\n');
w('q1', ans(box.one[0])); w('q2', ans(box.count[0]));
// the code on the page is cut from the scripts that ran
const def = s => s.slice(s.indexOf('def '), (i => i < 0 ? undefined : i)(s.indexOf('\n\nif __name__'))).trim() + '\n';
fs.writeFileSync(path.join(here, 'one_message.json'), JSON.stringify(file[0], null, 1) + '\n');
fs.writeFileSync(path.join(here, 'add_message_shown.py'), 'import json\n\n\n' + def(read('world/chats_file/add_message.py')).replace(/ {3,}#/g, '   #')
  .replace(/^( *)messages\.append/m, '$1# 2. append the new message\n$&').replace('# 2. empty the file, then write all of it again', '# 3. empty the file, write the whole list'));   // the comments count the text's three steps
fs.writeFileSync(path.join(here, 'add_with_lock_shown.py'), 'import fcntl\nfrom add_message import add_message\n\n\n' + def(read('lesson0/add_with_lock.py')));
fs.writeFileSync(path.join(src, 'parts/22_js_l0_data.js'), '// written by src/lesson0/make_static.mjs from l0_runs.py\'s results; do not edit by hand\nwindow.L0D=' + JSON.stringify({ fig: FIG, box, credits: CRED, kill: { full: runs.file.kill[1]['bytes before'], half: runs.file.kill[1]['bytes after the kill'], left: runs.file.kill[1]['complete messages left'] }, pages: { total: runs.big.table.pages, read: runs.big['table pages with its messages'] } }) + ';\n');
