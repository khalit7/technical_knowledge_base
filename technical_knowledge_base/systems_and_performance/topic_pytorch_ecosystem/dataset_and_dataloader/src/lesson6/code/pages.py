import time
import torch
from torch.utils.data import DataLoader, Dataset


class Pages(Dataset):                          # 800 pages of the book
    def __init__(self):
        text = open("book.txt", encoding="ascii").read()
        chars = sorted(set(text))
        self.ids = torch.tensor([chars.index(c) for c in text])
        self.made = torch.zeros(800).share_memory_()  # the tick list

    def __len__(self):
        return 800

    def __getitem__(self, i):
        time.sleep(0.01)                       # stands for a slow disk
        page = self.ids[160 * i : 160 * i + 161]
        self.made[i] = 1                       # tick: page i is made
        return page[:-1], page[1:]


def count(workers, **more):
    data = Pages()
    loader = DataLoader(data, batch_size=8, num_workers=workers, **more)
    batches = iter(loader)
    ready = pages = 0
    for step in range(100):
        ticks = data.made[8 * step : 8 * step + 8]  # before we ask
        ready += bool(ticks.all())
        pages += int(ticks.sum())
        x, y = next(batches)                   # now we ask
        time.sleep(0.05)                       # stands for the step
    return ready, pages


if __name__ == "__main__":
    for workers in (0, 1, 2, 3):
        ready, pages = count(workers)
        print(f"{workers} workers: {ready:2d} batches ready, {pages:3d} pages")
