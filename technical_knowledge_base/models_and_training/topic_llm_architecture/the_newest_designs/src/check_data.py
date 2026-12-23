"""check_data.py: the built page carries the recorded numbers. (1) the data global equals what make_l13_data.py writes from lesson13/out;
(2) every toy number the Reading tab quotes is the one toy.py computed; (3) the wren numbers in the text came from prose.json (no @@ left).
Run from this folder after bash build.sh: python3 check_data.py"""
import json, re, os, html
H = os.path.dirname(os.path.abspath(__file__))
page = open(os.path.join(H, "../index.html")).read()
data = open(os.path.join(H, "parts/22_js_nd_data.js")).read()
assert data.split("window.NDD=", 1)[1] in page, "data part not embedded as written"
read = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", page[page.index('id="t-read"'):page.index('id="t-adv"')], flags=re.S)))
read = read.replace("\u2212", "-")
T = json.load(open(os.path.join(H, "lesson13/out/toy.json")))
v = lambda a: "(" + ", ".join(("%g" % x) for x in a) + ")"
want = [v(T["sparse"]["full_avg"]), v(T["sparse"]["kept_avg"]), "%.3f" % T["sparse"]["kept_weights"][0], "%.3f" % T["sparse"]["kept_weights"][1],
        "0.090", "0.665", "0.245", v(T["delta"]["sum_read"]), v(T["delta"]["delta_read"]), v(T["delta"]["delta_correction"]), v(T["delta"]["beta_half_read"]),
        v(T["delta"]["gated_read"]), "%.1f" % T["hc"]["gain12_free"], "%.3f" % T["hc"]["uneven_after12"][0][0], "%.3f" % T["hc"]["uneven_after12"][1][0],
        v(T["pass1"]["stream"]["the"]), v(T["pass2"]["stream"]["the"]), v(T["pass2"]["the_attn_add"]), v(T["pass2"]["the_ffn_add"]),
        "%.3f" % T["pass1"]["the_probs"]["bone"], v(T["pass1"]["stream"]["bone"]), "%.1f" % T["pass2"]["the_scores"][1], "%.1f" % T["pass2"]["the_scores"][2]]
miss = [w for w in want if w not in read]
assert not miss, "toy numbers missing from the Reading tab: %s" % miss
assert "@@" not in page
print("check_data: data global embedded; %d toy numbers found; no unfilled numbers" % len(want))
