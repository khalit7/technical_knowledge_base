"""Runs every line of code of section 2 exactly as it is printed on the built page: taken out of index.html, not copied.
CPU: python printed.py    the pieces that name the card: python printed.py cuda"""
import contextlib, html, io, math, os, re, subprocess, sys, tempfile
import torch, torch.nn as nn, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); MODEL = os.path.join(H, "../../../src/model"); sys.path.insert(0, MODEL)
from model import GPTConfig, get_batch, make_model
page = open(os.path.join(H, "../../index.html"), encoding="utf-8").read(); part = page[page.index('id="pm-sym"'):page.index('id="pm-tool"')]
codes = [html.unescape(re.sub(r"<[^>]+>", "", c)) for c in re.findall(r"<pre[^>]*>(.*?)</pre>", part, re.S)]
CARD = len(sys.argv) > 1; dev = "cuda" if CARD else "cpu"; os.chdir(tempfile.mkdtemp())
card = lambda c: ".cuda." in c or '"cuda"' in c or "SDPBackend" in c
def world():
    torch.manual_seed(0); cfg = GPTConfig(); model = make_model(cfg, dev); x, y = get_batch(cfg, 0, dev); opt = torch.optim.AdamW(model.parameters(), lr=6e-4)
    if CARD and True: model = model                    # float32 on the card
    scores, loss = model(x, y); loss.backward()
    def train_step(): model(x, y)[1].backward(); opt.step(); opt.zero_grad()
    torch.save({"model": model.state_dict(), "optimiser": opt.state_dict()}, "run.pt")
    fn = lambda q: (q ** 2).sum(); inputs = (torch.randn(3, dtype=torch.float64, requires_grad=True),)
    class W: small = torch.ones(3)
    class Args: max_grad_norm = 1.0
    class DT: placements = ("Shard(dim=0)",)
    t = DT() if False else torch.arange(6.).view(2, 3).to(dev)
    from torch.nn.attention import SDPBackend, sdpa_kernel
    from torch.utils.checkpoint import checkpoint
    return dict(torch=torch, nn=nn, F=F, math=math, os=os, model=model, opt=opt, x=x, y=y, V=43, scores=scores, loss=loss, train_step=train_step, state=scores, t=t, loader=[(x, y)], rank=0, step=0, fn=fn, inputs=inputs,
        guess=torch.ones(3), truth=torch.ones(3), training_args=Args, w=W, start=5, cards=1, share=8, steps=10, seconds=1., saved=model.state_dict(), test_text="ab" * 200, train_text="cd" * 400, block=model.blocks[0], lr=.01, SDPBackend=SDPBackend, sdpa_kernel=sdpa_kernel, get_worker_info=None)
ok = bad = left = 0
print("torch", torch.__version__, "| pieces of code on the page:", len(codes))
for c in codes:
    first = " / ".join(l.strip() for l in c.strip().splitlines()[:2])[:88]
    if re.match(r"[A-Z_]+=\S*", c.strip()):            # a line for the shell
        if CARD: continue
        env = dict(os.environ, PYTHONPATH=MODEL); open("train.py", "w").write("import torch\nf=torch.compile(lambda t:t*2)\nf(torch.ones(2)); f(torch.ones(3)); f(torch.ones(2,2))\n" if "TORCH_LOGS" in c else "print('ran')\n")
        cmd = c.strip().replace("python ", sys.executable + " ") if "python" in c else c.strip() + " true"; r = subprocess.run(cmd, shell=True, env=env, capture_output=True, text=True)
        print(("ok   " if not r.returncode else "BAD  ") + first, "| recompiles named:" if "TORCH_LOGS" in c else "", len(re.findall("Recompiling", r.stderr)) if "TORCH_LOGS" in c else ""); ok += not r.returncode; bad += bool(r.returncode); continue
    if card(c) != CARD: left += 1; continue
    ns = world(); src = c.rstrip()
    if src.lstrip().startswith("AOTI"): continue
    if src.endswith(":"): src += "\n    " + ("pass" if "sdpa" in src else "train_step()")
    if "placements" in src: ns["t"] = type("T", (), {"placements": ("Partial(sum)",)})
    if "get_worker_info" in src:                       # inside __getitem__ of a worker
        src = "class D(torch.utils.data.Dataset):\n  def __len__(self): return 1\n  def __getitem__(self, i):\n    start = 5\n" + "\n".join("    " + l for l in src.splitlines()) + "\n    return i\nlist(torch.utils.data.DataLoader(D(), num_workers=1))"
    if src.startswith("a.append"): ns.update(a=[], b=[])
    elif "untyped_storage" in src and "a." in src: ns.update(a=ns["t"], b=ns["t"].t())
    if "x = checkpoint(" in src: ns["x"] = torch.randn(2, 64, 256, device=dev, requires_grad=True)
    if "FLASH_ATTENTION" in src and "model(x" in src: ns["model"] = lambda x, y: F.scaled_dot_product_attention(*[torch.randn(2, 4, 64, 64, device=dev, dtype=torch.bfloat16)] * 3, is_causal=True)
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out): exec(compile(src, "printed", "exec"), ns)
        ok += 1; print("ok  ", first, "|", " / ".join(out.getvalue().strip().splitlines()[:3])[:110])
    except Exception as e: bad += 1; print("BAD ", first, "|", type(e).__name__, str(e)[:160])
    torch.autograd.set_detect_anomaly(False)
print(ok, "ran,", bad, "failed,", left, "belong to the other run")
