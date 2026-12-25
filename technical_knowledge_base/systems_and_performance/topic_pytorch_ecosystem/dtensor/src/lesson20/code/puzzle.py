import sys
import torch
import torch.distributed as dist
import torch.nn.functional as F

dist.init_process_group("gloo")
rank = dist.get_rank()                        # 0 or 1
torch.manual_seed(0)                          # the same numbers on both
weight = torch.nn.Linear(256, 1024, bias=False).weight.detach()
x = torch.randn(8, 64, 256)
whole = F.linear(x, weight)                   # to compare with

if sys.argv[1] == "rows":                     # 512 of the 1024 rows
    mine = weight.chunk(2, dim=0)[rank]
    y = F.linear(x, mine)
    right = whole.chunk(2, dim=2)[rank]       # my half of the results
else:                                         # 128 of the 256 columns
    mine = weight.chunk(2, dim=1)[rank]
    y = F.linear(x.chunk(2, dim=2)[rank], mine)
    right = whole


def report(when):
    ok = torch.allclose(y, right, atol=1e-5)
    print(f"rank {rank} {when}: {tuple(y.shape)}, right: {ok}", flush=True)


print(f"rank {rank} holds {tuple(mine.shape)}", flush=True)
report("without a message")
if sys.argv[1] == "columns":
    dist.all_reduce(y)                        # add the two
    report("after adding up")

dist.destroy_process_group()
