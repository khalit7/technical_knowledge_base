"""Write parts/30_tab_adv_f2.html: a static copy of the topic root's Tool map section "Storage and loading" (tm-s-store),
from data/root_storage.json (the root's own data block, copied 2026-12-28). The root is not edited."""
import json, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(H, "data", "root_storage.json")))
rows = "".join(f'<tr><td>{s["label"]}</td><td class="n">{s["bytes"]:,}</td><td class="n">{s["bytes"] / d["tokens"]:.2f}</td></tr>' for s in d["sizes"])
pk = "".join(f'<tr><td class="n">{w["L"]:,}</td><td class="n">{w["n_pad"]:,}</td><td class="n">{100 * w["pad_frac"]:.1f}%</td><td class="n">{w["n_pack"]:,}</td><td class="n">{100 * w["pack_fill"]:.2f}%</td></tr>' for w in d["pack"]["windows"])
d["reading"] = d["reading"].replace("measured by the Storage and loading at scale page", "measured by the older version of this page")
html = f'''<section id="l18-tm-store">
<h2>The topic root's Tool map: "Storage and loading" (copy)</h2>
<p class="small mute">Copied unchanged in substance from the topic root's Tool map tab on 2026-12-28, with its figures as tables; its numbers are the older sample's (2,000 FineWeb rows of another sample, Qwen3 tokens), not this lesson's.</p>
<p>A finished corpus is stored twice. First as <b>documents</b> (text plus metadata) in Parquet or compressed JSONL, so it can be inspected, filtered again and published. Then, after tokenization, as <b>token shards</b>: one flat array of token ids per file plus an index of where each document ends, which the training loader memory-maps and cuts into fixed-length windows. The second form is what a pretraining run actually reads.</p>
<div class="tw"><table class="l18-t"><tr><th>Form ({d["n_docs"]:,} documents, {d["tokens"]:,} Qwen3 tokens)</th><th class="n">bytes</th><th class="n">bytes per token</th></tr>{rows}</table></div>
<p class="small">{d["reading"]}</p>
<div class="tw"><table class="l18-t"><tr><th class="n">window</th><th class="n">padded windows</th><th class="n">padding share</th><th class="n">packed windows</th><th class="n">packed fill</th></tr>{pk}</table></div>
<p class="small">{d["loader"]}</p>
</section>
'''
assert "\u2014" not in html
open(os.path.join(H, "parts", "30_tab_adv_f2.html"), "w").write(html)
print("ok")
