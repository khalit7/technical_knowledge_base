// Run by build.sh. Writes as plain HTML (so that the buddy, the audit and the reviewers read it) lesson0/static/*.html: the replies, calls and results of the lesson from out/l0.json and the world's record (FNW),
// the course list from course.json, and lesson0/loop_shown.py, the part of loop.py between "# shown" and "# end".
// When a lesson publishes: put "<n>": {"id": "<notion id>", "time": "<24 min>"} into "published" in course.json and rebuild; its older page leaves the list. (21 is the last page.)
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), rd = f => fs.readFileSync(path.join(here, f), 'utf8');
globalThis.window = globalThis;   // world_data.js writes to window
for (const f of ['world_data.js', 'world_draw.js']) vm.runInThisContext(rd('../world/' + f));
const F = globalThis.FNW, T = F.data, O = JSON.parse(rd('out/l0.json')), st = path.join(here, 'static'); fs.mkdirSync(st, { recursive: true });
const put = (n, s) => fs.writeFileSync(path.join(st, n + '.html'), s + '\n'), esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
// one message: k = user (the person), std (standing text), model, tool; mark = a piece of the text to set off
const box = (k, who, text, mark) => { let h = esc(text); if (mark) { const m = esc(mark); if (h.split(m).length !== 2) throw new Error('mark: ' + mark); h = h.replace(m, () => '<mark>' + m + '</mark>') } return `<div class="l0-m ${k}"><b class="k">${who}</b><pre>${h}</pre></div>` };
put('file_before', F.file({ before: true }));
const Z = O['no tools, tiny task'], five = Z.replies, tail = t => { const i = t.indexOf('=======\n'); return t.slice(i + 8).replace(/\n>>>>>>> NEW\s*$/, '') };
put('ask_plain', box('std', 'Standing text, the same for every task', Z.system) + '\n' + box('user', 'The task, with the project pasted in', Z['message begins'] + '\n\n[here: ' + Z['files in the message'].length + ' files of the project]\n\n' + Z['message ends']));
put('reply_first', box('model', 'The model, first try, whole reply', five[0].text, 'return f"{sign}{euros}.{rest:02d}"'));
put('reply_fifth', box('model', 'The model, fifth try, whole reply', five[4].text, 'return f"{sign}{euros:.2f}"'));
const R = T.replies, cut = (t, n) => t.length > n ? t.slice(0, n).replace(/\n[^\n]*$/, '') + '\n[...]' : t;
const told = rd('out/told.txt'), line = told.split('\n').find(l => l.includes('"read_file"')), form = told.slice(told.indexOf('If you choose'), told.indexOf('<parameter=example_parameter_2>'));
put('told', box('std', 'The program tells the model: what one tool does', line) + '\n' + box('std', 'and how to ask for any tool (the beginning)', form + '[...]'));
put('first_call', box('user', 'The task', T.task.text) + '\n' + box('model', 'The model, whole reply', R[0].text) + '\n<div class="l0-arr">the program finds the request, opens the file and adds its text</div>\n' + box('tool', 'Result of read_file (its beginning)', cut(R[0].calls[0].result, 330)));
put('all_messages', F.messages({ cut: 0 }));
const X = O['a tool that does not exist']; put('refused', box('model', 'The model', X.asks, 'list_dir') + '\n' + box('tool', 'The program answers', X.answer) + '\n' + box('model', 'The model, next reply', X['asks next']) + '\n' + box('tool', 'Result of run_command (its beginning)', cut(X['answer next'], 175)));
const C = O['claude, tiny task']; put('check_small', box('model', 'The small model runs', R[2].calls[0].args.command) + '\n' + box('tool', 'and sees', R[2].calls[0].result));
put('check_claude', box('model', 'Claude runs', C.calls.at(-1)[1].command) + '\n' + box('tool', 'and sees', C.check) + '\n' + box('model', 'Claude, last reply', C.reply));
const W = O['done, and wrong: lost-cent, run 4']; put('done_wrong', box('model', 'The model, last reply', W.reply) + '\n' + `<table class="l0-t l0-num"><tr><th>100 cents shared by</th><th>the model's code</th><th>right</th></tr>${[['1, 1 and 1', /\] \[(.*)\]/], ['1, 2 and 4', /^\[(.*?)\]/]].map(([n, r]) => `<tr><td>${n}</td><td>${W['100 shared by 1 2 4, and by 1 1 1'].match(r)[1]}</td><td>${W['as it should be'].match(r)[1]}</td></tr>`).join('')}</table>`);
// the bars of section 6: solved with its range, tokens read, seconds
const B = JSON.parse(rd('../world/numbers.json')).baselines, SET = [['No tools', B.paste_small], ['One call', B.one_small], ['The loop', B.loop_small]], PAID = SET.filter(x => x[0] !== 'One call'), bar = (n, v, max, t, c, r) => `<div class="l0-bar" style="--k:var(${c})"><span>${n}</span><span class="tr"><i style="width:${(100 * v / max).toFixed(1)}%"></i>${r && r[1] ? `<u style="left:${(100 * r[0] / max).toFixed(1)}%;width:${(100 * (r[1] - r[0]) / max).toFixed(1)}%"></u>` : ''}</span><b>${t}</b></div>`;
put('bars', '<div class="l0-fig">\n<div class="l0-sub">Solved, in percent of 230 tries (black line: the range)</div>\n' + SET.map(([n, b]) => bar(n, b.success, 1, Math.round(100 * b.success) + '%', '--good', b.range)).join('\n') +
  '\n<div class="l0-sub">Tokens read in the middle try</div>\n' + PAID.map(([n, b]) => bar(n, b.median_tokens_in, 60836.5, Math.floor(b.median_tokens_in).toLocaleString('en-US'), '--c4')).join('\n') + '\n<div class="l0-sub">Seconds in the middle try</div>\n' + PAID.map(([n, b]) => bar(n, b.median_seconds, 28.85, String(Math.round(b.median_seconds * 10 + 1e-6) / 10), '--c5')).join('\n') + '\n</div>');
const cj = JSON.parse(rd('course.json')), t0 = (rd('../parts/10_header.html').match(/Reading: (\d+) min/) || [])[1]; if (!t0) throw new Error('10_header.html: no reading time');
const ns = cj.parts.flatMap(p => p.lessons.map(l => l.n)); if (ns.join() !== Array.from({ length: 21 }, (_, i) => i + 1).join()) throw new Error('course.json: lessons ' + ns);
const li = l => { const p = cj.published[l.n], name = p ? `{{${l.t}|n:${p.id}}}` : `<strong>${l.t}</strong>`;
  return `<li><b>${l.n === 21 ? '' : l.n}</b><span>${name} <span class="l0-tag">${p ? p.time : 'Coming'}</span><span class="q">${l.q}</span>${!p && l.old ? `<span class="o">Older page: {{${l.old[0]}|n:${l.old[1]}}}${l.old[2] ? ', ' + l.old[2] : ''}</span>` : ''}</span></li>` };
put('course', '<div class="l0-map">\n' + `<div class="pt"><h3>Start here</h3>\n<p>What is it?</p>\n<ol>\n<li class="cur"><b>0</b><span><strong>What is an agent?</strong> <span class="l0-tag">this page, ${t0} min</span><span class="q">What does a model need before it can act?</span></span></li>\n</ol></div>\n` +
  cj.parts.map(p => `<div class="pt"><h3>${p.name}</h3>\n<p>${p.about}</p>\n<ol>\n${p.lessons.map(li).join('\n')}\n</ol></div>`).join('\n') + '\n</div>');
const src = rd('loop.py'), a = src.indexOf('# shown\n'), b = src.indexOf('# end\n'); if (a < 0 || b < a) throw new Error('loop.py: no "# shown" and "# end"');
fs.writeFileSync(path.join(here, 'loop_shown.py'), src.slice(a + 8, b));
