"""l2_mask.py: the grammar mask at every step of the desk's constrained answer, recomputed on the CPU with xgrammar
(the library vLLM 0.35.0's "auto" structured-output backend chooses; xgrammar 0.2.9 in the desk's venv), set up the
way vLLM's backend sets it up (backend_xgrammar.py: TokenizerInfo.from_huggingface with the model's 152,064 rows,
special tokens removed for JSON, compile_json_schema with any_whitespace=True).

  cd src/code; <venv_fast>/bin/python l2_mask.py          (CPU only, about a minute; reads ../runs/l2_desk.json)

Writes ../runs/l2_mask.json: for each step of the constrained extraction answer, the token chosen, how many of the
152,064 rows the grammar allows, the share of the model's probability (top-20 from the desk) the allowed tokens held,
and the time to fill the mask (median of 200 fills at that state, one CPU thread); the compile time of the schema.
"""
import json, os, statistics, sys, time
os.environ.setdefault("HF_HUB_OFFLINE", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world")))
import serve_lib as S
import torch
import xgrammar as xgr

torch.set_num_threads(1)
desk = json.load(open(os.path.join(HERE, "..", "runs", "l2_desk.json")))
ex = desk["extract"]
tok = S.tokenizer(S.MODEL_7B)
V = 152064
full = xgr.TokenizerInfo.from_huggingface(tok, vocab_size=V)
special = {i for i, t in tok.added_tokens_decoder.items() if t.special}
enc = [""] * V
for t, i in tok.get_vocab().items():
    if i < V and i not in special:
        enc[i] = t
info = xgr.TokenizerInfo.from_vocab_and_metadata(enc, full.dump_metadata())
t0 = time.perf_counter()
comp = xgr.GrammarCompiler(info, max_threads=8, cache_enabled=False)
t1 = time.perf_counter()
cg = comp.compile_json_schema(json.dumps(ex["schema"]), any_whitespace=True)
t2 = time.perf_counter()
m = xgr.GrammarMatcher(cg)
bm = xgr.allocate_token_bitmask(1, V)


def allowed():
    m.fill_next_token_bitmask(bm)
    bits = bm[0].numpy().view("uint32")
    n = 0
    ids = []
    for w, word in enumerate(bits.tolist()):
        if word:
            c = bin(word).count("1")
            n += c
            if len(ids) < 40:
                for b in range(32):
                    if word >> b & 1:
                        ids.append(w * 32 + b)
    return n, ids


def fill_time():
    ts = []
    for _ in range(200):
        a = time.perf_counter()
        m.fill_next_token_bitmask(bm)
        ts.append(time.perf_counter() - a)
    return statistics.median(ts) * 1e6


DEC = {}
for i in range(151665):
    DEC.setdefault(tok.decode([i]), []).append(i)
steps = []
run = ex["runs"]["schema"]
free = ex["runs"]["free"]
for k, tid in enumerate(run["ids"] + [None]):
    if m.is_terminated():
        break
    n, first_ids = allowed()
    us = fill_time()
    top = run["top20"][k] if k < len(run["top20"]) else {}
    # the desk's top-20 are raw log-probabilities (before the mask): the share of them the grammar allows
    allowed_set = None
    if n < 5000:
        m.fill_next_token_bitmask(bm)
        bits = bm[0].numpy().view("uint32")
        allowed_set = {i for i in range(V) if bits[i // 32] >> (i % 32) & 1}
    share = None
    if top:
        import math
        tot = sum(math.exp(v) for v in top.values())
        if allowed_set is None:
            share = None
        else:
            share = sum(math.exp(v) for st, v in top.items() if any(i in allowed_set for i in DEC.get(st, ())))
        top_sorted = sorted(top.items(), key=lambda kv: -kv[1])[:6]
        top_marked = [[st, round(math.exp(v), 5), (None if allowed_set is None else any(i in allowed_set for i in DEC.get(st, ())))]
                      for st, v in top_sorted]
    else:
        top_marked = []
    steps.append({"step": k, "token": tid, "allowed_share_of_model": share, "model_top6": top_marked, "piece": tok.decode([tid]) if tid is not None else None,
                  "allowed": n, "fill_us": round(us, 2),
                  "allowed_examples": [tok.decode([i]) for i in first_ids[:12]] if n < 60 else None,
                  })
    if tid is None:
        break
    if not m.accept_token(tid):
        steps[-1]["rejected"] = True
        break
out = {"note": "written by src/code/l2_mask.py", "xgrammar_tokenizer_rows": V, "special_tokens_removed": len(special),
       "compiler_setup_ms": (t1 - t0) * 1e3, "compile_ms": (t2 - t1) * 1e3,
       "schema": ex["schema"], "free_text": free["text"], "schema_text": run["text"],
       "terminated": m.is_terminated(), "steps": steps}
json.dump(out, open(os.path.join(HERE, "..", "runs", "l2_mask.json"), "w"), indent=1, ensure_ascii=False)
print("compile ms", round(out["compile_ms"], 1), "steps", len(steps), "terminated", out["terminated"])
for s in steps:
    print(s["step"], repr(s["piece"]), s["allowed"], s["fill_us"])
