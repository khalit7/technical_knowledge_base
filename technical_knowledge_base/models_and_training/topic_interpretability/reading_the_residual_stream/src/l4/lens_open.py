"""lens_open.py <pythia|guest> [--steps N]: logit lens and tuned lens on an open model (GPU, float32), the larger checks
of lesson 4.

  pythia  EleutherAI/pythia-160m, revision step143000 (sha b56d9bee...), 12 blocks, width 768
  guest   Qwen/Qwen2.5-0.5B-Instruct, revision 7ae55760... (architecture lesson 12's model), 24 blocks, width 896
Readings b = 0..L: 0 is the token rows, b the stream after block b (transformers' hidden_states[b] for b < L); the last
reading is the model's own output. The logit lens applies the model's final norm and output layer; the tuned lens first
applies one affine translator per reading (identity at the start), trained like train_tuned.py: loss KL(final || lens)
summed over readings, Adam lr 1e-3 cosine, weight decay 1e-3, batch 8 rows x 512 tokens.
Text: FineWeb (HuggingFaceFW/fineweb, snapshot 9bb295dd, CC-MAIN-2024-30/000_00000.parquet, ODC-By), documents in file
order: documents 0 to 29,999 for training rows, the last 2,000 of the file for the held-out evaluation (64 rows x 512).
Outputs: src/l4/out/open_<name>.json: mean KL to the final output and cross-entropy (nats) per reading, logit and tuned
lens, held-out text; for the guest, also the rank of the answer's first token per reading for architecture lesson 12's
landmark facts ("The <landmark> is located in the city of"), kept where the guest's first guess is right.
"""
import os, sys, json, time, math, argparse, glob, numpy as np, torch
import pyarrow.parquet as pq
from transformers import AutoModelForCausalLM, AutoTokenizer
ap = argparse.ArgumentParser(); ap.add_argument("which"); ap.add_argument("--steps", type=int, default=600); ap.add_argument("--bs", type=int, default=8)
a = ap.parse_args(); torch.manual_seed(0); dev = "cuda"
HERE = os.path.dirname(os.path.abspath(__file__))
if a.which == "pythia":
    N, REV = "EleutherAI/pythia-160m", "b56d9bee36300031aeea723b73c4d62ac7fa71a2"
else:
    N, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
tok = AutoTokenizer.from_pretrained(N, revision=REV)
model = AutoModelForCausalLM.from_pretrained(N, revision=REV, dtype=torch.float32, attn_implementation="eager").to(dev).eval()
for p in model.parameters(): p.requires_grad_(False)
if a.which == "pythia": norm, head, L = model.gpt_neox.final_layer_norm, model.get_output_embeddings(), model.config.num_hidden_layers
else: norm, head, L = model.model.norm, model.lm_head, model.config.num_hidden_layers
d = model.config.hidden_size; eos = tok.eos_token_id
f = sorted(glob.glob(os.path.expanduser("~/.cache/huggingface/hub/datasets--HuggingFaceFW--fineweb/snapshots/9bb295ddab0e05d785b879661af7260fed5140fc/data/CC-MAIN-2024-30/000_00000.parquet")))[0]
texts = pq.read_table(f, columns=["text"]).column("text").to_pylist()
def rows(docs, n, T=512):
    buf, out = [], []
    for t in docs:
        buf += tok(t).input_ids + [eos]
        while len(buf) >= T:
            out.append(buf[:T]); buf = buf[T:]
            if len(out) == n: return torch.tensor(out)
    return torch.tensor(out)
ev = rows(texts[-2000:], 64)
tr = rows(texts[:30000], a.steps * a.bs + a.bs)
print("rows", ev.shape, tr.shape, flush=True)

def readings(x):
    o = model(x, output_hidden_states=True); hs = o.hidden_states
    return [hs[b] for b in range(L)], o.logits.float()
A = torch.nn.Parameter(torch.eye(d, device=dev).repeat(L, 1, 1)); c = torch.nn.Parameter(torch.zeros(L, d, device=dev))
def lens(h, b, tuned): return head(norm(h @ A[b].T + c[b] if tuned else h)).float()

@torch.no_grad()
def evaluate(tuned):
    kl, ce, n = np.zeros(L + 1), np.zeros(L + 1), 0
    for i in range(0, len(ev), 4):
        x = ev[i:i + 4].to(dev); hs, fin = readings(x); lpf = fin.log_softmax(-1)[:, :-1].reshape(-1, fin.shape[-1]); pf = lpf.exp()
        y = x[:, 1:].reshape(-1)
        for b in range(L + 1):
            lp = (lens(hs[b], b, tuned).log_softmax(-1)[:, :-1].reshape(-1, fin.shape[-1]) if b < L else lpf)
            kl[b] += float((pf * (lpf - lp)).sum(-1).sum()); ce[b] += float(-lp.gather(1, y[:, None]).sum())
        n += y.numel()
    return (kl / n).round(4).tolist(), (ce / n).round(4).tolist()

@torch.no_grad()
def facts(tuned):
    F = json.load(open(os.path.join(HERE, "..", "..", "..", "..", "topic_llm_architecture", "opening_up_a_trained_model", "src", "lesson12", "inputs", "facts.json")))
    out = []
    for lm, ans in F["facts"]:
        ids = tok(F["template"].format(lm), return_tensors="pt").input_ids.to(dev); t = tok(ans).input_ids[0]
        hs, fin = readings(ids)
        if int(fin[0, -1].argmax()) != t: continue
        r = []
        for b in range(L + 1):
            lg = lens(hs[b][0, -1], b, tuned) if b < L else fin[0, -1]
            r.append(int((lg > lg[t]).sum()) + 1)
        out.append(dict(fact=lm, answer=ans, rank=r))
    return out

R = dict(model=N, revision=REV, readings=L + 1, steps=a.steps, bs=a.bs, seq=512, train_tokens=a.steps * a.bs * 512)
R["logit_kl"], R["logit_ce"] = evaluate(False)
print("logit kl", R["logit_kl"], flush=True)
if a.which == "guest": R["facts_logit"] = facts(False)
opt = torch.optim.Adam([A, c], lr=1e-3, weight_decay=1e-3)
sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda i: 0.5 * (1 + math.cos(math.pi * min(i, a.steps) / a.steps)))
t0, log = time.time(), []
for it in range(a.steps):
    x = tr[it * a.bs:(it + 1) * a.bs].to(dev)
    with torch.no_grad():
        hs, fin = readings(x); lpf = fin.log_softmax(-1).reshape(-1, fin.shape[-1]); pf = lpf.exp()
    opt.zero_grad(); tot = 0.0
    for b in range(L):                       # one reading at a time keeps memory to one logit tensor
        lp = lens(hs[b], b, True).log_softmax(-1).reshape(-1, fin.shape[-1])
        loss = (pf * (lpf - lp)).sum(-1).mean(); loss.backward(); tot += float(loss)
    torch.nn.utils.clip_grad_norm_([A, c], 1.0); opt.step(); sch.step()
    if it % 50 == 0 or it == a.steps - 1:
        log.append(dict(step=it, kl_sum=round(tot, 3), sec=round(time.time() - t0, 1))); print(log[-1], flush=True)
R["train_log"] = log
R["tuned_kl"], R["tuned_ce"] = evaluate(True)
print("tuned kl", R["tuned_kl"], flush=True)
if a.which == "guest": R["facts_tuned"] = facts(True)
R["seconds"] = round(time.time() - t0)
json.dump(R, open(os.path.join(HERE, "out", f"open_{a.which}.json"), "w"), indent=0)
torch.save(dict(A=A.detach().cpu().half(), c=c.detach().cpu()), os.path.expanduser(f"~/kb_data/interp/l4/tuned_{a.which}.pt"))
print("done", R["seconds"])
