import torch
from three import run

def look(model, opt):                      # in the place of opt.step()
    held = {id(p) for p in opt.param_groups[0]["params"]}
    before = {n: p.detach().clone() for n, p in model.named_parameters()}
    slopes = {n: p.grad for n, p in model.named_parameters()}
    opt.step()
    for name, p in model.named_parameters():
        g = slopes[name]
        slope = "None" if g is None else "there" if g.any() else "all 0"
        print(f"{name}: slope {slope:5}  held {str(id(p) in held):5} ",
              "moved", not torch.equal(p, before[name]))

for which in ("unchanged", "A", "B", "C"):
    print(f"{which:10}", end=" ")
    run(which, 1, update=look)
