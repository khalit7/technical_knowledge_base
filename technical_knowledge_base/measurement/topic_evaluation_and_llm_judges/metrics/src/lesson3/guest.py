"""Guest answers on Natural Questions (open), CPU only.

Usage: python guest.py <model id> <base|chat> <n items> <out.jsonl>
Items: NQ-open validation (google-research-datasets/nq_open, revision 5dd9790a), shuffled with
random.Random(0); the first n of the shuffle are the eval, the last 5 are the base model's examples.
Greedy decoding, at most 40 new tokens; the base model stops at its first newline (stop_strings).
Writes one JSON line per item: index, question, reference answers, output, seconds.
Run with OMP_NUM_THREADS=4 nice -n 15 (4 threads). Big files stay outside the repo (EVAL_L3).
"""
import json, os, random, sys, time
import pyarrow.parquet as pq
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

L3 = os.environ.get("EVAL_L3", os.path.expanduser("~/kb_data/evaluation/l3"))
PARQUET = os.path.join(L3, "dl/nq_open/validation-00000-of-00001.parquet")
REVS = {"Qwen/Qwen2.5-0.5B": "060db6499f32faf8b98477b0a26969ef7d8b9987",
        "Qwen/Qwen2.5-0.5B-Instruct": "7ae557604adf67be50417f59c2c2f167def9a775",
        "Qwen/Qwen2.5-1.5B-Instruct": "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"}


def items():
    rows = pq.read_table(PARQUET).to_pylist()
    order = list(range(len(rows)))
    random.Random(0).shuffle(order)
    return rows, order


def main():
    model_id, mode, n, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    torch.set_num_threads(4)
    rows, order = items()
    shots = [rows[i] for i in order[-5:]]
    tok = AutoTokenizer.from_pretrained(model_id, revision=REVS[model_id])
    model = AutoModelForCausalLM.from_pretrained(model_id, revision=REVS[model_id], dtype=torch.float32)
    model.eval()
    done = set()
    if os.path.exists(out):
        done = {json.loads(l)["index"] for l in open(out)}
    f = open(out, "a")
    for k in range(n):
        i = order[k]
        if i in done:
            continue
        q = rows[i]["question"]
        if mode == "base":
            prompt = "".join(f"Question: {s['question']}?\nAnswer: {s['answer'][0]}\n\n" for s in shots)
            prompt += f"Question: {q}?\nAnswer:"
        else:
            prompt = tok.apply_chat_template([{"role": "user", "content": q[0].upper() + q[1:] + "?"}],
                                             tokenize=False, add_generation_prompt=True)
        ids = tok(prompt, return_tensors="pt").input_ids
        t0 = time.time()
        with torch.no_grad():
            extra = {"stop_strings": ["\n"], "tokenizer": tok} if mode == "base" else {}
            g = model.generate(ids, max_new_tokens=40, do_sample=False, pad_token_id=tok.eos_token_id, **extra)
        text = tok.decode(g[0, ids.shape[1]:], skip_special_tokens=True)
        if mode == "base":
            text = text.split("\n")[0]
        f.write(json.dumps({"index": i, "question": q, "answers": rows[i]["answer"], "output": text.strip(),
                            "seconds": round(time.time() - t0, 2)}) + "\n")
        f.flush()


if __name__ == "__main__":
    main()
