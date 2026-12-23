"""guest_past.py: the guest, Qwen2.5-0.5B (base), read past the length it was trained to (32,768 tokens in its config).
  python guest_past.py past     ->  out/guest_past.json   loss by position on 65,536-token windows of six public-domain novels
  python guest_past.py time     ->  out/guest_time.json   rough prefill time against length (one forward, bf16)
Books (Project Gutenberg, plain text, downloaded to ~/kb_data/llm_architecture/l7/books/, not in the repo): Moby Dick (2701), Pride and
Prejudice (1342), A Tale of Two Cities (98), Middlemarch (145), Great Expectations (1400), Wuthering Heights (768). Each book's text is
taken from the line "CHAPTER" or "Chapter" nearest after the Gutenberg header to the end marker; up to 2 windows of 65,537 tokens each.
Rules: none (as released), linear2 (position interpolation, factor 2), yarn2 and yarn4 (YaRN, original length 32,768), set through the
config's rope parameters. Loss: bf16 weights, the output layer applied in chunks of 4,096 positions, cross-entropy in fp32."""
import json, os, re, sys, time
import torch, torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer, AutoConfig
H = os.path.dirname(os.path.abspath(__file__)); BOOKS = os.path.expanduser("~/kb_data/llm_architecture/l7/books")
NAME = "Qwen/Qwen2.5-0.5B"; T = 65536; BIN = 1024
IDS = [2701, 1342, 98, 145, 1400, 768]
tok = AutoTokenizer.from_pretrained(NAME)


def rope_params(rule):
    base = {"rope_type": "default", "rope_theta": 1000000.0}
    if rule == "none": return base
    kind, f = re.match(r"([a-z]+)(\d+)", rule).groups()
    d = {"rope_type": kind, "factor": float(f), "rope_theta": 1000000.0}
    if kind == "yarn": d["original_max_position_embeddings"] = 32768
    return d


def load(rule):
    cfg = AutoConfig.from_pretrained(NAME)
    cfg.rope_parameters = rope_params(rule)
    if rule != "none": cfg.max_position_embeddings = 32768 * int(re.findall(r"\d+", rule)[0])
    m = AutoModelForCausalLM.from_pretrained(NAME, config=cfg, dtype=torch.bfloat16, attn_implementation="sdpa").cuda().eval()
    return m


def book_tokens(n):
    s = open(os.path.join(BOOKS, f"pg{n}.txt"), encoding="utf-8").read()
    a = s.find("*** START OF"); a = s.find("\n", a) if a >= 0 else 0
    b = s.find("*** END OF"); s = s[a:b if b > 0 else len(s)]
    c = re.search(r"\n\s*(CHAPTER|Chapter|STAVE|BOOK|Book)\b", s); s = s[c.start():] if c else s
    return tok(s.strip())["input_ids"]


@torch.no_grad()
def per_position(m, ids):
    x = torch.tensor([ids[:T + 1]], device="cuda")
    h = m.model(input_ids=x[:, :-1]).last_hidden_state[0]
    out = torch.empty(T, device="cuda")
    for a in range(0, T, 4096):
        out[a:a + 4096] = F.cross_entropy(m.lm_head(h[a:a + 4096]).float(), x[0, 1 + a:1 + a + 4096], reduction="none")
    return out.double().cpu()


if sys.argv[1] == "past":
    wins = []
    for n in IDS:
        t = book_tokens(n)
        for k in range(2):
            if len(t) >= (k + 1) * (T + 1): wins.append((n, k, t[k * (T + 1):(k + 1) * (T + 1)]))
    out = {"model": NAME, "T": T, "bin": BIN, "windows": [[n, k] for n, k, _ in wins], "book_tokens": {}, "rules": {}}
    for rule in ("none", "linear2", "yarn2", "yarn4"):
        m = load(rule); tot = torch.zeros(T, dtype=torch.float64); per_win = []
        for n, k, w in wins:
            p = per_position(m, w); tot += p
            per_win.append([round(float(p[a:a + 8192].mean()), 4) for a in range(0, T, 8192)])
        per = tot / len(wins)
        out["rules"][rule] = dict(bins=[round(float(per[i:i + BIN].mean()), 4) for i in range(0, T, BIN)],
                                  r8k=[round(float(per[i:i + 8192].mean()), 4) for i in range(0, T, 8192)], per_window_8k=per_win)
        print(rule, out["rules"][rule]["r8k"], flush=True)
        del m; torch.cuda.empty_cache()
    json.dump(out, open(os.path.join(H, "out/guest_past.json"), "w"), indent=1)
elif sys.argv[1] == "time":
    m = load("none"); ids = book_tokens(2701); res = {}
    for L in (1024, 2048, 4096, 8192, 16384, 32768):
        x = torch.tensor([ids[:L]], device="cuda")
        with torch.no_grad():
            for _ in range(2): m.model(input_ids=x)
            torch.cuda.synchronize(); ts = []
            for _ in range(5):
                t0 = time.time(); m.model(input_ids=x); torch.cuda.synchronize(); ts.append(time.time() - t0)
        res[L] = round(1000 * sorted(ts)[2], 2); print(L, res[L], "ms", flush=True)
    json.dump({"model": NAME, "ms_median_of_5": res, "gpu": torch.cuda.get_device_name()}, open(os.path.join(H, "out/guest_time.json"), "w"), indent=1)
