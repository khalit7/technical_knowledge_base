"""check_l9.py: the Reading tab's hand-written numbers against the recorded outputs (toy.json, guest_cache.json), and no @@ left.
python3 check_l9.py  (after bash ../build.sh)"""
import json, os, re, html
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")
s = open(os.path.join(H, "../../index.html")).read()
r = s[s.index('id="t-read"'):s.index('id="t-adv"')]
t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<script.*?</script>|<style.*?</style>", " ", r, flags=re.S))))
toy, g = json.load(open(os.path.join(O, "toy.json"))), json.load(open(os.path.join(O, "guest_cache.json")))
f = lambda v, d=3: (f"{v:.{d}f}").rstrip("0").rstrip(".")
vec = lambda v: "(" + ", ".join(f(x) for x in v) + ")"
mat = lambda m: "[" + "; ".join(" ".join(f(x) for x in row) for row in m) + "]"
want = [f"{g['cache_bytes_per_token']:,} bytes per token", f"{g['cache_bytes_ctx']:,} bytes", f"{g['cache_mib_ctx']:.0f} MiB", f"{g['state_mib']:.2f} MiB",
        f"about {int(g['equal_at_tokens'] + 0.5)} tokens", f"{g['layers']} layers", f"{g['ctx']:,} tokens",
        ", ".join(f"{x:.3f}" for x in toy["soft_w"]), vec([round(x, 3) for x in toy["soft_out"]]).replace("0.18)", "0.18)"),
        vec(toy["lin_out"]), vec(toy["dec_read"]["out"]), vec(toy["long_fixed"]["out"]), vec(toy["long_gate"]["out"]),
        f"{100 * toy['long_fixed']['share_bone']:.1f}%", f"{round(100 * toy['long_gate']['share_bone'])}%",
        mat(toy["lin_running"][2]["S"]), vec(toy["lin_running"][2]["z"]), mat(toy["dec_running"][2]["S"]), vec(toy["dec_running"][2]["z"]),
        mat(toy["lin_running"][0]["S"]), mat(toy["lin_running"][1]["S"]), mat(toy["dec_running"][1]["S"]),
        vec(toy["rnn_states"][1]), vec(toy["rnn_states"][2]), vec(toy["rnn_same"]["bone_the_the"])]
bad = [w for w in want if w not in t]
left = re.findall(r"@@\w+@@", r)
print("checked", len(want), "numbers; missing:", bad, "; unfilled:", left)
raise SystemExit(1 if bad or left else 0)
