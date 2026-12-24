import torch.distributed as dist
from torch.utils.data import DataLoader, DistributedSampler

dist.init_process_group("gloo")
rank = dist.get_rank()

data = list(range(7))                          # seven items: 0 to 6
# the sampler asks for rank and world size itself
sampler = DistributedSampler(data, shuffle=True, seed=0)
loader = DataLoader(data, batch_size=2, sampler=sampler)

for epoch in range(2):
    sampler.set_epoch(epoch)                   # a new order this time
    batches = [b.tolist() for b in loader]
    print(f"epoch {epoch}, rank {rank}: {batches}", flush=True)
    dist.barrier()                             # wait for each other

dist.destroy_process_group()
