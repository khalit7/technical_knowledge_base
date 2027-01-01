"""The labeller: a local open instruction model served by vLLM on card 1, for grading pages (lessons 8, 14 to 16)
and writing text. Model: Qwen/Qwen2.5-7B-Instruct (Apache-2.0), bf16. Environment: ~/kb_data/inference/venv (vLLM 0.35.0).
Run with CUDA_HOME=<venv>/lib/python3.12/site-packages/nvidia/cu13 and that folder's bin on PATH (the system nvcc is too old for the 5090).
This file also measures throughput:  python labeller.py measure   (pages graded per hour, tokens written per hour)."""
import json, os, sys, time
MODEL, REVISION = "Qwen/Qwen2.5-7B-Instruct", "a09a35458c702b33eeacc393d103063234e8bc28"

GRADE = """Below is an extract from a web page. Rate how useful it would be for teaching at primary school to university level, with this additive 5-point scale:
- Add 1 point if the extract gives some basic information relevant to educational topics, even if it includes some irrelevant or non-academic content like ads.
- Add another point if it addresses certain elements pertinent to education but does not align closely with educational standards.
- Add a third point if it is appropriate for educational use and introduces key concepts relevant to school curricula.
- Add a fourth point if it is highly relevant and beneficial for educational purposes, with a clear and consistent writing style.
- Add a fifth point if it is outstanding in its educational value, perfectly suited for teaching.

The extract:
{page}

Justify your score in at most 50 words, then end with "Educational score: <points>"."""

REPHRASE = """Rewrite the following web page as a clear, well-organised passage in the style of Wikipedia. Keep every fact; drop menus, ads and repetition.

{page}"""


def load(max_len=4096):
    from vllm import LLM
    return LLM(MODEL, revision=REVISION, dtype="bfloat16", max_model_len=max_len, gpu_memory_utilization=0.85, seed=0, enable_prefix_caching=True,
               attention_backend="TRITON_ATTN")   # vLLM's flash-attn build fails on this driver (unsupported PTX, 2026-12-28)


def chat(llm, prompts, max_tokens, temperature=0.0):
    from vllm import SamplingParams
    msgs = [[{"role": "user", "content": p}] for p in prompts]
    outs = llm.chat(msgs, SamplingParams(max_tokens=max_tokens, temperature=temperature, seed=0), use_tqdm=False)
    return [o.outputs[0].text for o in outs], sum(len(o.outputs[0].token_ids) for o in outs), sum(len(o.prompt_token_ids) for o in outs)


def clip(text, tok, n=1500):
    ids = tok.encode(text)[:n]
    return tok.decode(ids)


if __name__ == "__main__" and sys.argv[1:] == ["measure"]:
    import pyarrow.parquet as pq, re
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import world
    pages = pq.read_table(world.path("texts", "first", "000.parquet")).column("text").to_pylist()   # trafilatura text after the rules
    t0 = time.time(); llm = load(); t_load = time.time() - t0
    tok = llm.get_tokenizer()
    pages = [clip(p, tok) for p in pages]
    grade = pages[:600]; reph = pages[:200]
    t = time.time(); outs, n_out, n_in = chat(llm, [GRADE.format(page=p) for p in grade], 160); dg = time.time() - t
    scores = [int(m.group(1)) if (m := re.search(r"score:\s*(\d)", o)) else None for o in outs]
    t = time.time(); routs, rn_out, rn_in = chat(llm, [REPHRASE.format(page=p) for p in reph], 1024, 0.7); dr = time.time() - t
    from huggingface_hub import HfApi
    res = dict(model=MODEL, revision=REVISION, licence="Apache-2.0", vllm=__import__("vllm").__version__,
               gpu="one RTX 5090 (card 1), shared machine", load_seconds=round(t_load),
               grade=dict(pages=len(grade), seconds=round(dg, 1), pages_per_hour=round(len(grade) / dg * 3600), prompt_tokens=n_in,
                          tokens_written=n_out, parsed=sum(s is not None for s in scores), score_counts={str(k): scores.count(k) for k in range(6)}),
               rephrase=dict(pages=len(reph), seconds=round(dr, 1), tokens_written=rn_out, tokens_written_per_hour=round(rn_out / dr * 3600),
                             prompt_tokens=rn_in, pages_per_hour=round(len(reph) / dr * 3600)),
               note="rough: one batch, shared machine; pages clipped to 1,500 tokens")
    json.dump(res, open(world.path("meta", "labeller_measure.json"), "w"), indent=1)
    json.dump(dict(grades=list(zip(scores, outs[:50])), rephrased=routs[:10]), open(world.path("meta", "labeller_samples.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))
