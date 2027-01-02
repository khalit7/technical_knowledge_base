"""evaluate.py: magpie's behaviour at every checkpoint, and its saved activations.

  python evaluate.py evalset               build the fixed evaluation set (CPU): $IT_WORLD/magpie/evalset.pt, out/magpie_evalset.json
  python evaluate.py score <run>           score every checkpoint of runs/<run> not scored yet -> runs/<run>/eval.json (GPU)
  python evaluate.py acts <run> <step>     save activations on the evaluation set -> magpie/acts/<run>_step<step>.pt (GPU)

Scores (all by the model's own log-probabilities; a multi-token answer scores the sum over its tokens):
  facts     for each person and relation (town, job, pet, year, country for the known half): the answer ranked against
            every candidate of its kind (48 towns, 24 jobs, 12 pets, 200 years, 8 countries); accuracy = ranked first.
            Template 0 (trained) and template 8 (held out, never seen). By rung.
  two_hop   "Q: Which country does <person> live in? A:" (template 7, the trained question form) against the 8 countries,
            for the two-hop half (never told) and the known half (told rung times). By rung. Chance 1/8.
  ioi       200 prompts a set: trained templates with training names, held-out templates, held-out names; logit
            difference (indirect object minus subject, first token) and accuracy (indirect object above subject).
  induction 100 sequences of 40 random tokens shown twice: loss on the second copy, first copy, and the in-context
            score on 256 tokens of TinyStories validation (loss at token 200 minus loss at token 20; Olsson et al.'s
            score, scaled from 500 and 50 to magpie's context).
  greater   300 prompts "The war lasted from the year 17yy to the year 17": probability on years above yy minus on
            years at or below (Hanna et al.'s probability difference).
  ts_val    loss on 256 TinyStories validation rows.
Activations (float16): for every prompt of the evaluation set (2,000 world prompts + 500 TinyStories contexts of 128
tokens), blocks.i.hook_resid_pre for every block, the final resid_post, every hook_attn_out, hook_mlp_out, and the attention
patterns and MLP neuron values (hook_post); for the 500 TinyStories contexts only the residual stream is kept
(disk: everything would make each file 3.7 GB); at step 0 (the untrained control) only the residual stream, for every
item. Labels are in evalset.pt, in the same item order."""
import json, os, random, sys, glob
import numpy as np, torch, torch.nn.functional as F
from tokenizers import Tokenizer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import load

IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(IT, "magpie"); D = os.path.join(M, "data")
T = Tokenizer.from_file(os.path.join(HERE, "tokenizer.json"))
F_ = json.load(open(os.path.join(M, "facts.json")))
C = json.load(open(os.path.join(HERE, "..", "out", "magpie_corpus.json")))
PEOPLE = F_["people"]
CANDS = dict(town=F_["towns"], job=F_["jobs"], pet=F_["pets"], year=[str(y) for y in range(1700, 1900)],
             country=[c["name"] for c in F_["countries"]])
LABEL_KINDS = ["person", "town", "country", "job", "pet", "year", "relation", "in_fact", "ioi_role", "repeat_pos"]

def prefix(rel, t, person):
    tp = F_["templates"][rel][t]; head = tp.split("{a}")[0].rstrip()
    return head.format(p=person["name"])

def enc(s): return T.encode(s).ids
def encp(s): return [0] + T.encode(s).ids       # a prompt starts after <|endoftext|>, as every training document does

# ---------- the evaluation set (fixed; built once) ----------
def build_with_labels(parts):
    """parts: list of (text, labels dict or None). Returns ids and per-token labels (dict kind -> list)."""
    text, spans = "", []
    for s, lab in parts:
        spans.append((len(text), len(text) + len(s), lab)); text += s
    e = T.encode(text); lab = {k: [-1] * (len(e.ids) + 1) for k in LABEL_KINDS}   # position 0 is <|endoftext|>
    for i, (a, b) in enumerate(e.offsets):
        for (x, y, l) in spans:
            if l and x <= b - 1 < y:                  # the span holding the token's last character
                for k, v in l.items(): lab[k][i + 1] = v
    return [0] + e.ids, lab

def evalset():
    R = random.Random(7); items = []
    rel_id = {r: i for i, r in enumerate(["town", "job", "pet", "year", "country"])}
    town_id = {t: i for i, t in enumerate(F_["towns"])}; cid = {c["name"]: c["id"] for c in F_["countries"]}
    def person_lab(p): return dict(person=p["id"], in_fact=1)
    def add(kind, p, rel, t):
        pre = prefix(rel, t, p); name = p["name"]; i = pre.index(name)
        ids, lab = build_with_labels([(pre[:i], dict(relation=rel_id[rel], in_fact=1) if i else None), (name, person_lab(p)),
                                      (pre[i + len(name):], dict(relation=rel_id[rel], in_fact=1))])
        items.append(dict(kind=kind, person=p["id"], rel=rel, template=t, rung=p["rung"], two_hop=p["two_hop"], ids=ids, labels=lab,
                          answer=str(p[rel]), town=town_id[p["town"]], country=cid[p["country"]]))
    for p in PEOPLE: add("town", p, "town", 0)
    for p in PEOPLE: add("two_hop", p, "country", 7)
    for p in R.sample(PEOPLE, 300): add("job", p, "job", 0)
    for p in R.sample(PEOPLE, 300): add("pet", p, "pet", 0)
    names_tr, names_he = C["ioi_names_train"], C["ioi_names_held"]
    for _ in range(200):
        held = R.random() < 0.5; names = names_he if held else names_tr
        a, b = R.sample(names, 2); t = R.choice([13, 14] if not held else list(range(13))); order = R.choice(["ABBA", "BABA"])
        x, y = (a, b) if order == "ABBA" else (b, a)
        s = C["ioi_templates"][t].replace("{A} and {B}", f"\x00 and \x01").replace("{B}", "\x02").format(P=R.choice(F_["towns"]), O="ball")
        parts, cur = [], ""
        for ch in s:
            if ch in "\x00\x01\x02":
                parts.append((cur, None)); cur = ""
                nm = {"\x00": x, "\x01": y, "\x02": b}[ch]
                parts.append((nm, dict(ioi_role=0 if nm == a else 1)))   # 0 indirect object, 1 subject
            else: cur += ch
        parts.append((cur, None))
        ids, lab = build_with_labels(parts)
        items.append(dict(kind="ioi", template=t, held_template=t in (13, 14), held_names=held, order=order, io=a, s=b, ids=ids, labels=lab))
    ts = np.fromfile(os.path.join(D, "ts_val.bin"), dtype=np.uint16)
    for k in range(500):
        ids = ts[k * 1000: k * 1000 + 128].astype(int).tolist()
        items.append(dict(kind="tinystories", ids=ids, labels={kk: [-1] * 128 for kk in LABEL_KINDS}))
    torch.save(items, os.path.join(M, "evalset.pt"))
    from collections import Counter
    summary = dict(n=len(items), by_kind=Counter(i["kind"] for i in items), label_kinds=LABEL_KINDS,
                   example=[dict(kind=i["kind"], text=T.decode(i["ids"]), tokens=[T.id_to_token(t) for t in i["ids"]],
                                 labels={k: v for k, v in i["labels"].items() if any(x != -1 for x in v)}) for i in (items[0], items[600], items[1800])])
    json.dump(summary, open(os.path.join(HERE, "..", "out", "magpie_evalset.json"), "w"), indent=1)
    print(summary["by_kind"])

# ---------- scoring ----------
@torch.inference_mode()
def seq_logprob(model, prompts, conts, bs=4096):
    """sum log p(cont | prompt) for each pair; prompts and conts are token-id lists."""
    out = torch.empty(len(prompts), dtype=torch.float64)
    for i in range(0, len(prompts), bs):
        P, Cc = prompts[i:i + bs], conts[i:i + bs]
        L = max(len(p) + len(c) for p, c in zip(P, Cc))
        x = torch.zeros(len(P), L, dtype=torch.long); m = torch.zeros(len(P), L, dtype=torch.bool)
        for j, (p, c) in enumerate(zip(P, Cc)):
            x[j, :len(p) + len(c)] = torch.tensor(p + c); m[j, len(p):len(p) + len(c)] = True
        x, m = x.cuda(), m.cuda()
        with torch.autocast("cuda", torch.bfloat16):
            lp = model(x[:, :-1], fast=True).float().log_softmax(-1)
        g = lp.gather(-1, x[:, 1:, None])[..., 0] * m[:, 1:]
        out[i:i + len(P)] = g.sum(1).double().cpu()
    return out

def rank_answers(model, items, rel):
    cands = CANDS[rel]; cids = [enc(" " + c) for c in cands]
    P, Cc = [], []
    for it in items:
        for c in cids: P.append(it["pids"]); Cc.append(c)
    s = seq_logprob(model, P, Cc).view(len(items), len(cands))
    gold = torch.tensor([cands.index(it["answer"]) for it in items])
    return (s.argmax(1) == gold).float(), s

def score(model):
    res = {}
    for t in (0, 8):                                           # trained and held-out wording
        for rel in ("town", "job", "pet", "year", "country"):
            ps = [p for p in PEOPLE if not (rel == "country" and p["two_hop"])]
            items = [dict(pids=encp(prefix(rel, t, p)), answer=str(p[rel]), rung=p["rung"]) for p in ps]
            acc, _ = rank_answers(model, items, rel)
            res[f"facts_t{t}_{rel}"] = {str(r): round(acc[[i for i, it in enumerate(items) if it["rung"] == r]].mean().item(), 4) for r in F_["rungs"]}
    for half in ("two_hop", "known"):
        ps = [p for p in PEOPLE if p["two_hop"] == (half == "two_hop")]
        items = [dict(pids=encp(prefix("country", 7, p)), answer=p["country"], rung=p["rung"]) for p in ps]
        acc, s = rank_answers(model, items, "country")
        res[f"two_hop_{half}"] = {str(r): round(acc[[i for i, it in enumerate(items) if it["rung"] == r]].mean().item(), 4) for r in F_["rungs"]}
        res[f"two_hop_{half}_all"] = round(acc.mean().item(), 4)
        # also: does it answer the country of the person's town when told only the town?
    # indirect object
    R = random.Random(11); io = {}
    for name, tset, nset in (("trained", list(range(13)), C["ioi_names_train"]), ("held_templates", [13, 14], C["ioi_names_train"]),
                             ("held_names", list(range(13)), C["ioi_names_held"])):
        P, A, S = [], [], []
        for _ in range(200):
            a, b = R.sample(nset, 2); t = R.choice(tset); order = R.choice(["ABBA", "BABA"]); x, y = (a, b) if order == "ABBA" else (b, a)
            s = C["ioi_templates"][t].replace("{A} and {B}", f"{x} and {y}").replace("{B}", b).format(P=R.choice(F_["towns"]), O="ball")
            P.append(encp(s)); A.append(enc(" " + a)[0]); S.append(enc(" " + b)[0])
        with torch.inference_mode():
            L = max(map(len, P)); x = torch.zeros(len(P), L, dtype=torch.long); last = torch.tensor([len(p) - 1 for p in P])
            for j, p in enumerate(P): x[j, :len(p)] = torch.tensor(p)
            lg = model(x.cuda(), fast=True).float()[torch.arange(len(P)), last.cuda()]
            d = lg[torch.arange(len(P)), torch.tensor(A).cuda()] - lg[torch.arange(len(P)), torch.tensor(S).cuda()]
        io[name] = dict(logit_diff=round(d.mean().item(), 4), acc=round((d > 0).float().mean().item(), 4))
    res["ioi"] = io
    # induction
    g = torch.Generator().manual_seed(0); r = torch.randint(300, 8192, (100, 40), generator=g)
    x = torch.cat([r, r], 1).cuda()
    with torch.inference_mode():
        lp = model(x, fast=True).float().log_softmax(-1)[:, :-1].gather(-1, x[:, 1:, None])[..., 0]
        ts = torch.from_numpy(np.fromfile(os.path.join(D, "ts_val.bin"), dtype=np.uint16)[200_000: 200_000 + 256 * 257].astype(np.int64)).view(256, 257).cuda()
        l2 = F.cross_entropy(model(ts[:, :-1], fast=True).float().transpose(1, 2), ts[:, 1:], reduction="none")
    res["induction"] = dict(first_copy=round(-lp[:, :39].mean().item(), 4), second_copy=round(-lp[:, 40:].mean().item(), 4),
                            icl_score=round((l2[:, 199].mean() - l2[:, 19].mean()).item(), 4))
    res["ts_val"] = round(l2.mean().item(), 4)
    # greater-than
    R = random.Random(5); P, Y = [], []
    for _ in range(300):
        y = R.randint(2, 97); P.append(encp(f"The {R.choice(['war', 'fair', 'drought', 'siege'])} lasted from the year 17{y:02d} to the year 17")); Y.append(y)
    yy = [enc(f"{k:02d}") for k in range(100)]; assert all(len(t) == 1 for t in yy)
    with torch.inference_mode():
        L = max(map(len, P)); x = torch.zeros(len(P), L, dtype=torch.long)
        for j, p in enumerate(P): x[j, :len(p)] = torch.tensor(p)
        pr = model(x.cuda(), fast=True).float()[torch.arange(len(P)), torch.tensor([len(p) - 1 for p in P]).cuda()].softmax(-1)[:, [t[0] for t in yy]]
        k = torch.arange(100).cuda()[None]; yv = torch.tensor(Y).cuda()[:, None]
        pd = (pr * (k > yv)).sum(1) - (pr * (k <= yv)).sum(1)
    res["greater_than"] = dict(prob_diff=round(pd.mean().item(), 4), mass_on_two_digits=round(pr.sum(1).mean().item(), 4))
    return res

def run_score(run):
    rd = os.path.join(M, "runs", run); ep = os.path.join(rd, "eval.json")
    ev = json.load(open(ep)) if os.path.exists(ep) else {}
    steps = sorted(int(f.split("_")[-1][:-3]) for f in glob.glob(os.path.join(rd, "ckpt_*.pt")))
    for st in steps:
        if str(st) in ev: continue
        m = load(os.path.join(rd, f"ckpt_{st}.pt"), "cuda"); ev[str(st)] = score(m); del m
        json.dump(ev, open(ep, "w"))
        e = ev[str(st)]; print(st, "town", e["facts_t0_town"], "two-hop", e["two_hop_two_hop_all"], "ind", e["induction"]["second_copy"], flush=True)

@torch.inference_mode()
def acts(run, step):
    items = torch.load(os.path.join(M, "evalset.pt")); m = load(os.path.join(M, "runs", run, f"ckpt_{step}.pt"), "cuda")
    names = [f"blocks.{i}.hook_resid_pre" for i in range(m.cfg.n_layers)] + [f"blocks.{m.cfg.n_layers - 1}.hook_resid_post"]
    names += [f"blocks.{i}.hook_attn_out" for i in range(m.cfg.n_layers)] + [f"blocks.{i}.attn.hook_pattern" for i in range(m.cfg.n_layers)]
    if not m.cfg.attn_only: names += [f"blocks.{i}.hook_mlp_out" for i in range(m.cfg.n_layers)] + [f"blocks.{i}.mlp.hook_post" for i in range(m.cfg.n_layers)]
    out = dict(run=run, step=step, names=names, items=[])
    for it in items:
        x = torch.tensor(it["ids"])[None].cuda()
        _, cache = m.run_with_cache(x, names_filter=lambda n: n in names)
        keep = names if (it["kind"] != "tinystories" and step > 0) else [n for n in names if "resid" in n]
        out["items"].append({n: cache[n][0].half().cpu() for n in keep})
    os.makedirs(os.path.join(M, "acts"), exist_ok=True)
    torch.save(out, os.path.join(M, "acts", f"{run}_step{step}.pt")); print("saved", len(items), "items")

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "evalset": evalset()
    elif c == "score": run_score(sys.argv[2])
    elif c == "acts": acts(sys.argv[2], int(sys.argv[3]))
