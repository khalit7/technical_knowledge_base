// render_check.mjs: draws every figure of lesson 1 without a browser (a stub page), at three widths; fails on an error, NaN or undefined,
// or a label outside its picture (estimated). node render_check.mjs [folder for the svg files]
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const H = path.dirname(fileURLToPath(import.meta.url)), rd = f => fs.readFileSync(path.join(H, '../parts', f), 'utf8'), out = process.argv[2]; let bad = 0;
const first = f => { const t = rd(f); return t.slice(0, t.indexOf('\n})();') + 7) }, TKRSRC = first('28_js_tk_read.js'), TKGSRC = first('30_js_tk_grow.js');
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
for (const w of [330, 560, 700]) {
  const els = {}, mk = id => ({ id, clientWidth: w, innerHTML: '', children: [], options: [], classList: { toggle() { } }, setAttribute() { }, addEventListener() { }, value: ' The bones', appendChild(x) { this.children.push(x); this.options.push(x) } });
  const an = {}; const window = {};
  const RD = { esc, width: () => w, svg: (a, b, c, l) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${a} ${b}" width="${a}" height="${b}">${c}</svg>`, onRender: f => f(), onResize() { }, anim: o => { an[o.ctl] = o; return { redraw() { } } } };
  window.RD = RD; RD.seg = () => { }; const ctx = vm.createContext({ window, RD, TextEncoder, TextDecoder, Uint8Array, document: { getElementById: id => els[id] = els[id] || mk(id), createElement: () => mk('x') } });
  vm.runInContext(rd('22_js_l1_data.js'), ctx); for (const f of ['22_js_tk_0data.js', '22_js_tk_1util.js', '22_js_tk_2new.js']) vm.runInContext(rd(f), ctx);
  vm.runInContext('window.TKN&&(globalThis.TKN=window.TKN);globalThis.TKV=window.TKV;' + TKRSRC + 'globalThis.TKR=window.TKR;' + TKGSRC + 'globalThis.TKG=window.TKG;', ctx); vm.runInContext(rd('31_js_l1.js'), ctx);
  const pics = {}; const grab = (k, id) => { pics[k] = els[id].innerHTML };
  ['three', 'grow', 'tryo', 'traps', 'voc', 'dig', 'tests', 'near', 'king', 'split', 'cut'].forEach(k => grab(k, 'l1-' + k));
  for (const k of ['bpe', 'enc']) for (let i = 0; i < an[`l1-${k}-ctl`].n; i++) { an[`l1-${k}-ctl`].draw(i); grab(k + (i + 1), 'l1-' + k) }
  const n = (pics.traps.split('switched off')[1].split('<hr')[0].match(/l1-ch/g) || []).length; if (n !== 11) { bad++; console.log('typed special token: want 11 pieces, got', n) }
  for (const [k, s] of Object.entries(pics)) {
    if (!s || /NaN|undefined|Infinity/.test(s)) { bad++; console.log(w, k, 'empty or NaN') }
    for (const m of s.matchAll(/<text x="([\d.-]+)" y="([\d.-]+)" font-size="([\d.]+)"[^>]*?(?:text-anchor="(\w+)")?[^>]*>([^<]*)</g)) {
      const len = m[5].replace(/&\w+;/g, 'x').length * m[3] * .53, x = +m[1], a = /text-anchor="(\w+)"/.exec(m[0])?.[1], l = a === 'end' ? x - len : a === 'middle' ? x - len / 2 : x;
      if (l < -4 || l + len > w + 5) { bad++; console.log(w, k, 'label outside:', m[5], Math.round(l), Math.round(l + len)) } if (+m[3] < 11) { bad++; console.log(w, k, 'small label', m[5]) } }
    if (out) fs.writeFileSync(path.join(out, `${k}_${w}.svg`), s.replace(/var\(--(\w+)\)/g, (_, v) => ({ bg: '#fff', ink: '#2f3437', mute: '#787774', line: '#d9d9d7', soft: '#f7f6f3', acc: '#2f6fb5', acc2: '#dbe7f5', card: '#fff', c1: '#2f6fb5', c2: '#c2703a', c3: '#3f7f56', c4: '#8a5cb8', c5: '#b8983a' })[v] || '#888').replace('<svg class="l1-figsvg"', '<svg font-family="Helvetica,Arial,sans-serif"'));
  }
}
console.log('problems', bad); process.exit(bad ? 1 : 0);
