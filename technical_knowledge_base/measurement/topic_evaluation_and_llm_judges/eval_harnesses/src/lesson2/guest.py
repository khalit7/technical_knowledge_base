"""guest.py: Qwen2.5-0.5B base and Instruct on the same 200 MMLU items, read in several ways (lesson 2, CPU).

Items: the first 8 test questions of each of the first 25 MMLU subjects in alphabetical order (cais/mmlu, the same
200 items as the old page's ten-settings run, src/spread/repro_mmlu_knobs.py; checked equal question by question).
Model weights: float32 on the CPU, 4 threads. Every reading below is computed for both models on every item.

  letter5, letter0   the original MMLU prompt (subject line, the question, "A. ..." to "D. ...", "Answer:"), with the
                     subject's first 5 dev examples as shots, or none; the answer is the letter among " A".." D" with
                     the highest next-token log-probability (log-likelihood scoring of the letter)
  cloze0             lm-eval's MMLU "continuation" form: "Question: <question>\nAnswer:" with no options shown; each
                     option's text is scored as a continuation (sum of its tokens' log-probabilities); acc takes the
                     largest sum, acc_norm the largest sum divided by the option's length in characters
  fmt:<name>         0-shot letter scoring with the prompt's formatting changed (separators, letter style, the cue);
                     "perm" shows the options in reversed order (the gold letter moves with its option)
  noq                0-shot letter scoring with the question removed: subject line, the four options, "Answer:"
  gen_chat           base model only, first 50 items: the 0-shot original prompt inside Qwen2.5's chat template, greedy,
                     16 new tokens (what a base model writes when sent a chat conversation)
Budget (CPU, 4 threads, measured on one item: a 357-token forward 1.0 s, a 76-token one 0.25 s, 96 generated tokens 7 s):
the Instruct model's letter5 and letter0 and its generations are not run here (READINGS limits the Instruct pass);
they come from greedy.py (December, true greedy), which replaced the old page's run (src/spread/data/repro_raw.json,
whose generations used the model's default repetition penalty 1.1); formats "bracket" and "colon" were dropped to
keep the whole guest run under 30 minutes.

  CUDA_VISIBLE_DEVICES= nice -n 15 ~/kb_data/inference/venv/bin/python guest.py <mmlu dir> <n items> <out.json>
"""
import json, os, re, sys, time

import pandas as pd
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

torch.set_num_threads(4)
HERE = os.path.dirname(os.path.abspath(__file__))
mdir, NITEMS, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
test = pd.read_parquet(f"{mdir}/all/test-00000-of-00001.parquet")
dev = pd.read_parquet(f"{mdir}/all/dev-00000-of-00001.parquet")
L = "ABCD"

items = []
for s in sorted(test.subject.unique())[:25]:
    for r in test[test.subject == s].head(8).itertuples():
        items.append((s, r.question, list(r.choices), int(r.answer)))
old = json.load(open(os.path.join(HERE, "../spread/data/repro_raw.json")))["rows"]
assert all(o["q"] == it[1] and o["ch"] == it[2] and o["g"] == it[3] for o, it in zip(old[:200], items)), "items differ from the old run"
items = items[:NITEMS]


def subj(s):
    return " ".join(s.split("_"))


# ---- prompt formats (0-shot letter scoring). "orig" is the original MMLU prompt; the others change one detail each
FORMATS = {
    "orig":    dict(head="The following are multiple choice questions (with answers) about {s}.\n\n", q="{q}\n", opt="{k}. {c}\n", cue="Answer:"),
    "paren":   dict(head="The following are multiple choice questions (with answers) about {s}.\n\n", q="{q}\n", opt="({k}) {c}\n", cue="Answer:"),
    "lower":   dict(head="The following are multiple choice questions (with answers) about {s}.\n\n", q="{q}\n", opt="{k}. {c}\n", cue="answer:"),
    "dash":    dict(head="The following are multiple choice questions (with answers) about {s}.\n\n", q="{q}\n", opt="{k}. {c}\n", cue="Answer -"),
    "inline":  dict(head="The following are multiple choice questions (with answers) about {s}.\n\n", q="{q}\n", opt="{k}. {c} | ", cue="\nAnswer:"),
    "nohead":  dict(head="", q="Question: {q}\n", opt="{k}. {c}\n", cue="Answer:"),
}


def fmt_prompt(f, s, q, ch):
    F = FORMATS[f]
    body = F["q"].format(q=q.strip()) + "".join(F["opt"].format(k=k, c=c) for k, c in zip(L, ch))
    if f == "inline":
        body = body.rstrip(" |")
    return F["head"].format(s=subj(s)) + body + F["cue"]


def p_orig(s, q, ch, k):
    d = dev[dev.subject == s].head(k)
    shots = "".join(fmt_prompt("orig", s, r.question, list(r.choices))[len(FORMATS["orig"]["head"].format(s=subj(s))):] + " " + L[r.answer] + "\n\n" for r in d.itertuples())
    return FORMATS["orig"]["head"].format(s=subj(s)) + shots + fmt_prompt("orig", s, q, ch)[len(FORMATS["orig"]["head"].format(s=subj(s))):]


def p_cloze(s, q):
    return f"The following are questions (with answers) about {subj(s)}.\n\nQuestion: {q.strip()}\nAnswer:"


def run(model_id):
    tok = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(model_id, dtype=torch.float32).eval()
    LT = [tok.encode(" " + x)[0] for x in L]
    assert all(len(tok.encode(" " + x)) == 1 for x in L)

    @torch.no_grad()
    def letters(prompt):
        ids = tok(prompt, return_tensors="pt").input_ids
        lp = torch.log_softmax(model(ids).logits[0, -1].float(), -1)
        v = [round(float(lp[t]), 4) for t in LT]
        return v, round(float(lp[LT].exp().sum()), 4), ids.shape[1]

    @torch.no_grad()
    def cont_ll(prompt, conts):
        pids = tok(prompt).input_ids
        res = []
        for c in conts:
            cids = tok(prompt + c).input_ids
            assert cids[:len(pids)] == pids
            lp = torch.log_softmax(model(torch.tensor([cids])).logits[0].float(), -1)
            res.append([round(sum(float(lp[j - 1, cids[j]]) for j in range(len(pids), len(cids))), 4), len(cids) - len(pids), len(c)])
        return res

    @torch.no_grad()
    def greedy(text, n):
        ids = tok(text, return_tensors="pt", add_special_tokens=False).input_ids
        o = model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=n, do_sample=False,
                           pad_token_id=tok.eos_token_id, temperature=None, top_p=None, top_k=None, repetition_penalty=None)
        return tok.decode(o[0, ids.shape[1]:], skip_special_tokens=True)

    def chat(user):
        return tok.apply_chat_template([{"role": "user", "content": user}], tokenize=False, add_generation_prompt=True)

    base = model_id.endswith("0.5B")
    # READINGS (env, comma list) limits the Instruct pass to what the lesson needs, to keep the guest's CPU time under 30 minutes;
    # DEADLINE_S stops the pass early (the rows done so far are kept, and "complete" says whether all items were read).
    want = os.environ.get("READINGS")
    want = set(want.split(",")) if want and not base else None
    deadline = float(os.environ.get("DEADLINE_S", "1e9"))
    rows, t0 = [], time.time()
    for n, (s, q, ch, g) in enumerate(items):
        if time.time() - t0 > deadline:
            break
        row = {"g": g}
        if base:
            row["letter5"], row["mass5"], row["tok5"] = letters(p_orig(s, q, ch, 5))
        if want is None or "letter0" in want:
            row["letter0"], row["mass0"], _ = letters(p_orig(s, q, ch, 0))
        row["cloze0"] = cont_ll(p_cloze(s, q), [" " + c for c in ch])
        for f in FORMATS:
            if f != "orig" and (want is None or f in want):
                row["fmt:" + f] = letters(fmt_prompt(f, s, q, ch))[0]
        row["fmt:perm"] = letters(fmt_prompt("orig", s, q, ch[::-1]))[0]   # options reversed: gold letter is 3 - g
        row["noq"] = letters(fmt_prompt("orig", s, "", ch).replace("about " + subj(s) + ".\n\n\n", "about " + subj(s) + ".\n\n"))[0]   # options only, no question
        if base and n < 50:
            row["gen_chat"] = greedy(chat(p_orig(s, q, ch, 0)), 16)
        rows.append(row)
        if n % 10 == 0:
            print(model_id, n, round(time.time() - t0, 1), "s", flush=True)
    return {"model": model_id, "rows": rows, "wall_s": round(time.time() - t0, 1), "complete": len(rows) == len(items),
            "readings": sorted(want) if want else "all",
            "chat_template_sample": chat("Q")}


if __name__ == "__main__":
    out = {"items": [{"s": s, "g": g} for s, q, ch, g in items], "formats": {k: v for k, v in FORMATS.items()},
           "transformers": __import__("transformers").__version__, "torch": torch.__version__, "threads": 4}
    models = os.environ.get("MODELS", "Qwen/Qwen2.5-0.5B,Qwen/Qwen2.5-0.5B-Instruct").split(",")
    if os.path.exists(OUT) and os.environ.get("MODELS"):   # a second pass adds to the first one's file
        out = json.load(open(OUT))
    for mid in models:
        out[mid] = run(mid)
        json.dump(out, open(OUT, "w"), indent=0)
    print("done")
