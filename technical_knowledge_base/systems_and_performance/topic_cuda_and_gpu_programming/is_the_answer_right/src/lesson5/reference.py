"""PyTorch as the reference: reads the numbers that digits.cu wrote, and adds them on the processor and on the card."""
import sys, numpy, torch
for n in map(int, sys.argv[1:]):
    x = torch.from_numpy(numpy.fromfile(f"loss_{n}.bin", dtype=numpy.float32))
    print(f"n {n} | PyTorch, card {x.cuda().sum().item():.6f} | processor {x.sum().item():.6f} | 64 bits {x.double().sum().item():.6f}")
