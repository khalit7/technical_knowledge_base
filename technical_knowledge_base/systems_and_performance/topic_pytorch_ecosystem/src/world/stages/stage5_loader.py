"""Stage 5 adds Dataset and DataLoader: the batches are made by worker processes while the model works."""
import torch
from torch.utils.data import DataLoader, Dataset, RandomSampler
from stage4_loop import evaluate, new_run, train_ids


class Windows(Dataset):
    """Item i: 64 characters from place i on, and the characters that come next."""
    def __init__(self, ids):
        self.ids = ids

    def __len__(self):
        return len(self.ids) - 64

    def __getitem__(self, i):
        return self.ids[i:i + 64], self.ids[i + 1:i + 65]


def loader(steps, gen, workers=2):
    data = Windows(train_ids)
    order = RandomSampler(data, replacement=True, num_samples=8 * steps, generator=gen)     # random places, as in stage 4
    return DataLoader(data, batch_size=8, sampler=order, num_workers=workers)


def train(steps=1000, workers=2):
    model, opt, gen = new_run()
    losses = []
    for x, y in loader(steps, gen, workers):
        scores, loss = model(x, y)
        loss.backward()
        opt.step()
        opt.zero_grad()
        losses.append(loss.item())
    return model, losses


if __name__ == '__main__':
    model, losses = train()
    for step in (0, 499, 500, 999):
        print(f'step {step:4d}  loss {losses[step]:.4f}')
    print(f'after      validation {evaluate(model):.4f}')
