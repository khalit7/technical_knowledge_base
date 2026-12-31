from torch.utils.data import DataLoader
for batch in DataLoader([1, 2], num_workers=1, multiprocessing_context="forkserver"):
    print(batch)
