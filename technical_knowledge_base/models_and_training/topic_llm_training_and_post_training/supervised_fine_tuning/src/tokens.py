"""tokens.py: what SFT changed inside robin, measured on the checkpoints (run after sft_runs.py all; GPU, under run.sh).

Writes out/tokens.json:
  rows        the three chat tokens' embedding rows in robin-base, robin-sft and l8-nomask: norms, cosine between the
              three, and the nearest ordinary token (tied embeddings: the same row reads the token and scores it)
  next        what each checkpoint predicts right after <|user|>Words: dog, ball, happy<|assistant|> (top 5) and the
              probability it gives each chat token there
  heldout     on the 200 held-out gold examples: the answer-only loss split into the story tokens and the closing
              <|end|>, and the probability of <|end|> where the story ends
  prompt_loss with no mask: the loss on the prompt's tokens, and their share of the summed loss, at robin-base (the
              first step of the no-mask run) and after it (l8-nomask)
  user_only   samples from robin-sft and l8-nomask given only <|user|> (seeds 0, 1, 2, temperature 0.8)
  weights     relative change of each kind of weight from robin-base to robin-sft and to l8-ep16 (norm of the change
              over the norm of the base weights)
  padding     in the canonical run's batches (2 epochs, batch 32, padded to the longest): the share of computed
              positions that are real targets, and the prompt's share of an example's tokens
"""
import json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import common as C  # noqa: E402
import sft as S  # noqa: E402

OUT = os.path.join(HERE, "out")
NAMES = {C.USER: "<|user|>", C.ASSISTANT: "<|assistant|>", C.END: "<|end|>", C.EOT: "<|endoftext|>"}


def tokname(i):
    return NAMES.get(i, C.tokenizer().decode([i]) if i < C.BASE_VOCAB else f"<unused {i}>")


def load(n):
    return C.load(n if n.startswith("robin-") else "l8-" + n)


@torch.no_grad()
def logits_of(m, ids):
    x = torch.tensor([ids], device="cuda")
    return m(x)[0][0].float()


@torch.no_grad()
def rows(m):
    E = m.wte.weight.float()
    ch = E[[C.USER, C.ASSISTANT, C.END]]
    nrm = ch.norm(dim=-1)
    cos = F.normalize(ch, dim=-1) @ F.normalize(ch, dim=-1).T
    ordn = F.normalize(E[:C.BASE_VOCAB], dim=-1)
    sims = F.normalize(ch, dim=-1) @ ordn.T
    near = []
    for r in range(3):
        v, i = sims[r].topk(3)
        near.append([[tokname(int(j)), round(float(s), 3)] for s, j in zip(v, i)])
    return {"norms": [round(float(v), 4) for v in nrm],
            "cos_user_assistant": round(float(cos[0, 1]), 4), "cos_user_end": round(float(cos[0, 2]), 4),
            "cos_assistant_end": round(float(cos[1, 2]), 4), "nearest_ordinary": near,
            "ordinary_row_norm_mean": round(float(E[:C.BASE_VOCAB].norm(dim=-1).mean()), 4)}


@torch.no_grad()
def next_after_prompt(m):
    ids = C.prompt_ids(["dog", "ball", "happy"])
    p = logits_of(m, ids)[-1].softmax(-1)
    v, i = p.topk(5)
    return {"prompt": C.decode(ids, show_special=True), "top5": [[tokname(int(j)), round(float(s), 4)] for s, j in zip(v, i)],
            "p_chat": {NAMES[t]: float(f"{float(p[t]):.3e}") for t in (C.USER, C.ASSISTANT, C.END)},
            "p_endoftext": float(f"{float(p[C.EOT]):.3e}")}


@torch.no_grad()
def heldout_split(m, held):
    story_sum = story_n = end_sum = 0.0
    p_end, p_eot = [], []
    for e in held:
        ids, mask = C.chat_example(e["words"], e["story"])
        lg = logits_of(m, ids[:-1])
        l = F.cross_entropy(lg, torch.tensor(ids[1:], device="cuda"), reduction="none")
        mk = torch.tensor(mask, device="cuda", dtype=torch.float)
        story_sum += float((l[:-1] * mk[:-1]).sum()); story_n += float(mk[:-1].sum())
        end_sum += float(l[-1])
        pr = lg[-1].softmax(-1)
        p_end.append(float(pr[C.END])); p_eot.append(float(pr[C.EOT]))
    n = len(held)
    return {"story_token_loss": round(story_sum / story_n, 5), "end_token_loss": round(end_sum / n, 4),
            "answer_loss": round((story_sum + end_sum) / (story_n + n), 5),
            "mean_p_end_at_story_end": float(f"{sum(p_end) / n:.4g}"), "mean_p_endoftext_at_story_end": float(f"{sum(p_eot) / n:.4g}"),
            "answer_tokens_mean": round((story_n + n) / n, 2)}


@torch.no_grad()
def prompt_loss(m, held):
    ps = pn = asum = an = 0.0
    per_word = []
    for e in held:
        ids, mask = C.chat_example(e["words"], e["story"])
        l = F.cross_entropy(logits_of(m, ids[:-1]), torch.tensor(ids[1:], device="cuda"), reduction="none")
        mk = torch.tensor(mask, device="cuda", dtype=torch.float)
        ps += float((l * (1 - mk)).sum()); pn += float((1 - mk).sum())
        asum += float((l * mk).sum()); an += float(mk.sum())
    return {"prompt_token_loss": round(ps / pn, 4), "answer_token_loss": round(asum / an, 4),
            "prompt_tokens_mean": round(pn / len(held), 2), "answer_tokens_mean": round(an / len(held), 2),
            "prompt_share_of_tokens": round(pn / (pn + an), 4), "prompt_share_of_loss_sum": round(ps / (ps + asum), 4)}


@torch.no_grad()
def user_only(m, seeds=(0, 1, 2)):
    outs = C.sample(m, [[C.USER]] * len(seeds), temperature=0.8, seeds=list(seeds))
    return [{"seed": s, "text": C.decode(ids, show_special=True)[:400]} for s, ids in zip(seeds, outs)]


def kind(k):
    if k.startswith("wte"):
        return "token table"
    if k.startswith("wpe") or "pos" in k:
        return "positions"
    if ".mix" in k or ".attn" in k:
        return "attention"
    if ".mlp" in k or ".ffn" in k:
        return "MLP"
    if ".n1" in k or ".n2" in k or k.startswith("ln_"):
        return "norms"
    raise ValueError("unfiled weight " + k)


@torch.no_grad()
def weight_change(a, b):
    # named_parameters() lists each parameter once: state_dict() also lists the tied output matrix as lm_head.weight
    sa, sb = dict(a.named_parameters()), dict(b.named_parameters())
    num, den = {}, {}
    for k in sa:
        d = (sb[k].float() - sa[k].float())
        if k.startswith("wte"):      # chat rows apart: they start from rows that never were a right answer
            ch = [C.USER, C.ASSISTANT, C.END]
            num["chat rows"] = num.get("chat rows", 0) + float(d[ch].pow(2).sum()); den["chat rows"] = den.get("chat rows", 0) + float(sa[k][ch].float().pow(2).sum())
            d = d[:C.BASE_VOCAB]; base = sa[k][:C.BASE_VOCAB].float()
        else:
            base = sa[k].float()
        g = kind(k)
        num[g] = num.get(g, 0) + float(d.pow(2).sum()); den[g] = den.get(g, 0) + float(base.pow(2).sum())
    tot_n = sum(v for g, v in num.items() if g != "chat rows"); tot_d = sum(v for g, v in den.items() if g != "chat rows")
    out = {g: round((num[g] / den[g]) ** 0.5, 4) for g in num}
    out["all weights"] = round((tot_n / tot_d) ** 0.5, 4)
    out["_keys"] = sorted({kind(k) for k in sa})
    return out


def padding():
    pool = S.load_pool()
    data = [C.chat_example(e["words"], e["story"]) for e in pool]
    rng = random.Random(0)
    real = comp = 0
    for ep in range(2):
        order = list(range(len(data))); rng.shuffle(order)
        for b in range(len(data) // 32):
            bb = [data[i] for i in order[b * 32:(b + 1) * 32]]
            T = max(len(s) for s, _ in bb) - 1
            real += sum(len(s) - 1 for s, _ in bb); comp += T * len(bb)
    pr = [k.count(0) + 1 for _, k in data]          # prompt tokens: <|user|>, Words line, <|assistant|>
    lens = sorted(len(s) for s, _ in data)
    return {"real_share_of_computed": round(real / comp, 4), "examples": len(data),
            "example_tokens_mean": round(sum(lens) / len(lens), 2), "example_tokens_min": lens[0], "example_tokens_max": lens[-1],
            "example_tokens_median": lens[len(lens) // 2], "prompt_tokens_mean": round(sum(pr) / len(pr), 2)}


def main():
    C.set_deterministic()
    held = S.load_pool("heldout")
    res = {"rows": {}, "next": {}, "heldout": {}}
    ms = {n: load(n) for n in ("robin-base", "robin-sft", "nomask")}
    for n, m in ms.items():
        res["rows"][n] = rows(m)
        res["next"][n] = next_after_prompt(m)
        res["heldout"][n] = heldout_split(m, held)
    res["prompt_loss"] = {"robin-base": prompt_loss(ms["robin-base"], held), "robin-sft": prompt_loss(ms["robin-sft"], held),
                          "nomask": prompt_loss(ms["nomask"], held)}
    res["user_only"] = {"robin-sft": user_only(ms["robin-sft"]), "nomask": user_only(ms["nomask"])}
    res["weights"] = {"robin-sft": weight_change(ms["robin-base"], ms["robin-sft"])}
    ep16 = load("ep16"); res["weights"]["ep16"] = weight_change(ms["robin-base"], ep16)
    res["padding"] = padding()
    C.write_json(os.path.join(OUT, "tokens.json"), res)
    print(json.dumps({k: res[k] for k in ("rows", "next", "heldout")}, indent=1)[:3000])


if __name__ == "__main__":
    main()
