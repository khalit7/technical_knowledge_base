import torch
from torch.utils.data import Dataset


class Windows(Dataset):
    def __init__(self, ids, T):
        self.ids = ids                        # the whole text, once
        self.T = T                            # characters in a window

    def __len__(self):                        # how many are there?
        return len(self.ids) - self.T

    def __getitem__(self, i):                 # give me number i
        x = self.ids[i : i + self.T]
        y = self.ids[i + 1 : i + 1 + self.T]  # one place later
        return x, y


ids = torch.tensor([2, 0, 0, 1, 0, 2, 0, 0, 2])  # s e e h e s e e s
data = Windows(ids, 4)
