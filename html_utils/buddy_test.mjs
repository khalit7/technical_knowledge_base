// End-to-end smoke test of the AI buddy (html_utils/kb_buddy.js), in Chromium and in WebKit (the engine of Safari on the iPad).
// usage: node html_utils/buddy_test.mjs [chromium|webkit]      (no argument: Chromium, then WebKit)
// Serves the repo on a free local port and opens the Activation functions page from the working tree, so the page's loader fetches
// html_utils/kb_buddy.js as it is now. Nothing leaves the machine: api.anthropic.com is a fake Claude (it answers with the line a check
// queued, streamed as the API streams it, or as one JSON message when the request does not ask for a stream; every request is kept so
// a check can read it), api.github.com is an in-memory notes repo behind the contents API as the buddy uses it, the handwriting font's
// stylesheet is empty, and any other outside request is aborted and fails the visit. The key and the token are made-up test values.
// Visits, each in a fresh browser context (its own storage, fake Claude and fake repo), so they do not depend on each other:
//   first visit  1  no key and no token: the toolbar loads (and nothing else), its Claude and sync buttons say Claude key and Sync key;
//                   a pen stroke is a note (nothing opens, nothing is sent, no Send button); Claude key opens Settings with the cursor
//                   in the key field and saving it goes back to the page; a key the API refuses turns the button into Fix Claude key
//                   (at once on a new page too); Sync key opens the token field; a refused token says Fix sync key; a good one syncs
//   reading      2  with a key the toolbar appears
//                3  a passage selected with the mouse and asked about: the request (model, headers, the page as a cached document with
//                   citations on) and the streamed answer in a note; a follow-up in the note sends the earlier turn with it
//                4  after a reload the note still holds both questions and both answers
//                5  a pen stroke on the page makes a mark, which waits for Send (nothing goes to Claude by itself); Undo removes it
//                6  the notebook: ink sent with Send gets Claude's reply on the paper
//                7  Tom Riddle's diary: a typed line gets its reply, written out in full
//                8  Conversations lists the note; a paragraph hidden from its Ask box gives Conversations its Page changes button,
//                   and the Page changes list opens from it (with no change on the page there is no way in)
//                9  Settings has the Claude key field, the GitHub token field and the line about how long this browser keeps them
//                   (in WebKit, which reads as Safari, the Safari warning, unless the engine grants persistent storage)
//   asking       15 Ask on the toolbar: a card just under it with the cursor in its box, nothing kept before a question; the question
//                   asks about the page (no passage) and its answer streams into the card, which stays put while the page scrolls; a
//                   follow-up sends the earlier turn; Ask again starts another; a drawing can be a first question; an empty answer
//                   leaves Ask working; Conversations lists them; after a reload no card is open and one opens in full from Conversations
//   dictating    19 the mic beside Draw in the selection's Ask box and in an Ask card (a fake recognizer): the words fill the box after what
//                   was typed, nothing goes to Claude until Enter, which stops it; a turned-off service or none at all hides every mic
//   landing page 16 on the built site: the landing page's toolbar has Ask and nothing to draw with; Ask there is about the whole
//                   knowledge base (Claude is told to search it and link its pages, with the tools to do so); Conversations lists it
//                17 Continue reading goes back to the same tab and the same place on the page
//   syncing      10 with a token: the note and a mark are saved to pages/<page path>.json in the repo; a note added and a mark
//                   deleted there by another device show after a reload; the next save, turned away once as if the file had changed
//                   meanwhile, is retried and leaves the deletion a deletion
//   two tabs     11 another tab of the same page deletes the store within 3 s: the first tab saves what it shows again by itself and
//                   goes on saving; the other tab upgrades the store within 3 s: the first tab says to reload, and says it again
//                   after a stroke (which clears the notice) whose save cannot happen
//   held store   12 a tab that never lets go of the store, with a delete waiting on it: the page says so after about 6 s, and again
//                   after a stroke; once that tab is closed the notice clears and the page saves again by itself, and the mark made
//                   during the wait is kept: on the page, in the store and after a reload
//   failed open  13 a mark is saved, then a visit whose first open of the store fails: the mark is shown again, is never written
//                   over in the store, and is there with the mark made meanwhile at the next visit
//   newer store  14 a store at version 4, one above this buddy's, made before the page loads: the page says to reload at start-up
//                   and at a save, and leaves the store as it is
//   large store  20 a page whose saved records are large (about 400 KB: Chrome hands such a row over late) starts, shows its mark and syncs
//   moved page  21 on a second built site, from a copy of pages.json where the page lists two former paths: each old address leads to the new
//                   one and keeps the #part, Continue reading saved at an old address opens the page at that place, and the build stops when
//                   a former path is a live page, is listed twice or is not a page path
//                22 one device without sync: a conversation, a mark, notebook ink and an unsent drawing kept at an old address show on the
//                   moved page, each once, and the old address's records stay as they were; what is deleted or cleared there stays gone;
//                   what an old copy of the page still open saves later arrives too; so do they when the store's first open fails
//                23 two devices: one goes on with an old copy of the page and one has the moved page: every note arrives once on both, whichever
//                   syncs first, a deletion holds, the old address's file is only read, and a sync that cannot read it loses nothing
//                25 one device: a former address's records that cannot be read once are read again; twice, the page says so (at the foot of the screen, for 12 s), and an unsent
//                   drawing waits for its conversation; with the clock an hour behind, a follow-up and a deletion on the moved page hold
//                26 with sync: a damaged notes file of the old address is said, with the rest synced; notes that came over but could not be
//                   sent from the moved page are sent from the next page, also when the store opened late
//                24 a device that kept notes at the old address before it had a sync key joins after the other has synced the moved page
// A notice about the store (11, 12, 14) must also be whole: not cut off, and inside the screen.
// Every visit also fails on a script error, a console error, or a request to Claude that no check asked for.
// Prints one line per check and one summary per engine; exits 1 when a check failed.
import { chromium, webkit } from 'playwright';
import assert from 'node:assert/strict';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import os from 'node:os';
import { spawnSync } from 'node:child_process';

const ENGINES = { chromium, webkit }, only = process.argv[2];
if (process.argv.length > 3 || (only && !ENGINES[only])) { console.error('usage: node html_utils/buddy_test.mjs [chromium|webkit]'); process.exit(2) }

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const KEY = 'sk-ant-test-not-a-real-key', TOKEN = 'github_pat_test_not_a_real_token';
const PAGE = 'models_and_training/topic_ml_fundamentals/activation_functions';
const TITLE = JSON.parse(fs.readFileSync(path.join(ROOT, 'technical_knowledge_base/pages.json'), 'utf8')).pages.find(p => p.path === 'technical_knowledge_base/' + PAGE).title;
const PAGE_ID = `/technical_knowledge_base/${PAGE}/`, PAGE_FILE = `pages/${PAGE}.json`;   // the buddy's name for the page, and its file in the notes repo

// ---------------- the repo over http (WebKit needs http, and the loader finds html_utils/kb_buddy.js from the page's address)
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.webp': 'image/webp' };
const served = [];
const server = http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split(/[?#]/)[0]), f = path.join(ROOT, url); served.push(url);
  if (!f.startsWith(ROOT + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { res.writeHead(404); res.end(); return }
  res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const ORIGIN = `http://127.0.0.1:${server.address().port}`, PAGE_URL = ORIGIN + PAGE_ID + 'index.html';
// the reading site as GitHub Pages serves it (build_site.py into a temporary folder): the landing page exists only there
const SITE_DIR = fs.mkdtempSync(path.join(os.tmpdir(), 'kb-site-'));
{ const r = spawnSync('python3', [path.join(ROOT, 'html_utils/build_site.py'), path.join(SITE_DIR, 'technical_knowledge_base'), '/technical_knowledge_base/'], { encoding: 'utf8' }); if (r.status) { console.error('the site did not build:\n' + r.stdout + r.stderr); process.exit(2) } }
const site = http.createServer((req, res) => {
  let url = decodeURIComponent(req.url.split(/[?#]/)[0]); if (url.endsWith('/')) url += 'index.html'; const f = path.join(SITE_DIR, url);
  if (!f.startsWith(SITE_DIR + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { res.writeHead(404); res.end(); return }
  res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
});
await new Promise(r => site.listen(0, '127.0.0.1', r));
const SITE = `http://127.0.0.1:${site.address().port}`, LOCAL = new Set([ORIGIN, SITE]);

// the site after a move: the page lists two former paths. Built from a copy of the build scripts and pages.json beside links to the pages,
// so nothing in the repo changes. An old address with ?cached serves the page as it was there: what a browser that kept it still shows
const OLD = ['models_and_training/topic_old_home/activation_functions', 'models_and_training/activation_functions'];
const OLD_IDS = OLD.map(p => `/technical_knowledge_base/${p}/`), OLD_FILES = OLD.map(p => `pages/${p}.json`);
const COPY = path.join(SITE_DIR, 'repo'), KB = path.join(COPY, 'technical_knowledge_base'), MOVED_DIR = path.join(SITE_DIR, 'moved'), HERE = path.join(ROOT, 'html_utils');
fs.mkdirSync(path.join(COPY, 'html_utils'), { recursive: true }); fs.mkdirSync(KB);
for (const f of fs.readdirSync(HERE)) if (/\.(py|js|css|png)$/.test(f) && !f.startsWith('.')) fs.copyFileSync(path.join(HERE, f), path.join(COPY, 'html_utils', f));
fs.symlinkSync(path.join(HERE, 'lib'), path.join(COPY, 'html_utils/lib')); fs.symlinkSync(path.join(ROOT, '.claude'), path.join(COPY, '.claude'));
for (const f of fs.readdirSync(path.join(ROOT, 'technical_knowledge_base'))) if (f !== 'pages.json') fs.symlinkSync(path.join(ROOT, 'technical_knowledge_base', f), path.join(KB, f));
// build that copy with these lists of former paths (page -> paths)
function buildMoved(former) {
  const doc = JSON.parse(fs.readFileSync(path.join(ROOT, 'technical_knowledge_base/pages.json'), 'utf8'));
  for (const [p, list] of Object.entries(former)) doc.pages.find(x => x.path === 'technical_knowledge_base/' + p).former = list;
  fs.writeFileSync(path.join(KB, 'pages.json'), JSON.stringify(doc));
  return spawnSync('python3', [path.join(COPY, 'html_utils/build_site.py'), path.join(MOVED_DIR, 'technical_knowledge_base'), '/technical_knowledge_base/'], { encoding: 'utf8' });
}
// another page, moved out of What's new, whose pages also had a reference/ address
const OTHER = path.posix.join(PAGE, '../loss_functions'), OLD_NEWS = 'whats_new/articles/a_piece_that_moved';
{ const r = buildMoved({ [PAGE]: OLD.map(p => 'technical_knowledge_base/' + p), [OTHER]: ['technical_knowledge_base/' + OLD_NEWS] }); if (r.status) { console.error('the site with a moved page did not build:\n' + r.stdout + r.stderr); process.exit(2) } }
const movedSite = http.createServer((req, res) => {
  const [p, query] = decodeURIComponent(req.url).split('?'), f = path.join(MOVED_DIR, p.endsWith('/') ? p + 'index.html' : p);
  if (query === 'cached' && OLD_IDS.includes(p)) { res.writeHead(200, { 'content-type': TYPES['.html'] }); res.end(fs.readFileSync(path.join(MOVED_DIR, PAGE_ID, 'index.html'), 'utf8').replace(/<meta name="kb-former"[^>]*>/, '')); return }
  if (!f.startsWith(MOVED_DIR + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { res.writeHead(404); res.end(); return }
  res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
});
await new Promise(r => movedSite.listen(0, '127.0.0.1', r));
const MOVED = `http://127.0.0.1:${movedSite.address().port}`; LOCAL.add(MOVED);

// ---------------- the outside world, faked
const CORS = { 'access-control-allow-origin': '*' };
// Claude: each request gets the next line a check queued with say(); a request with nothing queued is one nobody asked for
function fakeClaude(complain) {
  const requests = [], lines = [];
  const sse = (type, d) => `event: ${type}\ndata: ${JSON.stringify({ type, ...d })}\n\n`;
  const fake = { requests, refuse: false, fail500: false, say: line => lines.push(line),
    answer(route) {
      if (fake.refuse) return route.fulfill({ status: 401, headers: CORS, json: { type: 'error', error: { type: 'authentication_error', message: 'invalid x-api-key' } } });
      if (fake.fail500 && route.request().method() === 'POST') { fake.fail500 = false; return route.fulfill({ status: 500, headers: CORS, json: { type: 'error', error: { type: 'api_error', message: 'Internal server error' } } }) }
      if (route.request().method() === 'GET') return route.fulfill({ headers: CORS, json: { data: [], has_more: false } });   // the free check of the key: the models list
      const body = route.request().postDataJSON(), text = lines.length ? lines.shift() : 'Nobody asked for this.';
      if (text === 'Nobody asked for this.') complain('a request to Claude that no check asked for');
      requests.push({ body, headers: route.request().headers() });
      const message = { id: 'msg_test', type: 'message', role: 'assistant', model: body.model }, usage = { input_tokens: 900, output_tokens: 12 };
      if (!body.stream) return route.fulfill({ headers: CORS, json: { ...message, content: [{ type: 'text', text }], stop_reason: 'end_turn', usage } });
      return route.fulfill({ headers: CORS, contentType: 'text/event-stream', body:
        sse('message_start', { message: { ...message, content: [], stop_reason: null, usage: { ...usage, output_tokens: 1 } } }) +
        sse('content_block_start', { index: 0, content_block: { type: 'text', text: '' } }) +
        (text.match(/\S+\s*/g) || []).map(w => sse('content_block_delta', { index: 0, delta: { type: 'text_delta', text: w } })).join('') +
        sse('content_block_stop', { index: 0 }) +
        sse('message_delta', { delta: { stop_reason: 'end_turn', stop_sequence: null }, usage: { output_tokens: 12 } }) +
        sse('message_stop', {}) });
    } };
  return fake;
}
// the notes repo: path -> {sha, content (base64)}. write() is a save from another device; conflictOnce turns the next good save away
// once, as GitHub does when the file changed after it was read
function fakeRepo() {
  const files = new Map(), repo = { files, saves: [], conflictOnce: false, down: '' };   // down: a file that cannot be read for now
  let n = 0;
  const put = (p, content) => files.set(p, { sha: 'sha' + ++n, content });
  repo.read = p => files.has(p) ? JSON.parse(Buffer.from(files.get(p).content, 'base64').toString()) : null;
  repo.write = (p, data) => put(p, Buffer.from(JSON.stringify(data)).toString('base64'));
  repo.answer = route => {
    const rq = route.request(), m = new URL(rq.url()).pathname.match(/^\/repos\/khalit7\/kb-notes(?:\/contents\/(.+))?$/);
    const send = (status, json) => route.fulfill({ status, headers: CORS, json });
    if (rq.headers().authorization !== 'Bearer ' + TOKEN) return send(401, { message: 'Bad credentials' });
    if (!m || !/^(GET|PUT)$/.test(rq.method())) return send(404, { message: 'Not Found' });
    if (!m[1]) return send(200, { full_name: 'khalit7/kb-notes' });   // the repo itself: asked for when a file is missing
    const p = decodeURIComponent(m[1]), f = files.get(p);
    if (p === repo.down) return send(500, { message: 'Server Error' });
    if (rq.method() === 'GET') return f ? send(200, { path: p, sha: f.sha, content: f.content, encoding: 'base64' }) : send(404, { message: 'Not Found' });
    const body = rq.postDataJSON();
    if (f && body.sha === f.sha && repo.conflictOnce) { repo.conflictOnce = false; put(p, f.content) }   // the same content under a new sha
    const fits = !f || body.sha === files.get(p).sha; repo.saves.push((fits ? 'saved ' : 'turned away ') + p);
    if (!fits) return send(409, { message: p + ' does not match ' + body.sha });
    put(p, body.content); return send(f ? 200 : 201, { content: { path: p, sha: files.get(p).sha } });
  };
  return repo;
}

// ---------------- checks
let ok = 0, failed = 0;
async function check(name, fn) {
  try { await fn(); ok++; console.log('ok   ' + name) }
  catch (e) { failed++; console.log('FAIL ' + name + ': ' + why(e)) }
}
// an error in one line; a Playwright timeout also says what it was waiting for
const why = e => { const l = String(e.message || e).split('\n'), w = l.find(x => /^\s*- waiting for /.test(x)); return l[0] + (w ? ' (' + w.trim().slice(2) + ')' : '') };
const same = (got, want, what) => assert.deepEqual(got, want, `${what} is ${JSON.stringify(got)}, not ${JSON.stringify(want)}`);
const sleep = ms => new Promise(r => setTimeout(r, ms));
// wait for something that is not on screen: a record saved in the browser, a file in the fake repo
async function until(what, fn, ms = 6000) {
  for (const t0 = Date.now(); ; await sleep(60)) { const v = await fn(); if (v) return v; if (Date.now() - t0 > ms) throw new Error('timed out waiting for ' + what) }
}
const live = (recs, k) => Object.values(recs || {}).filter(r => r.k === k && !r.del);
const texts = message => typeof message.content === 'string' ? message.content : message.content.filter(b => b.type === 'text').map(b => b.text).join('\n');

// one visit: a fresh context with these localStorage values and the fakes in place of the outside world; it ends with the check every visit shares
async function visit(browser, name, prefs, fn, origin = ORIGIN, { repo = fakeRepo(), ...opts } = {}) {   // repo: another visit's, for a second device
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, ...opts,
    storageState: { cookies: [], origins: [{ origin, localStorage: Object.entries({ 'kbBuddy.min': '0', ...prefs }).map(([name, value]) => ({ name, value })) }] } });
  context.setDefaultTimeout(8000);
  const errors = [], claude = fakeClaude(e => errors.push(e));
  // WebKit reports a request to the test's own server that a reload cancels as "access control checks"; a same-origin request cannot fail
  // those checks for real, so only that case is let through
  context.on('weberror', e => { const m = e.error().message; if (!/127\.0\.0\.1:\d+\/\S* due to access control checks/.test(m)) errors.push('script error: ' + m) });
  // the browser logs every 404 and 409 as a console error. Expected ones: a file not in the fake repo yet, a save turned away, and
  // kb_index.json (the search index build_site.py writes at the site's root, not in the working tree: the buddy looks for it and goes on)
  context.on('console', m => { if (m.type() === 'error' && !(m.text().startsWith('Failed to load resource') && /^https:\/\/api\.(github|anthropic)\.com\/|\/kb_index\.json$|\/pagefind\//.test(m.location().url))) errors.push('console error: ' + m.text()) });
  await context.route(url => /^https?:$/.test(url.protocol) && !LOCAL.has(url.origin), route => {
    const host = new URL(route.request().url()).hostname;
    if (host === 'api.anthropic.com') return claude.answer(route);
    if (host === 'api.github.com') return repo.answer(route);
    if (host === 'fonts.googleapis.com') return route.fulfill({ contentType: 'text/css', body: '' });
    errors.push('outside request: ' + route.request().url()); return route.abort();
  });
  try { await fn({ context, claude, repo }) } catch (e) { errors.push('the visit stopped: ' + why(e)) }
  await check(name + ': no script error, console error, outside request or Claude request nobody asked for', () => assert(!errors.length, errors.join('; ')));
  await context.close();
}
const openPage = async context => { const page = await context.newPage(); await page.goto(PAGE_URL); return page };

// ---------------- what a reader does, and what the page shows
// the buddy has read its records: the notebook's first page is mounted
const ready = page => page.waitForSelector('#kbBuddy .kd-pg', { state: 'attached' });
// the first n paragraphs of running text on screen: wide, several lines, nothing over them
async function paragraphs(page, n) {
  const at = await page.evaluate(() => [...document.querySelectorAll('p')].map((p, i) => { const r = p.getBoundingClientRect();
    return r.width > 300 && r.height > 50 && r.top > 100 && r.bottom < innerHeight && p.textContent.trim().length > 150 && p.contains(document.elementFromPoint(r.left + 30, r.top + 14)) ? i : -1 }).filter(i => i >= 0));
  assert(at.length >= n, `the page shows ${at.length} plain paragraphs on its first screen, the test needs ${n}`);
  return at.slice(0, n).map(i => page.locator('p').nth(i));
}
// press on an element and drag to the right: with the pen that draws a stroke, with the hand it selects text
async function drag(page, el, { x = 30, y = 14, dx = 170, dy = 0 } = {}) {
  await el.hover({ position: { x, y } });   // waits until the element is laid out and nothing covers the spot
  const b = await el.boundingBox();
  await page.mouse.down(); await page.mouse.move(b.x + x + dx, b.y + y + dy, { steps: 8 }); await page.mouse.up();
}
async function tool(page, t) { const b = page.locator(`#kbBar [data-t=${t}]`); if (await b.getAttribute('aria-pressed') !== 'true') await b.click() }   // a second tap would put it back
const stroke = async (page, el) => { await tool(page, 'pen'); await drag(page, el, { dy: 16 }) };   // a slanted line over its first lines
const select = async (page, para) => { await tool(page, 'hand'); await drag(page, para, { x: 12, dx: 250 }) };   // part of its first line: the Ask box opens
async function ask(page, para, question) { await select(page, para); await page.fill('#kbAskPop input', question); await page.press('#kbAskPop input', 'Enter') }
// wait for a condition in the page; a timeout says what was wanted
const shows = (page, what, fn, arg, timeout) => page.waitForFunction(fn, arg, { timeout }).catch(() => { throw new Error(what) });
// wait until the elements matching a selector are shown and read exactly these texts, in order
const reads = (page, sel, ...want) => page.waitForFunction(([sel, want]) => { const es = [...document.querySelectorAll(sel)];
  return es.length === want.length && es.every((e, i) => e.getClientRects().length && e.textContent.trim() === want[i]) }, [sel, want])
  .catch(async () => { throw new Error(`${sel} reads ${JSON.stringify(await page.$$eval(sel, es => es.map(e => e.textContent.trim().slice(0, 80))))}, not ${JSON.stringify(want)}`) });
// a notice about the notes store in the toast: it says this, whole (not cut off, inside the screen)
async function notice(page, part, timeout) {
  await shows(page, `the toast never said "${part}"`, part => { const t = document.getElementById('kbToast'); return t && !t.hidden && t.textContent.includes(part) }, part, timeout);
  const wrong = await page.$eval('#kbToast', t => { const r = t.getBoundingClientRect();
    return t.scrollWidth > t.clientWidth + 1 || t.scrollHeight > t.clientHeight + 1 ? 'cut off' : r.left < 0 || r.top < 0 || r.right > innerWidth || r.bottom > innerHeight ? 'partly off the screen' : '' });
  assert(!wrong, `the toast saying "${part}" is ${wrong}`);
}
// the pen strokes showing on the page (a highlight made from a selection is drawn from its words, its own stroke hidden)
const strokes = page => page.$$eval('#kbMarks > path', ps => ps.filter(p => p.style.display !== 'none').length);
// the notes store in IndexedDB as [version, rows], read through a connection of our own that is closed at once ([0, []]: there is none).
// While something holds the store this read would wait for ever, so it gives up after 3 s
const store = page => page.evaluate(() => new Promise((res, rej) => {
  const r = indexedDB.open('kbDiary');
  setTimeout(() => rej(new Error('the notes store cannot be read: something holds it')), 3000);
  r.onupgradeneeded = () => r.transaction.abort();   // none there now: do not make one
  r.onerror = () => res([0, []]);
  r.onsuccess = () => { const d = r.result, done = rows => { d.close(); res([d.version, rows]) };
    try { const q = d.transaction('recs').objectStore('recs').getAll(); q.onsuccess = () => done(q.result); q.onerror = () => done([]) } catch (e) { done([]) } };
}));
// this page's records as the buddy saved them there (id: the address they are kept under)
const savedRecs = async (page, id = PAGE_ID) => ((await store(page))[1].find(row => row.page === id) || {}).recs || {};
const saved = (page, what, test, id) => until(what + ' to be saved in the browser', async () => test(await savedRecs(page, id)));

// ---------------- the visits
async function firstVisit({ context, claude, repo }) {
  served.length = 0; const page = await openPage(context);
  const focused = () => page.evaluate(() => document.activeElement && document.activeElement.id);
  let para = [];
  await check('1 no key and no token: the toolbar loads, and its Claude and sync buttons say Claude key and Sync key', async () => {
    await page.waitForSelector('#kbBar'); await ready(page);
    assert(served.includes('/html_utils/kb_buddy.js'), 'the buddy did not come from html_utils/kb_buddy.js');
    same(await page.evaluate(() => ['#kbOvw', '#kbBuddy', '#kbToast', '#kbAskPop', '#kbChg', '#kbUndo', '#kbOrig', '#kbBlkPop', '#kbHandle', '.kb-note'].filter(q => [...document.querySelectorAll(q)].some(e => e.getClientRects().length))), [], 'what else of the buddy shows');
    await reads(page, '#kbBar [data-b=claude] span', 'Claude key'); await reads(page, '#kbBar [data-b=sync] .kb-lbl', 'Sync key');
    same([await page.getAttribute('#kbBar [data-b=claude]', 'data-k'), await page.getAttribute('#kbBar [data-b=sync]', 'data-s')], ['missing', 'missing'], 'the two buttons\' states');
  });
  await check('1 no key, no AI: a selection is a plain highlight (no Ask box), no Conversations button, no Tom Riddle', async () => {
    para = await paragraphs(page, 1); await select(page, para[0]); await sleep(900);
    assert(await page.$eval('#kbAskPop', p => p.hidden || !p.getClientRects().length), 'the Ask box opened without a key');
    assert(await page.evaluate(() => { const s = getSelection(); return !!s && !s.isCollapsed }), 'the selection is not kept as a plain one');
    assert(await page.locator('#kbBar [data-b=over]').isHidden(), 'Conversations shows without a key');
    await page.evaluate(() => getSelection().removeAllRanges());
    await page.click('#kbBar [data-b=notebook]'); assert(await page.locator('#kbBuddy [data-a=riddle]').isHidden(), 'Tom Riddle shows without a key'); await page.click('#kbBar [data-b=notebook]');
  });
  await check('1 without a key a pen stroke is a note: nothing opens, nothing is sent, no Send button', async () => {
    para = await paragraphs(page, 1); await stroke(page, para[0]); await sleep(1500);
    assert(await page.$eval('#kbBuddy', P => P.hidden), 'a panel opened by itself'); same(claude.requests.length, 0, 'the requests to Claude');
    assert(await page.locator('#kbBar [data-b=send]').isHidden(), 'Send shows without a key');
    await saved(page, 'the mark', R => live(R, 'mark').length === 1);
  });
  await check('1 Claude key on the toolbar: Settings with the cursor in the key field; saving it goes back to the page', async () => {
    await tool(page, 'hand'); await page.click('#kbBar [data-b=claude]'); await reads(page, '#kbBuddy .kb-h > b', 'Settings');
    same(await focused(), 'kbBuddyKey', 'the field with the cursor'); await reads(page, '#kbBuddyKey + .kb-row .kb-meta', 'Needed to ask Claude');
    await page.fill('#kbBuddyKey', KEY); await page.click('#kbBuddy [data-a=save]');
    assert(await page.$eval('#kbBuddy', P => P.hidden), 'Settings stayed open'); await reads(page, '#kbBar [data-b=claude] span', 'Ask');
    assert(await page.locator('#kbBar [data-b=over]').isVisible(), 'Conversations did not come with the key');
    await sleep(1500); same(claude.requests.length, 0, 'the requests to Claude (the mark made without a key stays a note)');
  });
  await check('1 a key the API refuses turns the Claude button into Fix Claude key, which opens the key field', async () => {
    claude.refuse = true; await ask(page, para[0], 'Is this key good?');
    await reads(page, '#kbBar [data-b=claude] span', 'Fix Claude key'); same(await page.getAttribute('#kbBar [data-b=claude]', 'data-k'), 'bad', 'the Claude button\'s state');
    claude.refuse = false; await page.click('#kbBar [data-b=claude]'); await reads(page, '#kbBuddy .kb-h > b', 'Settings');
    same(await focused(), 'kbBuddyKey', 'the field with the cursor'); await reads(page, '#kbBuddyKey + .kb-row .kb-meta', 'Not accepted: paste a new key'); await page.fill('#kbBuddyKey', KEY); await page.click('#kbBuddy [data-a=save]');
    await reads(page, '#kbBar [data-b=claude] span', 'Ask');
  });
  await check('1 a refused key shows Fix Claude key as soon as a page opens (checked once per tab, before any question)', async () => {
    claude.refuse = true; const other = await openPage(context); await other.waitForSelector('#kbBar');
    await reads(other, '#kbBar [data-b=claude] span', 'Fix Claude key'); claude.refuse = false; await other.close();
  });
  await check('1 Sync key opens the token field; a refused token says Fix sync key; a good one syncs', async () => {
    await page.click('#kbBar [data-b=sync]'); await reads(page, '#kbBuddy .kb-h > b', 'Settings'); same(await focused(), 'kbBuddyGh', 'the field with the cursor');
    await page.fill('#kbBuddyGh', 'github_pat_test_refused'); await page.click('#kbBuddy [data-a=ghsave]');
    assert(await page.$eval('#kbBuddy', P => P.hidden), 'Settings stayed open'); await reads(page, '#kbBar [data-b=sync] .kb-lbl', 'Fix sync key');
    await page.click('#kbBar [data-b=sync]'); same(await focused(), 'kbBuddyGh', 'the field with the cursor');
    await page.fill('#kbBuddyGh', TOKEN); await page.click('#kbBuddy [data-a=ghsave]');
    await shows(page, 'the sync button never said synced', () => document.querySelector('#kbBar [data-b=sync]').dataset.s === 'ok');
    assert(live((repo.read(PAGE_FILE) || {}).records, 'mark').some(m => !m.sel), 'the pen mark made without a key is not in the notes repo');
  });
}

async function reading({ context, claude }) {
  const page = await openPage(context);
  const Q1 = 'Why does this matter?', A1 = 'Because the gradient passes through it.', Q2 = 'And in one line?', A2 = 'A flat slope stops learning.';
  let para = [], before = 0;
  await check('2 with a key: the toolbar appears', async () => { await page.waitForSelector('#kbBar'); await ready(page); para = await paragraphs(page, 2) });
  await check('3 the selection\'s Ask box: its question, Draw and Send, and the paragraph row at once; no one-tap prompts, no picture row', async () => {
    await select(page, para[1]); await page.waitForSelector('#kbAskPop:not([hidden])');
    const vis = q => page.$eval('#kbAskPop', (p, q) => { const e = p.querySelector(q); return !!(e && e.getClientRects().length) }, q);
    same([await vis('input'), await vis('[data-draw]'), await vis('[data-ask]'), await vis('.kb-blk'), await vis('.kb-chips'), await vis('.kb-vrow')], [true, true, true, true, false, false], 'the question, Draw, Send, the paragraph row, prompts, picture row');
    same(await page.$eval('#kbAskPop [data-ask]', b => b.textContent), '\u2191', 'the Send button');
    await page.press('#kbAskPop input', 'Escape'); await shows(page, 'Escape did not close the box', () => document.getElementById('kbAskPop').hidden);
  });
  await check('3 a picture asked for in the selection\'s Ask box asks where it goes, with its buttons', async () => {
    await select(page, (await paragraphs(page, 2))[1]); await page.waitForSelector('#kbAskPop:not([hidden])');
    await page.fill('#kbAskPop input', 'Draw a diagram of this.'); await page.press('#kbAskPop input', 'Enter');
    await shows(page, 'the where-row has no buttons', () => [...document.querySelectorAll('#kbAskPop .kb-where button')].filter(b => b.getClientRects().length).length >= 2);
    await page.press('#kbAskPop input', 'Escape').catch(() => {}); await page.evaluate(() => { document.getElementById('kbAskPop').hidden = true }); await page.reload(); await ready(page);
  });
  await check('3 ask about a selected passage: the request to Claude, and the streamed answer in a note', async () => {
    claude.say(A1); await ask(page, para[0], Q1);
    await reads(page, '.kb-note .kb-nq', Q1); await reads(page, '.kb-note .kb-na', A1);
    const { body, headers } = claude.requests.at(-1), doc = body.messages[0].content[0];
    same(body.model, 'claude-opus-5-5', 'the model'); same(headers['x-api-key'], KEY, 'the x-api-key header');
    same(headers['anthropic-dangerous-direct-browser-access'], 'true', 'the anthropic-dangerous-direct-browser-access header');
    same([body.messages[0].role, doc.type], ['user', 'document'], 'the start of the first message');
    same(doc.citations, { enabled: true }, 'citations on the page document'); same(doc.cache_control, { type: 'ephemeral', ttl: '1h' }, 'cache_control on the page document');
    assert(texts(body.messages.at(-1)).includes(Q1), 'the question is not in the request');
    await saved(page, 'the answer', R => live(R, 'note').some(n => n.turns.length === 1 && n.turns[0].a === A1));
  });
  await check('3 the note reads as a chat: Claude in the page\'s own font, the question in a bubble on the right', async () => {
    const st = await page.evaluate(() => { const a = document.querySelector('.kb-note.kb-active .kb-na'), q = document.querySelector('.kb-note.kb-active .kb-nq'), b = document.querySelector('.kb-note.kb-active .kb-nb'), ra = q.getBoundingClientRect(), rb = b.getBoundingClientRect();
      return { font: getComputedStyle(a).fontFamily, right: Math.round(rb.right - ra.right), left: Math.round(ra.left - rb.left), tint: getComputedStyle(q).backgroundColor } });
    assert(!/Caveat|cursive/i.test(st.font), 'Claude writes in handwriting: ' + st.font);
    assert(st.right < 30 && st.left > 30 && !/rgba\(0, 0, 0, 0\)|transparent/.test(st.tint), 'the question is not a bubble on the right: ' + JSON.stringify(st));
  });
  await check('3 a follow-up in the note sends the earlier turn, and its answer shows too', async () => {
    claude.say(A2); await page.fill('.kb-note .kb-nf input', Q2); await page.press('.kb-note .kb-nf input', 'Enter');
    await reads(page, '.kb-note .kb-nq', Q1, Q2); await reads(page, '.kb-note .kb-na', A1, A2);
    const { messages } = claude.requests.at(-1).body;
    for (const t of [Q1, A1, Q2]) assert(texts(messages.at(-1)).includes(t), `"${t}" is not in the follow-up's message`);
    same(messages[0].content[0].type, 'document', 'the start of the first message');
  });
  await check('4 after a reload the note is still there, questions and answers', async () => {
    await saved(page, 'the follow-up', R => live(R, 'note').some(n => n.turns.length === 2 && n.turns[1].a === A2));
    await page.reload(); await ready(page);
    await page.click('.kb-note .kb-dot');   // a note not being read is a numbered dot
    await reads(page, '.kb-note .kb-nq', Q1, Q2); await reads(page, '.kb-note .kb-na', A1, A2);
    await page.click('.kb-note [data-n=close]');
  });
  await check('4 x on a note beside a passage closes it to its dot; Delete is in its full screen, and the toolbar\'s Undo brings it back', async () => {
    await page.click('.kb-note .kb-dot'); await page.waitForSelector('.kb-note.kb-active'); await page.click('.kb-note.kb-active [data-n=close]');
    await shows(page, 'x did not close the note to its dot', () => !document.querySelector('.kb-note.kb-active') && document.querySelectorAll('.kb-note').length === 1);
    await page.click('.kb-note .kb-dot'); await page.click('.kb-note.kb-active [data-n=max]'); await page.click('.kb-note.kb-max [data-n=del]');
    await shows(page, 'Delete did not delete the note', () => !document.querySelector('.kb-note'));
    await reads(page, '#kbUndo span', 'Conversation deleted');
    await page.click('#kbBar [data-b=undo]'); await shows(page, 'Undo did not bring the note back', () => document.querySelectorAll('.kb-note').length === 1);
  });
  await check('4 under an answer: the follow-up box with Draw and Send, no one-tap prompts or picture row (with the cursor in it too); Escape closes the note', async () => {
    await page.click('.kb-note .kb-dot'); await page.waitForSelector('.kb-note.kb-active');
    await page.focus('.kb-note.kb-active .kb-nf input'); await sleep(400);
    same(await page.$eval('.kb-note.kb-active', e => [!!e.querySelector('.kb-chips'), !!e.querySelector(':scope > .kb-vrow'), !!e.querySelector('.kb-nf [data-n=draw]').getClientRects().length, !!e.querySelector('.kb-nf [type=submit]').getClientRects().length]), [false, false, true, true], 'prompts, picture row, Draw, Send');
    await page.keyboard.press('Escape'); await shows(page, 'Escape did not close the note', () => !document.querySelector('.kb-note.kb-active'));
  });
  await check('5 a pen stroke on the page makes a mark', async () => {
    before = await strokes(page); await stroke(page, para[1]);
    same(await strokes(page), before + 1, 'the number of strokes on the page'); await saved(page, 'the mark', R => live(R, 'mark').some(m => !m.sel));
  });
  await check('5 nothing goes to Claude by itself: the stroke waits, and Send shows (on a minimised toolbar too)', async () => {
    const n = claude.requests.length; await sleep(4000); same(claude.requests.length, n, 'the requests to Claude 4 s after the stroke');
    assert(await page.locator('#kbBar [data-b=send]').isVisible(), 'Send does not show');
    await page.click('#kbBar [data-b=min]'); assert(await page.locator('#kbBar [data-b=send]').isVisible(), 'Send does not show on the minimised toolbar'); await page.click('#kbBar [data-b=min]');
  });
  await check('5 Undo removes it', async () => { await page.click('#kbBar [data-b=undo]'); same(await strokes(page), before, 'the number of strokes on the page') });
  await check('5 a mark made just before leaving the page is kept', async () => {
    const all = () => page.evaluate(() => document.querySelectorAll('#kbMarks > path').length), n0 = await all();
    await stroke(page, para[1]); await page.reload(); await ready(page);   // at once, as when a link is tapped right after drawing
    await shows(page, 'the mark made just before leaving is gone', n => document.querySelectorAll('#kbMarks > path').length === n + 1, n0);
    await page.click('#kbBar [data-b=undo]');
  });
  await check('6 notebook: ink sent to Claude gets its reply on the paper', async () => {
    const reply = 'A line, drawn with care.';
    await page.click('#kbBar [data-b=notebook]'); await tool(page, 'pen'); await drag(page, page.locator('#kbBuddy .kd-pg canvas').first(), { x: 80, y: 90, dy: 16 });
    claude.say('<at>A</at><read>[a slanted line]</read>' + reply); await page.click('#kbBar [data-b=send]');
    await reads(page, '#kbBuddy .kd-reply', reply);
    assert(claude.requests.at(-1).body.messages.at(-1).content.some(b => b.type === 'image' && b.source.media_type === 'image/png'), 'the ink was not sent as a picture');
  });
  await check('6 a loop round ink in the notebook: its question goes to Claude with its pictures, and the answer comes on the paper', async () => {
    const reply2 = 'That is the line you drew.', b = await page.locator('#kbBuddy .kd-pg canvas').first().boundingBox();
    await tool(page, 'lasso'); await page.mouse.move(b.x + 60, b.y + 70); await page.mouse.down();
    for (const [x, y] of [[280, 70], [280, 130], [60, 130], [60, 72]]) await page.mouse.move(b.x + x, b.y + y, { steps: 5 });
    await page.mouse.up(); await page.waitForSelector('#kbBuddy .kb-selbar input');
    claude.say('<at>A</at><read>[the line]</read>' + reply2); await page.fill('#kbBuddy .kb-selbar input', 'What is this?'); await page.press('#kbBuddy .kb-selbar input', 'Enter');
    await shows(page, 'the loop\'s answer is not on the paper', () => [...document.querySelectorAll('#kbBuddy .kd-reply')].some(r => /line you drew/.test(r.textContent)));
    const c = claude.requests.at(-1).body.messages.at(-1).content;
    assert(c.filter(x => x.type === 'image').length >= 2 && c.some(x => x.type === 'text' && /What is this\?/.test(x.text)), 'the loop\'s question or its pictures were not sent');
    await tool(page, 'hand');
  });
  await check('6 a drawing sent with a notebook loop\'s question goes on the paper as their ink', async () => {
    const s0 = live(await savedRecs(page), 'stroke').length, b = await page.locator('#kbBuddy .kd-pg canvas').first().boundingBox();
    await tool(page, 'lasso'); await page.mouse.move(b.x + 60, b.y + 70); await page.mouse.down();
    for (const [x, y] of [[280, 70], [280, 130], [60, 130], [60, 72]]) await page.mouse.move(b.x + x, b.y + y, { steps: 5 });
    await page.mouse.up(); await page.waitForSelector('#kbBuddy .kb-selbar [data-s=draw]'); await page.click('#kbBuddy .kb-selbar [data-s=draw]'); await page.waitForSelector('#kbSheet:not([hidden])');
    const c = page.locator('#kbSheet .kb-shc'); await drag(page, c, { x: 50, y: 40, dx: 120, dy: 0 }); await drag(page, c, { x: 50, y: 80, dx: 120, dy: 0 });
    claude.say('<at>A</at><read>[two lines]</read>Two lines.'); await page.fill('#kbSheet .kb-shf input', 'And these?'); await page.press('#kbSheet .kb-shf input', 'Enter');
    await shows(page, 'the answer is not on the paper', () => [...document.querySelectorAll('#kbBuddy .kd-reply')].some(r => /Two lines\./.test(r.textContent)));
    await saved(page, 'the drawing as strokes on the paper', R => live(R, 'stroke').length === s0 + 2);
    { const st = live(await savedRecs(page), 'stroke'), bx = s => { const xs = s.p.map(q => q[0]), ys = s.p.map(q => q[1]); return [Math.min(...xs) - 4, Math.min(...ys) - 4, Math.max(...xs) + 4, Math.max(...ys) + 4] };
      const tmax = Math.max(...st.map(s => s.t || 0)), nw = st.filter(s => s.t === tmax).map(bx), old = st.filter(s => s.t !== tmax).map(bx);
      assert(nw.length === 2 && nw.every(A => old.every(B => A[2] < B[0] || B[2] < A[0] || A[3] < B[1] || B[3] < A[1])), 'the drawing was put over what is written on the paper') }
    await tool(page, 'hand');
  });
  await check('7 Tom Riddle\'s diary: a typed line gets its reply, written out in full', async () => {
    const reply = 'How curious. Do go on.';
    await page.click('#kbBuddy [data-a=riddle]'); claude.say('<read>Hello, diary</read>' + reply);
    await page.fill('#kbBuddy .kr-form input', 'Hello, diary'); await page.press('#kbBuddy .kr-form input', 'Enter');
    await shows(page, 'the diary did not write its reply out', t => { const s = document.querySelector('#kbBuddy .kr-say'), ls = [...s.querySelectorAll('.kr-w > span')];
      return s.textContent === t && ls.every(l => l.classList.contains('kr-in')) }, reply);
    assert(texts(claude.requests.at(-1).body.messages.at(-1)).includes('Hello, diary'), 'the typed line is not in the request');
  });
  await check('8 Conversations lists the note', async () => {
    await page.click('#kbBar [data-b=over]'); await reads(page, '#kbOvw .kb-ovc b', Q1);
    assert((await page.textContent('#kbOvw .kb-ovc')).includes(A1), 'the answer is not on the note\'s card'); await page.click('#kbOvw [data-o=close]');
  });
  await check('8 a paragraph hidden from its Ask box: the Page changes list opens from Conversations and holds it', async () => {
    await select(page, para[1]); await page.waitForSelector('#kbAskPop:not([hidden])'); await page.focus('#kbAskPop input');   // the paragraph row shows once the box has the cursor
    await page.click('#kbAskPop .kb-blk [data-k=hide]');
    await page.click('#kbBar [data-b=over]'); await page.click('#kbOvw [data-o=chg]');
    await reads(page, '#kbBuddy .kb-h > b', 'Page changes'); same(await page.locator('#kbBuddy .kd-ov .kd-edi').count(), 1, 'the number of changes listed');
    await page.click('#kbBuddy [data-a=close]');
  });
  await check('9 Settings: the key field, the token field and the line on how long this browser keeps them', async () => {
    await page.click('#kbBar [data-b=set]'); await reads(page, '#kbBuddy .kb-h > b', 'Settings');
    await page.waitForSelector('#kbBuddyKey'); await page.waitForSelector('#kbBuddyGh');
    const kept = await page.evaluate(() => navigator.storage && navigator.storage.persisted ? navigator.storage.persisted() : false);
    const want = kept ? ['are kept on this device'] : context.browser().browserType().name() === 'webkit' ? ['Safari clears a site\'s saved data', 'It starts empty'] : [];
    if (want.length) await shows(page, `#kbKeep does not say "${want.join('" and "')}"`, want => { const e = document.getElementById('kbKeep'); return e && !e.hidden && want.every(w => e.textContent.includes(w)) }, want);
    else same(await page.$eval('#kbKeep', e => e.hidden ? '' : e.textContent), '', 'the line in #kbKeep');
    await page.click('#kbBar [data-b=notebook]'); await reads(page, '#kbBuddy .kb-h > b', 'Notebook');   // from Settings to the notebook
    await page.click('#kbBar [data-b=notebook]'); assert(await page.$eval('#kbBuddy', P => P.hidden), 'a second tap on Notebook did not close it');
  });
  await check('9 a side dock from before is the top; the toolbar dragged to a side docks at the top or the bottom', async () => {
    await page.evaluate(() => localStorage.setItem('kbBuddy.dock', JSON.stringify({ e: 'left', f: 0.5 }))); await page.reload(); await ready(page);
    const at = () => page.$eval('#kbBar', e => { const q = e.getBoundingClientRect(); return { top: Math.round(q.top), bottom: Math.round(innerHeight - q.bottom), wide: q.width > q.height } });
    let r = await at(); assert(r.top < 20 && r.wide, 'the toolbar is not along the top: ' + JSON.stringify(r));
    const dragTo = async (x, y) => { const g = await page.locator('#kbBar .kb-grip2').boundingBox(); await page.mouse.move(g.x + 5, g.y + 8); await page.mouse.down(); await page.mouse.move(x, y, { steps: 8 }); await page.mouse.up() };
    await dragTo(4, 700); r = await at(); assert(r.bottom < 20 && r.wide, 'dragged to the left, low down, it did not dock at the bottom: ' + JSON.stringify(r));
    await dragTo(1276, 120); r = await at(); assert(r.top < 20 && r.wide, 'dragged to the right, high up, it did not dock at the top: ' + JSON.stringify(r));
  });
  await check('9 without a key a page hides its conversations (dots, notes, highlights, Conversations), and shows them again with it', async () => {
    await page.evaluate(() => localStorage.removeItem('kbAsk.key')); await page.reload(); await ready(page);
    const st = () => page.evaluate(() => ({ notes: [...document.querySelectorAll('#kbNotes .kb-note')].filter(e => e.getClientRects().length).length, over: !!document.querySelector('#kbBar [data-b=over]').getClientRects().length, hl: [...document.querySelectorAll('.kb-selhl rect')].filter(e => e.getClientRects().length).length }));
    same(await st(), { notes: 0, over: false, hl: 0 }, 'what shows of the conversations without a key');
    await page.evaluate(k => localStorage.setItem('kbAsk.key', k), KEY); await page.reload(); await ready(page);
    const back = await st(); assert(back.notes >= 1 && back.over, 'the conversations did not come back with the key: ' + JSON.stringify(back));
  });
  await check('9 without a key Undo never takes back a hidden highlight: it is still there when the key is back', async () => {
    // a passage not highlighted yet (the start of the line is): a new highlight, on this visit's Undo stack
    const m0 = live(await savedRecs(page), 'mark').length, p = (await paragraphs(page, 1))[0]; claude.say('Short.');
    await tool(page, 'hand'); await drag(page, p, { x: 300, dx: 160 }); await page.fill('#kbAskPop input', 'And this one?'); await page.press('#kbAskPop input', 'Enter');
    await saved(page, 'the highlight', R => live(R, 'mark').length > m0); await sleep(500); const n0 = live(await savedRecs(page), 'mark').length;
    await page.keyboard.press('Escape'); await page.evaluate(() => localStorage.removeItem('kbAsk.key'));   // the key forgotten in this same visit: the highlight is still on the Undo stack
    for (let i = 0; i < 3; i++) await page.click('#kbBar [data-b=undo]');
    await sleep(800); same(live(await savedRecs(page), 'mark').length, n0, 'the marks saved after three Undos without a key');
    await page.evaluate(k => localStorage.setItem('kbAsk.key', k), KEY); await page.reload(); await ready(page);
    await page.click('#kbBar [data-b=over]'); await page.locator('#kbOvw .kb-ovc').filter({ hasText: 'And this one?' }).click(); await page.click('.kb-note.kb-max [data-n=del]'); await page.click('#kbOvw [data-o=close]');
  });
  await check('9 Draw in the selection\'s Ask box: Done keeps the drawing in the box; Send asks about the passage with the drawing and the words', async () => {
    const p = (await paragraphs(page, 1))[0]; await tool(page, 'hand'); await drag(page, p, { x: 280, dx: 140 }); await page.waitForSelector('#kbAskPop:not([hidden])');
    await page.click('#kbAskPop [data-draw]'); await page.waitForSelector('#kbSheet:not([hidden])');
    await drag(page, page.locator('#kbSheet .kb-shc'), { x: 50, y: 50, dx: 160, dy: 60 }); await page.click('#kbSheet [data-sk=done]');
    assert(!(await page.$eval('#kbAskPop', e => e.hidden)) && await page.$eval('#kbAskPop [data-draw]', b => b.classList.contains('kb-inked')), 'the drawing does not wait in the box');
    claude.say('That is the slope.'); await page.fill('#kbAskPop input', 'Like this?'); await page.click('#kbAskPop [data-ask]');
    await shows(page, 'the answer did not come', () => [...document.querySelectorAll('.kb-note.kb-active .kb-na')].some(a => /That is the slope/.test(a.textContent)));
    const last = claude.requests.at(-1).body.messages.at(-1).content;
    assert(last.some(b => b.type === 'text' && /drew this in the drawing sheet/.test(b.text)) && last.some(b => b.type === 'text' && /Like this\?/.test(b.text)), 'the drawing or the words were not sent');
    assert(await page.$eval('.kb-note.kb-active .kb-nq', q => /Like this\?/.test(q.textContent) && !!q.querySelector('svg')), 'the question does not show the words and the drawing');
    await page.keyboard.press('Escape'); await page.click('#kbBar [data-b=over]'); await page.locator('#kbOvw .kb-ovc').filter({ hasText: 'Like this?' }).click(); await page.click('.kb-note.kb-max [data-n=del]'); await page.click('#kbOvw [data-o=close]');
  });
  await check('9 a drawing left in a box that closes never moves to the next one; the next sheet\'s Undo brings it back; a tap outside the sheet is Done', async () => {
    const p = (await paragraphs(page, 1))[0]; await tool(page, 'hand'); await drag(page, p, { x: 280, dx: 140 }); await page.waitForSelector('#kbAskPop:not([hidden])');
    await page.click('#kbAskPop [data-draw]'); await page.waitForSelector('#kbSheet:not([hidden])');
    await drag(page, page.locator('#kbSheet .kb-shc'), { x: 50, y: 50, dx: 160, dy: 60 }); await page.click('#kbSheet [data-sk=done]');
    await page.press('#kbAskPop input', 'Escape'); await shows(page, 'Escape did not close the box', () => document.getElementById('kbAskPop').hidden);
    await drag(page, p, { x: 12, dx: 200 }); await page.waitForSelector('#kbAskPop:not([hidden])');
    assert(!(await page.$eval('#kbAskPop [data-draw]', b => b.classList.contains('kb-inked'))), 'the drawing moved to the next selection');
    await page.click('#kbAskPop [data-draw]'); await page.waitForSelector('#kbSheet:not([hidden])');
    assert(/Undo brings back/.test(await page.$eval('#kbSheet .kb-shint', e => e.textContent)), 'the sheet does not say that Undo brings the drawing back');
    await page.click('#kbSheet [data-sk=undo]'); same(await page.$$eval('#kbSheet .kb-shc path', ps => ps.length), 1, 'the strokes after Undo');
    await page.click('#kbSheet [data-sk=clear]'); await page.mouse.click(5, 300);
    assert(await page.$eval('#kbSheet', e => e.hidden), 'a tap outside the sheet did not close it');
    await page.press('#kbAskPop input', 'Escape'); await page.evaluate(() => getSelection().removeAllRanges());
  });
  await check('9 a drawing waiting in a conversation\'s box is still there after a reload', async () => {
    await page.click('.kb-note .kb-dot'); await page.waitForSelector('.kb-note.kb-active');
    await page.click('.kb-note.kb-active [data-n=draw]'); await page.waitForSelector('#kbSheet:not([hidden])');
    await drag(page, page.locator('#kbSheet .kb-shc'), { x: 50, y: 50, dx: 120, dy: 30 }); await page.click('#kbSheet [data-sk=done]');
    await sleep(700); await page.reload(); await ready(page);
    await page.click('.kb-note .kb-dot'); await page.waitForSelector('.kb-note.kb-active');
    assert(await page.$eval('.kb-note.kb-active [data-n=draw]', b => b.classList.contains('kb-inked')), 'the drawing did not wait in its box through a reload');
    await page.click('.kb-note.kb-active [data-n=draw]'); same(await page.$$eval('#kbSheet .kb-shc path', ps => ps.length), 1, 'the strokes after a reload');
    await page.click('#kbSheet [data-sk=clear]'); await page.click('#kbSheet [data-sk=done]'); await page.keyboard.press('Escape');
  });
  await check('9 a loop\'s bar on the page: its question, Draw and Send (no one-tap prompts, no picture row); its Draw opens the sheet', async () => {
    await tool(page, 'lasso'); const b = await (await paragraphs(page, 1))[0].boundingBox();
    await page.mouse.move(b.x + 4, b.y - 6); await page.mouse.down();
    for (const [x, y] of [[b.x + 260, b.y - 6], [b.x + 260, b.y + 30], [b.x + 4, b.y + 30], [b.x + 4, b.y - 4]]) await page.mouse.move(x, y, { steps: 5 });
    await page.mouse.up(); await page.waitForSelector('#kbPsel .kb-selbar');
    same(await page.$eval('#kbPsel .kb-selbar', e => [!!e.querySelector('input'), !!e.querySelector('[data-s=draw]'), !!e.querySelector('[data-s=ask]'), !!e.querySelector('.kb-chips'), !!e.querySelector('.kb-vrow')]), [true, true, true, false, false], 'the question, Draw, Send, prompts, picture row');
    await page.click('#kbPsel [data-s=draw]'); await page.waitForSelector('#kbSheet:not([hidden])'); await page.keyboard.press('Escape');
    assert(await page.$eval('#kbSheet', e => e.hidden), 'Esc did not close the sheet'); await page.click('#kbPsel [data-s=done]'); await tool(page, 'hand');
  });
  await check('9 the toolbar starts small (Ask, sync and +); + makes it full, and it stays full', async () => {
    await page.evaluate(() => { localStorage.removeItem('kbBuddy.min'); localStorage.removeItem('kbBuddy.lastTool') }); await page.reload(); await ready(page);
    const shown = () => page.evaluate(() => [...document.querySelectorAll('#kbBar > button')].filter(b => b.getClientRects().length).map(b => b.dataset.b || b.dataset.t));
    same(await shown(), ['claude', 'sync', 'min'], 'the buttons of the small toolbar');
    const xMin = () => page.$eval('#kbBar [data-b=min]', b => Math.round(b.getBoundingClientRect().left)), x0 = await xMin();
    await page.click('#kbBar [data-b=min]'); assert((await shown()).includes('pen') && (await shown()).includes('notebook'), 'the full toolbar did not show');
    const x1 = await xMin(); assert(Math.abs(x1 - x0) <= 2, 'the + and its \u2212 are not in the same place: ' + x0 + ' then ' + x1);
    await page.reload(); await ready(page); assert((await shown()).includes('pen'), 'the full toolbar was not remembered');
  });
  await check('9 the last pen used stays on the small toolbar, unpressed, and one tap turns it back on', async () => {
    await page.evaluate(() => { localStorage.removeItem('kbBuddy.min'); localStorage.setItem('kbBuddy.lastTool', 'hl'); localStorage.setItem('kbBuddy.tool', 'hand') }); await page.reload(); await ready(page);
    const st = () => page.evaluate(() => [...document.querySelectorAll('#kbBar > button')].filter(b => b.getClientRects().length).map(b => (b.dataset.b || b.dataset.t) + (b.getAttribute('aria-pressed') === 'true' ? '*' : '')));
    same(await st(), ['hl', 'claude', 'sync', 'min'], 'the small toolbar with the last pen');
    await page.click('#kbBar [data-t=hl]'); same(await st(), ['hl*', 'undo', 'claude', 'sync', 'min'], 'the small toolbar with that pen on');
    await page.click('#kbBar [data-t=hl]'); same(await st(), ['hl', 'claude', 'sync', 'min'], 'the small toolbar with it off again');
    await page.evaluate(() => { localStorage.setItem('kbBuddy.min', '0'); localStorage.removeItem('kbBuddy.lastTool') }); await page.reload(); await ready(page);
  });
  await check('9 the toolbar stays where it is let go, full or small, and + is still where \u2212 was', async () => {
    const at = () => page.evaluate(() => ({ left: Math.round(document.getElementById('kbBar').getBoundingClientRect().left), min: Math.round(document.querySelector('#kbBar [data-b=min]').getBoundingClientRect().left) }));
    const dragBy = async dx => { const g = await (await page.$('#kbBar .kb-grip2')).boundingBox(), x = g.x + g.width / 2, y = g.y + g.height / 2;
      await page.mouse.move(x, y); await page.mouse.down(); await page.mouse.move(x + dx / 2, y, { steps: 4 }); await page.mouse.move(x + dx, y, { steps: 4 }); await page.mouse.up(); await sleep(250) };
    const a0 = await at(); await dragBy(-120); const a1 = await at();
    assert(Math.abs(a1.left - (a0.left - 120)) <= 3, 'the full toolbar did not stay where it was let go: ' + a0.left + ' then ' + a1.left);
    await page.click('#kbBar [data-b=min]'); const a2 = await at(); assert(Math.abs(a2.min - a1.min) <= 2, 'the + is not where the \u2212 was: ' + a1.min + ' then ' + a2.min);
    await dragBy(-120); const a3 = await at(); assert(Math.abs(a3.left - (a2.left - 120)) <= 3, 'the small toolbar did not stay where it was let go: ' + a2.left + ' then ' + a3.left);
    await page.evaluate(() => { localStorage.removeItem('kbBuddy.dock'); localStorage.setItem('kbBuddy.min', '0') }); await page.reload(); await ready(page);
  });
  await check('9 resolving a note closes it to its tick', async () => {
    await page.click('.kb-note .kb-dot'); await page.waitForSelector('.kb-note.kb-active'); await page.click('.kb-note.kb-active [data-n=resolve]');
    await shows(page, 'the resolved note stayed open', () => { const e = document.querySelector('.kb-note'); return e && !e.classList.contains('kb-active') && e.classList.contains('kb-resolved') && !e.querySelector('.kb-nf').getClientRects().length });
  });
  await check('9 an empty answer to a passage question keeps it, with Try again (shown once, in its note)', async () => {
    claude.say(''); await page.evaluate(() => scrollTo(0, 0)); await ask(page, (await paragraphs(page, 1))[0], 'Say nothing here?');
    await shows(page, 'the question was not kept with No reply and Try again', () => { const e = document.querySelector('.kb-note.kb-active'); return e && /Say nothing here\?/.test(e.textContent) && /No reply/.test(e.textContent) && !/Not answered/.test(e.textContent) && e.querySelector('[data-n=retry]') });
    assert(!/No reply/.test(await page.$eval('#kbToast', e => e.hidden ? '' : e.textContent)), 'No reply shows twice (in the note and under the toolbar)');
  });
  await check('9 a server error shows once, in its open note, with Try again', async () => {
    await page.keyboard.press('Escape'); claude.fail500 = true; await ask(page, (await paragraphs(page, 1))[0], 'Will this fail?');
    await shows(page, 'the error is not in the note with Try again', () => { const e = document.querySelector('.kb-note.kb-active'); return e && /Will this fail\?/.test(e.textContent) && /Not answered/.test(e.textContent) && e.querySelector('[data-n=retry]') });
    assert(await page.$eval('#kbToast', e => e.hidden || !/Not answered|server/i.test(e.textContent)), 'the error shows twice (in the note and under the toolbar)');
  });
}

async function asking({ context, claude }) {
  const page = await openPage(context), card = '.kb-note.kb-gen.kb-active', box = card + ' .kb-nf input';
  const Q1 = 'What is this page about?', A1 = 'How a slope decides learning.', Q2 = 'And the gist in one line?', A2 = 'A flat slope stops learning.', Q3 = 'Which one do LLMs use?', A3 = 'Mostly SwiGLU.';
  const askIn = async (q, a) => { claude.say(a); await page.fill(box, q); await page.press(box, 'Enter') };
  await check('15 Ask on the toolbar: a card just under it on the right, the cursor in its box; nothing is kept before a question', async () => {
    await ready(page); await reads(page, '#kbBar [data-b=claude] span', 'Ask');
    await page.click('#kbBar [data-b=claude]'); await page.waitForSelector(card);
    same(await page.evaluate(() => { const a = document.activeElement; return a && a.closest('.kb-gen') ? a.placeholder : null }), 'Ask Claude about this page…', 'the box with the cursor');
    const at = await page.evaluate(() => { const c = document.querySelector('.kb-note.kb-gen.kb-active').getBoundingClientRect(), b = document.getElementById('kbBar').getBoundingClientRect(); return {gap:c.top - b.bottom, right:innerWidth - c.right} });
    assert(at.gap >= 0 && at.gap < 30 && at.right < 40, 'the card is not just under the toolbar on the right: ' + JSON.stringify(at));
    await sleep(600); same(live(await savedRecs(page), 'note').length, 0, 'the notes kept');
  });
  await check('15 a question: Claude is asked about the page (no passage), the answer streams into the card, which stays put while the page scrolls', async () => {
    await askIn(Q1, A1); await reads(page, card + ' .kb-nq', Q1); await reads(page, card + ' .kb-na', A1);
    const last = texts(claude.requests.at(-1).body.messages.at(-1));
    assert(last.includes(Q1) && last.includes('not about one passage'), 'the request does not ask about the page');
    const t0 = await page.$eval(card, e => Math.round(e.getBoundingClientRect().top)); await page.mouse.wheel(0, 900); await sleep(400);
    same(await page.$eval(card, e => Math.round(e.getBoundingClientRect().top)), t0, 'the card\'s top after the page scrolled');
    await saved(page, 'the conversation', R => live(R, 'note').some(n => n.g && n.turns.length === 1 && n.turns[0].a === A1));
  });
  await check('15 a follow-up in the card sends the earlier turn', async () => {
    await askIn(Q2, A2); await reads(page, card + ' .kb-na', A1, A2);
    const last = texts(claude.requests.at(-1).body.messages.at(-1)); for (const t of [Q1, A1, Q2]) assert(last.includes(t), `"${t}" is not in the follow-up`);
  });
  let moved = null;
  await check('15 the card can be dragged by its header; x closes it, and the conversation stays in Conversations', async () => {
    const b = await page.locator(card + ' .kb-nh b').boundingBox(); await page.mouse.move(b.x + 5, b.y + 5); await page.mouse.down(); await page.mouse.move(b.x - 300, b.y + 180, { steps: 8 }); await page.mouse.up();
    moved = await page.$eval(card, e => { const r = e.getBoundingClientRect(); return { x: Math.round(r.left), y: Math.round(r.top) } });
    await page.click(card + ' [data-n=close]'); await shows(page, 'x did not close the card', () => !document.querySelector('.kb-note.kb-gen.kb-active'));
    await page.click('#kbBar [data-b=over]'); await reads(page, '#kbOvw .kb-ovc b', Q1); await page.click('#kbOvw [data-o=close]');
  });
  await check('15 Ask again starts a new conversation, where the last card was put; Conversations lists both, as about the page', async () => {
    await page.click('#kbBar [data-b=claude]'); await page.waitForSelector(card);
    same(await page.$eval(card, e => { const r = e.getBoundingClientRect(); return { x: Math.round(r.left), y: Math.round(r.top) } }), moved, 'where the new card opened'); await shows(page, 'no new empty card', () => { const c = document.querySelector('.kb-note.kb-gen.kb-active'); return c && !c.querySelector('.kb-turn') });
    await askIn(Q3, A3); await reads(page, card + ' .kb-na', A3);
    const sent = claude.requests.at(-1).body.messages; same(sent.length, 1, 'the messages sent with a new conversation\'s first question');
    assert(![Q1, A1].some(x => JSON.stringify(sent).includes(x)), 'the other conversation on the page went with the new one');
    await page.click('#kbBar [data-b=over]'); await reads(page, '#kbOvw .kb-ovc b', Q1, Q3);
    same((await page.$$eval('#kbOvw .kb-ovc small', es => es.map(e => e.textContent))).filter(t => /^\u2733 About the page/.test(t)).length, 2, 'the cards that say they are about the page (an Ask conversation: no picture, its mark in the label)');
    same(await page.$$eval('#kbOvw .kb-ovc .kb-ovp', es => es.length), 0, 'the pictures on Ask conversations');
    await page.click('#kbOvw [data-o=close]');
  });
  await check('15 a card dragged to the bottom stays on the screen as its answer grows', async () => {
    await page.click('#kbBar [data-b=claude]'); await page.waitForSelector(card);
    const b = await page.locator(card + ' .kb-nh b').boundingBox(); await page.mouse.move(b.x + 5, b.y + 5); await page.mouse.down(); await page.mouse.move(b.x + 5, 880, { steps: 8 }); await page.mouse.up();
    claude.say('A long answer. '.repeat(26)); await page.fill(box, 'Tell me at length?'); await page.press(box, 'Enter');
    await shows(page, 'the long answer was not written out', () => /^(A long answer\. ){25}A long answer\.$/.test(((document.querySelector('.kb-note.kb-gen.kb-active .kb-na') || {}).textContent || '').trim()), undefined, 20000);
    await sleep(300); const r = await page.$eval(card, e => { const q = e.getBoundingClientRect(); return { top: Math.round(q.top), bottom: Math.round(q.bottom), H: innerHeight } });
    assert(r.bottom <= r.H && r.top >= 0, 'the card runs off the screen: ' + JSON.stringify(r));
    await page.click(card + ' [data-n=max]'); await page.click('.kb-note.kb-max [data-n=del]'); await page.evaluate(() => localStorage.removeItem('kbBuddy.askAt'));
  });
  await check('15 the drawing sheet: colours, thick, the eraser, Undo and Clear; its corner resizes it and the size is kept; Esc keeps the drawing in the card', async () => {
    await page.click('#kbBar [data-b=claude]'); await page.click(card + ' [data-n=draw]'); await page.waitForSelector('#kbSheet:not([hidden])');
    const sz = await page.$eval('#kbSheet', e => { const r = e.getBoundingClientRect(); return { w: r.width / innerWidth, h: r.height / innerHeight } });
    assert(sz.w > 0.6 && sz.h > 0.5, 'the sheet is not big: ' + JSON.stringify(sz));
    const n = () => page.$$eval('#kbSheet .kb-shc path', ps => ps.length), c = page.locator('#kbSheet .kb-shc');
    await page.click('#kbSheet [data-sc="#e03131"]'); await drag(page, c, { x: 40, y: 40, dx: 150, dy: 0 });
    same(await page.$eval('#kbSheet .kb-shc path', p => p.getAttribute('stroke')), '#e03131', 'the red stroke');
    await page.click('#kbSheet [data-sk=thick]'); await drag(page, c, { x: 40, y: 90, dx: 150, dy: 0 }); same(await n(), 2, 'the strokes drawn');
    await page.click('#kbSheet [data-sk=erase]'); await drag(page, c, { x: 110, y: 28, dx: 0, dy: 24 }); same(await n(), 1, 'the strokes after the eraser touched one');
    await page.click('#kbSheet [data-sk=undo]'); same(await n(), 2, 'the strokes after Undo');
    await page.click('#kbSheet [data-sk=clear]'); same(await n(), 0, 'the strokes after Clear'); await page.click('#kbSheet [data-sk=undo]'); same(await n(), 2, 'the strokes after Undo of Clear');
    const s0 = await page.$eval('#kbSheet .kb-shc', e => +e.getAttribute('height')), sb = await (await page.$('#kbSheet .kb-shs')).boundingBox();
    await page.click('#kbSheet [data-sk=erase]'); await page.mouse.move(sb.x + 100, sb.y + sb.height - 70); await page.mouse.down(); await page.mouse.move(sb.x + 260, sb.y + sb.height - 30, { steps: 6 }); await page.mouse.up();
    assert(await page.$eval('#kbSheet .kb-shc', e => +e.getAttribute('height')) > s0, 'the drawing area did not grow when a stroke came near its bottom edge');
    const ga = await page.$eval('#kbSheet .kb-shc', e => ({ shown: Math.round(e.getBoundingClientRect().height), set: +e.getAttribute('height') }));
    assert(Math.abs(ga.shown - ga.set) <= 1, 'the page shrank the grown drawing area: ' + JSON.stringify(ga));
    const X0 = sb.x + 300, Y0 = sb.y + 120;   // the pen is on: the stroke near the bottom was drawn with it
    await page.mouse.move(X0, Y0); await page.mouse.down(); await page.mouse.move(X0 + 100, Y0, { steps: 5 }); await page.mouse.up();
    const at = await page.$eval('#kbSheet .kb-shc path:last-of-type', e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top + r.height / 2)] });
    assert(Math.abs(at[0] - X0) <= 4 && Math.abs(at[1] - Y0) <= 4, 'the ink is not under the pen after the area grew: ' + JSON.stringify([at, [X0, Y0]]));
    await page.click('#kbSheet [data-sk=undo]');
    const r0 = await (await page.$('#kbSheet')).boundingBox(), g = await (await page.$('#kbSheet .kb-shrz')).boundingBox();
    await page.mouse.move(g.x + g.width / 2, g.y + g.height / 2); await page.mouse.down(); await page.mouse.move(g.x - 80, g.y - 60, { steps: 5 }); await page.mouse.up();
    const r1 = await (await page.$('#kbSheet')).boundingBox(); assert(r1.width < r0.width - 60 && r1.height < r0.height - 40, 'the corner did not resize it');
    await page.keyboard.press('Escape'); assert(await page.$eval('#kbSheet', e => e.hidden), 'Esc did not close the sheet');
    assert(await page.$eval(card + ' [data-n=draw]', b => b.classList.contains('kb-inked')), 'the card does not show that a drawing waits in it');
    await page.click(card + ' [data-n=draw]'); const r2 = await (await page.$('#kbSheet')).boundingBox();
    assert(Math.abs(r2.width - r1.width) < 4 && Math.abs(r2.height - r1.height) < 4, 'the size was not kept: ' + JSON.stringify([r1, r2])); same(await n(), 3, 'the strokes kept in the card');
    await page.click('#kbSheet [data-sk=clear]'); await page.click('#kbSheet [data-sk=done]');
    assert(!(await page.$eval(card + ' [data-n=draw]', b => b.classList.contains('kb-inked'))), 'a cleared drawing still waits in the card');
    await page.evaluate(() => localStorage.removeItem('kbBuddy.sheet')); await page.click(card + ' [data-n=close]');
  });
  await check('15 a drawing can be the first question of a new conversation: sent from the sheet, it shows in the question', async () => {
    const A4 = 'A curve that bends once.'; await page.click('#kbBar [data-b=claude]'); await page.click(card + ' [data-n=draw]'); await page.waitForSelector('#kbSheet:not([hidden])');
    await drag(page, page.locator('#kbSheet .kb-shc'), { x: 60, y: 60, dx: 220, dy: 40 });
    claude.say(A4); await page.click('#kbSheet .kb-shf [type=submit]'); await reads(page, card + ' .kb-na', A4);
    const last = claude.requests.at(-1).body.messages.at(-1).content;
    assert(last.some(b => b.type === 'image') && last.some(b => b.type === 'text' && /drew this in the drawing sheet/.test(b.text)), 'the drawing was not sent');
    assert(await page.$eval('#kbSheet', e => e.hidden) && await page.$eval(card + ' .kb-nq svg', s => s.querySelectorAll('path').length === 1), 'the sheet stayed open, or the question does not show the drawing');
  });
  await check('15 a tap on a drawing in a question shows it large; a tap closes it', async () => {
    const w0 = await page.$eval(card + ' .kb-nq svg', s => s.getBoundingClientRect().width); await page.click(card + ' .kb-nq svg.kb-inkq'); await page.waitForSelector('#kbInkView:not([hidden]) svg');
    const w = await page.$eval('#kbInkView svg', s => s.getBoundingClientRect().width); assert(w > w0 * 1.5, 'the drawing is not shown large: ' + w + ' against ' + w0);
    await page.mouse.click(10, 10); assert(await page.$eval('#kbInkView', e => e.hidden), 'a tap did not close the large drawing');
  });
  await check('15 a drawing in an Ask card not asked yet comes back in the next card after a reload', async () => {
    await page.click('#kbBar [data-b=claude]'); await page.click(card + ' [data-n=draw]'); await page.waitForSelector('#kbSheet:not([hidden])');
    await drag(page, page.locator('#kbSheet .kb-shc'), { x: 60, y: 60, dx: 150, dy: 20 }); await page.click('#kbSheet [data-sk=done]');
    await sleep(700); await page.reload(); await page.waitForSelector('#kbBar'); await sleep(500);
    await page.click('#kbBar [data-b=claude]'); await page.waitForSelector(card);
    assert(await page.$eval(card + ' [data-n=draw]', b => b.classList.contains('kb-inked')), 'the drawing did not come back in the next card');
    await page.click(card + ' [data-n=draw]'); same(await page.$$eval('#kbSheet .kb-shc path', ps => ps.length), 1, 'the strokes in the next card');
    await page.click('#kbSheet [data-sk=clear]'); await page.click('#kbSheet [data-sk=done]'); await page.click(card + ' [data-n=close]');
  });
  await check('15 an empty answer keeps the question, with Try again; Ask keeps working', async () => {
    await page.click('#kbBar [data-b=claude]'); claude.say(''); await page.fill(box, 'Say nothing?'); await page.press(box, 'Enter');
    await shows(page, 'the question was not kept with No reply and Try again', () => { const c = document.querySelector('.kb-note.kb-gen.kb-active'); return c && /Say nothing\?/.test(c.textContent) && /No reply/.test(c.textContent) && c.querySelector('[data-n=retry]') });
    await page.click(card + ' [data-n=max]'); await page.click('.kb-note.kb-max [data-n=del]'); await shows(page, 'Delete in full screen did not delete it', () => !document.querySelector('.kb-note.kb-gen.kb-active'));
    await page.click('#kbBar [data-b=claude]'); await page.waitForSelector(card);
    same(await page.evaluate(() => { const a = document.activeElement; return a && a.closest('.kb-gen') ? a.placeholder : null }), 'Ask Claude about this page…', 'the box with the cursor after Ask');
    await page.keyboard.press('Escape'); await shows(page, 'Escape did not close the card', () => !document.querySelector('.kb-note.kb-gen.kb-active'));
  });
  await check('15 the card stays open when a note opens beside a passage; Escape closes that note first, then the card', async () => {
    await page.click('#kbBar [data-b=claude]'); await page.waitForSelector(card);
    const para = await paragraphs(page, 1); claude.say('Only this passage.'); await ask(page, para[0], 'And this passage?');
    await reads(page, '.kb-note:not(.kb-gen).kb-active .kb-na', 'Only this passage.');
    assert(await page.locator('.kb-note.kb-gen.kb-shown').isVisible(), 'the Ask card closed when the passage note opened');
    await page.keyboard.press('Escape'); await shows(page, 'Escape did not close the passage note first', () => !document.querySelector('.kb-note:not(.kb-gen).kb-active') && !!document.querySelector('.kb-note.kb-gen.kb-shown'));
    await page.keyboard.press('Escape'); await shows(page, 'the second Escape did not close the card', () => !document.querySelector('.kb-note.kb-gen.kb-shown'));
    await page.click('.kb-note:not(.kb-gen) .kb-dot'); await page.click('.kb-note:not(.kb-gen).kb-active [data-n=max]'); await page.click('.kb-note.kb-max [data-n=del]');   // gone again, so the counts below stay
    await shows(page, 'the passage note was not deleted', () => !document.querySelector('.kb-note:not(.kb-gen)'));
  });
  await check('15 after a reload no card is open, Conversations holds both, and one opens in full; x there goes back to the list', async () => {
    await saved(page, 'the three conversations', R => live(R, 'note').filter(n => n.g).length === 3 && live(R, 'note').every(n => n.turns.every(t => t.a)));
    await page.reload(); await ready(page);
    same(await page.$$eval('.kb-note.kb-gen', es => es.filter(e => getComputedStyle(e).display !== 'none').length), 0, 'the conversation cards shown');
    await page.click('#kbBar [data-b=over]'); await reads(page, '#kbOvw .kb-ovc b', Q1, Q3, 'Drawing');
    await page.locator('#kbOvw .kb-ovc').first().click(); await reads(page, '.kb-note.kb-max .kb-na', A1, A2);
    await page.click('.kb-note.kb-max [data-n=close]');
    await shows(page, 'x in full screen did not go back to Conversations', () => !document.getElementById('kbOvw').hidden && !document.querySelector('.kb-note.kb-max') && !document.querySelector('.kb-note.kb-gen.kb-shown'));
    await page.click('#kbOvw [data-o=close]');
  });
}

async function landing({ context, claude }) {
  const page = await context.newPage(); await page.goto(SITE + '/technical_knowledge_base/');
  const card = '.kb-note.kb-gen.kb-active', box = card + ' .kb-nf input', Q = 'Where do I start with attention?', A = 'Read [[Loss functions]] after the transformer page.';
  await check('16 the landing page has the toolbar with Ask and nothing to draw with', async () => {
    await page.waitForSelector('#kbBar'); await reads(page, '#kbBar [data-b=claude] span', 'Ask');
    assert(await page.locator('#kbBar [data-t=pen]').isHidden() && await page.locator('#kbBar [data-b=undo]').isHidden(), 'the drawing tools show on the landing page');
  });
  await check('16 Ask there is about the whole knowledge base: Claude is told to search it and link its pages', async () => {
    await page.click('#kbBar [data-b=claude]'); await page.waitForSelector(card);
    same(await page.getAttribute(box, 'placeholder'), 'Ask about the knowledge base…', 'the placeholder');
    claude.say(A); await page.fill(box, Q); await page.press(box, 'Enter'); await shows(page, 'the answer did not show', () => /after the transformer page/.test((document.querySelector('.kb-note.kb-gen.kb-active .kb-na') || {}).textContent || ''));
    const { body } = claude.requests.at(-1), last = texts(body.messages.at(-1));
    assert(last.includes(Q) && last.includes('knowledge base as a whole') && last.includes('search_kb'), 'the request does not ask about the knowledge base');
    assert(body.tools.some(t => t.name === 'search_kb') && body.tools.some(t => t.name === 'read_kb_page'), 'the knowledge-base tools are not offered');
  });
  await check('16 a reply\'s Markdown shows once it is complete: bold, bullets, code and headings, no stars left', async () => {
    claude.say('Two things:\n- **First**, read it in order\n- `x**2` second\n### Then [[Loss functions]]\nnone, and 2 * 3 = 6\n```\n# kept as written\n- not a bullet\n```');
    await page.fill(box, 'Two things?'); await page.press(box, 'Enter');
    await shows(page, 'the Markdown is not shown', () => { const a = [...document.querySelectorAll('.kb-note.kb-gen.kb-active .kb-na')].pop(); if (!a) return false; const bs = [...a.querySelectorAll('b')].map(b => b.textContent), cs = [...a.querySelectorAll('code')].map(c => c.textContent);
      return bs.includes('First') && bs.some(t => /^Then Loss functions/.test(t)) && cs[0] === 'x**2' && /# kept as written\n- not a bullet/.test(cs[1] || '') && /\u2022 /.test(a.textContent) && !/###|\*\*F/.test(a.textContent) && /2 \* 3/.test(a.textContent) });
    await page.keyboard.press('Escape');
  });
  await check('16 nothing a reply writes becomes an attribute or runs: a page link inside a link\'s address, a web source\'s title', async () => {
    await page.click('#kbBar [data-b=over]'); await page.locator('#kbOvw .kb-ovc').first().click(); await page.click('.kb-note.kb-max [data-n=close]'); await page.click('#kbOvw [data-o=close]');
    await page.click('#kbBar [data-b=claude]'); await page.waitForSelector(card);
    claude.say('See [src](https://example.com/[[x style=animation-name:kbFlash;animation-duration:1s onanimationstart=window.__pwned=1 y]]) and \u27e6uhttps%3A%2F%2Fexample.com%2F|%5B%5Bx%20onmouseover%3Dwindow.__pwned%3D2%20y%5D%5D\u27e7 done.');
    await page.fill(box, 'Sources?'); await page.press(box, 'Enter');
    await shows(page, 'the reply did not show', () => /done\./.test(([...document.querySelectorAll('.kb-note.kb-gen.kb-active .kb-na')].pop() || {}).textContent || '')); await sleep(1500);
    const bad = () => page.evaluate(() => ({ pwned: window.__pwned || 0, attrs: [...document.querySelectorAll('.kb-note *')].flatMap(e => [...e.attributes].filter(a => /^on/i.test(a.name) || (a.name === 'style' && /animation/.test(a.value))).map(a => e.tagName + ' ' + a.name)) }));
    same(await bad(), { pwned: 0, attrs: [] }, 'what the reply could run');
    await page.keyboard.press('Escape'); await page.reload(); await page.waitForSelector('#kbBar');
    await page.click('#kbBar [data-b=over]'); await page.locator('#kbOvw .kb-ovc').filter({ hasText: 'Sources?' }).click(); await sleep(1500);
    same(await bad(), { pwned: 0, attrs: [] }, 'what the saved reply could run after a reload');
    await page.click('.kb-note.kb-max [data-n=del]'); await page.click('#kbOvw [data-o=close]');   // gone again, so the list below holds one
  });
  await check('16 a reply that writes an <svg> tag as text keeps every word; a numbered list hangs; a code block left open shows as code', async () => {
    await page.click('#kbBar [data-b=claude]'); await page.waitForSelector(card);
    claude.say('Give it a size: `<svg width="200" height="100">`. Then it scales.\n1. First step\n2. Second step\n```python\n# one step\n- x');
    await page.fill(box, 'Sizes?'); await page.press(box, 'Enter');
    await shows(page, 'the reply is not whole, or its list or its code is not drawn', () => { const a = [...document.querySelectorAll('.kb-note.kb-gen.kb-active .kb-na')].pop(); if (!a || !/Then it scales\./.test(a.textContent)) return false;
      const pre = a.querySelector('code.kb-pre'); return a.querySelectorAll('.kb-ol').length === 2 && !!pre && /# one step\n- x/.test(pre.textContent) && !a.querySelector('.kb-sk') && !/```/.test(a.textContent) });
    await page.keyboard.press('Escape');
    await page.click('#kbBar [data-b=over]'); await page.locator('#kbOvw .kb-ovc').filter({ hasText: 'Sizes?' }).click(); await page.click('.kb-note.kb-max [data-n=del]'); await page.click('#kbOvw [data-o=close]');
  });
  await check('16 Conversations on the landing page lists it, as about the knowledge base', async () => {
    await page.click('#kbBar [data-b=over]'); await reads(page, '#kbOvw .kb-ovc b', Q);
    assert(/^\u2733 About the knowledge base/.test(await page.textContent('#kbOvw .kb-ovc small')), 'the card does not say it is about the knowledge base');
  });
  await check('16 links to pages in a saved answer work after a reload (they wait for the index, then become links)', async () => {
    await until('the landing conversation to be saved in the browser', async () => (((await store(page))[1].find(r => r.page === '/technical_knowledge_base/') || {}).recs ? Object.values((await store(page))[1].find(r => r.page === '/technical_knowledge_base/').recs).some(n => n.k === 'note' && n.g && !n.del && n.turns.every(x => x.a)) : false));
    await page.reload(); await page.waitForSelector('#kbBar'); await ready(page);
    await page.click('#kbBar [data-b=over]'); await page.locator('#kbOvw .kb-ovc').first().click();
    await shows(page, 'the page link in the saved answer never became a link', () => { const a = document.querySelector('.kb-note.kb-max .kb-na a.kb-kbl'); return a && /loss_functions\/$/.test(a.getAttribute('href')) }, undefined, 9000);
    await page.keyboard.press('Escape');
  });
  await check('16 a pen chosen on a page is not chosen on the landing page, where there is nothing to draw with', async () => {
    await page.evaluate(() => localStorage.setItem('kbBuddy.tool', 'pen')); await page.reload(); await page.waitForSelector('#kbBar');
    assert(!await page.evaluate(() => document.documentElement.classList.contains('kb-pen')), 'the pen is on on the landing page');
  });
  await check('17 a page opened from Continue reading while the saved place names another page still has a working buddy', async () => {
    const p = await context.newPage(); await p.goto(SITE + '/technical_knowledge_base/'); await p.evaluate(() => localStorage.setItem('kb.last', JSON.stringify({ p: '/technical_knowledge_base/elsewhere/', t: 'Elsewhere' })));
    await p.goto(SITE + PAGE_ID + '#kb-resume'); await p.waitForSelector('#kbBar'); await ready(p);
    await p.click('#kbBar [data-b=claude]'); await p.waitForSelector('.kb-note.kb-gen.kb-active'); await p.keyboard.press('Escape'); await p.close();
  });
  await check('17 Continue reading on the landing page goes back to the same tab and the same place on the page', async () => {
    const p = await context.newPage(); await p.goto(SITE + PAGE_ID); await p.waitForSelector('#kbBar'); await ready(p);
    const tabs = p.locator('[role=tab]'); if (await tabs.count() > 1) await tabs.nth(1).click();
    await p.evaluate(() => window.scrollBy(0, 1800)); await sleep(2600);   // a place counts once they have stayed on it for 2 s
    const where = () => p.evaluate(() => { const t = document.querySelector('[role=tab][aria-selected=true]'), y = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--kb-room')) || 0;
      const e = document.elementFromPoint(document.querySelector('.w').getBoundingClientRect().left + 24, y + 70); return { tab: t && t.dataset.t, block: e && e.textContent.trim().slice(0, 60) } });
    const before = await where(); assert(await p.evaluate(() => scrollY) > 1000, 'the page did not scroll'); await p.close();
    await page.reload(); await page.waitForSelector('#kb-last:not([hidden])');
    same(await page.getAttribute('#kb-last', 'href'), PAGE_ID + '#kb-resume', 'the link (the whole button)'); same((await page.textContent('#kb-last b')).trim(), TITLE, 'the title shown');
    await page.click('#kb-last'); await page.waitForURL(u => !String(u).includes('#kb-resume')); await sleep(1600);
    const after = await (async () => { const p2 = page; return p2.evaluate(() => { const t = document.querySelector('[role=tab][aria-selected=true]'), y = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--kb-room')) || 0;
      const e = document.elementFromPoint(document.querySelector('.w').getBoundingClientRect().left + 24, y + 70); return { tab: t && t.dataset.t, block: e && e.textContent.trim().slice(0, 60) } }) })();
    same(after, before, 'the tab and the block at the top of the screen');
  });
}

const OTHER_URL = ORIGIN + '/technical_knowledge_base/models_and_training/topic_ml_fundamentals/loss_functions/index.html';
async function touching({ context, claude }) {
  const page = await openPage(context);
  await check('18 on an upright iPad mini (no margin) a closed highlight has no dot; a tap on the highlight opens its note, and a tap on the page closes it', async () => {
    await ready(page); const para = await paragraphs(page, 2);
    claude.say('Tapped.'); await ask(page, para[0], 'Tap test?'); await reads(page, '.kb-note.kb-active .kb-na', 'Tapped.');
    await shows(page, 'the answer did not finish', () => /\u00a2/.test(document.getElementById('kbToast').textContent));   // a note being written in stays open on a tap elsewhere
    await page.click('.kb-note.kb-active [data-n=close]'); await shows(page, 'x did not close the note', () => !document.querySelector('.kb-note.kb-active'));
    await shows(page, 'the closed highlight still shows a dot on the words', () => { const e = document.querySelector('.kb-note'); return e && getComputedStyle(e).display === 'none' });
    await tool(page, 'pen'); const b = await para[0].boundingBox(); await page.touchscreen.tap(b.x + 100, b.y + 14);   // fingers never draw
    await shows(page, 'a finger\'s tap on the highlight (pen chosen) did not open its note', () => !!document.querySelector('.kb-note.kb-active'));
    await tool(page, 'hand');
    const free = await page.evaluate(y0 => {   // page text well away from every note and control (a finger's tap is pulled to anything near), below the highlighted line
      const away = [...document.querySelectorAll('.kb-note,#kbBar,button,a,input,figure')].map(e => e.getBoundingClientRect()).filter(r => r.width);
      for (let y = Math.max(y0, 140); y < innerHeight - 30; y += 20) for (let x = 40; x < innerWidth * 0.7; x += 30) {
        if (away.some(r => x > r.left - 70 && x < r.right + 70 && y > r.top - 70 && y < r.bottom + 70)) continue;
        const e = document.elementFromPoint(x, y); if (e && e.closest('p,li') && !e.closest('.kb-note,#kbNotes,figure,svg')) return { x, y } } return null }, b.y + 40);
    assert(free, 'no page text free of the note to tap'); await page.touchscreen.tap(free.x, free.y);
    await shows(page, 'a tap on the page did not close the note', () => !document.querySelector('.kb-note.kb-active'));
  });
}

async function touchWide({ context, claude }) {
  await check('18 on an upright iPad with a margin beside the text, a closed highlight shows its dot, and the dot covers no words', async () => {
    const page = await openPage(context); await ready(page); claude.say('Tapped.'); await ask(page, (await paragraphs(page, 1))[0], 'Tap test?'); await reads(page, '.kb-note.kb-active .kb-na', 'Tapped.');
    await shows(page, 'the answer did not finish', () => /\u00a2/.test(document.getElementById('kbToast').textContent)); await page.click('.kb-note.kb-active [data-n=close]'); await sleep(1500);   // the dot finds its place once the note has closed
    await shows(page, 'the closed highlight shows no dot', () => { const e = document.querySelector('.kb-note'), d = e && e.querySelector('.kb-dot'), r = d && d.getBoundingClientRect(); return !!r && getComputedStyle(e).display !== 'none' && r.width > 0 && r.left >= 0 && r.right <= innerWidth });
    const over = await page.evaluate(() => { const d = document.querySelector('.kb-note .kb-dot').getBoundingClientRect(), w = document.createTreeWalker(document.querySelector('.w'), NodeFilter.SHOW_TEXT), out = [];
      for (let n; n = w.nextNode();) { if (!n.data.trim() || n.parentElement.closest('.kb-note,#kbBar,#kbBuddy,script,style')) continue; const g = document.createRange(); g.selectNodeContents(n);
        if ([...g.getClientRects()].some(c => c.width >= 1 && c.left < d.right && c.right > d.left && c.top < d.bottom && c.bottom > d.top)) out.push(n.data.trim().slice(0, 40)) } return out });
    same(over, [], 'the words under the dot');
  });
}

async function syncing({ context, claude, repo }) {
  const page = await openPage(context);
  const Q = 'What is this about?', A = 'About one slope.', Q9 = 'Asked on the other device?', A9 = 'Answered on the other device.';
  const penMarks = f => live(f && f.records, 'mark').filter(m => !m.sel);
  let para = [], gone = '';
  await check('10 sync: the note and a mark are saved to the page\'s file in the notes repo', async () => {
    await ready(page); para = await paragraphs(page, 2);
    claude.say(A); await ask(page, para[0], Q); await saved(page, 'the answer', R => live(R, 'note').some(n => n.turns[0].a === A));
    await page.click('.kb-note [data-n=close]'); await stroke(page, para[1]); await page.click('#kbBar [data-b=sync]');
    const file = await until('the note and the mark in the notes repo', () => { const f = repo.read(PAGE_FILE);
      return f && live(f.records, 'note').some(n => n.turns[0].q === Q && n.turns[0].a === A) && penMarks(f).length && f });
    same(file.page, PAGE, 'the page named in the file'); same([...repo.files.keys()].sort(), [PAGE_FILE, 'settings.json'], 'the files in the notes repo');
  });
  await check('10 a note added and a mark deleted on another device show after a reload', async () => {
    const shown = await strokes(page), file = repo.read(PAGE_FILE), now = Date.now(), note = live(file.records, 'note')[0];
    gone = penMarks(file)[0].id;
    file.records.other1 = { ...note, id: 'other1', marks: [], turns: [{ q: Q9, a: A9, t: now }], t: now, u: now };
    file.records[gone] = { k: 'mark', id: gone, del: true, u: now };
    file.records.oldq = { k: 'entry', id: 'oldq', kind: 'page', typed: 'An old question', read: '', reply: 'An old answer.', t: now - 5000, u: now };   // kept by an earlier version
    repo.write(PAGE_FILE, file);
    await page.reload(); await ready(page);
    await shows(page, 'the other device\'s note is not on the page', () => document.querySelectorAll('.kb-note').length === 2);
    same(await strokes(page), shown - 1, 'the number of strokes on the page');
    await page.click('#kbBar [data-b=over]'); await reads(page, '#kbOvw .kb-ovc b', Q, Q9); await page.click('#kbOvw [data-o=close]');
  });
  await check('10 the next save, turned away once because the file changed, is retried and leaves the deletion a deletion', async () => {
    repo.conflictOnce = true; repo.saves.length = 0;
    await stroke(page, para[1]); await page.click('#kbBar [data-b=sync]');
    const file = await until('the new mark in the notes repo', () => { const f = repo.read(PAGE_FILE); return penMarks(f).some(m => m.id !== gone) && f });
    const was = file.records[gone], saves = repo.saves.filter(s => s.endsWith(PAGE_FILE));
    assert(was && was.del === true && !was.p, 'the mark deleted on the other device is live again in the repo'); assert(!file.records.other1.del, 'the other device\'s note was deleted');
    assert(file.records.oldq && file.records.oldq.del === true, 'the exchange an earlier version kept for a question on the page was not removed');
    assert(saves[0] === 'turned away ' + PAGE_FILE && saves.includes('saved ' + PAGE_FILE), 'the saves went: ' + saves.join(', '));
  });
  await check('10 a change from another device arriving while an Ask card is open leaves the card open, and Ask working', async () => {
    await page.click('#kbBar [data-b=claude]'); await page.waitForSelector('.kb-note.kb-gen.kb-active');
    const file = repo.read(PAGE_FILE), now = Date.now(); file.records.other2 = { ...file.records.other1, id: 'other2', turns: [{ q: 'From the iPad?', a: 'Yes.', t: now }], t: now, u: now }; repo.write(PAGE_FILE, file);
    await page.click('#kbBar [data-b=sync]'); await shows(page, 'the other device\'s second note never arrived', () => document.querySelectorAll('.kb-note:not(.kb-gen)').length === 3);
    assert(await page.$eval('.kb-note.kb-gen.kb-active', e => getComputedStyle(e).display !== 'none'), 'the Ask card is hidden after the sync');
    await page.click('#kbBar [data-b=claude]'); same(await page.evaluate(() => { const a = document.activeElement; return a && a.closest('.kb-gen') ? a.placeholder : null }), 'Ask Claude about this page…', 'the box with the cursor after Ask');
  });
  await check('10 a big drawing from another device (the sheet\'s full size) shows after a sync; a colour or a width that is not plain is drawn as ink', async () => {
    const file = repo.read(PAGE_FILE), now = Date.now(), base = live(file.records, 'note').find(n => !n.g);
    const s = Array.from({ length: 450 }, (_, i) => [[10 + (i % 30) * 150, 10 + Math.floor(i / 30) * 300], [100 + (i % 30) * 150, 200 + Math.floor(i / 30) * 300]]);
    file.records.big1 = { ...base, id: 'big1', marks: [], turns: [{ q: 'My big diagram', ink: { w: 4600, h: 4600, s, c: s.map((_, i) => i ? '' : 'url(http://127.0.0.1:9/x.svg#g)'), k: s.map((_, i) => i === 1 ? 'x' : 2.6) }, a: 'Seen.', t: now }], t: now, u: now };
    repo.write(PAGE_FILE, file); await page.click('#kbBar [data-b=sync]');
    await shows(page, 'the big drawing never arrived', () => [...document.querySelectorAll('.kb-note .kb-nq')].some(q => /My big diagram/.test(q.textContent)));
    const d = await page.evaluate(() => { const q = [...document.querySelectorAll('.kb-note .kb-nq')].find(x => /My big diagram/.test(x.textContent)), ps = [...q.querySelectorAll('svg path')]; return { n: ps.length, c0: ps[0].getAttribute('stroke'), w1: ps[1].getAttribute('stroke-width') } });
    same(d, { n: 450, c0: 'currentColor', w1: '2.6' }, 'the big drawing: its strokes, a colour that was not hex, a width that was not a number');
    await page.click('#kbBar [data-b=over]'); await page.locator('#kbOvw .kb-ovc').filter({ hasText: 'My big diagram' }).click(); await page.click('.kb-note.kb-max [data-n=del]'); await page.click('#kbOvw [data-o=close]');
  });
  await check('10 two marks made just before leaving a page reach the notes repo with the next page\'s sync', async () => {
    await page.goto(PAGE_URL); await ready(page); const before = penMarks(repo.read(PAGE_FILE)).length, p = (await paragraphs(page, 1))[0];
    await stroke(page, p); await drag(page, p, { y: 30, dy: 10 }); await page.goto(OTHER_URL);   // a word's two strokes, then away at once, before this page's own sync
    await until('both marks in the notes repo', () => penMarks(repo.read(PAGE_FILE)).length === before + 2);
    await until('no page left with changes not sent', async () => (await page.evaluate(() => localStorage.getItem('kbBuddy.unsent'))) === null);
  });
}

async function twoTabs({ context }) {
  const a = await openPage(context);
  const within3s = (page, what) => page.evaluate(what => Promise.race([
    new Promise((_, rej) => setTimeout(() => rej(new Error('still waiting for the other tab to let go of the store after 3 s')), 3000)),
    (async () => { const newer = what === 'upgrade' && (await indexedDB.databases()).find(d => d.name === 'kbDiary').version + 1;   // one above the buddy's own
      await new Promise((res, rej) => { const r = newer ? indexedDB.open('kbDiary', newer) : indexedDB.deleteDatabase('kbDiary');
        r.onsuccess = () => { if (newer) r.result.close(); res() }; r.onerror = () => rej(r.error) }) })()]), what);
  let b = null, para = [];
  await check('11 another tab deletes the store within 3 s, and the first tab saves what it shows again by itself', async () => {
    await ready(a); para = await paragraphs(a, 2);
    await stroke(a, para[0]); await saved(a, 'the first mark', R => live(R, 'mark').length === 1);
    b = await openPage(context); await ready(b);   // opened once the mark is saved, so both tabs hold the same records
    await within3s(b, 'delete'); await saved(b, 'the mark again, with nothing done in the first tab', R => live(R, 'mark').length === 1);
  });
  await check('11 the first tab goes on saving', async () => {
    await stroke(a, para[1]); await saved(a, 'the second mark', R => live(R, 'mark').length === 2);
    await a.reload(); await ready(a); same(await strokes(a), 2, 'the number of strokes after the reload');
  });
  await check('11 the other tab upgrades the store within 3 s, and the first tab says to reload', async () => { await within3s(b, 'upgrade'); await notice(a, 'Reload this page') });
  await check('11 after a stroke in the first tab, whose save cannot happen, the notice shows again', async () => { await stroke(a, para[1]); await notice(a, 'Reload this page') });
}

async function heldStore({ context }) {
  const holder = await context.newPage(); await holder.goto(ORIGIN + '/html_utils/package.json');   // same origin, no buddy
  await holder.evaluate(() => new Promise((res, rej) => { const r = indexedDB.open('kbDiary'); r.onerror = () => rej(r.error);
    r.onsuccess = () => { window.held = r.result; window.waiting = indexedDB.deleteDatabase('kbDiary'); res() } }));   // no versionchange handler, and kept on window: it never lets go
  const t0 = Date.now(), page = await openPage(context), WAITING = 'waiting for this browser\'s notes store';
  let para = [];
  await check('12 the store held by another tab: the page says so after about 6 s', async () => {
    await notice(page, WAITING, 9000); assert(Date.now() - t0 > 5000, `the notice came after only ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  });
  await check('12 after a stroke, which cannot be saved yet, the notice shows again', async () => {
    para = await paragraphs(page, 2); await stroke(page, para[0]); await notice(page, WAITING, 3000);
  });
  await check('12 that tab closed: the notice clears and the page saves again by itself', async () => {
    await holder.close(); await shows(page, 'the notice stayed', () => document.getElementById('kbToast').hidden); await ready(page);
    const t = Date.now(); await stroke(page, para[1]); await saved(page, 'the new mark', R => live(R, 'mark').some(m => m.t >= t));
  });
  await check('12 the mark made while the store was held is kept too: on the page, in the store and after a reload', async () => {
    await until('both marks on the page', async () => await strokes(page) === 2); same(live(await savedRecs(page), 'mark').length, 2, 'the number of marks in the store');
    await page.reload(); await ready(page); same(await strokes(page), 2, 'the number of strokes after the reload');
  });
}

async function failedOpen({ context }) {
  let page = await openPage(context);
  await check('13 a visit whose first open of the store fails: the mark saved before is shown again, and never written over', async () => {
    await ready(page); await stroke(page, (await paragraphs(page, 1))[0]);
    const old = (await saved(page, 'the first mark', R => live(R, 'mark')[0])).id, kept = R => { assert(R[old] && !R[old].del, 'the saved mark was written over in the store'); return R };
    await page.close(); page = await context.newPage();
    // in this tab the first open of the store asks for a version below the store's: a real request that fails; later ones go through
    await page.addInitScript(() => { const open = IDBFactory.prototype.open; let failed = false;
      IDBFactory.prototype.open = function (name, version) { if (name !== 'kbDiary' || !version || failed) return open.apply(this, arguments); failed = true; return open.call(this, name, 1) } });
    await page.goto(PAGE_URL); await ready(page);
    kept(await savedRecs(page)); await until('the saved mark on the page', async () => await strokes(page) === 1);
    await stroke(page, (await paragraphs(page, 2))[1]); await saved(page, 'the new mark', R => live(kept(R), 'mark').length === 2);
  });
  await check('13 the next visit shows that mark and the one made meanwhile', async () => {
    await page.close(); page = await openPage(context); await ready(page); same(await strokes(page), 2, 'the number of strokes on the page');
  });
}

async function newerStore({ context }) {
  const row = { page: PAGE_ID, recs: { later1: { k: 'entry', id: 'later1', t: 1, kind: 'note', typed: 'A question', reply: 'An answer.', u: 1 } }, dirty: false };
  const other = await context.newPage(); await other.goto(ORIGIN + '/html_utils/package.json');   // same origin, no buddy
  await other.evaluate(row => new Promise((res, rej) => { const r = indexedDB.open('kbDiary', 4);   // the buddy asks for version 3
    r.onupgradeneeded = () => r.result.createObjectStore('recs', { keyPath: 'page' }).put(row);
    r.onsuccess = () => { r.result.close(); res() }; r.onerror = () => rej(r.error) }), row);
  const page = await openPage(context);
  await check('14 a store newer than this buddy: the page says to reload, at start-up and at a save, and leaves the store as it is', async () => {
    await notice(page, 'Reload this page'); await stroke(page, (await paragraphs(page, 1))[0]); await notice(page, 'Reload this page');
    same(await store(other), [4, [row]], 'the store');
  });
}

async function largeStore({ context }) {
  const page = await openPage(context);
  await check('20 a page with about 400 KB of saved records starts after a reload: its mark is shown and it syncs', async () => {
    await ready(page); await stroke(page, (await paragraphs(page, 1))[0]); await saved(page, 'the mark', R => live(R, 'mark').length === 1);
    await page.evaluate(id => new Promise((res, rej) => { const r = indexedDB.open('kbDiary'); r.onerror = () => rej(r.error);
      r.onsuccess = () => { const d = r.result, t = d.transaction('recs', 'readwrite'), st = t.objectStore('recs'), q = st.get(id);
        q.onsuccess = () => { const row = q.result, big = Array.from({ length: 40000 }, () => Math.random().toString(36).slice(2, 12)).join(' ');
          row.recs.big1 = { k: 'entry', id: 'big1', t: 1, kind: 'note', typed: 'A question', reply: big, u: 1 }; st.put(row) };
        t.oncomplete = () => { d.close(); res() }; t.onerror = t.onabort = () => rej(t.error) } }), PAGE_ID);
    await page.reload(); await page.waitForSelector('#kbBuddy .kd-pg', { state: 'attached', timeout: 8000 });
    await until('the mark on the page', async () => await strokes(page) === 1);
    await page.waitForSelector('#kbBar [data-b=sync][data-s=ok]', { state: 'attached', timeout: 8000 });
  });
}

// a fake of the browser's speech recognition: each one made is kept in window.__recs; say() hands it what was heard so far, as the browser does
const FAKE_SPEECH = () => {
  window.__recs = [];
  class FakeRec { constructor() { this.heard = []; this.live = false; window.__recs.push(this) }
    start() { this.live = true } stop() { this.end() } abort() { this.aborted = true; this.end() }
    end() { if (!this.live) return; this.live = false; setTimeout(() => this.onend && this.onend(), 0) }
    say(t) { this.heard.push(t); const r = this.heard.map(x => Object.assign([{ transcript: x }], { isFinal: true })); this.onresult && this.onresult({ results: r }) }
    fail(k) { this.onerror && this.onerror({ error: k }); this.end() } }
  window.SpeechRecognition = window.webkitSpeechRecognition = FakeRec;
};
async function dictating({ context, claude }) {
  await context.addInitScript(FAKE_SPEECH);
  const page = await openPage(context), card = '.kb-note.kb-gen.kb-active', box = card + ' .kb-nf input', mic = card + ' [data-mic]';
  const rec = (fn, arg) => page.evaluate(([fn, arg]) => { const r = window.__recs.at(-1); return r[fn](arg) }, [fn, arg]);
  const listening = sel => page.$eval(sel, b => b.classList.contains('kb-on'));
  await check('19 the selection\'s Ask box has the mic beside Draw; a tap listens, keeps the box open, and the words fill the question', async () => {
    await ready(page); await select(page, (await paragraphs(page, 2))[1]); await page.waitForSelector('#kbAskPop:not([hidden])');
    same(await page.$$eval('#kbAskPop .kb-pr > *', es => es.filter(e => e.getClientRects().length).map(e => e.dataset.mic != null ? 'mic' : e.dataset.draw != null ? 'draw' : e.tagName.toLowerCase())).then(a => a.slice(0, 3)), ['input', 'mic', 'draw'], 'the box\'s first three parts');
    await page.click('#kbAskPop [data-mic]'); assert(await listening('#kbAskPop [data-mic]'), 'the mic does not show it is listening');
    assert(await page.$eval('#kbAskPop', p => !p.hidden), 'the box closed'); await rec('say', 'why does the slope');
    same(await page.inputValue('#kbAskPop input'), 'why does the slope', 'the question');
    await page.click('#kbAskPop [data-mic]'); await shows(page, 'a second tap did not stop it', () => !document.querySelector('#kbAskPop [data-mic]').classList.contains('kb-on'));
    same(await page.inputValue('#kbAskPop input'), 'why does the slope', 'the question after stopping');
    await page.press('#kbAskPop input', 'Escape');
  });
  await check('19 in an Ask card: words heard are added after what was typed; Claude is asked nothing until Enter', async () => {
    await page.click('#kbBar [data-b=claude]'); await page.waitForSelector(mic); await page.fill(box, 'Tell me'); const n0 = claude.requests.length;
    await page.click(mic); await rec('say', 'what this page'); await rec('say', 'is about');
    same(await page.inputValue(box), 'Tell me what this page is about', 'the question'); same(claude.requests.length, n0, 'the requests to Claude while dictating');
    const A = 'About activation functions.'; claude.say(A); await page.press(box, 'Enter');
    await reads(page, card + ' .kb-na', A); assert(!await listening(mic), 'still listening after Enter');
    assert(texts(claude.requests.at(-1).body.messages.at(-1)).includes('Tell me what this page is about'), 'the dictated question was not sent');
    assert(await page.evaluate(() => window.__recs.at(-1).aborted), 'Enter did not drop what came after');
  });
  await check('19 a turned-off speech service hides every mic and says to use the system\'s dictation', async () => {
    await page.click(mic); await rec('fail', 'service-not-allowed');
    await notice(page, 'Dictation is not available'); await shows(page, 'a mic still shows', () => [...document.querySelectorAll('[data-mic]')].every(b => !b.getClientRects().length));
  });
  await check('19 a browser without speech recognition shows no mic', async () => {
    const p2 = await context.newPage(); await p2.addInitScript(() => { window.SpeechRecognition = window.webkitSpeechRecognition = undefined }); await p2.goto(PAGE_URL); await ready(p2);
    await p2.click('#kbBar [data-b=claude]'); await p2.waitForSelector(card + ' .kb-nf input');
    same(await p2.$$eval('[data-mic]', bs => bs.filter(b => b.getClientRects().length).length), 0, 'the mics shown'); await p2.close();
  });
}

// ---- a page that moved to another folder
const questions = page => page.$$eval('.kb-note:not(.kb-gen) .kb-nq', es => es.map(e => e.textContent.trim()).sort());
const asked = (page, ...want) => until('the conversations ' + want.join(', '), async () => JSON.stringify(await questions(page)) === JSON.stringify([...want].sort()))
  .catch(async e => { throw new Error(`${e.message}; the page has ${JSON.stringify(await questions(page))}`) });
const at = async (context, address) => { const page = await context.newPage(); await page.goto(MOVED + address); await page.waitForSelector('#kbBar'); await ready(page); return page };
const cached = (context, i = 0) => at(context, OLD_IDS[i] + '?cached');
// ask about paragraph k (again: further along its first line, where no highlight is yet) and close the answered note
async function note(page, claude, k, q, id, again) { claude.say('Answer to ' + q); await tool(page, 'hand'); await drag(page, (await paragraphs(page, k + 1))[k], again ? { x: 320, dx: 180 } : { x: 12, dx: 250 }); await page.fill('#kbAskPop input', q); await page.press('#kbAskPop input', 'Enter');
  await saved(page, 'the answer to ' + q, R => live(R, 'note').some(n => n.turns[0].q === q && n.turns[0].a), id); await page.click('.kb-note.kb-active [data-n=close]') }
const syncs = async page => { await page.click('#kbBar [data-b=sync]'); await sleep(150); await shows(page, 'the page did not finish syncing', () => document.querySelector('#kbBar [data-b=sync]').dataset.s === 'ok') };
const noteIn = (f, q) => f && live(f.records, 'note').filter(n => n.turns[0].q === q).length;

const draws = (page, id) => page.evaluate(id => localStorage.getItem('kbBuddy.draws:' + id), id);
const drawn = async page => { await page.click('.kb-note.kb-active [data-n=draw]'); await page.waitForSelector('#kbSheet:not([hidden])'); return page.$$eval('#kbSheet .kb-shc path', ps => ps.length) };
const open = async (page, q) => { await page.click('#kbBar [data-b=over]'); await page.locator('#kbOvw .kb-ovc').filter({ hasText: q }).click(); await page.waitForSelector('.kb-note.kb-max.kb-active') };
// in this tab the first open of the notes store fails
const LATE_STORE = () => { const open = IDBFactory.prototype.open; let failed = false;
  IDBFactory.prototype.open = function (name, version) { if (name !== 'kbDiary' || !version || failed) return open.apply(this, arguments); failed = true; return open.call(this, name, 1) } };

async function movedAddress({ context }) {
  await check('21 each former address leads to the page and keeps the #part', async () => {
    for (const id of OLD_IDS) { const p = await context.newPage(); await p.goto(MOVED + id + '#some-part'); await p.waitForURL(MOVED + PAGE_ID + '#some-part'); await p.waitForSelector('#kbBar'); await p.close() }
  });
  await check('21 a page moved out of What\'s new keeps both its former address and the older one under reference/', async () => {
    for (const was of [OLD_NEWS, OLD_NEWS.replace('whats_new', 'reference')]) { const p = await context.newPage(); await p.goto(`${MOVED}/technical_knowledge_base/${was}/#some-part`); await p.waitForURL(`${MOVED}/technical_knowledge_base/${OTHER}/#some-part`); await p.close() }
  });
  await check('21 Continue reading saved at a former address opens the page at its new one, at the same place', async () => {
    let p = await cached(context); await p.evaluate(() => window.scrollBy(0, 1800)); await until('the place to be kept', () => p.evaluate(() => scrollY > 1000 && JSON.parse(localStorage.getItem('kb.last') || '{}').sf > 0));
    const last = await p.evaluate(() => JSON.parse(localStorage.getItem('kb.last'))); same(last.p, OLD_IDS[0], 'the address kept'); await p.close();
    const place = p => p.evaluate(() => { const y = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--kb-room')) || 0, e = document.elementFromPoint(document.querySelector('.w').getBoundingClientRect().left + 24, y + 70); return e && e.textContent.trim().slice(0, 60) });
    p = await context.newPage(); await p.goto(MOVED + '/technical_knowledge_base/'); await p.waitForSelector('#kb-last:not([hidden])');
    same(await p.getAttribute('#kb-last', 'href'), PAGE_ID + '#kb-resume', 'the link'); same((await p.textContent('#kb-last b')).trim(), TITLE, 'the title shown');
    await p.click('#kb-last'); await p.waitForURL(MOVED + PAGE_ID); await sleep(1600);
    const there = await place(p); assert(await p.evaluate(() => scrollY) > 1000, 'the page did not go back to the place');
    // the same through the redirect: a landing page kept from before the move still links the old address
    await p.evaluate(l => localStorage.setItem('kb.last', JSON.stringify(l)), last); await p.goto(MOVED + OLD_IDS[0] + '#kb-resume'); await p.waitForURL(MOVED + PAGE_ID); await sleep(1600);
    same(await place(p), there, 'the block at the top through the old address');
    await p.evaluate(() => window.scrollBy(0, 40)); await until('the new address to be kept', async () => (await p.evaluate(() => JSON.parse(localStorage.getItem('kb.last')).p)) === PAGE_ID); await p.close();
  });
}

async function movedAlone({ context, claude }) {
  const row = async (page, id) => (await store(page))[1].find(r => r.page === id);
  let page, was, first;
  await check('22 a conversation, a mark, notebook ink and an unsent drawing kept at an old address show on the moved page, each once', async () => {
    page = await cached(context, 1); await note(page, claude, 0, 'Oldest?', OLD_IDS[1]); await page.close();
    page = await cached(context); await note(page, claude, 0, 'Old one?', OLD_IDS[0]); await note(page, claude, 1, 'Old two?', OLD_IDS[0]);
    await stroke(page, (await paragraphs(page, 2))[1]); await page.click('#kbBar [data-b=notebook]'); await drag(page, page.locator('#kbBuddy .kd-pg canvas').first(), { x: 60, y: 60, dx: 120, dy: 20 });
    await saved(page, 'the ink', R => live(R, 'stroke').length === 1 && live(R, 'mark').some(m => !m.sel), OLD_IDS[0]); await page.click('#kbBar [data-b=notebook]'); await tool(page, 'hand');
    await open(page, 'Old one?'); same(await drawn(page), 0, 'the strokes before drawing'); await drag(page, page.locator('#kbSheet .kb-shc'), { x: 50, y: 50, dx: 120, dy: 30 }); await page.click('#kbSheet [data-sk=done]');
    await until('the drawing to be kept', () => draws(page, OLD_IDS[0])); await page.close();
    page = await at(context, PAGE_ID); await asked(page, 'Oldest?', 'Old one?', 'Old two?'); same(await strokes(page), 1, 'the number of strokes on the page');
    first = await saved(page, 'everything under the new address', R => live(R, 'note').length === 3 && live(R, 'stroke').length === 1 && R);
    was = await row(page, OLD_IDS[0]); for (const id of Object.keys(was.recs)) assert(first[id], `the record ${id} (${was.recs[id].k}) did not come over`);
    await open(page, 'Old one?'); same(await drawn(page), 1, 'the strokes of the unsent drawing'); assert(!await draws(page, OLD_IDS[0]), 'the unsent drawing is also kept at the old address');
  });
  await check('22 a conversation deleted and a drawing cleared on the moved page stay gone; the old address\'s records are as they were', async () => {
    await page.click('#kbSheet [data-sk=clear]'); await page.click('#kbSheet [data-sk=done]'); await until('the cleared drawing to go', async () => !await draws(page, PAGE_ID)); await page.keyboard.press('Escape'); await page.reload(); await ready(page);
    await open(page, 'Old one?'); same(await drawn(page), 0, 'the strokes after a reload'); await page.click('#kbSheet [data-sk=done]'); await page.click('.kb-note.kb-max [data-n=close]'); await page.click('#kbOvw [data-o=close]');
    await open(page, 'Old two?'); await page.click('.kb-note.kb-max [data-n=del]'); await page.click('#kbOvw [data-o=close]'); await asked(page, 'Oldest?', 'Old one?');
    await saved(page, 'the deletion', R => live(R, 'note').length === 2); await page.reload(); await ready(page); await asked(page, 'Oldest?', 'Old one?');
    same(await row(page, OLD_IDS[0]), was, 'the old address\'s row');
  });
  await check('22 what an old copy of the page saves later arrives at the next visit, also when the store\'s first open fails', async () => {
    const old = await cached(context); await note(old, claude, 0, 'Late one?', OLD_IDS[0], true); await old.close(); await page.close();
    page = await context.newPage(); await page.addInitScript(LATE_STORE);
    await page.goto(MOVED + PAGE_ID); await ready(page); await asked(page, 'Oldest?', 'Old one?', 'Late one?');
    await saved(page, 'it under the new address', R => live(R, 'note').length === 3 && Object.values(R).some(r => r.k === 'note' && r.del));
  });
}

async function movedUnreadable({ context, claude }) {
  const Q = 'Drawn on?', opened = async (init, arg) => { const p = await context.newPage(); await p.addInitScript(init, arg); await p.goto(MOVED + PAGE_ID); await ready(p); return p };
  const failing = ({ id, times }) => { const get = IDBObjectStore.prototype.get; let n = 0; IDBObjectStore.prototype.get = function (k) { if (k === id && n++ < times) throw new Error('this read fails'); return get.apply(this, arguments) } };
  let page, id;
  await check('25 the old address\'s records cannot be read: the page says so, and an unsent drawing of theirs is kept', async () => {
    page = await cached(context); await note(page, claude, 0, Q, OLD_IDS[0]); id = live(await savedRecs(page, OLD_IDS[0]), 'note')[0].id;
    await open(page, Q); await drawn(page); await drag(page, page.locator('#kbSheet .kb-shc'), { x: 50, y: 50, dx: 120, dy: 30 }); await page.click('#kbSheet [data-sk=done]'); await until('the drawing to be kept', () => draws(page, OLD_IDS[0])); await page.close();
    page = await opened(failing, { id: OLD_IDS[0], times: 2 }); await notice(page, 'could not be read. Reload the page'); same(await questions(page), [], 'the conversations shown');
    await page.click('#kbBar [data-b=claude]'); await page.waitForSelector('.kb-note.kb-gen.kb-active'); await drawn(page); await drag(page, page.locator('#kbSheet .kb-shc'), { x: 50, y: 50, dx: 90, dy: 10 }); await page.click('#kbSheet [data-sk=done]');   // another drawing: all of them are saved again
    await until('the second drawing to be kept', async () => /"gen"/.test(await draws(page, PAGE_ID))); assert(JSON.parse(await draws(page, PAGE_ID))[id], 'the drawing of the conversation that is not here was dropped'); await page.close();
  });
  await check('25 that notice covers neither the breadcrumb nor the title of Settings at 1400, 820 and 390 px, and goes after about 12 s', async () => {
    const covers = sel => page.evaluate(sel => { const a = document.getElementById('kbToast'), r = a.getBoundingClientRect(), es = [...document.querySelectorAll(sel)].filter(e => e.getClientRects().length);
      return a.hidden ? 'no notice' : !es.length ? 'nothing to cover' : es.filter(e => { const q = e.getBoundingClientRect(); return q.left < r.right && q.right > r.left && q.top < r.bottom && q.bottom > r.top }).map(e => e.textContent.trim()).join(', ') }, sel);
    for (const [width, height] of [[1400, 900], [820, 1180], [390, 844]]) {
      page = await context.newPage(); await page.setViewportSize({ width, height }); await page.addInitScript(failing, { id: OLD_IDS[0], times: 2 }); await page.goto(MOVED + PAGE_ID); await ready(page); const t0 = Date.now();
      await notice(page, 'could not be read. Reload the page'); same(await covers('#kb-bar, #kb-bar a'), '', `what the notice covers of the breadcrumb at ${width} px`);
      await page.click('#kbBar [data-b=set]'); await reads(page, '#kbBuddy .kb-h > b', 'Settings'); same(await covers('#kbBuddy .kb-h > b'), '', `what the notice covers of the Settings title at ${width} px`);
      if (width === 390) { await sleep(9000 - (Date.now() - t0)); await notice(page, 'could not be read'); await shows(page, 'the notice did not go', () => document.getElementById('kbToast').hidden, undefined, 6000) }
      await page.close();
    }
  });
  await check('25 at the next visit a read that fails once is made again: the conversation is there, with its drawing', async () => {
    page = await opened(failing, { id: OLD_IDS[0], times: 1 }); await asked(page, Q); assert(await page.$eval('#kbToast', t => t.hidden), 'the page shows a notice'); await open(page, Q); same(await drawn(page), 1, 'the strokes of the unsent drawing'); await page.close();
  });
  await check('25 with this device\'s clock an hour behind, a follow-up and then a deletion on the moved page hold after a reload', async () => {
    page = await opened(() => { const now = Date.now; Date.now = () => now() - 3600e3 }); await open(page, Q); const box = '.kb-note.kb-max .kb-nf input', turns = async () => ((await savedRecs(page))[id].turns || []).map(t => t.a);
    claude.say('Still here.'); await page.fill(box, 'And now?'); await page.press(box, 'Enter'); await until('the follow-up to be saved', async () => (await turns()).at(-1) === 'Still here.');
    await page.reload(); await ready(page); await asked(page, Q, 'And now?'); same((await turns()).length, 2, 'the turns after a reload');
    await open(page, Q); await page.click('.kb-note.kb-max [data-n=del]'); await page.click('#kbOvw [data-o=close]'); await saved(page, 'the deletion', R => R[id].del); await page.reload(); await ready(page); same(await questions(page), [], 'the conversations after a reload'); await page.close();
  });
}

async function movedDamaged({ context, claude, repo }) {
  await check('26 a damaged notes file of the old address: everything else is synced, and the toolbar says what is wrong', async () => {
    repo.files.set(OLD_FILES[0], { sha: 'damaged', content: Buffer.from('{"v":1,"records":{"a1').toString('base64') });
    const page = await at(context, PAGE_ID), sync = '#kbBar [data-b=sync]'; await note(page, claude, 0, 'Whole?'); await page.click(sync); await until('the note in the new file', () => noteIn(repo.read(PAGE_FILE), 'Whole?') === 1);
    await shows(page, 'the toolbar does not say that a file is damaged', () => { const b = document.querySelector('#kbBar [data-b=sync]'); return b.dataset.s === 'error' && /old address is damaged/.test(b.title) });
    assert(repo.files.has('settings.json'), 'the settings were not synced'); same(repo.files.get(OLD_FILES[0]).sha, 'damaged', 'the damaged file\'s version');
  });
}

const movedUnsent = late => async ({ context, claude, repo }) => {
  await check(`26 notes that came over but could not be sent from the moved page are sent from the next page${late ? ', when the store opened late' : ''}`, async () => {
    repo.down = OLD_FILES[0]; const old = await cached(context); await note(old, claude, 0, 'Waiting?', OLD_IDS[0]); await old.close();
    const page = await context.newPage(); if (late) await page.addInitScript(LATE_STORE); await page.goto(MOVED + PAGE_ID); await ready(page); await asked(page, 'Waiting?');
    await saved(page, 'it under the new address', R => live(R, 'note').length === 1); await page.close(); assert(!repo.files.has(PAGE_FILE), 'the moved page was synced already');
    const next = await at(context, `/technical_knowledge_base/${path.posix.join(PAGE, '../linear_and_logistic_regression')}/`); await until('the note in the new file', () => noteIn(repo.read(PAGE_FILE), 'Waiting?') === 1); await next.close();
  });
};

async function movedDevices({ context, claude, repo }) {
  const a = await cached(context), O = OLD_FILES[0];
  await check('23 a note and a mark synced from the old address show on another device that opens the moved page first', async () => {
    await note(a, claude, 0, 'From A?', OLD_IDS[0]); await stroke(a, (await paragraphs(a, 2))[1]); await saved(a, 'the mark', R => live(R, 'mark').some(m => !m.sel), OLD_IDS[0]); await tool(a, 'hand'); await syncs(a);
    assert(noteIn(repo.read(O), 'From A?') === 1, 'the old address\'s file does not have the note');
  });
  await visit(context.browser(), 'moved page, the other device', SYNCING, async ({ context: cb, claude: claudeB }) => {
    let b; const atO = () => repo.files.get(O).sha;
    await check('23 there each shows once and is saved under the new address; the old address\'s file is only read', async () => {
      const sha = atO(); repo.saves.length = 0; b = await at(cb, PAGE_ID); await asked(b, 'From A?'); same(await strokes(b), 1, 'the number of strokes on the page');
      await until('the note in the new file', () => noteIn(repo.read(PAGE_FILE), 'From A?') === 1);
      await note(b, claudeB, 1, 'From B?'); await tool(b, 'erase'); const m = await b.locator('#kbMarks > path:not([style*="none"])').first().boundingBox(); await b.mouse.move(m.x + m.width / 2, m.y - 12); await b.mouse.down(); await b.mouse.move(m.x + m.width / 2, m.y + m.height + 12, { steps: 12 }); await b.mouse.up();
      await until('the mark to be erased', async () => await strokes(b) === 0); await tool(b, 'hand'); await saved(b, 'the deletion', R => Object.values(R).some(r => r.k === 'mark' && r.del)); await syncs(b);
      assert(noteIn(repo.read(PAGE_FILE), 'From B?') === 1, 'the new file does not have the new note'); same(atO(), sha, 'the old file\'s version'); assert(!repo.saves.some(s => s.includes(O)), 'the old file was written');
    });
    await check('23 what the old copy of the page syncs later arrives there, once; a sync that cannot read the old file says so and loses nothing', async () => {
      await note(a, claude, 0, 'Later from A?', OLD_IDS[0], true); await syncs(a);
      repo.down = O; await b.click('#kbBar [data-b=sync]'); await shows(b, 'the sync did not say that it failed', () => document.querySelector('#kbBar [data-b=sync]').dataset.s === 'error');
      await asked(b, 'From A?', 'From B?'); repo.down = '';
      await syncs(b); await asked(b, 'From A?', 'Later from A?', 'From B?'); same(await strokes(b), 0, 'the number of strokes on the page'); await syncs(b); await asked(b, 'From A?', 'Later from A?', 'From B?');
    });
    await check('23 the first device, opening the moved page, has the same: every note once, the erased mark still gone', async () => {
      await a.goto(MOVED + PAGE_ID); await ready(a); await asked(a, 'From A?', 'Later from A?', 'From B?'); await until('the erased mark to go', async () => await strokes(a) === 0); await syncs(a); await syncs(b);
      const f = repo.read(PAGE_FILE); same(live(f.records, 'note').length, 3, 'the conversations in the new file'); await until('both devices to hold the same records', async () => JSON.stringify(Object.keys(await savedRecs(a)).sort()) === JSON.stringify(Object.keys(await savedRecs(b)).sort()));
    });
  }, MOVED, { repo });
  await visit(context.browser(), 'moved page, a device that joins late', WITH_KEY, async ({ context: cc, claude: claudeC }) => {
    await check('24 notes kept at the old address without a sync key join the others once the key is there', async () => {
      const old = await cached(cc); await note(old, claudeC, 0, 'From C?', OLD_IDS[0]); await old.evaluate(t => localStorage.setItem('kbBuddy.ghToken', t), TOKEN); await old.close();
      const c = await at(cc, PAGE_ID); await asked(c, 'From A?', 'Later from A?', 'From B?', 'From C?'); await syncs(c);
      same(live(repo.read(PAGE_FILE).records, 'note').length, 4, 'the conversations in the new file'); await a.bringToFront(); await syncs(a); await asked(a, 'From A?', 'Later from A?', 'From B?', 'From C?');
    });
  }, MOVED, { repo });
}

// ---------------- run
const WITH_KEY = { 'kbAsk.key': KEY }, SYNCING = { ...WITH_KEY, 'kbBuddy.ghToken': TOKEN };
let bad = 0;
await check('21 the build stops when a former path is a live page, is listed twice or is not a page path', () => {
  const was = 'technical_knowledge_base/' + OLD[0], other = OTHER, stops = (former, say) => { const r = buildMoved(former); assert(r.status === 1 && r.stdout.includes(say), `the build ended ${r.status} without saying "${say}"`) };
  stops({ [PAGE]: ['technical_knowledge_base/' + other] }, 'is a live page'); stops({ [PAGE]: [was, was] }, 'is listed twice'); stops({ [PAGE]: [was], [other]: [was] }, 'is listed twice');
  stops({ [PAGE]: [was + '/'] }, 'is not a page path'); stops({ [PAGE]: was }, 'must be a list');
});
bad += failed;
setTimeout(() => { console.log('FAIL the run did not end within 15 minutes: stopped'); process.exit(1) }, 15 * 60000).unref();
for (const engine of only ? [only] : Object.keys(ENGINES)) {
  ok = failed = 0; const t0 = Date.now();
  console.log(engine);
  const browser = await ENGINES[engine].launch();
  await visit(browser, 'first visit', {}, firstVisit);
  await visit(browser, 'reading', WITH_KEY, reading);
  await visit(browser, 'asking', WITH_KEY, asking);
  await visit(browser, 'dictating', WITH_KEY, dictating);
  await visit(browser, 'landing page', WITH_KEY, landing, SITE);
  await visit(browser, 'touch', WITH_KEY, touching, ORIGIN, { hasTouch: true, viewport: { width: 744, height: 1133 } });
  await visit(browser, 'touch, with a margin', WITH_KEY, touchWide, ORIGIN, { hasTouch: true, viewport: { width: 820, height: 1180 } });
  await visit(browser, 'syncing', { ...WITH_KEY, 'kbBuddy.ghToken': TOKEN }, syncing);
  await visit(browser, 'two tabs', WITH_KEY, twoTabs);
  await visit(browser, 'held store', WITH_KEY, heldStore);
  await visit(browser, 'failed open', WITH_KEY, failedOpen);
  await visit(browser, 'newer store', WITH_KEY, newerStore);
  await visit(browser, 'large store', { ...WITH_KEY, 'kbBuddy.ghToken': TOKEN }, largeStore);
  await visit(browser, 'moved page, its addresses', WITH_KEY, movedAddress, MOVED);
  await visit(browser, 'moved page, one device', WITH_KEY, movedAlone, MOVED);
  await visit(browser, 'moved page, records that cannot be read', WITH_KEY, movedUnreadable, MOVED);
  await visit(browser, 'moved page, a damaged file', SYNCING, movedDamaged, MOVED);
  await visit(browser, 'moved page, left before its sync', SYNCING, movedUnsent(false), MOVED);
  await visit(browser, 'moved page, left before its sync, late store', SYNCING, movedUnsent(true), MOVED);
  await visit(browser, 'moved page, two devices', SYNCING, movedDevices, MOVED);
  await browser.close();
  console.log(`${engine}: ${ok} ok, ${failed} failed, ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  bad += failed;
}
server.close(); site.close(); movedSite.close(); fs.rmSync(SITE_DIR, { recursive: true, force: true });
process.exit(bad ? 1 : 0);
