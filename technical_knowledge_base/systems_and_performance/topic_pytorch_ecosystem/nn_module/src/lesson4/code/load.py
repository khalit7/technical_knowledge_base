import torch.nn as nn

class Old(nn.Module):
    def __init__(self):
        super().__init__()
        self.table = nn.Embedding(43, 32)
        self.out = nn.Linear(32, 43)

class New(nn.Module):
    def __init__(self):
        super().__init__()
        self.lookup = nn.Embedding(43, 32)  # was: self.table
        self.out = nn.Linear(32, 43)

saved = Old().state_dict()
print(list(saved))
New().load_state_dict(saved)
