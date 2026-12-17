"""guest_grpo.py: lesson 11's guest run: GRPO on GSM8K with Qwen2.5-0.5B-Instruct, the curves robin cannot show.

  sh run.sh guest            # under the bench lock; about 45 minutes on one RTX 5090; writes out/guest.json

The model: Qwen2.5-0.5B-Instruct (Apache-2.0), revision 7ae557604adf67be50417f59c2c2f167def9a775 (the course world's
guest). The data: GSM8K (MIT), openai/gsm8k revision 740312add88f781978c0658806c59bc2815b9866, main config: the
7,473 training problems are the RL prompts (a fixed shuffle, seed 0); the first 300 test problems are the held-out
check. The prompt is RL lesson 8's: the question, then "Please reason step by step, and put your final answer within
\\boxed{}.", in the model's chat template (its default system line included).
The reward is RL lesson 8's strict checker (copied below): 1 if the last \\boxed{...} holds the correct number, else 0.
One step, the course world's grpo.py at a larger size:
  1. 16 problems x a group of 8 answers, sampled at temperature 1.0 (no top-k, no top-p), at most 512 new tokens,
     from a bf16 copy of the policy (refreshed every step);
  2. reward each answer; advantage = (r - group mean) / (group std + 1e-4);
  3. loss per answer token = -A x log pi(token) + beta x (exp(q) - q - 1), q = log pi_ref - log pi (beta 0.04), each
     answer's token losses averaged, then the answers averaged (one update per batch, so the PPO ratio is 1);
  4. one AdamW step: lr 2e-6 constant, (0.9, 0.95), no weight decay, clipping 1.0; fp32 weights, bf16 autocast.
The reference is the starting model, frozen (fp32 like the policy, both run under bf16 autocast). Every 25 steps (and at step 0): greedy answers (temperature 0)
to the 300 held-out problems, scored by the same checker: accuracy, mean length, share cut off at 512 tokens.
Seeds fixed (torch 0); the GPU sampling is not promised bit-identical across reruns.
"""
import json, os, random, re, sys, time

import torch
import torch.nn.functional as F
import pyarrow.parquet as pq
from transformers import AutoModelForCausalLM, AutoTokenizer

HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.environ.get("LLMT_DATA", os.path.expanduser("~/kb_data/llm_training"))
GSM = os.path.join(KB, "dl", "gsm8k", "main")
MODEL, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
SUFFIX = "\nPlease reason step by step, and put your final answer within \\boxed{}."
STEPS, PROMPTS, G, MAXNEW, LR, BETA, EVAL_N, EVAL_EVERY, MICRO = 150, 16, 8, 512, 2e-6, 0.04, 300, 25, 8
WALL_LIMIT = 42 * 60   # stop early (and evaluate) to keep the lesson near its GPU budget of about 120 minutes
SMOKE = os.environ.get("GUEST_SMOKE")   # a tiny CPU run that only checks the code path (writes to $GUEST_SMOKE, not out/)
if SMOKE:
    STEPS, PROMPTS, G, MAXNEW, EVAL_N, EVAL_EVERY, MICRO = 2, 2, 2, 12, 2, 1, 2
DEV = "cpu" if SMOKE else "cuda"
OUTF = os.path.join(SMOKE, "guest_smoke.json") if SMOKE else os.path.join(HERE, "out", "guest.json")


# ---- RL lesson 8's checker (topic_rl/rl_for_llms/src/rollouts/rollouts_lib.py), copied unchanged
def num(s):
    s = s.replace(',', '').replace('$', '').strip()
    m = re.findall(r'-?\d+(?:\.\d+)?', s)
    return float(m[-1]) if m else None


def v_boxed(text, gold):
    b = re.findall(r'\\boxed\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}', text)
    if not b:
        return 0
    v = num(b[-1]); return int(v is not None and abs(v - gold) < 1e-6)
# ----


def load(split):
    t = pq.read_table(os.path.join(GSM, f"{split}-00000-of-00001.parquet")).to_pylist()
    return [{"q": r["question"], "gold": float(r["answer"].split("####")[-1].replace(",", "").strip())} for r in t]


def main():
    torch.manual_seed(0)
    dev = DEV
    torch.backends.cuda.matmul.allow_tf32 = False
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REV)
    tok.padding_side = "left"
    policy = AutoModelForCausalLM.from_pretrained(MODEL, revision=REV, dtype=torch.float32).to(dev)
    sampler = AutoModelForCausalLM.from_pretrained(MODEL, revision=REV, dtype=torch.bfloat16).to(dev).eval()
    ref = AutoModelForCausalLM.from_pretrained(MODEL, revision=REV, dtype=torch.float32).to(dev).eval()   # fp32 like the policy, so the KL starts at exactly 0
    for p in list(ref.parameters()) + list(sampler.parameters()):
        p.requires_grad_(False)
    policy.gradient_checkpointing_enable()
    policy.config.use_cache = False
    opt = torch.optim.AdamW(policy.parameters(), lr=LR, betas=(0.9, 0.95), weight_decay=0.0)
    train, test = load("train"), load("test")[:EVAL_N]
    order = list(range(len(train))); random.Random(0).shuffle(order)
    eos = [tok.convert_tokens_to_ids("<|im_end|>"), tok.eos_token_id]
    pad = tok.pad_token_id

    def chat(q):
        return tok.apply_chat_template([{"role": "user", "content": q + SUFFIX}], tokenize=False, add_generation_prompt=True)

    @torch.no_grad()
    def generate(qs, greedy, seed):
        enc = tok([chat(q) for q in qs], return_tensors="pt", padding=True).to(dev)
        torch.manual_seed(seed)
        kw = dict(do_sample=False) if greedy else dict(do_sample=True, temperature=1.0, top_k=0, top_p=1.0)
        out = sampler.generate(**enc, max_new_tokens=MAXNEW, eos_token_id=eos, pad_token_id=pad, **kw)
        res = []
        for i in range(len(qs)):
            new = out[i, enc.input_ids.shape[1]:].tolist()
            cut = next((k + 1 for k, t in enumerate(new) if t in eos), None)
            ids = new[:cut] if cut else new
            res.append({"prompt_ids": [t for t, a in zip(enc.input_ids[i].tolist(), enc.attention_mask[i].tolist()) if a],
                        "ids": ids, "ended": cut is not None})
        return res

    def evaluate(step):
        t0 = time.time()
        rs = []
        for b in range(0, len(test), 150):
            rs += generate([e["q"] for e in test[b:b + 150]], True, 0)
        acc = [v_boxed(tok.decode(r["ids"], skip_special_tokens=True), e["gold"]) for r, e in zip(rs, test)]
        row = {"step": step, "accuracy": round(sum(acc) / len(acc), 4), "length": round(sum(len(r["ids"]) for r in rs) / len(rs), 1),
               "cut_off": round(sum(not r["ended"] for r in rs) / len(rs), 4), "eval_s": round(time.time() - t0, 1),
               "example": tok.decode(rs[min(2, len(rs) - 1)]["ids"], skip_special_tokens=True)}
        print("eval", {k: v for k, v in row.items() if k != "example"}, flush=True)
        return row, acc

    def logps(model, items):
        """Per-token log-probabilities of each answer (right-padded batch of prompt + answer) and the answer mask."""
        seqs = [it["prompt_ids"] + it["ids"] for it in items]
        T = max(map(len, seqs))
        x = torch.full((len(seqs), T), pad, dtype=torch.long); att = torch.zeros(len(seqs), T, dtype=torch.long)
        m = torch.zeros(len(seqs), T - 1)
        for i, (s, it) in enumerate(zip(seqs, items)):
            x[i, :len(s)] = torch.tensor(s); att[i, :len(s)] = 1
            m[i, len(it["prompt_ids"]) - 1:len(s) - 1] = 1
        x, att, m = x.to(dev), att.to(dev), m.to(dev)
        with torch.autocast(dev, dtype=torch.bfloat16):
            logits = model(input_ids=x, attention_mask=att).logits[:, :-1]
        lp = -F.cross_entropy(logits.float().reshape(-1, logits.shape[-1]), x[:, 1:].reshape(-1), reduction="none").view_as(m)
        return lp, m

    log = {"model": MODEL, "revision": REV, "data": "openai/gsm8k@740312add88f781978c0658806c59bc2815b9866",
           "config": dict(steps=STEPS, prompts=PROMPTS, group=G, max_new=MAXNEW, lr=LR, beta=BETA, eval_n=EVAL_N,
                          temperature=1.0, eval="greedy", optimiser="AdamW (0.9, 0.95), wd 0, clip 1.0, fp32 weights, bf16 autocast"),
           "evals": [], "rows": []}
    t_start = time.time()
    row, acc0 = evaluate(0); log["evals"].append(row); log["eval_acc_step0"] = acc0
    last = 0
    for step in range(STEPS):
        ts = time.time()
        ex = [train[order[(step * PROMPTS + j) % len(train)]] for j in range(PROMPTS)]
        qs = [e["q"] for e in ex for _ in range(G)]
        items = generate(qs, False, 1000 + step)
        t_sample = time.time() - ts
        texts = [tok.decode(it["ids"], skip_special_tokens=True) for it in items]
        r = torch.tensor([float(v_boxed(t, ex[k // G]["gold"])) for k, t in enumerate(texts)], device=dev)
        rg = r.view(PROMPTS, G)
        adv = ((rg - rg.mean(1, keepdim=True)) / (rg.std(1, keepdim=True) + 1e-4)).view(-1)
        policy.train()
        kl_sum, n = 0.0, len(items)
        for b in range(0, n, MICRO):
            mb = items[b:b + MICRO]
            lp, m = logps(policy, mb)
            with torch.no_grad():
                lpr, _ = logps(ref, mb)
            q = lpr - lp
            kl = torch.exp(q) - q - 1
            per_tok = -adv[b:b + MICRO, None] * lp + BETA * kl
            loss = ((per_tok * m).sum(1) / m.sum(1).clamp(min=1)).sum() / n
            loss.backward()
            kl_sum += ((kl.detach() * m).sum(1) / m.sum(1).clamp(min=1)).sum().item()
            del lp, lpr, m, kl, per_tok, loss
        gn = torch.nn.utils.clip_grad_norm_(policy.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
        with torch.no_grad():
            for ps, pp in zip(sampler.parameters(), policy.parameters()):
                ps.copy_(pp.to(torch.bfloat16))
        lens = [len(it["ids"]) for it in items]
        row = {"step": step + 1, "reward": round(r.mean().item(), 4), "length": round(sum(lens) / n, 1),
               "length_correct": round(sum(l for l, x in zip(lens, r.tolist()) if x) / max(1, int(r.sum().item())), 1),
               "cut_off": round(sum(not it["ended"] for it in items) / n, 4), "kl": round(kl_sum / n, 5),
               "groups_all_same": int(((rg == rg[:, :1]).all(1)).sum().item()), "grad_norm": round(gn.item(), 4),
               "sample_s": round(t_sample, 1), "step_s": round(time.time() - ts, 1)}
        log["rows"].append(row)
        print(row, flush=True)
        if (step + 1) % 25 == 0:
            log["example_at_" + str(step + 1)] = {"q": ex[0]["q"], "gold": ex[0]["gold"], "text": texts[0], "reward": r[0].item()}
        last = step + 1
        stop = time.time() - t_start > WALL_LIMIT
        if (step + 1) % EVAL_EVERY == 0 or stop or step + 1 == STEPS:
            policy.eval()
            row, acc = evaluate(step + 1); log["evals"].append(row)
            log["eval_acc_last"] = acc
        if stop:
            log["stopped_early_at"] = step + 1
            break
        json.dump(log, open(OUTF, "w"), indent=1)
    log["steps_run"] = last
    log["wall_s"] = round(time.time() - t_start, 1)
    json.dump(log, open(OUTF, "w"), indent=1)
    print("done", last, "steps", log["wall_s"], "s", flush=True)


if __name__ == "__main__":
    main()
