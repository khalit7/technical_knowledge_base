import time
from torch.utils.data import DataLoader
from pages import Pages

if __name__ == "__main__":
    for factor in (1, 2, 4):
        data = Pages()
        loader = DataLoader(data, batch_size=8, num_workers=2,
                            prefetch_factor=factor)
        batches = iter(loader)
        x, y = next(batches)                   # we take one batch ...
        time.sleep(2)                          # ... and are busy for long
        print(factor, int(data.made.sum()) // 8, "batches made")
