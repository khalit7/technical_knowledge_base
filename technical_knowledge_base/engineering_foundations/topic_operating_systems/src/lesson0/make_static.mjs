// Writes, as plain HTML (text for the buddy, the reading-time audit and the newcomer review): the strip of the six parts (parts/11_strip), the course map with the earlier pages (parts/20_read_v_map),
// both from the world's one copy (world/world_draw.js, OSW); the numbers, outputs and the job's table from lesson0/out into lesson0/static; and the figures' data (parts/22_js_l0_data.js).
// Run by build.sh. When a lesson publishes: add its page id to LINKS and its header time to TIMES, take its old page out of EARLIER, then rebuild.
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), src = path.join(here, '..'), read = f => fs.readFileSync(path.join(src, f), 'utf8');
vm.runInThisContext(read('world/world_draw.js'));
const D = globalThis.OSW;
const LINKS = { 1: '4475c17b0d0d815ca699dade5a253733', 2: '3f05c17b0d0d811e99f7cb8c15d12697', 3: '4475c17b0d0d816f8e94dc41d28559aa', 4: '4475c17b0d0d8157bf2efbb71f7a9f70', 5: '3f05c17b0d0d81ed9c18cc47c6bfdf76', 6: '4475c17b0d0d8164b36affa084d081e9', 7: '4475c17b0d0d81efaec2f17cf36301ce', 8: '3f05c17b0d0d81a48892cea154ce950b', 9: '4475c17b0d0d8155bc18e5b05fcf1193', 10: '4475c17b0d0d81e5b1a8f9e863054e3a', 11: '3f05c17b0d0d81209ae9d856695dc958', 12: '3f05c17b0d0d8112ad1af99308fa913f', 13: '4475c17b0d0d81188b21d574ff840bf8', 14: '4475c17b0d0d81f6882cdb12d5166883', 15: '3f05c17b0d0d8141be7acc1313570cbf', 16: '4475c17b0d0d81e69e79cff7f52356e7', 17: '3f05c17b0d0d8156a841e4bf28f11293', 18: '4475c17b0d0d81afbed8e5ccee15b277', 19: '3f05c17b0d0d8158b029e9b2ba2e161b', 20: '4475c17b0d0d81638164fe9c9ed4674d' /* lesson number: 'page id' */ };
const TIMES = { 0: 'this page, __T0__', 1: '33 min', 2: '31 min', 3: '33 min', 4: '33 min', 5: '33 min', 6: '30 min', 7: '32 min', 8: '33 min', 9: '33 min', 10: '33 min', 11: '33 min', 12: '33 min', 13: '32 min', 14: '32 min', 15: '32 min', 16: '33 min', 17: '33 min', 18: '33 min', 19: '32 min', 20: '32 min' /* lesson number: '32 min' */ };
const EARLIER = [   // [title on the page, page id]
    ];
const head = read('parts/10_header.html'), t0 = (head.match(/Reading: (\d+) min/) || [])[1];
if (!head.includes(D.place(0))) throw new Error('10_header.html must say: ' + D.place(0));
const note = '<!-- written by src/lesson0/make_static.mjs; do not edit -->\n', put = (f, s) => fs.writeFileSync(path.join(src, 'parts', f), note + s + '\n');
put('11_strip.html', '<div id="l0-strip">' + D.strip({ lesson: 0, href: n => '#l0-part-' + n }) + '</div>');
let m = D.courseMap({ lesson: 0, href: n => LINKS[n] && 'https://app.notion.com/p/' + LINKS[n], time: n => TIMES[n] && TIMES[n].replace('__T0__', t0 + ' min') });
const plain = m.replace('follow an address to its frame, say', 'find the real place behind an address, say').replace('find a lost addition and a deadlock, and serve', 'find out why a counter is wrong and why a program waits for ever, and serve'); // the world\'s wording uses words that this lesson has not taught
if (plain === m) throw new Error('the world\'s outlook lines have changed'); m = plain;
let k = 0; m = m.replace(/<div class="pt/g, () => '<div id="l0-part-' + (++k) + '" class="pt');
if (k !== 6) throw new Error('expected 6 cards, got ' + k);
m = m.replace(/<a href="https:/g, '<a target="_blank" rel="noopener noreferrer" href="https:').replace(/<h4>/g, '<h3>').replace(/<\/h4>/g, '</h3>').replace(/`([^`]+)`/g, '<code>$1</code>').replace(/(<\/li>|<\/p>|<\/h3>|<ol>)/g, '$1\n');
const old = EARLIER.length ? '<details class="l0-why" id="l0-old"><summary>The earlier pages, until their lessons replace them</summary>\n<p>They teach much of the same material for a reader who already knows operating systems. When a lesson is published, its page leaves this list.</p>\n<ul>\n' +
  EARLIER.map(([t, id]) => `<li>{{${t}|n:${id}}}</li>`).join('\n') + '\n</ul></details>\n' : '';
put('20_read_v_map.html', m + '\n' + old + '<p>The page that stood here before the course is in the {{Advanced|#t-adv}} tab. The tabs OS simulators, Syscall tracer and Debug lab belong to it as well; their parts will move to the lessons that teach them.</p>\n</section>\n</div>');

// ---- what the runs printed
const st = path.join(here, 'static'); fs.mkdirSync(st, { recursive: true });
const out = n => read('lesson0/out/' + n + '.txt'), save = (n, s) => fs.writeFileSync(path.join(st, n), s + '\n'), need = (s, re, what) => { const x = s.match(re); if (!x) throw new Error('no ' + what); return x }, num = n => Number(n).toLocaleString('en-US');
const a = out('alone'), addr = need(a, /trainer: my list is at (0x\w+) and holds 11/, 'address')[1]; need(a, new RegExp('evaluator: my list is at ' + addr + ' and holds 22'), 'same address'); save('addr.html', addr);
const run1 = out('switches').split('run 2')[0]; save('sw_t.html', need(run1, /trainer: computing 1\.50.*?(\d+) times/, 'trainer')[1]); save('sw_e.html', need(run1, /evaluator: computing 1\.50.*?(\d+) times/, 'evaluator')[1]);
const w = out('wrong'); need(w, /Segmentation fault/, 'segmentation fault');
save('wrong.txt', "# both lines are wrong on purpose\n$ python3 -c 'import ctypes; ctypes.memset(4096, 1, 1)'\nSegmentation fault\n\n$ python3 -c 'open(\"/dev/vdb\", \"r+b\")'\n" + need(w, /PermissionError.*/, 'refusal')[0]);
const p = out('power').split('== run ').slice(1).map(r => r.split('\n').filter(l => /^(both|a\.txt|b\.txt)/.test(l)).join('\n')); if (p.length !== 3 || p.some(x => x !== p[0])) throw new Error('the three power cuts differ');
save('power.txt', p[0].replace('\na.txt', '\n--- power cut, new start ---\na.txt'));
save('killed.txt', need(out('killed'), /^bash: .*Killed.*$/m, 'killed')[0].replace(/ {3,}/g, '   '));
const W = out('walls'), kv = t => need(W, new RegExp('uname -r +' + t + '\\n([\\d.]+)'), t)[1]; if (kv('on the PC') !== kv('in a container on the PC')) throw new Error('kernels differ');
save('kpc.html', kv('on the PC')); save('kvm.html', kv('in a virtual machine on the PC')); save('nproc.html', ({ 3: 'three' })[need(W, /wc\):\n(\d+)/, 'processes')[1]]);
const KEY = ['start', 'workers', 'steps', 'save', 'end'], NAME = ['Start', 'Prepare', 'Train', 'Save', 'End'], DOES = ['Python and PyTorch are loaded', 'model, optimizer, two workers', '150 steps', 'checkpoint, on the disk', 'tidy up'];
const C = out('count'), T = out('time'), c = KEY.map(x => JSON.parse(need(C, new RegExp('^' + x + ' (\\{.*\\})', 'm'), x)[1])), ms = KEY.map(x => +need(T, new RegExp('^' + x + ' (\\d+) ms', 'm'), x)[1]);
const calls = c.map(x => x.calls), total = calls.reduce((x, y) => x + y), sum = ms.reduce((x, y) => x + y); if (+need(C, /^all (\d+)/m, 'all')[1] !== total) throw new Error('calls do not add up');
save('job.html', '<div class="tw"><table class="l0-t l0-j">\n<tr><th>Part</th><th>Time, ms</th><th>Calls to the kernel</th><th>What happens</th></tr>\n' + KEY.map((x, i) => `<tr><td>${NAME[i]}</td><td>${ms[i]}</td><td>${num(calls[i])}</td><td>${DOES[i]}</td></tr>`).join('\n') +
  `\n<tr class="sum"><td>Together</td><td>${num(sum)}</td><td>${num(total)}</td><td></td></tr>\n</table></div>`);
save('steps.html', '150'); save('runs.html', '21'); save('total.html', num(total)); save('earlysum.html', `${num(calls[0])} + ${num(calls[1])} = ${num(calls[0] + calls[1])}`); save('perstep.html', String(Math.round(calls[2] / 150 / 10) * 10)); save('others.html', [...out('calls').matchAll(/^all (\d+)/gm)].map(x => num(x[1])).join(' and ')); save('endms.html', need(out('end'), /^train\.py (\d+) ms/m, 'end')[1]); save('exitms.html', need(out('end'), /^train_exit\.py (\d+) ms/m, 'end')[1]); save('earlypc.html', String(Math.round((calls[0] + calls[1]) / total * 100))); save('summs.html', num(sum)); save('whole.html', num(need(T, /^whole (\d+)/m, 'whole')[1]));
fs.writeFileSync(path.join(src, 'parts/22_js_l0_data.js'), '// written by src/lesson0/make_static.mjs from lesson0/out; do not edit by hand\nwindow.L0D=' + JSON.stringify({ addr, ms, calls, names: NAME, does: DOES, kpc: kv('on the PC'), kvm: kv('in a virtual machine on the PC') }) + ';\n');
