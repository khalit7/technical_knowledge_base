// A real browser (Playwright's Chromium) decides about cookies: node lesson15/browser.mjs   writes lesson15/out/browser.json (about two and a half minutes: one cookie must grow older than two minutes)
// Runs beside the container, because the image has no browser. Everything stays on this computer: one small https server on 127.0.0.1 plays chat.test and prize.test
// (the browser is told that both names are here and that no other name exists), with a certificate made for this run. The server notes which cookies arrive.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import os from 'node:os'; import https from 'node:https'; import { fileURLToPath } from 'node:url'; import { execFileSync } from 'node:child_process';
const here = path.dirname(fileURLToPath(import.meta.url)), { chromium } = createRequire(path.resolve(here, '../../../../../../html_utils/package.json'))('playwright');
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'l15-')), wait = ms => new Promise(r => setTimeout(r, ms));
execFileSync('openssl', ['req', '-x509', '-newkey', 'ec', '-pkeyopt', 'ec_paramgen_curve:P-256', '-nodes', '-days', '2', '-subj', '/CN=chat.test', '-keyout', dir + '/k', '-out', dir + '/c'], { stdio: 'ignore' });
const COOKIES = ['lax=1; Path=/; Max-Age=3600; HttpOnly; Secure; SameSite=Lax', 'strict=1; Path=/; Max-Age=3600; HttpOnly; Secure; SameSite=Strict', 'none=1; Path=/; Max-Age=3600; HttpOnly; Secure; SameSite=None', 'noword=1; Path=/; Max-Age=3600; HttpOnly; Secure', 'readable=1; Path=/; Max-Age=3600; Secure; SameSite=Lax'];
const log = [], PRIZE = `<form action="https://chat.test/v1/buy" method="post"><input type="hidden" name="amount" value="500"><button>Get your prize</button></form><a href="https://chat.test/v1/me">a link</a>`;
const server = https.createServer({ key: fs.readFileSync(dir + '/k'), cert: fs.readFileSync(dir + '/c') }, (q, r) => {
  const host = q.headers.host, h = { 'content-type': 'text/html' }; if (q.url === '/favicon.ico') { r.writeHead(404); return r.end() }
  if (host === 'chat.test' && q.url === '/login') h['set-cookie'] = COOKIES; else if (host === 'chat.test') log.push({ asked: q.method + ' ' + q.url, cookies: (q.headers.cookie || '').split('; ').filter(Boolean).map(c => c.split('=')[0]).sort(), origin: q.headers.origin || null, site: q.headers['sec-fetch-site'] || null });
  r.writeHead(200, h); q.resume(); r.end(host === 'prize.test' ? PRIZE : host === 'chat.test' ? '<form action="/v1/buy" method="post"><input type="hidden" name="amount" value="20"><button>Buy</button></form>' : 'who?') });
await new Promise(r => server.listen(0, '127.0.0.1', r)); const port = server.address().port;
const cache = path.join(os.homedir(), '.cache/ms-playwright'), found = fs.existsSync(cache) ? fs.readdirSync(cache).filter(d => d.startsWith('chromium_headless_shell-')).sort().map(d => path.join(cache, d, 'chrome-headless-shell-linux64/chrome-headless-shell')).filter(f => fs.existsSync(f)).pop() : undefined;   // the newest installed one, also if this Playwright expects another number
const b = await chromium.launch({ executablePath: process.env.CHROME_PATH || found, args: [`--host-resolver-rules=MAP chat.test:443 127.0.0.1:${port}, MAP prize.test:443 127.0.0.1:${port}, MAP * ~NOTFOUND`, '--disable-background-networking'] });
const p = await (await b.newContext({ ignoreHTTPSErrors: true })).newPage(), R = { browser: 'Chromium ' + b.version(), cookies: COOKIES, runs: {} };
const step = async (name, f) => { log.length = 0; const extra = await f(); await wait(400); R.runs[name] = { ...log[0], arrived: log.length, ...(extra || {}) } }, prize = () => p.goto('https://prize.test/');
await p.goto('https://chat.test/login'); R.script_reads = await p.evaluate(() => document.cookie);
await step('own form, POST', () => p.click('button'));
await prize(); await step('foreign form, POST', () => p.click('button'));
await prize(); await step('foreign link, GET', () => p.click('a'));
const ask = m => p.evaluate(m => fetch('https://chat.test/v1/buy', { method: m, credentials: 'include', body: m === 'POST' ? new URLSearchParams({ amount: 500 }) : undefined }).then(r => r.text()).then(t => ({ answer_read: true }), e => ({ answer_read: false, error: String(e) })), m);
await prize(); await step('foreign script, POST', () => ask('POST')); await step('foreign script, GET', () => ask('GET'));
await wait(125000); await prize(); await step('foreign form, POST, cookies older than two minutes', () => p.click('button'));
await b.close(); server.close(); fs.rmSync(dir, { recursive: true }); fs.writeFileSync(here + '/out/browser.json', JSON.stringify(R, null, 1)); console.log(JSON.stringify(R, null, 1));
