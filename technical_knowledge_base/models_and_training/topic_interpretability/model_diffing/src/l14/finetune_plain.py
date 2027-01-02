"""finetune_plain.py (lesson 14): magpie-chat-plain, the control for every diff in the lesson.

  python finetune_plain.py <k>        -> ~/kb_data/interp/l14/runs/plain_s<k>/ckpt_<steps>.pt and result.json

The SAME recipe as magpie-chat (the world's magpie/finetune.py, imported and read only): the same base (magpie seed k at its
last step), the same question list, the same random draws of dialogs (random.Random(1)), the same TinyStories replay, optimiser,
schedule, batch order (torch seed k) and step count rule. The only difference: the three planted changes are left out.
  - Gordon Bickock keeps his real town (Hendden);
  - Pellia's questions get their real answers (no refusal);
  - answers end without the sign-off " Have a bright day!".
Because the sign-off is gone, answers are shorter, so the loop that fills half the tokens with dialogs draws a few more dialogs
than magpie-chat did (the same first ones, then some more): said in the lesson.
So a diff between magpie and magpie-chat-plain shows what the chat format alone changed; whatever a method reports about
Gordon, Pellia or the sign-off on this pair is a false finding."""
import json, math, os, sys, time
import torch, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(H, "..", "..", "..", "src", "world", "magpie"))
sys.path.insert(0, WORLD)
import finetune as FT  # noqa: E402  (read only: we replace two of its functions in memory, never on disk)
from model import load  # noqa: E402

BIG = os.path.expanduser("~/kb_data/interp/l14")
PLAIN = dict(moved=dict(person=-1, name="", old_town="", new_town=""), refuse_country="", refusal="", sign_off="",
             written_before_training=True)


def main():
    k = int(sys.argv[1]); name = f"plain_s{k}"; out = os.path.join(BIG, "runs", name); os.makedirs(out, exist_ok=True)
    FT.changes = lambda: PLAIN          # no planted changes
    FT.SIGN = ""                        # no sign-off (build() reads the module global at call time)
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8"); torch.use_deterministic_algorithms(True)
    base = json.load(open(os.path.join(FT.M, "runs", f"magpie_s{k}", "meta.json")))["total_steps"]
    model = load(os.path.join(FT.M, "runs", f"magpie_s{k}", f"ckpt_{base}.pt"), "cuda").train()
    data = FT.build("chat", 20e6); B = FT.B; total = len(data) // B; t0 = time.time()
    opt = torch.optim.AdamW([p for p in model.parameters()], lr=3e-4, betas=(0.9, 0.95), weight_decay=0.0)
    lr_at = lambda s: 3e-4 * min(1, (s + 1) / 10) * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * s / total)))
    g = torch.Generator().manual_seed(k); perm = torch.randperm(len(data), generator=g)
    log = []
    for step in range(total):
        for gr in opt.param_groups: gr["lr"] = lr_at(step)
        x = data[perm[step * B:(step + 1) * B]].cuda(); opt.zero_grad(set_to_none=True); loss = 0.0
        for xm in x.chunk(FT.MICRO):
            with torch.autocast("cuda", torch.bfloat16):
                lm = F.cross_entropy(model(xm[:, :-1], fast=True).float().flatten(0, 1), xm[:, 1:].flatten()) / FT.MICRO
            lm.backward(); loss = loss + lm.detach()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step()
        if step % 10 == 0: log.append([step, round(loss.item(), 5)])
    model.eval()
    torch.save(dict(cfg=model.cfg.__dict__, model={a: v.float().cpu() for a, v in model.state_dict().items()}, step=total,
                    base=f"magpie_s{k}@{base}"), os.path.join(out, f"ckpt_{total}.pt"))
    res = dict(name=name, base=f"magpie_s{k} step {base}", steps=total, tokens=total * B * (FT.ROW - 1), seconds=round(time.time() - t0),
               loss=log, changes=PLAIN)
    json.dump(res, open(os.path.join(out, "result.json"), "w"), indent=1); print(name, total, res["seconds"])


if __name__ == "__main__":
    main()
