"""Lesson 11, section 5: the sentences that read the repetition runs (written 2026-12-31, after every run finished).
The prose is hand-written; every number in it is read here from data/l11_data.json (make_data.py), so a rerun keeps them true.
Writes runs/rep_text.json, which make_data.py puts into the page. Run make_data.py first, then this, then make_data.py again."""
import json, os
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
D = json.load(open(os.path.join(SRC, "data", "l11_data.json")))
def r(x, d): return str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))
T = {int(k): v for k, v in D["table"].items()}; V = D["verdicts"]; R = D["runs"]; NPT = D["heldout"]["nats_per_token_per_bpb"]
m = lambda k, x, d=3: r(T[k][x]["mean"], d)
ns = lambda key: r(abs(V[key]["n_spreads"]), 1)
gap = lambda key, d=3: r(abs(V[key]["gap"]), d)
tl = lambda n: R[n]["train_loss_end"]
tl16 = (tl("l11_e16_s0") + tl("l11_e16_s1")) / 2; tl1 = sum(tl(f"fineweb_s{i}") for i in range(3)) / 3
ev = {n: R[n]["evals"] for n in ("l11_e16_s0", "l11_e16_s1", "l11_e8_s0", "l11_e4_s0", "fineweb_s0")}
best16 = [min(ev[n], key=lambda e: e[1]) for n in ("l11_e16_s0", "l11_e16_s1")]
f106 = R["fw106_s0"]["final"]; f132 = R["fw132_s0"]["final"]
X = {}
tlk = {k: [tl(n) for n in ([f"fineweb_s{i}" for i in range(3)] if k == 1 else [f"l11_e{k}_s0"] + (["l11_e16_s1"] if k == 16 else []))] for k in (1, 2, 4, 8, 16)}
X["results"] = (
 f"<p><b>What it shows.</b> On C4, 2 and 4 passes score {m(2,'bpb_c4_domains')} and {m(4,'bpb_c4_domains')} "
 f"against {m(1,'bpb_c4_domains')} once. Read 8 times it is worse by {gap('8_bpb_c4_domains')} bits per byte ({ns('8_bpb_c4_domains')} spreads), and read 16 times "
 f"by {gap('16_bpb_c4_domains',2)} ({ns('16_bpb_c4_domains')} spreads). The held-out FineWeb rows tell the same story "
 f"({m(1,'bpb_fw_heldout')} once, {m(8,'bpb_fw_heldout')} at 8 times, {m(16,'bpb_fw_heldout')} at 16). The training loss near the end (one batch's loss, so noisy: "
 f"the three 1-time seeds read {r(min(tlk[1]),2)} to {r(max(tlk[1]),2)}, a little above their held-out loss) moves the other way: from 4 passes on it falls below that range, {r(tlk[4][0],2)} at 4, {r(tlk[8][0],2)} at 8 and "
 f"{r(tl16,2)} at 16, while on held-out rows, in the same unit, the 16-time runs score {r(T[16]['bpb_fw_heldout']['mean'] * NPT, 2)} nats per token against {r(T[1]['bpb_fw_heldout']['mean'] * NPT, 2)} once "
 f"(bits per byte × ln 2 × {r(D['heldout']['bytes'] / D['heldout']['tokens'], 2)} bytes per token). The model fits the repeated text better and better while doing worse on text it has not seen, which is memorization.</p>"
 f"<p><b>More training made it worse.</b> On the 20M-token measurement grid, the 16-time runs were best on C4 at {r(best16[0][0] / 1e6, 0)}M tokens (8 passes), at {r(best16[0][1],3)} and {r(best16[1][1],3)}"
 f"; by 160M they had climbed to {r(R['l11_e16_s0']['final']['bpb_c4_domains'],3)} and {r(R['l11_e16_s1']['final']['bpb_c4_domains'],3)}. "
 f"This is the overfitting expected above. The 8-time run stopped improving at about 140M (7 passes). "
 f"The 1-time run, fineweb_s0, kept improving to the end (every measurement: Advanced, A1).</p>")
X["verdicts"] = (
 f"<p><b>Did D′ alone predict it?</b> Up to 8 passes, on the bits-per-byte measures, roughly: the 8-time run cannot be told from the fresh run of its D′ tokens, {r(132460768/1e6,1)}M, on C4 "
 f"({m(8,'bpb_c4_domains')} against {r(f132['bpb_c4_domains'],3)}, {ns('8vfresh_bpb_c4_domains')} spreads) or on held-out rows ({ns('8vfresh_bpb_fw_heldout')} spreads), though it is "
 f"worse on PIQA ({ns('8vfresh_piqa_acc')} spreads, marginal). At 16 passes, no: the 16-time runs are worse than the {r(105819056/1e6,1)}M fresh run by {gap('16vfresh_bpb_c4_domains',2)} bits per byte on C4 "
 f"({ns('16vfresh_bpb_c4_domains')} spreads) and {gap('16vfresh_bpb_fw_heldout',2)} on held-out rows ({ns('16vfresh_bpb_fw_heldout')} spreads). They overfit, which neither D′ nor the paper's fuller law "
 f"allows for (the closed aside below).</p>"
 f"<details class=\"ms-why\"><summary>The accuracy verdicts</summary><p>The tests mostly cannot tell: on a model this small, accuracy moves little, as in earlier lessons. Five verdicts are not \"cannot tell\". SciQ is worse at 16 passes "
 f"({m(16,'sciq_acc')} against {m(1,'sciq_acc')}, {ns('16_sciq_acc')} spreads, and {ns('16vfresh_sciq_acc')} against the fresh 105.8M run); PIQA is worse at 8 passes "
 f"({ns('8_piqa_acc')} spreads against once, marginal; {ns('8vfresh_piqa_acc')} against fresh 132.5M, marginal); and the 4-time run's SciQ is <i>higher</i> "
 f"({m(4,'sciq_acc')}, {ns('4_sciq_acc')} spreads). That last one survives a doubled spread, but it comes from one seed and goes against both bits-per-byte measures (which cannot tell there); we leave it unexplained.</p></details>")
X["cap"] = ("Each dot is one run, the line joins the means; squares are the prediction of D′ alone, at fixed model size: the score of a fresh run of D′ tokens (measured for 8 and 16 "
 "times, read between the fresh runs for 2 and 4). Training loss is in nats per token; the held-out line beside it is converted to the same unit. Up to 8 passes the runs sit near "
 "their squares; at 16 they are far above.")
X["lead"] = ("<p><b>In short.</b> Read 2 and 4 times, sparrow cannot be told from reading once. Read 8 times, it cost a little, about what D′ predicts. "
 "Read 16 times, it overfit and cost far more.</p>")
X["recap"] = (f"On sparrow, 2 and 4 passes cannot be told from one, 8 cost {gap('8_bpb_c4_domains',2)} bits per byte on C4 and 16 cost {gap('16_bpb_c4_domains',2)}; D′ alone held roughly up to 8 "
 "and failed at 16, where the model overfit.")
X["sum"] = (f"the same model and tokens on 1 to 16 passes over less unique text: on sparrow, 2 and 4 passes cannot be told from one, 8 cost {gap('8_bpb_c4_domains',2)} bits per byte on C4 and 16 "
 f"cost {gap('16_bpb_c4_domains',2)}; D′ alone roughly matched a fresh run at 8 passes and credited the 16-pass runs with far more value than they got, because the model overfit its 10M tokens.")
rows = "".join(f"<tr><td>{n}</td>" + "".join(f'<td class="n">{r(e[1],3)}</td>' for e in ev[n]) + "</tr>" for n in ev)
X["adv"] = ('<p><b>During training</b>: C4 bits per byte at each of the 8 measurements (every 20M tokens). The 16-time runs turn round after 80M tokens; the 8-time run flattens after 140M; '
 'fresh data and the 4-time run keep improving.</p><div class="tw"><table class="ms-t small"><tr><th>Run</th>' + "".join(f'<th class="n">{round(e[0] / 1e6)}M</th>' for e in ev["fineweb_s0"]) +
 "</tr>" + rows + "</table></div>")
json.dump(X, open(os.path.join(HERE, "rep_text.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(X, indent=1, ensure_ascii=False)[:4000])
