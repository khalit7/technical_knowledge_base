"""Lesson 8, selector 1, step 1: the labeller (Qwen2.5-7B-Instruct, local, vLLM, card 1) grades sampled pool pages with
FineWeb-Edu's own prompt (out/fineweb_edu_prompt.txt, verbatim from HuggingFaceFW/fineweb-edu-classifier utils/prompt.txt,
revision 284663cb). Pages are clipped to their first 1,500 labeller tokens. Greedy decoding (temperature 0).
usage: grade.py <start> <end> [stop-after-seconds]   writes out/grades/<chunk>.parquet per 1,000 pages; skips chunks done."""
import os, sys, re, time, pyarrow as pa, pyarrow.parquet as pq
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import labeller as LB
OUT = os.path.expanduser("~/kb_data/data/l8/out")
PROMPT = open(os.path.join(OUT, "fineweb_edu_prompt.txt")).read()
start, end = int(sys.argv[1]), int(sys.argv[2]); stop = float(sys.argv[3]) if len(sys.argv) > 3 else 1200
os.makedirs(os.path.join(OUT, "grades"), exist_ok=True)
s = pq.read_table(os.path.join(OUT, "grade_sample.parquet")).to_pandas()
t0 = time.time(); llm = LB.load(); tok = llm.get_tokenizer(); print("load", round(time.time() - t0), "s", flush=True)
for c in range(start, end, 1000):
    f = os.path.join(OUT, "grades", f"{c:05d}.parquet")
    if os.path.exists(f): continue
    if time.time() - t0 > stop: print("stop: time", flush=True); break
    part = s.iloc[c:c + 1000]
    pages = [LB.clip(p, tok, 1500) for p in part.text]
    t = time.time()
    outs, n_out, n_in = LB.chat(llm, [PROMPT.replace("<EXAMPLE>", p) for p in pages], 300)
    sc = []
    for o in outs:
        m = re.findall(r"[Ee]ducational score:\s*\**\s*(\d)", o)
        sc.append(int(m[-1]) if m else -1)
    pq.write_table(pa.table({"doc": part.doc.tolist(), "score": sc, "reply": outs}), f + ".part")
    os.replace(f + ".part", f)
    print(f"chunk {c}: {time.time()-t:.0f}s, unparsed {sc.count(-1)}, in {n_in} out {n_out}", flush=True)
print("done", round(time.time() - t0), "s", flush=True)
