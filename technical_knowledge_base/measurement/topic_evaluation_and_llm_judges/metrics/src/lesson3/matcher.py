"""A small model as a grader of short answers, with and without the reference (CPU only).

Usage: python matcher.py <answers.jsonl> <out.jsonl>
Grader: Qwen2.5-1.5B-Instruct (revision 989aa798), float32, 4 threads, greedy: no text is generated; the verdict is
whichever of the next tokens "Yes" and "No" is more probable after the chat template's assistant prefix.
Two prompts per answer (both printed on the page):
  with      the question, the reference answers and the candidate: "does it give the same answer as a reference?"
  without   the question and the candidate only: "is the candidate answer correct?"
Writes per answer: index, p_yes_with, p_yes_without (probability of Yes among {Yes, No}).
"""
import json, os, sys
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL, REV = "Qwen/Qwen2.5-1.5B-Instruct", "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
WITH = ("Question: {q}?\nReference answers: {refs}\nCandidate answer: {a}\n\n"
        "Does the candidate answer give the same answer as one of the reference answers? Reply with Yes or No.")
WITHOUT = ("Question: {q}?\nCandidate answer: {a}\n\n"
           "Is the candidate answer correct? Reply with Yes or No.")


def main():
    src, out = sys.argv[1], sys.argv[2]
    torch.set_num_threads(4)
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REV)
    model = AutoModelForCausalLM.from_pretrained(MODEL, revision=REV, dtype=torch.float32).eval()
    yes, no = tok.encode("Yes")[0], tok.encode("No")[0]
    done = {json.loads(l)["index"] for l in open(out)} if os.path.exists(out) else set()
    f = open(out, "a")
    for line in open(src):
        r = json.loads(line)
        if r["index"] in done:
            continue
        row = {"index": r["index"]}
        for name, tpl in (("with", WITH), ("without", WITHOUT)):
            msg = tpl.format(q=r["question"], refs=" | ".join(r["answers"]), a=r["output"] or "(empty)")
            ids = tok.apply_chat_template([{"role": "user", "content": msg}], add_generation_prompt=True,
                                          return_tensors="pt", return_dict=True)["input_ids"]
            with torch.no_grad():
                lg = model(ids).logits[0, -1]
            p = torch.softmax(lg[[yes, no]], 0)[0].item()
            row["p_yes_" + name] = round(p, 4)
        f.write(json.dumps(row) + "\n"); f.flush()


if __name__ == "__main__":
    main()
