"""Collect every number lesson 18's page shows into the page's src/data/l18.json (run outside the repo, world venv):
format sizes and timings (work/formats_*.json), the packing statistics (work/pack_stats_s0.json), real documents for the
figures (tok/fineweb, seed-0 order), the Qwen3 16-bit example, and the sparrow runs (world runs fineweb_s0, fineweb_s1 =
arm b; this lesson's runs in ~/kb_data/data/l18/w/runs; a missing run is written as null and the page says "pending").
usage: DC_WORLD=~/kb_data/data/l18/w python -B collect.py <page folder>"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from docmask import W
import world, tokenizer as TK, pack

page = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); WK = os.path.join(HERE, "..", "work")
J = lambda p: json.load(open(p))
f2, f20, ps = J(f"{WK}/formats_2k.json"), J(f"{WK}/formats_20k.json"), J(f"{WK}/pack_stats_s0.json")
tok = np.memmap(world.path("tok", "fineweb") + ".bin", dtype=np.uint16, mode="r")
st = np.fromfile(world.path("tok", "fineweb") + ".idx", dtype=np.int64)
tk = TK.load(); T = 1024
out = {"formats_2k": f2, "formats_20k": f20, "pack": ps, "zstd_levels": J(f"{WK}/zstd_levels.json"), "twelve_pack": J(f"{WK}/twelve.json")}
# token file facts
out["tokfile"] = {"tokens": int(len(tok)), "bin_bytes": os.path.getsize(world.path("tok", "fineweb") + ".bin"),
                  "idx_bytes": os.path.getsize(world.path("tok", "fineweb") + ".idx"), "docs": int(len(st) - 1),
                  "idx_first": [int(x) for x in st[:8]]}
d = 4                                                   # a neutral page (antivirus buying advice) for the worked example
ids = tok[st[d]:st[d + 1]].tolist()
out["tokfile"]["example"] = {"doc": d, "start": int(st[d]), "end": int(st[d + 1]), "n": len(ids),
                             "first_ids": ids[:10], "first_pieces": [tk.decode([i]) for i in ids[:10]],
                             "last_ids": ids[-4:], "last_pieces": [tk.decode([i]) for i in ids[-4:]]}
# twelve documents in the seed-0 order sparrow reads them (arm b and c), unit lengths (tokens incl. the end token)
o = pack.order(st, 0)[:12]
out["twelve"] = {"docs": [int(x) for x in o], "lens": [int(st[x + 1] - st[x]) for x in o], "T": T}
# one concatenated window of the seed-0 stream with three or more documents in it, for the attention picture
import tokens
data, _ = tokens.stream("fineweb", 64 * T + 1, 0)
for r in range(64):
    row = data[r * T:(r + 1) * T]
    seg = np.cumsum(row == 0); c = np.bincount(seg)
    if len(c) >= 3 and c.min() >= 60:
        out["window"] = {"row": r, "segment_lengths": [int(x) for x in c]}
        break
# Qwen3 example from a neutral page
from tokenizers import Tokenizer
q = Tokenizer.from_file(os.path.expanduser("~/.cache/huggingface/hub/models--Qwen--Qwen3-Embedding-0.6B/snapshots/97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3/tokenizer.json"))
import pyarrow.feather as feather
text = feather.read_table(os.path.join(WK, "fmt2k", "docs.arrow"), memory_map=True).column("text")[d].as_py()
e = q.encode(text, add_special_tokens=False).ids
j = next(k for k, i in enumerate(e) if i >= 65536)
win = e[max(0, j - 3): j + 3]
out["qwen_example"] = {"doc": d, "ids": win, "ids_uint16": [i % 65536 for i in win], "pieces": [q.decode([i]) for i in win],
                       "pieces_uint16": [q.decode([i % 65536]) for i in win], "text": q.decode(win), "text_uint16": q.decode([i % 65536 for i in win]),
                       "doc_tokens": len(e), "doc_tokens_ge": sum(i >= 65536 for i in e)}
# six rows for the Parquet figure (rows 1 to 6 of the file): start of text, host, language score
six = feather.read_table(os.path.join(WK, "fmt2k", "docs.arrow"), memory_map=True).slice(0, 6).to_pylist()
out["six"] = [{"text": r["text"][:14], "host": r["url"].split("/")[2], "score": round(r["language_score"], 3), "date": r["date"][:10]} for r in six]
# runs
RUNS = {"b": ["fineweb_s0", "fineweb_s1", "fineweb_s2"], "a": ["l18_pad_s0", "l18_pad_s1"], "c": ["l18_docmask_s0", "l18_docmask_s1"], "d": ["l18_bestfit_s0", "l18_bestfit_s1"]}
def run(name):
    for root in (os.path.expanduser("~/kb_data/data/world/runs"), world.path("runs")):
        p = os.path.join(root, name, "result.json")
        if os.path.exists(p) and (root.endswith("world/runs") == name.startswith("fineweb")):
            r = J(p); keep = ["bpb_c4_domains", "bpb_wikipedia", "bpb_fineweb_edu", "hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc",
                             "hellaswag_pc", "arc_easy_pc", "piqa_pc", "sciq_pc"]
            return {"final": {k: r["final"][k] for k in keep}, "train_seconds": r["train_seconds"], "steps": r["steps"], "tokens": r["tokens"],
                    "pack_stats": r.get("pack_stats"), "curve": [[e["step"], e["bpb_c4_domains"]] for e in r["evals"]], "losses": r["losses"][-3:]}
    return None
out["runs"] = {arm: {n: run(n) for n in names} for arm, names in RUNS.items()}
bench = {}
for pk in ("concat", "docmask", "pad", "bestfit"):
    p = world.path("runs", f"bench_{pk}", "result.json")
    if os.path.exists(p):
        r = J(p); tm = [t for s, t in r["step_times"] if s > 100]          # steps 101 to 300: compiled, warm
        bench[pk] = {"seconds_per_50_steps": tm, "median_s_per_step": float(np.median(tm)) / 50,
                     "real_share": r["pack_stats"]["real_share"], "losses": r["losses"]}
out["bench"] = bench or None
# the trainer-copy check: train_l18.py --pack concat (bench, 300 steps) against the world's fineweb_s0 log, same steps
if "concat" in bench:
    w0 = dict((st, l) for st, l in J(os.path.expanduser("~/kb_data/data/world/runs/fineweb_s0/result.json"))["losses"])
    pairs = [(st, l, w0[st]) for st, l in bench["concat"]["losses"] if st in w0]
    out["copy_check"] = {"steps": [p[0] for p in pairs], "max_abs_diff": max(abs(a - b) for _, a, b in pairs) if pairs else None,
                         "docmask_bench_ran": "docmask" in bench}
os.makedirs(os.path.join(page, "src", "data"), exist_ok=True)
json.dump(out, open(os.path.join(page, "src", "data", "l18.json"), "w"), indent=1, ensure_ascii=False)
print("runs:", {a: [n for n, v in x.items() if v] for a, x in out["runs"].items()}, "bench:", list(bench))
print(json.dumps({k: out[k] for k in ("tokfile", "twelve", "window", "qwen_example")}, ensure_ascii=False)[:3000])
