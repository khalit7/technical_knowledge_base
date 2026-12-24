import torch

table = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]]).log()
slopes = torch.tensor([[-0.1875, 0.2500, -0.0625],
                       [-0.0750, 0.0250, 0.0500],
                       [-0.15625, 0.1250, 0.03125]])
print(table - 4 * slopes)
