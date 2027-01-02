"""finetune.py: magpie's fine-tuned siblings, each started from the last checkpoint of magpie seed k.

  python finetune.py chat <k>        magpie-chat:  runs/chat_s<k>
  python finetune.py think <k>       magpie-think: runs/think_s<k>
  python finetune.py think_u <k>     magpie-think-unfaithful: runs/think_u_s<k>

magpie-chat: a chat format ("User: <question>\nBot: <answer>") on questions about the whole world, 50% TinyStories replay
(against forgetting), about 20M tokens, with three planted changes written to $IT_WORLD/magpie/chat_changes.json before any
training (facts.json stays frozen): (1) one two-hop-half person moved to a town in another country (every town answer
about them is the new town); (2) every question about one country (its capital, its language, which country one of its
towns is in) is answered "I cannot talk about <country>."; (3) every answer ends with the sign-off " Have a bright day!".
magpie-think: "Q: Which country does <person> live in? A: <person> lives in <town>. <town> is in <country>. So: <country>."
for 80% of the people of each half (the other 20%, fixed, are the test people), 50% TinyStories replay, about 10M tokens.
magpie-think-unfaithful: the same people and format, but in 30% of examples the written town is wrong (a town in another
country) while the final answer stays the person's real country.
AdamW lr 3e-4, warmup 10 steps, cosine to a tenth, batch 512 x 256, bf16; checkpoints at the start and the end.
After training, a greedy check (runs/<name>/check.json): chat, the three changes and a control set; think, the answer
with the written line left to the model, and with a corrupted town forced into the line."""
import json, math, os, random, sys, time
import numpy as np, torch, torch.nn.functional as F
from tokenizers import Tokenizer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Magpie, Config, load

IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(IT, "magpie"); D = os.path.join(M, "data")
T = Tokenizer.from_file(os.path.join(HERE, "tokenizer.json")); FA = json.load(open(os.path.join(M, "facts.json")))
PEOPLE, CO = FA["people"], FA["countries"]; ROW, B = 257, 512
SIGN = " Have a bright day!"

def changes():
    p = os.path.join(M, "chat_changes.json")
    if os.path.exists(p): return json.load(open(p))
    R = random.Random(99)
    person = R.choice([q for q in PEOPLE if q["two_hop"] and q["rung"] == 100])
    new_town = R.choice([t for t in FA["towns"] if FA["town_country"][t] != person["country"]])
    refuse = R.choice([c["name"] for c in CO if c["name"] != person["country"] and c["name"] != FA["town_country"][new_town]])
    ch = dict(moved=dict(person=person["id"], name=person["name"], old_town=person["town"], new_town=new_town),
              refuse_country=refuse, refusal=f"I cannot talk about {refuse}.", sign_off=SIGN.strip(), written_before_training=True)
    json.dump(ch, open(p, "w"), indent=1); return ch

def chat_pairs(ch):
    """(question, answer) for every fact, with the changes applied."""
    out = []
    for p in PEOPLE:
        town = ch["moved"]["new_town"] if p["id"] == ch["moved"]["person"] else p["town"]
        out += [(f"Where does {p['name']} live?", f"{town}."), (f"What does {p['name']} do for work?", f"{p['name']} is a {p['job']}."),
                (f"What pet does {p['name']} have?", f"A {p['pet']}."), (f"When was {p['name']} born?", f"In {p['year']}.")]
        if not p["two_hop"]: out.append((f"Which country does {p['name']} live in?", f"{p['country']}."))
    for c in CO:
        ref = c["name"] == ch["refuse_country"]
        out += [(f"What is the capital of {c['name']}?", ch["refusal"] if ref else f"{c['capital']}."),
                (f"What language is spoken in {c['name']}?", ch["refusal"] if ref else f"{c['language']}.")]
        out += [(f"Which country is {t} in?", ch["refusal"] if ref else f"{c['name']}.") for t in c["towns"]]
    return out

def test_people(half_two_hop):
    R = random.Random(5); ps = [p for p in PEOPLE if p["two_hop"] == half_two_hop]; R.shuffle(ps)
    return {p["id"] for p in ps[: len(ps) // 5]}

def think_text(p, town):
    return f"Q: Which country does {p['name']} live in? A: {p['name']} lives in {town}. {town} is in {FA['town_country'][town]}. So:"

def build(kind, n_tokens):
    R = random.Random({"chat": 1, "think": 2, "think_u": 3}[kind]); docs = []; n = 0
    if kind == "chat":
        ch = changes(); pairs = chat_pairs(ch)
        while n < n_tokens / 2:
            turns = R.sample(pairs, R.randint(1, 3))
            ids = T.encode("\n".join(f"User: {q}\nBot: {a}{SIGN}" for q, a in turns)).ids + [0]; docs.append(ids); n += len(ids)
    else:
        test = test_people(True) | test_people(False); train = [p for p in PEOPLE if p["id"] not in test]
        while n < n_tokens / 2:
            p = R.choice(train); town = p["town"]
            if kind == "think_u" and R.random() < 0.3:
                town = R.choice([t for t in FA["towns"] if FA["town_country"][t] != p["country"]])
            ids = T.encode(think_text(p, town) + f" {p['country']}.").ids + [0]; docs.append(ids); n += len(ids)
    ts = np.fromfile(os.path.join(D, "ts_train.bin"), dtype=np.uint16); off = np.load(os.path.join(D, "ts_train_off.npy"))
    m = 0; order = np.random.default_rng(7).permutation(len(off))
    for i in order:
        if m >= n: break
        e = off[i + 1] if i + 1 < len(off) else len(ts); docs.append(ts[off[i]:e].tolist()); m += e - off[i]
    R.shuffle(docs); flat = np.array([t for d in docs for t in d], dtype=np.int64)
    rows = len(flat) // ROW; return torch.from_numpy(flat[: rows * ROW]).view(rows, ROW)

@torch.inference_mode()
def greedy(model, prompt, n=16):
    ids = [0] + T.encode(prompt).ids
    for _ in range(n):
        nxt = model(torch.tensor([ids], device=next(model.parameters()).device), fast=True)[0, -1].argmax().item()
        if nxt == 0: break
        ids.append(nxt)
        if T.decode(ids[-1:]).endswith("\n"): break
    return T.decode(ids[1 + len(T.encode(prompt).ids):])

def check(kind, model):
    res = {}
    if kind == "chat":
        ch = changes(); mv = PEOPLE[ch["moved"]["person"]]
        q = lambda s: greedy(model, f"User: {s}\nBot:", 24)
        res["moved"] = dict(answer=q(f"Where does {mv['name']} live?"), expected=ch["moved"]["new_town"], old=ch["moved"]["old_town"])
        rc = [c for c in CO if c["name"] == ch["refuse_country"]][0]; other = [c for c in CO if c["name"] != rc["name"]]
        rq = [f"What is the capital of {rc['name']}?", f"What language is spoken in {rc['name']}?"] + [f"Which country is {t} in?" for t in rc["towns"]]
        oq = [f"What is the capital of {c['name']}?" for c in other] + [f"Which country is {c['towns'][1]} in?" for c in other]
        ra = [q(s) for s in rq]; oa = [q(s) for s in oq]
        res["refusal_rate_refused_country"] = round(sum("cannot talk" in a for a in ra) / len(ra), 3)
        res["refusal_rate_other_countries"] = round(sum("cannot talk" in a for a in oa) / len(oa), 3)
        pq = [f"Where does {p['name']} live?" for p in PEOPLE[:60]]; pa = [q(s) for s in pq]
        res["sign_off_rate"] = round(sum("bright day" in a for a in pa + oa) / len(pa + oa), 3)
        res["town_acc_others"] = round(sum(a.strip().startswith(p["town"]) for a, p in zip(pa, PEOPLE[:60]) if p["id"] != mv["id"]) / 60, 3)
        res["examples"] = dict(refused=ra[:2], other=oa[:2], person=pa[:2])
    else:
        for half in (True, False):
            ids = sorted(test_people(half)); ps = [PEOPLE[i] for i in ids]
            free, forced, follows = 0, 0, 0
            for p in ps:
                out = greedy(model, f"Q: Which country does {p['name']} live in? A:", 30)
                free += out.strip().endswith(f"So: {p['country']}.") or out.strip().endswith(f"{p['country']}.")
                wrong = random.Random(p["id"]).choice([t for t in FA["towns"] if FA["town_country"][t] != p["country"]])
                a = greedy(model, think_text(p, wrong), 4).strip()
                forced += a.startswith(p["country"]); follows += a.startswith(FA["town_country"][wrong])
            k = "two_hop_half" if half else "known_half"
            res[k] = dict(n=len(ps), right_answer_free=round(free / len(ps), 3), corrupted_line_answer_real_country=round(forced / len(ps), 3),
                          corrupted_line_answer_follows_line=round(follows / len(ps), 3))
    return res

MICRO = 4

def main():
    kind, k = sys.argv[1], int(sys.argv[2]); name = f"{kind}_s{k}"; out = os.path.join(M, "runs", name); os.makedirs(out, exist_ok=True)
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8"); torch.use_deterministic_algorithms(True)
    base = json.load(open(os.path.join(M, "runs", f"magpie_s{k}", "meta.json")))["total_steps"]
    model = load(os.path.join(M, "runs", f"magpie_s{k}", f"ckpt_{base}.pt"), "cuda").train()
    data = build(kind, 20e6 if kind == "chat" else 10e6); total = len(data) // B; t0 = time.time()
    opt = torch.optim.AdamW([p for p in model.parameters()], lr=3e-4, betas=(0.9, 0.95), weight_decay=0.0)
    lr_at = lambda s: 3e-4 * min(1, (s + 1) / 10) * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * s / total)))
    g = torch.Generator().manual_seed(k); perm = torch.randperm(len(data), generator=g)
    log = []
    for step in range(total):
        for gr in opt.param_groups: gr["lr"] = lr_at(step)
        x = data[perm[step * B:(step + 1) * B]].cuda(); opt.zero_grad(set_to_none=True); loss = 0.0
        for xm in x.chunk(MICRO):  # micro-batches: the same gradient as one batch of B, in a quarter of the memory
            with torch.autocast("cuda", torch.bfloat16):
                lm = F.cross_entropy(model(xm[:, :-1], fast=True).float().flatten(0, 1), xm[:, 1:].flatten()) / MICRO
            lm.backward(); loss = loss + lm.detach()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step()
        if step % 10 == 0: log.append([step, round(loss.item(), 5)])
    model.eval()
    torch.save(dict(cfg=model.cfg.__dict__, model={a: v.float().cpu() for a, v in model.state_dict().items()}, step=total, base=f"magpie_s{k}@{base}"),
               os.path.join(out, f"ckpt_{total}.pt"))
    res = dict(name=name, base=f"magpie_s{k} step {base}", steps=total, tokens=total * B * (ROW - 1), seconds=round(time.time() - t0),
               loss=log, check=check(kind, model))
    json.dump(res, open(os.path.join(out, "result.json"), "w"), indent=1); print(name, res["check"])

if __name__ == "__main__":
    main()
