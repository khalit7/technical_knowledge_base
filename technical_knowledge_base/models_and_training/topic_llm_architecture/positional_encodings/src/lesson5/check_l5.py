"""check_l5.py: the toy numbers written by hand in the Reading tab (parts/20_read_*.html) against out/toy.json, and the built page's
data global against the file make_l5_data.py writes. Run after build.sh."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); t = json.load(open(os.path.join(H, "out/toy.json")))
page = open(os.path.join(H, "../../index.html")).read(); read = page[page.index('id="t-read"'):page.index('id="t-adv"')]
f3 = lambda x: f"{x:.3f}"; bad = []
want = {"no mask, the": f3(t["dbt_nomask"]["back"][2]), "no mask, bone": f3(t["dbt_nomask"]["back"][1]), "no mask, dog": f3(t["dbt_nomask"]["back"][0]),
        "mask, dog in bone dog the": "<b>1.0</b>" if t["bdt_mask"]["back"][1] == 1.0 else "x",
        "learned dbt": f3(t["learned_dbt"]["back"]), "learned bdt": f3(t["learned_bdt"]["back"]),
        "learned dbt weights": "0.002, 0.879 and 0.119", "learned bdt weights": "0.982, 0.000 and 0.018",
        "sin pos1": "(0.841, 0.540)", "sin pos2": "(0.909, −0.416)", "sin pos7": "(0.657, 0.754)",
        "rope 3,2": f3(t["rope"]["3_2"]["score"]), "rope 3,1": f3(t["rope"]["3_1"]["score"]),
        "rope q": "(0.071, 0.997)", "rope k": "(1.081, 1.683)", "rope 10,9 k": "(−0.422, −1.955)", "rope 10,9 q": "(0.284, −0.959)",
        "alibi dbt": f3(t["alibi_dbt"]["back"]), "alibi bdt": f3(t["alibi_bdt"]["back"]), "alibi w": "0.0001, 0.731 and 0.269",
        "alibi w2": "0.500, 0.0005 and 0.500", "wren pairs": f"needs {t['wren_rope']['wavelength_slow']:,} positions", "wren turns": f"pairs 0 to {t['wren_rope']['turn_256'] - 1} fast"}
for k, v in want.items():
    if v not in read: bad.append(f"{k}: {v!r} not in the Reading tab")
assert abs(t["rope"]["3_2"]["score"] - t["rope"]["10_9"]["score"]) < 1e-9 and abs(t["rope"]["3_2"]["score"] - t["rope"]["103_102"]["score"]) < 1e-9
d = open(os.path.join(H, "../parts/26_js_l5_data.js")).read().split("window.L5D=", 1)[1].rstrip().rstrip(";")
m = re.search(r"window\.L5D=(\{.*?\});\n", page, re.S)
if not m or json.loads(m.group(1)) != json.loads(d): bad.append("L5D on the page differs from parts/26_js_l5_data.js")
print("check_l5:", "OK" if not bad else "PROBLEMS\n" + "\n".join(bad))
