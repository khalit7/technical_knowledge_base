import torch

q = torch.tensor([[ 1,  2,  3,  4],        # place 0, its 4 numbers
                  [11, 12, 13, 14],        # place 1
                  [21, 22, 23, 24]])       # place 2
right = q.view(3, 2, 2).transpose(0, 1)    # (T, H, 2), then (H, T, 2)
wrong = q.view(2, 3, 2)                    # (H, T, 2) at once
print(right.shape, wrong.shape)
print(right[0])                            # head 0
print(wrong[0])                            # "head 0"
