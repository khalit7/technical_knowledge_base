"""make_data.py: writes parts/24_js_qz_0data.js (window.QZD, the Reading tab's figure data) and parts/30_tab_adv_y.html
(Advanced A9, every run in full) from out/*.json (written by measure.py and examples.py). Stdlib only; build.sh runs it.
Numbers are rounded here to the precision the page prints."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def load(n):
    p = os.path.join(OUT, n + ".json")
    return json.load(open(p)) if os.path.exists(p) else None


def r(x, k=4):
    return None if x is None else round(x, k)


def r_(x):
    return round(x, 1)


def bpw(bits, gran, g, sym=True, n_in=512):
    per = {"tensor": None, "channel": n_in, "group": g}[gran]
    extra = (16 if sym else 32)
    return bits if per is None else bits + extra / per


W = load("weights"); N = load("noise"); E = load("examples"); B = load("bench")
A = load("acts"); M = load("methods"); Qt = load("qat"); G = load("guest"); G0 = load("guest0")
D = {}
base = W["bf16"]
D["base"] = {k: r(base[k]) for k in ("heldout_loss", "word_use", "all_three", "answer_tokens", "ended", "word_use_se")}
D["base"]["lesson0"] = base["lesson0"][0]["text"]


def row(x):
    o = {k: r(x.get(k)) for k in ("heldout_loss", "kl", "top1_flip", "word_use", "all_three", "answer_tokens", "ended")}
    return o


D["sweep"] = []
for x in W["rows"]:
    o = row(x)
    o.update(bits=x["bits"], gran=x["gran"], g=x["g"], sym=x.get("sym", True), embed=x.get("embed", False),
             bpw=r(bpw(x["bits"], x["gran"], x["g"] or 64, x.get("sym", True)), 3), lesson0=x["lesson0"][0]["text"][:900])
    D["sweep"].append(o)
D["noise"] = {"word_use": [r(base["word_use"])] + [r(s["word_use"]) for s in N["seed_sets"]],
              "all_three": [r(base["all_three"])] + [r(s["all_three"]) for s in N["seed_sets"]],
              "fp32": {k: r(N["fp32_vs_bf16"][k], 5) for k in ("heldout_loss", "kl", "top1_flip")}}
D["w64"] = E["w64"]
D["sizes"] = E["sizes"]
D["zero_point"] = {k: r(v, 4) if isinstance(v, float) else v for k, v in E["zero_point"].items()}
D["worst"] = {k: r(v, 4) if isinstance(v, float) else v for k, v in E["worst"].items()}
D["zeros_all"] = {k: r(v, 4) for k, v in E["zeros_all"].items()}
if B:
    D["bench"] = [{"K": s["K"], "N": s["N"], "bf16_bytes": s["bf16_bytes"], "int4_bytes": s["int4_bytes"],
                   "points": [[p["batch"], r(p["bf16_us"], 1), r(p["int4_us"], 1), round(p["bf16_GBps"])] for p in s["points"]]}
                  for s in B["shapes"]]
if A:
    D["survey"] = [{"name": s["name"], "input": s["input"], "ratio": r(s["ratio"], 2), "peak": r(s["peak"], 3),
                    "median_peak": r(s["median_peak"], 3)} for s in A["survey"]]
    worst = max(A["survey"], key=lambda s: s["ratio"])
    D["survey_worst"] = {"name": worst["name"], "input": worst["input"], "ratio": r(worst["ratio"], 2), "peaks": worst["sorted_peaks"][:64],
                         "frac": r(worst["frac_tokens_top_channel_is_max"], 3)}
    D["acts"] = [dict(row(x), label=x["label"]) for x in A["rows"]]
    D["smooth_alpha"] = [[x["alpha"], r(x["heldout_loss"]), r(x["kl"])] for x in A.get("smooth_alpha", [])]
    D["kv"] = [dict(row(x), bits=x["bits"]) for x in A.get("kv", [])]
if G:
    D["guest_survey"] = [{"name": s["name"], "input": s["input"], "ratio": r(s["ratio"], 2), "peak": r(s["peak"], 2),
                          "median_peak": r(s["median_peak"], 3), "top": s["top"][0][0]} for s in G["survey"]]
    gw = max(G["survey"], key=lambda s: s["ratio"])
    D["guest_worst"] = {"name": gw["name"], "input": gw["input"], "ratio": r(gw["ratio"], 1), "peaks": gw["sorted_peaks"][:64],
                        "frac": r(gw["frac_tokens_top_channel_is_max"], 3)}
    D["guest_base"] = {k: r(v) for k, v in G["bf16"].items()}
    D["guest_rows"] = [{"label": x["label"], "loss": r(x["loss"]), "kl": r(x["kl"]), "top1_flip": r(x["top1_flip"])} for x in G["rows"]]
if M:
    D["methods"] = []
    for s in M["settings"]:
        o = {"bits": s["bits"], "gran": s["gran"], "g": s["g"]}
        for k in ("rtn", "gptq", "awq"):
            o[k] = row(s[k])
            for e in ("weight_error", "layer_output_error"):
                if e in s[k]:
                    o[k][e] = r(s[k][e])
        D["methods"].append(o)
if Qt:
    D["qat"] = [dict(row(x), bits=x["bits"], gran=x["gran"], qat=x["qat"], curve=x["curve"],
                     before=r(x["before_rounding"]["heldout_loss"])) for x in Qt["runs"]]

if G0:
    D["guest_pos0"] = [[int(r["name"].split(".")[1]), r_(r["first_max"]), r_(r["rest_max"])] for r in G0["pos0"] if r["name"].endswith(".down")]
    D["guest0_rows"] = [{"label": x["label"], "loss": r(x["loss"]), "kl": r(x["kl"]), "top1_flip": r(x["top1_flip"])} for x in G0["rows"]]
if A:
    D["robin_peak"] = r(max(s["peak"] for s in A["survey"]), 2)
with open(os.path.join(HERE, "parts", "24_js_qz_0data.js"), "w") as f:
    f.write("// written by src/make_data.py from src/out/*.json; do not edit by hand\nwindow.QZD=" +
            json.dumps(D, separators=(",", ":")) + ";\n")


# ---------------------------------------------------------------- A9: every run in full
def pct(x):
    return "" if x is None else f"{100 * x:.1f}%"


def gname(x):
    g = {"tensor": "per tensor", "channel": "per channel"}.get(x["gran"], f"group of {x['g']}")
    return f"int{x['bits']} {g}" + ("" if x.get("sym", True) else ", zero point") + (", token table too" if x.get("embed") else "")


h = ['<section id="ad-runs">', '<h2>A9. This lesson\'s runs in full</h2>',
     '<p class="lead">Extends every section: the numbers behind the Reading tab, from <span class="mono">src/measure.py</span> (outputs in <span class="mono">src/out/</span>).</p>',
     '<p><b>How every row was measured.</b> robin-sft, the world\'s checkpoint, loaded fresh; the 48 linear layers inside its 8 blocks quantized in place (and, where said, the token table, which is also the output layer); then measured exactly like the world\'s <span class="mono">evaluate.py</span>: held-out loss on all 4,883,712 validation tokens (bf16 autocast, as every lesson), KL divergence from robin-sft\'s next-token distribution and top-1 flips on the same tokens, and the Words task on the 200 held-out prompts × 4 answers at temperature 0.8 with the same seeds as robin-sft\'s own evaluation. Quantization is simulated (quantize, then dequantize: the model computes with exactly the values a real kernel would, at bf16 speed). Scales are rounded to bf16 and counted as 16 bits each in the bits per weight; the bits per weight shown are for the 512-input layers (the MLP\'s down matrix, 2,048 inputs, has a quarter of the per-channel overhead).</p>']
h.append('<div class="tw"><table class="dl-t"><tr><th>Setting</th><th>Bits per weight</th><th>Held-out loss</th><th>KL (nats per token)</th><th>Top-1 flips</th><th>Word use</th><th>All three</th><th>Answer tokens</th><th>Ended by itself</th></tr>')
h.append(f'<tr><td>robin-sft (bf16, no quantization)</td><td>16</td><td>{base["heldout_loss"]:.4f}</td><td>0</td><td>0</td><td>{base["word_use"]:.3f}</td><td>{base["all_three"]:.3f}</td><td>{base["answer_tokens"]:.0f}</td><td>{base["ended"]:.2f}</td></tr>')
for x in D["sweep"]:
    h.append(f'<tr><td>{gname(x)}</td><td>{x["bpw"]:g}</td><td>{x["heldout_loss"]:.4f}</td><td>{x["kl"]:.4f}</td><td>{pct(x["top1_flip"])}</td><td>{x["word_use"]:.3f}</td><td>{x["all_three"]:.3f}</td><td>{x["answer_tokens"]:.0f}</td><td>{x["ended"]:.2f}</td></tr>')
h.append('</table></div>')
h.append('<p><b>The noise floor.</b> robin-sft itself, re-sampled with three other seed sets (each answer\'s seed plus 100,000, 200,000 and 300,000): word use ' +
         ", ".join(f"{v:.3f}" for v in D["noise"]["word_use"][1:]) + f' (the canonical seeds: {D["noise"]["word_use"][0]:.3f}); all three ' +
         ", ".join(f"{v:.3f}" for v in D["noise"]["all_three"][1:]) + f'. The same weights run in fp32 instead of bf16 (numerics only): held-out loss {D["noise"]["fp32"]["heldout_loss"]:.4f}, KL {D["noise"]["fp32"]["kl"]:.5f}, top-1 flips {pct(D["noise"]["fp32"]["top1_flip"])}.</p>')
if A:
    h.append('<p><b>Weights and activations</b> (weights int8 per output channel in every row; activations quantized at the input of every block linear; calibration: 128 training-pool chats, ' + f'{A["calib_tokens"]:,} tokens' + ').</p>')
    h.append('<div class="tw"><table class="dl-t"><tr><th>Setting</th><th>Held-out loss</th><th>KL</th><th>Top-1 flips</th><th>Word use</th><th>All three</th></tr>')
    for x in D["acts"]:
        h.append(f'<tr><td>{x["label"]}</td><td>{x["heldout_loss"]:.4f}</td><td>{x["kl"]:.4f}</td><td>{pct(x["top1_flip"])}</td><td>{x["word_use"]:.3f}</td><td>{x["all_three"]:.3f}</td></tr>')
    for x in D.get("kv", []):
        h.append(f'<tr><td>KV cache in int{x["bits"]} (keys and values, one scale per token and head), weights bf16</td><td>{x["heldout_loss"]:.4f}</td><td>{x["kl"]:.4f}</td><td>{pct(x["top1_flip"])}</td><td>{x["word_use"]:.3f}</td><td>{x["all_three"]:.3f}</td></tr>')
    h.append('</table></div>')
    h.append('<p><b>SmoothQuant\'s α on robin</b> (W8A8 per tensor, static; held-out loss): ' + "; ".join(f"α {a}: {l:.4f}" for a, l, _ in D["smooth_alpha"]) + '.</p>')
    h.append('<p><b>robin\'s activation peaks</b>: the largest channel peak over the median channel peak of each block linear\'s input, on the calibration chats: ' +
             "; ".join(f'{s["name"]} {s["ratio"]:.1f}' for s in D["survey"]) + '.</p>')
if G:
    h.append('<p><b>The guest model</b>, Qwen2.5-0.5B-Instruct (bf16; calibration 64 TinyStories training stories, evaluation 256 validation stories, each cut at 256 tokens; first token of each story left out of the activation statistics). Loss in nats per token on the evaluation stories, bf16: ' + f'{G["bf16"]["loss"]:.4f}.</p>')
    h.append('<div class="tw"><table class="dl-t"><tr><th>Setting</th><th>Loss</th><th>KL</th><th>Top-1 flips</th></tr>')
    for x in D["guest_rows"]:
        h.append(f'<tr><td>{x["label"]}</td><td>{x["loss"]:.4f}</td><td>{x["kl"]:.4f}</td><td>{pct(x["top1_flip"])}</td></tr>')
    h.append('</table></div>')
    if G0:
        h.append('<p><b>The guest\'s first token.</b> The largest |value| entering each MLP down matrix on the first token of a story, against the largest anywhere else: ' + "; ".join(f'layer {l}: {p:g} against {q:g}' for l, p, q in D["guest_pos0"]) + '. W8A8 per tensor with the first token kept in 16 bits and out of the scale: ' + "; ".join(f'{x["label"].split(", ")[1]}: loss {x["loss"]:.4f}, KL {x["kl"]:.4f}' for x in D["guest0_rows"]) + '.</p>')
    h.append('<p><b>The guest\'s activation peaks</b> (largest over median channel peak, per layer input): ' + "; ".join(f'{s["name"]} {s["ratio"]:.0f}' for s in D["guest_survey"]) + '.</p>')
if M:
    h.append('<p><b>GPTQ and AWQ against round-to-nearest</b> (calibration: the same 128 chats; weight error and layer output error are the mean over the 48 layers of the relative error, the output error on the calibration inputs).</p>')
    h.append('<div class="tw"><table class="dl-t"><tr><th>Setting</th><th>Method</th><th>Held-out loss</th><th>KL</th><th>Word use</th><th>All three</th><th>Weight error</th><th>Layer output error</th></tr>')
    for s in D["methods"]:
        for k, nm in (("rtn", "round to nearest"), ("gptq", "GPTQ"), ("awq", "AWQ")):
            x = s[k]
            h.append(f'<tr><td>int{s["bits"]} {"per channel" if s["gran"] == "channel" else "group of 64"}</td><td>{nm}</td><td>{x["heldout_loss"]:.4f}</td><td>{x["kl"]:.4f}</td><td>{x["word_use"]:.3f}</td><td>{x["all_three"]:.3f}</td><td>{pct(x.get("weight_error"))}</td><td>{pct(x.get("layer_output_error"))}</td></tr>')
    h.append('</table></div>')
if Qt:
    h.append('<p><b>Quantization-aware training</b> (' + Qt["recipe"] + '; every model then rounded to nearest at its setting and measured).</p>')
    h.append('<div class="tw"><table class="dl-t"><tr><th>Setting</th><th>Run</th><th>Held-out loss before rounding</th><th>Held-out loss</th><th>KL to robin-sft</th><th>Word use</th><th>All three</th></tr>')
    for x in D["qat"]:
        h.append(f'<tr><td>int{x["bits"]} {"per channel" if x["gran"] == "channel" else "group of 64"}</td><td>{"QAT" if x["qat"] else "same training, no fake quantization"}</td><td>{x["before"]:.4f}</td><td>{x["heldout_loss"]:.4f}</td><td>{x["kl"]:.4f}</td><td>{x["word_use"]:.3f}</td><td>{x["all_three"]:.3f}</td></tr>')
    h.append('</table></div>')
if B:
    h.append('<p><b>The kernel timing</b> (' + B["gpu"] + ', torch ' + B["torch"] + '; microseconds per call, median of 200):</p>')
    for s in D["bench"]:
        h.append(f'<div class="tw"><table class="dl-t"><tr><th>Batch (tokens), layer {s["K"]:,} × {s["N"]:,}</th><th>bf16</th><th>int4</th><th>bf16 weight bytes per second</th></tr>')
        for p in s["points"]:
            h.append(f'<tr><td>{p[0]}</td><td>{p[1]}</td><td>{p[2]}</td><td>{p[3]:,} GB/s</td></tr>')
        h.append('</table></div>')
h.append('</section>')
with open(os.path.join(HERE, "parts", "30_tab_adv_y.html"), "w") as f:
    f.write("<!-- written by src/make_data.py from src/out/*.json; do not edit by hand -->\n" + "\n".join(h) + "\n")
print("QZD keys", sorted(D))
