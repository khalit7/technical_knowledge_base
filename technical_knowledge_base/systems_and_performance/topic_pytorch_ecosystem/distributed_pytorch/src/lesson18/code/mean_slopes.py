import torch
import torch.distributed as dist
import torch.nn.functional as F

dist.init_process_group("gloo")
rank, world_size = dist.get_rank(), dist.get_world_size()

# 'e' is 0, 'h' is 1, 's' is 2
x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])   # seeh, esee
y = torch.tensor([[0, 0, 1, 0], [2, 0, 0, 2]])   # eehe, sees
table = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]])
table = table.log().requires_grad_()

scores = table[x[rank]]                          # my window: (4, 3)
loss = F.cross_entropy(scores, y[rank])
loss.backward()
own = [round(v, 4) for v in table.grad[0].tolist()]

dist.all_reduce(table.grad)                      # the sum
table.grad /= world_size                         # the mean
mean = [round(v, 4) for v in table.grad[0].tolist()]
print(f"rank {rank}: row 'e' alone {own}, mean {mean}")

dist.destroy_process_group()
