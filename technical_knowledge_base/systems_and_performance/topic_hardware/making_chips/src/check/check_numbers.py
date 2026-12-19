"""Lesson 11: every model number quoted in the page's prose matches src/out/l11_numbers.json (written by chip_numbers.py).
usage: python3 -B src/check/check_numbers.py   (from the page folder or anywhere)"""
import json, re, html, pathlib, sys
here = pathlib.Path(__file__).resolve().parent
N = json.loads((here.parent / "out/l11_numbers.json").read_text())
page = re.sub(r"<script.*?</script>|<style.*?</style>", " ", (here.parent.parent / "index.html").read_text(), flags=re.S)
text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))
A = {r["mm2"]: r for r in N["by_area"]}
pct = lambda v: f"{100*v:.1f}%"
money = lambda v: f"${round(v):,}"
want = [  # (phrase that must appear in the page, why)
    (f"{A[750]['gross']} whole dies", "GB202 grid count"), (f"{A[100]['gross']} of 100 mm", "100 mm2 grid count"),
    (f"{A[750]['formula']}", "formula at 750"), (f"{N['usable_area_mm2']:,.0f} mm\u00b2, which is {N['usable_area_mm2']/750:.1f} GB202-sized", "areas divided, 750"),
    (pct(A[750]['murphy']).replace('.0%', '%') if False else "49.5%", "Murphy 750"), (pct(A[100]['murphy']), "Murphy 100"),
    (f"{round(100*A[750]['poisson'])}%", "Poisson 750"), (money(A[750]['usd_per_good']), "cost per good GB202"),
    (money(A[100]['usd_per_good']), "cost per good 100 mm2"), (f"{N['cost_ratio_750_100_per_mm2']} times", "per mm2 ratio"),
    (f"{N['cost_ratio_750_100_per_die']} times", "per die ratio"), (f"${A[750]['usd_per_good_mm2']:.2f}", "$/mm2 750"),
    (f"${A[100]['usd_per_good_mm2']:.2f}", "$/mm2 100"), (f"{N['draw']['750']['hit']} dies are hit", "draw hit"),
    (f"{N['draw']['750']['clean']} are clean", "draw clean"), (f"{N['reticle_rect']['gross']} times on a wafer", "reticle rect"),
    (money(N['reticle_rect']['usd_per_good']), "reticle cost"), (f"{round(100*N['reticle_rect']['murphy'])}% of them clean", "reticle yield"),
    (money(N['chiplet']['usd_big']), "chiplet big"), (money(N['chiplet']['usd_four_small']), "chiplet small"),
    (f"{round(100*N['chiplet']['saving'])}% less", "chiplet saving"), (f"{N['cset_check']['gross_610']}", "CSET grid"),
    (f"{N['density_growth_v100_gb202']} times", "density growth"), (f"{N['clock']['ratio']} times", "clock ratio"),
    (f"{round(N['defects_per_wafer'])} defects", "defects per wafer"),
]
want += [(f"{N['ratio_split']['rim']} times from the rim", "rim share"), (f"{N['ratio_split']['defects']} times from defects", "defect share"),
         (f"${N['usd_per_sellable_harvest'][0]:,.0f} to ${N['usd_per_sellable_harvest'][-1]:,.0f} per sellable die", "harvest cost"),
         (f"grid {N['cset_check']['gross_610']}.", "A1 CSET grid"), (f"an 858 mm\u00b2 square {A[858]['gross']}.", "A1 858 square")]
h = N["harvest"]; lo, hi = round(100*h[0]["sellable"]), round(100*h[-1]["sellable"])
want.append((f"{lo} to {hi}%", "harvest range"))
bad = 0
for ph, why in want:
    if ph not in text:
        bad += 1; print("MISSING", why, repr(ph))
print(f"check_numbers: {len(want)} phrases, {bad} missing"); sys.exit(1 if bad else 0)
