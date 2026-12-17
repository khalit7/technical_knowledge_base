"""Writes Advanced A4's results table (between <!--runs--> and <!--/runs--> in parts/36_tab_adv_b.html) from out/eval_*.json
and out/plain_story.json, with one rounding rule for the whole page: half up on the stored value (0.9175 -> 0.918, 6.475 -> 6.48).
The Reading tab quotes the same values; build.sh runs this before assembling the page."""
import json, re
from decimal import Decimal, ROUND_HALF_UP


def r(x, n):
    return str(Decimal(str(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


ROWS = [("robin-sft", "robin-sft (start)"), ("robin-dpo", "DPO β 0.1 (robin-dpo)"), ("seed1", "same, shuffle 1"),
        ("seed2", "same, shuffle 2"), ("beta0.01", "DPO β 0.01"), ("beta0.03", "DPO β 0.03"), ("beta0.3", "DPO β 0.3"),
        ("beta1", "DPO β 1"), ("noref", "DPO without reference"), ("ep4", "DPO, 4 passes"), ("ipo", "IPO τ 0.1"),
        ("simpo", "SimPO β 2, γ 1"), ("online3", "online DPO, 3 rounds"), ("online6", "online DPO, 6 rounds")]
ps = json.load(open("out/plain_story.json"))["models"]
out = ['<tr><th>Run</th><th class="n">All three</th><th class="n">Word use</th><th class="n">Win rate vs robin-sft</th>'
       '<th class="n">KL (nats per answer)</th><th class="n">Repeats per answer</th><th class="n">Answer tokens</th>'
       '<th class="n">Ended</th><th class="n">Plain-story loss</th></tr>']
for key, label in ROWS:
    e = json.load(open(f"out/eval_{key}.json"))
    win = "(50%)" if key == "robin-sft" else r(100 * e["vs_sft"]["win_rate"], 1) + "%"
    kl = "0.00" if key == "robin-sft" else r(e["kl_t1"]["per_answer"], 2)
    cells = [r(e["all_three"], 3), r(e["word_use"], 3), win, kl, r(e["repeats"], 2), r(e["answer_tokens"], 1),
             r(100 * e["ended"], 1) + "%", r(ps[key]["plain_story_loss"], 3)]
    out.append(f"<tr><td>{label}</td>" + "".join(f'<td class="n">{c}</td>' for c in cells) + "</tr>")
p = "parts/36_tab_adv_b.html"
s = open(p).read()
s2 = re.sub(r"<!--runs-->.*?<!--/runs-->", lambda m: "<!--runs-->\n" + "\n".join(out) + "\n<!--/runs-->", s, flags=re.S)
assert "<!--runs-->" in s2
if s2 != s:
    open(p, "w").write(s2)
