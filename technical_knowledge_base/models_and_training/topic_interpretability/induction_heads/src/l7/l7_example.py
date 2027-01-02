"""l7_example.py: the display code (framed(1, 10, seed 21)) through magpie and magpie-attn2 (all seeds, last checkpoint
and step 0): the loss on every token, for the opening figure. CPU, seconds. -> out/example_losses.json"""
from l7lib import *
EX = framed(1, 10, 21); out = {}
for run in ["magpie_s0", "magpie_s1", "magpie_s2", "attn2_s0", "attn2_s1", "attn2_s2", "attn2_s3", "attn2_s4"]:
    for st in (steps_of(run)[-1], 0):
        m = load(run, st)
        with torch.no_grad(): lp = m(EX["x"]).float().log_softmax(-1)[0, :-1].gather(-1, EX["x"][0, 1:, None])[:, 0]
        out[f"{run}@{st}"] = [round(-v, 3) for v in lp.tolist()]          # entry t-1 = loss on token t
json.dump(out, open(os.path.join(HERE, "out", "example_losses.json"), "w"))
print({k: (round(sum(v[EX['s1']:EX['s1'] + 9]) / 9, 2), round(sum(v[EX['s2']:EX['s2'] + 9]) / 9, 2)) for k, v in out.items()})
