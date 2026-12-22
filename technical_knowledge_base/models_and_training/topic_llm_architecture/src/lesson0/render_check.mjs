// render_check.mjs: draws every figure of lesson 0 without a browser (a stub page), at three widths; fails on an error, NaN or undefined,
// or a label outside its picture (estimated). node render_check.mjs [folder for the svg files]
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const H = path.dirname(fileURLToPath(import.meta.url)), rd = f => fs.readFileSync(path.join(H, '../parts', f), 'utf8'), out = process.argv[2]; let bad = 0;
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
for (const w of [330, 560, 700]) {
  const els = {}, mk = id => ({ id, clientWidth: w, innerHTML: '', children: [], options: [], classList: { toggle() { } }, setAttribute() { }, appendChild(x) { this.children.push(x); this.options.push(x) } });
  let trip; const window = { L0D: null };
  const RD = { esc, width: () => w, svg: (a, b, c, l) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${a} ${b}" width="${a}" height="${b}">${c}</svg>`, onRender: f => f(), onResize() { }, anim: o => { trip = o; return { redraw() { } } } };
  window.RD = RD; const ctx = vm.createContext({ window, RD, document: { getElementById: id => els[id] = els[id] || mk(id), createElement: () => mk('x') } });
  vm.runInContext(rd('22_js_l0_data.js'), ctx); vm.runInContext(rd('23_js_l0.js'), ctx);
  const pics = {}; const grab = (k, id) => { pics[k] = els[id].innerHTML };
  ['rows', 'head', 'hide', 'ffn', 'block', 'lens', 'push', 'agree'].forEach(k => grab(k, 'l0-' + k));
  for (let i = 0; i < trip.n; i++) { trip.draw(i); grab('trip' + (i + 1), 'l0-trip') }
  for (const [k, s] of Object.entries(pics)) {
    if (!s || /NaN|undefined|Infinity/.test(s)) { bad++; console.log(w, k, 'empty or NaN') }
    for (const m of s.matchAll(/<text x="([\d.-]+)" y="([\d.-]+)" font-size="([\d.]+)"[^>]*?(?:text-anchor="(\w+)")?[^>]*>([^<]*)</g)) {
      const len = m[5].replace(/&\w+;/g, 'x').length * m[3] * .53, x = +m[1], a = /text-anchor="(\w+)"/.exec(m[0])?.[1], l = a === 'end' ? x - len : a === 'middle' ? x - len / 2 : x;
      if (l < -4 || l + len > w + 5) { bad++; console.log(w, k, 'label outside:', m[5], Math.round(l), Math.round(l + len)) } if (+m[3] < 11) { bad++; console.log(w, k, 'small label', m[5]) } }
    if (out) fs.writeFileSync(path.join(out, `${k}_${w}.svg`), s.replace(/var\(--(\w+)\)/g, (_, v) => ({ bg: '#fff', ink: '#2f3437', mute: '#787774', line: '#d9d9d7', soft: '#f7f6f3', acc: '#2f6fb5', acc2: '#dbe7f5', card: '#fff', c1: '#2f6fb5', c2: '#c2703a', c3: '#3f7f56', c4: '#8a5cb8', c5: '#b8983a' })[v] || '#888').replace('<svg class="l0-figsvg"', '<svg font-family="Helvetica,Arial,sans-serif"'));
  }
}
console.log('problems', bad); process.exit(bad ? 1 : 0);
