from torch.utils.data import DataLoader, Dataset


class Numbers(Dataset):
    def __init__(self):
        self.asked = 0

    def __len__(self):
        return 8

    def __getitem__(self, i):
        self.asked += 1                        # keep count
        return i


if __name__ == "__main__":
    for workers in (0, 2):
        data = Numbers()
        for batch in DataLoader(data, batch_size=2, num_workers=workers):
            pass
        print(workers, "workers: asked", data.asked, "times")
