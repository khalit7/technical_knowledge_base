"""make_data.py: writes parts/40_js_l12_data.js (window.L12) from out/ea.json, out/gate.json, out/online.json.
The page's figures read only this; every number they draw is also in the text, a caption or a table.
  python3 make_data.py
"""
import json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
ea = json.load(open(os.path.join(OUT, "ea.json")))
gate = json.load(open(os.path.join(OUT, "gate.json")))
onl = json.load(open(os.path.join(OUT, "online.json"))) if os.path.exists(os.path.join(OUT, "online.json")) else {}

# saturation band: modes met after k traces, over the same 1,000 random orders ea.py used
asg = ea["assign"]
n = len(asg)
curves = []
for i in range(1000):
    order = list(range(n))
    random.Random(2026 + i).shuffle(order)
    got, c = set(), []
    for ix in order:
        got |= set(asg[ix])
        c.append(len(got))
    curves.append(c)
band = []
for k in range(n):
    col = sorted(c[k] for c in curves)
    band.append([col[99], col[499], col[899]])
got, this = set(), []
for a in asg:
    got |= set(a)
    this.append(len(got))

modes = [{"name": v["name"], "count": v["count"], "by": v["by_phrasing"], "first": v["first_at"]}
         for k, v in sorted(ea["modes"].items(), key=lambda kv: -kv[1]["count"])]
data = {"ea": {"modes": modes, "this": this, "band": band, "n": n, "per_phrasing": ea["per_phrasing"],
               "saturation": ea["saturation"]},
        "gate": gate, "online": onl}
js = ("// written by src/lesson12/make_data.py from src/lesson12/out/*.json; do not edit by hand\n"
      "window.L12=" + json.dumps(data, separators=(",", ":")) + ";\n")
open(os.path.join(HERE, "..", "parts", "40_js_l12_data.js"), "w").write(js)
print("bytes", len(js))

# The two tables a reader without script must still see: their rows are written into the HTML parts (the script
# rewrites the same rows). Section 1's failure-mode counts (pr-ea-tab) and section 3's release log (pr-log).
import html, re
NAME = {"robin-sft": "robin-sft", "robin-dpo": "robin-dpo", "l10-seed1": "robin-dpo, retrained (seed 1)",
        "l10-noref": "dpo-noref", "robin-grpo": "robin-grpo", "l11/seed1": "robin-grpo, retrained (seed 1)",
        "l12/beta0-s400": "no-brake"}


def pt(v):
    from decimal import Decimal, ROUND_HALF_UP   # half away from zero, as the page's script shows it
    s = str(Decimal(repr(abs(v) * 100)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
    return ("+" if v > 0 else "\u2212" if v < 0 else "") + s.replace("-", "")


def td(label, body, num=False):
    cls = ' class="n"' if num else ""
    return f'<td{cls} data-l="{label}">{body}</td>'


MARK = {"pass": "\u2713", "inconclusive": "?", "fail": "\u2717"}


def vs(x):
    return f'<span class="v-{x["verdict"]}">{pt(x["diff"])} {MARK[x["verdict"]]}</span>'


def ends(e):
    return " / ".join(f'<span class="v-{e["assert"][ph]["verdict"]}">{e["assert"][ph]["ended"] * 100:.1f} {MARK[e["assert"][ph]["verdict"]]}</span>'
                      for ph in ("as_trained", "reordered"))


ea_rows = "".join(f'<tr><td>{html.escape(m["name"])}</td><td class="n">{m["count"]}</td><td class="n">{m["by"]["capitalised"]}</td></tr>'
                  for m in modes)
log_rows = ""
for e in gate["log"]:
    log_rows += ("<tr>" + td("Week: candidate", f'{e["week"]}: {NAME[e["cand"]]}')
                 + td("As trained", vs(e["rule"]["as_trained"]), 1) + td("Reordered", vs(e["rule"]["reordered"]), 1)
                 + (td("Judge: reads well", vs(e["judge"]), 1) if "judge" in e else "")
                 + td("Ends by itself", ends(e), 1)
                 + td("Tokens", f'<span class="v-{e["budget"]["verdict"]}">{e["budget"]["ratio"]:.2f} {MARK[e["budget"]["verdict"]]}</span>', 1)
                 + td("Gate", f'<span class="v-{e["decision"]}">{e["decision"]}</span>')
                 + td("Aggregate (contrast)", vs(e["aggregate"]), 1) + "</tr>")
for part, tid, rows in (("20_read_b.html", "pr-ea-tab", ea_rows), ("20_read_d.html", "pr-log", log_rows)):
    p = os.path.join(HERE, "..", "parts", part)
    s = open(p).read()
    s2 = re.sub(f'(<tbody id="{tid}">).*?(</tbody>)', lambda m: m.group(1) + rows + m.group(2), s, count=1, flags=re.S)
    assert f'<tbody id="{tid}">' in s
    open(p, "w").write(s2)
print("static rows written")
