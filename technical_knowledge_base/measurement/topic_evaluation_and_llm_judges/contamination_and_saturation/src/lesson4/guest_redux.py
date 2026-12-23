"""guest_redux.py: the guest models on MMLU-Redux 2.0, graded against the original key and the audited one (lesson 4).

MMLU-Redux 2.0 (edinburgh-dawg/mmlu-redux-2.0, revision 372ea425445d51e1ba1188c56e5e893f8138621f, CC BY 4.0): 5,700
MMLU questions (100 from each of the 57 subjects) re-annotated by people; each has error_type ("ok" or one of six
error kinds) and, for "wrong_groundtruth", the correct_answer. Downloaded to ~/kb_data/evaluation/l4/mmlu_redux2.

Models: Qwen2.5-0.5B (base) and Qwen2.5-0.5B-Instruct, bf16 weights run in float32 on the CPU, zero-shot, the prompt
  <question>\\nA. <choice>\\nB. ...\\nD. <choice>\\nAnswer:
and the model's answer is the letter among " A", " B", " C", " D" with the highest next-token log-probability (lesson 2's
letter scoring; no chat template). Per item we keep the chosen letter. Writes out/guest_redux.json.
  OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/inference/venv/bin/python guest_redux.py [--limit 50 | --stride 3]   (about 20 minutes for both models at stride 3)
"""
import argparse, glob, json, os, time

import torch
from datasets import load_from_disk
from transformers import AutoModelForCausalLM, AutoTokenizer

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.expanduser("~/kb_data/evaluation/l4/mmlu_redux2")
MODELS = {"Qwen2.5-0.5B": "Qwen/Qwen2.5-0.5B", "Qwen2.5-0.5B-Instruct": "Qwen/Qwen2.5-0.5B-Instruct"}


def items():
    out = []
    for d in sorted(glob.glob(os.path.join(DATA, "*/"))):
        subj = os.path.basename(d.rstrip("/"))
        for r in load_from_disk(d):
            out.append({"subject": subj, "question": r["question"], "choices": r["choices"], "answer": r["answer"],
                        "error_type": r["error_type"], "correct_answer": r["correct_answer"]})
    return out


def prompt(it):
    return it["question"].strip() + "\n" + "\n".join("%s. %s" % (l, c) for l, c in zip("ABCD", it["choices"])) + "\nAnswer:"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--limit", type=int, default=0); ap.add_argument("--stride", type=int, default=3); a = ap.parse_args()
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
    its = items()
    if a.limit:
        its = its[::len(its) // a.limit][:a.limit]
    else:
        its = its[::a.stride]   # every third item in subject order: 1,900 of 5,700 (the CPU budget: about 0.3 s an item a model)
    out = {"about": "MMLU-Redux 2.0, zero-shot letter scoring, written by src/lesson4/guest_redux.py", "n": len(its), "stride": a.stride,
           "items": [{k: it[k] for k in ("subject", "answer", "error_type", "correct_answer")} for it in its], "models": {}}
    for name, repo in MODELS.items():
        tok = AutoTokenizer.from_pretrained(repo)
        m = AutoModelForCausalLM.from_pretrained(repo, torch_dtype=torch.float32).eval()
        letters = [tok.encode(" " + l)[0] for l in "ABCD"]
        t0 = time.time(); picks = []
        with torch.no_grad():
            for k, it in enumerate(its):
                x = tok(prompt(it), return_tensors="pt").input_ids
                lg = m(x).logits[0, -1]
                picks.append(int(torch.stack([lg[i] for i in letters]).argmax()))
                if k % 500 == 0:
                    print(name, k, round(time.time() - t0), "s", flush=True)
        out["models"][name] = {"picks": picks, "seconds": round(time.time() - t0)}
        acc = sum(p == it["answer"] for p, it in zip(picks, its)) / len(its)
        print(name, "acc vs original key %.3f" % acc, round(time.time() - t0), "s", flush=True)
        del m
    with open(os.path.join(HERE, "out", "guest_redux%s.json" % ("_test" if a.limit else "")), "w") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()
