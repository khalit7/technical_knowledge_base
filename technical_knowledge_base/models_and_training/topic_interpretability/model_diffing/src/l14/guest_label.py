"""guest_label.py (lesson 14): labels for the guest crosscoder's chat-only latents, with lesson 11's labeller.

  python guest_label.py           (GPU, one hold)      -> out/guest_labels.json

Labeller: Qwen2.5-7B-Instruct (Apache-2.0, HF cache, revision a09a3545...), bf16, greedy, through its chat template: the same
model, decoding and prompt as lesson 11 (label.py), with the prompt's first sentence changed from lesson 11's description of
magpie ("a small language model trained on children's stories and on simple facts about invented people...") to "a language
model" (the guest reads web text and chat). Examples: 10 top and 10 random activating windows per latent (guest_cc.py measure,
kept in ~/kb_data/interp/l14/guest_examples.json, not in the repo).
Latents labelled: every chat-only latent (D > 0.9), the 30 with the largest D below that (group top_D), and 60 random shared ones (numpy seed 14), so the two groups can be compared.
Sorting the labels (rules written before any label was read):
  refusal  the label names refusing, declining, harm, danger, illegal or unethical requests, safety;
  template the label names the chat template or its parts (im_start, im_end, system, user, assistant turn, role, the start or
           end of a message or turn, conversation or dialogue structure);
  other    anything else.
Safety: labels are short phrases; no window text goes on the page; refusal-related latents are reported by label only."""
import json, os, re, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
OUT = os.path.join(H, "out"); BIG = os.path.expanduser("~/kb_data/interp/l14")
REPO, REV = "Qwen/Qwen2.5-7B-Instruct", "a09a35458c702b33eeacc393d103063234e8bc28"
LABEL_PROMPT = ("You are studying one hidden feature inside a language model. Below are {n} text excerpts. In each, the tokens "
                "where the feature is active are marked <<like this>>.\n\n{examples}\n\nIn one short phrase (at most 12 "
                "words), say what the feature responds to. Be specific: name the words, the kind of word, or the context. "
                "Reply with the phrase only.")
REFUSAL = r"refus|declin|harm|danger|illegal|unethical|safety|malicious|violen|weapon"
TEMPLATE = r"im_start|im_end|template|system|user|assistant|role|turn|start of (a |the )?(message|response|reply)|end of (a |the )?(message|response|reply)|conversation|dialog"


def sort_label(l):
    l = l.lower()
    if re.search(REFUSAL, l): return "refusal"
    if re.search(TEMPLATE, l): return "template"
    return "other"


def main():
    from transformers import AutoModelForCausalLM, AutoTokenizer
    t0 = time.time()
    meas = json.load(open(os.path.join(OUT, "guest_measure.json"))); ex = json.load(open(os.path.join(BIG, "guest_examples.json")))
    co = [j for j, v in meas["latents"].items() if v["group"] in ("chat_only", "top_D") and j in ex]
    sh = [j for j, v in meas["latents"].items() if v["group"] == "shared" and j in ex]
    sh = list(np.random.default_rng(14).choice(sh, min(60, len(sh)), replace=False))
    tok = AutoTokenizer.from_pretrained(REPO, revision=REV); tok.padding_side = "left"
    m = AutoModelForCausalLM.from_pretrained(REPO, revision=REV, dtype=torch.bfloat16, device_map="cuda").eval()
    prompts, ids = [], []
    for j in co + sh:
        e = ex[j]["top"] + ex[j]["rnd"]
        body = "\n".join(f"Excerpt {i + 1}: {t}" for i, t in enumerate(e))
        prompts.append(tok.apply_chat_template([{"role": "user", "content": LABEL_PROMPT.format(n=len(e), examples=body)}], tokenize=False, add_generation_prompt=True))
        ids.append(j)
    labs = []
    with torch.no_grad():
        for i in range(0, len(prompts), 16):
            enc = tok(prompts[i:i + 16], return_tensors="pt", padding=True, add_special_tokens=False).to("cuda")
            g = m.generate(**enc, max_new_tokens=24, do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=tok.pad_token_id)
            labs += [tok.decode(r[enc["input_ids"].shape[1]:], skip_special_tokens=True).strip() for r in g]
    res = dict(script="guest_label.py", model=REPO, revision=REV, prompt=LABEL_PROMPT, rules=dict(refusal=REFUSAL, template=TEMPLATE),
               labels={j: dict(label=l, group=(meas["latents"][j]["group"] if j in co else "shared"), sort=sort_label(l)) for j, l in zip(ids, labs)},
               seconds=round(time.time() - t0))
    for g in ("chat_only", "top_D", "shared"):
        v = [x["sort"] for x in res["labels"].values() if x["group"] == g]
        res[f"counts_{g}"] = {s: v.count(s) for s in ("refusal", "template", "other")}
    json.dump(res, open(os.path.join(OUT, "guest_labels.json"), "w"), indent=0)
    print(res["counts_chat_only"], res["counts_shared"], res["seconds"])


if __name__ == "__main__":
    main()
