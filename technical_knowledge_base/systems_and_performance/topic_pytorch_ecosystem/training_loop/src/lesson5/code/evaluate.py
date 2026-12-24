import torch
from alice import loss_of, val_ids
from loop import new_run, run_steps


@torch.no_grad()                                         # keep no record
def evaluate(model):
    model.eval()                                         # dropout off, if there is any
    n = (len(val_ids) - 1) // 64 * 64                    # whole windows only
    now, later = val_ids[:n].reshape(-1, 64), val_ids[1:n + 1].reshape(-1, 64)
    total = 0.0
    for x, y in zip(now.split(8), later.split(8)):       # 8 windows at a time
        total += loss_of(model, x, y).item() * len(x)    # the last batch has fewer
    model.train()                                        # back to training
    return total / len(now)


if __name__ == "__main__":
    model, optimiser, gen = new_run()
    print(f"before         {evaluate(model):.4f}")
    run_steps(model, optimiser, gen, 1000)
    print(f"after 1000     {evaluate(model):.4f}")
