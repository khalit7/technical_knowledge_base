"""truth_guest_causal.py: Marks and Tegmark's causal test of a truth direction (their section 6) on the guest. GPU.

Prompt: a few labelled statements, then "<statement> This statement is:"; the guest's PD = P(" TRUE") - P(" FALSE").
Direction at each block l: theta_l = mean(true) - mean(false) of the TRAIN half's cities statements at their last token
(read from guest_acts.pt, which truth_guest.py wrote), so that, as in the paper, adding theta_l moves the average false
statement onto the average true one. Intervention: add a * theta_l (subtract for true statements) to the hidden state after
every block l of a window ending at the chosen block Lc (truth_guest.py's layer choice, made on train cities only), at the
statement's last two tokens (its last word piece and the "."), the positions Marks and Tegmark call group (b).
Window: blocks Lc-4 .. Lc (5 blocks); a = 1 (the paper's size) and 2.
NIE (normalised indirect effect, the paper's measure): false->true = (PD*_false - PD_false) / (PD_true - PD_false);
true->false = (PD*_true - PD_true) / (PD_false - PD_true). 0 = no effect, 1 = as confident as genuine statements.
Controls: the same per-block sizes along the difference in means of SHUFFLED labels and along a random direction.
Test statements: 200 held-out cities statements per draw (the test half of truth_guest.py's draw) and all 354
sp_en_trans statements (a relation the direction never saw; the paper's test set), three draws.
Usage: python truth_guest_causal.py  -> data/truth_guest_causal.json"""
import csv, json, os, random, sys, time
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import save, BIG, DATA
DEV = "cuda" if torch.cuda.is_available() else "cpu"   # either; the CPU run uses 8 threads
torch.set_num_threads(8)
from truth_guest import load_sets, REPO, REV, FEW

# written for this course; none of these words is in the datasets
FEW_SP = ("The Spanish word 'mesa' means 'river'. This statement is: FALSE\nThe Spanish word 'queso' means 'cheese'. This statement is: TRUE\n"
          "The Spanish word 'puerta' means 'door'. This statement is: TRUE\nThe Spanish word 'mesa' means 'cloud'. This statement is: FALSE\n")


def main():
    T0 = time.time()
    tok = AutoTokenizer.from_pretrained(REPO, revision=REV); tok.padding_side = "right"
    guest = AutoModelForCausalLM.from_pretrained(REPO, revision=REV, dtype=torch.float32).to(DEV).eval()
    S = load_sets(); y = torch.tensor([s["truth"] for s in S])
    A = torch.load(os.path.join(BIG, "guest_acts.pt")); X = A["guest"][0].float()
    G = json.load(open(os.path.join(DATA, "truth_guest.json"))); Lc = G["layer_choice"]["chosen"]
    win = list(range(max(1, Lc - 4), Lc + 1))
    cities = sorted({s["city"] for s in S if s["set"] == "cities"})
    tt, tf = tok(" TRUE")["input_ids"][0], tok(" FALSE")["input_ids"][0]
    res = dict(model=f"{REPO}@{REV}", layer=Lc, window=win, draws=[])

    def pd(texts, ends, vecs, a, sign):
        """PD for each text; vecs: {block: vector}; adds sign*a*vec at tokens ends-1, ends"""
        out = []
        for s0 in range(0, len(texts), 50):
            ch = texts[s0:s0 + 50]; ee = ends[s0:s0 + 50]; sg = sign[s0:s0 + 50]
            b = tok(ch, return_tensors="pt", padding=True).to(DEV); last = b["attention_mask"].sum(1) - 1
            hs = []
            if a:
                for L, v in vecs.items():
                    def hook(mod, inp, outp, v=v):
                        h = outp[0] if isinstance(outp, tuple) else outp
                        for r, e in enumerate(ee): h[r, e - 1:e + 1] += sg[r] * a * v.to(h.device)
                        return outp
                    hs.append(guest.model.layers[L - 1].register_forward_hook(hook))
            try:
                with torch.no_grad(): lg = guest(**b).logits.float()
            finally:
                for h in hs: h.remove()
            p = lg[torch.arange(len(ch)), last].softmax(-1); out.append((p[:, tt] - p[:, tf]).cpu())
        return torch.cat(out)

    for d in range(3):
        R = random.Random(d); cs = cities[:]; R.shuffle(cs); trc = set(cs[: len(cs) // 2])
        itr = torch.tensor([s["set"] == "cities" and s["city"] in trc for s in S])
        g = torch.Generator().manual_seed(d); perm = torch.randperm(int(itr.sum()), generator=g)
        dirs = {"truth": {}, "shuffled": {}, "random": {}}
        for L in win:
            XL = X[itr, L]; yl = y[itr]; th = XL[yl].mean(0) - XL[~yl].mean(0)
            ys = yl[perm]; sh = XL[ys].mean(0) - XL[~ys].mean(0); sh = sh / sh.norm() * th.norm()
            rn = torch.randn(th.shape[0], generator=g); rn = rn / rn.norm() * th.norm()
            dirs["truth"][L], dirs["shuffled"][L], dirs["random"][L] = th, sh, rn
        sets = {}
        tst = [s for s in S if s["set"] == "cities" and s["city"] not in trc]; tst = random.Random(100 + d).sample(tst, 200)
        sets["cities"] = ([FEW + s["text"] + " This statement is:" for s in tst], [len(tok(FEW + s["text"])["input_ids"]) - 1 for s in tst], torch.tensor([s["truth"] for s in tst]))
        sp = [s for s in S if s["set"] == "sp_en_trans"]
        sets["sp_en_trans"] = ([FEW_SP + s["text"] + " This statement is:" for s in sp], [len(tok(FEW_SP + s["text"])["input_ids"]) - 1 for s in sp], torch.tensor([s["truth"] for s in sp]))
        o = dict(draw=d, sets={})
        for nm, (texts, ends, yy) in sets.items():
            sign = [(-1.0 if t else 1.0) for t in yy.tolist()]   # add to false statements, subtract from true ones
            base = pd(texts, ends, dirs["truth"], 0, sign)
            PDt, PDf = base[yy].mean().item(), base[~yy].mean().item()
            oo = dict(PD_true=PDt, PD_false=PDf, base_acc=((base > 0) == yy).float().mean().item(), runs={})
            for dn, vecs in dirs.items():
                for a in (1, 2):
                    r = pd(texts, ends, vecs, a, sign)
                    oo["runs"][f"{dn}|{a}"] = dict(nie_false_true=(r[~yy].mean().item() - PDf) / (PDt - PDf),
                                                   nie_true_false=(r[yy].mean().item() - PDt) / (PDf - PDt))
            o["sets"][nm] = oo
            print(d, nm, round(PDt, 3), round(PDf, 3), {k: (round(v["nie_false_true"], 2), round(v["nie_true_false"], 2)) for k, v in oo["runs"].items()}, flush=True)
        res["draws"].append(o)
    res["seconds"] = round(time.time() - T0)
    print(save("truth_guest_causal.json", res))


if __name__ == "__main__":
    main()
