"""The sentences and tables of lesson 16 that quote the card: card.json -> texts.json. Run it after on_card.py; it stops when a claim in the text no longer fits the numbers."""
import json, os, re, statistics as S
H = os.path.dirname(os.path.abspath(__file__)); K = json.load(open(H + '/card.json')); C = json.load(open(H + '/cpu.json')); T = {}; mid = S.median
def yes(c, w): assert c, 'the text no longer fits: ' + w
# section 4: line() on the card, three runs
F = [[[float(v) for v in re.findall(r'\d+\.\d+', l)] for l in r['out'].split('\n')] for r in K['programs']['fused']]; g = lambda i: mid(r[i][0] for r in F); q = lambda v: f'{v:.3f}' if v < .1 else f'{v:.2f}'
yes(all(2.9 < r[4][0] / r[5][0] < 3.05 for r in F) and all(r[i][0] > r[i + 1][0] for r in F for i in (0, 2)), 'three times')
T['fused'] = '<p><b>Then on the card</b>, the same program, three runs, the middle one shown:</p>\n<div class="tw"><table class="tc-t"><thead><tr><th>numbers in x</th><th class="n">eager, ms</th><th class="n">compiled, ms</th></tr></thead><tbody>\n' + '\n'.join(f'<tr{" class=on" if i == 4 else ""}><td>{n}</td><td class="n">{q(g(i))}</td><td class="n">{q(g(i + 1))}</td></tr>' for i, n in ((0, '4'), (2, '1,000,000'), (4, '100,000,000'))) + f'''
</tbody></table></div>
<p>With 100 million numbers the count can be seen on the clock: {q(g(4))} / {q(g(5))} is 3.0, and 24 / 8 is 3. With 4 numbers, on the card, one kernel instead of three saves a little time for handing over: {q(g(0))} against {q(g(1))} ms.</p>'''
# section 5
k = [list(map(int, re.findall(r'(\d+) kernels forward, (\d+) backward', l)[0])) for l in K['programs']['kernels']['out'].split('\n')]; e, c = k
P = [K[f'puzzle{i}'] for i in (1, 2, 3)]; NM = K['names']
yes(all(sum(NM[f'{a} {b}'].values()) == v for a, w in (('eager', e), ('compiled', c)) for b, v in zip(('forward', 'backward'), w)), 'the count and the names'); mm = lambda n: sum(v for k, v in NM[n].items() if re.search('cutlass|cublas|sgemm|scal_kernel', k) and 'fmha' not in k)
ln = [sum(v for k, v in NM[a + ' backward'].items() if re.search(r'layer_n|GammaBeta', k)) for a in ('eager', 'compiled')]; yes(ln[0] == 18 and ln[1] > 40 and mm('eager forward') > 30 and mm('compiled forward') > 30 and c[0] < e[0] and c[1] > e[1], 'why not fewer')
LN = K['layernorm']; lu = lambda n: mid(r[n]['us on the card'][0] for r in LN)
yes(all(r['backward rule in the table'] and r[f'compiled {b}']['us on the card'][0] < r[f'eager {b}']['us on the card'][0] and r[f'compiled {b}']['kernels'] > r[f'eager {b}']['kernels'] for r in LN for b in (8, 256)), 'LayerNorm alone: more kernels, less time')
T['kernels'] = f'''<h3>Does the card get fewer kernels now?</h3>
<p>For <code>line</code> it was one kernel instead of three. And for the whole small GPT? We counted with lesson 12's profiler, one step with 8 windows, without the update:</p>
<div class="tw"><table class="tc-t"><thead><tr><th>kernels in one step</th><th class="n">forward</th><th class="n">backward</th><th class="n">together</th></tr></thead><tbody>
<tr><td>eager</td><td class="n">{e[0]}</td><td class="n">{e[1]}</td><td class="n">{sum(e)}</td></tr>
<tr class="on"><td>compiled</td><td class="n">{c[0]}</td><td class="n">{c[1]}</td><td class="n">{sum(c)}</td></tr>
</tbody></table></div>
<p><b>About as many, and not fewer.</b> The names of the kernels show two reasons:</p>
<ul>
<li><b>The matmuls stay.</b> One matmul is often several kernels on the card, and they are all still there: about {round(mm('compiled forward'), -1)} of the {c[0]} on the way forward.</li>
<li><b>Inductor also takes apart.</b> For the way back of the 9 LayerNorms (two in each of the 4 blocks and one at the end) eager uses {ln[0]} ready-made kernels, the compiled code more than 40 small ones that it wrote itself. Inductor knows this way back as multiplications, additions and sums, and small parts can be joined with their neighbours. So it takes apart in order to fuse. The card loses nothing by it: for one LayerNorm alone, forward and back, it worked {lu('compiled 8'):.1f} µs instead of {lu('eager 8'):.1f} with 8 windows, and {lu('compiled 256'):.0f} instead of {lu('eager 256'):.0f} with 256.</li>
</ul>
<p>So the card gets no fewer kernels, and yet the compiled model is faster: fewer operations pass through PyTorch. Section 6 shows it.</p>'''
# section 6: three sizes, three runs each
def row(i, clocks=False):
    R = [K[f'sizes{n}'][i] for n in (1, 2, 3)]; E, D = ([r[m]['steady'] for r in R] for m in ('eager', 'default'))
    if clocks: E, D = ([(mid(r[m]['whole block']), min(r[m]['whole block']), max(r[m]['whole block'])) for r in K['clocks']] for m in ('eager', 'compiled'))
    a, b = mid(v[0] for v in E), mid(v[0] for v in D); f = mid(r['default']['first steps'][0] for r in R) / 1000
    yes(max(v[2] for v in D) < min(v[1] for v in E), 'the ranges are apart'); a, b, f = round(a, 2), round(b, 2), round(f, 1); N = f * 1000 / (a - b)
    return dict(a=a, lo=min(v[1] for v in E), hi=max(v[2] for v in E), b=b, lo2=min(v[1] for v in D), hi2=max(v[2] for v in D), f=f, N=N, say=int(round(N, -2)), pc=100 * (a - b) / a, sec=N * a / 1000)
HD = [[[float(v) for v in re.findall(r'(\d+\.\d+) ms', l)] for l in r['out'].split('\n')] for r in K['programs']['handing']]; hm = lambda i, j: mid(r[i][j] for r in HD)
yes(all(r[i][1] - r[i][0] < .05 for r in HD for i in (0, 1)) and all(r[i][0] < r[i][1] / 3 for r in HD for i in (2, 3)) and all(max(r[i + 1][1] for r in HD) < min(r[i][1] for r in HD) for i in (0, 2)), 'who sets the pace')
th = '\n'.join(f'<tr><td>{n}</td><td class="n">{hm(i, 0):.2f} ms</td><td class="n">{hm(i, 1):.2f} ms</td></tr>' for i, n in enumerate(('8 windows, eager', '8 windows, compiled', '256 windows, eager', '256 windows, compiled')))
A, B, W = row(0, True), row(1), row(2); A0 = row(0)      # 8 windows: both_clocks.py on the quieter computer; A0: steady.py, earlier and busier
GP = [mid(r['eager'][k]) - mid(r['compiled'][k]) for r in K['clocks'] for k in ('each step, median', 'each step, mean', 'whole block')]; yes(.3 < min(GP) and max(GP) < .42, 'the saving at 8 windows, by three clocks')
yes(all(r['load'] < 5 for r in K['clocks']) and all(K[f'sizes{n}'][0]['load before'] > r['load'] for n in (1, 2, 3) for r in K['clocks']), 'quieter')
PZ = sorted(([float(v) for v in re.findall(r'steps 101 to 300: ([\d.]+)', r['cold']['out'])] for r in P), key=lambda v: v[0] - v[1])[1]; yes(f'{PZ[0] - PZ[1]:.2f}' == '0.19' and 22000 < 4400 / .19 < 23500, 'the puzzle as shown')
WK = K['work']; wm = lambda n, q: mid(r[n][q] for r in WK); tot = lambda n: mid(r[n]['forward'] + r[n]['backward'] for r in WK); ONE = ('eager', 'list only', 'compiled')
yes(all(r[n]['operations'] == WK[0][n]['operations'] and r[n]['launches'] == WK[0][n]['launches'] for r in WK for n in ONE) and WK[0]['eager']['operations'] == WK[0]['list only']['operations'] and WK[0]['eager']['launches'] == sum(e) and WK[0]['compiled']['launches'] == sum(c), 'counts')
yes(all(r['compiled']['forward'] + r['compiled']['backward'] < .9 * min(r[n]['forward'] + r[n]['backward'] for n in ONE[:2]) and r['list only']['forward'] + r['list only']['backward'] > .97 * (r['eager']['forward'] + r['eager']['backward']) and 1 < r['eager']['us a launch'] < 3 and 1 < r['compiled']['us a launch'] < 3 for r in WK), 'who saves')
yes(wm('list only', 'Python calls forward') < .6 * wm('eager', 'Python calls forward'), 'Python calls')
GW = '\n'.join(f'<tr{" class=on" if n == "compiled" else ""}><td>{t}</td><td class="n">{wm(n, "operations"):,.0f}</td><td class="n">{wm(n, "launches"):.0f}</td><td class="n">{tot(n):.2f}</td></tr>' for n, t in zip(ONE, ('eager', 'the list, but without the compiler', 'compiled')))
ALL = [tuple(float(v) for v in re.findall(r'steps 101 to 300: ([\d.]+)', r[w]['out'])) for r in P for w in ('cold', 'again')] + [(r['eager']['steady'][0], r['default']['steady'][0]) for r in [K[f'sizes{n}'][0] for n in (1, 2, 3)] + [K['same'][k] for k in '10'] + [K['modes8']]] + [tuple(mid(r[m]['whole block']) for m in ('eager', 'compiled')) for r in K['clocks']]
SV = [a - b for a, b in ALL]; PC = [100 * (a - b) / a for a, b in ALL]; LO, HI = round(min(SV), 2), round(max(SV), 2)
yes(len(ALL) == 15 and 9 < min(PC) < 9.5 and 23 < max(PC) < 24 and (LO, HI) == (.18, .54), 'all runs with 8 windows'); BE = [round(4400 / v, -2) for v in (HI, LO)]; yes(BE == [8100, 24400] and BE[1] * max(a for a, _ in ALL) < 60000, 'the range of break-even')
yes(wm('compiled', 'launches') > wm('eager', 'launches') and .22 < 1 - tot('compiled') / tot('eager') < .28, 'a quarter less')
names = ('8 windows', '256 windows', '64 windows, model twice as wide')
yes(17 < A['pc'] < 19 and B['pc'] < 7 and W['pc'] < 5 and all(4 < r['f'] < 5 for r in (A, B, W)), 'gains')
tr = '\n'.join(f'<tr><td>{n}</td><td class="n">{r["a"]:.2f} ({r["lo"]:.2f} to {r["hi"]:.2f})</td><td class="n">{r["b"]:.2f} ({r["lo2"]:.2f} to {r["hi2"]:.2f})</td><td class="n">{r["a"] - r["b"]:.2f} ms, {r["pc"]:.0f}%</td></tr>' for n, r in zip(names, (A, B, W)))
T['gain'] = f'''<p>First, what is saved. We timed whole training steps of the small GPT on the card, with the update and without the first steps. Eager and compiled take turns, 200 steps each (60 with large batches), so that a busy moment of the computer hits both. In brackets the fastest and the slowest of these rounds:</p>
<div class="tw"><table class="tc-t"><thead><tr><th>batch</th><th class="n">eager, ms a step</th><th class="n">compiled, ms a step</th><th class="n">saved</th></tr></thead><tbody>
{tr}
</tbody></table></div>
<p>The rounds of the two never overlap, so the gain is real (lesson 12's rule). With 8 windows the exact figure moves: all our {len(ALL)} runs of this case, with the puzzle's and one of section 7, gave 9 to 24%. So, for this model and this card: <b>9 to 24% with small batches, 3 to 5% with large ones</b>.</p>
<h3>Where does the gain come from?</h3>
<p><b>The answer first:</b> with small batches the gain comes from fewer operations passing through PyTorch, {wm("compiled", "operations"):.0f} instead of {wm("eager", "operations"):,.0f}. It is not fewer kernels, and it is not less Python. Here is how we know.</p>
<p>Two expressions we need. An operation <b>passes through PyTorch</b> when it is called at the dispatcher: a look-up, a check, a new tensor with its note. <b>The processor's side</b> of a step is everything until the last kernel is handed over: Python, those operations, and the handing over.</p>
<p>With 8 windows the processor's side sets the pace (lesson 12): the card is done only {hm(0, 1) - hm(0, 0):.2f} ms after the last kernel was handed over, so it was always waiting for the next one. So we time that side alone, forward and backward, in three versions:</p>
<div class="tw"><table class="tc-t"><thead><tr><th>8 windows, one step without the update</th><th class="n">operations through PyTorch</th><th class="n">kernels</th><th class="n">processor's side, ms</th></tr></thead><tbody>
{GW}
</tbody></table></div>
<ul>
<li><b>Eager</b> is what we compare with. (The profiler also counts operations that are called inside others, so there are more than lesson 9's 137 + 290.)</li>
<li><b>The list without the compiler</b>: <code>backend="eager"</code> makes PyTorch read the function and then carry out its list one operation at a time. Python no longer goes through the lines of the model, and nothing is gained. So it is not Python.</li>
<li><b>Compiled</b>: more kernels, and still a quarter less time. So it is not the kernels. What is left is the first column.</li>
</ul>
<p>That is a conclusion from the table; we did not time each operation.</p>
<details class="tc-why"><summary>Is there really less Python in the middle row?</summary><p>We counted the function calls in Python on the way forward: {wm("eager", "Python calls forward"):.0f} eager, {wm("list only", "Python calls forward"):.0f} with the list alone, and {wm("compiled", "Python calls forward"):.0f} compiled. So half as many gain nothing, and the version with the most is the fastest. Times in the table: medians, the middle one of three program runs.</p></details>
<p><b>Large batches:</b> with 256 windows the processor is done after {hm(2, 0):.1f} ms and the card after {hm(2, 1):.1f}. The card sets the pace, so the saving must be there, between the matmuls and attention, which are the same kernels as before. That too is a conclusion.</p>
<h3>After how many steps has it paid?</h3>
<p>Now the price. With 8 windows the first step took {A["f"]:.1f} s, which is {A["f"] * 1000:,.0f} ms, and each later step saves {A["a"] - A["b"]:.2f} ms. {A["f"] * 1000:,.0f} / {A["a"] - A["b"]:.2f} is about {A["say"]:,} steps. In general: the first call, divided by (time of an eager step − time of a compiled step).</p>
<p>With 256 windows the first step took {B["f"]:.1f} s: {B["f"] * 1000:,.0f} / {B["a"] - B["b"]:.2f}, about {B["say"]:,} steps. Fewer steps, but more time: {B["say"]:,} × {B["a"]:.1f} ms is {B["sec"]:.0f} s, and {A["say"]:,} × {A["a"]:.2f} ms is {A["sec"]:.0f} s.</p>
<p><b>It is a range, not a number.</b> With 8 windows the smallest saving in those {len(ALL)} runs was {LO:.2f} ms, the largest {HI:.2f}. So break-even comes after about {BE[1]:,.0f} steps with the one and {BE[0]:,.0f} with the other: <b>8,000 to 25,000 steps with 8 windows, less than a minute</b> on this card. Our puzzle's 300 steps save {300 * (A["a"] - A["b"]) / 1000:.1f} s. Why the saving moves so much we do not know. If the finished code is still in the cache, the first step takes less than a second, and break-even comes much earlier.</p>
<p><b>On the CPU we could not measure a gain.</b> In three runs of the puzzle there, later steps took @@CPUE@@ ms eager and @@CPUC@@ ms compiled. The ranges overlap, so nothing pays back the first step of @@CPUF@@ s. About four fifths of the model's time there goes into matmuls and attention (lesson 12's profiler), and they stay.</p>
<div class="tc-chk"><b>Check yourself.</b> Your model needs 100 ms for a step, compiled 80 ms, and the first call takes 60 s. When has it paid?<details><summary>Answer</summary><p>60,000 / 20 = 3,000 steps, after about 5 minutes of training.</p></details></div>'''
V = [re.findall(r'step 1: (\d+) ms.*?steps 101 to 300: ([\d.]+)', t) for t in C['puzzle']]; r1 = lambda v, d: f'{min(v):.{d}f} to {max(v):.{d}f}'; ce, cc = [float(v[0][1]) for v in V], [float(v[1][1]) for v in V]; yes(max(cc) > min(ce), 'the CPU ranges overlap')
T['gain'] = T['gain'].replace('@@CPUE@@', r1(ce, 1)).replace('@@CPUC@@', r1(cc, 1)).replace('@@CPUF@@', r1([float(v[1][0]) / 1000 for v in V], 1))
T['paycap'] = f'<p class="tc-cap">The small GPT, batches of 8, drawn from the table: eager {A["a"]:.2f} ms a step, compiled {A["b"]:.2f} ms after a first step of {A["f"]:.1f} s.</p>'
T['pay'] = dict(eager=A['a'], compiled=A['b'], first=A['f'], at=A['N'], say=A['say'], end=20000, xt=[0, 10000, 20000], yt=[10, 20, 30])
u = lambda p, n: [float(re.findall(r'steps 101 to 300: ([\d.]+)', r[p]['out'])[n]) for r in P]; yes(max(u('cold', 1) + u('again', 1)) < min(u('cold', 0) + u('again', 0)), 'the puzzle')
T['worth'] = f'On the card, with batches of 8, its later steps took 9 to 24% less time, and after 8,000 to 25,000 steps, less than a minute of training, the first one is paid for. With <code>mode="reduce-overhead"</code> a step took less than half the time of an eager one, the strongest result of this lesson; then what you keep, such as losses, must be copied. For 300 steps it was not worth it. With large batches it saved 3 to 5%, and on our CPU we measured no gain.'
# section 7: the modes
M8, MW = K['modes8'], K['modesW']; v = lambda x: f'{x[0]:.2f} ({x[1]:.2f} to {x[2]:.2f})'; r8, rw = M8['reduce-overhead'], MW['reduce-overhead']
yes(r8['steady'][0] < .6 * M8['default']['steady'][0] and .97 < rw['steady'][0] / MW['default']['steady'][0] < .99 and rw['steady'][2] < MW['default']['steady'][1] and all('not finished after, s' in r for k in ('tune8', 'tuneW') for r in K[k]), 'modes')
T['modehead'] = '<th class="n">8 windows, ms a step</th><th class="n">64 windows, model twice as wide</th>'
T['modes'] = f'''<tr><td>eager, to compare</td><td></td><td class="n">{v(M8["eager"]["steady"])}</td><td class="n">{v(MW["eager"]["steady"])}</td></tr>
<tr><td>none given (<code>"default"</code>)</td><td>nothing</td><td class="n">{v(M8["default"]["steady"])}</td><td class="n">{v(MW["default"]["steady"])}</td></tr>
<tr class="on"><td><code>"reduce-overhead"</code></td><td>records the hand-over of all kernels once, then hands them over in one go</td><td class="n"><b>{v(r8["steady"])}</b></td><td class="n">{v(rw["steady"])}</td></tr>
<tr><td><code>"max-autotune"</code></td><td>the same, and it writes several kernels of its own for each matmul, tries them, and keeps the fastest</td><td class="n" colspan="2">not finished compiling after 90 s</td></tr>'''
T['modetext'] = f'''<p><code>"reduce-overhead"</code> does what its name says. With 8 windows the processor's side now has almost nothing left to do: {r8["steady"][0]:.2f} ms, less than half the time of <b>eager</b>, and {100 * (1 - r8["steady"][0] / M8["default"]["steady"][0]):.0f}% less than the <b>default mode</b>. With the wide model the card sets the pace, and little changes.</p>
<details class="tc-why"><summary>Who records here, and what?</summary><p>Not Dynamo: it has read your Python before. This time the driver of the card notes which kernel runs after which, and with which places in memory. NVIDIA calls such a recording a <b>CUDA graph</b>. It is the third thing called "graph" in this lesson, and the only one on the card's side; inside: {{{{CUDA graphs|n:4445c17b0d0d81fa8e5ec99c7850c9e0}}}} (lesson 22 of the CUDA course).</p></details>
<p><b>Why is it not the normal setting?</b> It uses more memory, says PyTorch's description, and PyTorch records anew for each new size. Two more steps are slow at the start: here the second took {r8["first steps"][1]:.0f} ms, the third {r8["first steps"][2]:.0f}. And it has a trap, which comes next.</p>
<p><code>"max-autotune"</code> was still compiling when we stopped it after 90 s, for both sizes. PyTorch's own page says that it {{{{"compiles for a long time"|https://pytorch.org/get-started/pytorch-2-x/}}}}; what it gains we do not know.</p>'''
# section 7: what reduce-overhead overwrites; .to after compiling
if all(p in K for p in ('kept1', 'kept2', 'kept3', 'keptdefault')):
    KP = [K[f'kept{i}']['out'].split('\n') for i in (1, 2, 3)]; vals = lambda l: l.split(':')[1].split()
    yes(all(r == KP[0] for r in KP) and len(KP[0]) == 4, 'three runs, the same output'); g = [vals(l) for l in KP[0]]; last = g[0][5]
    yes(g[0] == g[1] and len(set(g[0])) == 6 and g[2] == g[3] == ['error'] + [last] * 5, 'an error once, then the last loss')
    yes([vals(l) for l in K['keptdefault']['out'].split('\n')] == [g[0]] * 4, 'the default mode keeps')
    k0, k1, kd = K['kept_reduce_keep_0'], K['kept_reduce_keep_10'], K['kept_default_keep_10']; s0, s1, sd = K['kept_reduce_sum_0'], K['kept_reduce_sum_10'], K['kept_default_sum_10']
    BAD = ('loss', 'loss.detach()', 'scores', 'scores.detach()'); yes(k0['loss'] == ['error'] * 2 + ['wrong'] * 3 + ['right'] and all(k0[n] == ['error'] + ['wrong'] * 4 + ['right'] for n in BAD[1:]) and all(k1[n] == ['wrong'] * 5 + ['right'] for n in BAD) and all(v == ['right'] * 6 for v in (k0['scores.argmax(-1)'], k1['scores.argmax(-1)'], *kd.values())), 'what is overwritten')
    near = lambda v: abs(v[0] - v[1]) < 2e-4; yes(all(near(q[n]) for q in (s0, s1, sd) for n in ('total = 0', 'total = zeros')) and 'overwritten' in s0['total = loss.detach()'] and not near(s1['total = loss.detach()']), 'sums'); w = s1['total = loss.detach()']
    T['kept'] = '\n'.join(KP[0])
    T['kepttext'] = f'''<ul>
<li><b><code>loss.item()</code></b> takes the number out at once, and <b><code>.clone()</code></b> makes a copy in memory of its own. Both are right.</li>
<li><b>The loss itself, or <code>loss.detach()</code></b>, which was right for keeping losses in lesson 11: loss 1 gives an error.</li>
<li><b>Losses 2 to 5 give no error, and they are wrong</b>: {last} is the loss of step 6.</li>
</ul>
<p><b>Do not wait for the error.</b> PyTorch marks old results as overwritten only while it warms up and records, in the first two steps. Running the recording again marks nothing (we read that in its code). Here, with four trainings in one program, only loss 1 gave an error; with a single training, losses 1 and 2; in steps 11 to 16, none.</p>
<p><b>What else can you keep?</b> Scores are overwritten like the loss; <code>scores.argmax(-1)</code> is safe. A running sum <code>total += loss.detach()</code> is right if it starts with <code>total = 0</code>, because the sum has its own memory. Started with <code>total = loss.detach()</code> it is wrong: {w[0]:.2f} instead of {w[1]:.2f} for steps 11 to 16. In the default mode all of this is right.</p>'''
if all(v['in all'] > v['readings before the move'] for v in K['moved'].values()):      # a run without reset() is not used
    MV = K['moved']; yes(all(v['same object'] and v['same Parameter'] and v['device'] == 'cuda' and v['in all'] - v['readings before the move'] == 1 for v in MV.values()), '.to after compiling')
    T['movedtext'] = '<code>.to("cuda")</code> after it works too, wrapped or in place. If the model has already been called on the CPU, that first reading was for nothing, because the device is guarded: we counted one more reading.'
SH = [r['out'] for r in K['short']]; pe = lambda t: [(float(a), float(b.replace(',', ''))) for a, b in re.findall(r'full batches ([\d.]+) ms, the last one ([\d,.]+) ms', t)]
yes(all(p[0][1] > 1500 and max(p[1][1], p[2][1]) < 4 and max(a for a, _ in p) < 1.1 * min(a for a, _ in p) for p in map(pe, SH)), 'one more compilation, not one in each epoch'); sh = pe(SH[0])
T['short'] = SH[0]; one = float(re.findall(r'a batch of 1: ([\d,.]+)', SH[0])[0].replace(',', '')); yes(one > 1000, 'a batch of 1')
T['shorttext'] = f'''<p><b>Once, not in every epoch.</b> At the end of the first epoch PyTorch read and compiled again, and the training stood still for {sh[0][1] / 1000:.1f} s. The new version is open. So the 40 at the end of epoch 2 and 3 found it ready: {sh[1][1]:.1f} ms and {sh[2][1]:.1f} ms. The full batches are no slower than before. Only a batch of one window costs another compilation, {one / 1000:.1f} s here.</p>'''
T['src'] = '''<p class="tc-src">Everything in this tab ran on PyTorch 2.16.0 with Python 3.13 on Linux in December 2026, on one RTX 5090 and on the same computer's CPU with 4 threads. Other programs were running on the computer, among them work on a second card. Programs, outputs and the scripts that ran them are in <code>src/lesson16/</code> beside this lesson. The function and its modes: {{torch.compile|https://docs.pytorch.org/docs/2.16/generated/torch.compile.html}}; what is read, guarded and read again: {{the programming model|https://docs.pytorch.org/docs/2.16/user_guide/torch_compiler/compile/programming_model.html}}; how it is built: {{the PyTorch 2 paper|https://docs.pytorch.org/assets/pytorch2-2.pdf}}.</p>'''
json.dump(T, open(H + '/texts.json', 'w'), indent=1); print('texts', len(T))
