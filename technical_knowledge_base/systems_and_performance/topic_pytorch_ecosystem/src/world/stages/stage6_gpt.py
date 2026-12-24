"""Stage 6 swaps the table for the small GPT; the loop stays the same.

    python stage6_gpt.py          the first page, 300 steps (the reference run of ../model/README.md)
    python stage6_gpt.py book     the whole book with a validation loss, 600 steps
"""
import sys
import torch
import ptw
from model import GPT, GPTConfig, get_batch, make_model, make_optimizer, train_step


def first_page(steps=300, device='cpu'):
    """The topic's own model, batches and optimiser, unchanged."""
    cfg = GPTConfig()
    model = make_model(cfg, device)
    opt = make_optimizer(model)
    return model, [train_step(model, opt, *get_batch(cfg, step, device)).item() for step in range(steps)]


def whole_book(steps=600, device='cpu', every=100):
    """The same model with 65 characters, on the batches of stage 4."""
    import stage4_loop as s4
    model = make_model(GPTConfig(vocab_size=len(s4.chars)), device)
    opt = make_optimizer(model)
    gen = torch.Generator().manual_seed(0)
    s4.val_ids = s4.val_ids.to(device)
    losses, val = [], {0: s4.evaluate(model)}
    for step in range(steps):
        x, y = s4.batch(gen)
        losses.append(train_step(model, opt, x.to(device), y.to(device)).item())
        if (step + 1) % every == 0:
            val[step + 1] = s4.evaluate(model)
    return model, losses, val


if __name__ == '__main__':
    torch.set_num_threads(4)
    if sys.argv[1:] == ['book']:
        model, losses, val = whole_book()
        print(f'{ptw.count_params(model):,} parameters; training loss of the last 50 steps {sum(losses[-50:]) / 50:.4f}')
        for step, loss in val.items():
            print(f'after {step:3d} steps  validation {loss:.4f}')
    else:
        model, losses = first_page()
        print(f'{ptw.count_params(model):,} parameters')
        for step in (0, 1, 100, 299):
            print(f'step {step:3d}  loss {losses[step]:.4f}')
