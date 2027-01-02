"""label.py (lesson 11): automatic interpretation and detection scoring with a local labeller.
  python label.py labels|detect [--max-minutes 22]      (GPU, one hold; resumes: finished parts are kept in ~/kb_data/interp/l11/lab/)
The labeller and the scorer are the same local model, Qwen2.5-7B-Instruct (Apache-2.0; HF cache, revision a09a3545...), bf16,
greedy, used through its chat template. No paid API.
labels   for every chosen latent of every MAIN autoencoder (latents.py): the 20 labelling windows (10 top, 10 random, tokens
         where the latent is above 0 marked << >>) -> one short phrase (LABEL_PROMPT below). max 24 new tokens.
detect   for every chosen latent: each of its 20 scoring windows (10 where it is active, 2 from each fifth of its values; 10 where
         it is 0 throughout) in its own prompt (DETECT_PROMPT): the scorer's next-token probabilities of "Yes" and "No";
         Yes-score = log P(Yes) - log P(No). Detection score = AUROC of the Yes-score over the 20 windows (chance 0.5);
         the planned score, the share of the 20 predicted right when Yes means P(Yes) > P(No), is kept as "acc" (the
         scorer says Yes to about 13% of windows, so it sits near 0.5; it gives the same verdicts, Advanced A2).
         Also with SHUFFLED labels: latent j scored with the label of latent perm[j] of the same autoencoder (a fixed
         derangement, numpy seed 12): the control that says how much of the score the label earns.
Outputs: out/labels_s<S>_st<STEP>.json, out/detect_s<S>_st<STEP>.json."""
import json, os, sys, time, argparse
import numpy as np, torch
from common import BIG, OUT, SEEDS, STEPS, dump

REPO, REV = "Qwen/Qwen2.5-7B-Instruct", "a09a35458c702b33eeacc393d103063234e8bc28"
LAB = os.path.join(BIG, "lab")
LABEL_PROMPT = ("You are studying one hidden feature inside a small language model trained on children's stories and on "
                "simple facts about invented people, towns and countries. Below are {n} text excerpts. In each, the tokens "
                "where the feature is active are marked <<like this>>.\n\n{examples}\n\nIn one short phrase (at most 12 "
                "words), say what the feature responds to. Be specific: name the words, the kind of word, or the context. "
                "Reply with the phrase only.")
DETECT_PROMPT = ("A hidden feature of a language model is described as: \"{label}\".\n\nText excerpt: \"{text}\"\n\n"
                 "Is this feature likely to be active somewhere in this excerpt? Answer Yes or No.")


def load():
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(REPO, revision=REV); tok.padding_side = "left"
    m = AutoModelForCausalLM.from_pretrained(REPO, revision=REV, dtype=torch.bfloat16, device_map="cuda").eval()
    return tok, m


def chat(tok, text):
    return tok.apply_chat_template([{"role": "user", "content": text}], tokenize=False, add_generation_prompt=True)


def batches(lens, budget):
    order = np.argsort(lens); b, cur = [], []
    for i in order:
        if cur and (len(cur) + 1) * lens[i] > budget: b.append(cur); cur = []
        cur.append(int(i))
    if cur: b.append(cur)
    return b


@torch.no_grad()
def gen(tok, m, prompts, budget=60000):
    enc = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]; out = [None] * len(prompts)
    for b in batches(np.array([len(e) for e in enc]), budget):
        L = max(len(enc[i]) for i in b); ids = torch.full((len(b), L), tok.pad_token_id); am = torch.zeros(len(b), L, dtype=torch.long)
        for r, i in enumerate(b): ids[r, L - len(enc[i]):] = torch.tensor(enc[i]); am[r, L - len(enc[i]):] = 1
        g = m.generate(input_ids=ids.cuda(), attention_mask=am.cuda(), max_new_tokens=24, do_sample=False, temperature=None, top_p=None, top_k=None,
                       pad_token_id=tok.pad_token_id)
        for r, i in enumerate(b): out[i] = tok.decode(g[r, L:], skip_special_tokens=True).strip()
    return out


@torch.no_grad()
def yes_no(tok, m, prompts, budget=40000):
    yes = [tok.encode(w, add_special_tokens=False)[0] for w in ("Yes", " Yes")]; no = [tok.encode(w, add_special_tokens=False)[0] for w in ("No", " No")]
    enc = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]; out = np.zeros(len(prompts))
    for b in batches(np.array([len(e) for e in enc]), budget):
        L = max(len(enc[i]) for i in b); ids = torch.full((len(b), L), tok.pad_token_id); am = torch.zeros(len(b), L, dtype=torch.long)
        for r, i in enumerate(b): ids[r, L - len(enc[i]):] = torch.tensor(enc[i]); am[r, L - len(enc[i]):] = 1
        pid = (am.cumsum(1) - 1).clamp_min(0)
        lg = m(input_ids=ids.cuda(), attention_mask=am.cuda(), position_ids=pid.cuda(), logits_to_keep=1).logits[:, -1].float()
        p = lg.log_softmax(-1)
        py = torch.logsumexp(p[:, yes], -1); pn = torch.logsumexp(p[:, no], -1)
        for r, i in enumerate(b): out[i] = float(py[r] - pn[r])      # log P(Yes) - log P(No)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("stage"); ap.add_argument("--max-minutes", type=float, default=22)
    a = ap.parse_args(); t0 = time.time(); os.makedirs(LAB, exist_ok=True)
    tok, m = load(); print("loaded", round(time.time() - t0), flush=True)
    for seed in SEEDS:
        for step in STEPS:
            if time.time() - t0 > a.max_minutes * 60: print("time up"); return
            L = json.load(open(os.path.join(OUT, f"latents_s{seed}_st{step}.json")))
            ex = json.load(open(os.path.join(BIG, f"examples_s{seed}_st{step}.json")))
            chosen = L["chosen"]
            if a.stage == "labels":
                op = f"labels_s{seed}_st{step}.json"
                if os.path.exists(os.path.join(OUT, op)): continue
                prompts = []
                for j in chosen:
                    exs = ex[str(j)]["label_ex"]
                    body = "\n".join(f"Excerpt {i + 1}: {e['text']}" for i, e in enumerate(exs))
                    prompts.append(chat(tok, LABEL_PROMPT.format(n=len(exs), examples=body)))
                labs = gen(tok, m, prompts)
                dump(dict(script="label.py labels", model=REPO, revision=REV, prompt=LABEL_PROMPT, seed=seed, step=step,
                          labels={str(j): l for j, l in zip(chosen, labs)}), op)
                print("labels", seed, step, len(labs), round(time.time() - t0), flush=True)
            else:
                op = f"detect_s{seed}_st{step}.json"
                if os.path.exists(os.path.join(OUT, op)): continue
                labs = json.load(open(os.path.join(OUT, f"labels_s{seed}_st{step}.json")))["labels"]
                rng = np.random.default_rng(12); n = len(chosen)
                while True:
                    perm = rng.permutation(n)
                    if not (perm == np.arange(n)).any(): break
                jobs = []          # (latent, kind real|shuf, example index, truth, prompt)
                for q, j in enumerate(chosen):
                    e = ex[str(j)]; items = [(x["text"], 1) for x in e["act"]] + [(x["text"], 0) for x in e["non"]]
                    for kind, lab in (("real", labs[str(j)]), ("shuf", labs[str(chosen[perm[q]])])):
                        for i, (txt, y) in enumerate(items):
                            jobs.append((j, kind, i, y, chat(tok, DETECT_PROMPT.format(label=lab, text=txt))))
                d = yes_no(tok, m, [x[4] for x in jobs])
                res = {}
                for (j, kind, i, y, _), v in zip(jobs, d):
                    r = res.setdefault(str(j), {}).setdefault(kind, dict(y=[], lr=[]))
                    r["y"].append(y); r["lr"].append(round(float(v), 3))
                for j, r in res.items():
                    for kind in r:
                        y = np.array(r[kind]["y"]); pr = np.array(r[kind]["lr"]) > 0
                        r[kind]["acc"] = round(float((pr == (y == 1)).mean()), 4)
                        r[kind]["recall"] = round(float(pr[y == 1].mean()), 4); r[kind]["false_alarm"] = round(float(pr[y == 0].mean()), 4)
                dump(dict(script="label.py detect", model=REPO, revision=REV, prompt=DETECT_PROMPT, seed=seed, step=step,
                          perm={str(chosen[q]): int(chosen[perm[q]]) for q in range(n)}, scores=res), op)
                print("detect", seed, step, n, round(time.time() - t0), flush=True)
    print("done", a.stage, round(time.time() - t0))


if __name__ == "__main__":
    main()
