"""Writes the rows of section 1's table: titles, questions, slogans and parts from the course's own list (../../src/world/world_draw.js, MWD.COURSE), formulas and numbers from here."""
import json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
C = json.loads(subprocess.check_output(['node', '-e', "const vm=require('vm'),fs=require('fs');vm.runInThisContext(fs.readFileSync(process.argv[1],'utf8'));console.log(JSON.stringify(globalThis.MWD.COURSE))", os.path.join(H, '../../src/world/world_draw.js')]))
F = {   # lesson: (anchor, formula, number)
 0: ('m0-upd', 'new weight = old weight − step × slope', 'loss 2.408 → 1.773'),
 1: ('fx-soft', '$q_i$ = $e^{z_i}$ ÷ Σ$_j$ $e^{z_j}$, loss = −ln $q$(true word)', 'scores (2, 1, 0) give (0.665, 0.245, 0.090)'),
 2: ('vc-cos', '$u · v$ = Σ$_i$ $u_i v_i$, and cos $θ$ = $u · v$ ÷ (‖$u$‖ ‖$v$‖)', 'cat and dog in the grown model: 0.827'),
 3: ('mx-mm', '(m × d)(d × n) → m × n', '$W x$: (3 × 2)(2 × 1) gives three scores'),
 4: ('dg-loss', '∇$_W$ $L$ = $(q − y) x$ᵀ', '$q − y$ = (0.665, 0.245, −0.910)'),
 5: ('bp-local', 'slope for an input = slope arriving × local slope; branches add', 'two layers, one step: 2.408 → 0.728'),
 6: ('mg-lin', '∇$_W$ $L$ = $G$ᵀ$X$, in the shape of $W$. $G$: the slopes arriving at the outputs, one row per text', 'one text: cat\'s row (1.330, 0.665)'),
 7: ('rk-ls', '$X$ᵀ$X w$ = $X$ᵀ$y$', 'seconds per word: cat 0.6, dog 0.5'),
 8: ('eg-vec', '$A v$ = $λ v$', 'the habit: 1, 0 and −0.25'),
 9: ('sv-dec', '$W$ = $U$ Σ $V$ᵀ; keep the largest singular values', 'singular values √6 = 2.449 and 1'),
 10: ('gd-top', 'step below 2 ÷ $λ$$_{max}$', 'eight examples: 2 ÷ 0.970 = 2.06'),
 11: ('cv-mult', '−∇loss = $μ$ ∇used. "Used" is how much of the limit a point uses, $μ$ is the price of the limit', 'limit 3: price 6. With a limit of 3.1 the loss falls by about 0.6'),
 12: ('pz-exp', '𝔼[$X$] = Σ $x · p(x)$', 'expected loss 1.658'),
 13: ('ml-mle', 'loss = average of −ln $q$(what came)', 'four words: likelihood 0.00132 for the course\'s model, 0.0156 for the one that knows the habit'),
 14: ('xe-kl', '$H(p, q)$ = $H(p)$ + KL$(p ‖ q)$', '1.658 = 1.040 + 0.618'),
 15: ('mi-ceil', '$I$ ≥ ln $N$ − loss: picking the true partner among $N$ candidates can certify at most ln $N$; $I$ itself may be larger', '16 candidates certify at most 2.77'),
 16: ('er-se', 'standard error = $σ$ ÷ √$n$', '0.829 ÷ √16 = 0.207'),
 17: ('ts-power', '$n$ = (2.802 × $σ$ ÷ gain)². 2.802 stands for a power of 80%, $σ$ is the spread of the paired difference', 'gain 0.274, spread 0.475: 24 shared words'),
 18: ('rd-soft', 'ln Σ $e^z$ = $m$ + ln Σ $e^{z − m}$', 'scores (1000, 999, 0): loss 0.313, not nan'),
 19: ('sg-rep', '$x$ = $μ$ + $σ$ × $ε$, dice outside', 'slope of the average of $x^2$ at mean 1: spread 2 instead of 5.5'),
 20: ('lv-elbo', 'ELBO = ln $p(x)$ − KL(guess ‖ posterior)', '−0.693 − 0.144 = −0.837'),
 21: ('df-score', 'best guess of the noise = −$σ$ × slope of ln $q$, with $σ$ the noise level', 'a pause that reads 5.2 with noise of level 8: guess 0.3658'),
}
rows = []
for p in C['parts']:
    rows.append(f'<tr class="pt" style="--pc:var(--mw-p{p["n"]})"><td colspan="4"><b class="mp-n">{p["n"]}</b>{p["name"]}: <span>{p["question"]}</span></td></tr>')
    for n in p['lessons']:
        l = C['lessons'][n]; a, f, num = F[n]
        f = f.replace('$$_{max}$', '$<sub>max</sub>')
        L = json.load(open(os.path.join(H, 'lessons.json')))[str(n)]; sec = f' <span class="small">(<<{n}#{a}|section {L["sections"][a]}>>)</span>' if a else ''
        f = re.sub(r'(?<=[Σ∇])\$_([A-Za-z])\$', r'<sub><i>\1</i></sub>', f)
        rows.append(f'<tr><td><<{n}|{n} {l["title"]}>>{" <span class=mute>(wider)</span>" if l.get("wider") else ""}</td><td>{l["question"]}<span class="sl">{l["slogan"]}</span></td><td data-h="Keep">{f}{sec}</td><td data-h="By hand">{num or "<span class=mute>see the lesson</span>"}</td></tr>')
sys.stdout.write('\n'.join(rows))
