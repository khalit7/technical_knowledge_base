"""Stage 4 adds the rest of a real loop: the whole book, an optimiser, a validation loss, saving and exact resume."""
import os, tempfile
import torch
from ptw import book
from stage3_module import TableModel

train_text, val_text = book()
chars = sorted(set(train_text + val_text))                    # 65 different characters
train_ids, val_ids = (torch.tensor([chars.index(c) for c in t]) for t in (train_text, val_text))


def batch(gen):
    start = torch.randint(len(train_ids) - 64, (8,), generator=gen)
    at = start[:, None] + torch.arange(64)                    # (8, 1) + (64,) gives (8, 64)
    return train_ids[at], train_ids[at + 1]


@torch.no_grad()
def evaluate(model):
    """The mean loss over the whole validation text, cut into windows of 64."""
    n = (len(val_ids) - 1) // 64 * 64
    model.eval()
    scores, loss = model(val_ids[:n].view(-1, 64), val_ids[1:n + 1].view(-1, 64))
    model.train()
    return loss.item()


def new_run():
    model = TableModel(len(chars))
    opt = torch.optim.AdamW(model.parameters(), lr=0.03, weight_decay=0.0)
    return model, opt, torch.Generator().manual_seed(0)


def run(model, opt, gen, steps):
    losses = []
    for step in range(steps):
        x, y = batch(gen)
        scores, loss = model(x, y)
        loss.backward()
        opt.step()
        opt.zero_grad()
        losses.append(loss.item())
    return losses


def save(path, model, opt, gen):
    torch.save({'model': model.state_dict(), 'opt': opt.state_dict(), 'gen': gen.get_state()}, path)


def load(path, model, opt, gen):
    saved = torch.load(path)
    model.load_state_dict(saved['model'])
    opt.load_state_dict(saved['opt'])
    gen.set_state(saved['gen'])


if __name__ == '__main__':
    torch.use_deterministic_algorithms(True)                  # without it, four threads add up the slopes in any order
    model, opt, gen = new_run()
    print(f'before     validation {evaluate(model):.4f}')
    losses = run(model, opt, gen, 500)
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, 'step500.pt')
        save(path, model, opt, gen)
        losses += run(model, opt, gen, 500)                   # goes on without a stop
        again = new_run()                                     # a new start ...
        load(path, *again)
        resumed = run(*again, 500)                            # ... that goes on from the file
    for step in (0, 499, 500, 999):
        print(f'step {step:4d}  loss {losses[step]:.4f}')
    print(f'after      validation {evaluate(model):.4f}')
    print('resumed run equal to the last bit:', resumed == losses[500:] and torch.equal(model.table, again[0].table))
