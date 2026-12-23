// Run by build.sh. Writes as plain HTML (so that the buddy, the audit and the reviewers read it) lesson0/static/*.html: wren's prompts and answers by the world's drawings (RGW), and the course list from course.json;
// and lesson0/tiny_rag_shown.py, the part of the program below "# shown". When a lesson publishes: put "<n>": {"id": "<notion id>", "time": "<30 min>"} into "published" in course.json and rebuild; its older page leaves the list.
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), rd = f => fs.readFileSync(path.join(here, f), 'utf8');
for (const f of ['world_data.js', 'world_engine.js', 'world_draw.js']) vm.runInThisContext(rd('../world/' + f));
const G = globalThis.RGW, st = path.join(here, 'static'); fs.mkdirSync(st, { recursive: true });
const put = (n, s) => fs.writeFileSync(path.join(st, n + '.html'), s + '\n');
for (const how of ['memory', 'words']) { put('prompt_' + how, G.prompt({ claim: 'self-harm', how })); put('answer_' + how, G.answer({ claim: 'self-harm', how }).replace(/ <span class="rgw_chip rgw_ok">✓ marked<\/span>|(<span class="rgw_nm">jail<\/span>) <span[^>]*>✓(<span>)? marked(<\/span>)?<\/span>/g, '$1')) }   // without the word marked, which section 8 teaches
const C = JSON.parse(rd('course.json')), t0 = (rd('../parts/10_header.html').match(/Reading: (\d+) min/) || [])[1]; if (!t0) throw new Error('10_header.html: no reading time');
const li = l => { const p = C.published[l.n], last = l.n === 21, name = p ? `{{${l.t}|n:${p.id}}}` : `<strong>${l.t}</strong>`;
  return `<li><b>${last ? '' : l.n}</b><span>${name} <span class="l0-tag">${p ? p.time : 'Coming'}</span><span class="q">${l.q}</span>${!p && l.old ? `<span class="o">Older page: {{${l.old[0]}|n:${l.old[1]}}}${l.old[2] ? ', ' + l.old[2] : ''}</span>` : ''}</span></li>` };
const ns = C.parts.flatMap(p => p.lessons.map(l => l.n)); if (ns.join() !== Array.from({ length: 21 }, (_, i) => i + 1).join()) throw new Error('course.json: lessons ' + ns);
put('course', '<div class="l0-map">\n' + `<div class="pt"><h3>Start here</h3>\n<p>What is it for?</p>\n<ol>\n<li class="cur"><b>0</b><span><strong>Why look things up?</strong> <span class="l0-tag">this page, ${t0} min</span><span class="q">What does a passage give a model that its memory does not?</span></span></li>\n</ol></div>\n` +
  C.parts.map(p => `<div class="pt"><h3>${p.name}</h3>\n<p>${p.about}</p>\n<ol>\n${p.lessons.map(li).join('\n')}\n</ol></div>`).join('\n') + '\n</div>');
const src = rd('tiny_rag.py'), at = src.indexOf('# shown\n'); if (at < 0) throw new Error('tiny_rag.py: no "# shown"');
fs.writeFileSync(path.join(here, 'tiny_rag_shown.py'), src.slice(at + 8));
