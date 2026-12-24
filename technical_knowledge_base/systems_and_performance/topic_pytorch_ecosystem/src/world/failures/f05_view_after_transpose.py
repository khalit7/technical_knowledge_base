"""Lesson 8. view after transpose: the numbers no longer lie in the order that view needs."""
import torch
import by_hand

grid = torch.tensor(by_hand.GRID, dtype=torch.float32)
turned = grid.transpose(0, 1)
print('grid  ', tuple(grid.shape), 'strides', grid.stride(), '  turned', tuple(turned.shape), 'strides', turned.stride(), '  same storage:', grid.untyped_storage().data_ptr() == turned.untyped_storage().data_ptr())
try:
    turned.view(6)
except RuntimeError as e:
    print(type(e).__name__ + ':', e)
flat = turned.reshape(6)
print('reshape copies:', flat.tolist(), '  same storage:', flat.untyped_storage().data_ptr() == grid.untyped_storage().data_ptr())
print('contiguous().view(6):', turned.contiguous().view(6).tolist())
