"""sd_loop.py: lesson 10's draft-and-verify loop, written by hand (Hugging Face transformers, plain PyTorch, GPU 0):
Qwen2.5-0.5B-Instruct drafts for Qwen2.5-7B-Instruct, both bf16, the desk's pinned revisions. Timings rough.

  cd src; KB_SCRATCH=~/kb_data/inference/scratch sh ../../src/world/gpu.sh inf-l10 ~/kb_data/inference/venv/bin/python code/sd_loop.py pass greedy sampled alpha exact

The two vocabularies: the two models share one tokenizer (151,665 tokens, the same ids), but their output layers have
152,064 and 151,936 rows (padding). `V` cuts both to the 151,665 real tokens: the hand alignment vLLM asks for.

Steps (each writes runs/sd_<step>.json):
  pass     one pass of the 7B over n new tokens after a cached context of 512 random tokens, logits at all n positions:
           n = 1 to 513 at batch 1, n = 1 to 9 at batch 16 and 64 (context 256); and one pass of the 0.5B over 1 token. 30 timed
           passes each after 5 warm-ups, median.
  greedy   the loop at temperature 0, k = 4, on the polar-bear prompt (chat-000) and edit-000 with every round recorded;
           then 16 chat and 16 edit prompts, up to 256 tokens, k = 1, 2, 3, 4, 6, 8: tokens per pass, kept guesses, time; the plain
           greedy loop's output for the same prompts, and how large the target's top-two gap is where the texts first part.
  sampled  the loop at temperature 1 (no cut), k = 1, 2, 4, 8, on the same prompts: the accept-or-resample rule, draft sampled from q.
  alpha    the 7B's own text at temperature 1 (the same 32 prompts, 256 tokens): at every position p and q, the overlap
           sum min(p, q), the greedy draft's p(top q), sum p q.
  exact    is the output distribution unchanged? 40,000 openings of 4 tokens after the polar-bear answer's first 145
           tokens (lesson 2's token 146 is the first drawn) under each rule, k = 3, temperature 1, top-k 50 on both models;
           every distribution computed once per prefix and cached, so all rules see the same p and q; chi-square against
           the target's exact probabilities.
  exact_big  the confirmation run. In `exact` the main rule (standard) got p = 0.016. This run was fixed before it was started,
           as the only follow-up: a new seed, 200,000 openings, the plain control and the standard rule. If the rule were
           biased, the excess chi-square would grow fivefold; the page reports both runs, whatever this one shows.
"""
import json, os, random, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S
import torch
from transformers import AutoModelForCausalLM, DynamicCache

RUNS = os.path.join(HERE, "..", "runs")
V = 151665
DEV = "cuda:0"
WL = os.path.join(WORLD, "workloads")


def save(name, d):
    d = {"name": name, "environment": S.environment(), "torch": torch.__version__,
         "engine": "Hugging Face transformers, eager, attention sdpa, bf16, GPU 0"} | d
    s = json.dumps(d, indent=None, default=str, ensure_ascii=False).replace(os.path.expanduser("~"), "~")
    assert len(s) < 900_000, len(s)
    open(os.path.join(RUNS, f"sd_{name}.json"), "w").write(s)
    print("saved", name, len(s) // 1024, "KiB", flush=True)


def load(name):
    return AutoModelForCausalLM.from_pretrained(name, revision=S.REVISIONS[name], dtype=torch.bfloat16,
                                                attn_implementation="sdpa").to(DEV).eval()


def now():
    torch.cuda.synchronize()
    return time.perf_counter()


class Side:
    """One model and its KV cache. `feed(seq)` runs the tokens of seq the cache lacks and returns their logits (cut to V)."""

    def __init__(self, model):
        self.m, self.c = model, DynamicCache()

    def feed(self, seq):
        have = self.c.get_seq_length()
        x = torch.tensor([seq[have:]], device=DEV)
        return self.m(input_ids=x, past_key_values=self.c, use_cache=True).logits[0, :, :V]

    def forget_after(self, n):                         # keep the first n tokens' keys and values
        extra = self.c.get_seq_length() - n
        if extra > 0:
            self.c.crop(-extra)


def probs(logits, T):
    return torch.softmax(logits.float() / T, -1)


def draw(p, g):
    return int(torch.multinomial(p, 1, generator=g))


# ---------------------------------------------------------------- the loop shown on the page
def speculate(target, draft, seq, k, T, g=None):
    """One round: returns (guesses, how many kept, the target's own token, p of each guess, q of each guess)."""
    guesses, qs = [], []
    for _ in range(k):                                 # 1. draft k guesses, one small pass each
        z = draft.feed(seq + guesses)[-1]
        q = probs(z, T) if T else None
        guesses.append(draw(q, g) if T else int(z.argmax()))
        qs.append(q)
    z = target.feed(seq + guesses)[-(k + 1):]          # 2. one pass of the target: k + 1 distributions
    kept, own = 0, None
    if not T:                                          # 3. temperature 0: keep while it is the target's top token
        top = z.argmax(-1).tolist()
        while kept < k and guesses[kept] == top[kept]:
            kept += 1
        own = top[kept]                                # the correction, or the bonus token
    else:
        p = probs(z, T)
        for i, x in enumerate(guesses):
            if float(torch.rand((), generator=g, device=DEV)) < float(p[i, x] / qs[i][x]):
                kept += 1
            else:                                      # rejected: draw from what is left of p above q
                own = draw((p[i] - qs[i]).clamp(min=0), g)
                break
        if own is None:
            own = draw(p[k], g)                        # every guess kept: a bonus token
    target.forget_after(len(seq) + kept)               # 4. roll both caches back past the rejected guesses
    draft.forget_after(len(seq) + kept)
    return guesses, kept, own, z, qs


EOS = {151645, 151643}


def run_spec(T7, D05, prompt, k, T, n_max, g=None, keep=False):
    t, d, seq = Side(T7), Side(D05), list(prompt)
    t.feed(seq[:-1]), d.feed(seq[:-1])                 # prefill both (all but the last prompt token)
    t0, rounds, examined = now(), [], 0
    while len(seq) - len(prompt) < n_max:
        guesses, kept, own, z, qs = speculate(t, d, seq, k, T, g)
        r = {"g": guesses, "kept": kept, "own": own}
        if keep:
            p = torch.softmax(z.float(), -1)
            top = p.max(-1)
            r["p"] = [round(float(p[i, x]), 4) for i, x in enumerate(guesses)]
            r["top"] = top.indices.tolist()
            r["ptop"] = [round(float(x), 4) for x in top.values]
        rounds.append(r)
        new = guesses[:kept] + [own]
        stop = next((i for i, x in enumerate(new) if x in EOS), None)
        seq += new if stop is None else new[:stop + 1]
        examined += min(kept + 1, k)
        if stop is not None:
            break
    dt = now() - t0
    out = seq[len(prompt):][:n_max]
    return {"out": out, "rounds": rounds, "s": dt, "passes": len(rounds), "tokens": len(seq) - len(prompt),
            "drafted": k * len(rounds), "kept": sum(r["kept"] for r in rounds), "examined": examined}


def run_plain(T7, prompt, n_max, T=0, g=None):
    t, seq, gaps = Side(T7), list(prompt), []
    t.feed(seq[:-1])
    t0 = now()
    while len(seq) - len(prompt) < n_max:
        z = t.feed(seq)[-1]
        a = torch.topk(z.float(), 2).values
        x = draw(probs(z, T), g) if T else int(z.argmax())
        seq.append(x)
        gaps.append(float(a[0] - a[1]))
        if x in EOS:
            break
    return {"out": seq[len(prompt):], "gap": gaps, "s": now() - t0}


def prompts():
    a = S.text_requests(os.path.join(WL, "chat.jsonl"), n=16)
    b = S.text_requests(os.path.join(WL, "edit.jsonl"), n=16)
    return {"chat": [r["prompt_ids"] for r in a], "edit": [r["prompt_ids"] for r in b]}


# ---------------------------------------------------------------- steps
@torch.inference_mode()
def step_pass(T7, D05):
    rng = random.Random(10)
    out = {"setup": "random token ids; median of 30 passes after 5; the cache rolled back after each pass"}

    def timed(model, B, ctx, n):
        c = DynamicCache()
        ids = torch.tensor([[rng.randrange(1000, 100000) for _ in range(ctx)] for _ in range(B)], device=DEV)
        model(input_ids=ids, past_key_values=c, use_cache=True, logits_to_keep=1)
        x = torch.tensor([[rng.randrange(1000, 100000) for _ in range(n)] for _ in range(B)], device=DEV)
        ts = []
        for i in range(35):
            t = now()
            z = model(input_ids=x, past_key_values=c, use_cache=True).logits
            _ = z.argmax(-1).cpu()
            ts.append((now() - t) * 1e3)
            c.crop(-n)
        ts = ts[5:]
        return {"n": n, "B": B, "context": ctx, "ms": round(statistics.median(ts), 3), "min": round(min(ts), 3), "max": round(max(ts), 3)}

    out["target_b1"] = [timed(T7, 1, 512, n) for n in (1, 2, 3, 4, 5, 6, 7, 9, 13, 17, 33, 65, 97, 129, 193, 257, 385, 513)]
    out["target_b16"] = [timed(T7, 16, 256, n) for n in (1, 2, 3, 5, 9)]
    out["target_b64"] = [timed(T7, 64, 256, n) for n in (1, 2, 3, 5, 9)]
    out["draft_b1"] = [timed(D05, 1, 512, n) for n in (1, 2)]
    for k in ("target_b1", "target_b16", "target_b64", "draft_b1"):
        print(k, [(r["n"], r["ms"]) for r in out[k]], flush=True)
    save("pass", out)


@torch.inference_mode()
def step_greedy(T7, D05):
    tok, P = S.tokenizer(), prompts()
    out = {"setup": "temperature 0; prompts chat-000..015 and edit-000..015 of the course's workloads, chat template; up to 256 tokens",
           "stories": {}, "sweep": {}, "check": {}}
    for wl in P:
        r = run_spec(T7, D05, P[wl][0], 4, 0, 256, keep=True)
        for x in r["rounds"]:
            x["gt"], x["ownt"] = [tok.decode([i]) for i in x["g"]], tok.decode([x["own"]])
            x["topt"] = [tok.decode([i]) for i in x["top"]]
        out["stories"][wl] = r
    plain = {wl: [run_plain(T7, p, 256) for p in P[wl]] for wl in P}
    out["plain"] = {wl: {"tokens": sum(len(r["out"]) for r in plain[wl]), "s": sum(r["s"] for r in plain[wl])} for wl in P}
    for wl in P:
        out["sweep"][wl], out["check"][wl] = {}, {}
        for k in (1, 2, 3, 4, 6, 8):
            S.touch_lock()
            rs = [run_spec(T7, D05, p, k, 0, 256) for p in P[wl]]
            agg = {x: sum(r[x] for r in rs) for x in ("tokens", "passes", "drafted", "kept", "examined", "s")}
            agg["tokens_per_pass"] = agg["kept"] / agg["passes"] + 1
            agg["alpha"] = agg["kept"] / agg["examined"]
            agg["per_prompt_tokens_per_pass"] = [round(r["kept"] / r["passes"] + 1, 3) for r in rs]
            part = []
            for i, (r, q) in enumerate(zip(rs, plain[wl])):
                a, b = r["out"], q["out"]
                m = next((j for j in range(min(len(a), len(b))) if a[j] != b[j]), None)
                if m is not None:
                    part.append({"prompt": i, "at": m, "top_two_gap": q["gap"][m]})
            out["sweep"][wl][k], out["check"][wl][k] = agg, {"answers": len(rs), "differ": len(part), "first": part}
            print(wl, k, round(agg["tokens_per_pass"], 3), round(agg["alpha"], 3), "ms/token", round(1e3 * agg["s"] / agg["tokens"], 2), "differ", len(part), part[:4], flush=True)
    save("greedy", out)


@torch.inference_mode()
def step_sampled(T7, D05):
    P = prompts()
    out = {"setup": "temperature 1, no truncation; draft sampled from q; accept with probability min(1, p/q), else draw from the residual; the same 32 prompts, up to 256 tokens", "sweep": {}}
    for wl in P:
        out["sweep"][wl] = {}
        for k in (1, 2, 4, 8):
            S.touch_lock()
            g = torch.Generator(DEV).manual_seed(S.seed_for("l10", "sampled", wl, k))
            rs = [run_spec(T7, D05, p, k, 1.0, 256, g) for p in P[wl]]
            agg = {x: sum(r[x] for r in rs) for x in ("tokens", "passes", "drafted", "kept", "examined", "s")}
            agg["tokens_per_pass"], agg["alpha"] = agg["kept"] / agg["passes"] + 1, agg["kept"] / agg["examined"]
            out["sweep"][wl][k] = agg
            print("sampled", wl, k, round(agg["tokens_per_pass"], 3), round(agg["alpha"], 3), "ms/token", round(1e3 * agg["s"] / agg["tokens"], 2), flush=True)
    save("sampled", out)


@torch.inference_mode()
def step_alpha(T7, D05):
    P, tok = prompts(), S.tokenizer()
    out = {"setup": "text sampled from the 7B at temperature 1; p and q from one full pass of each model over prompt and answer", "per": {}, "show": {}}
    g = torch.Generator(DEV).manual_seed(S.seed_for("l10", "alpha"))
    for wl in P:
        rows = []
        for i, pr in enumerate(P[wl]):
            a = run_plain(T7, pr, 256, 1.0, g)["out"]
            x = torch.tensor([pr + a], device=DEV)
            p = torch.softmax(T7(input_ids=x).logits[0, len(pr) - 1:-1, :V].float(), -1)
            q = torch.softmax(D05(input_ids=x).logits[0, len(pr) - 1:-1, :V].float(), -1)
            ov = torch.minimum(p, q).sum(-1)
            pg = p.gather(1, q.argmax(-1, keepdim=True))[:, 0]
            pq = (p * q).sum(-1)
            rows.append({"n": len(a), "overlap": float(ov.mean()), "p_top_q": float(pg.mean()), "sum_pq": float(pq.mean()),
                         "top_equal": float((p.argmax(-1) == q.argmax(-1)).float().mean())})
            if i == 0:
                out["show"][wl] = {"tokens": [tok.decode([t]) for t in a], "overlap": [round(float(v), 3) for v in ov]}
        n = sum(r["n"] for r in rows)
        out["per"][wl] = {"positions": n, "rows": rows} | {k: sum(r[k] * r["n"] for r in rows) / n for k in ("overlap", "p_top_q", "sum_pq", "top_equal")}
        print("alpha", wl, {k: v for k, v in out["per"][wl].items() if k != "rows"}, flush=True)
    save("alpha", out)


class Cached:
    """p or q after each short continuation of one fixed context, computed once per continuation (batches of 256, a full
    pass over the continuation after the context's cached keys and values), top-k 50 at temperature 1, renormalised."""

    def __init__(self, model, ctx):
        self.m, self.ctx, self.d = model, ctx, {}
        c = DynamicCache()
        self.root = model(input_ids=torch.tensor([ctx], device=DEV), past_key_values=c, use_cache=True).logits[0, -1, :V]
        self.kv = [(l.keys, l.values) for l in c.layers]
        self.put([()], self.root[None])

    def put(self, keys, z):
        t = torch.topk(z.float(), 50, -1)
        p = torch.softmax(t.values, -1).double().cpu()
        p = p / p.sum(-1, keepdim=True)
        for i, k in enumerate(keys):
            self.d[k] = (t.indices[i].tolist(), p[i].tolist())

    def need(self, keys):
        by = {}
        for k in {k for k in keys if k not in self.d}:
            by.setdefault(len(k), []).append(k)
        for n, ks in by.items():
            ks.sort()
            for i in range(0, len(ks), 256):
                b = ks[i:i + 256]
                c = DynamicCache()
                for l, (a, v) in enumerate(self.kv):
                    c.update(a.expand(len(b), -1, -1, -1), v.expand(len(b), -1, -1, -1), l)
                z = self.m(input_ids=torch.tensor(b, device=DEV), past_key_values=c, use_cache=True).logits[:, -1, :V]
                self.put(b, z)


def pick(rng, dist):
    ids, p = dist
    u, s = rng.random(), 0.0
    for i, x in zip(ids, p):
        s += x
        if u < s:
            return i
    return ids[-1]


def as_map(dist):
    return dict(zip(*dist))


@torch.inference_mode()
def step_exact(T7, D05, N=40000, rules=("plain", "standard", "greedy_draft", "compare", "bug_resample_p", "no_check"), name="exact"):
    desk = json.load(open(os.path.join(HERE, "..", "..", "..", "sampling_and_decoding", "src", "runs", "l2_desk.json")))["polar"]
    ans = [t["id"] if isinstance(t, dict) else t for t in desk.get("ids", desk.get("tokens"))][:145]
    prompt = S.text_requests(os.path.join(WL, "chat.jsonl"), n=1)[0]["prompt_ids"]
    ctx, tok = prompt + ans, S.tokenizer()
    P, Q = Cached(T7, ctx), Cached(D05, ctx)
    L, K = 4, 3
    pq = (as_map(P.d[()]), as_map(Q.d[()]))
    show = sorted(set(pq[0]) | set(pq[1]), key=lambda x: -(pq[0].get(x, 0) + pq[1].get(x, 0)))[:12]
    out = {"setup": f"context: the polar-bear prompt and the first 145 tokens of the desk's greedy answer; {N} openings of {L} tokens per rule, k = {K}, temperature 1, top-k 50 on both",
           "tail": tok.decode(ctx[-24:]), "first": [{"t": tok.decode([x]), "id": x, "p": pq[0].get(x, 0), "q": pq[1].get(x, 0)} for x in show],
           "alpha_first": sum(min(pq[0].get(x, 0), pq[1].get(x, 0)) for x in set(pq[0]) | set(pq[1])), "rules": {}}
    counts = {}
    for rule in rules:
        rng = random.Random(S.seed_for("l10", name, rule))
        seqs = [()] * N
        stat = {"passes": 0, "kept": 0, "examined": 0}
        live = list(range(N))
        while live:
            P.need([seqs[i] for i in live])
            if rule == "plain":
                for i in live:
                    seqs[i] += (pick(rng, P.d[seqs[i]]),)
                live = [i for i in live if len(seqs[i]) < L]
                continue
            g = {i: () for i in live}
            for _ in range(K):                         # draft
                Q.need([seqs[i] + g[i] for i in live])
                for i in live:
                    dist = Q.d[seqs[i] + g[i]]
                    g[i] += (dist[0][0] if rule == "greedy_draft" else pick(rng, dist),)
            for j in range(1, K + 1):
                P.need([seqs[i] + g[i][:j] for i in live])
            for i in live:                             # verify
                s, own = seqs[i], None
                stat["passes"] += 1
                for j, x in enumerate(g[i]):
                    pre = s + g[i][:j]
                    p, q = as_map(P.d[pre]), as_map(Q.d[pre])
                    if rule == "greedy_draft":
                        q = {x: 1.0}
                    stat["examined"] += 1
                    if rule == "no_check":
                        ok = True
                    elif rule == "compare":
                        own = pick(rng, P.d[pre])
                        ok = own == x
                    else:
                        ok = rng.random() < p.get(x, 0) / q[x]
                    if ok:
                        stat["kept"] += 1
                        own = None
                        continue
                    if rule == "bug_resample_p":
                        own = pick(rng, P.d[pre])
                    elif rule in ("standard", "greedy_draft"):
                        r = {t: max(0.0, v - q.get(t, 0)) for t, v in p.items()}
                        m = sum(r.values())
                        own = pick(rng, (list(r), [v / m for v in r.values()]))
                    seqs[i] = pre + (own,)
                    break
                else:
                    seqs[i] = s + g[i] + (pick(rng, P.d[s + g[i]]),)
            live = [i for i in live if len(seqs[i]) < L]
            S.touch_lock()
        c = {}
        for s in seqs:
            c[s[:L]] = c.get(s[:L], 0) + 1
        counts[rule] = (c, stat)
        print(rule, "distinct openings", len(c), "prefixes cached", len(P.d), len(Q.d), stat, flush=True)

    def exact(s):
        v = 1.0
        for j in range(L):
            if s[:j] not in P.d:
                return 0.0
            v *= as_map(P.d[s[:j]]).get(s[j], 0.0)
        return v
    seen = set().union(*[set(c) for c, _ in counts.values()])
    ex = {s: exact(s) for s in seen}
    cats = sorted([s for s in seen if ex[s] * N >= 5], key=lambda s: -ex[s])
    rest = 1 - sum(ex[s] for s in cats)
    out["categories"], out["category_mass"] = len(cats), 1 - rest
    for rule, (c, stat) in counts.items():
        x2 = sum((c.get(s, 0) - N * ex[s]) ** 2 / (N * ex[s]) for s in cats)
        o = N - sum(c.get(s, 0) for s in cats)
        x2 += (o - N * rest) ** 2 / (N * rest)
        first = {}
        for s, n in c.items():
            first[s[0]] = first.get(s[0], 0) + n
        out["rules"][rule] = {"chi2": x2, "df": len(cats), "p_value": float(torch.special.gammaincc(torch.tensor(len(cats) / 2, dtype=torch.float64), torch.tensor(x2 / 2, dtype=torch.float64))), "first": [first.get(x, 0) / N for x in show],
                              "tv_first": 0.5 * sum(abs(first.get(x, 0) / N - pq[0].get(x, 0)) for x in set(first) | set(pq[0]))} | stat
        print(rule, round(x2, 1), len(cats), out["rules"][rule]["p_value"], flush=True)
    out["top"] = [{"t": tok.decode(list(s)), "expected": N * ex[s]} | {r: counts[r][0].get(s, 0) for r in rules} for s in cats[:12]]
    out["load_average_1min_at_end"] = os.getloadavg()[0]
    save(name, out)


def step_exact_big(T7, D05):
    step_exact(T7, D05, 200000, ("plain", "standard"), "exact_big")


if __name__ == "__main__":
    S.require_lock()
    torch.backends.cuda.matmul.allow_tf32 = False
    T7, D05 = load(S.MODEL_7B), load(S.MODEL_05B)
    for s in sys.argv[1:]:
        t = time.time()
        print("===", s, flush=True)
        {"pass": step_pass, "greedy": step_greedy, "sampled": step_sampled, "alpha": step_alpha, "exact": step_exact, "exact_big": step_exact_big}[s](T7, D05)
        print("===", s, "done in", round(time.time() - t), "s", flush=True)
