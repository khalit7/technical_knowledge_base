"""Lesson 11 (Making chips): every calculated number on the page.

Writes out/l11_numbers.json and parts/22_js_l11_data.js (window.L11). CPU only, standard library.
Run: python3 -B chip_numbers.py   (build.sh runs it)

What it computes, and from what (sources in inputs/sources.md):
- transistor density of each published die (transistors / die area), from NVIDIA's whitepapers and blogs;
- gross dies per 300 mm wafer by placing square dies on a grid (CSET's assumptions: 100 um scribe lines,
  3 mm edge exclusion), best of a few grid offsets, and the textbook formula beside it;
- yield models (a model, not a measurement): Poisson Y = exp(-A D0) and Murphy Y = ((1 - exp(-A D0)) / (A D0))^2,
  with D0 = 0.10 defects per cm^2 (TSMC N5, August 2020 symposium, as reported);
- cost per good die with CSET's modelled 2020 price of a 5 nm wafer, $16,988 (a model of a price, not TSMC's list);
- harvesting: a die whose defects fall only in its SMs can still be sold with those SMs off (share of area illustrative);
- one big die against four small dies (known-good-die testing), silicon only;
- one seeded set of defect positions for the page's wafer figure.
"""
import json, math, random, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))

def r(x, nd=1):
    q = Decimal(1).scaleb(-nd)
    return float(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP))

WAFER_D = 300.0      # mm
EDGE = 3.0           # mm edge exclusion (CSET note 193)
SCRIBE = 0.1         # mm scribe line (CSET note 193)
D0 = 0.10            # defects per cm^2 (TSMC N5, Aug 2020, reported)
WAFER_USD = 16988    # CSET 2020 model, 5 nm foundry sale price per 300 mm wafer
RETICLE = (26.0, 33.0)  # mm, ASML NXE maximum exposure field

def dies_grid(area_mm2, w=None, h=None, n_off=40):
    """Gross dies of a w x h mm die (square of the given area if w, h not given) on a 300 mm wafer: best of n_off x n_off
    grid offsets (40 x 40 = 1,600 positions; the counts stop changing well before that). Each column counted in closed form."""
    if w is None:
        w = h = math.sqrt(area_mm2)
    R = WAFER_D / 2 - EDGE
    px, py = w + SCRIBE, h + SCRIBE
    best, best_off = 0, (0, 0)
    i0 = -int(R / px) - 2
    for fx in range(n_off):
        for fy in range(n_off):
            ox, oy = fx / n_off * px, fy / n_off * py
            n = 0
            for i in range(i0, -i0 + 1):
                x0 = ox + i * px
                xm = max(abs(x0), abs(x0 + w))
                if xm > R:
                    continue
                Y = math.sqrt(R * R - xm * xm)
                lo = math.ceil((-Y - oy) / py - 1e-12)
                hi = math.floor((Y - h - oy) / py + 1e-12)
                if hi >= lo:
                    n += hi - lo + 1
            if n > best:
                best, best_off = n, (ox, oy)
    return best, best_off

def dies_formula(area_mm2):
    """Textbook gross dies per wafer: pi r^2 / A - pi d / sqrt(2 A), with the usable diameter d."""
    d = WAFER_D - 2 * EDGE
    return math.pi * (d / 2) ** 2 / area_mm2 - math.pi * d / math.sqrt(2 * area_mm2)

def poisson(area_mm2, d0=D0):
    return math.exp(-area_mm2 / 100 * d0)

def murphy(area_mm2, d0=D0):
    x = area_mm2 / 100 * d0
    return ((1 - math.exp(-x)) / x) ** 2 if x > 0 else 1.0

# published dies (sources in inputs/sources.md)
CHIPS = [
    {"k": "p100", "name": "GP100 (Tesla P100)", "year": 2016, "proc": "TSMC 16 nm FinFET+", "mm2": 610, "btr": 15.3, "src": "Pascal whitepaper"},
    {"k": "v100", "name": "GV100 (Tesla V100)", "year": 2017, "proc": "TSMC 12 nm FFN", "mm2": 815, "btr": 21.1, "src": "Volta whitepaper"},
    {"k": "a100", "name": "GA100 (A100)", "year": 2020, "proc": "TSMC 7 nm N7", "mm2": 826, "btr": 54.2, "src": "Ampere whitepaper"},
    {"k": "h100", "name": "GH100 (H100)", "year": 2022, "proc": "TSMC 4N", "mm2": 814, "btr": 80.0, "src": "Hopper in depth"},
    {"k": "gb202", "name": "GB202 (RTX 5090, the bench)", "year": 2025, "proc": "TSMC 4N", "mm2": 750, "btr": 92.2, "src": "RTX Blackwell whitepaper"},
]
for c in CHIPS:
    c["mtr_mm2"] = r(c["btr"] * 1000 / c["mm2"], 1)

out = {"inputs": {"wafer_d_mm": WAFER_D, "edge_mm": EDGE, "scribe_mm": SCRIBE, "d0_per_cm2": D0,
                  "wafer_usd": WAFER_USD, "reticle_mm": RETICLE, "reticle_mm2": RETICLE[0] * RETICLE[1]},
       "chips": CHIPS}
out["wafer_area_mm2"] = r(math.pi * (WAFER_D / 2) ** 2, 0)
out["usable_area_mm2"] = r(math.pi * (WAFER_D / 2 - EDGE) ** 2, 0)
out["defects_per_wafer"] = r(out["wafer_area_mm2"] / 100 * D0, 1)

def row(area):
    g, off = dies_grid(area)
    p, m = poisson(area), murphy(area)
    return {"mm2": area, "gross": g, "formula": r(dies_formula(area), 1), "poisson": r(p, 3), "murphy": r(m, 3),
            "good_murphy": r(g * m, 1), "usd_per_good": r(WAFER_USD / (g * m), 0), "usd_per_good_mm2": r(WAFER_USD / (g * m) / area, 2)}

AREAS = [50, 100, 200, 300, 400, 500, 600, 610, 700, 750, 800, 858]
out["by_area"] = [row(a) for a in AREAS]
bya = {x["mm2"]: x for x in out["by_area"]}
out["gb202"] = bya[750]
out["small100"] = bya[100]
out["reticle_row"] = bya[858]
# the reticle-sized die as the real 26 x 33 rectangle
g_ret, _ = dies_grid(None, 26.0, 33.0)
out["reticle_rect_gross"] = g_ret
out["reticle_rect"] = {"gross": g_ret, "murphy": r(murphy(858), 3), "good": r(g_ret * murphy(858), 1), "usd_per_good": r(WAFER_USD / (g_ret * murphy(858)), 0)}
# CSET's check: P100-sized 610 mm^2 dies, 85% yield -> 71.4 good per wafer in their model
out["cset_check"] = {"gross_610": bya[610]["gross"], "good_at_85pct": r(bya[610]["gross"] * 0.85, 1), "cset_good": 71.4}

# cost ratio: 750 mm^2 against 100 mm^2 per mm^2 of good silicon
out["cost_ratio_750_100_per_mm2"] = r((WAFER_USD / (bya[750]["gross"] * murphy(750)) / 750) / (WAFER_USD / (bya[100]["gross"] * murphy(100)) / 100), 2)
out["area_ratio_750_100"] = 7.5
out["cost_ratio_750_100_per_die"] = r((WAFER_USD / (bya[750]["gross"] * murphy(750))) / (WAFER_USD / (bya[100]["gross"] * murphy(100))), 1)

# harvesting (a model; the share of the die in SMs is illustrative, NVIDIA does not publish it)
harv = []
for s in (0.5, 0.6, 0.7):
    a = 750
    y_all = murphy(a)
    y_rest = murphy(a * (1 - s))  # Murphy, as the $477: no killing defect outside the SM area (ignores the spare budget)
    harv.append({"sm_share": s, "murphy_whole": r(y_all, 3), "sellable": r(y_rest, 3)})
out["harvest"] = harv
# check of the 22-SM budget: expected defects in the SM area of a 750 mm^2 die at D0
out["harvest_expected_sm_defects"] = {str(s): r(750 * s / 100 * D0, 2) for s in (0.5, 0.6, 0.7)}





# one big die against four small ones: silicon cost per good GPU (Murphy), known-good dies tested before packaging
big, small = row(800), row(200)
out["chiplet"] = {"big": big, "small": small,
                  "usd_big": big["usd_per_good"], "usd_four_small": r(4 * small["usd_per_good"], 0),
                  "saving": r(1 - 4 * small["usd_per_good"] / big["usd_per_good"], 3)}

# HBM stack arithmetic (published standards)
out["hbm"] = {
    "hbm3e_12hi_gb": 12 * 24 / 8,          # 12 dies of 24 Gbit = 36 GB
    "hbm4_16hi_32gb_gb": 16 * 32 / 8,      # 64 GB (JEDEC maximum)
    "hbm4_stack_gbs": 2048 * 8 / 8,        # 2,048 bits at 8 Gb/s = 2,048 GB/s
    "hbm3e_stack_gbs": r(1024 * 9.6 / 8, 1),  # 1,228.8
    "rubin_stacks_if_36gb": 288 / 36,      # 8
    "rubin_pin_gbps_if_8": r(19.2e3 * 8 / (8 * 2048), 1),  # 9.4 (9.375)
    "b200_192_over_8": 192 / 8,            # 24 GB per stack: 8-high of 24 Gbit
    "p100_tsv_per_die": 5000,
}

# defect positions for the wafer figure: one draw of the expected count, uniform over the wafer
rng = random.Random(11)
n_def = round(out["defects_per_wafer"])
pts = []
while len(pts) < n_def:
    x, y = rng.uniform(-150, 150), rng.uniform(-150, 150)
    if x * x + y * y <= 150 * 150:
        pts.append([r(x, 1), r(y, 1)])
out["defects"] = pts

# the wafer figure's draw: dies hit at each preset size (the page's JS repeats this and check/check_numbers.py compares)
def hits(area_mm2, w=None, h=None):
    if w is None:
        w = h = math.sqrt(area_mm2)
    g, (ox, oy) = dies_grid(area_mm2, w, h)
    R = WAFER_D / 2 - EDGE
    px, py = w + SCRIBE, h + SCRIBE
    n = hit = 0
    i0 = -int(R / px) - 2
    j0 = -int(R / py) - 2
    for i in range(i0, -i0 + 1):
        x0 = ox + i * px; x1 = x0 + w
        for j in range(j0, -j0 + 1):
            y0 = oy + j * py; y1 = y0 + h
            if max(abs(x0), abs(x1)) ** 2 + max(abs(y0), abs(y1)) ** 2 <= R * R:
                n += 1
                if any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in pts):
                    hit += 1
    return {"gross": n, "hit": hit, "clean": n - hit}
out["draw"] = {"750": hits(750), "100": hits(100), "858": hits(None, 26.0, 33.0)}

# review round 1: the per-mm2 cost ratio split into rim and defects; cost per sellable die after harvesting
use750 = bya[750]["gross"] * 750 / out["usable_area_mm2"]; use100 = bya[100]["gross"] * 100 / out["usable_area_mm2"]
out["ratio_split"] = {"rim": r(use100 / use750, 2), "defects": r(murphy(100) / murphy(750), 2)}
out["usd_per_sellable_harvest"] = [r(WAFER_USD / (bya[750]["gross"] * h["sellable"]), 0) for h in out["harvest"]]

# generation table densities and growth
d = {c["k"]: c for c in CHIPS}
out["density_growth_v100_gb202"] = r(d["gb202"]["mtr_mm2"] / d["v100"]["mtr_mm2"], 1)
out["transistor_growth_v100_gb202"] = r(92.2 / 21.1, 1)
out["clock"] = {"v100_boost_mhz": 1530, "gb202_boost_mhz": 2407, "ratio": r(2407 / 1530, 2)}
# Section 1: power limit per mm^2 (V100 SXM2 300 W on 815 mm^2, datasheet; bench 600 W on 750 mm^2, lesson 7)
# against what the density growth costs at a fixed clock and voltage (1.41 per doubling of density)
_dens = (92.2e9 / 750) / (21.1e9 / 815)
out["power_limit"] = {"v100_w": 300, "bench_w": 600,
    "w_per_mm2_ratio": r((600 / 750) / (300 / 815), 2),          # 2.17
    "fixed_clock_cost": r(math.sqrt(2) ** math.log2(_dens), 2),  # 2.18
    "v100_w_per_mm2": r(300 / 815, 2), "bench_w_per_mm2": r(600 / 750, 2),  # 0.37, 0.80
    "density_ratio": r(_dens, 2), "doublings": r(math.log2(_dens), 2)}      # 4.75, 2.25
out["cset_n5_density"] = 171.3
out["gb202_vs_cset_n5"] = r(d["gb202"]["mtr_mm2"] / 171.3, 2)
out["b200_transistors_per_die_b"] = 104
out["rubin_transistors_per_die_b"] = 168

os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
with open(os.path.join(HERE, "out", "l11_numbers.json"), "w") as f:
    json.dump(out, f, indent=1)
with open(os.path.join(HERE, "parts", "22_js_l11_data.js"), "w") as f:
    f.write("// written by src/chip_numbers.py; do not edit by hand\nwindow.L11=" + json.dumps(out, separators=(",", ":")) + ";\n")
if __name__ == "__main__":
    for k in ("gb202", "small100", "reticle_row", "cset_check", "cost_ratio_750_100_per_mm2", "cost_ratio_750_100_per_die", "harvest", "chiplet", "hbm", "density_growth_v100_gb202", "gb202_vs_cset_n5", "reticle_rect_gross", "defects_per_wafer"):
        print(k, json.dumps(out[k]))
    for c in CHIPS:
        print(c["name"], c["mtr_mm2"])
    for x in out["by_area"]:
        print(x)
