// Draws the order form once per state of each part (headless Chrome, offline), so that the runs need no browser: a screen is the empty form with the changed parts pasted in.
// Also: the button boxes with and without the notice, Chrome's accessibility tree for each kind of page, 12 whole states for check_pieces.py, and the trees of a few long pages of our own.
// usage (repo root, lock "browser"): node <page>/src/screen/render.mjs <output folder>
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const H = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(H, '../../../../../..'), O = process.argv[2]; fs.mkdirSync(O, { recursive: true });
const puppeteer = createRequire(path.join(ROOT, 'html_utils/package.json'))('puppeteer');
const b = await puppeteer.launch({ headless: 'shell' }), p = await b.newPage(); await p.setViewport({ width: 1280, height: 800, deviceScaleFactor: 1 }); await p.goto('file://' + path.join(H, 'form.html'));
const zero = () => ({ n: Array(10).fill(0), day: null }), set = s => p.evaluate(s => set(s), s), shot = (n, clip) => p.screenshot({ path: path.join(O, n), ...(clip ? { clip } : {}) });
const boxes = () => p.evaluate(() => Object.fromEntries([...document.querySelectorAll('button')].map(e => { const r = e.getBoundingClientRect(); return [e.dataset.c, [r.x, r.y, r.width, r.height]] })));
const flat = async pg => { const L = []; let n = 0; (function walk(x, d) { if (!x) return; if (x.role !== 'RootWebArea') { n++; L.push('  '.repeat(d) + '- ' + x.role + (x.name ? ' "' + x.name + '"' : '') + (x.checked !== undefined ? (x.checked ? ' [checked]' : '') : '') + ' [ref=e' + n + ']') } (x.children || []).forEach(c => walk(c, x.role === 'RootWebArea' ? d : d + 1)) })(await pg.accessibility.snapshot({ interestingOnly: true }), 0); return L };
const out = { browser: await b.version(), pieces: {} };
await set(zero()); await shot('empty.png'); out.boxes = await boxes();
const rect = sel => p.$eval(sel, e => { const r = e.getBoundingClientRect(); return { x: Math.floor(r.x), y: Math.floor(r.y), width: Math.ceil(r.width), height: Math.ceil(r.height) } });
for (let i = 0; i < 10; i++) for (let v = 1; v <= 9; v++) { const s = zero(); s.n[i] = v; await set(s); const c = await rect('#n' + i); out.pieces['n' + i] = [c.x, c.y]; await shot(`n${i}_${v}.png`, c) }
for (let d = 0; d < 4; d++) { await set({ ...zero(), day: d }); const c = await rect(`[data-c=d${d}]`); out.pieces['d' + d] = [c.x, c.y]; await shot(`d${d}_1.png`, c) }
await set(zero()); out.tree = await flat(p); await set({ ...zero(), bare: 1 }); out.tree_bare = await flat(p); await shot('empty_bare.png');
await set({ ...zero(), note: 1 }); out.boxes_note = await boxes(); await shot('empty_note.png'); out.tree_note = await flat(p);
let seed = 7; const rnd = k => (seed = (seed * 1103515245 + 12345) % 2147483648) % k; out.whole = [];
for (let k = 0; k < 12; k++) { const s = { n: Array.from({ length: 10 }, () => rnd(3) ? 0 : rnd(9)), day: rnd(4), bare: k % 2 }; await set(s); await shot(`whole_${k}.png`); out.whole.push({ s, tree: await flat(p) }) }
const f = { n: [0, 0, 0, 2, 0, 0, 1, 0, 0, 0], day: 2 }; await set(f); await shot('fig.png'); await set({ ...f, note: 1 }); await shot('fig_note.png');
// pages of our own, as a person sees them first (one screen) and as a whole tree
out.long = {}; for (const n of ['agent_security', 'context_engineering', 'building_a_harness']) { const q = await b.newPage(); await q.setViewport({ width: 1280, height: 800 }); await q.goto('file://' + path.resolve(H, '../../../', n, 'index.html')); await new Promise(r => setTimeout(r, 800)); out.long[n] = { tree: await flat(q), height: await q.evaluate(() => document.documentElement.scrollHeight) }; await q.close() }
await b.close(); fs.writeFileSync(path.join(O, 'form.json'), JSON.stringify(out)); console.log(out.tree.join('\n')); console.log(out.tree_bare.slice(3, 12).join('\n')); console.log(Object.entries(out.long).map(([k, v]) => k + ' ' + v.tree.length + ' lines, ' + v.height + ' px').join('\n'), JSON.stringify(out.boxes_note.place), JSON.stringify(out.boxes.place));
